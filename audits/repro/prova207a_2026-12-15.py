"""Audit della prova 207, variante A (le monete forti nei rialzi, solo acquisto, a settimana) come compagna di G1 al 20%
(80% G1 + 20% 207 A, scelta dalla prova 224), 15 dicembre 2026.

Solo periodo di sviluppo (fino al 31 dicembre 2024): ogni dato passa da `research/src/vault.py` (`pannello_sviluppo`, `ore_sviluppo`);
G1 («57 G1» di `asticella.serie_nuove()`) si taglia al 23 dicembre 2024 appena letta. Nessuna riga del periodo chiuso viene letta o
stampata. Le funzioni della 207 e della 224 si importano e si chiamano senza il loro `main` (voce 11 del catalogo); i parametri si
cambiano solo in memoria (sensibilita'); nessun file fuori da `audits/` e dalla cache viene scritto.

Uso (dalla radice del repository):
  python3 -I audits/repro/prova207a_2026-12-15.py <parte> [--cache <cartella>]
Parti:
  rifai      rifa' 207 A col codice della 207 (motore della 174, limiti con le candele orarie di sviluppo) e confronta la serie salvata;
             salva pesi, segnali e candele del lunedi' nella cache (da eseguire per prima)
  scelta     rifa' i cinque criteri della 224 per 207 A accanto a G1; p del mescolamento con 10.000 giri e con 50 semi da 200 giri
  banale     G1 + 20% di: Bitcoin sempre, Bitcoin con lo stesso interruttore, tutte le ammesse con l'interruttore, sempre dentro,
             momento rovesciato, 200 scelte a caso con la stessa banda; criteri della 224 per ognuna
  caso_scelta quante delle 200 scelte a caso con la stessa banda e lo stesso interruttore passano tutti e cinque i criteri della 224
  bootstrap  differenze di Sharpe (miscela 207 A contro G1 + 20% Bitcoin, contro G1 + 20% Bitcoin con l'interruttore) a blocchi
  sensi      parametri +-10% e +-20% (momento, media di Bitcoin, storia, tetto, banda) e quota della compagna; criteri della 224
  tempi      entrata un giorno dopo, pesi di una settimana prima, limiti a mercato e oltre 0,05%/0,10%
  taglio     prova del taglio: pesi di 12 lunedi' col pannello fermo alla domenica piu' l'apertura del lunedi'
  dati       buchi, volumi nulli, monete ferme, funding stimato o zero nei giorni tenuti; esclusioni per un buco nei 90 giorni
  minimi     la parte 207 A a 200, 600 e 2.000 USDT: ordini e posizioni sotto i minimi veri (filtri_conto_vero.json)
  misure     concentrazione, anni, clima, discesa e durata, Sortino, esposizione, giorno peggiore, giorni sotto -5% del conto misto
  esame      `asticella.esame` (mazzo tagliato al 2024) sulla miscela 80/20 con G1 e su 207 A da sola
  buchi      i buchi del 2022 e la regola dei 90 giorni validi; 207 A con almeno 85 chiusure su 90 (solo per misurare)
  g1_300     la miscela con G1 al 300% (come nel bot dal 7 dicembre; approssimazione lineare) contro i riferimenti
  ribilancio lo stesso costo di ribilancio (0,05% sullo spostamento) alla miscela e al riferimento
  anomali    giorni tenuti con rendimenti oltre +60% o sotto -40% e candele sospette
  g1composta criteri con la settimana di G1 composta dai giorni (le regole della 224) invece della somma («57 G1»)
  vault      il codice della 207 sul periodo chiuso: che cosa blocca il `main`, che cosa si puo' chiamare com'e' (senza leggere dati)
Esiti: `audits/repro/prova207a_2026-12-15_esito_<parte>.json`.
"""
from __future__ import annotations

import argparse
import inspect
import json
import math
import pickle
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
sys.path.insert(0, str(RADICE))
ARG = argparse.ArgumentParser()
ARG.add_argument("parte")
ARG.add_argument("--cache", default="/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/cache_prova207a")
A_ = ARG.parse_args()
CACHE = Path(A_.cache)
CACHE.mkdir(parents=True, exist_ok=True)
assert "research/data" not in str(CACHE.resolve())

from research.programma6 import asticella as ast  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.src import vault  # noqa: E402

P7 = RADICE / "research/programma7"
R207 = P7 / "risultati_duecentosettesima"
R224 = P7 / "risultati_duecentoventiquattresima"
FILTRI = RADICE / "bot/portafoglio/filtri_conto_vero.json"
PRIMO = 18631                       # 4 gennaio 2021
ULTIMO = vault.GIORNO_FINE - 6      # 23 dicembre 2024
LUNEDI = np.arange(PRIMO, ULTIMO + 1, 7)
PESO = 0.80


def log(*a):
    print(*a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"prova207a_2026-12-15_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    log(f"[esito] {f.name}")


def data(g: int) -> str:
    return str(pd.Timestamp(int(g) * 86400, unit="s").date())


def sharpe(x) -> float:
    return ast.sharpe(pd.Series(np.asarray(x, float)))


def eqc(x):
    return np.concatenate([[1.0], np.cumprod(1 + np.asarray(x, float))])


def disc(x) -> float:
    e = eqc(x)
    return float((e / np.maximum.accumulate(e) - 1).min())


def comp(x) -> float:
    return float(eqc(x)[-1] - 1)


def anni_neg(x: pd.Series) -> int:
    return int(sum(v < 0 for v in ast.per_anno_composto(x).values()))


# ----------------------------------------------------------------------------------------------------------------------------------
# contesto della 207 (copia delle righe 102-122 del main, senza scrivere niente)
# ----------------------------------------------------------------------------------------------------------------------------------

def contesto(ore_ridotte: dict | None = None) -> dict:
    from research.programma6 import ottava as ot, seconda as sc, sesta as se
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    cache = {}

    def ore(s):
        if ore_ridotte is not None:
            return ore_ridotte.get(s, pd.DataFrame())
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    ctx = {"pan": pan, "ps": ps, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore, "lun": lun, "sig": sig}
    ctx["righe"] = np.flatnonzero(ps["lunedi"] >= se.INIZIO)
    return ctx


def ore_cache() -> dict:
    return pickle.loads((CACHE / "ore_lunedi.pkl").read_bytes())


def pesi_207(ctx: dict, segnale: str = "A", **par) -> np.ndarray:
    """Pesi della 207 con i parametri del modulo cambiati solo in memoria (e rimessi com'erano)."""
    from research.programma6 import ventiquattresima as vq
    import research.programma7.duecentosettesima as m
    vecchi = {k: getattr(m, k) for k in ("MOMENTO_G", "MASSIMO_G", "MEDIA_BTC", "TETTO")}
    vq_vecchi = (vq.ENTRA, vq.RESTA)
    try:
        for k, v in par.items():
            if k in vecchi:
                setattr(m, k, v)
        if "ENTRA" in par:
            vq.ENTRA = par["ENTRA"]
        if "RESTA" in par:
            vq.RESTA = par["RESTA"]
        lun = ctx["lun"]
        primo = np.flatnonzero(lun - 1 >= 130)[0]          # salta le settimane del 2020 (fuori dallo sviluppo usato): con MASSIMO_G
        a_, b_, o_, r_ = m.segnali_mf(ctx["pan"], lun[primo:])   # sopra MEDIA_BTC la guardia di segnali_mf non basta (fetta vuota)
        A = np.full((len(lun),) + a_.shape[1:], np.nan)
        Bv = A.copy()
        ok = np.zeros(A.shape, bool)
        Rb = np.zeros(len(lun), bool)
        A[primo:], Bv[primo:], ok[primo:], Rb[primo:] = a_, b_, o_, r_
        s = {"A": A, "B": Bv, "-A": -A}[segnale]
        return m.pesi_lungo(s, ok, Rb, ctx["ps"]["U"], ctx["sig"]), (A, Bv, ok, Rb)
    finally:
        for k, v in vecchi.items():
            setattr(m, k, v)
        vq.ENTRA, vq.RESTA = vq_vecchi


def conto_limite(ctx: dict, W: np.ndarray) -> pd.DataFrame:
    from research.programma7 import centosettantaquattresima as b
    d = b.conta(dict(ctx, W5=W), 1.0)
    return d.loc[d.index >= PRIMO].copy()


def conto_mercato(ctx: dict, W: np.ndarray, R=None, F=None) -> pd.Series:
    d = te.conto(W, ctx["R"] if R is None else R, ctx["F"] if F is None else F, ctx["costo"])
    d.index = ctx["lunedi"]
    return d.loc[d.index >= PRIMO]["netto"]


def g1_sviluppo() -> pd.Series:
    g1 = ast.serie_nuove()["57 G1"].astype(float)
    g1 = g1[g1.index <= ULTIMO]                       # tagliata subito: confronti solo nello sviluppo (VAULT regola 2)
    vault.controlla_serie(g1, "settimane")
    return g1.reindex(LUNEDI).fillna(0.0)


def quote_btc() -> tuple:
    from research.programma7.duecentocinquesima import quota
    pan = vault.pannello_sviluppo()
    return quota(pan, pd.Index(LUNEDI), False), quota(pan, pd.Index(LUNEDI), True)


def criteri(b: pd.Series, c: pd.Series, rif: pd.Series, peso: float = PESO, giri: int = 200, seme: int = 224) -> dict:
    """I cinque criteri della 224 (duecentoventiquattresima.py:153-167), stessi calcoli."""
    c = c.reindex(b.index).fillna(0.0)
    m = peso * b + (1 - peso) * c
    sb, sm = sharpe(b), sharpe(m)
    rng = np.random.default_rng(seme)
    cv = c.to_numpy()
    gains = np.array([sharpe(peso * b.to_numpy() + (1 - peso) * rng.permutation(cv)) - sb for _ in range(giri)])
    p95 = float(np.percentile(gains, 95))
    r = {"sharpe_miscela": sm, "sharpe_base": sb, "discesa_miscela": disc(m), "discesa_base": disc(b), "anni_neg_miscela": anni_neg(m),
         "sharpe_rif": sharpe(rif), "discesa_rif": disc(rif), "guadagno": sm - sb, "p95_caso": p95, "corr_base": float(np.corrcoef(b, c)[0, 1]),
         "composto_miscela": comp(m), "sharpe_sola": sharpe(c), "composto_sola": comp(c)}
    r |= {"c1": bool(sm - sb >= 0.10), "c2": bool(disc(m) >= disc(b)), "c3": bool(anni_neg(m) <= anni_neg(b)),
          "c4": bool(sm > sharpe(rif) and disc(m) >= disc(rif)), "c5": bool(sm - sb > p95)}
    r["passa"] = all(r[k] for k in ("c1", "c2", "c3", "c4", "c5"))
    r["margine_su_rif"] = sm - sharpe(rif)
    return r


def base_e_rif() -> tuple:
    from research.programma7.duecentoventiquattresima import riferimento_g1
    b = g1_sviluppo()
    qA, qB = quote_btc()
    rif = riferimento_g1(b, qA)
    return b, rif, qA, qB


def serie_207a() -> pd.Series:
    s = pd.read_csv(R207 / "settimane_A.csv.gz", index_col=0)["netto"]
    vault.controlla_serie(s, "settimane")
    return s.reindex(LUNEDI).fillna(0.0)


# ----------------------------------------------------------------------------------------------------------------------------------

def p_rifai() -> None:
    t0 = time.time()
    ctx = contesto()
    W, (A, Bv, ok, Rb) = pesi_207(ctx, "A")
    d = conto_limite(ctx, W)
    salvata = pd.read_csv(R207 / "conto_A.csv.gz", index_col=0)
    x = d["netto"]
    out = {"settimane": int(len(x)), "prima": data(int(x.index[0])), "ultima": data(int(x.index[-1])),
           "diff_max_netto": float((x - salvata["netto"].reindex(x.index)).abs().max()),
           "diff_max_netto_mercato": float((d["netto_mercato"] - salvata["netto_mercato"].reindex(x.index)).abs().max()),
           "ordini": d.attrs.get("ordini"), "secondi": round(time.time() - t0, 1)}
    # candele del lunedi' 00:00 e 01:00 per tutte le monete dell'universo (per le varianti, senza rileggere i file orari)
    U = ctx["ps"]["U"]
    sim = list(ctx["simboli"])
    usate = np.flatnonzero(U[ctx["righe"]].any(axis=0))
    ore_l = {}
    ore_lun = set()
    for m in ctx["lunedi"]:
        ore_lun |= {int(m) * 24, int(m) * 24 + 1}
    for j in usate:
        o = vault.ore_sviluppo(sim[j])
        ore_l[sim[j]] = o[o.index.isin(ore_lun)] if len(o) else o
    (CACHE / "ore_lunedi.pkl").write_bytes(pickle.dumps(ore_l))
    (CACHE / "W207A.pkl").write_bytes(pickle.dumps({"W": W, "A": A, "ok": ok, "Rb": Rb, "righe": ctx["righe"], "lunedi": ctx["lunedi"],
                                                    "simboli": sim, "t0": int(ctx["pan"]["t0"]), "conto": d}))
    out["monete_universo"] = int(len(usate))
    out["monete_senza_candele_orarie"] = sorted(s for s, o in ore_l.items() if len(o) == 0)
    # stessa cosa con le candele ridotte (deve dare lo stesso netto)
    ctx2 = contesto(ore_l)
    d2 = conto_limite(ctx2, W)
    out["diff_max_con_candele_ridotte"] = float((d2["netto"] - x).abs().max())
    out["monete_tenute"] = int((W[ctx["righe"]] > 0).any(axis=0).sum())
    out["peso_massimo"] = float(W[ctx["righe"]].max())
    out["somma_pesi_max"] = float(W[ctx["righe"]].sum(axis=1).max())
    out["somma_pesi_media_in_mercato"] = float(W[ctx["righe"]].sum(axis=1)[W[ctx["righe"]].sum(axis=1) > 0].mean())
    out["settimane_in_mercato"] = int((W[ctx["righe"]].sum(axis=1) > 0).sum())
    salva("rifai", out)
    log(out)


def p_scelta() -> None:
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    t = pd.read_csv(R224 / "tabella_G1.csv")
    r224 = t[t.candidata == "207 A"].iloc[0].to_dict()
    r = criteri(b, c, rif)
    out = {"rifatto": r, "dalla_tabella": {k: r224[k] for k in ("sharpe_miscela", "discesa_miscela", "sharpe_rif_btc", "discesa_rif_btc",
                                                                 "guadagno_vero", "p95_caso", "passa_scelta")}}
    # miscela salvata dalla 224
    ms = pd.read_csv(R224 / "miscela_G1_207_A.csv.gz", index_col=0)["netto"]
    out["diff_miscela_salvata"] = float((ms.reindex(LUNEDI) - (PESO * b + (1 - PESO) * c)).abs().max())
    # p del mescolamento con 10.000 giri; p95 con 50 semi diversi da 200 giri
    sb = sharpe(b)
    rng = np.random.default_rng(1)
    cv = c.to_numpy()
    g = np.array([sharpe(PESO * b.to_numpy() + (1 - PESO) * rng.permutation(cv)) - sb for _ in range(10000)])
    out["p_mescolamento_10000"] = float((g >= r["guadagno"]).mean())
    p95s = []
    for s in range(50):
        rg = np.random.default_rng(1000 + s)
        gg = np.array([sharpe(PESO * b.to_numpy() + (1 - PESO) * rg.permutation(cv)) - sb for _ in range(200)])
        p95s.append(float(np.percentile(gg, 95)))
    out["p95_50_semi"] = {"min": min(p95s), "max": max(p95s), "quota_semi_dove_c5_fallisce": float(np.mean([r["guadagno"] <= p for p in p95s]))}
    # quanto del guadagno e' la sola media: Sharpe della miscela con 207 A a correlazione zero (formula), e con la media a zero
    m0 = PESO * b + (1 - PESO) * (c - c.mean())
    out["miscela_con_207A_a_media_zero"] = {"sharpe": sharpe(m0), "discesa": disc(m0), "composto": comp(m0)}
    # con le 3 settimane migliori di 207 A tolte (da tutte le serie)
    idx = np.argsort(-c.to_numpy())[:3]
    keep = np.setdiff1d(np.arange(len(c)), idx)
    out["senza_3_migliori_di_207A"] = {"miscela": sharpe((PESO * b + (1 - PESO) * c).to_numpy()[keep]), "rif": sharpe(rif.to_numpy()[keep]),
                                       "g1": sharpe(b.to_numpy()[keep]), "settimane": [data(int(LUNEDI[i])) for i in idx]}
    # anni: miscela, rif, G1
    m = PESO * b + (1 - PESO) * c
    out["anni"] = {"miscela": ast.per_anno_composto(m), "g1": ast.per_anno_composto(b), "rif": ast.per_anno_composto(rif),
                   "207A": ast.per_anno_composto(c)}
    out["sharpe_per_anno"] = {}
    anni = pd.to_datetime(LUNEDI * 86400, unit="s").year
    for a in sorted(set(anni)):
        k = anni == a
        out["sharpe_per_anno"][int(a)] = {"miscela": sharpe(m.to_numpy()[k]), "rif": sharpe(rif.to_numpy()[k]), "g1": sharpe(b.to_numpy()[k])}
    # quante candidate di G1 battono il riferimento per caso: margine del 2° e 3° posto
    t["marg"] = t.sharpe_miscela - t.sharpe_rif_btc
    v = t[t.sharpe_miscela.notna()]
    out["candidate_valutate"] = int(len(v))
    out["margini_su_rif_primi_10"] = v.sort_values("marg", ascending=False)[["candidata", "marg", "c4_meglio_rif_btc", "c5_contro_il_caso"]].head(10).to_dict("records")
    salva("scelta", out)
    log(json.dumps({k: out[k] for k in ("rifatto", "diff_miscela_salvata", "p_mescolamento_10000", "p95_50_semi", "miscela_con_207A_a_media_zero")}, default=str)[:1500])


def p_banale() -> None:
    from research.programma6 import ventiquattresima as vq  # noqa: F401
    import research.programma7.duecentosettesima as m
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    ctx = contesto(ore_cache())
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W, A, ok, Rb = pk["W"], pk["A"], pk["ok"], pk["Rb"]
    U, sig = ctx["ps"]["U"], ctx["sig"]
    out = {}
    out["207A_limite"] = criteri(b, c, rif)
    c_m = conto_mercato(ctx, W).reindex(LUNEDI).fillna(0.0)
    out["207A_mercato"] = criteri(b, c_m, rif)
    out["btc_sempre"] = criteri(b, qA, rif)
    out["btc_interruttore"] = criteri(b, qB, rif)
    # tutte le ammesse (stessi filtri della 207), inverso della volatilita', tetto 25%; con e senza interruttore
    T_, S = W.shape

    def tutte(con_interruttore: bool) -> np.ndarray:
        o = np.zeros((T_, S))
        for k in range(T_):
            if con_interruttore and not Rb[k]:
                continue
            idx = np.flatnonzero(U[k] & ok[k] & np.isfinite(A[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
            if len(idx) < te.MIN_MONETE:
                continue
            inv = 1.0 / sig[k, idx]
            o[k, idx] = np.minimum(inv / inv.sum(), m.TETTO)
        return o
    Wt = tutte(True)
    out["tutte_ammesse_interruttore_limite"] = criteri(b, conto_limite(ctx, Wt)["netto"].reindex(LUNEDI).fillna(0.0), rif)
    out["tutte_ammesse_interruttore_mercato"] = criteri(b, conto_mercato(ctx, Wt).reindex(LUNEDI).fillna(0.0), rif)
    Ws = tutte(False)
    out["tutte_ammesse_sempre_limite"] = criteri(b, conto_limite(ctx, Ws)["netto"].reindex(LUNEDI).fillna(0.0), rif)
    Wr = m.pesi_lungo(-A, ok, Rb, U, sig)
    out["momento_rovesciato_limite"] = criteri(b, conto_limite(ctx, Wr)["netto"].reindex(LUNEDI).fillna(0.0), rif)
    # 207 A senza interruttore (sempre il 20% piu' forte)
    Wn = m.pesi_lungo(A, ok, np.ones_like(Rb), U, sig)
    out["207A_senza_interruttore_limite"] = criteri(b, conto_limite(ctx, Wn)["netto"].reindex(LUNEDI).fillna(0.0), rif)
    # 200 scelte a caso con la stessa banda e lo stesso interruttore (a mercato, confronto con 207 A a mercato)
    sm, mr, pas, c4s = [], [], [], []
    for s in range(200):
        rng = np.random.default_rng(5000 + s)
        Z = rng.random(A.shape)
        Z[~np.isfinite(A)] = np.nan
        Wz = m.pesi_lungo(Z, ok, Rb, U, sig)
        x = conto_mercato(ctx, Wz).reindex(LUNEDI).fillna(0.0)
        mx = PESO * b + (1 - PESO) * x
        sm.append(sharpe(mx))
        mr.append(sharpe(mx) - sharpe(rif))
        c4s.append(bool(sharpe(mx) > sharpe(rif) and disc(mx) >= disc(rif)))
    sm = np.array(sm)
    out["caso_200_scelte"] = {"sharpe_miscela_media": float(sm.mean()), "p5": float(np.percentile(sm, 5)), "p50": float(np.median(sm)),
                              "p95": float(np.percentile(sm, 95)), "max": float(sm.max()),
                              "quota_sopra_207A_mercato": float((sm >= out["207A_mercato"]["sharpe_miscela"]).mean()),
                              "quota_che_batte_rif_c4": float(np.mean(c4s))}
    salva("banale", out)
    for k, v in out.items():
        if "sharpe_miscela" in v:
            log(f"{k:36} mix {v['sharpe_miscela']:.3f} disc {v['discesa_miscela']:+.3f} marg_rif {v['margine_su_rif']:+.3f} sola {v['sharpe_sola']:.2f} "
                f"c1-5 {[int(v[x]) for x in ('c1', 'c2', 'c3', 'c4', 'c5')]} p95 {v['p95_caso']:.3f} g {v['guadagno']:.3f}")
        else:
            log(k, v)


def stazionario(n: int, media_blocco: float, rng) -> np.ndarray:
    idx = np.empty(n, int)
    i = rng.integers(n)
    for k in range(n):
        if k > 0 and rng.random() < 1 / media_blocco:
            i = rng.integers(n)
        idx[k] = i % n
        i += 1
    return idx


def p_bootstrap() -> None:
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    m = (PESO * b + (1 - PESO) * c).to_numpy()
    mB = (PESO * b + (1 - PESO) * qB).to_numpy()
    r, g = rif.to_numpy(), b.to_numpy()
    out = {}
    for L in (4, 8, 13):
        rng = np.random.default_rng(207 + L)
        d1, d2, d3 = [], [], []
        for _ in range(5000):
            i = stazionario(len(m), L, rng)
            sm = sharpe(m[i])
            d1.append(sm - sharpe(r[i]))
            d2.append(sm - sharpe(mB[i]))
            d3.append(sm - sharpe(g[i]))
        d1, d2, d3 = map(np.array, (d1, d2, d3))
        out[f"blocco_{L}"] = {"contro_rif_btc": {"media": float(d1.mean()), "dev": float(d1.std()), "p_sotto_zero": float((d1 <= 0).mean())},
                              "contro_btc_interruttore": {"media": float(d2.mean()), "dev": float(d2.std()), "p_sotto_zero": float((d2 <= 0).mean())},
                              "contro_g1": {"media": float(d3.mean()), "dev": float(d3.std()), "p_sotto_0_10": float((d3 < 0.10).mean()),
                                            "p_sotto_zero": float((d3 <= 0).mean())}}
    out["vero"] = {"contro_rif_btc": sharpe(m) - sharpe(r), "contro_btc_interruttore": sharpe(m) - sharpe(mB), "contro_g1": sharpe(m) - sharpe(g)}
    salva("bootstrap", out)
    log(out)


def p_sensi() -> None:
    b, rif, qA, qB = base_e_rif()
    ctx = contesto(ore_cache())
    out = {}
    griglia = {"MOMENTO_G": [22, 25, 28, 31, 34], "MEDIA_BTC": [80, 90, 100, 110, 120], "MASSIMO_G": [72, 81, 90, 99, 108],
               "TETTO": [0.20, 0.225, 0.25, 0.275, 0.30], "ENTRA": [0.16, 0.18, 0.20, 0.22, 0.24], "RESTA": [0.32, 0.36, 0.40, 0.44, 0.48]}
    for k, vals in griglia.items():
        out[k] = {}
        for v in vals:
            W, _ = pesi_207(ctx, "A", **{k: v})
            x = conto_limite(ctx, W)["netto"].reindex(LUNEDI).fillna(0.0)
            r = criteri(b, x, rif)
            out[k][str(v)] = {q: r[q] for q in ("sharpe_miscela", "discesa_miscela", "margine_su_rif", "guadagno", "p95_caso", "c1", "c2", "c3", "c4", "c5",
                                               "passa", "sharpe_sola", "composto_sola")}
            log(f"{k}={v}: mix {r['sharpe_miscela']:.3f} marg {r['margine_su_rif']:+.3f} disc {r['discesa_miscela']:+.3f} passa {r['passa']} "
                f"{[int(r[x]) for x in ('c1', 'c2', 'c3', 'c4', 'c5')]}")
    c = serie_207a()
    out["quota_compagna"] = {}
    for q in (0.16, 0.18, 0.20, 0.22, 0.24, 0.10, 0.30):
        rif_q = (1 - q) * b + q * qA   # riferimento alla stessa quota (senza il costo di ribilancio; quello della 224 ce l'ha a 0,20)
        r = criteri(b, c, rif_q, peso=1 - q)
        out["quota_compagna"][str(q)] = {x: r[x] for x in ("sharpe_miscela", "discesa_miscela", "sharpe_rif", "discesa_rif", "margine_su_rif", "c1", "c4", "c5", "passa")}
        log(f"quota {q}: mix {r['sharpe_miscela']:.3f} rif {r['sharpe_rif']:.3f} marg {r['margine_su_rif']:+.3f} passa {r['passa']}")
    salva("sensi", out)


def p_tempi() -> None:
    from research.programma6 import seconda as sc
    from research.programma6 import cinquantunesima as cu
    b, rif, qA, qB = base_e_rif()
    ctx = contesto(ore_cache())
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W = pk["W"]
    pan = ctx["pan"]
    lun = ctx["lun"]
    r = sc.rendimenti(pan)
    lr = np.log1p(np.clip(r, -0.999999, None))
    cum = np.vstack([np.zeros((1, r.shape[1])), np.cumsum(lr, axis=0)])
    Fc = np.vstack([np.zeros((1, r.shape[1])), np.cumsum(pan["funding"], axis=0)])
    out = {}
    base_m = conto_mercato(ctx, W).reindex(LUNEDI).fillna(0.0)
    out["a_mercato"] = criteri(b, base_m, rif)
    ok_l = lun + 8 < cum.shape[0]
    R1 = np.zeros_like(ctx["R"])
    F1 = np.zeros_like(ctx["F"])
    R1[ok_l] = np.expm1(cum[lun[ok_l] + 8] - cum[lun[ok_l] + 1])
    F1[ok_l] = Fc[lun[ok_l] + 8] - Fc[lun[ok_l] + 1]
    out["entrata_un_giorno_dopo_mercato"] = criteri(b, conto_mercato(ctx, W, R1, F1).reindex(LUNEDI).fillna(0.0), rif)
    W1 = np.vstack([np.zeros((1, W.shape[1])), W[:-1]])
    out["pesi_di_una_settimana_prima_mercato"] = criteri(b, conto_mercato(ctx, W1).reindex(LUNEDI).fillna(0.0), rif)
    # limiti piu' severi: eseguito solo se il prezzo va oltre l'apertura di 0,05% / 0,10%; altrimenti mercato all'ora dopo
    from research.programma6 import cinquantaseiesima as cs
    orl = ore_cache()
    D = cu.variazioni(W, ctx["R"])
    for oltre in (0.0, 0.0005, 0.001):
        spese = np.zeros(W.shape[0])
        nl = nt = 0
        for j in np.flatnonzero(np.abs(D).sum(axis=0) > 0):
            o = orl.get(ctx["simboli"][j], pd.DataFrame())
            for w in np.flatnonzero(np.abs(D[:, j]) > 1e-9):
                dw = float(D[w, j])
                ora = int(ctx["lunedi"][w]) * 24
                nt += 1
                if o.empty or ora not in o.index or ora + 1 not in o.index:
                    spese[w] += abs(dw) * ctx["costo"][j]
                    continue
                op, hi, lo, p1 = (float(o.loc[ora, "open"]), float(o.loc[ora, "high"]), float(o.loc[ora, "low"]), float(o.loc[ora + 1, "open"]))
                compra = dw > 0
                if (lo < op * (1 - oltre)) if compra else (hi > op * (1 + oltre)):
                    spese[w] += abs(dw) * cs.MAKER
                    nl += 1
                else:
                    contro = (p1 / op - 1) if compra else (1 - p1 / op)
                    spese[w] += abs(dw) * (ctx["costo"][j] + contro)
        d = te.conto(W, ctx["R"], ctx["F"], ctx["costo"])
        d.index = ctx["lunedi"]
        net = (d["lordo"] - pd.Series(spese, index=ctx["lunedi"]) - d["funding"]).loc[LUNEDI]
        out[f"limite_oltre_{oltre}"] = criteri(b, net, rif) | {"quota_a_limite": nl / max(nt, 1)}
    salva("tempi", out)
    for k, v in out.items():
        log(f"{k:40} mix {v['sharpe_miscela']:.3f} marg {v['margine_su_rif']:+.3f} disc {v['discesa_miscela']:+.3f} sola {v['sharpe_sola']:.2f} passa {v['passa']} "
            f"{[int(v[x]) for x in ('c1', 'c2', 'c3', 'c4', 'c5')]}" + (f" limite {v['quota_a_limite']:.3f}" if "quota_a_limite" in v else ""))


def p_taglio() -> None:
    from research.programma6 import ottava as ot
    import research.programma7.duecentosettesima as m
    pan = vault.pannello_sviluppo()
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W, Rb, righe, lunedi, t0 = pk["W"], pk["Rb"], pk["righe"], pk["lunedi"], pk["t0"]
    T = pan["close"].shape[0]
    rng = np.random.default_rng(15)
    scelti = sorted(rng.choice(righe[Rb[righe]], 10, replace=False).tolist() + [int(righe[0]), int(righe[-1])])
    out = []
    for k in scelti:
        mm = int(lunedi[k] - t0)                     # riga del lunedi' nel pannello
        p2 = {}
        for key, v in pan.items():
            if isinstance(v, np.ndarray) and v.ndim >= 1 and v.shape[0] == T:
                pezzo = v[:mm + 1].copy()
                riemp = False if v.dtype == bool else np.nan
                if key != "open":
                    pezzo[mm] = riemp
                vuoti = np.full((7,) + v.shape[1:], riemp, dtype=v.dtype)
                p2[key] = np.concatenate([pezzo, vuoti])
            else:
                p2[key] = v
        ps2 = te.pannello_settimane(p2, log=lambda x: None, indicatori_si=False)
        lun2 = ps2["lunedi"] - p2["t0"]
        assert int(ps2["lunedi"][-1]) == int(lunedi[k])
        sig2 = ot.sigma_30(p2, lun2)
        A2, B2, ok2, R2 = m.segnali_mf(p2, lun2)
        W2 = m.pesi_lungo(A2, ok2, R2, ps2["U"], sig2)
        out.append({"lunedi": data(int(lunedi[k])), "diff_max_pesi": float(np.abs(W2[-1] - W[k]).max()), "monete": int((W[k] > 0).sum()),
                    "interruttore": bool(R2[-1]) == bool(Rb[k])})
    salva("taglio", {"lunedi": out})
    log(out)


def p_dati() -> None:
    pan = vault.pannello_sviluppo()
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W, A, ok, righe, lunedi, t0, sim = pk["W"], pk["A"], pk["ok"], pk["righe"], pk["lunedi"], pk["t0"], pk["simboli"]
    C, O, V, F, FS = pan["close"], pan["open"], pan["quote_volume"], pan["funding"], pan["funding_stimato"]
    T = C.shape[0]
    out = {"pannello": {"giorni": int(T), "primo": data(t0), "ultimo": data(t0 + T - 1)}}
    tenute_sett = [(k, j) for k in righe for j in np.flatnonzero(W[k] > 0)]
    out["settimane_moneta_tenute"] = len(tenute_sett)
    buchi, zeri, fermi, stim, fz, fnan, gd = [], [], [], 0, 0, 0, 0
    for k, j in tenute_sett:
        m = int(lunedi[k] - t0)
        for t in range(m, m + 7):
            gd += 1
            if not (np.isfinite(C[t, j]) and np.isfinite(O[t, j])):
                buchi.append((sim[j], data(t0 + t), float(W[k, j])))
                continue
            if V[t, j] == 0:
                zeri.append((sim[j], data(t0 + t)))
                if t > 0 and C[t, j] == C[t - 1, j]:
                    fermi.append((sim[j], data(t0 + t)))
            if bool(FS[t, j]):
                stim += 1
            if not np.isfinite(F[t, j]):
                fnan += 1
            elif F[t, j] == 0:
                fz += 1
    out["giorni_moneta_tenuti"] = gd
    out["giorni_tenuti_senza_candela"] = buchi
    out["giorni_tenuti_volume_zero"] = zeri
    out["giorni_tenuti_fermi"] = fermi
    out["giorni_tenuti_funding_stimato"] = stim
    out["giorni_tenuti_funding_zero"] = fz
    out["giorni_tenuti_funding_mancante"] = fnan
    # monete tenute che finiscono (tolte dal listino) dentro lo sviluppo
    fine = {}
    for j in sorted({j for _, j in tenute_sett}):
        okj = np.flatnonzero(np.isfinite(C[:, j]))
        if okj[-1] < T - 1:
            fine[sim[j]] = data(t0 + okj[-1])
    out["monete_tenute_finite_prima_del_2025"] = fine
    # esclusioni per un buco nei 90 giorni (non per la storia corta): nell'universo, segnale finito, ma non ok
    from research.programma6 import ottava as ot
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    U = ps["U"]
    escl = []
    for k in righe:
        m = int(lunedi[k] - t0)
        for j in np.flatnonzero(U[k] & ~ok[k] & np.isfinite(A[k])):
            fin = np.isfinite(C[m - 90: m, j])
            primo = int(np.argmax(np.isfinite(C[:, j])))
            if m - primo >= 90:
                escl.append((data(int(lunedi[k])), sim[j], int((~fin).sum())))
    out["esclusioni_per_buco"] = {"settimane_moneta": len(escl), "esempi": escl[:15],
                                  "lunedi_toccati": sorted({e[0] for e in escl})[:40]}
    # giorni con molte monete senza candela (buchi comuni)
    nanc = (~np.isfinite(C)) & np.isfinite(np.roll(C, 1, axis=0)) & np.isfinite(np.roll(C, -1, axis=0))
    per_g = nanc.sum(axis=1)
    out["giorni_con_buco_comune"] = [(data(t0 + t), int(per_g[t])) for t in np.flatnonzero(per_g >= 5)]
    # funding: confronto col funding dei regolamenti (solo archivio, solo sviluppo) per BTC e 4 monete tenute
    from research.programma6 import seconda as sc
    conf = {}
    piu = pd.Series([j for _, j in tenute_sett]).value_counts().index[:4].tolist()
    for s_ in ["BTCUSDT"] + [sim[j] for j in piu]:
        try:
            fg = sc.funding_giorni(s_, api=False)
            fg = fg[fg.index <= vault.GIORNO_FINE]
            j = sim.index(s_)
            col = pd.Series(F[:, j], index=np.arange(t0, t0 + T))
            com = col.reindex(fg.index).dropna()
            conf[s_] = {"giorni_confrontati": int(len(com)), "diff_max": float((com - fg.reindex(com.index)).abs().max())}
        except Exception as e:  # noqa: BLE001
            conf[s_] = repr(e)[:200]
    out["funding_confronto"] = conf
    # candele orarie del lunedi': doppioni, ordine
    orl = ore_cache()
    dop = {s: int(o.index.duplicated().sum()) for s, o in orl.items() if len(o) and o.index.duplicated().any()}
    nonord = [s for s, o in orl.items() if len(o) and not o.index.is_monotonic_increasing]
    out["ore_doppioni"] = dop
    out["ore_fuori_ordine"] = nonord
    out["indice_pannello_continuo"] = True     # il pannello e' una matrice per giorno dall'epoca (t0 + riga): niente doppioni per costruzione
    # 2022: i buchi del 26-28 febbraio e 1-2 aprile (voce 1)
    for g in ("2022-02-26", "2022-02-27", "2022-02-28", "2022-04-01", "2022-04-02", "2024-10-28"):
        t = int((pd.Timestamp(g) - pd.Timestamp("1970-01-01")).days) - t0
        out[f"monete_senza_candela_{g}"] = int((~np.isfinite(C[t]) & np.isfinite(C[t - 3])).sum())
    salva("dati", out)
    log({k: (v if not isinstance(v, (list, dict)) or len(v) < 10 else f"{len(v)} voci") for k, v in out.items()})


def p_minimi() -> None:
    from research.programma6 import cinquantunesima as cu
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W, righe, lunedi, t0, sim = pk["W"], pk["righe"], pk["lunedi"], pk["t0"], pk["simboli"]
    ctx = contesto(ore_cache())
    pan = ctx["pan"]
    O = pan["open"]
    D = cu.variazioni(W, ctx["R"])
    voci = json.loads(FILTRI.read_text())["filtri"]
    out = {}
    for parte in (200.0, 600.0, 2000.0):
        no, sotto, chiusure, vt, vs, pos, psotto = 0, 0, 0, 0.0, 0.0, 0, 0
        senza = set()
        for k in righe:
            m = int(lunedi[k] - t0)
            for j in np.flatnonzero(np.abs(D[k]) > 1e-9):
                f = voci.get(sim[j])
                if f is None:
                    senza.add(sim[j])
                mn = float(f["valore_minimo"]) if f else 5.0
                qm = float(f["quantita_minima"]) if f else 0.0
                p = O[m, j] if np.isfinite(O[m, j]) else np.nan
                v = abs(D[k, j]) * parte
                no += 1
                vt += v
                chiude = W[k, j] == 0
                if chiude:
                    chiusure += 1
                elif v < max(mn, qm * (p if np.isfinite(p) else 0)):
                    sotto += 1
                    vs += v
            for j in np.flatnonzero(W[k] > 0):
                f = voci.get(sim[j])
                mn = float(f["valore_minimo"]) if f else 5.0
                pos += 1
                if W[k, j] * parte < mn:
                    psotto += 1
        out[f"parte_{int(parte)}"] = {"ordini": no, "chiusure": chiusure, "ordini_sotto_minimo_non_chiusure": sotto, "quota_ordini_sotto": sotto / no,
                                      "quota_valore_sotto": vs / vt, "posizioni": pos, "posizioni_sotto_minimo": psotto, "quota_posizioni_sotto": psotto / pos,
                                      "monete_senza_filtro_nel_file": len(senza)}
    out["monete_tenute_senza_filtro"] = sorted({sim[j] for k in righe for j in np.flatnonzero(W[k] > 0) if sim[j] not in voci})
    salva("minimi", out)
    log(out)


def p_misure() -> None:
    from research.programma6 import seconda as sc
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W, righe, lunedi, t0, d = pk["W"], pk["righe"], pk["lunedi"], pk["t0"], pk["conto"]
    pan = vault.pannello_sviluppo()
    m = PESO * b + (1 - PESO) * c
    jb = list(pan["simboli"]).index("BTCUSDT")
    cb = pan["close"][:, jb]
    mov = pd.Series([cb[g + 6 - t0] / cb[g - 1 - t0] - 1 for g in LUNEDI], index=LUNEDI)
    Rb = pk["Rb"][righe]

    def mis(x: pd.Series) -> dict:
        v = x.to_numpy()
        e = eqc(v)
        dd = e / np.maximum.accumulate(e) - 1
        fondo = int(np.argmin(dd))
        picco = int(np.argmax(e[:fondo + 1]))
        rec = np.flatnonzero(e[fondo:] >= e[picco])
        neg = v[v < 0]
        tot = v.sum()
        mesi = pd.Series(v, index=pd.to_datetime(LUNEDI * 86400, unit="s")).groupby(lambda t: (t.year, t.month)).sum()
        return {"settimane": len(v), "composto": comp(v), "annuo": float((1 + comp(v)) ** (52 / len(v)) - 1), "sharpe": sharpe(v),
                "sortino": float(v.mean() / math.sqrt((np.minimum(v, 0) ** 2).mean()) * math.sqrt(52)),
                "discesa": float(dd.min()), "discesa_dal": data(int(LUNEDI[min(picco, len(v) - 1)])), "discesa_fondo": data(int(LUNEDI[fondo - 1])),
                "durata_settimane_fino_al_recupero": int(rec[0]) + fondo - picco if len(rec) else None,
                "recuperata": bool(len(rec)), "quota_5_settimane_migliori": float(np.sort(v)[-5:].sum() / tot) if tot > 0 else None,
                "quota_3_mesi_migliori": float(np.sort(mesi.to_numpy())[-3:].sum() / tot) if tot > 0 else None,
                "settimane_negative": int((v < 0).sum()), "peggiore": float(v.min()), "migliore": float(v.max()),
                "per_anno": ast.per_anno_composto(x)}
    out = {"207A": mis(c), "miscela": mis(m), "g1": mis(b), "rif": mis(rif)}
    for nome, x in (("207A", c), ("miscela", m), ("g1", b), ("rif", rif)):
        out[nome]["clima"] = {g: {"settimane": int(k.sum()), "media": float(x[k].mean())} for g, k in
                              (("rialzo_oltre_5", mov > 0.05), ("ribasso_oltre_5", mov < -0.05), ("laterale", mov.abs() <= 0.05))}
        out[nome]["interruttore"] = {"R1": float(x.to_numpy()[Rb].mean()), "R0": float(x.to_numpy()[~Rb].mean())}
    inm = d["monete"] > 0
    out["207A"]["esposizione"] = {"settimane_in_mercato": int(inm.sum()), "somma_pesi_media_in_mercato": float(W[righe].sum(axis=1)[W[righe].sum(axis=1) > 0].mean()),
                                  "rendimento_medio_settimana_in_mercato": float(d["netto"][inm].mean()), "spese_medie_settimana_in_mercato": float(d["spese"][inm].mean()),
                                  "funding_medio_settimana_in_mercato": float(d["funding"][inm].mean()), "giro_medio": float(d["giro"].mean())}
    # giorno peggiore della parte 207 A (pesi del lunedi' che derivano) e limite prudente col minimo del giorno
    r = sc.rendimenti(pan)
    L, Oo = pan["low"], pan["open"]
    peg, peg_min = [], []
    for k in righe:
        w = W[k].copy()
        mm = int(lunedi[k] - t0)
        if w.sum() == 0:
            continue
        val = w.copy()
        for t in range(mm, mm + 7):
            tot = 1.0 - W[k].sum() + val.sum()
            rt = np.nan_to_num(r[t])
            with np.errstate(all="ignore"):
                lmin = np.nan_to_num(L[t] / Oo[t] - 1)
            peg.append((data(t0 + t), float((val * rt).sum() / tot)))
            peg_min.append((data(t0 + t), float((val * lmin).sum() / tot)))
            val = val * (1 + rt)
    peg.sort(key=lambda z: z[1])
    peg_min.sort(key=lambda z: z[1])
    out["207A"]["giorni_peggiori"] = peg[:5]
    out["207A"]["giorni_peggiori_al_minimo"] = peg_min[:5]
    # conto misto: giorni sotto -5% (limite giornaliero del bot) con G1 giornaliera e 207 A giornaliera (pesi della settimana)
    gd = pd.read_csv(P7 / "risultati_prima" / "giorni_G1.csv.gz")
    gd = gd.set_index(gd["giorno"].astype(int))["netto"]
    gd = gd[(gd.index >= PRIMO) & (gd.index <= vault.GIORNO_FINE)]
    sett_da_giorni = (1 + gd).groupby((gd.index - PRIMO) // 7 * 7 + PRIMO).prod() - 1
    out["g1_settimane_dai_giorni_diff_max"] = float((sett_da_giorni.reindex(LUNEDI) - b).abs().max())
    d207 = pd.Series(dict(peg)).rename(index=lambda s: int((pd.Timestamp(s) - pd.Timestamp("1970-01-01")).days))
    d207 = d207.reindex(gd.index).fillna(0.0)
    mix_g = PESO * gd + (1 - PESO) * d207
    out["giorni"] = {"g1_sotto_5": int((gd < -0.05).sum()), "207A_sotto_5": int((d207 < -0.05).sum()), "miscela_sotto_5": int((mix_g < -0.05).sum()),
                     "miscela_peggiore": float(mix_g.min()), "g1_peggiore": float(gd.min()), "giorni": int(len(gd)),
                     "miscela_peggiore_data": data(int(mix_g.idxmin()))}
    salva("misure", out)
    for k in ("207A", "miscela", "g1", "rif"):
        v = out[k]
        log(f"{k:8} comp {v['composto']:+.2f} annuo {v['annuo']:+.3f} sh {v['sharpe']:.2f} so {v['sortino']:.2f} disc {v['discesa']:+.3f} "
            f"durata {v['durata_settimane_fino_al_recupero']} top5 {v['quota_5_settimane_migliori']} top3m {v['quota_3_mesi_migliori']} anni {v['per_anno']}")
    log(out["giorni"], out["207A"]["giorni_peggiori"][:3], out["207A"]["giorni_peggiori_al_minimo"][:3])


def p_esame() -> None:
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    m = PESO * b + (1 - PESO) * c
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ULTIMO] for k, s in serie_m.items()}
    out = {}
    for nome, x in (("224 miscela G1 207A", m), ("224 G1 + 20% Bitcoin", rif), ("57 G1 (sviluppo)", b)):
        cand = {nome: {**te.numeri_settimana(x), "annuo": float(x.mean() * 52), "per_anno": ast.per_anno_composto(x)}}
        ex = ast.esame({nome: x}, cand, base=(serie_m, soli))
        c_ = ex["candidate"][nome]
        out[nome] = {"in_vigore": {k: c_["in_vigore"][k] for k in ("probabilita", "t", "settimane_efficaci", "esito")},
                     "regola_prima": c_["non_ufficiali"]["regola_fino_al_27_novembre"], "gruppo": c_["gruppo"][:8], "gruppo_n": len(c_["gruppo"]),
                     "famiglie": ex["in_vigore"]["famiglie"], "in_v": ex["in_vigore"]["in_v"]}
        log(nome, out[nome]["in_vigore"], out[nome]["famiglie"], out[nome]["gruppo_n"])
    salva("esame", out)


def p_vault() -> None:
    import research.programma7.duecentosettesima as m
    from research.programma7 import centosettantaquattresima as b
    out = {}
    try:
        vault.pannello_aperto(207)
        out["pannello_aperto_207"] = "APERTO (non doveva)"
    except vault.PeriodoChiuso as e:
        out["pannello_aperto_207"] = f"rifiutato: {e}"
    src = inspect.getsource(m.main).splitlines()
    out["main_righe_che_bloccano"] = [f"{i + inspect.getsourcelines(m.main)[1]}: {s.strip()}" for i, s in enumerate(src)
                                      if any(k in s for k in ("pannello_sviluppo", "ore_sviluppo", "GIORNO_FINE", "controlla_serie", "assert", "prove.registra",
                                                              "RIS /", "read_csv"))]
    for f in (m.segnali_mf, m.pesi_lungo, b.conta):
        s = inspect.getsource(f)
        out[f"{f.__module__}.{f.__name__}_usa_vault"] = any(k in s for k in ("vault", "GIORNO_FINE", "sviluppo"))
    # la stessa catena del main con un pannello qualunque: pannello di sviluppo passato come se fosse aperto (nessun dato nuovo)
    ctx = contesto(ore_cache())
    W, _ = pesi_207(ctx, "A")
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    out["catena_funzioni_uguale_al_main"] = float(np.abs(W - pk["W"]).max())
    # la G1 della conferma: ultima settimana della serie (solo la data, non i valori)
    g1 = ast.serie_nuove()["57 G1"]
    out["g1_ultima_settimana"] = data(int(g1.index.max()))
    out["g1_settimane_dal_2025"] = int((g1.index >= 20094).sum())
    salva("vault", out)
    log(out)


PARTI = {"rifai": p_rifai, "scelta": p_scelta, "banale": p_banale, "bootstrap": p_bootstrap, "sensi": p_sensi, "tempi": p_tempi,
         "taglio": p_taglio, "dati": p_dati, "minimi": p_minimi, "misure": p_misure, "esame": p_esame, "vault": p_vault}



def p_buchi() -> None:
    """Effetto dei buchi del 2022 sulla regola dei 90 giorni validi: giorni con molte monete senza candela fra quelle col prezzo il giorno prima e
    dopo il buco; settimane con l'interruttore acceso toccate; 207 A rifatta con «almeno 85 chiusure su 90» (solo per misurare)."""
    import research.programma7.duecentosettesima as m
    b, rif, qA, qB = base_e_rif()
    ctx = contesto(ore_cache())
    pan = ctx["pan"]
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W, A, ok, Rb, righe, lunedi, t0 = pk["W"], pk["A"], pk["ok"], pk["Rb"], pk["righe"], pk["lunedi"], pk["t0"]
    C = pan["close"]
    fin = np.isfinite(C)
    vive = fin.cumsum(axis=0) > 0
    rev = np.flip(np.flip(fin, 0).cumsum(axis=0) > 0, 0)
    dentro = vive & rev & ~fin                      # buco: la moneta ha prezzi prima e dopo
    per_g = dentro.sum(axis=1)
    out = {"giorni_con_buchi_5_o_piu": [(data(t0 + t), int(per_g[t])) for t in np.flatnonzero(per_g >= 5)]}
    U = ctx["ps"]["U"]
    tocc = []
    for k in righe:
        n_ex = int((U[k] & ~ok[k] & np.isfinite(A[k])).sum())
        n_am = int((U[k] & ok[k] & np.isfinite(A[k])).sum())
        if n_ex >= 5:
            tocc.append((data(int(lunedi[k])), bool(Rb[k]), n_ex, n_am))
    out["lunedi_con_5_o_piu_esclusioni"] = tocc
    out["di_cui_con_interruttore_acceso"] = int(sum(1 for t in tocc if t[1]))
    # 207 A con almeno 85 chiusure valide su 90 (misura del buco, non e' la regola)
    lun = ctx["lun"]
    ok2 = ok.copy()
    for k, mm in enumerate(lun):
        dom = int(mm) - 1
        if dom - 100 < 0:
            continue
        ok2[k] = np.isfinite(C[dom - 89: dom + 1]).sum(axis=0) >= 85
    W2 = m.pesi_lungo(A, ok2, Rb, U, ctx["sig"])
    x2 = conto_limite(ctx, W2)["netto"].reindex(LUNEDI).fillna(0.0)
    r2 = criteri(b, x2, rif)
    out["207A_con_85_su_90"] = {q: r2[q] for q in ("sharpe_miscela", "discesa_miscela", "margine_su_rif", "c1", "c2", "c3", "c4", "c5", "passa", "sharpe_sola", "composto_sola")}
    out["settimane_con_pesi_diversi"] = int((np.abs(W2[righe] - W[righe]).max(axis=1) > 1e-12).sum())
    salva("buchi", out)
    log(out)


PARTI["buchi"] = p_buchi




def p_g1composta() -> None:
    """G1 di «57 G1» e' la somma dei giorni (prima.py:46, voce 63); le regole della 224 dicono «rendimenti composti»: criteri rifatti con la
    settimana composta dai giorni di `giorni_G1.csv.gz` (solo sviluppo)."""
    from research.programma7.duecentoventiquattresima import riferimento_g1
    gd = pd.read_csv(P7 / "risultati_prima" / "giorni_G1.csv.gz")
    gd = gd.set_index(gd["giorno"].astype(int))["netto"]
    gd = gd[(gd.index >= PRIMO) & (gd.index <= vault.GIORNO_FINE)]
    bc = ((1 + gd).groupby((gd.index - PRIMO) // 7 * 7 + PRIMO).prod() - 1).reindex(LUNEDI).fillna(0.0)
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    rc = riferimento_g1(bc, qA)
    out = {"somma": criteri(b, c, rif), "composta": criteri(bc, c, rc), "btc_interruttore_composta": criteri(bc, qB, rc)}
    out["diff_max_settimana"] = float((bc - b).abs().max())
    salva("g1composta", out)
    for k, v in out.items():
        if isinstance(v, dict):
            log(f"{k:28} mix {v['sharpe_miscela']:.3f} base {v['sharpe_base']:.3f} rif {v['sharpe_rif']:.3f} marg {v['margine_su_rif']:+.3f} "
                f"comp mix {v['composto_miscela']:+.2f} passa {v['passa']} {[int(v[x]) for x in ('c1', 'c2', 'c3', 'c4', 'c5')]}")


PARTI["g1composta"] = p_g1composta




def p_anomali() -> None:
    """Valori anomali nei giorni tenuti: rendimenti giornalieri (apertura su apertura) oltre +60% o sotto -40%, e massimo/minimo del giorno lontani
    dall'apertura e dalla chiusura (candela sospetta); contributo di quei giorni al conto di 207 A."""
    from research.programma6 import seconda as sc
    pan = vault.pannello_sviluppo()
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    W, righe, lunedi, t0, sim = pk["W"], pk["righe"], pk["lunedi"], pk["t0"], pk["simboli"]
    r = sc.rendimenti(pan)
    O, H, L, C = pan["open"], pan["high"], pan["low"], pan["close"]
    grandi, sospette = [], []
    for k in righe:
        mm = int(lunedi[k] - t0)
        for j in np.flatnonzero(W[k] > 0):
            for t in range(mm, mm + 7):
                if r[t, j] > 0.6 or r[t, j] < -0.4:
                    grandi.append((sim[j], data(t0 + t), round(float(r[t, j]), 3), round(float(W[k, j]), 3)))
                if np.isfinite(H[t, j]) and (H[t, j] > 3 * max(O[t, j], C[t, j]) or L[t, j] < max(O[t, j], C[t, j]) / 3):
                    sospette.append((sim[j], data(t0 + t), float(O[t, j]), float(H[t, j]), float(L[t, j]), float(C[t, j])))
    out = {"giorni_tenuti_oltre_60_o_sotto_40": grandi, "candele_con_massimo_o_minimo_oltre_3_volte": sospette}
    salva("anomali", out)
    log(out)


PARTI["anomali"] = p_anomali




def p_ribilancio() -> None:
    """La 224 carica lo 0,05% sullo spostamento del ribilancio al riferimento G1 + 20% Bitcoin (duecentoventiquattresima.py:61-68) ma non alla
    miscela con la candidata («senza costo aggiuntivo»): criteri con lo stesso costo a tutte e due, e senza costo a tutte e due."""
    from research.programma7.duecentoventiquattresima import riferimento_g1
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    mix_costo = riferimento_g1(b, c)                    # stessa formula: 80/20 con 0,05% sullo spostamento
    rif0 = PESO * b + (1 - PESO) * qA
    out = {}
    for nome, m_, r_ in (("come_la_224", PESO * b + (1 - PESO) * c, rif), ("costo_a_tutte_e_due", mix_costo, rif), ("senza_costo_a_tutte_e_due", PESO * b + (1 - PESO) * c, rif0)):
        out[nome] = {"sharpe_miscela": sharpe(m_), "sharpe_rif": sharpe(r_), "margine": sharpe(m_) - sharpe(r_), "discesa_miscela": disc(m_), "discesa_rif": disc(r_),
                     "c4": bool(sharpe(m_) > sharpe(r_) and disc(m_) >= disc(r_))}
    wq = (1 - PESO) * (1 + c) / (PESO * (1 + b) + (1 - PESO) * (1 + c))
    out["spostamento_medio_207A"] = float(np.abs(wq - (1 - PESO)).mean())
    wb = (1 - PESO) * (1 + qA) / (PESO * (1 + b) + (1 - PESO) * (1 + qA))
    out["spostamento_medio_btc"] = float(np.abs(wb - (1 - PESO)).mean())
    salva("ribilancio", out)
    log(out)


PARTI["ribilancio"] = p_ribilancio




def p_g1_300() -> None:
    """G1 nel bot e' al 300% dal 7 dicembre (la serie «57 G1» al 200%): miscela con la parte di G1 per 1,5 (approssimazione lineare: lordo, spese e
    funding crescono con la leva; senza margine) contro lo stesso con 20% di Bitcoin sempre e con l'interruttore."""
    b, rif, qA, qB = base_e_rif()
    c = serie_207a()
    out = {}
    for nome, x in (("207A", c), ("btc_sempre", qA), ("btc_interruttore", qB), ("niente", 0 * c)):
        m_ = PESO * 1.5 * b + (1 - PESO) * x
        out[nome] = {"sharpe": sharpe(m_), "discesa": disc(m_), "composto": comp(m_)}
    out["g1_300_sola"] = {"sharpe": sharpe(1.5 * b), "discesa": disc(1.5 * b), "composto": comp(1.5 * b)}
    salva("g1_300", out)
    log(out)


PARTI["g1_300"] = p_g1_300




def p_caso_scelta() -> None:
    """Quante scelte a caso (stessa banda, stesso interruttore, stesse monete ammesse, pesi inverso della volatilita', a mercato) passano TUTTI e
    cinque i criteri della 224 accanto a G1: la frequenza con cui la scelta della 224 promuove una compagna senza segnale di momento."""
    import research.programma7.duecentosettesima as m
    b, rif, qA, qB = base_e_rif()
    ctx = contesto(ore_cache())
    pk = pickle.loads((CACHE / "W207A.pkl").read_bytes())
    A, ok, Rb = pk["A"], pk["ok"], pk["Rb"]
    U, sig = ctx["ps"]["U"], ctx["sig"]
    esiti = []
    for s in range(200):
        rng = np.random.default_rng(5000 + s)          # stessi semi della parte «banale»
        Z = rng.random(A.shape)
        Z[~np.isfinite(A)] = np.nan
        Wz = m.pesi_lungo(Z, ok, Rb, U, sig)
        x = conto_mercato(ctx, Wz).reindex(LUNEDI).fillna(0.0)
        r = criteri(b, x, rif)
        esiti.append({k: r[k] for k in ("c1", "c2", "c3", "c4", "c5", "passa", "sharpe_miscela", "margine_su_rif")})
    df = pd.DataFrame(esiti)
    out = {"scelte": 200, "passano_tutti_e_cinque": int(df.passa.sum()), "quota": float(df.passa.mean()),
           "per_criterio": {k: int(df[k].sum()) for k in ("c1", "c2", "c3", "c4", "c5")}}
    salva("caso_scelta", out)
    log(out)


PARTI["caso_scelta"] = p_caso_scelta


if __name__ == "__main__":
    PARTI[A_.parte]()
