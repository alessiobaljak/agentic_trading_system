"""Scrive in varianti.csv le 4 versioni della prova 191 non calcolate perché il controllo 1 non è superato."""
import csv, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
QUI = Path(__file__).parent
codice = hashlib.sha1(b"".join((QUI / f"{n}.py").read_bytes() for n in ("scarica", "eventi", "dati", "controlli"))).hexdigest()[:10]
with (QUI / "varianti.csv").open("a", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    if f.tell() == 0:
        w.writerow("ora_utc prova variante parametri impronta_parametri scala_di_tempo impronta_codice seme decisioni misure esito note".split())
    for v, par in (("V0", {"N": 30}), ("V1", {"N": 60}), ("V2", {"N": 10}), ("V3", {"N": 30, "controvalore_max": 20e6})):
        s = json.dumps(par)
        w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "191", v, s, hashlib.sha1(s.encode()).hexdigest()[:10], "eventi; conto giornaliero",
                    codice, 191, 767, "{}", "non calcolata", "controllo 1 non superato: 36 su 50 (servono 47); copertura 2016 sotto 40 (26)"])
