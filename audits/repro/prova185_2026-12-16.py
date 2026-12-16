"""Audit della prova 185 (F5 con la folla che paga: A filtro, B pesi), 16 dicembre 2026, backtest-auditor.

Solo periodo di sviluppo (fino al 31 dicembre 2024): pannello da `vault.pannello_sviluppo`, candele orarie da `vault.ore_sviluppo`,
interesse aperto da `centottantacinquesima.matrice_oi` (taglia a GIORNO_FINE). Nessun dato dal 1° gennaio 2025 letto o stampato.

Uso (dalla radice del repository):
  python3 -I audits/repro/prova185_2026-12-16.py <parte>[,<parte>...] [--cache <cartella>]
Parti: base (prima: contesto, pesi, ore del lunedi' in cache), rifai (il main_varianti con RIS dirottato e registro spento), conto
(conto veloce = conta_lim, convalida), tempi, sensi (prima di esame), caso, costi, misure, esame (lento: circa 30 minuti), dati, dati2,
minimi, periodo, campione (scarica 300 file pubblici dei lunedi' 2021-2024 nella cache), proxy_chiuso, meccanismo, banale, rischio,
chiuso (prova a secco del programma del periodo chiuso sullo sviluppo, con apertura finta solo in memoria).
Ogni parte scrive solo `audits/repro/prova185_2026-12-16_esito_<parte>.json`; le cache vanno in --cache (mai `research/data/`).
"""
from __future__ import annotations

import argparse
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
ARG.add_argument("--cache", default="/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/cache_prova185")
A = ARG.parse_args()
CACHE = Path(A.cache)
CACHE.mkdir(parents=True, exist_ok=True)
assert "research/data" not in str(CACHE.resolve())

from research.programma6 import asticella as ast  # noqa: E402
from research.programma6 import cinquantunesima as cu  # noqa: E402
from research.programma6 import seconda as sc  # noqa: E402
from research.programma6 import terza as te  # noqa: E402
from research.programma6.motore import MAKER  # noqa: E402
from research.programma7 import centottantacinquesima as cp  # noqa: E402
from research.src import vault  # noqa: E402

RIS185 = RADICE / "research/programma7/risultati_centottantacinquesima"
FILTRI = RADICE / "bot/portafoglio/filtri_conto_vero.json"
PARTI = {}


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"prova185_2026-12-16_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, default=str, ensure_ascii=False))
    log("scritto", f.name)


def parte(fn):
    PARTI[fn.__name__.replace("p_", "")] = fn
    return fn


def salvata(v: str) -> pd.Series:
    return pd.read_csv(RIS185 / f"settimane_{v}.csv.gz", index_col=0)["netto"]


# ----------------------------------------------------------------------------------------------------------------------------
# contesto e conto veloce
# ----------------------------------------------------------------------------------------------------------------------------
def folla_con(oi, qv, t0, lun, U, n_oi=7, lag_oi=0, n_qv=7, lag_qv=1):
    """Come `cp.folla`, con finestre e ritardi variabili: oi giorni L-lag_oi-n_oi+1..L-lag_oi, qv giorni L-lag_qv-n_qv+1..L-lag_qv.
    Con (7, 0, 7, 1) e' identica a `cp.folla`."""
    out = np.full(U.shape, 0.5)
    m_oi, m_qv = math.ceil(4 * n_oi / 7), math.ceil(4 * n_qv / 7)
    for k, L in enumerate(lun):
        i = int(L - t0)
        a = oi[i - lag_oi - n_oi + 1: i - lag_oi + 1]
        b = qv[i - lag_qv - n_qv + 1: i - lag_qv + 1]
        with np.errstate(all="ignore"):
            mo = np.where(np.isfinite(a).sum(0) >= m_oi, np.nanmean(np.where(np.isfinite(a), a, np.nan), 0), np.nan)
            mv = np.where(np.isfinite(b).sum(0) >= m_qv, np.nanmean(np.where(np.isfinite(b), b, np.nan), 0), np.nan)
            c = mo / mv
        idx = np.flatnonzero(U[k] & np.isfinite(c) & (mv > 0))
        if len(idx) >= 2:
            r = pd.Series(c[idx]).rank(pct=False).to_numpy()
            out[k, idx] = (r - 1) / (len(idx) - 1)
    return out


@parte
def p_base():
    from research.programma6 import ottava as ot, sesta as se, ventiquattresima as vq
    t = time.time()
    pan = vault.pannello_sviluppo()
    assert pan["t0"] + pan["close"].shape[0] - 1 == vault.GIORNO_FINE
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    ct = np.where(np.isfinite(sig), -S7, np.nan)
    W5 = vq.pesi_banda(ct, ps["U"], sig)
    rango = cp.folla(pan, ps, sig)
    righe = np.flatnonzero((ps["lunedi"] >= cp.PRIMO_LUNEDI) & (ps["lunedi"] + 6 <= vault.GIORNO_FINE))
    WA = vq.pesi_banda(ct, ps["U"] & (rango >= 0.5), sig)
    WB = cp.riporta_lati(W5 * (0.5 + rango), W5)
    oi = cp.matrice_oi(pan)
    log("pesi", round(time.time() - t), "s; righe", len(righe))
    # ore del lunedi' (00:00 e 01:00) per ogni moneta dell'universo nelle righe e nei lunedi' prima (per la banda)
    S = len(ps["simboli"])
    Wn = len(ps["lunedi"])
    O = np.full((Wn, S), np.nan)
    H, Lo, P1 = O.copy(), O.copy(), O.copy()
    usate = np.flatnonzero(ps["U"][righe].any(0) | (W5[righe] != 0).any(0))
    for n_, j in enumerate(usate):
        b = vault.ore_sviluppo(ps["simboli"][j])
        if b.empty:
            continue
        for w in righe:
            ora = int(ps["lunedi"][w]) * 24
            if ora in b.index and ora + 1 in b.index:
                x = b.loc[[ora, ora + 1]]
                O[w, j], H[w, j], Lo[w, j], P1[w, j] = x["open"].iloc[0], x["high"].iloc[0], x["low"].iloc[0], x["open"].iloc[1]
    log("ore", len(usate), "monete", round(time.time() - t), "s")
    j_btc = ps["simboli"].index("BTCUSDT")
    pk = {"R": ps["R"], "F": ps["F"], "lunedi": ps["lunedi"], "simboli": ps["simboli"], "U": ps["U"], "costo": sc.costi_moneta(ps["simboli"]),
          "sig": sig, "ct": ct, "W5": W5, "WA": WA, "WB": WB, "rango": rango, "righe": righe, "oi": oi, "qv": pan["quote_volume"],
          "close": pan["close"], "t0": int(pan["t0"]), "O": O, "H": H, "Lo": Lo, "P1": P1, "j_btc": j_btc,
          "funding_stimato": pan.get("funding_stimato"), "rilanci": pan.get("rilanci")}
    (CACHE / "base.pkl").write_bytes(pickle.dumps(pk))
    salva("base", {"righe": len(righe), "primo": sc.data(int(ps["lunedi"][righe[0]])), "ultimo": sc.data(int(ps["lunedi"][righe[-1]])),
                   "monete_ore": int(len(usate)), "secondi": round(time.time() - t)})


def base():
    return pickle.loads((CACHE / "base.pkl").read_bytes())


def conto(b, W, oltre=0.0, mercato=False, righe=None):
    """Il conto di `cp.conta_lim` sulle righe: lordo, spese (a limite: MAKER se il prezzo passa l'apertura di oltre `oltre`, altrimenti
    costo a mercato + prezzo dell'ora dopo; mercato=True: tutte a mercato), funding, netto."""
    righe = b["righe"] if righe is None else righe
    Wr, R, F = W[righe], b["R"][righe], b["F"][righe]
    d = te.conto(Wr, R, F, b["costo"])
    d.index = b["lunedi"][righe]
    if not mercato:
        D = cu.variazioni(Wr, R)
        O, H, Lo, P1 = (b[k][righe] for k in ("O", "H", "Lo", "P1"))
        compra = D > 0
        ok = np.isfinite(O) & np.isfinite(H) & np.isfinite(Lo) & np.isfinite(P1)
        with np.errstate(all="ignore"):
            preso = np.where(compra, Lo < O * (1 - oltre), H > O * (1 + oltre))
            contro = np.where(compra, P1 / O - 1, 1 - P1 / O)
        c = np.where(ok, np.where(preso, MAKER, b["costo"][None, :] + contro), b["costo"][None, :])
        att = np.abs(D) > 1e-9
        sp = (np.abs(D) * np.where(att, c, 0.0)).sum(1)
        d["spese_mercato"] = d["spese"]
        d["spese"] = sp
        d["netto"] = d["lordo"] - d["spese"] - d["funding"]
        d.attrs["quota_limite"] = float((att & ok & preso).sum() / max(att.sum(), 1))
        d.attrs["senza_ore"] = int((att & ~ok).sum())
    return d


def misure(s: pd.Series) -> dict:
    eq = (1 + s).cumprod()
    dd = eq / eq.cummax() - 1
    sotto = (dd < 0).astype(int).to_numpy()
    lungo, cur = 0, 0
    for x in sotto:
        cur = cur + 1 if x else 0
        lungo = max(lungo, cur)
    neg = s[s < 0]
    anni = pd.to_datetime(s.index.values * 86400, unit="s").year
    return {"settimane": int(len(s)), "composto": float(eq.iloc[-1] - 1), "sharpe": float(s.mean() / s.std(ddof=1) * math.sqrt(52)),
            "sortino": float(s.mean() / math.sqrt((np.minimum(s, 0) ** 2).mean()) * math.sqrt(52)), "discesa": float(dd.min()),
            "durata_discesa_settimane": int(lungo), "per_anno": {int(y): float((1 + s[anni == y]).prod() - 1) for y in sorted(set(anni))},
            "settimane_negative": int((s < 0).sum()), "peggiore": float(s.min()), "migliore": float(s.max())}


def confronto(s: pd.Series, r: pd.Series) -> dict:
    dif = (s - r).dropna()
    n = len(dif)
    t = float(dif.mean() / dif.std(ddof=1) * math.sqrt(n))
    tr = float(t * math.sqrt(ast.rapporto_robusto(dif, ast.RITARDI)))
    return {"vantaggio_composto": float((1 + s).prod() - (1 + r).prod()), "diff_sharpe": float(s.mean() / s.std() * math.sqrt(52) - r.mean() / r.std() * math.sqrt(52)),
            "diff_discesa": float(misure(s)["discesa"] - misure(r)["discesa"]), "t": t, "t_robusto": tr, "meglio": int((dif > 0).sum()), "n": n}


# ----------------------------------------------------------------------------------------------------------------------------
@parte
def p_rifai():
    """Il main_varianti della prova, con le uscite in cache e il registro spento; confronto con le serie committate."""
    from research.src import prove
    righe_reg = []
    prove.registra = lambda *a, **k: righe_reg.append((a[1] if len(a) > 1 else k.get("id_variante"), a[6] if len(a) > 6 else k.get("esito")))
    out_dir = CACHE / "rifai"
    out_dir.mkdir(exist_ok=True)
    cp.RIS = out_dir
    t = time.time()
    rc = cp.main_varianti()
    out = {"codice_uscita": rc, "secondi": round(time.time() - t), "registro_spento": righe_reg}
    for v in ("riferimento", "A", "B"):
        a = pd.read_csv(out_dir / f"settimane_{v}.csv.gz", index_col=0)["netto"]
        c = salvata(v)
        out[v] = {"lunedi_uguali": bool(a.index.equals(c.index)), "diff_max": float((a - c).abs().max()), "composto_rifatto": float((1 + a).prod() - 1),
                  "composto_committato": float((1 + c).prod() - 1)}
    e1 = json.loads((out_dir / "esame.json").read_text())
    e0 = json.loads((RIS185 / "esame.json").read_text())
    out["esame_rifatto"] = {v: e1[v]["esame"] for v in ("A", "B")}
    out["esame_committato"] = {v: e0[v]["esame"] for v in ("A", "B")}
    out["t_robusto_differenza_rifatto_prima_della_correzione"] = {v: e1[v]["confronto_F5"]["t_robusto_stimato"] for v in ("A", "B")}
    out["t_robusto_differenza_committato"] = {v: e0[v]["confronto_F5"]["t_robusto_stimato"] for v in ("A", "B")}
    salva("rifai", out)


@parte
def p_conto():
    """Convalida del conto veloce contro le serie committate (stessi pesi, stessa regola del limite)."""
    b = base()
    out = {}
    for v, W in (("riferimento", b["W5"]), ("A", b["WA"]), ("B", b["WB"])):
        d = conto(b, W)
        c = salvata(v)
        out[v] = {"diff_max": float((d["netto"] - c).abs().max()), "quota_limite": d.attrs["quota_limite"], "senza_ore": d.attrs["senza_ore"]}
    salva("conto", out)


@parte
def p_tempi():
    """Sguardo nel futuro: il valore delle 00:00 del lunedi' e' l'istante della decisione (e nei file non ordinati la prima riga puo'
    essere di un'altra ora). Rifatto con l'interesse aperto fino alla domenica (L-7..L-1) e con tutto un giorno prima."""
    from research.programma6 import ventiquattresima as vq
    b = base()
    lun, U, t0 = b["lunedi"], b["U"], b["t0"]
    ref = conto(b, b["W5"])["netto"]
    out = {"riferimento": misure(ref)}
    casi = {"come_la_prova": dict(), "oi_fino_alla_domenica": dict(lag_oi=1), "tutto_un_giorno_prima": dict(lag_oi=1, lag_qv=2),
            "oi_solo_lunedi_00": dict(n_oi=1), "qv_fino_al_lunedi_errato": dict(lag_qv=0)}
    for nome, kw in casi.items():
        r = folla_con(b["oi"], b["qv"], t0, lun, U, **kw)
        if nome == "come_la_prova":
            out["rango_uguale_alla_prova"] = bool(np.allclose(r, b["rango"], equal_nan=True))
        WA = vq.pesi_banda(b["ct"], U & (r >= 0.5), b["sig"])
        WB = cp.riporta_lati(b["W5"] * (0.5 + r), b["W5"])
        sa, sb = conto(b, WA)["netto"], conto(b, WB)["netto"]
        out[nome] = {"A": misure(sa) | {"contro_F5": confronto(sa, ref)}, "B": misure(sb) | {"contro_F5": confronto(sb, ref)},
                     "corr_rango_con_prova": float(np.corrcoef(r[b["righe"]].ravel(), b["rango"][b["righe"]].ravel())[0, 1])}
        log(nome, "A", round(out[nome]["A"]["composto"], 3), "B", round(out[nome]["B"]["composto"], 3))
    salva("tempi", out)


@parte
def p_sensi():
    """±10% e ±20%: soglia del filtro (A), scostamento e pendenza del peso (B), finestra dei 7 giorni (A e B)."""
    from research.programma6 import ventiquattresima as vq
    b = base()
    ref = conto(b, b["W5"])["netto"]
    out = {"A_soglia": {}, "B_scostamento": {}, "B_pendenza": {}, "finestra": {}}
    serie = {}
    for q in (0.4, 0.45, 0.5, 0.55, 0.6):
        s = conto(b, vq.pesi_banda(b["ct"], b["U"] & (b["rango"] >= q), b["sig"]))["netto"]
        out["A_soglia"][q] = misure(s) | {"contro_F5": confronto(s, ref)}
        serie[f"A_q{q}"] = s
    for a in (0.4, 0.45, 0.5, 0.55, 0.6):
        s = conto(b, cp.riporta_lati(b["W5"] * (a + b["rango"]), b["W5"]))["netto"]
        out["B_scostamento"][a] = misure(s) | {"contro_F5": confronto(s, ref)}
        serie[f"B_a{a}"] = s
    for k in (0.8, 0.9, 1.0, 1.1, 1.2):
        s = conto(b, cp.riporta_lati(b["W5"] * np.maximum(1 + k * (b["rango"] - 0.5), 1e-6), b["W5"]))["netto"]
        out["B_pendenza"][k] = misure(s) | {"contro_F5": confronto(s, ref)}
        serie[f"B_k{k}"] = s
    for n in (6, 8):
        r = folla_con(b["oi"], b["qv"], b["t0"], b["lunedi"], b["U"], n_oi=n, n_qv=n)
        sa = conto(b, vq.pesi_banda(b["ct"], b["U"] & (r >= 0.5), b["sig"]))["netto"]
        sb = conto(b, cp.riporta_lati(b["W5"] * (0.5 + r), b["W5"]))["netto"]
        out["finestra"][n] = {"A": misure(sa) | {"contro_F5": confronto(sa, ref)}, "B": misure(sb) | {"contro_F5": confronto(sb, ref)}}
        serie[f"A_n{n}"], serie[f"B_n{n}"] = sa, sb
    pd.DataFrame(serie).to_pickle(CACHE / "sensi.pkl")
    salva("sensi", out)


@parte
def p_caso():
    """La versione banale: B con il rango di folla mescolato fra le monete dell'universo ogni lunedi' (stessa distribuzione dei
    moltiplicatori), A con un filtro a caso della meta' dell'universo; 200 estrazioni ciascuna. B al contrario (1,5 - rango)."""
    from research.programma6 import ventiquattresima as vq
    b = base()
    ref = conto(b, b["W5"])["netto"]
    rng = np.random.default_rng(185)
    vera = {v: confronto(conto(b, W)["netto"], ref) for v, W in (("A", b["WA"]), ("B", b["WB"]))}
    vera_m = {v: misure(conto(b, W)["netto"]) for v, W in (("A", b["WA"]), ("B", b["WB"]))}
    contrario = conto(b, cp.riporta_lati(b["W5"] * (1.5 - b["rango"]), b["W5"]))["netto"]
    res = {"A": [], "B": []}
    U = b["U"]
    for it in range(200):
        r = np.full(U.shape, 0.5)
        for k in range(U.shape[0]):
            idx = np.flatnonzero(U[k])
            if len(idx) >= 2:
                r[k, idx] = rng.permutation(b["rango"][k, idx])
        sB = conto(b, cp.riporta_lati(b["W5"] * (0.5 + r), b["W5"]))["netto"]
        sA = conto(b, vq.pesi_banda(b["ct"], U & (r >= 0.5), b["sig"]))["netto"]
        for v, s in (("A", sA), ("B", sB)):
            c = confronto(s, ref)
            m = misure(s)
            res[v].append((c["vantaggio_composto"], c["diff_sharpe"], m["discesa"], m["sharpe"]))
        if it % 50 == 49:
            log("estrazioni", it + 1)
    out = {"vera": vera, "vera_misure": {v: {k: vera_m[v][k] for k in ("composto", "sharpe", "discesa")} for v in vera_m},
           "contrario_B": misure(contrario) | {"contro_F5": confronto(contrario, ref)}}
    for v in ("A", "B"):
        x = np.array(res[v])
        out[v] = {"estrazioni": len(x), "quota_vantaggio_composto_almeno_vero": float((x[:, 0] >= vera[v]["vantaggio_composto"]).mean()),
                  "quota_diff_sharpe_almeno_vera": float((x[:, 1] >= vera[v]["diff_sharpe"]).mean()),
                  "quota_discesa_almeno_vera": float((x[:, 2] >= vera_m[v]["discesa"]).mean()),
                  "quota_batte_F5_composto": float((x[:, 0] > 0).mean()),
                  "vantaggio_mediana_q05_q95": [float(np.quantile(x[:, 0], q)) for q in (0.5, 0.05, 0.95)],
                  "diff_sharpe_mediana_q05_q95": [float(np.quantile(x[:, 1], q)) for q in (0.5, 0.05, 0.95)],
                  "discesa_mediana_q05_q95": [float(np.quantile(x[:, 2], q)) for q in (0.5, 0.05, 0.95)]}
    salva("caso", out)


@parte
def p_costi():
    """A mercato e con il limite che deve passare l'apertura dello 0,05% e dello 0,10% (voce 26), e spese doppie."""
    b = base()
    out = {}
    for nome, kw in (("tocco", {}), ("mercato", {"mercato": True}), ("oltre_0_05", {"oltre": 0.0005}), ("oltre_0_10", {"oltre": 0.001})):
        dr = conto(b, b["W5"], **kw)
        ref = dr["netto"]
        out[nome] = {"riferimento": misure(ref)}
        for v, W in (("A", b["WA"]), ("B", b["WB"])):
            d = conto(b, W, **kw)
            out[nome][v] = misure(d["netto"]) | {"contro_F5": confronto(d["netto"], ref), "spese_totali": float(d["spese"].sum()),
                                                 "quota_limite": d.attrs.get("quota_limite")}
        out[nome]["spese_riferimento"] = float(dr["spese"].sum())
    dr = conto(b, b["W5"])
    out["spese_doppie"] = {}
    ref2 = dr["netto"] - dr["spese"]
    for v, W in (("A", b["WA"]), ("B", b["WB"])):
        d = conto(b, W)
        s2 = d["netto"] - d["spese"]
        out["spese_doppie"][v] = misure(s2) | {"contro_F5": confronto(s2, ref2)}
    out["spese_doppie"]["riferimento"] = misure(ref2)
    salva("costi", out)


@parte
def p_misure():
    """Concentrazione, anni, clima del Bitcoin, esposizione, pesi per moneta, numero di monete per lato, costo per giro."""
    b = base()
    righe = b["righe"]
    jb = b["j_btc"]
    btc = pd.Series(b["R"][righe, jb], index=b["lunedi"][righe])
    b13 = (1 + btc).rolling(13, min_periods=13).apply(np.prod, raw=True) - 1
    clima = pd.Series(np.where(b13 > 0.15, "rialzo", np.where(b13 < -0.15, "ribasso", "laterale")), index=btc.index)
    clima[b13.isna()] = "primi_12"
    out = {"definizione_clima": "rendimento del Bitcoin nelle 13 settimane che finiscono con la settimana: sopra +15% rialzo, sotto -15% ribasso, altrimenti laterale",
           "settimane_per_clima": clima.value_counts().to_dict()}
    ref = None
    for v, W in (("riferimento", b["W5"]), ("A", b["WA"]), ("B", b["WB"])):
        d = conto(b, W)
        s = d["netto"]
        ref = s if v == "riferimento" else ref
        tot = s.sum()
        mesi = s.groupby(pd.to_datetime(s.index.values * 86400, unit="s").to_period("M")).sum()
        Wr = W[righe]
        m = misure(s)
        m |= {"quota_5_settimane_migliori": float(s.nlargest(5).sum() / tot), "quota_3_mesi_migliori": float(mesi.nlargest(3).sum() / tot),
              "mesi_migliori": {str(k): float(x) for k, x in mesi.nlargest(3).items()},
              "per_clima": {c: {"settimane": int((clima == c).sum()), "somma": float(s[clima == c].sum()), "media": float(s[clima == c].mean())} for c in clima.unique()},
              "lordo_l_anno": float(d["lordo"].sum() / len(s) * 52), "spese_l_anno": float(d["spese"].sum() / len(s) * 52),
              "funding_l_anno": float(d["funding"].sum() / len(s) * 52), "netto_medio_settimana": float(s.mean()), "spese_medie_settimana": float(d["spese"].mean()),
              "giro_medio": float(d["giro"].mean()), "esposizione_lorda_media": float(np.abs(Wr).sum(1).mean()),
              "settimane_con_posizioni": int((np.abs(Wr).sum(1) > 0).sum()),
              "monete_lunghe_media_min": [float((Wr > 0).sum(1).mean()), int((Wr > 0).sum(1).min())],
              "monete_corte_media_min": [float((Wr < 0).sum(1).mean()), int((Wr < 0).sum(1).min())],
              "peso_massimo_moneta": float(np.abs(Wr).max()), "peso_massimo_mediano_per_settimana": float(np.median(np.abs(Wr).max(1))),
              "settimane_peso_oltre_0_6_a_m1_5": int((np.abs(Wr).max(1) * 1.5 > 0.9).sum())}
        if v != "riferimento":
            dif = s - ref
            m["quota_differenza_5_settimane_migliori"] = float(dif.nlargest(5).sum() / dif.sum())
            m["differenza_per_anno"] = {int(y): float(dif[pd.to_datetime(dif.index.values * 86400, unit="s").year == y].sum()) for y in (2021, 2022, 2023, 2024)}
            m["differenza_per_clima"] = {c: float(dif[clima == c].sum()) for c in clima.unique()}
            m["differenza_settimana_migliore"] = [int(dif.idxmax()), sc.data(int(dif.idxmax())), float(dif.max())]
            m["differenza_settimana_peggiore"] = [int(dif.idxmin()), sc.data(int(dif.idxmin())), float(dif.min())]
        out[v] = m
    salva("misure", out)


@parte
def p_esame():
    """L'esame in vigore rifatto: serie committate, con la famiglia in V, dal 7 marzo 2022 (lettura assoluta del cancello), senza
    il 2021, e i vicini della sensibilita'."""
    import importlib.util
    sp = importlib.util.spec_from_file_location("p168", QUI / "prova168_2026-11-27.py")
    b = base()
    mz = ast.mazzo()
    log("mazzo", len(mz[0]), len(mz[1]))
    nomi_185 = [n for n in mz[0] if n.startswith("185")]

    def es(nuove, fam=True):
        e = ast.esame(nuove=nuove, candidate=list(nuove), base=mz)
        o = {}
        for n, c in e["candidate"].items():
            iv = c["in_vigore"]
            o[n] = {"esito": iv["esito"], "probabilita": iv["probabilita"], "t_robusto": iv["t"], "settimane_efficaci": iv["settimane_efficaci"],
                    "per_anno": iv["per_anno"], "regola_prima": c["non_ufficiali"]["regola_fino_al_27_novembre"]["probabilita"],
                    "controllo_13": (c["non_ufficiali"]["controllo_13_ritardi"] or {}).get("probabilita"), "gruppo_n": len(c["gruppo"]),
                    "gruppo_esempi": c["gruppo"][:6], "sharpe": c["misure"]["sharpe"]}
            if fam:
                serie = dict(mz[0])
                serie.update({k: ast.periodo(s) for k, s in nuove.items()})
                gr_b = ast._senza(e["gruppi"], serie, ast.BOCCIATE_DAL_REVISORE)
                famg = next(g for g in gr_b if n in g["membri"])
                v = [g["sharpe"] for g in gr_b if g is not famg and abs(g["sharpe"] * math.sqrt(g["settimane"] / 52)) <= 3] + [famg["sharpe"]]
                v += [float(x) for x in mz[1]]
                m = c["misure"]
                o[n]["probabilita_famiglia_in_v"] = te.sharpe_corretto(m["sharpe"], iv["settimane_efficaci"], m["asimmetria"], m["curtosi"], v, 52,
                                                                      n_prove=e["in_vigore"]["famiglie"])
                o[n]["famiglia"] = {"membri": len(famg["membri"]), "sharpe": famg["sharpe"]}
        o["_mazzo"] = {"famiglie": e["in_vigore"]["famiglie"], "in_v": e["in_vigore"]["in_v"], "dev_v": e["in_vigore"]["deviazione_v"]}
        return o

    out = {"serie_185_gia_nel_mazzo": nomi_185}
    sA, sB = salvata("A"), salvata("B")
    out["committate"] = es({"185 A": sA, "185 B": sB})
    log("committate", {k: v.get("probabilita") for k, v in out["committate"].items() if not k.startswith("_")})
    ref = salvata("riferimento")
    out["riferimento_F5_stesse_settimane"] = es({"185 R": ref}, fam=False)
    g0 = sc.giorno(2022, 3, 7)
    out["dal_7_marzo_2022"] = es({"185 A": sA[sA.index >= g0], "185 B": sB[sB.index >= g0]}, fam=False)
    g1 = sc.giorno(2022, 1, 3)
    out["senza_2021"] = es({"185 A": sA[sA.index >= g1], "185 B": sB[sB.index >= g1]}, fam=False)
    f = CACHE / "sensi.pkl"
    if f.exists():
        sv = pd.read_pickle(f)
        out["vicini"] = {}
        for c in sv.columns:
            if c.startswith("B") or c.startswith("A_q") or c.startswith("A_n"):
                r = es({"185 B": sv[c]}, fam=False)["185 B"]
                out["vicini"][c] = {k: r[k] for k in ("esito", "probabilita", "t_robusto", "sharpe")}
        log("vicini", {k: round(v["probabilita"], 3) for k, v in out["vicini"].items()})
    salva("esame", out)


@parte
def p_dati():
    """Dati nelle 160 settimane: buchi nelle chiusure, zombi, funding stimato, interesse aperto (copertura del peso, valori anomali),
    universo del 28 febbraio 2022."""
    b = base()
    righe, lun, t0 = b["righe"], b["lunedi"], b["t0"]
    C, qv, oi = b["close"], b["qv"], b["oi"]
    out = {}
    tenute = np.flatnonzero(((b["WB"][righe] != 0) | (b["WA"][righe] != 0) | (b["W5"][righe] != 0)).any(0))
    g0, g1 = int(lun[righe[0]] - t0), int(lun[righe[-1]] - t0 + 6)
    buchi, zombi, stim = [], [], 0
    fs = b["funding_stimato"]
    for j in tenute:
        c = C[g0: g1 + 1, j]
        fin = np.isfinite(c)
        if fin.any():
            a, z = np.flatnonzero(fin)[[0, -1]]
            dentro = ~fin[a: z + 1]
            if dentro.any():
                buchi.append((b["simboli"][j], int(dentro.sum())))
            q = qv[g0: g1 + 1, j][a: z + 1]
            cc = c[a: z + 1]
            zz = (q == 0) & (np.r_[np.nan, np.diff(cc)] == 0)
            if zz.any():
                zombi.append((b["simboli"][j], int(zz.sum())))
        if fs is not None:
            x = np.asarray(fs)[g0: g1 + 1, j] if not isinstance(fs, pd.DataFrame) else fs.iloc[g0: g1 + 1, j].to_numpy()
            stim += int(np.nansum(x.astype(float)))
    out["monete_tenute"] = int(len(tenute))
    out["buchi_nelle_chiusure"] = {"monete": len(buchi), "giorni": int(sum(x[1] for x in buchi)), "esempi": buchi[:15]}
    out["zombi"] = {"monete": len(zombi), "esempi": zombi[:10]}
    out["funding_stimato_giorni_moneta"] = stim if fs is not None else "colonna assente"
    # copertura del peso di B con il dato dell'interesse aperto (rango diverso da 0,5 esatto o dato presente)
    Wb = np.abs(b["WB"][righe])
    W5 = np.abs(b["W5"][righe])
    con_dato = np.zeros_like(W5, dtype=bool)
    for kk, k in enumerate(righe):
        i = int(lun[k] - t0)
        con_dato[kk] = np.isfinite(oi[i - 6: i + 1]).sum(0) >= 4
    out["quota_peso_F5_senza_dato_oi"] = float((W5 * ~con_dato).sum() / W5.sum())
    out["settimane_con_monete_tenute_senza_dato"] = int(((W5 > 0) & ~con_dato).any(1).sum())
    # interesse aperto anomalo: zeri, salti di un giorno oltre x10 o sotto /10, per le monete tenute
    x = oi[g0 - 7: g1 + 1][:, tenute]
    with np.errstate(all="ignore"):
        rap = x[1:] / x[:-1]
    out["oi_zeri"] = int((x == 0).sum())
    out["oi_salti_x10"] = int(((rap > 10) | (rap < 0.1)).sum())
    out["oi_salti_x3"] = int(((rap > 3) | (rap < 1 / 3)).sum())
    # rango della folla: quante monete per lunedi' col dato e distribuzione dei moltiplicatori di B
    U = b["U"][righe]
    out["monete_universo_min_med"] = [int(U.sum(1).min()), float(np.median(U.sum(1)))]
    r = b["rango"][righe]
    out["moltiplicatore_B_sulle_tenute"] = {"min": float((0.5 + r)[W5 > 0].min()), "max": float((0.5 + r)[W5 > 0].max()),
                                            "media": float((0.5 + r)[W5 > 0].mean())}
    # folla e lati: rango medio delle lunghe e delle corte di F5 (la folla e' piu' alta dove F5 vende?)
    out["rango_medio_lunghe_corte_F5"] = [float(r[b["W5"][righe] > 0].mean()), float(r[b["W5"][righe] < 0].mean())]
    k28 = int(np.flatnonzero(lun == sc.giorno(2022, 2, 28))[0])
    out["28_febbraio_2022"] = {"universo": int(b["U"][k28].sum()), "universo_settimana_prima": int(b["U"][k28 - 1].sum()),
                               "universo_settimana_dopo": int(b["U"][k28 + 1].sum())}
    salva("dati", out)


@parte
def p_minimi():
    """F5 e B al 300% (m=1,5) a 1.000 USDT: ordini sotto il minimo vero (filtri_conto_vero.json), esclusi gli azzeramenti."""
    b = base()
    filt = json.loads(FILTRI.read_text())["filtri"]
    righe = b["righe"]
    C = b["close"]
    out = {}
    for cap in (1000.0, 3000.0):
        o = {}
        for v, W in (("riferimento", b["W5"]), ("A", b["WA"]), ("B", b["WB"])):
            Wr = W[righe] * 1.5
            D = cu.variazioni(Wr, b["R"][righe])
            n = sotto = 0
            vs = vt = 0.0
            for kk, k in enumerate(righe):
                i = int(b["lunedi"][k] - b["t0"]) - 1
                for j in np.flatnonzero(np.abs(D[kk]) > 1e-9):
                    f = filt.get(b["simboli"][j]) or {"valore_minimo": 5.0, "quantita_minima": 0.0}
                    val = abs(D[kk, j]) * cap
                    p = C[i, j] if np.isfinite(C[i, j]) else 0.0
                    mn = max(float(f["valore_minimo"]), float(f["quantita_minima"]) * p)
                    n += 1
                    vt += val
                    if Wr[kk, j] != 0 and val < mn:
                        sotto += 1
                        vs += val
            o[v] = {"ordini": n, "sotto_minimo": sotto, "quota": sotto / n, "quota_valore": vs / vt}
        out[f"capitale_{int(cap)}"] = o
    salva("minimi", out)


@parte
def p_periodo():
    """Effetto della lettura del cancello 0: le stesse serie dal 7 marzo 2022 (prima settimana dopo il 28 febbraio, lettura assoluta)."""
    out = {}
    ref = salvata("riferimento")
    for g, nome in ((sc.giorno(2022, 3, 7), "dal_7_marzo_2022"), (sc.giorno(2022, 1, 3), "dal_3_gennaio_2022")):
        r = ref[ref.index >= g]
        out[nome] = {"riferimento": misure(r)}
        for v in ("A", "B"):
            s = salvata(v)
            s = s[s.index >= g]
            out[nome][v] = misure(s) | {"contro_F5": confronto(s, r)}
    c = json.loads((RIS185 / "cancello0.json").read_text())
    out["cancello_assoluto"] = {k: c.get(k) for k in ("primo_lunedi_con_80", "inizio_periodo", "anni_periodo", "alternativa_quota")}
    out["cancello_assoluto"]["sotto_70"] = c.get("lunedi_sotto_70")
    salva("periodo", out)


@parte
def p_campione():
    """Scarica dall'archivio pubblico i file dei lunedi' per 300 coppie (moneta tenuta, lunedi') a caso e conta i file non in ordine e
    quelli con la prima riga diversa dalle 00:00 (la prova prende la prima riga come valore delle 00:00). Solo 2021-2024."""
    import io
    import urllib.request
    import zipfile
    b = base()
    righe = b["righe"]
    W = (b["W5"][righe] != 0) | (b["WB"][righe] != 0)
    kk, jj = np.nonzero(W)
    rng = np.random.default_rng(1850)
    scelte = rng.choice(len(kk), 300, replace=False)
    d = CACHE / "campione_metrics"
    d.mkdir(exist_ok=True)
    out = {"chiesti": 300, "trovati": 0, "non_in_ordine": 0, "prima_riga_non_00": 0, "esempi": [], "scarto_rel_prima_riga": []}
    for q in scelte:
        k = righe[kk[q]]
        s, dal, al = sc.simbolo_base(b["simboli"][jj[q]], b["rilanci"])
        g = int(b["lunedi"][k])
        assert g <= vault.GIORNO_FINE
        nome = f"{s}-metrics-{sc.data(g)}.zip"
        f = d / nome
        if not f.exists():
            try:
                with urllib.request.urlopen(f"https://data.binance.vision/data/futures/um/daily/metrics/{s}/{nome}", timeout=30) as r:
                    f.write_bytes(r.read())
            except Exception:
                continue
        try:
            with zipfile.ZipFile(f) as z:
                df = pd.read_csv(io.BytesIO(z.read(z.namelist()[0])))
        except Exception:
            continue
        out["trovati"] += 1
        t = pd.to_datetime(df["create_time"], errors="coerce")
        v = pd.to_numeric(df["sum_open_interest_value"], errors="coerce")
        if not t.is_monotonic_increasing:
            out["non_in_ordine"] += 1
        if t.iloc[0].hour * 60 + t.iloc[0].minute != 0:
            out["prima_riga_non_00"] += 1
            v00 = v[(t.dt.hour == 0) & (t.dt.minute == 0)]
            out["esempi"].append([nome, str(t.iloc[0]), float(v.iloc[0] / v00.iloc[0] - 1) if len(v00) else None])
        v00 = v[(t.dt.hour == 0) & (t.dt.minute == 0)]
        if len(v00):
            out["scarto_rel_prima_riga"].append(float(abs(v.iloc[0] / v00.iloc[0] - 1)))
    x = np.array(out.pop("scarto_rel_prima_riga"))
    out["scarto_rel_prima_riga_max_med"] = [float(x.max()), float(np.median(x))] if len(x) else None
    out["esempi"] = out["esempi"][:15]
    salva("campione", out)




@parte
def p_dati2():
    """Come `dati`, ma solo nelle settimane in cui la moneta e' tenuta (F5 o B): zombi, funding stimato, interesse aperto anomalo nella
    finestra del rango; e l'effetto di togliere i valori anomali dell'interesse aperto (zeri e salti oltre x10 dalla mediana dei 7 giorni)."""
    from research.programma6 import ventiquattresima as vq
    b = base()
    righe, lun, t0 = b["righe"], b["lunedi"], b["t0"]
    C, qv, oi = b["close"], b["qv"], b["oi"].copy()
    fs = b["funding_stimato"]
    fs = None if fs is None else (fs.to_numpy() if isinstance(fs, pd.DataFrame) else np.asarray(fs)).astype(float)
    out = {"tipo_funding_stimato": str(type(b["funding_stimato"]))}
    tot = {"zombi_sett": 0, "zombi_peso_B": 0.0, "stimato_giorni": 0, "stimato_peso_B": 0.0, "oi_zero_finestre": 0, "oi_salto_finestre": 0}
    esempi = {"zombi": [], "stimato": [], "oi": []}
    for kk, k in enumerate(righe):
        i = int(lun[k] - t0)
        for j in np.flatnonzero((b["W5"][k] != 0) | (b["WB"][k] != 0)):
            c = C[i: i + 8, j]
            q = qv[i: i + 7, j]
            zz = int(((q == 0) & (np.diff(c) == 0)).sum()) if len(c) == 8 else 0
            if zz:
                tot["zombi_sett"] += 1
                tot["zombi_peso_B"] += abs(b["WB"][k, j])
                esempi["zombi"].append((b["simboli"][j], sc.data(int(lun[k])), zz, float(b["WB"][k, j])))
            if fs is not None:
                st = int(np.nansum(fs[i: i + 7, j]))
                if st:
                    tot["stimato_giorni"] += st
                    tot["stimato_peso_B"] += abs(b["WB"][k, j])
                    esempi["stimato"].append((b["simboli"][j], sc.data(int(lun[k])), st))
            a = oi[i - 6: i + 1, j]
            f = a[np.isfinite(a)]
            if len(f):
                if (f == 0).any():
                    tot["oi_zero_finestre"] += 1
                    esempi["oi"].append((b["simboli"][j], sc.data(int(lun[k])), "zero"))
                m = np.median(f[f > 0]) if (f > 0).any() else np.nan
                if np.isfinite(m) and ((f[f > 0] > 10 * m) | (f[f > 0] < m / 10)).any():
                    tot["oi_salto_finestre"] += 1
                    esempi["oi"].append((b["simboli"][j], sc.data(int(lun[k])), "salto"))
    out["totali"] = tot
    out["esempi"] = {k: v[:12] for k, v in esempi.items()}
    # pulizia dell'interesse aperto: zeri -> mancante; valori oltre x10 o sotto /10 dalla mediana mobile dei 7 giorni -> mancante
    pul = oi.copy()
    pul[pul <= 0] = np.nan
    med = pd.DataFrame(pul).rolling(7, min_periods=3, center=False).median().to_numpy()
    with np.errstate(all="ignore"):
        cattivi = (pul > 10 * med) | (pul < med / 10)
    out["valori_tolti_pulizia"] = int(np.nansum(cattivi) + np.isfinite(oi[oi <= 0]).sum())
    pul[cattivi] = np.nan
    r = folla_con(pul, qv, t0, lun, b["U"])
    ref = conto(b, b["W5"])["netto"]
    sa = conto(b, vq.pesi_banda(b["ct"], b["U"] & (r >= 0.5), b["sig"]))["netto"]
    sb = conto(b, cp.riporta_lati(b["W5"] * (0.5 + r), b["W5"]))["netto"]
    out["con_oi_pulito"] = {"A": misure(sa) | {"contro_F5": confronto(sa, ref)}, "B": misure(sb) | {"contro_F5": confronto(sb, ref)},
                            "corr_rango": float(np.corrcoef(r[righe].ravel(), b["rango"][righe].ravel())[0, 1])}
    salva("dati2", out)


@parte
def p_proxy_chiuso():
    """Il programma del periodo chiuso scarica l'interesse aperto solo per le monete dello sviluppo (2021-2024): le monete nuove del
    2025-2026 prenderebbero il rango neutro. Stima sullo sviluppo: elenco delle monete del 2021-2022 e B nel 2023-2024 con le altre a
    rango neutro, contro B con tutti i dati sulle stesse settimane."""
    from research.programma6 import sesta as se
    b = base()
    lun, U, t0 = b["lunedi"], b["U"], b["t0"]
    fine_lista = sc.giorno(2022, 12, 31)
    lista = set()
    for k, L in enumerate(lun):
        if se.INIZIO <= L and L + 6 <= fine_lista:
            for j in np.flatnonzero(U[k]):
                lista.add(sc.simbolo_base(b["simboli"][j], b["rilanci"])[0])
    oi = b["oi"].copy()
    g23 = sc.giorno(2023, 1, 1)
    fuori = [j for j, s in enumerate(b["simboli"]) if sc.simbolo_base(s, b["rilanci"])[0] not in lista]
    oi[g23 - t0:, fuori] = np.nan
    r = folla_con(oi, b["qv"], t0, lun, U)
    righe = np.array([k for k in b["righe"] if lun[k] >= sc.giorno(2023, 1, 2)])
    ref = conto(b, b["W5"], righe=righe)["netto"]
    vera = conto(b, b["WB"], righe=righe)["netto"]
    WBp = cp.riporta_lati(b["W5"] * (0.5 + r), b["W5"])
    prox = conto(b, WBp, righe=righe)["netto"]
    W5 = np.abs(b["W5"][righe])
    senza = np.zeros_like(W5, dtype=bool)
    senza[:, fuori] = True
    nU = U[righe]
    out = {"monete_in_lista_2021_2022": len(lista), "settimane": len(righe),
           "quota_universo_2023_2024_fuori_lista": float((nU[:, fuori]).sum() / nU.sum()),
           "quota_peso_F5_2023_2024_fuori_lista": float((W5 * senza).sum() / W5.sum()),
           "riferimento": misure(ref), "B_tutti_i_dati": misure(vera) | {"contro_F5": confronto(vera, ref)},
           "B_lista_2021_2022": misure(prox) | {"contro_F5": confronto(prox, ref)},
           "corr_rango_tenute": float(np.corrcoef(r[righe][W5 > 0], b["rango"][righe][W5 > 0])[0, 1])}
    salva("proxy_chiuso", out)


@parte
def p_meccanismo():
    """Da dove viene la differenza di B (informazione, non difetto): rango di folla contro volatilita' delle monete tenute, peso medio
    sulle monete a volatilita' bassa, differenza per lato."""
    b = base()
    righe = b["righe"]
    W5, WB, sig, r = b["W5"][righe], b["WB"][righe], b["sig"][righe], b["rango"][righe]
    t = W5 != 0
    from scipy.stats import spearmanr
    rs = []
    for k in range(len(righe)):
        m = t[k]
        if m.sum() > 5:
            rs.append(spearmanr(r[k, m], sig[k, m]).correlation)
    dref = conto(b, b["W5"])
    dB = conto(b, b["WB"])
    out = {"spearman_rango_folla_volatilita_tenute_media": float(np.nanmean(rs)),
           "volatilita_media_pesata_F5_B": [float((np.abs(W5) * np.nan_to_num(sig)).sum() / np.abs(W5).sum()), float((np.abs(WB) * np.nan_to_num(sig)).sum() / np.abs(WB).sum())],
           "differenza_lato_lungo_somma": float((dB["long"] - dref["long"]).sum()), "differenza_lato_corto_somma": float((dB["short"] - dref["short"]).sum()),
           "differenza_funding_somma": float(-(dB["funding"] - dref["funding"]).sum()), "differenza_lordo_somma": float((dB["lordo"] - dref["lordo"]).sum()),
           "differenza_spese_somma": float(-(dB["spese"] - dref["spese"]).sum())}
    salva("meccanismo", out)


@parte
def p_banale():
    """La versione banale di B: stessa scelta di F5, pesi inclinati verso la volatilita' bassa senza l'interesse aperto
    (inverso della volatilita' alla potenza k; oppure 0,5 + rango della volatilita' bassa al posto del rango di folla)."""
    b = base()
    W5, sig, U = b["W5"], b["sig"], b["U"]
    ref = conto(b, W5)["netto"]
    out = {}
    for k in (1.25, 1.5, 2.0):
        with np.errstate(all="ignore"):
            Wk = np.where(W5 != 0, np.sign(W5) * np.nan_to_num(1 / sig) ** k, 0.0)
        Wk = cp.riporta_lati(Wk, W5)
        s = conto(b, Wk)["netto"]
        out[f"inverso_vol_potenza_{k}"] = misure(s) | {"contro_F5": confronto(s, ref), "contro_B": confronto(s, conto(b, b["WB"])["netto"])}
    rv = np.full(U.shape, 0.5)
    for k_ in range(U.shape[0]):
        idx = np.flatnonzero(U[k_] & np.isfinite(sig[k_]))
        if len(idx) >= 2:
            rr = pd.Series(-sig[k_, idx]).rank().to_numpy()
            rv[k_, idx] = (rr - 1) / (len(idx) - 1)
    s = conto(b, cp.riporta_lati(W5 * (0.5 + rv), W5))["netto"]
    sB = conto(b, b["WB"])["netto"]
    out["rango_vol_bassa"] = misure(s) | {"contro_F5": confronto(s, ref), "contro_B": confronto(s, sB),
                                          "corr_con_B": float(np.corrcoef(s, sB)[0, 1])}
    salva("banale", out)


@parte
def p_rischio():
    """Liquidazione: perdita peggiore dentro la settimana con quantita' ferme, sulle chiusure giornaliere e nel caso peggiore del giorno
    (lunghe al minimo, corte al massimo dello stesso giorno), a m=1 e m=1,5. Entrata alla chiusura della domenica (= apertura del lunedi')."""
    b = base()
    pan = vault.pannello_sviluppo()
    C, Hh, Ll = pan["close"], pan.get("high"), pan.get("low")
    out = {"alto_basso_nel_pannello": Hh is not None and Ll is not None}
    for v, W in (("riferimento", b["W5"]), ("A", b["WA"]), ("B", b["WB"])):
        peg_c, peg_hl, quando = 0.0, 0.0, None
        for k in b["righe"]:
            i = int(b["lunedi"][k] - b["t0"])
            j = np.flatnonzero(W[k] != 0)
            p0 = C[i - 1, j]
            for dd in range(7):
                rc = np.nan_to_num(C[i + dd, j] / p0 - 1)
                peg_c = min(peg_c, float((W[k, j] * rc).sum()))
                if Hh is not None:
                    worst = np.where(W[k, j] > 0, Ll[i + dd, j], Hh[i + dd, j])
                    x = float((W[k, j] * np.nan_to_num(worst / p0 - 1)).sum())
                    if x < peg_hl:
                        peg_hl, quando = x, sc.data(int(b["lunedi"][k]) + dd)
        out[v] = {"peggiore_chiusure_m1": peg_c, "peggiore_caso_giorno_m1": peg_hl, "giorno": quando,
                  "peggiore_caso_giorno_m1_5": 1.5 * peg_hl}
    salva("rischio", out)


@parte
def p_chiuso():
    """Il programma del periodo chiuso (`centottantacinquesima_chiuso.py`, 50a59b0): (1) senza l'apertura si ferma prima di leggere;
    (2) prova a secco di `calcola` sul pannello di sviluppo (apertura finta in memoria, cartella dei zip vuota, primo lunedi' 6 dicembre
    2021 al posto del 1° gennaio 2025, uscite e registro dirottati): deve rifare le serie dello sviluppo."""
    import shutil
    import types
    from research.programma7 import centottantacinquesima_chiuso as ch
    from research.src import prove
    out = {}
    d = CACHE / "chiuso_secco"
    if d.exists():
        shutil.rmtree(d)
    d.mkdir()
    ch.RIS = d / "ris"
    ch.CHIUSO = d / "zip_vuota"
    try:
        ch.calcola()
        out["senza_apertura"] = "NON si e' fermato"
    except vault.PeriodoChiuso as e:
        out["senza_apertura"] = f"fermato: {e}"
    out["file_scritti_senza_apertura"] = sorted(p.name for p in d.rglob("*"))
    righe_reg = []
    prove.registra = lambda *a, **k: righe_reg.append((a[1], a[6] if len(a) > 6 else None))
    ch.RIS.mkdir(parents=True)
    shutil.copy(RIS185 / "esame.json", ch.RIS / "esame.json")
    ore_orig = vault.ore_sviluppo
    vault.pannello_aperto = lambda p: vault.pannello_sviluppo()
    vault.aperture = lambda: {"185": {"aperto": "a secco", "motivo": "revisione"}}
    vault.ore_aperte = lambda p, s: ore_orig(s)

    class Pd(types.ModuleType):
        def __getattr__(self, k):
            return getattr(pd, k)

        @staticmethod
        def Timestamp(x, *a, **k):
            return pd.Timestamp("2021-12-06" if str(x) == "2025-01-01" else x, *a, **k)
    ch.pd = Pd("pd_secco")
    rc = ch.calcola()
    out["codice_uscita_secco"] = rc
    out["registro_spento"] = righe_reg
    for v in ("riferimento", "A", "B"):
        a = pd.read_csv(ch.RIS / f"vault_settimane_{v}.csv.gz", index_col=0)["netto"]
        c = salvata(v)
        out[v] = {"lunedi_uguali": bool(a.index.equals(c.index)), "diff_max": float((a - c).abs().max()) if a.index.equals(c.index) else None,
                  "settimane": len(a)}
    e = json.loads((ch.RIS / "vault_esame.json").read_text())
    out["criterio_B_secco"] = e["B"]["criterio_chiuso"]
    out["quota_senza_dato_secco"] = e["quota_universo_senza_dato_oi"]
    salva("chiuso", out)


if __name__ == "__main__":
    for p in A.parte.split(","):
        log("parte", p)
        PARTI[p]()
