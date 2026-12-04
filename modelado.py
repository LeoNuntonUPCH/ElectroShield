"""Etapa 3. Ejecutar desde cualquier directorio."""
import hashlib
import json
import platform
from importlib.metadata import version
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.ensemble import IsolationForest
from sklearn.metrics import average_precision_score, roc_auc_score
from sklearn.model_selection import train_test_split
from train_model import DATA, PARTITIONS, ROOT, exclude_empty_series, extract_features, load_data

OUT = ROOT / "evidencias" / "modelo_historico"
SEED = 42
FAMILIES = ["caida", "isolation", "lightgbm", "hibrido"]


def fit_bundle(kind, n, x, y):
    medians = x.median()
    assert medians.notna().all()
    z = x.fillna(medians)
    bundle = dict(kind=kind, medians=medians, dates=dates, iso=None, clf=None)
    if kind in ("isolation", "hibrido"):
        forest = IsolationForest(n_estimators=n if kind == "isolation" else 100,
                                 random_state=SEED, n_jobs=1)
        forest.fit(z)
        bundle["iso"] = forest
        z = z.assign(anomaly_score=-forest.score_samples(z))
    if kind in ("lightgbm", "hibrido"):
        model = LGBMClassifier(n_estimators=n, learning_rate=0.05, class_weight="balanced",
                               random_state=SEED, n_jobs=1, verbosity=-1)
        model.fit(z, y)
        bundle["clf"] = model
    return bundle


def _calendar(columns):
    from datetime import date
    import re

    result = {}
    for name in columns:
        if not isinstance(name, str) or not re.fullmatch(r"[0-9]{4}/[0-9]{1,2}/[0-9]{1,2}", name):
            raise ValueError(f"Nombre de fecha inválido: {name}")
        day = date(*map(int, name.split("/")))
        if day in result:
            raise ValueError(f"Fecha duplicada: {name}")
        result[day] = name
    return result


def score(bundle, readings):
    """Puntúa curvas elegibles tras validar el calendario del modelo."""
    expected = _calendar(bundle.get("dates", []))
    actual = _calendar(readings.columns)
    if len(expected) < 2 or actual.keys() != expected.keys():
        raise ValueError("Las fechas de entrada no coinciden con el calendario del modelo")
    ordered = readings.loc[:, [actual[day] for day in sorted(expected)]]
    return score_ordered_daily(bundle, ordered)


def score_ordered_daily(bundle, ordered):
    """Entrada interna: calendario y orden ya validados por el contrato elegido."""
    if ordered.isna().all(axis=1).any():
        raise ValueError("Datos insuficientes: serie sin lecturas")
    return _score_features(bundle, extract_features(ordered))


def _score_features(bundle, x):
    z = x[bundle["medians"].index].fillna(bundle["medians"])
    if bundle["kind"] == "caida":
        return 1 - z.ratio_caida.to_numpy()
    if bundle["iso"] is not None:
        anomaly = -bundle["iso"].score_samples(z)
        if bundle["clf"] is None:
            return anomaly
        z = z.assign(anomaly_score=anomaly)
    return bundle["clf"].predict_proba(z)[:, 1]


if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    raw, y, group, exc = exclude_empty_series(*load_data())
    dates = list(raw.columns)
    assert pd.to_datetime(dates, format="%Y/%m/%d").is_monotonic_increasing
    assert raw.index.is_unique and raw.index.equals(group.index) and raw.index.equals(y.index)
    assert len(exc) == 5 and group.value_counts().to_dict() == dict(train=29656, validation=6354, test=6357)
    eligible = group.ne("test")
    x = extract_features(raw.loc[eligible])
    assert "FLAG" not in x and "CONS_NO" not in x
    train = group.index[group.eq("train")]
    val = group.index[group.eq("validation")]
    inner, hold = train_test_split(train, test_size=.2, stratify=y.loc[train], random_state=SEED)
    assert set(inner).isdisjoint(hold) and set(train).isdisjoint(val)
    versions = {p:version(p) for p in ("numpy","pandas","scikit-learn","lightgbm","joblib","scipy","threadpoolctl","narwhals","cloudpickle")}
    (OUT/"requirements.txt").write_text("\n".join(f"{p}=={v}" for p,v in versions.items())+"\n")
    log = dict(responsable="Codex (ejecución para ElectroShield)", fecha="2026-12-02",
               python=platform.python_version(), versiones=versions, semilla=SEED, caracteristicas=list(x),
               hashes={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (DATA,PARTITIONS,Path(__file__),ROOT/"train_model.py")},
               archivos=["corridas.json","validacion.csv","seleccion.joblib","requirements.txt"], corridas=[])
    scores = pd.DataFrame(index=val)
    best = -1
    for kind in FAMILIES:
        internal = []
        for n in ([None] if kind=="caida" else [100,150]):
            b = fit_bundle(kind,n,x.loc[inner],y.loc[inner])
            value = average_precision_score(y.loc[hold],_score_features(b,x.loc[hold]))
            internal.append((n,value))
            log["corridas"].append(dict(familia=kind, division="interna_train", arboles=n, AP=value))
        n = max(internal,key=lambda entry:entry[1])[0]
        b = fit_bundle(kind,n,x.loc[train],y.loc[train])
        s = _score_features(b,x.loc[val])
        ap = average_precision_score(y.loc[val],s)
        scores[kind] = s
        log["corridas"].append(dict(familia=kind,division="validation",arboles=n,AP=ap,
            ROC_AUC=roc_auc_score(y.loc[val],s), parametros={k:b[k].get_params() for k in ("clf","iso") if b[k] is not None}))
        print(kind,n,ap,flush=True)
        if ap > best:
            best = ap
            log["seleccion"] = kind
            joblib.dump(b,OUT/"seleccion.joblib")
    scores.to_csv(OUT/"validacion.csv")
    saved = joblib.load(OUT/"seleccion.joblib")
    np.testing.assert_array_equal(score(saved,raw.loc[val]),scores[log["seleccion"]])
    (OUT/"corridas.json").write_text(json.dumps(log,indent=2),encoding="utf8")
