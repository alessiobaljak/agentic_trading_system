"""Prova 191 bis: giudizi dei controlli 1 e 2 (letti da chi ha eseguito la prova) e controllo 3. Nessun rendimento.
Uso: python3 -m stock.ricerca.prova_191.bis_controlli"""
import csv, hashlib, json
from datetime import datetime, timezone
import numpy as np
import pandas as pd
from stock.ricerca.prova_191 import bis_dati as B, bis_eventi as E
from stock.ricerca.prova_191.controlli import calendario, entrata
from stock.ricerca.prova_191.scarica import QUI

RIS = E.RIS
ERR1 = {4: "31/12/2019 è la fine di un incarico di consulenza, non una decisione", 8: "31/12/2022 è una scadenza di un finanziamento, non una decisione",
        43: "30/9/2018 è la formula di un contratto sulle tasse PDUFA, non una decisione"}
ERR_R = {9: "due farmaci diversi (pembrolizumab e sugammadex)", 10: "due farmaci diversi (Cotempla e NT-0201)", 14: "due farmaci diversi (IDP-118 e IDP-122)",
         17: "due farmaci diversi (KarXT e nivolumab sottocute)"}
ERR_C = {11: "è la stessa decisione rinviata di un mese (Ryanodex, COVID)", 25: "è la stessa decisione rinviata di due mesi (Bivigam)"}


def giudizi(nome, errori, soglia):
    c = pd.read_csv(RIS / f"{nome}.csv"); c.insert(0, "n", range(1, len(c) + 1))
    c["giusta"] = ~c.n.isin(list(errori)); c["motivo"] = c.n.map(errori).fillna("")
    c.to_csv(RIS / f"{nome}_giudizi.csv", index=False)
    ok = int(c.giusta.sum()); print(nome, ok, "su", len(c), f"= {ok / len(c):.0%}", "SUPERATO" if ok / len(c) >= soglia else "NON superato")
    return ok, len(c)


def conteggi():
    cal = calendario(); t = B.con_simbolo(); ch = B.chiavi().set_index(["cik", "simbolo"])["asof"]; R = []
    assert t.noto.max() < pd.Timestamp("2025-01-01")
    for x in t[(t.data >= "2017-01-01") & (t.data <= "2024-12-31")].itertuples():
        r = {"id": x.id, "anno": x.data.year, "simbolo": x.simbolo, "con_simbolo": isinstance(x.simbolo, str) and x.simbolo != "", "con_prezzo": False,
             "entrata": "", "nell_universo": False, "sotto_20m": False, "uscita_dalla_borsa": False}
        e = entrata(cal, json.loads(x.storia), 30)
        if r["con_simbolo"]:
            p = pd.read_csv(B.B / f"{x.simbolo}_{ch[(x.cik, x.simbolo)]}_raw.csv.gz", parse_dates=["g"])
            assert not len(p) or p.g.max() <= pd.Timestamp("2024-12-31")
            if len(p):
                r["uscita_dalla_borsa"] = bool(p.g.max() < pd.Timestamp("2024-12-20"))
                i = e[0] if e else int(cal.searchsorted(x.data)) - 30
                r["con_prezzo"] = bool(((p.g >= cal[max(0, i - 5)]) & (p.g <= cal[min(len(cal) - 1, i + 5)])).any())
                if e:
                    prima = p[p.g < cal[e[0]]].tail(20); r["entrata"] = str(cal[e[0]].date())
                    assert cal[e[0]] + pd.Timedelta(16, "h") > x.noto, "entrata prima dell'annuncio"
                    if len(prima) == 20 and prima.g.iloc[-1] == cal[e[0] - 1] and (p.g == cal[e[0]]).any():
                        med = float(np.median(prima.c * prima.v))
                        r["nell_universo"] = bool(prima.c.iloc[-1] >= 5 and med >= 2e6); r["sotto_20m"] = bool(r["nell_universo"] and med < 2e7)
        R.append(r)
    r = pd.DataFrame(R); r.to_csv(RIS / "controllo3_decisioni.csv", index=False)
    a = r.groupby("anno").agg(decisioni=("id", "size"), senza_simbolo=("con_simbolo", lambda s: int((~s).sum())), con_prezzo=("con_prezzo", "sum"),
                              nell_universo=("nell_universo", "sum"), sotto_20m=("sotto_20m", "sum"), di_societa_uscite=("uscita_dalla_borsa", "sum"))
    a.to_csv(RIS / "controllo3_per_anno.csv"); print(a.to_string())
    print("con prezzo", int(r.con_prezzo.sum()), "su", len(r), f"= {r.con_prezzo.mean():.1%}; universo {int(r.nell_universo.sum())}; anni sotto 40:", list(a.index[a.nell_universo < 40]),
          "; entrate", int((r.entrata != "").sum()))


def registra():
    f = QUI / "varianti.csv"
    codice = hashlib.sha1(b"".join((QUI / f"{n}.py").read_bytes() for n in ("bis_eventi", "bis_dati", "bis_controlli", "eventi"))).hexdigest()[:10]
    with f.open("a", newline="", encoding="utf-8") as g:
        w = csv.writer(g)
        for v, par in (("V0", {"N": 30}), ("V1", {"N": 60}), ("V2", {"N": 10}), ("V3", {"N": 30, "controvalore_max": 20e6})):
            s = json.dumps(par)
            w.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"), "191bis", v, s, hashlib.sha1(s.encode()).hexdigest()[:10], "eventi; conto giornaliero",
                        codice, 1911, 850, "{}", "non calcolata", "controllo 2 non superato: rinvii giusti 21 su 25 (serve 90%); famiglia chiusa"])


if __name__ == "__main__":
    giudizi("campione50", ERR1, .94); giudizi("campione_rinvii", ERR_R, .90); giudizi("campione_coppie", ERR_C, .90); conteggi(); registra()
