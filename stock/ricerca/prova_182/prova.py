"""Prova 182: stop e presa di profitto di notte sulla 176 V2, solo 2018-2024 (REGOLE.md, AMBIGUITA.md). Uso: python3 -m stock.ricerca.prova_182.prova
Le serie escono in risultati/. Sei versioni e basta; il controllo a caso solo sulla versione fissata (stop 5%), seme 182."""
import datetime as dt, glob, subprocess, warnings
from pathlib import Path
import numpy as np, pandas as pd
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca import aste
from stock.ricerca.prova_172 import prova as Q
from stock.ricerca.prova_176.conto_vero import conto, riga
from stock.ricerca.prova_182.scarica import D, CORTE, ULTIMO, posizioni, falliti
RIS = Path(__file__).with_name("risultati"); VERSIONI = [(k, s) for k in ("stop", "presa") for s in (3, 5, 10)]; VOCI = ["annuo", "discesa", "peggiore", "giorni", "mesi", "sharpe", "t", "anni_neg"]


def stacchi(f):
    """Giorni di stacco per simbolo: azioni societarie di Alpaca, piu' i salti oltre 0,5% del rapporto aggiustata / non aggiustata."""
    E = {}
    for s, ex in pd.read_parquet(D / "societarie.parquet")[["s", "ex"]].itertuples(index=False): E.setdefault(s, set()).add(pd.Timestamp(ex))
    senza = 0
    for s in sorted(set(f.s)):
        F = [Q.DATI / f"alpaca_{s}_1Day_2015-01-01_2024-12-31_{a}.csv.gz" for a in ("all", "raw")]
        if not all(x.exists() for x in F): senza += 1; continue
        a, r = (pd.read_csv(x, usecols=["ora", "Close"]).set_index("ora").Close for x in F); k = (a / r).dropna(); j = k[(k / k.shift(1) - 1).abs() > 5e-3].index
        E.setdefault(s, set()).update(pd.Timestamp(str(x)[:10]) for x in j)
    C = pd.concat([pd.read_csv(x, usecols=["simbolo", "ora", "Close"], dtype={"simbolo": str}, keep_default_na=False) for x in sorted(glob.glob(str(Q.DATI / "p167" / "all_*.csv.gz")))])
    C["ora"] = pd.to_datetime(C.ora.astype(str).str[:10]); C = C.drop_duplicates(["ora", "simbolo"]).pivot(index="ora", columns="simbolo", values="Close")
    C = Q.dati("sviluppo")[0]["Close"].combine_first(C).sort_index(); G = aste.leggi_grezze(("grezze1500",)); K = (C / G.reindex(index=C.index, columns=C.columns)).ffill(limit=5); J = (K / K.shift(1) - 1).abs() > 5e-3
    M = {s: set(J.index[J[s].values]) for s in set(f.sim) if s in J.columns}
    return E, M, senza, len(set(f.sim) - set(K.columns[K.notna().any()]))


def notti(f, E, M):
    """Per ogni posizione: barre utili dopo la chiusura (ora, prezzo, massimo, minimo, volume) e motivo dell'esclusione."""
    P = [None] * len(f); escl = np.array([""] * len(f), dtype=object); fuori = np.zeros(len(f), bool); ultima = np.full(len(f), np.nan); primo_boats = None; f = f.reset_index(drop=True)
    for g, x in f.groupby("g"):
        d = pd.read_parquet(D / "sip" / f"{g:%F}.parquet"); fb = D / "boats" / f"{g:%F}.parquet"
        if fb.exists():
            b = pd.read_parquet(fb)
            if len(b): primo_boats = primo_boats or g; d = pd.concat([d, b]).drop_duplicates(["s", "t"])
        rifare = falliti(g, x, pd.read_parquet(D / "sip" / f"{g:%F}.parquet"))
        if rifare:
            d = d[~d.s.isin(rifare)]
            for k in ("sip2", "boats2"):
                fk = D / k / f"{g:%F}.parquet"
                if fk.exists():
                    b = pd.read_parquet(fk)
                    if len(b): d = pd.concat([d, b]).drop_duplicates(["s", "t"])
        chiude = g + pd.Timedelta(hours=13 if f"{g:%F}" in CORTE else 16); per = {s: v.sort_values("t") for s, v in d.groupby("s")}
        for i, s, sim, dopo, ch0 in zip(x.index, x.s, x.sim, x.dopo, x.ch0):
            v = per.get(s); ex = any(g < e <= dopo for e in E.get(s, set()) | M.get(sim, set()))
            if v is None: escl[i] = "stacco" if ex else "senza barre"; continue
            pre = v.c[v.t == chiude - pd.Timedelta(minutes=5)]; a = v[(v.t >= chiude) & (v.v > 0)]
            if not (len(pre) and abs(pre.iloc[0] / ch0 - 1) <= .15): escl[i] = "stacco" if ex else "prezzo lontano o senza barra delle 15:55"; continue
            fuori[i] = len(a) > 1
            if len(a) > 1: ultima[i] = a.c.iloc[-1] / ch0 - 1
            if ex: escl[i] = "stacco"; continue
            P[i] = (a.t.values, a.c.values, a.h.values, a.l.values, a.v.values)
    return P, escl, fuori, ultima, primo_boats


def scatti(f, P, tipo, soglia):
    """Indice della posizione, ora d'uscita e mossa (prezzo / asta - 1) al prezzo peggiore; -1 = scatto senza un'altra barra."""
    R = []
    for i, (lato, ch0) in enumerate(zip(f.lato.values, f.ch0.values)):
        if P[i] is None: continue
        t, c, h, l, v = P[i]; m = lato * (c / ch0 - 1); hit = ((m < -soglia) if tipo == "stop" else (m > soglia)) & (v >= 100); hit[:1] = False
        if not hit.any(): continue
        j = int(hit.argmax()) + 1
        R.append((i, t[j], (l[j] if lato > 0 else h[j]) / ch0 - 1) if j < len(t) else (i, None, np.nan))
    return R


class Conto:
    def __init__(s, f, cal):
        s.lato = f.lato.values; s.y = f.y.fillna(0).values.copy(); s.v = f.q.values * f.ch.values; s.costo = Q.SEC + np.where(s.lato < 0, Q.PRESTITO / 360 * f.giorni.values, 0) + 2e-4
        s.cal = cal; s.g = cal.get_indexer(f.g); s.int_ = .5 * pd.Series(np.asarray(contanti_giornalieri(cal)), index=cal).ffill().fillna(0).values

    def serie(s, idx=(), mosse=()):
        y = s.y.copy(); y[list(idx)] = mosse
        return pd.Series(np.bincount(s.g, np.nan_to_num(s.v * (s.lato * y - s.costo)), len(s.cal)) / 1e4 + s.int_, index=s.cal)


def anni(x):
    R = {}
    for a, v in x.groupby(x.index.year):
        w = (1 + v).cumprod(); R[a] = (100 * (w.iloc[-1] - 1), 100 * (w / w.cummax().clip(lower=1) - 1).min())
    return R


def migliorati(x, b):
    X, B = anni(x), anni(b); n = []
    for a in B:
        (r, d), (r0, d0) = X[a], B[a]
        ok = (r >= r0 and d >= d0 and (r > r0 or d > d0)) if min(r, r0) < 0 else r / abs(d) > r0 / abs(d0)
        if ok: n.append(a)
    return n


if __name__ == "__main__":
    warnings.filterwarnings("ignore", category=DeprecationWarning)
    pd.set_option("display.width", 250, "display.max_columns", 40); RIS.mkdir(exist_ok=True)
    Z, f, cal = posizioni(); f = f.reset_index(drop=True); C = Conto(f, cal); base = C.serie(); x0, _ = conto(Z, 1e4, 1, 25, 1e-4)
    assert np.allclose(base.values, x0.values, atol=1e-12); assert cal.max() <= ULTIMO
    E, M_, senza_file, senza_pannello = stacchi(f); P, escl, fuori, ultima, pb = notti(f, E, M_); ha = np.array([p is not None for p in P])
    info = {"posizioni": len(f), "notti": len(cal), "con barre utili (non escluse)": int(ha.sum()), "quota con scambi fuori orario %": 100 * fuori.mean(), "primo giorno boats": str(pb.date()) if pb is not None else "mai", "simboli senza file giornalieri": senza_file, "simboli senza rapporto aggiustata / non aggiustata nei pannelli": senza_pannello,
            **{f"escluse: {k}": int((escl == k).sum()) for k in sorted(set(escl) - {""})}, "controllo dati: scarto mediano fra ultima barra e mossa all'apertura %": 100 * np.nanmedian(np.abs(ultima - f.y.values))}
    R = {"senza niente": riga(base)}; S = {"senza niente": base}; A = [{"versione": "senza niente", "anno": a, "rendimento": r, "discesa": d} for a, (r, d) in anni(base).items()]; M = []; righe = []
    commit = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip()
    for tipo, soglia in VERSIONI:
        nome = f"{tipo} {soglia}%"; H = scatti(f, P, tipo, soglia / 100); U = [h for h in H if h[1] is not None]; idx = [h[0] for h in U]; mosse = np.array([h[2] for h in U])
        x = C.serie(idx, mosse); S[nome] = x; R[nome] = riga(x); meg = migliorati(x, base)
        lato = f.lato.values[idx]; a_ = lato * mosse; w = lato * C.y[idx]; anno = f.g.dt.year.values[idx]
        m = dict(versione=nome, scatti=len(H), uscite=len(U), impossibili=len(H) - len(U), per_cento_posizioni=100 * len(H) / len(f), mossa_uscita=100 * a_.mean(), mossa_apertura=100 * w.mean(), evitata_o_persa=100 * (a_ - w).mean(), meglio_uscire=100 * (a_ > w).mean(), effetto_conto_annuo=100 * (x - base).mean() * 252, anni_migliorati=len(meg), quali=" ".join(map(str, meg)))
        M.append(m); A += [{"versione": nome, "anno": a, "rendimento": r, "discesa": d, "uscite": int((anno == a).sum()), "evitata_o_persa": 100 * (a_ - w)[anno == a].mean() if (anno == a).any() else np.nan} for a, (r, d) in anni(x).items()]
        if nome == "stop 5%": vera = U
    R = pd.DataFrame(R).T[VOCI]; M = pd.DataFrame(M).set_index("versione"); R.to_csv(RIS / "versioni.csv"); M.to_csv(RIS / "scatti.csv"); pd.DataFrame(A).to_csv(RIS / "per_anno.csv", index=False); pd.DataFrame(S).to_csv(RIS / "serie.csv.gz"); pd.Series(info).to_csv(RIS / "dati.csv")
    b, s5 = R.loc["senza niente"], R.loc["stop 5%"]
    lettura = {"discesa migliora": bool(s5.discesa > b.discesa), "notte peggiore migliora": bool(s5.peggiore > b.peggiore), "guadagno annuo non cala oltre 1 punto": bool(s5.annuo - b.annuo >= -1), "rapporto migliora in 5 anni su 7": int(M.loc["stop 5%", "anni_migliorati"]) >= 5}
    lettura["SERVE"] = all(lettura.values()); pd.Series(lettura).to_csv(RIS / "lettura.csv")
    # controllo a caso
    pos = {}
    for i, g in enumerate(f.g):
        if P[i] is not None: pos.setdefault(g, []).append(i)
    ore = {}
    for i, t, _ in vera: ore.setdefault(f.g.iat[i], []).append(t)
    peg = {i: (P[i][3] if f.lato.iat[i] > 0 else P[i][2]) / f.ch0.iat[i] - 1 for g in ore for i in pos[g]}
    rng = np.random.default_rng(182); K = []; mancate = 0
    for k in range(200):
        idx, mosse = [], []
        for g, T in ore.items():
            usate = set()
            for t in sorted(T):
                c = [i for i in pos[g] if i not in usate and (P[i][0] == t).any()]
                if not c:
                    dopo = [(P[i][0][P[i][0] > t].min(), i) for i in pos[g] if i not in usate and (P[i][0] > t).any()]; c = [i for u, i in dopo if u == min(u for u, _ in dopo)] if dopo else []
                if not c: mancate += 1; continue
                i = c[rng.integers(len(c))]; usate.add(i); idx.append(i); mosse.append(peg[i][int(np.searchsorted(P[i][0], t))])
        x = C.serie(idx, mosse); r = riga(x); K.append({**{v: r[v] for v in VOCI}, "anni_migliorati": len(migliorati(x, base))})
    K = pd.DataFrame(K); K.to_csv(RIS / "controllo_caso.csv", index=False)
    Kt = pd.DataFrame({"stop 5% vero": pd.concat([s5, pd.Series({"anni_migliorati": M.loc["stop 5%", "anni_migliorati"]})]), "caso: mediana": K.median(), "caso: 5%": K.quantile(.05), "caso: 95%": K.quantile(.95), "quota dei casi peggiori del vero %": pd.Series({v: 100 * (K[v] < (s5[v] if v in s5 else M.loc["stop 5%", v])).mean() for v in K})}); Kt.loc[["annuo", "discesa", "peggiore", "sharpe", "anni_migliorati"]].to_csv(RIS / "controllo_caso_riassunto.csv")
    ora = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
    reg = pd.DataFrame([{"ora_utc": ora, "prova": 182, "versione": n, "commit": commit, "seme": 182, "passata": "2: dati corretti", "giorni": len(cal), **R.loc[n].to_dict(), **(M.loc[n].to_dict() if n in M.index else {}), "esito": ("serve" if lettura["SERVE"] else "non serve") if n == "stop 5%" else ("riferimento" if n == "senza niente" else "non fissata")} for n in R.index])
    dest = RIS / "varianti.csv"
    if dest.exists():
        vecchio = pd.read_csv(dest)
        if "passata" not in vecchio: vecchio["passata"] = "1: simboli cambiati senza barre"
        reg = pd.concat([vecchio, reg])                                  # sola aggiunta: le righe di prima restano
    reg.to_csv(dest, index=False)
    print(pd.Series(info).to_string()); print(R.round(2).to_string()); print(M.round(3).to_string()); print(lettura); print("mancate nel caso", mancate); print(Kt.loc[["annuo", "discesa", "peggiore", "sharpe", "anni_migliorati"]].astype(float).round(2).to_string()); print(pd.DataFrame(A).query("versione in ['senza niente','stop 5%']").round(3).to_string(index=False))
