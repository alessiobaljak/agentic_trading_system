"""Prova 127: «Stocks in Play» (la 124) con entrata e stop sulle barre al minuto. Regole: REGOLE.md, letture: AMBIGUITA.md.
Dalla radice:  python3 -m stock.ricerca.prova_127.prova fermata    (V1 in lettura ottimista, SOLO lordo per operazione: regola di fermata)
               python3 -m stock.ricerca.prova_127.prova b          (6 varianti + controlli a, d, e; solo se la fermata non scatta)
               python3 -m stock.ricerca.prova_127.prova campione   (sceglie il campione dei controlli a caso, seme 127)
               python3 -m stock.ricerca.prova_127.prova c          (controlli a caso b, c; dopo lo scarico del campione)
Solo dati fino al 31/12/2024."""
import datetime
import hashlib
import json
import sys
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001.esame import esame, sharpe
from stock.ricerca.prova_124 import scarica as S124
from stock.ricerca.vault import FINE_SVILUPPO, controlla_serie

QUI = Path(__file__).parent
RIS = QUI / "risultati"; RIS.mkdir(exist_ok=True)
DATI = QUI / "dati"
R124 = QUI.parent / "prova_124" / "dati" / "operazioni.pkl"
SEME = 127
CONTO = 40000.0
SEC = 0.00206 / 100
MINIMO = 0.0002                       # scarto minimo 0,02% (README) per l'uscita con lo stop
NMIN = 390                            # minuti 9:30..15:59
T_PRIMO = 5                           # minuto 9:35: primo minuto d'entrata
T_ULTIMO = 364                        # minuto 15:34: ultimo minuto d'entrata
LAST_STOP = 384                       # 15:54: ultimo minuto in cui si controlla lo stop
ULT = 385                             # 15:55: uscita
NTIT = 20


# ------------------------------------------------------------------ dati
def _offset(g):
    return int(pd.Timestamp(g.year, g.month, g.day, 12, tz=S124.NY).utcoffset().total_seconds() // 60)


def carica_giorno(g, prefisso="m"):
    """Barre al minuto di un giorno: (simboli, O, H, L, C) con matrici (n, 390), NaN dove manca la barra o il volume è 0."""
    f = DATI / f"{prefisso}_{g.date()}.csv.gz"
    d = pd.read_csv(f, dtype={"simbolo": str}, keep_default_na=False)
    if d.empty:
        return np.array([], dtype=str), None, None, None, None
    t = pd.to_datetime(d["ora"], utc=True)
    d["slot"] = (t.dt.hour * 60 + t.dt.minute).to_numpy() + _offset(g) - 570
    d = d[(d["slot"] >= 0) & (d["slot"] < NMIN) & (d["Volume"] > 0) & (d["Close"] > 0) & (d["High"] >= d["Low"])]
    sy, inv = np.unique(d["simbolo"].to_numpy(), return_inverse=True)
    A = {k: np.full((len(sy), NMIN), np.nan) for k in ("Open", "High", "Low", "Close")}
    for k in A:
        A[k][inv, d["slot"].to_numpy()] = d[k].to_numpy(float)
    return sy, A["Open"], A["High"], A["Low"], A["Close"]


def prima_barra(O, H, L, C, b=5):
    """La barra da b minuti 9:30..: apertura del primo minuto esistente, chiusura dell'ultimo, massimo, minimo."""
    n = len(O); idx = np.arange(n)
    with np.errstate(all="ignore"):
        esiste = ~np.isnan(O[:, :b])
        ok = esiste.any(1)
        prim = np.where(ok, esiste.argmax(1), 0); ult = np.where(ok, b - 1 - esiste[:, ::-1].argmax(1), 0)
        o0 = np.where(ok, O[idx, prim], np.nan); c0 = np.where(ok, C[idx, ult], np.nan)
        h0 = np.where(ok, np.nanmax(np.where(esiste, H[:, :b], -np.inf), axis=1), np.nan)
        l0 = np.where(ok, np.nanmin(np.where(esiste, L[:, :b], np.inf), axis=1), np.nan)
    return o0, h0, l0, c0


# ------------------------------------------------------------------ il motore minuto per minuto
def simula(O, H, L, C, d, livello, dist, s_in, s_out, lettura="media", mercato=False, mult=1.0):
    """Vettoriale su n titoli di un giorno. O,H,L,C: (n,390). d = +1 lungo, -1 corto, 0 = niente. livello = prezzo dell'ordine stop (massimo/minimo della prima barra).
    dist = distanza dello stop in $ dal prezzo d'entrata con scarto. s_in, s_out = scarti M1 (mediana per anno e fascia); mult li moltiplica (controllo d).
    Ritorna ok, t (minuto d'entrata), e, x (prezzi con lo scarto), e_raw, x_raw (senza scarto), fermato."""
    n = len(d); idx = np.arange(n); dd = d[:, None]
    Os = O * dd; Hs = np.where(dd > 0, H, -L); Ls = np.where(dd > 0, L, -H); Cs = C * dd
    ls = d * livello
    with np.errstate(invalid="ignore"):
        if mercato:
            t = np.full(n, T_PRIMO); ok = (d != 0) & ~np.isnan(O[:, T_PRIMO]); base = Os[:, T_PRIMO]
        else:
            tocca = Hs[:, T_PRIMO:T_ULTIMO + 1] >= ls[:, None]
            ok = (d != 0) & tocca.any(1); t = T_PRIMO + tocca.argmax(1)
            base = np.maximum(ls, Os[idx, t])
        e_raw = d * base
        e = e_raw * (1 + d * s_in * mult)
        stop_s = d * e - dist                                           # nello spazio col segno
        k = np.arange(NMIN)[None, :]
        toc = (Ls <= stop_s[:, None]) & (k >= t[:, None]) & (k <= LAST_STOP)
        if lettura == "media":
            toc[idx, t] = Cs[idx, t] <= stop_s
        elif lettura == "ottimista":
            toc[idx, t] = False
        elif lettura != "prudente":
            raise ValueError(lettura)
        ferm = toc.any(1) & ok
        kk = toc.argmax(1)
        px_s = np.where(kk == t, stop_s, np.minimum(stop_s, Os[idx, kk]))
        px = d * px_s
        sb = np.maximum(MINIMO, (H[idx, kk] - L[idx, kk]) / C[idx, kk] / 2) * mult
        x_stop = px * (1 - d * sb)
        # uscita normale: apertura della prima barra esistente fra 15:55 e 15:59, altrimenti l'ultima chiusura del giorno
        p = np.full(n, np.nan)
        for j in range(NMIN - 1, ULT - 1, -1):
            p = np.where(np.isnan(O[:, j]), p, O[:, j])
        ultimo = NMIN - 1 - (~np.isnan(C))[:, ::-1].argmax(1)
        p = np.where(np.isnan(p), C[idx, ultimo], p)
        x_fin = p * (1 - d * s_out * mult)
        x = np.where(ferm, x_stop, x_fin); x_raw = np.where(ferm, px, p)
    ok = ok & ~np.isnan(e) & ~np.isnan(x) & (e > 0)
    return ok, t, e, x, e_raw, x_raw, ferm & ok


# ------------------------------------------------------------------ preparazione: operazioni di ogni titolo e giorno per configurazione
def scelta_titoli():
    from stock.ricerca.prova_127.scarica import scelta_titoli as s
    return s()


def feature_124():
    """Per ogni giorno i 20 titoli della 124, con distanza dello stop (10% ATR), scarti M1 e classifica."""
    R = pd.read_pickle(R124); R = R[R["giorno"] <= FINE_SVILUPPO]
    out = {}
    for i, x in R.groupby("i"):
        x = x[x["rv5"] >= 1.0].sort_values("rv5", ascending=False, kind="stable").head(NTIT)
        if len(x):
            out[x["giorno"].iloc[0]] = x.reset_index(drop=True)
    return out


# configurazioni: nome -> (moltiplicatore dello stop, lettura, mercato, contraria, mult scarti)
def configurazioni(solo=None):
    c = {
        "base_ott": dict(sm=1.0, lett="ottimista", mercato=False, contraria=False, mult=1.0),
        "base_media": dict(sm=1.0, lett="media", mercato=False, contraria=False, mult=1.0),
        "base_prud": dict(sm=1.0, lett="prudente", mercato=False, contraria=False, mult=1.0),
        "stop25": dict(sm=2.5, lett="media", mercato=False, contraria=False, mult=1.0),
        "stop50": dict(sm=5.0, lett="media", mercato=False, contraria=False, mult=1.0),
        "mercato": dict(sm=1.0, lett="media", mercato=True, contraria=False, mult=1.0),
        "contraria": dict(sm=1.0, lett="media", mercato=False, contraria=True, mult=1.0),
        "scarto2": dict(sm=1.0, lett="media", mercato=False, contraria=False, mult=2.0),
    }
    return {k: v for k, v in c.items() if solo is None or k in solo}


def prepara(configs, prefisso="m", feat=None, sel=None):
    """Per ogni giorno e configurazione le operazioni dei titoli: DataFrame per configurazione (una riga per titolo, stesso ordine di `feat`)."""
    feat = feat if feat is not None else feature_124()
    out = {k: [] for k in configs}; diff = []
    for n_g, (g, F) in enumerate(sorted(feat.items())):
        if sel is not None and g not in sel:
            continue
        f = DATI / f"{prefisso}_{g.date()}.csv.gz"
        if not f.exists():
            continue
        sy, O, H, L, C = carica_giorno(g, prefisso)
        if O is None:
            continue
        pos = pd.Series(np.arange(len(sy)), index=sy)
        ok_s = F["simbolo"].isin(sy).to_numpy()
        G = F[ok_s].reset_index(drop=True)
        if G.empty:
            continue
        w = pos[G["simbolo"]].to_numpy()
        O, H, L, C = O[w], H[w], L[w], C[w]
        o0, h0, l0, c0 = prima_barra(O, H, L, C)
        with np.errstate(invalid="ignore"):
            d = np.sign(c0 - o0)
        d = np.where(np.isnan(d), 0.0, d)
        diff.append((g, len(G), int((d != G["d"].to_numpy()).sum())))
        dist0 = G["dist"].to_numpy(); sin = G["sin"].to_numpy(); sout = G["sout"].to_numpy()
        for nome, c in configs.items():
            dir_ = -d if c["contraria"] else d
            liv = np.where(dir_ > 0, h0, l0)
            dist = dist0 * c["sm"]
            o = simula(O, H, L, C, dir_, liv, dist, sin, sout, c["lett"], c["mercato"], c["mult"])
            r = G[["i", "giorno", "simbolo", "rv5", "gruppo"]].copy()
            r["d"] = dir_; r["dist"] = dist
            for a_, b_ in zip(("ok", "t", "e", "x", "e_raw", "x_raw", "st"), o):
                r[a_] = b_
            out[nome].append(r)
    res = {k: (pd.concat(v, ignore_index=True) if v else pd.DataFrame()) for k, v in out.items()}
    return res, pd.DataFrame(diff, columns=["giorno", "titoli", "d_diversa_dalla_124"])


# ------------------------------------------------------------------ dimensione e serie (come la 124, ordine = minuto d'entrata)
def dimensiona(ok, t, e, x, d, dist, N, L):
    """Per R estrazioni di k titoli: riempimento in ordine di tempo, rischio 1%/N del conto sulla distanza dello stop, tetto di esposizione L x conto
    (l'esposizione di una posizione fermata dallo stop non si libera), quote intere. Ritorna (profitto netto in $, quote nell'ordine di tempo, ordine)."""
    R, k = ok.shape
    ordine = np.argsort(np.where(ok, t, 9999), axis=1, kind="stable")
    tk = lambda a: np.take_along_axis(a, ordine, 1)
    okS, eS, xS, dS, distS = tk(ok), np.where(tk(ok), tk(e), 1.0), np.where(tk(ok), tk(x), 1.0), tk(d), np.where(tk(ok), tk(dist), 1.0)
    rischio = 0.01 * CONTO / N; tetto = L * CONTO; usato = np.zeros(R); sh = np.zeros((R, k))
    for j in range(k):
        s0 = np.floor(rischio / distS[:, j]); s1 = np.floor((tetto - usato) / eS[:, j])
        s = np.where(okS[:, j], np.maximum(np.minimum(s0, s1), 0.0), 0.0)
        usato += s * eS[:, j]; sh[:, j] = s
    venduto = np.where(dS > 0, xS, eS) * sh
    pnl = (sh * dS * (xS - eS)).sum(1) - SEC * venduto.sum(1)
    return pnl, sh, (okS, eS, xS, dS, distS, ordine)


def serie_da(P, cal, N=20, L=4, solo_lungo=False):
    """P = DataFrame di una configurazione (prepara). Serie giornaliera (profitto/conto) su tutti i giorni di `cal` e dettaglio delle operazioni eseguite."""
    pn = np.zeros(len(cal)); npos = np.zeros(len(cal)); tr = []
    pos_cal = {g: j for j, g in enumerate(cal)}
    for g, x in P.groupby("giorno", sort=True):
        if g not in pos_cal:
            continue
        ok = x["ok"].to_numpy()[None, :].copy(); dd = x["d"].to_numpy()[None, :]
        if solo_lungo:
            ok &= dd > 0
        p, sh, (okS, eS, xS, dS, distS, ordine) = dimensiona(ok, x["t"].to_numpy()[None, :], x["e"].to_numpy()[None, :], x["x"].to_numpy()[None, :], dd, x["dist"].to_numpy()[None, :], N, L)
        pn[pos_cal[g]] = p[0] / CONTO; npos[pos_cal[g]] = (sh[0] > 0).sum()
        tk = lambda c: np.take_along_axis(x[c].to_numpy()[None, :], ordine, 1)[0]
        er, xr, st = tk("e_raw"), tk("x_raw"), tk("st").astype(bool)
        s = sh[0]; m = s > 0
        e_, x_, d_ = eS[0], xS[0], dS[0]
        lordo = d_ * (xr - er) / er; netto = (s * d_ * (x_ - e_) - SEC * np.where(d_ > 0, x_, e_) * s) / np.where(m, s * e_, 1.0)
        for a_ in np.where(m)[0]:
            tr.append((g, lordo[a_], netto[a_], bool(st[a_]), bool(d_[a_] > 0), s[a_] * e_[a_], s[a_] * d_[a_] * (xr[a_] - er[a_])))
    idx = pd.DatetimeIndex(cal, name="giorno")
    T = pd.DataFrame(tr, columns=["giorno", "lordo", "netto", "stop", "lungo", "valore", "lordo_usd"])
    return pd.Series(pn, index=idx), pd.Series(npos, index=idx), T


def lordo_stat(T, P=None):
    """Lordo per operazione: non pesato sulle eseguite (ufficiale), pesato per dollari, e su tutti i segnali prima del tetto."""
    r = {"operazioni": int(len(T)), "lordo_bp": float(T["lordo"].mean() * 1e4) if len(T) else float("nan"),
         "lordo_pesato_bp": float(T["lordo_usd"].sum() / T["valore"].sum() * 1e4) if len(T) else float("nan"),
         "netto_bp": float(T["netto"].mean() * 1e4) if len(T) else float("nan"), "quota_stop": float(T["stop"].mean()) if len(T) else float("nan"),
         "quota_lunghe": float(T["lungo"].mean()) if len(T) else float("nan")}
    r["costo_bp"] = r["lordo_bp"] - r["netto_bp"]
    if P is not None:
        m = P["ok"].to_numpy()
        lordo_sig = P["d"].to_numpy()[m] * (P["x_raw"].to_numpy()[m] - P["e_raw"].to_numpy()[m]) / P["e_raw"].to_numpy()[m]
        r["segnali_prima_del_tetto"] = int(m.sum()); r["lordo_tutti_i_segnali_bp"] = float(lordo_sig.mean() * 1e4)
    return r


# ------------------------------------------------------------------ registro e misure
def registra(variante, parametri, giorni, sh, annuo, esito, note="", scala="giornaliera, barre al minuto"):
    f = QUI / "varianti.csv"
    p = json.dumps(parametri, sort_keys=True, default=str) if not isinstance(parametri, str) else parametri
    r = pd.DataFrame([{"ora_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"), "prova": 127, "variante": variante,
                       "parametri": p, "impronta": hashlib.sha1(p.encode()).hexdigest()[:10], "scala_di_tempo": scala, "commit": "non committato",
                       "seme": SEME, "giorni": giorni, "sharpe_oltre_contanti": sh, "annuo_conto": annuo, "esito": esito, "note": note}])
    r.to_csv(f, mode="a", header=not f.exists(), index=False)


def mis_conto(conto):
    eq = np.cumprod(1 + np.asarray(conto, float))
    if (eq <= 0).any():
        return float("nan"), -1.0
    return float(eq[-1] ** (252 / len(eq)) - 1), float((eq / np.maximum.accumulate(eq) - 1).min())


def calendario():
    cal = S124.calendario()
    return cal[cal >= pd.Timestamp("2016-02-01")]


def contesto():
    """Calendario 2016-02-01..2024-12-31 (come la 124), SPY chiusura-chiusura, contanti."""
    from stock.ricerca import dati_comuni as dc
    cal = calendario()
    spy = dc.barre_alpaca("SPY", "1Day", "2016-01-01", "2024-12-31"); spy.index = spy.index.tz_localize(None).normalize()
    spy_cc = (spy["Close"] / spy["Close"].shift(1) - 1).dropna().reindex(cal)
    cc = contanti_giornalieri(cal); controlla_serie(cc, prova=127)
    return cal, spy_cc, cc


def valuta(x, spy_cc, cc):
    """x = serie del giorno oltre i contanti (tipo E). Conto = contanti + serie; l'esame toglie i contanti UNA volta (contanti=).
    Criterio (brief del 21/12): annuo sul conto sopra lo SPY degli stessi giorni E discesa non peggiore di quella dello SPY degli stessi giorni."""
    cc = cc.reindex(x.index); sp = spy_cc.reindex(x.index)
    e = esame(x + cc, sp, contanti=cc)
    ann, dd = mis_conto(x + cc); sa, sd = mis_conto(sp)
    e["conto"] = {"annuo": ann, "discesa": dd, "spy_annuo": sa, "spy_discesa": sd,
                  "criterio": bool(ann == ann and ann > sa and dd >= sd),
                  "criterio_regole_14_4_e_34": bool(ann == ann and ann > 0.144 and dd >= -0.34)}
    e["correlazione_spy"] = float(x.corr(sp))
    return e


def esito_testo(e, controllo=False):
    motivi = e["esame"]["motivi"] + ([] if e["conto"]["criterio"] else ["criterio del proprietario non soddisfatto"])
    return ("CONTROLLO: " if controllo else "") + ("PASSA esame+criterio" if (not motivi and e["esame"]["passa_esame_e_confronto"]) else "NON PASSA: " + "; ".join(motivi))


# ------------------------------------------------------------------ parti
def parte_fermata():
    """Regola di fermata: V1 lettura ottimista, SOLO lordo per operazione. Nessun'altra misura."""
    cal = calendario()
    cfg = configurazioni(["base_ott"])
    res, diff = prepara(cfg)
    diff.to_csv(RIS / "d_contro_124.csv", index=False)
    P = res["base_ott"]; P.to_pickle(DATI / "ops_fermata_base_ott.pkl")
    x, npos, T = serie_da(P, cal, 20, 4)
    st = lordo_stat(T, P)
    st["giorni_con_dati"] = int(P["giorno"].nunique()); st["titoli_giorno"] = int(len(P))
    json.dump(st, open(RIS / "fermata.json", "w"), indent=1)
    scatta = bool(st["lordo_bp"] < 0)
    esito = "FERMATA: lordo per operazione sotto zero con la lettura ottimista -> non promettente" if scatta else "fermata NON scattata (lordo da zero in su): si procede"
    registra("V1_lettura_ottimista_fermata", {"stop_atr": 0.10, "titoli": 20, "leva": 4, "lettura": "ottimista"}, st["giorni_con_dati"], "", "", esito,
             f"operazioni {st['operazioni']}; lordo {st['lordo_bp']:.2f}bp (pesato {st['lordo_pesato_bp']:.2f}); netto {st['netto_bp']:.2f}bp; costo {st['costo_bp']:.2f}bp; quota stop {st['quota_stop']:.3f}; "
             f"tutti i segnali {st['lordo_tutti_i_segnali_bp']:.2f}bp")
    print(json.dumps(st, indent=0)[:900]); print(esito)
    print("diff direzione contro 124:", int(diff["d_diversa_dalla_124"].sum()), "su", int(diff["titoli"].sum()))
    return st


VAR = {
    "V1": dict(conf="base_media", N=20, L=4), "V2": dict(conf="stop25", N=20, L=4), "V3": dict(conf="stop50", N=20, L=4),
    "V4": dict(conf="base_media", N=20, L=4, solo_lungo=True), "V5": dict(conf="base_media", N=20, L=2), "V6": dict(conf="mercato", N=20, L=4),
    "ctrl_a_direzione_contraria": dict(conf="contraria", N=20, L=4), "ctrl_d_scarto_doppio": dict(conf="scarto2", N=20, L=4),
    "ctrl_e_lettura_prudente": dict(conf="base_prud", N=20, L=4), "ctrl_e_lettura_media": dict(conf="base_media", N=20, L=4),
    "ctrl_e_lettura_ottimista": dict(conf="base_ott", N=20, L=4),
}


def parte_b():
    cal, spy_cc, cc = contesto()
    res, diff = prepara(configurazioni()); ris = {}
    for k, v in res.items():
        v.to_pickle(DATI / f"ops_{k}.pkl")
    for nome, k in VAR.items():
        try:
            x, npos, T = serie_da(res[k["conf"]], cal, k["N"], k["L"], k.get("solo_lungo", False)); controlla_serie(x, prova=127)
            pd.DataFrame({"netto": x, "posizioni": npos}).to_csv(RIS / f"serie_{nome}.csv", index_label="giorno")
            e = valuta(x, spy_cc, cc); dt = lordo_stat(T, res[k["conf"]]); dt["operazioni_anno"] = len(T) / (len(cal) / 252)
            ris[nome] = {"esame": e, "dettaglio": dt}
            c = e["conto"]; m = e["misure"]
            registra(nome, k, m["giorni"], round(m["sharpe"], 3), round(c["annuo"], 4), esito_testo(e, nome.startswith("ctrl")),
                     f"lordo {dt['lordo_bp']:.1f}bp netto {dt['netto_bp']:.1f}bp costo {dt['costo_bp']:.1f}bp; operazioni {dt['operazioni']}; quota stop {dt['quota_stop']:.3f}")
            print(f"{nome[:14]:14s} | op/anno {dt['operazioni_anno']:.0f} | Sh {m['sharpe']:.2f} | t {e['in_vigore']['t_robusto']:.2f} | neg {len(e['esame']['anni_non_positivi'])} | conto {c['annuo']*100:.1f}%/dd {c['discesa']*100:.0f}% "
                  f"(SPY {c['spy_annuo']*100:.1f}/{c['spy_discesa']*100:.0f}) | stop {dt['quota_stop']:.2f} | lordo {dt['lordo_bp']:.1f} netto {dt['netto_bp']:.1f} costo {dt['costo_bp']:.1f} | crit {c['criterio']} | esame {e['esame']['passa_esame_e_confronto']}")
        except Exception as ex:
            traceback.print_exc(); registra(nome, k, 0, "", "", "FALLITA: " + repr(ex))
    json.dump(ris, open(RIS / "risultati.json", "w"), indent=1, default=str)
    return ris


def parte_campione():
    """Campione dei controlli a caso: 250 giorni (seme 127) fra quelli con operazioni; per ogni giorno 20 estrazioni di 20 titoli per (b) e (c)."""
    R = pd.read_pickle(R124); R = R[R["giorno"] <= FINE_SVILUPPO]
    giorni = sorted(R["giorno"].unique())
    rng = np.random.default_rng(SEME)
    scelti = sorted(rng.choice(len(giorni), 250, replace=False)); scelti = [giorni[j] for j in scelti]
    out = {}; est = {}
    for g in scelti:
        x = R[R["giorno"] == g].sort_values("simbolo", kind="stable")
        pool_b = x[x["rv5"] < 1.0]["simbolo"].to_numpy(); pool_c = x["simbolo"].to_numpy()
        e = {}
        for nome, pool in (("b", pool_b), ("c", pool_c)):
            if len(pool) == 0:
                e[nome] = []; continue
            k = min(NTIT, len(pool))
            e[nome] = [list(pool[rng.permutation(len(pool))[:k]]) for _ in range(20)]
        est[str(g.date())] = e
        out[str(g.date())] = sorted({s for nome in ("b", "c") for lst in e[nome] for s in lst})
    json.dump(out, open(RIS / "campione_controlli.json", "w")); json.dump(est, open(RIS / "campione_estrazioni.json", "w"))
    print("giorni", len(out), "titoli-giorno distinti", sum(len(v) for v in out.values()))

def parte_c():
    """Controlli a caso (b) volume relativo sotto 1,0 e (c) universo: 20 estrazioni (seme 127) di 20 titoli sui 250 giorni del campione, lettura media, stesso tetto.
    V1 (lettura media) valutata sugli stessi 250 giorni. Batte il 95° percentile = annuo sul conto E Sharpe oltre i contanti, tutte e due sopra."""
    cal, spy_cc, cc = contesto()
    est = json.load(open(RIS / "campione_estrazioni.json")); giorni = sorted(est)
    R = pd.read_pickle(R124); R = R[R["giorno"] <= FINE_SVILUPPO]
    cfg = configurazioni(["base_media"]); pos_cal = {g: j for j, g in enumerate(cal)}
    feat = {}
    for g in giorni:
        gg = pd.Timestamp(g); x = R[R["giorno"] == gg]
        usati = sorted({s for nome in ("b", "c") for lst in est[g][nome] for s in lst})
        feat[gg] = x[x["simbolo"].isin(usati)].reset_index(drop=True)
    res, diff = prepara(cfg, prefisso="k", feat=feat)
    Pm = res["base_media"]; Pm.to_pickle(DATI / "ops_controlli_base_media.pkl")
    nd = len(giorni); pn = {"b": np.zeros((20, nd)), "c": np.zeros((20, nd))}
    for j, g in enumerate(giorni):
        x = Pm[Pm["giorno"] == pd.Timestamp(g)].set_index("simbolo")
        for nome in ("b", "c"):
            for r, lst in enumerate(est[g][nome]):
                lst = [s for s in lst if s in x.index]
                if not lst:
                    continue
                y = x.loc[lst]
                p, *_ = dimensiona(y["ok"].to_numpy()[None, :], y["t"].to_numpy()[None, :], y["e"].to_numpy()[None, :], y["x"].to_numpy()[None, :], y["d"].to_numpy()[None, :], y["dist"].to_numpy()[None, :], 20, 4)
                pn[nome][r, j] = p[0] / CONTO
    idx = pd.DatetimeIndex([pd.Timestamp(g) for g in giorni]); ccs = cc.reindex(idx)
    v1 = pd.read_csv(RIS / "serie_V1.csv", index_col=0, parse_dates=True)["netto"].reindex(idx)
    a1, d1 = mis_conto(v1 + ccs); s1 = sharpe(v1)
    out = {"giorni": nd, "V1_sul_campione": {"annuo": a1, "sharpe": float(s1), "discesa": d1}}
    for nome, lab in (("b", "ctrl_b_a_caso_volume_sotto_1"), ("c", "ctrl_c_a_caso_universo")):
        ann = np.array([mis_conto(pd.Series(pn[nome][r], index=idx) + ccs)[0] for r in range(20)])
        shs = np.array([sharpe(pd.Series(pn[nome][r], index=idx)) for r in range(20)])
        o = {"annuo_p95": float(np.nanpercentile(ann, 95)), "sharpe_p95": float(np.nanpercentile(shs, 95)), "annuo_mediano": float(np.nanmedian(ann)), "sharpe_mediano": float(np.median(shs)),
             "annuo_min": float(np.nanmin(ann)), "annuo_max": float(np.nanmax(ann)), "sharpe_max": float(np.max(shs))}
        o["V1_batte_p95"] = bool(a1 > o["annuo_p95"] and s1 > o["sharpe_p95"]); out[lab] = o
        pd.DataFrame({"annuo": ann, "sharpe": shs}).to_csv(RIS / f"{lab}.csv", index_label="estrazione")
        registra(lab, {"estrazioni": 20, "titoli": 20, "giorni": nd, "seme": SEME}, nd, round(o["sharpe_mediano"], 3), round(o["annuo_mediano"], 4),
                 f"CONTROLLO: V1 {'batte' if o['V1_batte_p95'] else 'NON batte'} il 95° percentile (annuo e Sharpe)", json.dumps(o))
    json.dump(out, open(RIS / "controlli_a_caso.json", "w"), indent=1)
    print(json.dumps(out, indent=0)[:1200])
    return out


if __name__ == "__main__":
    cosa = sys.argv[1] if len(sys.argv) > 1 else ""
    if cosa == "fermata": parte_fermata()
    elif cosa == "b": parte_b()
    elif cosa == "campione": parte_campione()
    elif cosa == "c": parte_c()
