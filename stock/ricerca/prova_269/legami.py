"""Prova 269: i giudizi, i legami fra titoli e i due controlli sui dati (copertura e settori). NESSUN prezzo e nessun rendimento qui.
Uso: python3 -m stock.ricerca.prova_269.legami"""
import json
import re

import numpy as np
import pandas as pd
from scipy import sparse

from stock.ricerca.dati_comuni import DATI
from stock.ricerca.prova_269.cik2 import schede
from stock.ricerca.prova_269.universo import P

USCITA = P.parent.parent / "prova_269"
FINE = "2024-12-31"
GENERICHE = r"\b(securities|capital markets|capital|markets|research|partners|group|co|company|inc|llc|lp|and|the|co\.)\b"
DOPPIONI = {"b of a": "bofa", "bank of america": "bofa", "bofa": "bofa", "bank of america merrill lynch": "bofa", "citi": "citigroup",
            "citigroup": "citigroup", "keefe bruyette woods": "kbw", "stifel nicolaus": "stifel", "piper jaffray": "piper sandler",
            "piperjaffray": "piper sandler", "piper sandler": "piper sandler", "td cowen": "cowen", "cowen": "cowen",
            "svb leerink": "leerink", "leerink swann": "leerink", "svb": "leerink", "leerink": "leerink", "roth mkm": "roth", "mkm": "roth", "roth": "roth",
            "suntrust robinson humphrey": "truist", "truist": "truist", "nomura instinet": "nomura", "jp morgan": "jpmorgan", "j p morgan": "jpmorgan",
            "evercore isi": "evercore", "buckingham": "buckingham", "monness crespi hardt": "monness", "exane bnp paribas": "exane"}


def societa(nome):
    s = re.sub(r"[^a-z0-9 ]", " ", str(nome).lower())
    s = " ".join(re.sub(GENERICHE, " ", s).split())
    return DOPPIONI.get(s, s)


def fonte(s):
    for c, nome in ((DATI / "p107_grades", "fmp"), (P / "fmp", "fmp"), (P / "yf", "yahoo")):
        f = c / f"{s}.json"
        if f.exists():
            return json.loads(f.read_text()), nome
    return None, "nessuna"


def eventi(alias):
    righe, da = [], {}
    for s, lista in alias.items():
        tipi = set()
        for a in lista:
            x, nome = fonte(a)
            if x:
                tipi.add(nome)
                righe += [(s, societa(r["gradingCompany"]), r["date"], r["gradingCompany"], a) for r in x if r["date"] <= FINE]
        da[s] = "+".join(sorted(tipi)) or "nessuna"
    d = pd.DataFrame(righe, columns=["sim", "casa", "data", "detta", "da"])
    d = d[d.casa != ""]
    # due simboli con lo stesso elenco (classi, nomi uguali): la riga doppia conta una volta; righe ripetute di uno stesso simbolo restano righe
    d["n"] = d.groupby(["sim", "da", "casa", "data"]).cumcount()
    d = d.drop_duplicates(["sim", "casa", "data", "n"])
    d["data"] = pd.to_datetime(d.data)
    return d[["sim", "casa", "data"]], da


def calendario():
    s = pd.read_csv(DATI / "yahoo_SPY.csv", index_col=0, parse_dates=True)
    return s.index[(s.index >= "2016-01-01") & (s.index <= FINE)]


def mesi_universo():
    u = pd.read_parquet(P / "universo.parquet")
    return {m: x.sim.to_numpy() for m, x in u.groupby("mese")}, u


def finestra(cal, mese):
    g = cal[cal.to_period("M") == pd.Period(mese, "M")]
    p = g[-2]
    return p - pd.DateOffset(years=1), p


def legami_mese(e, sims):
    """e: eventi nella finestra, solo titoli dell'universo. Rende (pesi stretti, pesi larghi, giudizi per titolo) sulle posizioni di sims."""
    n = len(sims)
    posto = {s: i for i, s in enumerate(sims)}
    i = e.sim.map(posto).to_numpy()
    quanti = np.bincount(i, minlength=n)
    u = e.assign(i=i)[["data", "casa", "i"]].drop_duplicates()
    fg = u.groupby(["data", "casa"], sort=True).ngroup().to_numpy()
    B = sparse.csr_matrix((np.ones(len(u)), (fg, u.i.to_numpy())), shape=(fg.max() + 1, n))
    m = np.asarray(B.sum(1)).ravel()
    w = np.divide(1.0, m - 1, out=np.zeros_like(m), where=m > 1)
    W = (B.T @ sparse.diags(w) @ B).toarray()
    giorni = np.zeros((n, n), np.int16)
    giorno_di = u.data.to_numpy()[np.unique(fg, return_index=True)[1]]
    for d in np.unique(giorno_di):
        X = B[np.flatnonzero(giorno_di == d)]
        X = (X.T @ X).tocoo()
        giorni[X.row, X.col] += 1
    W[giorni < 2] = 0
    np.fill_diagonal(W, 0)
    case = u.casa.astype("category").cat.codes.to_numpy()
    F = sparse.csr_matrix((np.ones(len(u)), (case, u.i.to_numpy())), shape=(case.max() + 1, n))
    F.data[:] = 1
    ni = np.asarray(F.sum(0)).ravel()
    L = (F.T @ F).toarray() - np.outer(ni, ni) / F.shape[0]
    L[L < 0] = 0
    np.fill_diagonal(L, 0)
    return W, L, quanti


def main():
    cal = calendario()
    U, u = mesi_universo()
    alias = json.loads((P / "alias.json").read_text())
    ev, da = eventi(alias)
    S = schede()
    cik = u.dropna(subset=["cik"]).drop_duplicates("sim").set_index("sim").cik
    sic2 = {s: (S[int(k)]["sic"][:2] if S.get(int(k), {}).get("sic") else None) for s, k in cik.items()}
    ultima = pd.read_parquet(P / "grezze_candidati.parquet", columns=["sim", "g"]).groupby("sim").g.max()
    # uscita dalla borsa: né il simbolo né uno dei suoi (nome nuovo, altra classe) ha barre a dicembre 2024
    usciti = {s for s in alias if max(ultima.get(a, pd.Timestamp("2000-01-01")) for a in alias[s]) < pd.Timestamp("2024-12-01")}
    cop, pesi = [], []
    for mese in sorted(U):
        sims = U[mese]
        da_, a = finestra(cal, mese)
        e = ev[(ev.data > da_) & (ev.data <= a) & ev.sim.isin(set(sims))]
        W, L, quanti = legami_mese(e, sims)
        coperti = quanti >= 3
        esce = np.array([s in usciti for s in sims])
        cop.append({"mese": mese, "anno": mese[:4], "coperti": int(coperti.sum()), "usciti_nell_universo": int(esce.sum()), "coperti_usciti": int((coperti & esce).sum()),
                    "con_almeno_1": int((quanti >= 1).sum()), "con_3_legati": int(((W > 0).sum(1) >= 3).sum()), "con_3_larghi": int(((L > 0).sum(1) >= 3).sum()),
                    "da_fmp": int(sum(c and da[s].startswith("fmp") for s, c in zip(sims, coperti)))})
        c = np.array([sic2.get(s) or "" for s in sims])
        noto = np.outer(c != "", c != "")
        stesso = (c[:, None] == c[None, :]) & noto
        pesi.append({"mese": mese, "anno": mese[:4], "tutto": W.sum(), "noto": W[noto].sum(), "stesso": W[stesso].sum(), "coppie": int((W > 0).sum() // 2),
                     "caso": (stesso & ~np.eye(len(c), dtype=bool)).sum() / max(1, noto.sum() - (c != "").sum())})
    C, W = pd.DataFrame(cop), pd.DataFrame(pesi)
    C.to_csv(USCITA / "copertura_mesi.csv", index=False)
    W.to_csv(USCITA / "settori_mesi.csv", index=False)
    a = C.groupby("anno")[["coperti", "coperti_usciti", "usciti_nell_universo", "da_fmp", "con_3_legati"]].mean().round(0).astype(int)
    a["minimo"] = C.groupby("anno").coperti.min()
    a.to_csv(USCITA / "copertura_anni.csv")
    print(a.to_string())
    q = W[["tutto", "noto", "stesso"]].sum()
    anni = W.groupby("anno")[["noto", "stesso"]].sum()
    print("SIC uguale (2 cifre): %.3f dei pesi con SIC noto, %.3f di tutti; quota SIC noto %.4f; a caso %.3f" % (q.stesso / q.noto, q.stesso / q.tutto, q.noto / q.tutto, W.caso.mean()))
    print("per anno", (anni.stesso / anni.noto).round(3).to_dict())
    righe = sum(1 for s in alias if da[s] != "nessuna")
    print("titoli", len(alias), "con giudizi", righe, "da fmp", sum(v.startswith("fmp") for v in da.values()), "senza", sum(v == "nessuna" for v in da.values()),
          "usciti", len(usciti), "usciti con giudizi", sum(da[s] != "nessuna" for s in usciti))


if __name__ == "__main__":
    main()
