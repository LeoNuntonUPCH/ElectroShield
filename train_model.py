"""Carga validada y entrenamiento con las particiones acordadas por suministro."""
import csv
from pathlib import Path
import re

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "sgcc_original.csv"
PARTITIONS = ROOT / "evidencias" / "datos_y_procedencia" / "particiones.csv"
GROUPS = {"train", "validation", "test"}


def _read_csv(path, readings=False):
    path = Path(path)
    if not path.is_file():
        raise FileNotFoundError(f"Archivo requerido no encontrado: {path}")
    with path.open(encoding="utf-8-sig", newline="") as source:
        header = next(csv.reader(source), None)
    if not header or len(header) != len(set(header)):
        raise ValueError(f"Encabezado vacío o columnas duplicadas: {path}")
    if readings:
        types = {col: (str if col in {"CONS_NO", "FLAG"} else "float64") for col in header}
        return pd.read_csv(path, dtype=types, keep_default_na=False, na_values=["", " "], encoding="utf-8-sig")
    return pd.read_csv(path, dtype=str, keep_default_na=False, encoding="utf-8-sig")


def _validate_ids_and_flags(frame, name):
    for col in ("CONS_NO", "FLAG"):
        if col not in frame:
            raise ValueError(f"{name}: falta la columna obligatoria {col}")
    frame["CONS_NO"] = frame["CONS_NO"].fillna("").str.strip()
    frame["FLAG"] = frame["FLAG"].fillna("").str.strip()
    if frame["CONS_NO"].eq("").any() or frame["CONS_NO"].duplicated().any():
        raise ValueError(f"{name}: CONS_NO vacío o duplicado")
    if not frame["FLAG"].isin(["0", "1"]).all():
        raise ValueError(f"{name}: FLAG debe contener solo 0 o 1, sin valores vacíos")


def load_data(filepath=DATA, partitions_path=PARTITIONS):
    """Devuelve lecturas cronológicas, etiquetas y particiones alineadas por CONS_NO."""
    df = _read_csv(filepath, readings=True)
    parts = _read_csv(partitions_path)
    if df.empty or parts.empty:
        raise ValueError("Los datos y las particiones deben contener filas")
    _validate_ids_and_flags(df, "Datos")
    _validate_ids_and_flags(parts, "Particiones")
    if set(parts.columns) != {"CONS_NO", "FLAG", "particion"}:
        raise ValueError("Particiones: se requieren exactamente CONS_NO, FLAG y particion")
    parts["particion"] = parts["particion"].str.strip()
    if set(parts["particion"]) != GROUPS:
        raise ValueError("Particiones: se requieren los tres grupos train, validation y test")
    dates = []
    for col in df.columns:
        if col in {"CONS_NO", "FLAG"}:
            continue
        if not re.fullmatch(r"\d{4}/\d{1,2}/\d{1,2}", col):
            raise ValueError(f"Columna de lectura no válida: {col}")
        try:
            date = pd.Timestamp(col)
        except (ValueError, OverflowError) as exc:
            raise ValueError(f"Fecha inválida: {col}") from exc
        dates.append((date, col))
    if len(dates) < 2 or len({date for date, _ in dates}) != len(dates):
        raise ValueError("Se requieren al menos dos fechas distintas, sin duplicados")
    dates.sort()
    columns = [col for _, col in dates]
    raw = df[columns]
    if np.isinf(raw.to_numpy(dtype=float)).any():
        raise ValueError("Las lecturas deben ser finitas o estar vacías")
    df = df.set_index("CONS_NO")
    parts = parts.set_index("CONS_NO")
    if set(df.index) != set(parts.index):
        raise ValueError("Los identificadores de datos y particiones no coinciden exactamente")
    parts = parts.loc[df.index]
    if not df["FLAG"].equals(parts["FLAG"]):
        raise ValueError("FLAG no coincide entre datos y particiones")
    raw.index = df.index
    return raw, df["FLAG"].astype(int), parts["particion"]


def extract_features(raw):
    """Calcula estadísticas con lecturas observadas; no sustituye faltantes por cero."""
    features = pd.DataFrame(index=raw.index)
    features["media_total"] = raw.mean(axis=1)
    features["std_total"] = raw.std(axis=1)
    features["max_consumo"] = raw.max(axis=1)
    features["min_consumo"] = raw.min(axis=1)
    features["dias_cero"] = raw.eq(0).sum(axis=1).where(raw.notna().any(axis=1))
    features["proporcion_faltante"] = raw.isna().mean(axis=1)
    half = raw.shape[1] // 2
    start = raw.iloc[:, :half].mean(axis=1)
    end = raw.iloc[:, half:].mean(axis=1)
    features["ratio_caida"] = end / (start + 1e-5)
    features["coef_variacion"] = features["std_total"] / (features["media_total"] + 1e-5)
    return features.replace([np.inf, -np.inf], np.nan)


def exclude_empty_series(raw, labels, groups):
    """Excluye series sin observaciones tras comprobar su partición; conserva trazabilidad."""
    empty = raw.isna().all(axis=1)
    excluded = pd.DataFrame({"FLAG": labels.loc[empty], "particion": groups.loc[empty]})
    excluded.index.name = "CONS_NO"
    excluded["motivo"] = "sin lecturas observadas"
    raw, labels, groups = raw.loc[~empty], labels.loc[~empty], groups.loc[~empty]
    if set(groups) != GROUPS:
        raise ValueError("La exclusión deja alguna partición sin suministros")
    return raw, labels, groups, excluded


def main():
    import joblib
    import lightgbm as lgb
    from sklearn.ensemble import IsolationForest
    from sklearn.metrics import average_precision_score, classification_report, roc_auc_score

    raw, labels, groups = load_data()
    raw, labels, groups, excluded = exclude_empty_series(raw, labels, groups)
    if not excluded.empty:
        print("Series excluidas por no tener lecturas observadas:")
        print(excluded.to_string())
    features = extract_features(raw)
    train = groups.eq("train")
    test = groups.eq("test")
    medians = features.loc[train].median()
    if medians.isna().any():
        raise ValueError("Una característica no tiene valores observados en entrenamiento")
    features = features.fillna(medians)
    iso_forest = IsolationForest(n_estimators=100, contamination=0.10, random_state=42)
    iso_forest.fit(features.loc[train])
    features["anomaly_score"] = -iso_forest.decision_function(features)
    clf = lgb.LGBMClassifier(n_estimators=150, learning_rate=0.05, class_weight="balanced", random_state=42, verbose=-1)
    clf.fit(features.loc[train], labels.loc[train])
    y_test = labels.loc[test]
    y_probs = clf.predict_proba(features.loc[test])[:, 1]
    print(f"ROC-AUC: {roc_auc_score(y_test, y_probs):.4f}")
    print(f"PR-AUC:  {average_precision_score(y_test, y_probs):.4f}")
    print(classification_report(y_test, (y_probs >= 0.65).astype(int)))
    model_dir = ROOT / "models"
    model_dir.mkdir(exist_ok=True)
    joblib.dump({"iso_forest": iso_forest, "classifier": clf, "feature_medians": medians}, model_dir / "smart_grid_model.joblib")


if __name__ == "__main__":
    main()
