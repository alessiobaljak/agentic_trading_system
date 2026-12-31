"""Prova 267: controllo di 10 casi (prezzo di collocamento contro prima barra, cambio di azioni) e delle serie che finiscono prima del 31/12/2024.
Uso: python3 -m stock.ricerca.prova_267.controllo_a_mano  ->  dati/p267/controllo.txt"""
import re
from pathlib import Path
import pandas as pd
from stock.ricerca.prova_267.completamento import testo
from stock.ricerca.prova_267.elenco import D, depositi
from stock.ricerca.prova_267.prezzi import asof_di, barre

QUI = Path(__file__).parent
DIECI = [("HONE", "2016-06-30"), ("HONE", "2019-08-14"), ("FFBW", "2020-01-16"), ("BCOW", "2021-07-14"), ("TCBS", "2021-07-15"),
         ("RBKB", "2019-02-07"), ("AFBI", "2021-01-25"), ("EBC", "2020-10-15"), ("PCSB", "2017-04-21"), ("NBBK", "2023-12-27")]


def frasi(t, p, n=2, largo=170):
    return " // ".join(t[max(0, m.start() - largo):m.end() + largo] for m in list(re.finditer(p, t, re.I))[:n])


def main():
    e = pd.read_csv(QUI / "eventi.csv")
    e = e[e.quotata & e.simbolo.notna()]
    cand = pd.read_csv(D / "candidati.csv").set_index("cik")
    out = ["# dieci casi"]
    for sim, con in DIECI:
        x = e[(e.simbolo == sim) & (e.conclusione == con)].iloc[0]
        a = asof_di(con)
        r, t = barre(sim, "raw", a), barre(sim, "all", a)
        g = pd.Timestamp(con)
        w = r.loc[g - pd.Timedelta(days=6):g + pd.Timedelta(days=6)]
        out.append(f"## {sim} {x.nome} 8-K {con} serie dal {r.index.min().date()}")
        out.append("  barre grezza/corretta: " + " ".join(f"{i:%m-%d} {y.Open}-{y.Close}/{t.Close.get(i)}" for i, y in w.iterrows()))
        ks = [d for d in depositi(x.cik)["depositi"] if d["form"].startswith("8-K") and abs((pd.Timestamp(d["filingDate"]) - g).days) <= 12]
        for d in ks:
            tt = testo(x.cik, d["accessionNumber"])
            f = frasi(tt, r"exchange ratio|converted into (the right to receive )?[\d.]+", 1) + " || " + frasi(tt, r"\$10\.00 per share", 1, 90)
            if len(f) > 6:
                out.append(f"  {d['filingDate']}: {f[:600]}")
                break
    out.append("# serie che finiscono prima del 31/12/2024")
    for x in e.itertuples():
        r = barre(x.simbolo, "raw", asof_di(x.conclusione))
        if len(r) == 0 or r.index.max() >= pd.Timestamp("2024-12-30"):
            continue
        u = r.index.max()
        j = depositi(x.cik)
        out.append(f"## {x.simbolo} {x.cik} {x.conclusione} ultima {u.date()} chiusura {r.Close.iloc[-1]} vol {r.Volume.iloc[-5:].tolist()}")
        ks = [d for d in j["depositi"] if d["form"].startswith(("8-K", "25", "15")) and -20 <= (pd.Timestamp(d["filingDate"]) - u).days <= 45]
        for d in ks:
            riga = f"  {d['filingDate']} {d['form']} {d['items']}"
            if d["form"].startswith("8-K") and re.search(r"2\.01|3\.01|5\.01", d["items"] or ""):
                riga += " :: " + frasi(testo(x.cik, d["accessionNumber"]), r"(merger|acquisition)[^.]{0,120}(completed|effective|consummat)|completed (the|its) (previously announced )?(merger|acquisition|sale)|delist", 1, 120)[:330]
            out.append(riga)
    (D / "controllo.txt").write_text("\n".join(out), encoding="utf-8")
    print(len(out))


if __name__ == "__main__":
    main()
