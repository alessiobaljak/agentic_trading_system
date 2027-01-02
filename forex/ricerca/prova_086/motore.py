"""Prova 86: motori, canali, temi, conti di carta, scelta del mese e conto vero. Le letture delle regole sono in AMBIGUITA.md.
Nessun risultato in questo file."""
import numpy as np
import pandas as pd
from forex.ricerca import dati, spese
from forex.ricerca.coppie import TUTTE, PRINCIPALI, INCROCI
from forex.ricerca.prova_086.prezzi import D, griglia

MOTORI = ["borsa_usa", "petrolio", "oro", "rame", "ferro", "tasso_usa_10", "emergenti", "borsa_giappone", "crisi_euro", "borse_di_casa", "rendimenti_2a", "soldi_fondi"]
GLOBALI = {"borsa_usa": "GSPC", "petrolio": "BZF", "oro": "GCF", "rame": "HGF", "ferro": "TIOF", "tasso_usa_10": "TNX", "emergenti": "EEM", "borsa_giappone": "N225"}
CCY = ["EUR", "GBP", "JPY", "CHF", "AUD", "NZD", "CAD"]
BORSE = {"USD": "GSPC", "EUR": "STOXX50E", "GBP": "FTSE", "JPY": "N225", "CHF": "SSMI", "AUD": "AXJO", "NZD": "NZ50", "CAD": "GSPTSE"}
FONDI = {"EUR": "EZU EWG EWQ EWI EWP EWN", "GBP": "EWU", "JPY": "EWJ", "CHF": "EWL", "AUD": "EWA", "NZD": "ENZL", "CAD": "EWC"}
RITARDO = {m: 1 for m in MOTORI} | {"crisi_euro": 2, "rendimenti_2a": 2, "soldi_fondi": 2}      # giorni lavorativi fra il dato e la mattina in cui si usa
LETTURE, ORIZZONTI = ("segui", "recupera"), (5, 20, 60)
TEMI = [(m, l, h) for m in MOTORI for l in LETTURE for h in ORIZZONTI]
GRUPPO = PRINCIPALI + INCROCI
G28 = [TUTTE.index(c) for c in GRUPPO]
USD7 = [c + "USD" if c + "USD" in PRINCIPALI else "USD" + c for c in CCY]
I7 = [TUTTE.index(c) for c in USD7]
SEGNO7 = np.array([1.0 if c.endswith("USD") else -1.0 for c in USD7])          # posizione sulla coppia = segno x posizione nella valuta
INC = np.zeros((len(GRUPPO), 7))                                                # esposizione nelle sette valute di una posizione 1 sulla coppia
for i, c in enumerate(GRUPPO):
    for v, s in ((c[:3], 1), (c[3:], -1)):
        if v != "USD": INC[i, CCY.index(v)] += s


def carica():
    """Tutti i dati grezzi, già tagliati al 31/12/2024 quando sono stati salvati."""
    r = {"grezzi": {}}
    for s in set(GLOBALI.values()) | set(BORSE.values()):
        r["grezzi"]["y" + s] = pd.read_csv(D + f"y_{s}.csv", index_col=0, parse_dates=True)["c"]
    for v in BORSE:
        r["grezzi"]["r" + v] = None
        if v != "NZD": r["grezzi"]["r" + v] = pd.read_csv(D + f"r_{v}.csv", index_col=0, parse_dates=True)["c"]
    for ts in FONDI.values():
        for t in ts.split(): r["grezzi"]["f" + t] = pd.read_csv(D + f"f_{t}.csv.gz", index_col=0, parse_dates=True)
    for n in ("chiusa", "mattina", "prima", "ritardo"): r[n] = pd.read_parquet(D + f"{n}.parquet")[TUTTE]
    return r


def sposta_dati(r, limite):
    """Per il controllo «niente futuro»: tutto ciò che alla mattina del giorno `limite` non si conosce diventa vuoto."""
    G = griglia(); i = G.get_loc(limite); ieri, altro = G[i - 1], G[i - 2]
    lenti = ["r" + v for v in BORSE] + ["f" + t for ts in FONDI.values() for t in ts.split()] + ["yEWI"]
    g = {k: (None if v is None else v[v.index <= (altro if k in lenti else ieri)]) for k, v in r["grezzi"].items()}
    out = {"grezzi": g}
    for n in ("chiusa", "mattina", "prima", "ritardo"):
        t = r[n].copy(); t[t.index > (ieri if n == "chiusa" else limite)] = np.nan; out[n] = t
    return out


def su_griglia(s, G):
    return s.reindex(G.union(s.index)).ffill().reindex(G)


def taglia_salti(m):
    d = m.diff(); s = d.rolling(250, min_periods=60).std().shift(1)
    dc = d.where(s.isna() | (d.abs() <= 5 * s), np.sign(d) * 5 * s)
    return dc.fillna(0).cumsum().where(m.notna())


def motori(r, G, coppie, anticipa=None, giorni_di_anticipo=1):
    """Per ogni motore la tabella giorni x coppie, per data del dato. anticipa=nome: quel motore spostato (controllo dell'orologio)."""
    g = r["grezzi"]; M = {}
    for m, s in GLOBALI.items():
        x = su_griglia(g["y" + s], G)
        x = x if m == "tasso_usa_10" else np.log(x)
        M[m] = pd.DataFrame({c: taglia_salti(x) for c in coppie})
    crisi = taglia_salti(np.log(su_griglia(g["fEWI"]["nav"].dropna(), G)) - np.log(su_griglia(g["fEWG"]["nav"].dropna(), G)))
    M["crisi_euro"] = pd.DataFrame({c: crisi for c in coppie})
    borsa = {v: np.log(su_griglia(g["y" + s], G)) for v, s in BORSE.items()}
    rend = {v: su_griglia(g["r" + v], G) for v in BORSE if g["r" + v] is not None}
    flusso = {"USD": pd.Series(0.0, G)}
    for v, ts in FONDI.items():
        tot = 0
        for t in ts.split():
            f = su_griglia(g["f" + t]["nav"].dropna(), G); q = su_griglia(g["f" + t]["quote"].dropna(), G)
            tot = tot + ((q - q.shift(1)) * f / (q.shift(1) * f.shift(1))).fillna(0)
        flusso[v] = tot.cumsum()
    for nome, fonte in (("borse_di_casa", borsa), ("rendimenti_2a", rend), ("soldi_fondi", flusso)):
        M[nome] = pd.DataFrame({c: taglia_salti(fonte[c[:3]] - fonte[c[3:]]) if c[:3] in fonte and c[3:] in fonte else pd.Series(np.nan, G) for c in coppie})
    if anticipa: M[anticipa] = M[anticipa].shift(-giorni_di_anticipo)
    return M


def segnali(r, G, coppie=TUTTE, **k):
    """Z[giorno, coppia, tema]: 0 se il canale è spento. esiste[coppia, motore]. vol[giorno, coppia]. Tutto noto la mattina del giorno."""
    ch = r["chiusa"][coppie].reindex(G).ffill()
    P = np.log(ch)
    ieri = P.shift(1)
    M = motori(r, G, coppie, **k)
    Z = np.zeros((len(G), len(coppie), len(TEMI)), dtype=np.float32); vivo = np.zeros_like(Z, dtype=bool)
    esiste = np.array([[bool(M[m][c].notna().any()) for m in MOTORI] for c in coppie])
    for mi, m in enumerate(MOTORI):
        X = M[m]; L = RITARDO[m]
        dp, dm = P.diff(5), X.diff(5)
        cor = dp.rolling(250).corr(dm)
        b = cor * dp.rolling(250).std() / dm.rolling(250).std()
        cor, b = cor.shift(L).replace([np.inf, -np.inf], np.nan), b.shift(L).replace([np.inf, -np.inf], np.nan)
        on = (cor.abs() >= 0.20) & (cor.abs() <= 1.000001)
        for hi, h in enumerate(ORIZZONTI):
            x, q = X.diff(h).shift(L), ieri.diff(h)
            vx, vq, cv = x.rolling(250).var(), q.rolling(250).var(), x.rolling(250).cov(q)
            for li, lettura in enumerate(LETTURE):
                if lettura == "segui":
                    z = np.sign(cor) * x / np.sqrt(vx.where(vx > 1e-14))
                else:
                    var = b * b * vx + vq - 2 * b * cv
                    z = (b * x - q) / np.sqrt(var.where(var > 1e-14))
                z = (z.clip(-2, 2) / 2)
                a = (on & z.notna()).to_numpy()
                t = mi * 6 + li * 3 + hi
                vivo[:, :, t] = a; Z[:, :, t] = np.where(a, z.fillna(0).to_numpy(), 0)
    vol = P.diff().rolling(60).std().shift(1).to_numpy()
    return Z, vivo, esiste, vol


def covarianze(r, G):
    P = np.log(r["chiusa"][USD7].reindex(G).ffill()).diff() * SEGNO7
    P.columns = CCY
    C = P.rolling(60).cov().to_numpy().reshape(len(G), 7, 7) * 260
    return np.concatenate([np.full((1, 7, 7), np.nan), C[:-1]])          # fino a ieri


def porta(e, C, obiettivo):
    """e[..., 7] portata all'oscillazione attesa voluta; zero dove e è zero o la covarianza manca."""
    e = np.nan_to_num(e)
    if np.isnan(C).any(): return np.zeros_like(e)
    v = np.einsum("...i,ij,...j->...", e, C, e)
    return np.where(v[..., None] > 1e-18, e * obiettivo / np.sqrt(np.maximum(v, 1e-18))[..., None], 0.0)


def posizioni_temi(Z, vivo, vol, C):
    """X[giorno, tema, 7]: posizione voluta di ogni tema al 10% (zero con meno di 3 canali vivi)."""
    z, a, v = Z[:, G28, :], vivo[:, G28, :], vol[:, G28]
    ok = a & np.isfinite(v)[:, :, None] & (np.nan_to_num(v) > 0)[:, :, None]
    n = ok.sum(axis=1)
    w = np.where(ok, z / np.where(np.isfinite(v) & (v > 0), v, 1)[:, :, None], 0)
    E = np.einsum("dpt,pc->dtc", w, INC) / np.maximum(n, 1)[:, :, None]
    E = np.where((n >= 3)[:, :, None], E, 0)
    return np.stack([porta(E[d], C[d], 0.10) for d in range(len(E))])


def posizioni_canali(Z, vivo, vol, C):
    """X[giorno, coppia x tema, 7] per la versione C: il canale da solo, al 10%."""
    z, a, v = Z[:, G28, :], vivo[:, G28, :], vol[:, G28]
    X = np.zeros((len(Z), len(GRUPPO) * len(TEMI), 7), dtype=np.float32)
    for d in range(len(Z)):
        if np.isnan(C[d]).any(): continue
        vd = np.where(np.isfinite(v[d]) & (v[d] > 0), v[d], np.inf)
        w = np.where(a[d], z[d] / vd[:, None], 0)
        X[d] = porta((w[:, :, None] * INC[:, None, :]).reshape(-1, 7), C[d], 0.10)
    return X


def prezzi_conto(r, G, coppie):
    """Alle 8:05 e alle 17:00: prezzo (l'ultimo noto se manca), dollari per una unità della seconda valuta, e se alle 8:05 si può ordinare."""
    mat = r["mattina"].reindex(G)
    am = mat.where(mat.notna(), r["prima"].reindex(G)).ffill()
    pm = r["chiusa"].reindex(G).ffill()

    def cambio(t, v):
        if v == "USD": return np.ones(len(G))
        return t[v + "USD"].to_numpy() if v + "USD" in TUTTE else 1 / t["USD" + v].to_numpy()

    fam = np.column_stack([cambio(am, c[3:]) for c in coppie]); fpm = np.column_stack([cambio(pm, c[3:]) for c in coppie])
    return am[coppie].to_numpy(), pm[coppie].to_numpy(), fam, fpm, mat[coppie].notna().to_numpy()


def spese_ordini(r, G, coppie):
    """Differenza intera e scarto all'ora dell'ordine (8:05 di Londra più il ritardo del primo prezzo)."""
    base = (G + pd.Timedelta(hours=8, minutes=5)).tz_localize("Europe/London").tz_convert("UTC").tz_localize(None)
    diff = np.column_stack([spese.differenza(c, base + pd.to_timedelta(r["ritardo"][c].reindex(G).fillna(0).to_numpy(), unit="min")) for c in coppie])
    return diff, np.array([spese.scarto(c) for c in coppie])


def conto_carta(X7, r, G, coppie7=USD7):
    """X7[giorno, K, 7] in posizione sulle coppie. g[giorno, K] = guadagno dalla mattina del giorno a quella dopo, dopo mezza differenza e scarto."""
    am, _, fam, _, ok = prezzi_conto(r, G, coppie7)
    diff, sc = spese_ordini(r, G, coppie7)
    rend = np.zeros_like(am)
    rend[:-1] = (am[1:] - am[:-1]) * fam[1:] / (am[:-1] * fam[:-1])
    rend = np.nan_to_num(rend)
    costo = diff / 2 + sc
    K = X7.shape[1]; W = np.zeros((K, 7)); g = np.zeros((len(G), K))
    for d in range(len(G)):
        dW = 0.25 * (X7[d] - W) * ok[d]
        W = W + dW
        g[d] = W @ rend[d] - np.abs(dW) @ costo[d]
    return g


def voti(g, inizio=310):
    """voto[giorno, K] noto la mattina del giorno: ultimi 500 guadagni che finiscono entro la mattina di ieri, almeno 400."""
    t = pd.DataFrame(g.copy()); t.iloc[:inizio] = np.nan
    t = t.shift(2)
    m, s = t.rolling(500, min_periods=400).mean(), t.rolling(500, min_periods=400).std()
    return (m / s.where(s > 1e-12)).to_numpy()


def primi_del_mese(G):
    cal = dati.calendario()
    return set(cal.to_series().groupby([cal.year, cal.month]).first())


def scelta(V, G, quanti):
    """accesi[giorno, K]: il primo giorno di scambio del mese i `quanti` col voto più alto, solo sopra zero."""
    primi = primi_del_mese(G); A = np.zeros(V.shape, dtype=bool); ora = np.zeros(V.shape[1], dtype=bool)
    for d, g in enumerate(G):
        if g in primi:
            v = np.where(np.isfinite(V[d]), V[d], -np.inf)
            i = np.argsort(-v, kind="stable")[:quanti]
            ora = np.zeros(V.shape[1], dtype=bool); ora[i[v[i] > 0]] = True
        A[d] = ora
    return A


def obiettivo(X, A, C, pieno):
    """T[giorno, 7] nelle valute e Tm[giorno, 12, 7] diviso per motore (la somma è T). pieno = quanti accesi valgono il 14%."""
    n = A.sum(axis=1); K = X.shape[1]
    motore = (np.arange(K) % 72) // 6
    Tm = np.zeros((len(X), 12, 7))
    for d in range(len(X)):
        if n[d] == 0: continue
        xa = X[d][A[d]] / n[d]
        e = xa.sum(axis=0)
        v = e @ C[d] @ e
        if not v > 1e-18: continue
        k = 0.14 * n[d] / pieno / np.sqrt(v)
        k *= min(1.0, 5 / (np.abs(e * k).sum() + 1e-30))
        np.add.at(Tm[d], motore[A[d]], xa * k)
    return Tm.sum(axis=1), Tm


def conto_vero(T, r, G, coppie, Tm=None, moltiplica=1.0, soglia=0.10):
    """T[giorno di calendario, coppie] = posizione voluta in volte il conto, con il segno della coppia. Conto in dollari dal 2016."""
    cal = dati.calendario(); idx = G.get_indexer(cal); n = len(coppie)
    am, pm, fam, fpm, ok = (a[idx] for a in prezzi_conto(r, G, coppie))
    diff, sc = spese_ordini(r, G, coppie); diff = diff[idx] * moltiplica
    nl = np.column_stack([spese.notte(c, cal, 1) for c in coppie]); ns = np.column_stack([spese.notte(c, cal, -1) for c in coppie])
    prima = G.get_loc(cal[0]) - 1
    _, pm_t, _, fpm_t, _ = prezzi_conto(r, G, coppie)
    p0, f0 = pm_t[prima], fpm_t[prima]
    E = 10000.0; u = np.zeros(n); um = np.zeros((12, n))
    K = ("netto", "prezzo", "differenza", "scarto", "pagati", "incassati")
    out = {k: np.zeros((len(cal), n)) for k in K}
    st = {"leva": np.zeros(len(cal)), "peso": np.zeros((len(cal), n)), "u_prima": np.zeros((len(cal), n)), "u": np.zeros((len(cal), n)),
          "E_prima": np.zeros(len(cal)), "E": np.zeros(len(cal)), "costo": np.zeros(len(cal)), "motori": np.zeros((len(cal), 12)), "mancati": 0, "leva_ordine": 0.0}
    ordini = []
    for d in range(len(cal)):
        E0 = E; st["E_prima"][d] = E0; st["u_prima"][d] = u
        M, V = am[d], pm[d]
        g1 = np.nan_to_num(u * (M - p0) * fam[d])
        g1m = np.nan_to_num(um * (M - p0) * fam[d])
        Ea = E0 + g1.sum()
        unit = M * fam[d]
        cur = np.nan_to_num(u * unit / Ea)
        delta = 0.25 * (T[d] - cur)
        muove = (np.abs(delta) >= soglia) & ok[d]
        st["mancati"] += int(((np.abs(delta) >= soglia) & ~ok[d]).sum())
        nuovo = cur + np.where(muove, delta, 0)
        lev = np.abs(nuovo).sum(); taglio = 1.0
        if lev > 5:
            taglio = 5 / lev; nuovo = np.where(ok[d], nuovo * taglio, nuovo)
        dw = nuovo - cur
        cd = np.where(dw > 0, dw * diff[d], 0.0) * Ea
        cs = np.abs(dw) * sc * Ea
        cambia = np.abs(dw) > 1e-12
        u_new = np.where(cambia, nuovo * Ea / np.where(cambia, unit, 1), u)
        if Tm is not None:
            bers = Tm[d] * Ea / np.where(ok[d], unit, 1)
            um = np.where(muove[None, :], um + 0.25 * (bers - um), um)
            if taglio < 1: um = um * np.where(ok[d], taglio, 1)[None, :]
        u = u_new
        g2 = np.nan_to_num(u * (V - M) * fpm[d])
        g2m = np.nan_to_num(um * (V - M) * fpm[d])
        val = np.abs(np.nan_to_num(u * V * fpm[d]))
        inte = val * np.where(u > 0, nl[d], np.where(u < 0, ns[d], 0))
        E = E0 + g1.sum() + g2.sum() - cd.sum() - cs.sum() + inte.sum()
        pr = (g1 + g2) / E0
        out["prezzo"][d] = pr; out["differenza"][d] = cd / E0; out["scarto"][d] = cs / E0
        out["pagati"][d] = np.minimum(inte, 0) / E0; out["incassati"][d] = np.maximum(inte, 0) / E0
        out["netto"][d] = pr - cd / E0 - cs / E0 + inte / E0
        st["motori"][d] = (g1m + g2m).sum(axis=1) / E0
        st["leva"][d] = val.sum() / E; st["leva_ordine"] = max(st["leva_ordine"], np.abs(nuovo).sum())
        st["peso"][d] = np.nan_to_num(u * V * fpm[d]) / E
        st["u"][d] = u; st["E"][d] = E; st["costo"][d] = cd.sum() + cs.sum()
        for i in np.flatnonzero(cambia):
            ordini.append((d, i, dw[i], cur[i], nuovo[i], cd[i] / Ea, cs[i] / Ea))
        p0 = V
    st["ordini"] = ordini; st["giorni"] = cal
    return {k: pd.DataFrame(v, index=cal, columns=coppie) for k, v in out.items()}, st


def prepara(r, **k):
    """Segnali, posizioni dei temi, voti e scelta (A e B)."""
    G = griglia()
    Z, vivo, esiste, vol = segnali(r, G, **k)
    C = covarianze(r, G)
    X = posizioni_temi(Z, vivo, vol, C)
    g = conto_carta(X * SEGNO7, r, G)
    V = voti(g)
    A = scelta(V, G, 18)
    return {"G": G, "Z": Z, "vivo": vivo, "esiste": esiste, "vol": vol, "C": C, "X": X, "g": g, "V": V, "A": A}


def versione(s, r, nome, **k):
    """T nelle coppie col dollaro sui giorni di calendario, poi il conto vero. Per la C serve s['XC'], s['AC']."""
    G = s["G"]
    if nome == "A": T, Tm = obiettivo(s["X"], s["A"], s["C"], 18)
    elif nome == "B": T, Tm = obiettivo(s["X"], np.ones(s["A"].shape, dtype=bool) & (s["V"] > -np.inf).any(axis=1)[:, None], s["C"], 72)
    else:
        if "XC" not in s:
            s["XC"] = posizioni_canali(s["Z"], s["vivo"], s["vol"], s["C"])
            s["gC"] = conto_carta(s["XC"] * SEGNO7.astype(np.float32), r, G)
            s["VC"] = voti(s["gC"])
            s["AC"] = scelta(s["VC"], G, 504)
        T, Tm = obiettivo(s["XC"], s["AC"], s["C"], 504)
    idx = G.get_indexer(dati.calendario())
    return conto_vero((T * SEGNO7)[idx], r, G, USD7, Tm=(Tm * SEGNO7)[idx], **k)
