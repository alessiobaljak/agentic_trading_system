"""Prova 321: controlli dei dati prima di ogni rendimento, nomi da rivedere a mano, ripiego per le aste mancanti.
Uso: python3 -m stock.ricerca.prova_321.controlli dati | nomi | ripiego"""
import json, sys, warnings
import numpy as np, pandas as pd
from stock.ricerca.prova_321.comune import *

warnings.filterwarnings("ignore")


def nuovi_di(g):
    e = leggi_elenco(g)
    return e[(e.t.dt.normalize() == g) & (e.t >= g + pd.Timedelta("09:30:00"))].groupby("sym").t.min()


def dati():
    S = sedute(); senza = [g for g in S if leggi_elenco(g) is None]
    fuori = dict(sedute=len(S), senza_file=len(senza), giorni_senza=[str(g.date()) for g in senza][:60])
    l = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("legame_*.parquet"))])
    fuori["legame_per_anno"] = {int(a): dict(casi=int(len(x)), senza_prezzi=int((~x.barre).sum())) for a, x in l.groupby(l.g.dt.year)}
    c = pd.concat([pd.read_parquet(f) for f in sorted(D.glob("cand_*.parquet"))])
    casi = []
    for g, x in c.groupby("g"):
        n = nuovi_di(g)
        for r in x[x.sym.isin(n.index)].itertuples():
            casi.append((g, r.sym, r.pc, n[r.sym]))
    casi = pd.DataFrame(casi, columns=["g", "sym", "pc", "t"])
    nomi = {}
    for g in sorted(set(casi.g)):
        e = leggi_elenco(g); nomi.update(dict(zip(e.sym, e.nome)))
    casi = casi[[not motivo_fuori(s, nomi.get(s, "")) for s in casi.sym]]
    z = casi.sample(100, random_state=321); ok, det = 0, []
    for r in z.itertuples():
        fine = (r.t.floor("min")).strftime("%H:%M:00")
        L = pagine("/v2/stocks/bars", [r.sym], dict(timeframe="1Min", start=utc(r.g, "09:30"), end=utc(r.g, fine), adjustment="raw", feed="sip", asof=f"{r.g:%Y-%m-%d}"), "bars")
        m = min((x["l"] for _, x in L), default=np.nan)
        torna = bool(m <= 0.9 * r.pc + 0.005); ok += torna
        det.append((str(r.g.date()), r.sym, r.pc, m, str(r.t.time()), torna))
    pd.DataFrame(det, columns=["giorno", "simbolo", "chiusura_ieri", "minimo_fino_allo_scatto", "ora", "torna"]).to_csv(P / "controllo_minimi.csv", index=False)
    fuori["casi_con_scatto_nell_universo"] = int(len(casi)); fuori["minimi_che_tornano_su_100"] = int(ok)
    (P / "controlli.json").write_text(json.dumps(fuori, indent=1))
    print(json.dumps({k: v for k, v in fuori.items() if k != "giorni_senza"}))


def nomi():
    """Nomi dei titoli dei due gruppi (anche dopo le esclusioni): quelli che puzzano di fondo o di titolo non ordinario e non sono stati tolti."""
    d = pd.read_parquet(D / "tmp" / "giorni.parquet"); S = set(d.sym[d.gruppo != "iwm"])
    n = {}
    for g in sedute():
        e = leggi_elenco(g)
        if e is not None:
            n.update(dict(zip(e.sym, e.nome)))
    al = nomi_alpaca()
    t = pd.DataFrame([(s, n.get(s, ""), al.get(s, ""), int((d.sym == s).sum())) for s in sorted(S)], columns=["simbolo", "nome_elenco", "nome_alpaca", "volte"])
    t.to_csv(D / "tmp" / "nomi_nei_gruppi.csv", index=False)
    import re
    q = re.compile(r"shares|trust|bull|bear|\b[23]x\b|ultra|short|inverse|volatility|vix|leverag|acquisition|depos|\bdep\b|capital corp|income", re.I)
    z = t[[bool(q.search(x.nome_elenco + " " + str(x.nome_alpaca))) for x in t.itertuples()]]
    z.to_csv(D / "tmp" / "nomi_sospetti.csv", index=False)
    print("titoli nei gruppi", len(t), "sospetti", len(z))


def ripiego():
    """Dove manca l'asta di chiusura: chiusura della barra giornaliera grezza di quel giorno."""
    m = pd.read_csv(D / "tmp" / "senza_asta.csv", parse_dates=["g"], keep_default_na=False); R = []
    for g, x in m.groupby("g"):
        L = pagine("/v2/stocks/bars", sorted(x.sym), dict(timeframe="1Day", start=f"{g:%Y-%m-%d}", end=f"{g:%Y-%m-%d}", adjustment="raw", feed="sip", asof=f"{g:%Y-%m-%d}"), "bars")
        R += [(g, s, b["c"]) for s, b in L]
    pd.DataFrame(R, columns=["g", "sym", "c"]).to_parquet(D / "ripiego.parquet", index=False)
    print("senza asta", len(m), "ripiego trovato", len(R))


if __name__ == "__main__":
    {"dati": dati, "nomi": nomi, "ripiego": ripiego}[sys.argv[1]]()
