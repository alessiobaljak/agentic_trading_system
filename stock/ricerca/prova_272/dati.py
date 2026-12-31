"""Pannello giornaliero, universo e segnale della prova 272. Niente dopo il 31/12/2024.
Uso: python3 -m stock.ricerca.prova_272.dati universo"""
import os, sys, glob
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.rettifiche import correggi, ELENCO
from stock.ricerca.vault import controlla_serie

QUI = Path("/home/user/agentic_trading_system/stock/ricerca/prova_272")
D = Path("/home/user/agentic_trading_system/stock/ricerca/dati")
C = D / "p272"
FINE = pd.Timestamp("2024-12-31")


def calendario():
    s = pd.read_csv(D / "SPY.csv", parse_dates=["Date"]).set_index("Date")
    s = s[(s.index >= "2016-01-01") & (s.index <= FINE)]
    return s


def fondi():
    f = QUI / "fondi_esclusi.csv"
    return set(pd.read_csv(f, keep_default_na=False).simbolo) if f.exists() else set()


def lungo():
    """Pannello in forma lunga: col, simbolo, data, o_a, c_a (originali), c_r, dollari."""
    p = pd.read_parquet(D / "p176d_barre.parquet", columns=["col", "simbolo", "data", "o_a", "c_a", "c_orig", "c_r", "dollari", "v_a"])
    p = p[(p.v_a > 0) & (p.data <= FINE)]
    k = (p.c_orig / p.c_a).astype(float)                      # si toglie la correzione già nel pannello: la rifà correggi() con le aperture
    p["o_a"] = p.o_a * k; p["c_a"] = p.c_orig
    p = p.drop(columns=["c_orig", "v_a"])
    extra = sorted(glob.glob(str(C / "giorni_*.parquet")))
    if extra:
        e = pd.concat([pd.read_parquet(f) for f in extra]).drop_duplicates(["sim", "g"])
        e = e[e.v > 0].copy(); e["data"] = pd.to_datetime(e.g); e["dollari"] = e.v * e.vw
        chiave = p[["col", "data", "c_r", "dollari"]].assign(c_r=lambda x: x.c_r.round(2))
        m = e.assign(c_r=e.c_r.round(2)).merge(chiave, on=["data", "c_r"], suffixes=("", "_p"))
        m = m[(m.dollari / m.dollari_p - 1).abs() < 0.03]
        tolti, nuovi = set(), []
        lung = p.groupby("col").size()
        sostituiti = []
        for s, x in sorted(e.groupby("sim"), key=lambda z: -len(z[1])):
            q = m[m.sim == s]
            cont = q.groupby("col").size()
            simili = [c for c, n in cont.items() if n >= 20 and n >= 0.5 * lung[c]]     # colonne del pannello che sono la stessa serie
            gia = q[~q.col.isin(simili)].data
            x = x[~x.data.isin(set(gia))]                           # giorni che stanno già in un'altra colonna
            giorni = set(zip(x.data, x.c_r.round(2), x.dollari.round(-3)))        # la stessa serie sotto due nomi si riconosce da giorno, prezzo e controvalore
            if any(len(giorni & g) > 0.5 * len(giorni) for g in nuovi) or len(x) < 20:
                continue
            nuovi.append(giorni); tolti |= set(simili)
            sostituiti.append(pd.DataFrame(dict(col=s + "~x", simbolo=s, data=x.data, o_a=x.o_a, c_a=x.c_a, c_r=x.c_r, dollari=x.dollari)))
        print("serie aggiunte", len(sostituiti), "| colonne del pannello sostituite", len(tolti))
        p = pd.concat([p[~p.col.isin(tolti)]] + sostituiti, ignore_index=True)
    return p


def tavole():
    cal = calendario(); K = cal.index
    p = lungo()
    p = p[p.data.isin(K)]
    nome = p.groupby("col").simbolo.agg("last")
    nome = nome[~nome.isin(fondi())]
    p = p[p.col.isin(set(nome.index))]
    # solo le colonne che possono entrare fra le prime 500
    p["m"] = p.data.dt.to_period("M")
    dm = p.pivot_table(index="data", columns="col", values="dollari", aggfunc="sum").reindex(K)
    s63 = dm.fillna(0).rolling(63).sum()
    fine = s63.groupby(K.to_period("M")).tail(1)
    cand = set()
    for _, r in fine.iterrows():
        cand |= set(r.nlargest(800).index)
    del dm, s63
    p = p[p.col.isin(cand)]
    T = {k: p.pivot(index="data", columns="col", values=k).reindex(K).sort_index(axis=1) for k in ("o_a", "c_a", "c_r", "dollari")}
    # correggi() lavora per simbolo: si passano le colonne che hanno giorni sbagliati con il loro simbolo (anche quello vecchio)
    R = pd.read_csv(ELENCO, keep_default_na=False)
    colonne = {}
    for s, g in R[["simbolo", "giorno"]].itertuples(index=False):
        g = pd.Timestamp(g)
        if g > FINE or g not in K:
            continue
        for c in T["c_a"].columns[[x.split("~")[0] == {"UTX": "RTX"}.get(s, s) for x in T["c_a"].columns]]:
            if T["c_r"].at[g, c] > 0:
                colonne.setdefault(s, c)
    if colonne:
        inv = list(colonne)
        cc = pd.DataFrame({s: T["c_a"][colonne[s]] for s in inv}); oo = pd.DataFrame({s: T["o_a"][colonne[s]] for s in inv})
        cc2, oo2 = correggi(cc, oo)
        for s in inv:
            T["c_a"][colonne[s]] = cc2[s]; T["o_a"][colonne[s]] = oo2[s]
    for k in T:
        controlla_serie(T[k])
    return T, nome, cal


def universo(T, nome):
    """Per ogni mese di decisione: i 500 titoli, il segnale, il controvalore. Niente dopo l'ultimo giorno del mese t."""
    O, Cc, R, V = (T[k] for k in ("o_a", "c_a", "c_r", "dollari"))
    K = Cc.index; mese = K.to_period("M")
    prima = Cc.ffill().shift(1)
    valido = Cc.notna() & prima.notna()
    rov = (O > prima) & (Cc < O) & valido
    n = valido.astype(int).groupby(mese).sum()
    F = rov.astype(int).groupby(mese).sum() / n.where(n > 0)
    F = F.where(n >= 15)
    media = F.shift(1).rolling(12, min_periods=10).mean()
    seg = F / media.where(media > 0)
    mesi_con_barre = (Cc.notna().astype(int).groupby(mese).sum() > 0).astype(int).cumsum()
    s63 = V.fillna(0).rolling(63).sum()
    righe = []
    ultimi = pd.Series(K, index=K).groupby(mese).max()
    for m, g in ultimi.items():
        if not (pd.Period("2017-01", "M") <= m <= pd.Period("2024-11", "M")):
            continue
        ok = (R.loc[g] >= 5) & (mesi_con_barre.loc[m] >= 13)
        d = pd.DataFrame(dict(col=Cc.columns, dol=s63.loc[g].values, prezzo=R.loc[g].values, ok=ok.values, F=F.loc[m].values, media=media.loc[m].values,
                              seg=seg.loc[m].values, dol_giorno=V.loc[g].values))
        d = d[d.ok].sort_values("dol", ascending=False)
        d = d.drop_duplicates(["prezzo", "dol_giorno"])           # stessa serie sotto due nomi: una volta sola
        d = d.head(500).assign(mese=str(m), decisione=g)
        righe.append(d.drop(columns="ok"))
    U = pd.concat(righe, ignore_index=True)
    U["simbolo"] = U.col.map(nome)
    return U, rov


def main():
    T, nome, cal = tavole()
    U, rov = universo(T, nome)
    C.mkdir(exist_ok=True)
    U.to_parquet(C / "universo.parquet")
    e = pd.read_csv(D / "titoli_alpaca.csv", keep_default_na=False).set_index("simbolo").nome
    s = U.groupby("simbolo").size().rename("mesi").reset_index()
    s["nome"] = [str(e.get(x, "")) for x in s.simbolo]
    s.to_csv(C / "universo_simboli.csv", index=False)
    g = U.groupby("mese")
    print("mesi", g.ngroups, "| titoli al mese", int(g.size().min()), "-", int(g.size().max()), "| con segnale", int(g.seg.count().min()), "-", int(g.seg.count().max()), "| simboli diversi", len(s), "| senza nome", int((s.nome == "").sum()))


if __name__ == "__main__":
    main()
    sys.stdout.flush()
    os._exit(0)
