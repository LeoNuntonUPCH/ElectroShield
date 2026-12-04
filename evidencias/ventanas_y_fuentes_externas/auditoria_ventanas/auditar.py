"""Auditoría agregada de elegibilidad temporal SGCC; no entrena ni puntúa."""
from __future__ import annotations

import hashlib
import argparse
import json
import math
import sys
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from train_model import DATA, PARTITIONS, load_data, exclude_empty_series  # noqa: E402

DURATIONS = (90, 365)
COVERAGES = (0.80, 0.90, 0.95)
# Cortes trimestrales más el cierre del periodo disponible. Ventanas terminan
# en fechas reproducibles; los intervalos son inclusivos y respetan calendario.
CUTS = tuple(date.fromisoformat(x) for x in (
    "2014-12-31", "2015-03-31", "2015-06-30", "2015-09-30",
    "2015-12-31", "2016-03-31", "2016-06-30", "2016-09-30", "2016-10-31",
))


def sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def counts(labels: pd.Series, groups: pd.Series, mask: pd.Series) -> dict:
    out = {}
    for split in ("train", "validation", "test"):
        selected = mask & groups.eq(split)
        out[f"{split}_elegibles"] = int(selected.sum())
        out[f"{split}_FLAG1"] = int((selected & labels.eq(1)).sum())
        out[f"{split}_FLAG0"] = int((selected & labels.eq(0)).sum())
    out["elegibles"] = int(mask.sum())
    out["FLAG1"] = int((mask & labels.eq(1)).sum())
    out["FLAG0"] = int((mask & labels.eq(0)).sum())
    out["excluidos"] = int((~mask).sum())
    out["excluidos_FLAG1"] = int((~mask & labels.eq(1)).sum())
    out["excluidos_FLAG0"] = int((~mask & labels.eq(0)).sum())
    return out


def missing_reading_breakdown(values: pd.DataFrame | None, period: list[date],
                              calendar: dict[date, str], calendar_complete: bool):
    """Return per-date missing cell counts, or unavailable for an incomplete calendar."""
    if not calendar_complete:
        return None, None
    by_date = {d.isoformat(): int(values[calendar[d]].isna().sum())
               for d in period if values[calendar[d]].isna().any()}
    return len(by_date), json.dumps(by_date, separators=(",", ":"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--data", type=Path, default=DATA,
                        help="CSV SGCC original obtenido o proporcionado con autorización")
    parser.add_argument("--partitions", type=Path, default=PARTITIONS,
                        help="CSV de particiones acordadas")
    parser.add_argument("--output-dir", type=Path, required=True,
                        help="carpeta NUEVA; debe no existir para preservar evidencia")
    args = parser.parse_args()
    out_dir = args.output_dir.resolve()
    if out_dir.exists():
        raise FileExistsError(f"La carpeta de salida ya existe; elija una carpeta nueva: {out_dir}")
    out_dir.mkdir(parents=True)

    raw, labels, groups = load_data(filepath=args.data, partitions_path=args.partitions)
    raw, labels, groups, empty = exclude_empty_series(raw, labels, groups)
    calendar = {pd.Timestamp(c).date(): c for c in raw.columns}
    # load_data already returns chronologically sorted columns; this assert
    # protects the audit if the loader contract changes.
    assert list(calendar) == sorted(calendar)
    rows, cohort_rows, windows = [], [], {}
    for cut in CUTS:
        for days in DURATIONS:
            start = cut - timedelta(days=days - 1)
            period = [start + timedelta(days=i) for i in range(days)]
            absent_dates = [d for d in period if d not in calendar]
            key = (days, cut)
            if absent_dates:
                # The full civil window cannot be represented without inventing
                # readings. Record an explicit unavailable window, not zero fill.
                observed_mask = pd.Series(False, index=raw.index)
                endpoint_mask = observed_mask
                half_masks = [observed_mask, observed_mask]
                window = {"valid_calendar": False, "mask": observed_mask}
                missing_readings = None
                missing_days_count, missing_by_date_json = missing_reading_breakdown(
                    None, period, calendar, calendar_complete=False)
            else:
                cols = [calendar[d] for d in period]
                values = raw.loc[:, cols]
                n_left = days // 2
                halves = [values.iloc[:, :n_left], values.iloc[:, n_left:]]
                half_masks = [h.notna().sum(axis=1) for h in halves]
                endpoint_mask = values.iloc[:, 0].notna() & values.iloc[:, -1].notna()
                observed_mask = endpoint_mask
                window = {"valid_calendar": True, "mask": None,
                          "half_counts": half_masks, "endpoints": endpoint_mask,
                          "start": start, "end": cut, "missing_dates": []}
                missing_readings = int(values.isna().to_numpy().sum())
                missing_days_count, missing_by_date_json = missing_reading_breakdown(
                    values, period, calendar, calendar_complete=True)
            windows[key] = window
            for threshold in COVERAGES:
                if absent_dates:
                    eligible = pd.Series(False, index=raw.index)
                    reason = pd.Series("fecha_calendario_sin_columna", index=raw.index)
                else:
                    mins = [math.ceil(threshold * len(h.columns)) for h in [values.iloc[:, :days//2], values.iloc[:, days//2:]]]
                    endpoint_bad = ~endpoint_mask
                    half_bad = (half_masks[0] < mins[0]) | (half_masks[1] < mins[1])
                    eligible = endpoint_mask & ~half_bad
                    reason = pd.Series("elegible", index=raw.index)
                    reason.loc[endpoint_bad] = "extremo_sin_lectura"
                    reason.loc[~endpoint_bad & half_bad] = "cobertura_insuficiente_en_mitad"
                row = dict(duracion_dias=days, fecha_corte=cut.isoformat(), fecha_inicio=start.isoformat(),
                           periodo=f"{start.isoformat()} a {cut.isoformat()}", cobertura_minima=threshold,
                           dias_primera_mitad=days//2, dias_segunda_mitad=days-days//2,
                           min_observados_primera=math.ceil(threshold*(days//2)),
                           min_observados_segunda=math.ceil(threshold*(days-days//2)),
                           calendario_completo=not bool(absent_dates),
                           fechas_calendario_ausentes=";".join(d.isoformat() for d in absent_dates),
                           lecturas_ausentes_en_ventana=missing_readings,
                           dias_con_alguna_lectura_ausente=missing_days_count,
                           lecturas_ausentes_por_fecha=missing_by_date_json,
                           ventana_periodo="trimestre/cierre anual" if cut.month in (3,6,9,12) and cut.day in (30,31) else "cierre del periodo SGCC")
                row.update(counts(labels, groups, eligible))
                for why in ("extremo_sin_lectura", "cobertura_insuficiente_en_mitad", "fecha_calendario_sin_columna"):
                    row[f"excluidos_{why}"] = int((~eligible & reason.eq(why)).sum())
                row["estado"] = "ventana_calendario_incompleta" if absent_dates else "auditada"
                rows.append(row)
                windows[key, threshold] = {"mask": eligible, "reason": reason}
        # Cohort overlap within the same cutoff and same sensitivity threshold.
        for threshold in COVERAGES:
            m90 = windows[(90, cut), threshold]["mask"]
            m365 = windows[(365, cut), threshold]["mask"]
            both, only90, only365 = m90 & m365, m90 & ~m365, m365 & ~m90
            c = dict(fecha_corte=cut.isoformat(), cobertura_minima=threshold,
                     elegibles_90=int(m90.sum()), elegibles_365=int(m365.sum()),
                     elegibles_ambas=int(both.sum()), solo_90=int(only90.sum()), solo_365=int(only365.sum()))
            for label, mask in (("ambas", both), ("solo_90", only90), ("solo_365", only365), ("90", m90), ("365", m365)):
                n = int(mask.sum()); pos = int((mask & labels.eq(1)).sum())
                c[f"{label}_FLAG1"] = pos
                c[f"{label}_FLAG0"] = n-pos
                c[f"{label}_proporcion_FLAG1"] = pos/n if n else None
            for split in ("train", "validation", "test"):
                c[f"ambas_{split}"] = int((both & groups.eq(split)).sum())
            cohort_rows.append(c)

    summary = pd.DataFrame(rows)
    cohorts = pd.DataFrame(cohort_rows)
    incomplete = summary[summary.estado.eq("ventana_calendario_incompleta")]
    if len(incomplete) != 12 or summary.loc[incomplete.index, "lecturas_ausentes_por_fecha"].notna().any():
        raise AssertionError("Las 12 filas de calendario incompleto deben tener desglose no disponible")
    summary.to_csv(out_dir / "resumen_elegibilidad.csv", index=False)
    cohorts.to_csv(out_dir / "comparacion_cohortes.csv", index=False)
    metadata = {
        "datos_sha256": sha256(args.data), "particiones_sha256": sha256(args.partitions),
        "filas_con_lecturas": int(len(raw)), "series_vacias_excluidas": int(len(empty)),
        "duraciones": DURATIONS, "coberturas": COVERAGES,
        "cortes": [c.isoformat() for c in CUTS],
        "python_version": sys.version.split()[0],
        "pandas_version": pd.__version__,
        "conteos_son_elegibilidad_no_metricas": True,
        "test_incluido_solo_para_desglose_descriptivo_no_seleccion": True,
    }
    (out_dir / "metadatos.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Filas auditadas: {len(raw):,}; cortes: {len(CUTS)}; filas resumen: {len(rows)}; comparaciones: {len(cohort_rows)}")
    print(f"Archivos escritos en {out_dir}")


if __name__ == "__main__":
    main()
