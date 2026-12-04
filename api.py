"""Adaptador HTTP del puntuador congelado de ElectroShield."""
import csv
from datetime import date, timedelta
import hashlib
import io
import json
import math
from pathlib import Path
import re
from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from fastapi import FastAPI, Request, File, Form, UploadFile as FormUpload
from fastapi.responses import FileResponse, JSONResponse
import joblib
import pandas as pd
from starlette.datastructures import UploadFile
from starlette.exceptions import HTTPException
from starlette.concurrency import run_in_threadpool

from modelado import _calendar, score, score_ordered_daily


class BatchError(Exception):
    def __init__(self, status, *errors):
        self.status = status
        self.errors = errors


def detail(code, message, record=None, column=None):
    return dict(codigo=code, mensaje=message, registro=record, columna=column)


def reject(code, message, record=None, column=None, status=422):
    raise BatchError(status, detail(code, message, record, column))


def columns(header, days, forbid_flag=False):
    if forbid_flag and "FLAG" in header:
        reject("FLAG_NO_PERMITIDA", "Esta ruta experimental no admite la columna FLAG.", 1, "FLAG")
    if header.count("CONS_NO") != 1 or header.count("FLAG") > 1:
        reject("ESQUEMA_INVALIDO", "Se requiere un CONS_NO y como máximo un FLAG.", 1)
    positions = {}
    for i, name in enumerate(header):
        if name in ("CONS_NO", "FLAG"):
            continue
        if not re.match(r"[0-9]", name) and "/" not in name:
            reject("ESQUEMA_INVALIDO", "Columna desconocida.", 1, name)
        try:
            day = next(iter(_calendar([name])))
        except ValueError:
            reject("FECHA_INVALIDA", "Fecha inválida.", 1, name)
        if day in positions:
            reject("FECHA_DUPLICADA", "Fecha repetida.", 1, name)
        positions[day] = i
    errors = [detail("FECHA_AUSENTE", "Falta la fecha.", 1, d.isoformat()) for d in days if d not in positions]
    errors.extend(detail("FECHA_EXTRA", "Fecha adicional.", 1, header[i]) for d, i in positions.items() if d not in days)
    if errors:
        raise BatchError(422, *errors)
    return header.index("CONS_NO"), [positions[d] for d in days]


def prioritize(payload, k, days, metadata, scorer, daily_window=False,
               coverage=None, forbid_flag=False, normalize_ties=False):
    try:
        reader = csv.reader(io.StringIO(payload.decode("utf-8-sig"), newline=""), strict=True)
        header = next(reader, [])
        first = next(reader, None)
        if not header or first is None:
            reject("CSV_FORMATO", "Se requieren encabezado y datos.", status=400)
        id_col, indices = columns(header, days, forbid_flag=forbid_flag)
        seen, normalized_seen, curves, rank_keys, excluded = set(), set(), {}, {}, []
        from itertools import chain
        for record, row in enumerate(chain([first], reader), 2):
            if len(row) != len(header):
                reject("CSV_FORMATO", "Ancho irregular.", record, status=400)
            key = row[id_col].strip(" ")
            if not key or key in seen:
                reject("ID_DUPLICADO" if key else "ID_VACIO", "Identificador repetido o vacío.", record, "CONS_NO")
            seen.add(key)
            rank_key = key.strip().upper() if normalize_ties else key
            if normalize_ties and rank_key in normalized_seen:
                reject("ID_NORMALIZADO_DUPLICADO", "CONS_NO colisiona al normalizar para desempate.", record, "CONS_NO")
            normalized_seen.add(rank_key)
            rank_keys[key] = rank_key
            curve = []
            for i in indices:
                token = row[i].strip(" ")
                if not token:
                    curve.append(None)
                    continue
                if not re.fullmatch(r"[+-]?(?:[0-9]+(?:\.[0-9]*)?|\.[0-9]+)(?:[eE][+-]?[0-9]+)?", token) or not math.isfinite(value := float(token)):
                    reject("LECTURA_INVALIDA", "Se requiere un decimal finito.", record, header[i])
                if daily_window and value < 0:
                    reject("LECTURA_INVALIDA", "Se requiere energía consumida no negativa.", record, header[i])
                curve.append(value)
            reason = None
            if all(v is None for v in curve):
                reason = "SIN_LECTURAS"
            elif daily_window:
                split_at, minimum_first, minimum_second = coverage or (517, 414, 414)
                counts = half_counts(curve, split_at)
                if curve[0] is None or curve[-1] is None:
                    reason = "ALCANCE_NO_VERIFICADO"
                elif counts[0] < minimum_first or counts[1] < minimum_second:
                    reason = "COBERTURA_INSUFICIENTE"
            if reason:
                item = dict(suministro_id=key, codigo=reason, registro=record)
                if daily_window:
                    split_at = coverage[0] if coverage else 517
                    counts = half_counts(curve, split_at)
                    item["dias_validos_por_mitad"] = counts
                    if coverage:
                        item["cobertura_observada_por_mitad"] = [counts[0] / split_at, counts[1] / (len(curve) - split_at)]
                excluded.append(item)
            else:
                curves[key] = curve
    except (UnicodeDecodeError, csv.Error):
        reject("CSV_FORMATO", "Codificación o sintaxis CSV inválida.", status=400)

    ranked = []
    if curves:
        frame = pd.DataFrame.from_dict(curves, orient="index", columns=list(days.values()), dtype=float)
        ranked = zip(curves, map(float, scorer(frame)), strict=True)
        if normalize_ties:
            ranked = sorted(ranked, key=lambda pair: (-pair[1], rank_keys[pair[0]].encode("utf8")))
        else:
            ranked = sorted(ranked, key=lambda pair: (-pair[1], pair[0].encode("utf8")))
    applied = min(k, len(ranked))
    results = [dict(suministro_id=key, posicion=i, puntuacion=s, curva=curves[key])
               for i, (key, s) in enumerate(ranked[:applied], 1)]
    warnings = [dict(codigo="CUPO_REDUCIDO", k_solicitado=k, k_aplicado=applied)] if k > applied else []
    if daily_window:
        for row in results:
            split_at = coverage[0] if coverage else 517
            counts = half_counts(row["curva"], split_at)
            row["dias_validos_por_mitad"] = counts
            if coverage:
                row["cobertura_observada_por_mitad"] = [counts[0] / split_at, counts[1] / (len(row["curva"]) - split_at)]
    return dict(**metadata, fuente="api_modelo", recibidos=len(seen), validos=len(curves),
                k_solicitado=k, k_aplicado=applied, resultados=results, excluidos=excluded, avisos=warnings)


def half_counts(curve, split_at=517):
    return [sum(v is not None for v in part) for part in (curve[:split_at], curve[split_at:])]


def load_short_window_artifact(path=None):
    """Load and validate the fixed 90-day artifact without adapting its calendar."""
    root = Path(__file__).resolve().parent
    artifact = path or root / "evidencias/ventanas_y_fuentes_externas/experimento_ventanas_v1/corte_2015-12-31/90d/modelo.joblib"
    metadata_path = Path(artifact).with_name("metadatos.json")
    raw = Path(artifact).read_bytes()
    digest = hashlib.sha256(raw).hexdigest()
    metadata = json.loads(metadata_path.read_text(encoding="utf-8"))
    if digest != metadata.get("sha256_modelo_al_cierre"):
        raise ValueError("El SHA-256 del modelo 90d no coincide con sus metadatos.")
    bundle = joblib.load(io.BytesIO(raw))
    calendar = _calendar(bundle.get("dates", []))
    dates = sorted(calendar)
    expected_dates = [date(2015, 10, 3) + timedelta(days=i) for i in range(90)]
    if (bundle.get("kind") != "lightgbm" or bundle.get("duration_days") != 90 or
            bundle.get("cutoff") != "2015-12-31" or dates != expected_dates or
            metadata.get("duracion_dias") != 90 or metadata.get("fecha_inicio") != "2015-10-03" or
            metadata.get("fecha_corte") != "2015-12-31"):
        raise ValueError("El bundle 90d no coincide con el calendario fijo del experimento.")
    features = metadata.get("variables")
    medians = bundle.get("medians")
    model = bundle.get("clf")
    if (not features or bundle.get("feature_names") != features or
            medians is None or list(medians.index) != features or medians.isna().any() or
            model is None or model.n_features_in_ != len(features)):
        raise ValueError("El esquema de características del bundle 90d no es compatible.")
    fitted = model.get_params()
    if any(fitted.get(name) != value for name, value in metadata.get("parametros", {}).items()):
        raise ValueError("Los parámetros del bundle 90d no coinciden con sus metadatos.")
    return bundle, digest, str(Path(artifact).resolve()), calendar, metadata


def create_app(bundle=None, scorer=score, digest=None, origin="ElectroShield/evidencias/modelo_historico/seleccion.joblib",
               short_bundle=None, short_digest=None,
               short_origin="ElectroShield/evidencias/ventanas_y_fuentes_externas/experimento_ventanas_v1/corte_2015-12-31/90d/modelo.joblib"):
    if bundle is None:
        data = (Path(__file__).resolve().parent / "evidencias/modelo_historico/seleccion.joblib").read_bytes()
        digest = hashlib.sha256(data).hexdigest()
        bundle = joblib.load(io.BytesIO(data))
    days = dict(sorted(_calendar(bundle["dates"]).items()))
    metadata = dict(modelo_version=f"sha256:{digest}", modelo_origen=origin, fechas=[d.isoformat() for d in days])
    short_calendar = None
    short_metadata = None
    if short_bundle is None:
        try:
            short_bundle, short_digest, short_origin, short_calendar, short_metadata = load_short_window_artifact()
        except (FileNotFoundError, ValueError, KeyError, TypeError, OSError):
            # Keep the established routes available if the optional experimental
            # artifact is absent or fails its integrity/compatibility checks.
            short_bundle = None
    else:
        short_calendar = dict(sorted(_calendar(short_bundle.get("dates", [])).items()))
    app = FastAPI()

    @app.post("/experimental/v3/90d-externo/priorizaciones")
    def experimental_90d_externo(archivo: FormUpload = File(...), k: int = Form(..., gt=0),
                                inicio: date = Form(...), fin: date = Form(...), corte: date = Form(...),
                                unidad: str = Form(...), zona: str = Form(...), fuente_datos: str = Form(...)):
        if short_bundle is None:
            reject("MODELO_90D_NO_DISPONIBLE", "No está disponible el modelo experimental de 90 días.", status=503)
        if (fin - inicio).days != 89 or corte < fin:
            reject("VENTANA_INVALIDA", "Se requieren 90 días consecutivos disponibles al corte.")
        if unidad != "kWh/día" or not zona.strip() or not fuente_datos.strip() or len(fuente_datos.strip()) > 160:
            reject("METADATOS_INVALIDOS", "Declare fuente, zona IANA y unidad kWh/día.")
        try:
            ZoneInfo(zona)
        except (ZoneInfoNotFoundError, ValueError):
            reject("METADATOS_INVALIDOS", "Declare una zona horaria IANA reconocida.")
        dates = [inicio + timedelta(days=i) for i in range(90)]
        calendar = {day: day.strftime("%Y/%m/%d") for day in dates}
        info = dict(modelo_version=f"sha256:{short_digest}", modelo_origen=short_origin,
                    contrato="diario-90-externo-v3-exploratorio", experimental=True,
                    validacion_externa=False, fuente_datos_declarada=fuente_datos.strip(),
                    unidad_declarada=unidad, zona_declarada=zona.strip(), inicio=inicio.isoformat(),
                    fin=fin.isoformat(), corte=corte.isoformat(), fechas=[d.isoformat() for d in dates],
                    nota="Prueba técnica sin validación externa; no usar para decidir inspecciones. Fuente, zona y unidad declaradas no verificadas.")
        return prioritize(archivo.file.read(), k, calendar, info,
                          lambda frame: score_ordered_daily(short_bundle, frame), daily_window=True,
                          coverage=(45, 41, 41), forbid_flag=True, normalize_ties=True)

    @app.post("/experimental/v2/90d/priorizaciones")
    def experimental_90d(archivo: FormUpload = File(...), k: int = Form(..., gt=0),
                         inicio: date = Form(...), fin: date = Form(...), corte: date = Form(...),
                         unidad: str = Form(...), zona: str = Form(...), fuente_datos: str = Form(...)):
        if short_bundle is None or short_calendar is None:
            reject("MODELO_90D_NO_DISPONIBLE", "El artefacto experimental 90d no está disponible o no superó su validación.", status=503)
        expected_dates = list(short_calendar)
        if (len(expected_dates) != 90 or expected_dates[-1] - expected_dates[0] != timedelta(days=89)):
            reject("MODELO_90D_NO_DISPONIBLE", "El calendario del artefacto 90d no es válido.", status=503)
        if (inicio != expected_dates[0] or fin != expected_dates[-1] or
                fin - inicio != timedelta(days=89)):
            reject("VENTANA_INVALIDA", "La ventana debe cubrir 90 días civiles consecutivos del calendario del modelo (2015-10-03 a 2015-12-31).")
        if corte != fin:
            reject("CORTE_INCOMPATIBLE", "El corte debe coincidir con la última fecha observada del artefacto: 2015-12-31.")
        if unidad != "kWh/día" or not zona.strip() or not fuente_datos.strip() or len(fuente_datos.strip()) > 160:
            reject("METADATOS_INVALIDOS", "Declare fuente, zona IANA y unidad kWh/día.")
        try:
            ZoneInfo(zona)
        except (ZoneInfoNotFoundError, ValueError):
            reject("METADATOS_INVALIDOS", "Declare una zona horaria IANA reconocida.")
        declared_dates = [inicio + timedelta(days=i) for i in range(90)]
        if declared_dates != expected_dates:
            reject("FECHAS_INCOMPATIBLES", "Las fechas declaradas no coinciden exactamente con el calendario del artefacto 90d.")
        info = dict(
            modelo_version=f"sha256:{short_digest}", modelo_origen=short_origin,
            contrato="sgcc-diario-90-v2-experimental", experimental=True,
            poblacion="SGCC; la transferencia a otras poblaciones no está validada",
            validacion_externa=False, fuente_datos_declarada=fuente_datos.strip(),
            unidad_declarada=unidad, zona_declarada=zona.strip(),
            inicio=inicio.isoformat(), fin=fin.isoformat(), corte=corte.isoformat(),
            fechas=[day.isoformat() for day in expected_dates], duracion_dias=90,
            cobertura_minima_por_mitad=0.90, dias_por_mitad=[45, 45],
            lecturas_minimas_por_mitad=[41, 41],
            nota="Fuente, unidad y zona son declaraciones del llamante; no se verifican desde el CSV.")
        # CSV headers are normalized to the bundle's exact YYYY/M/D strings,
        # while civil-date equality and consecutive coverage were validated above.
        scoring_calendar = {day: short_calendar[day] for day in expected_dates}
        return prioritize(archivo.file.read(), k, scoring_calendar, info,
                          lambda frame: score(short_bundle, frame), daily_window=True,
                          coverage=(45, 41, 41), forbid_flag=True, normalize_ties=True)

    @app.post("/experimental/v1/priorizaciones")
    def experimental(archivo: FormUpload = File(...), k: int = Form(..., gt=0),
                     inicio: date = Form(...), fin: date = Form(...), corte: date = Form(...),
                     unidad: str = Form(...), zona: str = Form(...), fuente_datos: str = Form(...)):
        if (fin - inicio).days != 1033 or corte < fin:
            reject("VENTANA_INVALIDA", "Se requieren 1034 días consecutivos disponibles al corte.")
        if unidad != "kWh/día" or not zona.strip() or not fuente_datos.strip():
            reject("METADATOS_INVALIDOS", "Declare kWh/día, zona civil y fuente del lote diario.")
        try:
            ZoneInfo(zona)
        except (ZoneInfoNotFoundError, ValueError):
            reject("METADATOS_INVALIDOS", "Declare una zona horaria IANA reconocida.")
        dates = [inicio + timedelta(days=i) for i in range(1034)]
        calendar = {day: day.strftime("%Y/%m/%d") for day in dates}
        info = dict(metadata, fechas=[d.isoformat() for d in dates],
                    contrato="diario-1034-v1-experimental", zona=zona,
                    fuente_datos=fuente_datos, corte=corte.isoformat(), unidad=unidad)
        return prioritize(archivo.file.read(), k, calendar, info,
                          lambda frame: score_ordered_daily(bundle, frame), daily_window=True)

    # Solo estos recursos públicos: no exponer datos, particiones ni artefactos.
    @app.get("/graficas", include_in_schema=False)
    @app.get("/", include_in_schema=False)
    def panel():
        return FileResponse(Path(__file__).resolve().parent / "index.html")

    @app.get("/demostraciones", include_in_schema=False)
    def demonstrations():
        return FileResponse(Path(__file__).resolve().parent / "demostraciones.html")

    @app.get("/panel_api.js", include_in_schema=False)
    def panel_script():
        return FileResponse(Path(__file__).resolve().parent / "panel_api.js", media_type="text/javascript")

    @app.exception_handler(BatchError)
    async def error_response(request, exc):
        return JSONResponse({"errores": exc.errors}, status_code=exc.status)

    @app.get("/modelo/calendario")
    def calendar():
        return metadata

    @app.post("/priorizaciones")
    async def post(request: Request):
        if request.headers.get("content-type", "").split(";")[0].strip().lower() != "multipart/form-data":
            reject("CSV_FORMATO", "Se requiere multipart/form-data.", status=400)
        try:
            async with request.form() as form:
                ks = form.getlist("k")
                if len(ks) != 1 or not isinstance(ks[0], str) or not re.fullmatch("[0-9]+", ks[0]) or not ks[0].strip("0"):
                    reject("CUPO_INVALIDO", "Indique un entero positivo una sola vez.", column="k")
                files = form.getlist("archivo")
                if set(form) != {"archivo","k"} or len(files) != 1 or not isinstance(files[0], UploadFile):
                    reject("CSV_FORMATO", "Se requiere un archivo CSV.", status=400)
                payload = await files[0].read()
        except HTTPException as exc:
            reject("CSV_FORMATO", str(exc.detail), status=400)
        return await run_in_threadpool(prioritize, payload, int(ks[0]), days, metadata, lambda frame: scorer(bundle, frame))

    return app
