"""Auditoría acotada del prefijo LCL y de dos convenciones de sello horario."""
import argparse
import csv
import json
from collections import Counter, defaultdict
from datetime import date, datetime, timedelta
from decimal import Decimal, InvalidOperation
from itertools import islice
from pathlib import Path


def prepare(source, output):
    # Semana invernal londinense: sin transición de reloj, 48 intervalos por día.
    days = [date(2013, 2, 1) + timedelta(days=i) for i in range(7)]
    meters = []
    slots = defaultdict(list)
    read = selected = 0
    with source.open(encoding="utf-8-sig", newline="") as f:
        reader = csv.reader(f)
        if [s.strip() for s in next(reader)] != ["LCLid", "stdorToU", "DateTime", "KWH/hh (per half hour)"]:
            raise ValueError("Esquema LCL inesperado")
        for meter, _, stamp, token in islice(reader, 100_000):
            read += 1
            if meter not in meters and len(meters) < 2:
                meters.append(meter)
            if meter not in meters:
                continue
            t = datetime.fromisoformat(stamp)
            if days[0] <= t.date() <= days[-1] or t == datetime.combine(days[-1] + timedelta(days=1), datetime.min.time()):
                slots[meter, t].append(token.strip())
                selected += 1
    audit = dict(archivo=source.name, bytes=source.stat().st_size, filas_prefijo=read,
                 filas_seleccionadas=selected, filas_fuera_seleccion=read-selected,
                 estado="VENTANA_INVALIDA", dias_ventana=len(days), detalle=[])
    rows = []
    for meter in meters:
        totals = []
        for day in days:
            midnight = datetime.combine(day, datetime.min.time())
            for convention, offset in (("inicio", 0), ("fin", 1)):
                errors = Counter()
                total = Decimal(0)
                for i in range(48):
                    entries = slots.get((meter, midnight + timedelta(minutes=30*(i+offset))), [])
                    if not entries:
                        errors["intervalo_ausente"] += 1
                    elif len(entries) > 1:
                        errors["intervalo_duplicado"] += 1
                    else:
                        try:
                            value = Decimal(entries[0])
                            if not value.is_finite() or value < 0:
                                raise InvalidOperation
                            total += value
                        except InvalidOperation:
                            errors["valor_invalido_o_nulo"] += 1
                for (key, stamp), entries in slots.items():
                    if key == meter and stamp.date() == day and (stamp.minute not in (0, 30) or stamp.second or stamp.microsecond):
                        errors["fuera_de_rejilla"] += len(entries)
                value = None if errors else str(total)
                audit["detalle"].append(dict(id=meter, fecha=str(day), sello=convention,
                                             incidencias=dict(errors), kwh=value))
                if convention == "inicio":
                    totals.append(value)
        rows.append([meter, *totals])
    output.mkdir(parents=True, exist_ok=False)
    with (output / "diario_provisional.csv").open("w", encoding="utf-8", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["CONS_NO", *(d.strftime("%Y/%m/%d") for d in days)])
        writer.writerows(rows)
    (output / "auditoria.json").write_text(json.dumps(audit, ensure_ascii=False, indent=2), encoding="utf-8")
    return audit


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archivo", type=Path)
    parser.add_argument("salida", type=Path)
    args = parser.parse_args()
    report = prepare(args.archivo, args.salida)
    print(report["estado"], report["filas_prefijo"], report["filas_seleccionadas"])
