"""Prova 209: controlli 2 e 3, ora dei depositi, esito del controllo 1 e registro delle 4 versioni (fermate). Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_209.chiusura"""
import csv, hashlib, json
from datetime import datetime, timezone
from pathlib import Path
import pandas as pd
from stock.ricerca import vault
from stock.ricerca.prova_209 import eventi as V

QUI = Path(__file__).parent; RIS = V.RIS
VERSIONI = {"V0": dict(entrata="seduta dopo il deposito", uscita="252 sedute"), "V1": dict(entrata="seduta dopo il deposito", uscita="63 sedute"),
            "V2": dict(entrata="seduta dopo il deposito", uscita="giorno del frazionamento"), "V3": dict(entrata="giorno del frazionamento", uscita="252 sedute")}
NON_PRIMI = {"SSNC": "proxy PRE 14A del 6/4/2016: voto per permettere un possibile 2 per 1", "MCHP": "proxy PRE 14A del 17/6/2021", "DXCM": "proxy PRE 14A del 25/3/2022",
             "GME": "8-K del 31/3/2022 (senza rapporto)"}


def main():
    cal = V.calendario(); o = pd.read_csv(RIS / "eventi_operabili.csv"); ok = o[o.stato == "ok"].copy()
    c = pd.read_csv(RIS / "lettura25_campione.csv"); c["primo"] = ~c.sim.isin(NON_PRIMI) | ~c.deposito.str[:4].isin(["2016", "2021", "2022"])
    c["nota"] = [NON_PRIMI[s] if not p else "" for s, p in zip(c.sim, c.primo)]; c.to_csv(RIS / "lettura25_esito.csv", index=False)
    # controllo 2: operazioni V0 (una società già in portafoglio non si ricompra) e anni con una posizione
    presi, fine = [], {}
    for r in ok.sort_values("entrata").itertuples():
        i = int(cal.searchsorted(pd.Timestamp(r.entrata)))
        if i < fine.get(r.sim, -1): continue
        fine[r.sim] = i + 252; presi.append((i, min(i + 252, len(cal) - 1)))
    anni = sorted({a for i, x in presi for a in range(cal[i].year, cal[x].year + 1)})
    # controllo 3
    c3 = bool((pd.to_datetime(ok.entrata) > pd.to_datetime(ok.deposito)).all() and max(ok.entrata.max(), ok.deposito.max(), ok.frazionamento.max()) <= str(vault.FINE_SVILUPPO.date()))
    d = pd.read_parquet(V.DATI / "p184" / "depositi.parquet", columns=["cik", "acc", "utc"]).drop_duplicates("acc")
    j = ok.merge(d, left_on="adsh", right_on="acc", how="left"); j = j[j.utc.notna()]
    ny = j.utc.dt.tz_localize("UTC").dt.tz_convert("America/New_York")
    out = dict(controllo_1=dict(campione=len(c), primi=int(c.primo.sum()), soglia=22, passa=bool(c.primo.sum() >= 22)),
               controllo_2=dict(operazioni_V0=len(presi), anni_con_posizione=len(anni), passa=bool(len(presi) >= 70 and len(anni) >= 7)),
               controllo_3=dict(passa=c3), ora_dei_depositi=dict(trovati=len(j), su=len(ok), dopo_le_16=int((ny.dt.hour >= 16).sum()),
               data_diversa_da_file_date=int((ny.dt.strftime("%Y-%m-%d") != j.deposito).sum()), entrata_non_dopo_il_giorno_di_accettazione=int((pd.to_datetime(j.entrata) <= ny.dt.tz_localize(None).dt.normalize()).sum())))
    (RIS / "controlli.json").write_text(json.dumps(out, indent=1))
    f = QUI / "varianti.csv"
    if not f.exists():
        codice = hashlib.sha1(b"".join((QUI / n).read_bytes() for n in ("eventi.py", "operazioni.py", "controllo25.py", "chiusura.py"))).hexdigest()[:10]
        regole = hashlib.sha1((QUI / "REGOLE.md").read_bytes() + (QUI / "AMBIGUITA.md").read_bytes()).hexdigest()[:10]
        with f.open("w", newline="", encoding="utf-8") as g:
            w = csv.writer(g); w.writerow(["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "impronta_regole", "impronta_codice", "seme", "giorni", "operazioni", "misure", "esito", "note"])
            for v, p in VERSIONI.items():
                w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "209", v, json.dumps(p), hashlib.sha1(json.dumps(p, sort_keys=True).encode()).hexdigest()[:10], "1 giorno (eventi)",
                            regole, codice, "nessuno", "", "", "{}", "FERMATA prima dei rendimenti", f"controllo 1: {int(c.primo.sum())} primi annunci su 25, ne servono 22"])
    print(json.dumps(out))


main()
