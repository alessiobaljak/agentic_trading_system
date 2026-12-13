#!/usr/bin/env python3
"""Audit della prova 211, variante A da sola (13 dicembre 2026): il carry a pronti su BTCUSDT ed ETHUSDT (comprato a pronti, venduto il
perpetuo, sempre in posizione, capitale 1,5 volte il nozionale).

Uso (dalla radice del repo):  python3 -I audits/repro/prova211_2026-12-13.py <parte> [<parte> ...]
Parti: rifai dati margine conto esame sensi misure minimi correl tasso_base
Scrive SOLO audits/repro/prova211_2026-12-13_esito_<parte>.json. Non chiama il main della prova (riscrive risultati e registro delle
varianti: voce 11 del catalogo). Solo periodo di sviluppo: pannello da research.src.vault (tagliato al 31 dicembre 2024); i prezzi a
pronti si leggono con il caricatore della prova 97 e si tagliano al 31 dicembre 2024 subito dopo la lettura. Le settimane sono i lunedi'
dal 4 gennaio 2021 al 23 dicembre 2024 (costruite qui, senza leggere la serie di F5); le miscele dell'esame dai file salvati della 211.
Nulla del 2025 o dopo si stampa o si usa.

Parti:
  rifai    la serie A ricalcolata con `duecentoundicesima.carry` e con un calcolo indipendente (`carry2`), contro il file salvato.
  dati     buchi, giorni fermi, salti di apertura, funding stimato o mancante, orari dei regolamenti (BTC, ETH); pronti: lunedi' mancanti,
           continuita', distanza fra pronti e perpetuo.
  margine  rialzo peggiore nella settimana (massimo del giorno del prezzo scambiato) contro la liquidazione con margine 0,5 del nozionale;
           giorno della liquidazione senza ritocchi; giorni in cui la gamba dei future perde oltre il 5% (limite del bot).
  conto    simulazione giorno per giorno con le quantita' vere: (a) ritocco ogni lunedi' come la serie della prova, con le spese;
           (b) ritocco solo quando il margine esce da 45%-60%; (c) mai. Liquidazione con il massimo del giorno.
  esame    l'esame in vigore rifatto (asticella.esame) sulla serie salvata e sulle serie di `conto`; t robusto con 4, 13, 26 e 52 settimane;
           la famiglia della candidata dentro V (voce 50).
  sensi    capitale/nozionale, costo a pronti, peso del Bitcoin a +-10% e +-20%.
  misure   discesa e durata, Sortino, concentrazione (5 settimane, 3 mesi), anni, climi, quota dal tasso di base del funding.
  minimi   a 1.000 USDT con i filtri veri del perpetuo (bot/portafoglio/filtri_conto_vero.json): quantita', pesi, ritocchi sotto il passo.
  correl   la correlazione con il Bitcoin divisa fra funding e base.
  tasso_base  i regolamenti esattamente allo 0,01% portati a zero (come l'audit della 161).
"""
from __future__ import annotations

import json
import math
import sys
from pathlib import Path

RADICE = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RADICE))

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

from research.programma6 import asticella as ast, terza as te, seconda as sc  # noqa: E402
from research.programma7 import trentacinquesima as t35  # noqa: E402
from research.programma7 import duecentoundicesima as d211  # noqa: E402
from research.programma7.duecentocinquesima import misure  # noqa: E402
from research.src import vault  # noqa: E402

QUI = Path(__file__).resolve().parent
RIS = RADICE / "research" / "programma7" / "risultati_duecentoundicesima"
MONETE = ["BTCUSDT", "ETHUSDT"]
PRIMO, ULTIMO = 18631, vault.GIORNO_FINE - 6          # 4 gennaio 2021; ultimo lunedi' con la settimana nel 2024 (23 dicembre)
LUN = pd.Index(np.arange(PRIMO, ULTIMO + 1, 7))
FINE = int(LUN[-1]) + 7                              # apertura del lunedi' 30 dicembre 2024: uscita dell'ultima settimana
MMR = 0.005                                           # mantenimento ipotizzato (0,4% BTC, 0,5% ETH al primo scaglione: da verificare)
BASE_8H = 0.0001                                      # tasso di base di Binance ogni 8 ore


def log(*a):
    print(*a, flush=True)


def salva(parte: str, out: dict) -> None:
    f = QUI / f"prova211_2026-12-13_esito_{parte}.json"
    f.write_text(json.dumps(out, indent=1, ensure_ascii=False, default=lambda o: o.item() if hasattr(o, "item") else str(o)))
    log(f"-> {f.relative_to(RADICE)}")


_P = {}


def pan():
    if not _P:
        p = vault.pannello_sviluppo()
        t0, T = int(p["t0"]), p["close"].shape[0]
        cols = [list(p["simboli"]).index(s) for s in MONETE]
        _P.update(p=p, t0=t0, T=T, cols=cols, O=p["open"][:, cols], H=p["high"][:, cols], L=p["low"][:, cols], C=p["close"][:, cols],
                  F=p["funding"][:, cols], FS=p["funding_stimato"][:, cols], V=p["quote_volume"][:, cols],
                  Op=t35.tabella_pronti([t35.pronti(s) for s in MONETE], t0, T))
        assert t0 + T - 1 == vault.GIORNO_FINE
    return _P


def carry2(lun, cap=1.5, costo_pronti=t35.COSTO_PRONTI, peso_btc=0.5, funding=None) -> pd.DataFrame:
    """Calcolo indipendente della serie A (sempre dentro): per unita' di nozionale, pesi (peso_btc, 1 - peso_btc)."""
    P = pan()
    O, Op, t0 = P["O"], P["Op"], P["t0"]
    F = np.nan_to_num(P["F"] if funding is None else funding)
    w = np.array([peso_btc, 1 - peso_btc])
    giro = float((w * (sc.costi_moneta(MONETE) + costo_pronti)).sum())
    righe = []
    for k, d in enumerate(lun):
        i = int(d) - t0
        rs, rp = Op[i + 7] / Op[i] - 1, O[i + 7] / O[i] - 1
        fund = float(sum((w * F[i + j] * O[i + j] / O[i]).sum() for j in range(7)))
        base = float((w * (rs - rp)).sum())
        spese = giro * ((k == 0) + (k == len(lun) - 1))
        righe.append((base + fund - spese, fund, base, spese))
    return pd.DataFrame(righe, index=lun, columns=["netto", "funding", "base", "spese"]) / cap


# ------------------------------------------------------------------------------------------------------------------------------
def rifai() -> dict:
    P = pan()
    salvata = pd.read_csv(RIS / "settimane_A.csv.gz", index_col=0)["netto"]
    a = d211.carry(P["p"], LUN, False)
    b = carry2(LUN)
    ris = json.loads((RIS / "risultati.json").read_text())
    m = misure(a["netto"])
    out = {"settimane": len(LUN), "primo": int(LUN[0]), "ultimo": int(LUN[-1]), "indice_uguale": bool((salvata.index == LUN).all()),
           "diff_codice_vs_file": float((a["netto"].to_numpy() - salvata.to_numpy()).__abs__().max()),
           "diff_indipendente_vs_file": float((b["netto"].to_numpy() - salvata.to_numpy()).__abs__().max()),
           "misure_rifatte": {k: m[k] for k in ("annuo_composto", "sharpe_52", "discesa_max")},
           "misure_file": {k: ris["misure"]["A"][k] for k in ("annuo_composto", "sharpe_52", "discesa_max")},
           "costo_giro": float(0.5 * (sc.costi_moneta(MONETE) + t35.COSTO_PRONTI).sum()), "capitale": t35.CAPITALE}
    log(f"rifai: diff codice {out['diff_codice_vs_file']:.2e}, indipendente {out['diff_indipendente_vs_file']:.2e}, "
        f"annuo {m['annuo_composto']:+.4f} Sharpe {m['sharpe_52']:.3f}")
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def dati() -> dict:
    from research.programma6 import buchi_archivio as ba
    P = pan()
    t0 = P["t0"]
    a, b = PRIMO - t0, FINE - t0                            # giorni usati: 4 gennaio 2021 .. 30 dicembre 2024 (apertura)
    out = {"giorni": {"da": PRIMO, "a": FINE}}
    for j, s in enumerate(MONETE):
        O, C, H, L, V = (P[k][a:b + 1, j] for k in ("O", "C", "H", "L", "V"))
        F, FS = P["F"][a:b, j], P["FS"][a:b, j]
        salti = np.abs(O[1:] / C[:-1] - 1)
        manc = [g for g in ba.giorni_mancanti(s, PRIMO) if g <= FINE]
        arch, nuovi, _, _ = sc._regolamenti(s, True)
        reg = pd.concat([arch, nuovi], ignore_index=True) if len(nuovi) else arch
        ts = reg["ts"].to_numpy(np.int64)
        tenuta = (ts // 60_000 - 1) // 1440
        dentro = (tenuta >= PRIMO) & (tenuta < FINE)
        ore = pd.Series((ts[dentro] // 60_000) % 1440 / 60).round(3).value_counts().to_dict()
        per_giorno = pd.Series(tenuta[dentro]).value_counts()
        giorni_attesi = np.arange(PRIMO, FINE)
        conta = per_giorno.reindex(giorni_attesi, fill_value=0)
        fg = sc.funding_giorni(s).reindex(giorni_attesi)
        out[s] = {"giorni_mancanti_archivio": manc, "candele_non_finite": int((~np.isfinite(C)).sum() + (~np.isfinite(O)).sum()),
                  "volume_zero": int((np.nan_to_num(V) == 0).sum()), "salti_apertura_oltre_2%": int((salti > 0.02).sum()),
                  "salto_max": float(np.nanmax(salti)), "alto_sotto_basso": int((H < L).sum()),
                  "funding_nan": int((~np.isfinite(F)).sum()), "funding_stimato": int(np.nan_to_num(FS).astype(bool).sum()),
                  "funding_pannello_vs_regolamenti_max": float(np.nanmax(np.abs(np.nan_to_num(F) - fg.fillna(0).to_numpy()))),
                  "ore_dei_regolamenti": {str(k): int(v) for k, v in ore.items()},
                  "giorni_con_regolamenti_diversi_da_3": {int(g): int(n) for g, n in conta[conta != 3].items()},
                  "funding_8h_min": float(reg["tasso"].to_numpy()[dentro].min()), "funding_8h_max": float(reg["tasso"].to_numpy()[dentro].max())}
    # pronti: file letto e tagliato al 2024 subito
    for j, s in enumerate(MONETE):
        d = pd.read_csv(t35.DATI / f"{t35.pronti(s)}.csv.gz")
        d = d[d["giorno"] <= vault.GIORNO_FINE]
        d = d[d["giorno"] >= PRIMO]
        g = d["giorno"].to_numpy()
        tutti = np.arange(PRIMO, FINE + 1)
        mancano = sorted(set(tutti) - set(g.tolist()))
        dd = d.set_index("giorno").sort_index()
        cont = (dd["open"].iloc[1:].to_numpy() / dd["close"].iloc[:-1].to_numpy() - 1)
        Op = P["Op"][PRIMO - t0:FINE + 1 - t0, j]
        Ope = P["O"][PRIMO - t0:FINE + 1 - t0, j]
        dist = Op / Ope - 1
        lun_ok = np.isfinite(P["Op"][(LUN - t0).to_numpy(), j]).all() and np.isfinite(P["Op"][(LUN + 7 - t0).to_numpy(), j]).all()
        out[f"pronti_{s}"] = {"righe": int(len(d)), "duplicati": int(d["giorno"].duplicated().sum()), "giorni_mancanti": mancano[:20],
                              "n_mancanti": len(mancano), "ordine": bool((np.diff(g) > 0).all()),
                              "apertura_vs_chiusura_prima_oltre_0,5%": int((np.abs(cont) > 0.005).sum()),
                              "continuita_max": float(np.nanmax(np.abs(cont))), "lunedi_tutti_presenti": bool(lun_ok),
                              "pronti_su_perpetuo_mediana_abs": float(np.nanmedian(np.abs(dist))),
                              "pronti_su_perpetuo_max_abs": float(np.nanmax(np.abs(dist))),
                              "pronti_su_perpetuo_oltre_0,5%": int((np.abs(dist) > 0.005).sum())}
    log("dati:", {s: {k: out[s][k] for k in ("giorni_mancanti_archivio", "funding_stimato", "funding_nan", "volume_zero")} for s in MONETE})
    log("pronti:", {s: {k: out[f"pronti_{s}"][k] for k in ("n_mancanti", "duplicati", "lunedi_tutti_presenti", "pronti_su_perpetuo_max_abs")}
                    for s in MONETE})
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def soglia_liquidazione(margine: float = 0.5, mmr: float = MMR) -> float:
    """Rialzo (uguale sulle due monete) che porta il margine del conto dei future al mantenimento: m - r = mmr (1 + r)."""
    return (margine - mmr) / (1 + mmr)


def margine() -> dict:
    P = pan()
    t0, O, H, C = P["t0"], P["O"], P["H"], P["C"]
    w = np.array([0.5, 0.5])
    righe = []
    for d in LUN:
        i = int(d) - t0
        su = H[i:i + 7] / O[i] - 1                                     # per giorno e moneta, dal lunedi' all'apertura
        righe.append((int(d), float(su[:, 0].max()), float(su[:, 1].max()), float((su * w).sum(axis=1).max()), float((su.max(axis=0) * w).sum())))
    df = pd.DataFrame(righe, columns=["lunedi", "btc", "eth", "insieme_stesso_giorno", "insieme_massimi"]).set_index("lunedi")
    soglie = {f"margine_{m}": soglia_liquidazione(m) for m in (0.5, 0.4, 0.3, 0.2)}
    peggiori = df.sort_values("insieme_massimi", ascending=False).head(5)
    # senza nessun ritocco dal 4 gennaio 2021: perdita del perpetuo cumulata contro margine 0,5
    i0 = PRIMO - t0
    cum = ((H[i0:] / O[i0] - 1) * w).sum(axis=1)
    sopra = np.flatnonzero(cum > soglie["margine_0.5"])
    # limite del bot: perdita del giorno della sola gamba dei future (chiusura su chiusura) oltre il 5% del capitale o del conto dei future
    r = (C[i0:] / np.vstack([O[i0][None, :], C[i0:-1]]) - 1)
    rr = (r * w).sum(axis=1)
    noz = 1 / 1.5
    out = {"soglie_liquidazione_rialzo": soglie, "mmr_ipotizzato": MMR,
           "rialzo_peggiore_settimana": {"btc": float(df["btc"].max()), "eth": float(df["eth"].max()),
                                         "insieme_stesso_giorno": float(df["insieme_stesso_giorno"].max()),
                                         "insieme_massimi": float(df["insieme_massimi"].max())},
           "settimane_peggiori": {str(sc.data(int(k))): {c: round(float(v), 4) for c, v in r_.items()} for k, r_ in peggiori.iterrows()},
           "settimane_oltre": {f"{x:.0%}": int((df["insieme_massimi"] > x).sum()) for x in (0.10, 0.20, 0.30, 0.40)},
           "senza_ritocchi_prima_liquidazione": sc.data(int(sopra[0]) + PRIMO) if len(sopra) else None,
           "giorni_perdita_futures_oltre_5%_del_capitale": int((rr * noz > 0.05).sum()),
           "giorni_perdita_futures_oltre_5%_del_conto_futures": int((rr * noz / (0.5 * noz) > 0.05).sum()),
           "giorni": int(len(rr))}
    log(f"margine: rialzo peggiore nella settimana {out['rialzo_peggiore_settimana']}, soglia (margine 0,5) {soglie['margine_0.5']:.3f}; "
        f"senza ritocchi liquidato il {out['senza_ritocchi_prima_liquidazione']}")
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def simula(regola: str, cap: float = 1.5, cp: float = t35.COSTO_PRONTI, cf: float = 0.0006, banda=(0.45, 0.60), mmr: float = MMR,
           spese_ritocco: bool = True) -> dict:
    """Conto giorno per giorno dal lunedi' 4 gennaio 2021 all'apertura del 30 dicembre 2024. Quantita' uguali a pronti e sul perpetuo
    per moneta (copertura esatta), conto dei future a margine unico per le due monete. ``regola``: 'lunedi' (ritocco ogni lunedi' a
    nozionale = patrimonio / cap, meta' per moneta, margine = nozionale (cap - 1)), 'banda' (ritocco solo se margine / nozionale esce
    da ``banda``), 'mai'. Funding sul valore del perpetuo all'apertura del giorno (come la prova). Liquidazione: margine meno la
    perdita ai massimi del giorno (le due monete insieme) sotto il mantenimento."""
    P = pan()
    t0, O, H, Op, F = P["t0"], P["O"], P["H"], P["Op"], np.nan_to_num(P["F"])
    w = np.array([0.5, 0.5])
    i0, i1 = PRIMO - t0, FINE - t0
    V = 1.0
    n = V / cap
    q = w * n / Op[i0]                                     # quantita' (pronti = perpetuo)
    E = n * (cap - 1)                                      # margine nel conto dei future
    spese = float((w * n * (cp + cf)).sum())
    V -= spese
    E -= spese                                             # le spese escono dal conto (semplificazione: tutte dal margine)
    valori, ritocchi, giro_pronti, giro_perp, liquidazioni, min_rapporto = {}, 0, 0.0, 0.0, [], 9.0
    passi_btc = []
    for i in range(i0, i1):
        fund = float((q * F[i] * O[i]).sum())
        worst = E + fund - float((q * (H[i] - O[i])).sum())
        if worst <= mmr * float((q * H[i]).sum()):
            liquidazioni.append(sc.data(i + t0))
            if regola == "mai":
                break
        E += fund - float((q * (O[i + 1] - O[i])).sum())
        noz = float((q * O[i + 1]).sum())
        min_rapporto = min(min_rapporto, E / noz)
        V = float((q * Op[i + 1]).sum()) + E
        giorno = i + 1 + t0
        fa = (regola == "lunedi" and (giorno - PRIMO) % 7 == 0) or (regola == "banda" and not (banda[0] <= E / noz <= banda[1]))
        if fa and i + 1 < i1:
            n2 = V / cap
            q2 = w * n2 / Op[i + 1]
            dp = float((np.abs(q2 - q) * Op[i + 1]).sum())
            df_ = float((np.abs(q2 - q) * O[i + 1]).sum())
            passi_btc.append(abs(q2[0] - q[0]) * Op[i + 1][0] / V)          # ritocco del Bitcoin in USDT per 1 USDT di patrimonio
            c = (dp * cp + df_ * cf) if spese_ritocco else 0.0
            V -= c
            n2 = V / cap
            q = w * n2 / Op[i + 1]
            E = n2 * (cap - 1)
            ritocchi += 1
            giro_pronti += dp
            giro_perp += df_
            spese += c
        if (giorno - PRIMO) % 7 == 0:
            if i + 1 == i1:                                # uscita: le spese di chiusura delle due gambe
                c = float((q * (Op[i1] * cp + O[i1] * cf)).sum())
                V -= c
                spese += c
            valori[giorno] = V
    eq = pd.Series(valori)
    eq = pd.concat([pd.Series({PRIMO: 1.0}), eq])
    sett = (eq / eq.shift(1) - 1).dropna()
    sett.index = sett.index - 7
    return {"settimane": sett, "ritocchi": ritocchi, "liquidazioni": liquidazioni, "min_margine_su_nozionale": min_rapporto,
            "spese_totali_su_capitale_iniziale": spese, "giro_pronti": giro_pronti, "giro_perp": giro_perp,
            "ritocco_btc_mediano_per_usdt": float(np.median(passi_btc)) if passi_btc else None, "passi_btc": passi_btc}


def riassunto(x: pd.Series) -> dict:
    m = misure(x)
    return {k: m[k] for k in ("annuo_composto", "sharpe_52", "discesa_max", "per_anno_composto")}


_SIM = {}


def conto() -> dict:
    salvata = pd.read_csv(RIS / "settimane_A.csv.gz", index_col=0)["netto"]
    out = {"prova_salvata": riassunto(salvata)}
    for nome, kw in (("lunedi_senza_spese_ritocco", dict(regola="lunedi", spese_ritocco=False)), ("lunedi", dict(regola="lunedi")),
                     ("banda_45_60", dict(regola="banda")), ("banda_40_60", dict(regola="banda", banda=(0.40, 0.60))),
                     ("mai", dict(regola="mai"))):
        r = simula(**kw)
        s = r["settimane"]
        _SIM[nome] = s
        o = {k: v for k, v in r.items() if k not in ("settimane", "passi_btc")}
        if len(s) == len(salvata):
            o["misure"] = riassunto(s)
            o["corr_con_salvata"] = float(np.corrcoef(s.to_numpy(), salvata.to_numpy())[0, 1])
            o["diff_media_annua_con_salvata"] = float((s.to_numpy() - salvata.to_numpy()).mean() * 52)
        else:
            o["settimane_simulate"] = len(s)
        o["giro_l_anno_pronti_su_capitale"] = r["giro_pronti"] / (len(LUN) / 52)
        out[nome] = o
        log(nome, {k: (round(v, 4) if isinstance(v, float) else v) for k, v in o.items() if k in ("ritocchi", "min_margine_su_nozionale")},
            "liquidazioni", len(r["liquidazioni"]), r["liquidazioni"][:3], (o.get("misure") or {}).get("annuo_composto"))
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def esame() -> dict:
    salvata = pd.read_csv(RIS / "settimane_A.csv.gz", index_col=0)["netto"]
    nuove = {"211 A": salvata, "211 B": pd.read_csv(RIS / "settimane_B.csv.gz", index_col=0)["netto"],
             "211 miscela A": pd.read_csv(RIS / "settimane_miscela_A.csv.gz", index_col=0)["netto"],
             "211 miscela B": pd.read_csv(RIS / "settimane_miscela_B.csv.gz", index_col=0)["netto"]}
    if not _SIM:
        for nome, kw in (("lunedi", dict(regola="lunedi")), ("banda_45_60", dict(regola="banda"))):
            _SIM[nome] = simula(**kw)["settimane"]
    serie_m, soli = ast.mazzo(None)
    serie_m = {k: s[s.index <= ULTIMO] for k, s in serie_m.items()}
    cand = {}
    for k, s in nuove.items():
        m = misure(s)
        cand[k] = {**te.numeri_settimana(s), "annuo": m["annuo_composto"], "per_anno": m["per_anno_composto"]}
    ex = ast.esame(nuove, cand, base=(serie_m, soli))
    gr = ex["gruppi"]
    fam = next(g for g in gr if "211 A" in g["membri"])
    sr_v = ex["in_vigore"]["v"]
    N = ex["in_vigore"]["famiglie"]
    out = {"N": N, "in_v": len(sr_v), "famiglia_211A": fam["membri"], "famiglia_sharpe": fam["sharpe"],
           "famiglia_t": fam["sharpe"] * math.sqrt(fam["settimane"] / 52), "candidate": {}}
    salvato = json.loads((RIS / "esame.json").read_text())["candidate"]["211 A"]["in_vigore"]
    out["confronto_con_file"] = {"probabilita_file": salvato["probabilita"], "probabilita_rifatta": ex["candidate"]["211 A"]["in_vigore"]["probabilita"],
                                 "t_file": salvato["t"], "t_rifatto": ex["candidate"]["211 A"]["in_vigore"]["t"]}
    serie_prova = {"211 A (salvata)": salvata, "conto ritocco ogni lunedi con spese": _SIM["lunedi"], "conto banda 45-60%": _SIM["banda_45_60"]}
    for nome, x in serie_prova.items():
        x = x[x.index <= ULTIMO]
        nm = te.numeri_settimana(x)
        sh, w, a_, c_ = nm["sharpe"], nm["settimane"], nm["asimmetria"], nm["curtosi"]
        righe = {"sharpe": sh, "annuo_composto": misure(x)["annuo_composto"], "per_anno": ast.per_anno_composto(x),
                 "autocorrelazione_1": float(x.autocorr(1)), "autocorrelazione_4": float(x.autocorr(4))}
        for rit in (4, 13, 26, 52):
            r = ast.rapporto_robusto(x, rit)
            we = max(3, int(round(w * r)))
            p = te.sharpe_corretto(sh, we, a_, c_, sr_v, 52, n_prove=N)
            p_fam = te.sharpe_corretto(sh, we, a_, c_, list(sr_v) + [fam["sharpe"]], 52, n_prove=N)
            righe[f"ritardi_{rit}"] = {"t": sh * math.sqrt(w * r / 52), "settimane_efficaci": we, "probabilita": p,
                                       "probabilita_famiglia_in_v": p_fam}
        out["candidate"][nome] = righe
        log(nome, f"Sharpe {sh:.2f}", {k: (round(v['t'], 2), round(v['probabilita'], 3)) for k, v in righe.items() if k.startswith("rit")})
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def sensi() -> dict:
    base = carry2(LUN)["netto"]
    out = {"base": riassunto(base)}
    for f in (0.8, 0.9, 1.1, 1.2):
        out[f"capitale_{f}"] = {**riassunto(carry2(LUN, cap=1.5 * f)["netto"]), "soglia_liquidazione_rialzo": soglia_liquidazione(1.5 * f - 1)}
        out[f"costo_pronti_{f}"] = riassunto(carry2(LUN, costo_pronti=t35.COSTO_PRONTI * f)["netto"])
        out[f"peso_btc_{f}"] = riassunto(carry2(LUN, peso_btc=0.5 * f)["netto"])
    for nome, kw in (("solo_btc", dict(peso_btc=1.0)), ("solo_eth", dict(peso_btc=0.0))):
        out[nome] = riassunto(carry2(LUN, **kw)["netto"])
    if not _SIM:
        pass
    # conto giorno per giorno con ritocco ogni lunedi', capitale +-10/20%
    for f in (0.8, 0.9, 1.1, 1.2):
        r = simula("lunedi", cap=1.5 * f)
        out[f"conto_lunedi_capitale_{f}"] = {"liquidazioni": r["liquidazioni"][:5], "n_liquidazioni": len(r["liquidazioni"]),
                                             **(riassunto(r["settimane"]) if len(r["settimane"]) == len(LUN) else {})}
    log("sensi:", {k: (round(v.get("annuo_composto", float("nan")), 4), round(v.get("sharpe_52", float("nan")), 2), v.get("n_liquidazioni"))
                   for k, v in out.items()})
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def misure_() -> dict:
    P = pan()
    x = pd.read_csv(RIS / "settimane_A.csv.gz", index_col=0)["netto"]
    parti = carry2(LUN)
    eq = (1 + x).cumprod()
    picco = eq.cummax()
    sotto = eq < picco
    durata, cur = 0, 0
    for v in sotto:
        cur = cur + 1 if v else 0
        durata = max(durata, cur)
    neg = x[x < 0]
    sortino = float(x.mean() / math.sqrt((np.minimum(x, 0) ** 2).mean()) * math.sqrt(52))
    date = pd.to_datetime(x.index.to_numpy() * 86400, unit="s")
    mesi = x.groupby(date.to_period("M")).sum()
    tot = float(x.sum())
    c = P["C"][:, 0]
    t0 = P["t0"]
    clima = pd.Series([c[d - 1 - t0] / c[d - 92 - t0] - 1 for d in x.index], index=x.index)
    cl = np.where(clima > 0.20, "rialzo", np.where(clima < -0.20, "ribasso", "laterale"))
    f8 = parti["funding"] * 1.5                       # funding per nozionale e settimana
    quota_base = BASE_8H * 21 / f8.mean()            # 21 regolamenti la settimana al tasso di base
    out = {"settimane": len(x), "settimane_negative": int((x < 0).sum()), "discesa_max": float((eq / picco - 1).min()),
           "durata_discesa_settimane": durata, "sortino_52": sortino, "esposizione": "100% delle settimane (sempre dentro)",
           "quota_5_settimane_migliori": float(x.nlargest(5).sum() / tot), "quota_3_mesi_migliori": float(mesi.nlargest(3).sum() / tot),
           "3_mesi_migliori": {str(k): float(v) for k, v in mesi.nlargest(3).items()},
           "quota_2021": float(x[date.year == 2021].sum() / tot),
           "annuo_senza_2021": float((1 + x[date.year > 2021]).prod() ** (52 / int((date.year > 2021).sum())) - 1),
           "clima_definizione": "Bitcoin, chiusura della domenica prima su quella di 13 settimane prima: oltre +20% rialzo, sotto -20% ribasso",
           "per_clima": {k: {"settimane": int((cl == k).sum()), "media_annua": float(x[cl == k].mean() * 52)} for k in ("rialzo", "laterale", "ribasso")},
           "funding_per_nozionale_l_anno": float(f8.mean() * 52), "tasso_base_per_nozionale_l_anno": BASE_8H * 3 * 364,
           "quota_del_tasso_base_nel_funding": float(quota_base),
           "per_anno_funding_su_nozionale": {int(a): float(f8[date.year == a].sum()) for a in sorted(set(date.year))},
           "settimane_con_funding_sotto_base": int((f8 < BASE_8H * 21).sum()), "settimane_con_funding_negativo": int((f8 < 0).sum()),
           "spese_medie_settimana_su_capitale": float(parti["spese"].mean()), "netto_medio_settimana": float(x.mean())}
    log("misure:", {k: (round(v, 4) if isinstance(v, float) else v) for k, v in out.items() if k in
                    ("discesa_max", "durata_discesa_settimane", "sortino_52", "quota_5_settimane_migliori", "quota_3_mesi_migliori",
                     "quota_2021", "annuo_senza_2021", "quota_del_tasso_base_nel_funding")})
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def minimi() -> dict:
    P = pan()
    t0, O = P["t0"], P["O"]
    filtri = json.loads((RADICE / "bot" / "portafoglio" / "filtri_conto_vero.json").read_text())["filtri"]
    cap = 1000.0
    noz_moneta = cap / 1.5 / 2
    out = {"capitale": cap, "nozionale_per_moneta": noz_moneta, "filtri": {s: filtri[s] for s in MONETE}}
    for j, s in enumerate(MONETE):
        passo, vmin = filtri[s]["passo"], filtri[s]["valore_minimo"]
        prezzi = O[(LUN - t0).to_numpy(), j]
        q = np.round(noz_moneta / prezzi / passo) * passo
        quota = q * prezzi / noz_moneta
        valore_passo = passo * prezzi
        out[s] = {"quota_del_voluto_min": float(quota.min()), "quota_del_voluto_max": float(quota.max()),
                  "settimane_con_scarto_oltre_10%": int((np.abs(quota - 1) > 0.10).sum()),
                  "valore_di_un_passo_max_usdt": float(valore_passo.max()), "sotto_valore_minimo": int((q * prezzi < vmin).sum())}
    r = simula("lunedi")
    pb = np.array(r["passi_btc"]) * cap                    # ritocco settimanale del Bitcoin in USDT a 1.000 USDT
    prezzi_btc = O[(LUN[1:] - t0).to_numpy(), 0][:len(pb)]
    out["ritocchi_lunedi_btc"] = {"mediana_usdt": float(np.median(pb)), "sotto_mezzo_passo": int((pb < 0.5 * 0.001 * prezzi_btc).sum()),
                                  "sotto_valore_minimo_50": int((pb < 50).sum()), "ritocchi": int(len(pb))}
    log("minimi:", {s: {k: out[s][k] for k in ("quota_del_voluto_min", "quota_del_voluto_max", "settimane_con_scarto_oltre_10%")} for s in MONETE},
        out["ritocchi_lunedi_btc"])
    return out


# ------------------------------------------------------------------------------------------------------------------------------
def correl() -> dict:
    P = pan()
    t0, c = P["t0"], P["C"][:, 0]
    parti = carry2(LUN)
    mov = pd.Series([c[d + 6 - t0] / c[d - 1 - t0] - 1 for d in LUN], index=LUN)
    eth = P["C"][:, 1]
    mov_eth = pd.Series([eth[d + 6 - t0] / eth[d - 1 - t0] - 1 for d in LUN], index=LUN)
    out = {k: float(np.corrcoef(parti[k], mov)[0, 1]) for k in ("netto", "funding", "base")}
    out["netto_con_eth"] = float(np.corrcoef(parti["netto"], mov_eth)[0, 1])
    out["varianza_quota_funding"] = float(parti["funding"].var() / parti["netto"].var())
    out["corr_netto_con_bitcoin_settimana_prima"] = float(np.corrcoef(parti["netto"].to_numpy()[1:], mov.to_numpy()[:-1])[0, 1])
    log("correl:", {k: round(v, 3) for k, v in out.items()})
    return out


def tasso_base() -> dict:
    """Come l'audit della 161 (voce 43): i regolamenti esattamente allo 0,01% ogni 8 ore portati a zero (la parte d'interesse fissata da
    Binance), gli altri uguali; e la quota del funding incassato che viene da quei regolamenti."""
    P = pan()
    t0, T = P["t0"], P["T"]
    F2 = np.array(P["F"], dtype=float, copy=True)
    quota = {}
    for j, s in enumerate(MONETE):
        arch, nuovi, _, _ = sc._regolamenti(s, True)
        reg = pd.concat([arch, nuovi], ignore_index=True) if len(nuovi) else arch
        tenuta = (reg["ts"].to_numpy(np.int64) // 60_000 - 1) // 1440
        dentro = (tenuta >= PRIMO) & (tenuta < FINE)
        tasso = reg["tasso"].to_numpy(float)
        esatti = np.isclose(tasso, BASE_8H, rtol=0, atol=1e-12)
        senza = pd.Series(np.where(esatti, 0.0, tasso)[dentro], index=tenuta[dentro]).groupby(level=0).sum()
        F2[senza.index.to_numpy() - t0, j] = senza.to_numpy()
        quota[s] = {"regolamenti": int(dentro.sum()), "esattamente_0,01%": int((esatti & dentro).sum()),
                    "quota_funding_da_0,01%": float(tasso[esatti & dentro].sum() / tasso[dentro].sum())}
    base = carry2(LUN)
    zero = carry2(LUN, funding=F2)
    date = pd.to_datetime(LUN.to_numpy() * 86400, unit="s")
    dal22 = date.year >= 2022
    out = {"quota": quota, "prova": riassunto(base["netto"]), "senza_tasso_base": riassunto(zero["netto"]),
           "annuo_dal_2022_prova": float((1 + base["netto"][dal22]).prod() ** (52 / int(dal22.sum())) - 1),
           "annuo_dal_2022_senza_tasso_base": float((1 + zero["netto"][dal22]).prod() ** (52 / int(dal22.sum())) - 1)}
    log("tasso_base:", quota, "senza:", {k: (round(v, 4) if isinstance(v, float) else {a: round(b, 4) for a, b in v.items()})
                                        for k, v in out["senza_tasso_base"].items()})
    return out


PARTI = {"tasso_base": tasso_base, "rifai": rifai, "dati": dati, "margine": margine, "conto": conto, "esame": esame, "sensi": sensi, "misure": misure_,
         "minimi": minimi, "correl": correl}

if __name__ == "__main__":
    for parte in sys.argv[1:] or list(PARTI):
        salva(parte, PARTI[parte]())
