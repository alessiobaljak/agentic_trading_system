"""Prova 287: 20 eventi a caso nel quinto basso, con quello che serve a guardarli, e controllo a mano. Uso: python3 -m stock.ricerca.prova_287.casi <seme> | mano | salti"""
import sys, json
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca import serie_complete as SC
from stock.ricerca.prova_287 import prepara as P

QUI, DATI, D = P.QUI, P.DATI, P.D


def carica():
    E = pd.read_parquet(D / "eventi.parquet")
    B = SC.barre(["col", "simbolo", "data", "c_r", "dollari"])
    return E, B[(B.col.isin(set(E.col))) & (B.dollari > 0)]


def casi(seme):
    E, B = carica()
    cal = P.calendario()
    C = P.comunicati()
    d = pd.read_parquet(DATI / "p184" / "depositi.parquet", columns=["cik", "form", "items", "utc"])
    L = pd.read_parquet(DATI / "legame_serie.parquet")
    n = pd.read_csv(DATI / "titoli_alpaca.csv", keep_default_na=False).drop_duplicates("simbolo").set_index("simbolo").nome.to_dict()
    fr = pd.read_parquet(D / "frazionamenti_applicati.parquet")
    x = E[E.basso].sample(20, random_state=seme).sort_values("sig")
    R = []
    for k, r in enumerate(x.itertuples()):
        b = B[B.col == r.col].set_index("data").reindex(cal)
        i = r.iT
        az = b.dollari / b.c_r
        base = az.iloc[i - 71:i - 8]
        g = cal[i - 80:min(i + 14, len(cal))]
        vv = b.c_r.reindex(g)
        salto = (vv / vv.ffill().shift()).dropna()
        leg = L[L.col == r.col]
        R.append(f"--- {k+1}. {r.col} {r.simbolo} ({n.get(r.simbolo,'')[:40]}) cik {r.cik} posto {r.posto:.0f} | T {r.T.date()} segnale {r.sig.date()} z {r.z:.2f} w {r.w:.2f} media {r.media:.2f} dev {r.dev:.2f} (limite {r.lim_basso:.2f})")
        R.append("legame " + " ; ".join(f"{a.cik} {a.da.date()}..{a.a.date()} {a.tipo} n{a.n} q{a.quota:.2f}" for a in leg.itertuples()))
        R.append(f"mediana base {base.median():,.0f} giorni {base.notna().sum()}/63 | settimana T-8..T-4 " + " ".join(f"{v:,.0f}" for v in az.iloc[i - 8:i - 3]) + f" | prezzo {b.c_r.iloc[i-71:i-8].median():.2f} -> {b.c_r.iloc[i-4]:.2f}")
        R.append("salti del prezzo oltre 15% (T-80..T+13): " + (", ".join(f"{a.date()} x{v:.2f}" for a, v in salto[(salto - 1).abs() > 0.15].items()) or "nessuno") + " | frazionamenti " + (", ".join(f"{a.g.date()} x{a.molt:g}" for a in fr[fr.col == r.col].itertuples()) or "nessuno"))
        t = C[(C.cik == r.cik) & (C.ny > r.T - pd.Timedelta(460, "D")) & (C.ny < r.T + pd.Timedelta(50, "D"))]
        R.append("8-K 2.02: " + ", ".join(f"{a.strftime('%y-%m-%d %H:%M')}{'' if q else '(doppione)'}" for a, q in zip(t.ny, t.tenuto)))
        o = d[(d.cik == r.cik) & (d.form == "8-K") & (d.utc > r.T - pd.Timedelta(30, "D")) & (d.utc < r.T + pd.Timedelta(12, "D"))].sort_values("utc")
        R.append("tutti gli 8-K da T-30 a T+12: " + ", ".join(f"{a.strftime('%m-%d %H:%M')}Z [{it}]" for a, it in zip(o.utc, o["items"])))
    (QUI / f"casi_{seme}.txt").write_text("\n".join(R) + "\n")
    print("scritti", len(x))


def mano():
    """Rifà a mano, con un ciclo semplice, media, deviazione e limiti di 3 eventi e controlla che usino solo eventi conclusi."""
    E = pd.read_parquet(D / "eventi.parquet")
    T = pd.read_parquet(D / "eventi_tutti.parquet")
    cal = P.calendario()
    R = []
    for r in E[E.lim_basso.notna() & (E.n_storia == 4)].sample(3, random_state=1).itertuples():
        s = T[(T.cik == r.cik) & (T.col == r.col) | (T.cik == r.cik)]
        s = s[s.w.notna() & ~s.uscito & (s.iT < r.iT - 20)].sort_values("iT").drop_duplicates("iT").tail(4)
        v = s.w.to_numpy()
        m, dv = v.sum() / len(v), max(np.sqrt(((v - v.mean()) ** 2).sum() / (len(v) - 1)), 0.1)
        v90 = sorted(z for z, u in zip(E.z, E.esce) if r.sig - pd.Timedelta(90, "D") <= u <= r.sig)
        q = lambda p: v90[int(p * (len(v90) - 1))] + (p * (len(v90) - 1) % 1) * (v90[int(p * (len(v90) - 1)) + 1] - v90[int(p * (len(v90) - 1))])
        R.append(f"{r.col} T {r.T.date()} segnale {r.sig.date()}: eventi passati usati T={[str(x.date()) for x in s['T']]}, ultimo concluso il {s.esce.max().date()} < segnale: {bool(s.esce.max() < r.sig)}")
        R.append(f"   media a mano {m:.6f} usata {r.media:.6f} | dev {dv:.6f} usata {r.dev:.6f} | limiti a mano {q(.2):.6f} {q(.8):.6f} usati {r.lim_basso:.6f} {r.lim_alto:.6f} su {len(v90)} eventi (usati {r.n_limiti}), uscita più tarda {max(u for u in E.esce if u <= r.sig).date()}")
    (QUI / "controllo_a_mano.txt").write_text("\n".join(R) + "\n")
    print("\n".join(R))


def salti():
    """Negli eventi: salti del prezzo non corretto di oltre 1,8 volte dentro la finestra T-71..T-4 senza un frazionamento applicato."""
    E, B = carica()
    cal = P.calendario()
    Q = B.pivot(index="data", columns="col", values="c_r").reindex(cal)
    l = np.log(Q / Q.ffill().shift())
    fr = pd.read_parquet(D / "frazionamenti_applicati.parquet")
    for a in fr.itertuples():
        if a.g in l.index and a.col in l.columns: l.loc[a.g, a.col] += np.log(a.molt)
    X = (l.abs() > np.log(1.8)).to_numpy()
    ix = {c: k for k, c in enumerate(l.columns)}
    n = np.array([X[i - 70:i - 3, ix[c]].any() for c, i in zip(E.col, E.iT)])
    print("eventi con un salto non spiegato nella finestra:", int(n.sum()), "su", len(E), "| nel basso", int((n & E.basso.to_numpy()).sum()), "nell'alto", int((n & E.alto.to_numpy()).sum()))
    E[n][["col", "simbolo", "T", "z", "basso", "alto"]].to_csv(QUI / "salti_non_spiegati.csv", index=False)


if __name__ == "__main__":
    if sys.argv[1] == "mano": mano()
    elif sys.argv[1] == "salti": salti()
    else: casi(int(sys.argv[1]))
