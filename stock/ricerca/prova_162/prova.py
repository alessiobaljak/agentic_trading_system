"""Prova 162: notte e giorno fra azioni con un modello che impara (regole: REGOLE.md, letture: AMBIGUITA.md).
python3 -m stock.ricerca.prova_162.prova [modelli|esame [barre aste]|futuro|tutto]   (prezzi prima: python3 -m stock.ricerca.prova_162.scarica)"""
import datetime
import json
import math
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.linear_model import Ridge

from stock.ricerca import dati_comuni as dc
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.vault import controlla_serie, taglia
from stock.ricerca.prova_001.esame import esame, misure, sharpe
from stock.ricerca.prova_006 import prova as p6
from stock.ricerca.prova_013 import prova as p13

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
CACHE = dc.DATI / "ore1545" / "cache"
SEME = 162
N_LATO, PESO, SEC, PRESTITO = p6.N_LATO, p6.PESO, p6.SEC, p6.PRESTITO
ANNI = range(2018, 2025)
MEDIE = (5, 21, 63, 252)
GAMBE = ("NOTTE", "GIORNO")
CAPITALE = 10000.0


# ------------------------------------------------------------------ dati
def carica_dati():
    P, spy, u = p6.carica()
    notte13, elig13, scambi = p6.prepara(P, u)
    cal, col = notte13.index, notte13.columns
    ins = pd.DataFrame(False, index=cal, columns=col)
    gm = {m: set(g["simbolo"]) for m, g in u.groupby("mese")}
    mese = pd.Series(cal.to_period("M").to_timestamp(), index=cal)
    for m, idx in mese.groupby(mese):
        ins.loc[idx.index, [c for c in gm.get(m, set()) if c in col]] = True
    cart = dc.DATI / "ore1545"

    def leggi(schema):
        return pd.concat([pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False) for f in sorted(cart.glob(schema))])

    def tavola(d, c):
        d = d.copy(); d["giorno"] = pd.to_datetime(d["giorno"])
        return d.pivot(index="giorno", columns="simbolo", values=c).reindex(index=cal, columns=col).astype(float)

    g1 = leggi("raw1g_*.csv.gz"); m = leggi("p1545_*.csv.gz")
    rawC, rawV = tavola(g1, "Close"), tavola(g1, "Volume")
    praw = tavola(m, "p1545")
    C = P["Close"]
    d = {"cal": cal, "col": col, "O": P["Open"].where(P["Open"] > 0), "C": C, "V": P["Volume"].astype(float), "rawC": rawC, "rawV": rawV,
         "praw": praw, "P": praw * (C / rawC.where(rawC > 0)), "ins": ins}
    for k in ("O", "C", "V", "rawC", "rawV", "praw", "P"):
        controlla_serie(taglia(d[k]), prova=162)
    return d, spy, notte13, elig13, scambi


def carica_aste(d):
    """Prezzi ufficiali delle aste portati sulla scala aggiustata (AGGIUNTA_ASTE.md); dove mancano resta la barra giornaliera."""
    a = pd.concat([pd.read_parquet(f) for f in sorted((dc.DATI / "aste500").glob("*.parquet"))])
    a = a[a["g"] <= "2024-12-31"].drop_duplicates(["sim", "g"])
    fattore = d["C"] / d["rawC"].where(d["rawC"] > 0)
    fuori, info = dict(d), {}
    for chiave, col_a, barra in (("O", "ap", "O"), ("C", "ch", "C")):
        t = a.pivot(index="g", columns="sim", values=col_a).reindex(index=d["cal"], columns=d["col"]).astype(float)
        x = t.where(t > 0) * fattore
        manca = x.isna() & d[barra].notna()
        diff = (x / d[barra] - 1).where(d["ins"]).stack().abs()
        info[col_a] = {"casi": int(len(diff)), "mediana_assoluta_contro_barra": float(diff.median()), "oltre_0.5pct": float((diff > 0.005).mean()),
                       "oltre_5pct": int((diff > 0.05).sum()), "oltre_30pct": int((diff > 0.3).sum()),
                       "quota_universo_senza_asta": float((manca & d["ins"]).sum().sum() / (d["ins"] & d[barra].notna()).sum().sum())}
        fuori[chiave] = x.where(x.notna(), d[barra])
        fuori["manca_" + chiave] = manca
    return fuori, info


def barre_usate(score, gamba, d):
    """Quanti prezzi d'entrata o d'uscita delle posizioni vengono dalla barra perché l'asta manca."""
    mo, mc = d["manca_O"].to_numpy(), d["manca_C"].to_numpy()
    n = tot = 0
    for i in range(len(d["cal"]) - (1 if gamba == "NOTTE" else 0)):
        sel = scegli(score[i])
        if sel is None:
            continue
        nomi = np.concatenate(sel)
        n += int(mc[i][nomi].sum() + (mo[i + 1] if gamba == "NOTTE" else mo[i])[nomi].sum()); tot += 2 * len(nomi)
    return {"prezzi_dalla_barra": n, "prezzi_in_tutto": tot, "quota": n / tot}


def idonei(d):
    C, P, ins = d["C"], d["P"], d["ins"]
    storia = C.notna().cumsum()
    el_13 = ins & (C >= 5) & (storia >= 60) & C.notna()                         # la 13 (chiusura di t)
    el_n = ins & (P >= 5) & (storia.shift(1).fillna(0) + 1 >= 60) & P.notna()   # noto alle 15:45 di t
    el_g = el_13.shift(1, fill_value=False).astype(bool)                        # noto alla chiusura di t-1
    return {"NOTTE": el_n, "GIORNO": el_g}


def grezzi(d, gamba):
    """I dati d'ingresso (prima della posizione fra i titoli), indicizzati al giorno t della decisione/operazione."""
    O, C, V, P = d["O"], d["C"], d["V"], d["P"]
    notte = O / C.shift(1) - 1
    giorno = C / O - 1

    def r(x, W):
        return x.rolling(W, min_periods=math.ceil(0.9 * W))

    s = 0 if gamba == "NOTTE" else 1          # GIORNO: la notte che finisce all'apertura di t non si usa
    for W in MEDIE:
        yield r(notte, W).mean().shift(s)
    for W in MEDIE:
        yield r(giorno, W).mean().shift(1)
    yield notte.shift(s)                                                       # ultima notte nota
    yield (P / O - 1) if gamba == "NOTTE" else giorno.shift(1)                 # ultimo giorno noto
    yield C.shift(1) / C.shift(6) - 1
    yield C.shift(1) / C.shift(22) - 1
    yield C.shift(22) / C.shift(253) - 1
    yield r(C / C.shift(1) - 1, 21).std().shift(1)
    yield r(d["rawC"] * d["rawV"], 21).mean().shift(1)
    yield (V / r(V, 21).mean().where(lambda z: z > 0)).shift(1)
    yield (C / r(C, 252).max() - 1).shift(1)


def posizione(a, el):
    """a, el: matrici giorni x titoli. Posizione -0,5..+0,5 fra i titoli idonei del giorno; mancante = 0."""
    x = pd.DataFrame(np.where(el & np.isfinite(a), a, np.nan))
    rg = x.rank(axis=1, method="average").to_numpy()
    n = np.isfinite(x.to_numpy()).sum(axis=1, keepdims=True)
    out = (rg - 1) / np.maximum(n - 1, 1) - 0.5
    return np.where(np.isfinite(out), out, 0.0)


def matrice(d, gamba, el):
    """Righe = (giorno, titolo) idonei, solo i giorni con almeno 100 titoli. 17 dati dai prezzi + il giorno della settimana."""
    e = el.to_numpy(); e = e & (e.sum(axis=1) >= 100)[:, None]
    ii, jj = np.nonzero(e)
    X = np.empty((len(ii), 18), dtype=np.float32)
    k = 0
    for g in grezzi(d, gamba):
        X[:, k] = posizione(g.to_numpy(), e)[ii, jj]; k += 1
    X[:, k] = d["cal"].dayofweek.to_numpy()[ii]
    assert k == 17
    return X, ii, jj


def bersaglio(d, gamba, el):
    O, C = d["O"], d["C"]
    r = (O / C.shift(1) - 1).shift(-1) if gamba == "NOTTE" else C / O - 1
    med = r.where(el).median(axis=1)
    return r.sub(med, axis=0).clip(-0.05, 0.05).to_numpy()


def modelli():
    return {"L": Ridge(alpha=1000),
            "A": HistGradientBoostingRegressor(max_iter=200, learning_rate=0.03, max_leaf_nodes=15, min_samples_leaf=2000,
                                               l2_regularization=1.0, random_state=SEME)}


def giorni_allenamento(cal, ii, anno):
    g = np.unique(ii[cal.year.to_numpy()[ii] < anno])
    g = g[g >= cal.searchsorted(pd.Timestamp("2016-01-01"))]
    return g[:-5]


def prevedi(d, gamba, el, anni=ANNI, giorni=None, info=None):
    """Matrici giorni x titoli con la posizione della previsione di L, A e M (nan dove non idoneo o non previsto)."""
    X, ii, jj = matrice(d, gamba, el)
    y = bersaglio(d, gamba, el)[ii, jj]
    cal = d["cal"]; anno_r = cal.year.to_numpy()[ii]
    grezze = {k: np.full((len(cal), len(d["col"])), np.nan) for k in ("L", "A")}
    for Y in anni:
        g = giorni_allenamento(cal, ii, Y)
        tr = np.isin(ii, g) & np.isfinite(y)
        te = anno_r == Y
        if giorni is not None:
            te &= np.isin(ii, giorni)
        for nome, m in modelli().items():
            m.fit(X[tr], y[tr])
            grezze[nome][ii[te], jj[te]] = m.predict(X[te])
            if info is not None:
                info.append({"gamba": gamba, "anno": int(Y), "modello": nome, "righe": int(tr.sum()), "fino_a": str(cal[g[-1]].date()),
                             "alberi": int(m.n_iter_) if nome == "A" else None,
                             "coefficienti": [round(float(c), 6) for c in m.coef_] if nome == "L" else None})
    fatti = np.isfinite(grezze["L"])
    pos = {k: np.where(fatti, posizione(v, fatti), np.nan) for k, v in grezze.items()}
    pos["M"] = (pos["L"] + pos["A"]) / 2
    return pos


# ------------------------------------------------------------------ portafoglio
def scegli(s):
    """s: punteggi di un giorno (nan = non idoneo). Parità: ordine alfabetico."""
    idx = np.flatnonzero(np.isfinite(s))
    if len(idx) < 100:
        return None
    v = s[idx]
    return idx[np.argsort(-v, kind="stable")[:N_LATO]], idx[np.argsort(v, kind="stable")[:N_LATO]]


def serie_gamba(gamba, score, d, scambi, tassi, extra=0.0, prezzo_quote=None, diario=None):
    """Serie netta. prezzo_quote: prezzo vero con cui si contano le azioni intere (100 $ per nome); None = pesi uguali."""
    cal = d["cal"]; O, C = d["O"].to_numpy(), d["C"].to_numpy()
    sc = scambi.shift(1).to_numpy(); idon = np.isfinite(score)
    if gamba == "NOTTE":
        ret = np.full_like(O, np.nan); ret[:-1] = O[1:] / C[:-1] - 1
    else:
        ret = C / O - 1
    out = {}
    for i in range(len(cal) - (1 if gamba == "NOTTE" else 0)):
        sel = scegli(score[i])
        if sel is None:
            continue
        lu, co = sel
        nomi = np.concatenate([lu, co])
        segni = np.r_[np.ones(len(lu)), -np.ones(len(co))]
        if prezzo_quote is None:
            w = np.full(len(nomi), PESO)
        else:
            p = prezzo_quote[i][nomi]
            buono = np.isfinite(p) & (p > 0)
            w = np.zeros(len(nomi))
            w[buono] = np.floor(CAPITALE * PESO / p[buono]) * p[buono] / CAPITALE
        rr = np.nan_to_num(ret[i][nomi])
        lordo = float(np.sum(w * segni * rr))
        el_idx = np.flatnonzero(idon[i]); v = sc[i][el_idx]
        top = set(el_idx[np.argsort(-np.nan_to_num(v, nan=-1), kind="stable")[:100]])
        costo = float(sum(wi * (sum(tassi["top100" if j in top else "altre"]) + 2 * extra) for wi, j in zip(w, nomi)))
        costo += SEC * float(w.sum())          # come la 13: SEC x 1,0 di lordo
        if gamba == "NOTTE":
            costo += PRESTITO * (cal[i + 1] - cal[i]).days * float(w[len(lu):].sum())
            giorno = cal[i + 1]
        else:
            giorno = cal[i]
        out[giorno] = lordo - costo
        if diario is not None:
            estremi = np.abs(rr) > 0.3
            diario.append((giorno, gamba, float(np.sum((w * segni * rr)[estremi])), int(estremi.sum()), int((~np.isfinite(ret[i][nomi])).sum())))
    return pd.Series(out, dtype=float).sort_index()


def unisci(n, g):
    a = pd.concat([n, g], axis=1, join="inner")
    return (1 + a.iloc[:, 0]) * (1 + a.iloc[:, 1]) - 1


# ------------------------------------------------------------------ lettura
def quote_periodi(x):
    out = {"giorni": float((x > 0).mean())}
    for nome, f in (("settimane", "W-FRI"), ("mesi", "ME")):
        p = (1 + x).resample(f).prod(min_count=1).dropna() - 1
        out[nome] = float((p > 0).mean())
    return out


def scarto_zero(serie_extra):
    """serie_extra(s) = serie con s in più per lato; bisezione sulla media giornaliera."""
    if serie_extra(0.0).mean() <= 0:
        return 0.0
    a, b = 0.0, 0.0005
    while serie_extra(b).mean() > 0:
        b *= 2
    for _ in range(16):
        m = (a + b) / 2
        a, b = (m, b) if serie_extra(m).mean() > 0 else (a, m)
    return (a + b) / 2


def leggi_serie(x, cc, spy_cc, sh_versioni):
    c = cc.reindex(x.index); conto = x + c
    e = esame(conto, spy_cc.reindex(x.index), contanti=cc, sharpe_versioni=sh_versioni, n_versioni=9)
    m = e["misure"]
    reg = p6.regressione(x, spy_cc.reindex(x.index) - c)
    peggio, media = float(x.min()), float(x.mean())
    vinti = float(x[x > 0].mean())
    return {"giorni_n": len(x), "annuo": m["annuo_composto"], "sharpe": m["sharpe"], "t_robusto": e["in_vigore"]["t_robusto"],
            "prob": e["in_vigore"]["probabilita"], "prob_sconto9": e["esame"]["sconto"]["probabilita"], "discesa": m["discesa_max"],
            "quote": quote_periodi(x), "quote_con_interessi": quote_periodi(conto), "giorno_peggiore": peggio,
            "giorno_peggiore_data": str(x.idxmin().date()), "giorni_per_recuperare": float(-peggio / media) if media > 0 else None,
            "giorni_vincenti_per_recuperare": float(-peggio / vinti),
            "anni_non_positivi": e["esame"]["anni_non_positivi"], "per_anno": e["per_anno_composto"], "beta": reg["beta"], "t_alfa": reg["t_alfa"],
            "annuo_conto_con_interessi": misure(conto)["annuo_composto"], "discesa_conto": misure(conto)["discesa_max"],
            "passa_esame_e_confronto": e["esame"]["passa_esame_e_confronto"], "motivi": e["esame"]["motivi"],
            "prob_batte_spy": e["confronto_spy"]["probabilita_di_battere_lo_spy"],
            "spy": {"sharpe": e["confronto_spy"]["misure"]["sharpe"], "annuo_oltre": e["confronto_spy"]["misure"]["annuo_composto"],
                    "discesa": e["confronto_spy"]["misure"]["discesa_max"]}}


def registra(variante, parametri, giorni, sh, annuo, esito, note=""):
    f = QUI / "varianti.csv"
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 162, "variante": variante,
                       "parametri": parametri, "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_oltre_contanti": annuo,
                       "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


# ------------------------------------------------------------------ passi
def passo_modelli():
    d, *_ = carica_dati()
    el = idonei(d); info = []
    CACHE.mkdir(parents=True, exist_ok=True)
    for gamba in GAMBE:
        pos = prevedi(d, gamba, el[gamba], info=info)
        np.savez_compressed(CACHE / f"pos_{gamba}.npz", **pos)
        print("fatto", gamba, flush=True)
    json.dump(info, open(RIS / "allenamenti.json", "w"), indent=1)


def passo_esame(lettura="barre"):
    d, spy, notte13, elig13, scambi = carica_dati()
    el = idonei(d)
    tassi = p13.tassi_da_costi()["1 C_posizioni"]
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna()
    pos = {g: dict(np.load(CACHE / f"pos_{g}.npz")) for g in GAMBE}
    prezzo = {"NOTTE": d["praw"].to_numpy(), "GIORNO": d["rawC"].shift(1).to_numpy()}
    zero = {"top100": (0.0, 0.0), "altre": (0.0, 0.0)}
    sg = notte13.rolling(252, min_periods=math.ceil(0.9 * 252)).mean().where(elig13).to_numpy()   # la 13: stesse posizioni
    dp, tp, info_aste = (d, tassi, None)
    if lettura == "aste":
        dp, info_aste = carica_aste(d)
        tp = zero                     # l'asta è il prezzo vero: niente C_posizioni

    def versione(mod, quale, extra=0.0, quote=False, diario=None):
        s = {g: serie_gamba(g, pos[g][mod], dp, scambi, tp, extra, prezzo[g] if quote else None, diario)
             for g in (GAMBE if quale == "TUTTI" else (quale,))}
        return unisci(s["NOTTE"], s["GIORNO"]) if quale == "TUTTI" else s[quale]

    nomi = [(m, q) for m in ("L", "A", "M") for q in ("NOTTE", "GIORNO", "TUTTI")]
    diario = []
    serie = {f"{m}_{q}": versione(m, q, diario=diario if m == "M" and q != "TUTTI" else None) for m, q in nomi}
    # la 13 di riferimento, con il suo codice
    r13, _ = p13.serie_notte(tassi, notte13, elig13, scambi)
    # controllo: le stesse posizioni rifatte qui, a spese di scambio zero, devono dare la serie «tasse» della 13
    mio = serie_gamba("NOTTE", sg, d, scambi, zero)
    identita13 = float((mio.reindex(r13["tasse"].index) - r13["tasse"]).abs().max())
    s13 = serie_gamba("NOTTE", sg, dp, scambi, zero) if lettura == "aste" else r13["netto"]
    vecchia = pd.read_csv(p13.RIS / "serie_1.csv", index_col="giorno", parse_dates=True)["netto"]
    scarto13 = {"giorni_salvati": len(vecchia), "giorni_rifatti": len(r13["netto"]),
                "differenza_massima": float((r13["netto"].reindex(vecchia.index) - vecchia).abs().max())}
    comuni = s13.index
    for x in serie.values():
        comuni = comuni.intersection(x.index)
    serie = {k: v.reindex(comuni) for k, v in serie.items()}
    serie["13"] = s13.reindex(comuni)
    cc = contanti_giornalieri(d["cal"])
    tab = pd.DataFrame(serie)
    tab["contanti"] = cc.reindex(comuni); tab["SPY"] = spy_cc.reindex(comuni)
    controlla_serie(tab, prova=162)
    nome_serie = "serie.csv" if lettura == "barre" else "serie_aste.csv"
    tab.to_csv(RIS / nome_serie, index_label="giorno")
    sh = [sharpe(serie[f"{m}_{q}"]) for m, q in nomi]
    ris = {}
    for nome in [f"{m}_{q}" for m, q in nomi] + ["13"]:
        try:
            if nome == "13":
                def fx(e):                                    # la 13: lordo 1,0 per notte, due lati
                    return (s13 - 2 * e).reindex(comuni)
            else:
                m, q = nome.split("_")

                def fx(e, m=m, q=q):
                    return versione(m, q, extra=e).reindex(comuni)
            r = leggi_serie(serie[nome], cc, spy_cc, sh)
            r["costi"] = {lab: leggi_serie(fx(e), cc, spy_cc, sh) for lab, e in (("piu_0.02pct", 0.0002), ("piu_0.05pct", 0.0005))}
            r["scarto_che_azzera_per_lato"] = scarto_zero(fx)
            letture = [("base", r)] + list(r["costi"].items())
            if nome != "13":
                r["quote_intere"] = leggi_serie(versione(m, q, quote=True).reindex(comuni), cc, spy_cc, sh)
                letture.append(("quote intere (lettura)", r["quote_intere"]))
            ris[nome] = r
            for lab, rr in letture:
                registra(nome if nome != "13" else "13 riferimento", f"{lettura}: {lab}", rr["giorni_n"], round(rr["sharpe"], 3), round(rr["annuo"], 4),
                         "passa esame" if rr["passa_esame_e_confronto"] else "non passa: " + "; ".join(rr["motivi"]),
                         ("V0 " if nome == "M_NOTTE" else "") + ("lettura che decide" if lettura == "aste" else "prima lettura"))
        except Exception as ex:
            traceback.print_exc()
            registra(nome, lettura, 0, "", "", "FALLITA: " + repr(ex))
    # anomalie
    el13 = elig13.reindex(comuni)
    manca = (el13 & d["P"].reindex(comuni).isna()).sum().sum() / el13.sum().sum()
    rapp = (d["praw"] / d["rawC"] - 1).where(elig13).stack()
    adj = (d["C"] / d["rawC"]).where(d["ins"]).stack()
    diar = pd.DataFrame(diario, columns=["g", "gamba", "contributo_estremi", "n_estremi", "n_senza_prezzo"])
    diar = diar[diar["g"].isin(comuni)]
    anom = {"quota_idonei_13_senza_1545": float(manca), "idonei_mediana": {g: float(el[g].reindex(comuni).sum(axis=1).median()) for g in GAMBE},
            "senza_chiusura_raw_fra_universo": float((d["ins"] & d["C"].notna() & d["rawC"].isna()).sum().sum() / (d["ins"] & d["C"].notna()).sum().sum()),
            "rapporto_1545_chiusura": {"mediana_assoluta": float(rapp.abs().median()), "oltre_5pct": int((rapp.abs() > 0.05).sum()),
                                       "oltre_30pct": int((rapp.abs() > 0.3).sum()), "casi": int(len(rapp))},
            "chiusura_aggiustata_su_grezza": {"mediana": float(adj.median()), "oltre_5_volte": int(((adj > 5) | (adj < 0.2)).sum())},
            "M_posizioni_oltre_30pct": diar.groupby("gamba")[["contributo_estremi", "n_estremi", "n_senza_prezzo"]].sum().to_dict("index"),
            "riproduzione_13": scarto13, "identita_posizioni_13": identita13,
            "correlazione_con_13": {k: float(v.corr(serie["13"])) for k, v in serie.items()},
            "M_NOTTE_media_annua": float(serie["M_NOTTE"].mean() * 252),
            "M_NOTTE_media_annua_senza_10_giorni_migliori": float(serie["M_NOTTE"].drop(serie["M_NOTTE"].nlargest(10).index).mean() * 252)}
    if lettura == "aste":
        anom["aste"] = info_aste
        anom["barra_al_posto_dell_asta"] = {f"{m}_{g}": barre_usate(pos[g][m], g, dp) for m in ("L", "A", "M") for g in GAMBE}
        anom["barra_al_posto_dell_asta"]["13"] = barre_usate(sg, "NOTTE", dp)
    json.dump({"versioni": ris, "anomalie": anom, "tassi": tp},
              open(RIS / ("risultati.json" if lettura == "barre" else "risultati_aste.json"), "w"), indent=1, default=str)
    for n, r in ris.items():
        q = r["quote"]
        print(f"{n:9s} ann {r['annuo']*100:6.1f} Sh {r['sharpe']:5.2f} t {r['t_robusto']:5.2f} disc {r['discesa']*100:6.1f} "
              f"g/s/m {q['giorni']*100:.1f}/{q['settimane']*100:.0f}/{q['mesi']*100:.0f} peg {r['giorno_peggiore']*100:.1f} neg {r['anni_non_positivi']} "
              f"zero {r['scarto_che_azzera_per_lato']*1e4:.2f}pb p9 {r['prob_sconto9']:.2f}")
    print(lettura, "| riproduzione 13", scarto13, "identità", identita13, "| senza 15:40", round(float(manca), 4))


# ------------------------------------------------------------------ prova di non guardare il futuro
def passo_futuro():
    d, *_ = carica_dati()
    cal = d["cal"]
    salvate = {g: dict(np.load(CACHE / f"pos_{g}.npz")) for g in GAMBE}
    out = []
    for data in ("2018-06-15", "2021-03-17", "2024-08-05"):
        i = cal.get_loc(pd.Timestamp(data))
        for gamba in GAMBE:
            t = {k: (v.iloc[:i + 1].copy() if isinstance(v, pd.DataFrame) else v) for k, v in d.items()}
            t["cal"] = cal[:i + 1]
            # tutto ciò che all'ora della decisione non è noto si cancella
            for k in ("C", "V", "rawC", "rawV") + (() if gamba == "NOTTE" else ("O", "P", "praw")):
                t[k].iloc[i] = np.nan
            pos = prevedi(t, gamba, idonei(t)[gamba], anni=[cal[i].year], giorni=[i])
            for m in ("L", "A", "M"):
                a, b = pos[m][i], salvate[gamba][m][i]
                out.append({"data": data, "gamba": gamba, "modello": m, "stessi_titoli": bool(np.array_equal(np.isfinite(a), np.isfinite(b))),
                            "differenza_massima": float(np.nanmax(np.abs(a - b))) if np.isfinite(a).any() else float("nan"),
                            "titoli": int(np.isfinite(a).sum())})
            print(data, gamba, [(o["stessi_titoli"], o["differenza_massima"], o["titoli"]) for o in out[-3:]], flush=True)
    json.dump(out, open(RIS / "prova_futuro.json", "w"), indent=1)


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else "tutto"
    if cosa in ("modelli", "tutto"):
        passo_modelli()
    if cosa in ("esame", "tutto"):
        for lettura in (sys.argv[2:] or ["barre", "aste"]):
            passo_esame(lettura)
    if cosa in ("futuro", "tutto"):
        passo_futuro()
