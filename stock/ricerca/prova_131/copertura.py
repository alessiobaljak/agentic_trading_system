"""Prova 131: controllo di copertura, prima di ogni rendimento. Solo conteggi di SPAC trovate contro Ritter (Table 15b, ottobre 2026).
Lancio: python3 /home/user/agentic_trading_system/stock/ricerca/prova_131/copertura.py  (dopo scarica.py)
Scrive risultati/copertura.csv e dati/segmenti.csv."""
import json, sys
from pathlib import Path
import pandas as pd

QUI = Path(__file__).resolve().parent
sys.path.insert(0, str(QUI)); sys.path.insert(0, str(QUI.parents[2]))
import scarica as S

DATI, RIS = QUI / "dati", QUI / "risultati"
RITTER = {2016: 13, 2017: 34, 2018: 46, 2019: 59, 2020: 248, 2021: 613, 2022: 86, 2023: 31, 2024: 57}


def leggi_barre(f):
    b = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False)
    b = b[b["data"] != ""].copy()
    b["data"] = pd.to_datetime(b["data"]); b["close"] = b["close"].astype(float); b["volume"] = b["volume"].astype(float)
    return b.sort_values(["simbolo", "data"])


def pulisci(b, tratto=60):
    """Errore di dati provato (controllo a mano: BRAC, GLAC): Alpaca riempie con barre a volume zero, col prezzo fermo, un simbolo
    morto, e incolla la societa' vecchia a quella che lo riusa. Un tratto di almeno 60 giorni di fila senza scambi si toglie:
    il buco che resta divide i due titoli."""
    zero = b["volume"] == 0
    gruppo = (~zero).groupby(b["simbolo"]).cumsum()
    lungo = zero.groupby([b["simbolo"], gruppo]).transform("sum")
    return b[~(zero & (lungo >= tratto))].copy()


def segmenti(cartella, unita, pulito=False):
    b = leggi_barre(cartella / "barre_raw.csv.gz")
    if pulito:
        b = pulisci(b)
        unita = pulisci(unita) if unita is not None else None
    nc = pd.DataFrame(json.loads((cartella / "operazioni.json").read_text())["name_changes"])
    nc["d"] = pd.to_datetime(nc["process_date"])
    if pulito:   # stesso simbolo prima e dopo: non e' un cambio di simbolo
        nc = nc[nc["old_symbol"] != nc["new_symbol"]]
    cal = pd.read_csv(cartella / "yahoo_SPY.csv", index_col=0, parse_dates=True).index
    pos = pd.Series(range(len(cal)), index=cal)
    b["p"] = pos.reindex(b["data"]).to_numpy()
    u = {s: g["data"].to_numpy() for s, g in unita.groupby("simbolo")} if unita is not None else {}
    righe = []
    for s, g in b.groupby("simbolo"):
        nuovi = nc[nc["new_symbol"] == s]["d"]; vecchi = nc[nc["old_symbol"] == s]["d"]
        tagli = g["p"].diff() > 10
        for d in list(nuovi) + list(vecchi):
            tagli |= (g["data"] >= d) & (g["data"].shift(1) < d)
        for _, x in g.groupby(tagli.cumsum()):
            ini = x["data"].iloc[0]
            f60 = x["close"].iloc[:60]
            # data del collocamento: prima barra dell'unita' (s+U o s.U) nei 150 giorni prima della prima azione ordinaria
            ipo = ini
            for su in (s + "U", s + ".U"):
                if su in u:
                    d = pd.DatetimeIndex(u[su])
                    d = d[(d <= ini) & (d >= ini - pd.Timedelta(days=150))]
                    if len(d):
                        ipo = min(ipo, d[0])
            righe.append({"simbolo": s, "inizio": ini, "collocamento": ipo, "fine": x["data"].iloc[-1], "giorni": len(x),
                          "continuazione": bool(any(abs((ini - d).days) <= 7 for d in nuovi)),
                          "inizio_dati": bool(ini <= cal[cal >= "2016-01-01"][5]),
                          "filtro": bool(len(x) >= 61 and f60.between(9.5, 11.0).all())})
    return pd.DataFrame(righe)


def tabella(seg):
    base = seg[~seg["continuazione"] & ~seg["inizio_dati"]]
    v = base.groupby(base["collocamento"].dt.year).size()
    t = pd.DataFrame({"ritter": pd.Series(RITTER)}); t["trovate"] = v.reindex(t.index).fillna(0).astype(int)
    t["quota"] = (t["trovate"] / t["ritter"]).round(3)
    return t


if __name__ == "__main__":
    RIS.mkdir(exist_ok=True)
    cand = pd.read_csv(DATI / "candidati.csv", dtype=str, keep_default_na=False)["simbolo"]
    fu = DATI / "barre_unita.csv.gz"
    S.barre(sorted({s + "U" for s in cand if len(s) <= 4} | {s + ".U" for s in cand if len(s) <= 3}), "2016-01-01", S.FINE, fu)
    seg = segmenti(DATI, leggi_barre(fu))
    seg.to_csv(DATI / "segmenti.csv", index=False)
    base = seg[~seg["continuazione"] & ~seg["inizio_dati"]]
    letture = {
        "A_dopo_il_filtro_anno_azione": base[base["filtro"]].groupby(base["inizio"].dt.year).size(),
        "B_elenco_anno_azione": base.groupby(base["inizio"].dt.year).size(),
        "C_elenco_anno_collocamento": base.groupby(base["collocamento"].dt.year).size(),
        "D_dopo_il_filtro_anno_collocamento": base[base["filtro"]].groupby(base["collocamento"].dt.year).size(),
        "E_quotate_durante_l_anno": pd.Series({a: int(((seg["inizio"].dt.year <= a) & (seg["fine"].dt.year >= a) & ~seg["continuazione"]).sum()) for a in RITTER}),
    }
    t = pd.DataFrame({"ritter_collocamenti": pd.Series(RITTER)})
    for k, v in letture.items():
        t[k] = v.reindex(t.index).fillna(0).astype(int)
        t[k + "_quota"] = (t[k] / t["ritter_collocamenti"]).round(3)
    t.to_csv(RIS / "copertura.csv", index_label="anno")
    for k in letture:
        q = t.loc[2019:2023]
        print(k, {a: f"{int(n)}={p:.0%}" for a, n, p in zip(q.index, q[k], q[k + "_quota"])}, "FERMA" if (q[k + "_quota"] < 0.60).any() else "passa")
    print("segmenti", len(seg), "con unita' trovata", int((seg["collocamento"] < seg["inizio"]).sum()))
    sp = segmenti(DATI, leggi_barre(fu), pulito=True)
    sp.to_csv(DATI / "segmenti_puliti.csv", index=False)
    t = tabella(sp); t.to_csv(RIS / "copertura_pulita.csv", index_label="anno")
    q = t.loc[2019:2023]
    print("dati puliti, lettura scelta:", {a: f"{int(n)}={p:.0%}" for a, n, p in zip(q.index, q["trovate"], q["quota"])}, "FERMA" if (q["quota"] < 0.60).any() else "passa")
