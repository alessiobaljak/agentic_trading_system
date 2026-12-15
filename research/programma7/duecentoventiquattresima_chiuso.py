"""Prova 224 sul periodo chiuso 2025-2026: 207 A accanto a G1 (DUECENTOVENTIQUATTRESIMA.md, sezioni «Il periodo chiuso per 207 A accanto a G1»
e «Risposte alla revisione di 207 A accanto a G1», commit 0bf984c).

Rifa 207 A (le monete forti nei rialzi, solo acquisto) con le funzioni della 207 senza cambiarle (`segnali_mf`, `pesi_lungo`, e `conta` della 174),
dal lunedi' 6 gennaio 2025 all'ultima settimana della serie «57 G1» (lunedi' 28 settembre 2026, 91 settimane), e la mette accanto a G1 («57 G1»,
settimana come somma dei giorni):
  * G1 da sola;
  * miscela 80% G1 + 20% 207 A (ribilanciata ogni lunedi', come la 224);
  * G1 + 20% Bitcoin sempre (il riferimento della 224, con 0,05% sullo spostamento) e, senza il costo di ribilancio, la stessa miscela semplice;
  * G1 + 20% Bitcoin con lo stesso interruttore (sopra la media delle 100 chiusure), solo informazione;
  * G1 + 20% di tutte le monete ammesse con l'interruttore (inverso della volatilita', tetto 25%), solo informazione.
Il criterio della 224 (decide): composto della miscela almeno pari a G1 da sola, discesa non piu' profonda, Sharpe sopra G1 + 20% Bitcoin sempre.
Solo informazione: la regola della 207 su 207 A da sola, la miscela 75/25 con F5, le quote dei buchi.
Se una settimana della base manca il programma si ferma (nessuno zero al posto di G1).
Scrive solo file `vault_*` in risultati_duecentosettesima/ e risultati_duecentoventiquattresima/.

Uso:
  python3 -m research.programma7.duecentoventiquattresima_chiuso chiuso   # SOLO dopo vault.segna_apertura(207, ...) e dopo la revisione del programma
  python3 -m research.programma7.duecentoventiquattresima_chiuso secco    # prova a secco: le 208 settimane dello sviluppo (fino al 29 dicembre 2024)
Senza l'apertura scritta, `chiuso` si ferma con vault.PeriodoChiuso prima di leggere qualunque dato.
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from datetime import date

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7 import duecentosettesima as d207
from research.programma7 import duecentoventiquattresima as d224

ID = d224.ID
SEME = d224.SEME
PESO = d224.PESO                                               # 0,80 G1
EPOCA = date(1970, 1, 1)
PARTENZA = (date(2025, 1, 6) - EPOCA).days                     # lunedi' 6 gennaio 2025
ULTIMA_G1 = (date(2026, 9, 28) - EPOCA).days                   # ultima settimana della serie «57 G1» (revisione, risposta 1)
SETTIMANE_CHIUSO = 91
SETTIMANE_SECCO = 208
SOGLIA_BUCO = 0.30                                              # un giorno con almeno il 30% delle monete senza chiusura e' un «buco comune»


def impronta_pannello(pan: dict) -> str:
    import hashlib
    h = hashlib.sha256()
    h.update(json.dumps([int(pan["t0"]), list(pan["simboli"])]).encode())
    for k in ("open", "high", "low", "close", "quote_volume", "funding", "funding_stimato"):
        x = np.ascontiguousarray(np.asarray(pan[k]))
        h.update(k.encode() + str(x.shape).encode() + x.tobytes())
    return h.hexdigest()[:16]


def g1_serie(chiuso: bool) -> pd.Series:
    """«57 G1» da `asticella.serie_nuove()`. Nello sviluppo subito tagliata al 23 dicembre 2024 (ultimo lunedi' della scelta)."""
    from research.programma6 import asticella as ast
    s = ast.serie_nuove()["57 G1"].astype(float)
    return s if chiuso else s[s.index <= d224.ULTIMO]


def f5_serie(chiuso: bool) -> pd.Series:
    # la F5 della prova 24 (come la 224): arriva al 2026; la 186 finisce nel 2024
    s = pd.read_csv(d207.QUI.parent / "programma6" / "risultati_ventiquattresima" / "settimane_F5.csv.gz", index_col=0)["netto"].astype(float)
    return s if chiuso else s[s.index <= d224.ULTIMO]


def quote_buchi(pan: dict, ps: dict, ok, A, Rb, sig, r0: int, r1: int, lun_dal_t0, W=None, ctx=None) -> dict:
    """Quote scritte accanto (risposta 3): per i lunedi' r0..r1 (inclusi) monete dell'universo escluse perche' mancano chiusure nei 90 giorni prima,
    lunedi' con l'interruttore acceso e monete escluse (elenco dei lunedi' e delle monete), lunedi' acceso con meno di 20 monete ammesse, giorni
    con un buco comune (anche di piu' giorni: moneta con prezzi prima e dopo il buco), funding stimato e funding zero sui giorni tenuti da 207 A,
    variazioni senza candele orarie nelle sole settimane del periodo."""
    from research.programma6 import cinquantaseiesima as cs, terza as te
    U, C = ps["U"], pan["close"]
    t0 = int(pan["t0"])
    simboli = list(ps["simboli"])
    righe = np.arange(r0, r1 + 1)
    nU = U[righe].sum(axis=1)
    escluse = (U[righe] & ~ok[righe]).sum(axis=1)
    ammesse = np.array([int((U[r] & ok[r] & np.isfinite(A[r]) & np.isfinite(sig[r]) & (sig[r] > 0)).sum()) for r in righe])
    R = Rb[righe]
    out = {"lunedi": int(len(righe)), "lunedi_interruttore_acceso": int(R.sum()),
           "monete_universo_media": float(nU.mean()),
           "lunedi_con_monete_escluse_per_buchi": int((escluse > 0).sum()),
           "lunedi_acceso_con_monete_escluse": int((R & (escluse > 0)).sum()),
           "monete_escluse_media_nei_lunedi_con_esclusioni": float(escluse[escluse > 0].mean()) if (escluse > 0).any() else 0.0,
           "monete_escluse_massimo": int(escluse.max()),
           "lunedi_acceso_con_oltre_10pc_escluse": int((R & (escluse > 0.10 * nU)).sum()),
           "lunedi_acceso_con_meno_di_20_ammesse": int((R & (ammesse < te.MIN_MONETE)).sum()),
           "monete_ammesse_media_con_interruttore": float(ammesse[R].mean()) if R.any() else 0.0}
    out["lunedi_toccati"] = [{"lunedi": d224.sc.data(int(lun_dal_t0[r]) + t0), "interruttore": bool(Rb[r]), "monete_escluse": int(e),
                              "monete": [simboli[x] for x in np.flatnonzero(U[r] & ~ok[r])]} for r, e in zip(righe, escluse) if e > 0]
    # buchi comuni: un giorno senza chiusura per una moneta che ha chiusure sia prima sia dopo (buchi di un giorno o di piu')
    fin = np.isfinite(C)
    prima = np.maximum.accumulate(fin, axis=0)
    dopo = np.maximum.accumulate(fin[::-1], axis=0)[::-1]
    g0, g1 = max(int(lun_dal_t0[r0]) - 91, 0), int(lun_dal_t0[r1]) - 1
    giorni = []
    for g in range(g0, g1 + 1):
        base = prima[g] & dopo[g]
        n = int(base.sum())
        if n >= 20:
            mancano = base & ~fin[g]
            quota_ = float(mancano.sum() / n)
            if quota_ >= SOGLIA_BUCO:
                giorni.append({"giorno": d224.sc.data(g + t0), "quota_monete_senza_chiusura": quota_, "monete_senza_chiusura": int(mancano.sum())})
    out["giorni_con_buco_comune_30pc"] = giorni
    out["giorni_con_buco_comune_30pc_numero"] = len(giorni)
    if W is not None:
        # giorni tenuti da 207 A (peso > 0 il lunedi', 7 giorni) con funding stimato o funding esattamente zero
        stim, fund = pan["funding_stimato"], np.nan_to_num(pan["funding"])
        tot = st = zero = 0
        for r in righe:
            nz = np.flatnonzero(W[r] > 0)
            g = int(lun_dal_t0[r])
            if len(nz):
                tot += 7 * len(nz)
                st += int(stim[g:g + 7][:, nz].sum())
                zero += int((fund[g:g + 7][:, nz] == 0).sum())
        out["giorni_moneta_tenuti"] = tot
        out["giorni_moneta_con_funding_stimato"] = st
        out["quota_funding_stimato"] = st / tot if tot else 0.0
        out["giorni_moneta_con_funding_zero"] = zero
        out["quota_funding_zero"] = zero / tot if tot else 0.0
        # variazioni di 207 A nelle sole settimane del periodo, con e senza candele a 1 ora (differenza fra due conteggi dalla prima settimana)
        W5 = W
        def conteggio(fino):
            _, nt, nl, ns = cs.spese_a_limite(W5[:fino], ctx["R"][:fino], ctx["lunedi"][:fino], ctx["simboli"], ctx["costo"], ore_di=ctx["ore"])
            return nt, nl, ns
        a, bb = conteggio(r0), conteggio(r1 + 1)
        out["variazioni_nel_periodo"] = {"totali": bb[0] - a[0], "con_il_limite": bb[1] - a[1], "senza_candele_a_1_ora": bb[2] - a[2]}
    return out


def misura(x: pd.Series) -> dict:
    return d224.misure(x) | {"annuo_composto": float((1 + d224.comp(x)) ** (52 / len(x)) - 1)}


def criterio_224(g1: pd.Series, mix: pd.Series, rif: pd.Series) -> dict:
    c = {"composto_miscela": d224.comp(mix), "composto_G1": d224.comp(g1), "discesa_miscela": d224.disc(mix), "discesa_G1": d224.disc(g1),
         "sharpe_miscela": d224.sharpe(mix), "sharpe_G1": d224.sharpe(g1), "sharpe_G1_piu_20_bitcoin": d224.sharpe(rif),
         "discesa_G1_piu_20_bitcoin": d224.disc(rif)}
    c["a_composto_almeno_G1"] = bool(c["composto_miscela"] >= c["composto_G1"])
    c["b_discesa_non_piu_profonda"] = bool(c["discesa_miscela"] >= c["discesa_G1"])
    c["c_sharpe_sopra_G1_bitcoin"] = bool(c["sharpe_miscela"] > c["sharpe_G1_piu_20_bitcoin"])
    c["superato"] = bool(c["a_composto_almeno_G1"] and c["b_discesa_non_piu_profonda"] and c["c_sharpe_sopra_G1_bitcoin"])
    return c


def main(modo: str) -> int:
    from research.programma6 import seconda as sc, sesta as se, terza as te, ottava as ot
    from research.programma6 import ventiquattresima as vq
    from research.programma7.duecentocinquesima import quota
    from research.src import prove, vault
    t0 = time.time()
    log = lambda s: print(s, flush=True)
    chiuso = modo == "chiuso"
    if chiuso:
        pan = vault.pannello_aperto(207)                       # rifiuta (PeriodoChiuso) senza l'apertura scritta, prima di ogni altra cosa
        ore_di = lambda s: vault.ore_aperte(207, s)
    else:
        pan = vault.pannello_sviluppo()
        ore_di = vault.ore_sviluppo
    cm = b.commit()
    RIS7, RIS24 = d207.RIS, d224.RIS
    RIS7.mkdir(parents=True, exist_ok=True)
    RIS24.mkdir(parents=True, exist_ok=True)

    # ---- la base: G1, e la finestra di settimane
    g1_tutta = g1_serie(chiuso)
    if chiuso:
        g1_c = g1_tutta[g1_tutta.index >= PARTENZA]
        assert int(g1_c.index.max()) == ULTIMA_G1, f"l'ultima settimana di G1 non e' il 28 settembre 2026: {sc.data(int(g1_c.index.max()))}"
        finestra = np.arange(PARTENZA, ULTIMA_G1 + 1, 7)
        assert len(finestra) == SETTIMANE_CHIUSO
        mancano = [sc.data(int(d)) for d in finestra if d not in g1_c.index or not np.isfinite(g1_c.get(d, np.nan))]
        assert not mancano, f"settimane di G1 mancanti (non si riempiono con zero): {mancano[:5]}"
        dev_idx = d224.LUNEDI
    else:
        finestra = d224.LUNEDI
        assert len(finestra) == SETTIMANE_SECCO
        mancano = [int(d) for d in finestra if d not in g1_tutta.index]
        assert not mancano, "settimane di G1 mancanti nello sviluppo"
        dev_idx = finestra
    g1_dev = g1_tutta.reindex(dev_idx).astype(float)
    assert g1_dev.notna().all()
    ultima = int(finestra[-1])

    # ---- 207 A con le funzioni della 207, senza cambiarle
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = ore_di(s)
        return cache[s]
    ctx = {"pan": pan, "ps": ps, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    riga_ultima = int(np.flatnonzero(ps["lunedi"] == ultima)[0])
    righe = np.flatnonzero((ps["lunedi"] >= se.INIZIO) & (ps["lunedi"] <= ultima))
    assert int(ps["lunedi"][righe[-1]]) == ultima, "l'ultima settimana del pannello non e' quella prevista"
    r_fin = riga_ultima + 1
    A, Bv, ok, Rb = d207.segnali_mf(pan, lun)
    WA = d207.pesi_lungo(A, ok, Rb, ps["U"], sig)
    imp = impronta_pannello(pan)
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora"
    par = {"strategia": "207 A accanto a G1", "peso_G1": PESO, "interruttore": "chiusura BTC domenica > media 100 chiusure", "tetto_moneta": d207.TETTO,
           "periodo": f"{sc.data(int(finestra[0]))}..{sc.data(ultima)} (+6 giorni)", "modo": modo, "impronta_pannello": imp}
    try:
        dA = b.conta(dict(ctx, W5=WA), 1.0, r_fin)
        dA = dA.loc[dA.index >= se.INIZIO].copy()
        assert len(dA) == len(righe)
    except Exception as e:
        prove.registra(ID, f"vault_207A_{modo}", par, scala, len(finestra), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
        log(f"[207A] FALLITA {e!r}")
        raise
    # tutte le monete ammesse con l'interruttore (stessi filtri della 207, inverso della volatilita', tetto 25%): come `tutte(True)` della revisione
    Wt = np.zeros_like(WA)
    for k in range(len(Rb)):
        if not Rb[k]:
            continue
        idx = np.flatnonzero(ps["U"][k] & ok[k] & np.isfinite(A[k]) & np.isfinite(sig[k]) & (sig[k] > 0))
        if len(idx) < te.MIN_MONETE:
            continue
        inv = 1.0 / sig[k, idx]
        Wt[k, idx] = np.minimum(inv / inv.sum(), d207.TETTO)
    dT = b.conta(dict(ctx, W5=Wt), 1.0, r_fin)
    dT = dT.loc[dT.index >= se.INIZIO].copy()
    log(f"[{modo}] pannello {imp}; settimane {len(finestra)}: {sc.data(int(finestra[0]))}..{sc.data(ultima + 6)}; conti pronti {time.time() - t0:.0f}s")

    def serie_su(d, col, idx):
        return d[col].reindex(idx).astype(float)

    qA = quota(pan, pd.Index(finestra if not chiuso else dev_idx), False)
    qB = quota(pan, pd.Index(finestra if not chiuso else dev_idx), True)
    if chiuso:
        qA_c, qB_c = quota(pan, pd.Index(finestra), False), quota(pan, pd.Index(finestra), True)

    def blocco(idx, g1, qa, qb):
        """Tutte le serie e le misure su `idx` (lunedi' consecutivi)."""
        a = serie_su(dA, "netto", idx)
        am = serie_su(dA, "netto_mercato", idx)
        t_ = serie_su(dT, "netto", idx)
        assert a.notna().all() and t_.notna().all(), "settimane mancanti nei conti"
        rif = d224.riferimento_g1(g1, qa)
        s = {"G1": g1, "207A_sola": a, "207A_sola_mercato": am,
             "miscela_G1_207A": PESO * g1 + (1 - PESO) * a,
             "miscela_G1_207A_mercato": PESO * g1 + (1 - PESO) * am,
             "G1_piu_20_bitcoin_sempre": rif,
             "G1_piu_20_bitcoin_sempre_senza_costo_ribilancio": PESO * g1 + (1 - PESO) * qa,
             "G1_piu_20_bitcoin_interruttore": PESO * g1 + (1 - PESO) * qb,
             "G1_piu_20_tutte_ammesse_interruttore": PESO * g1 + (1 - PESO) * t_,
             "bitcoin_sempre_solo": qa, "bitcoin_interruttore_solo": qb, "tutte_ammesse_interruttore_sola": t_}
        mis = {k: misura(v) for k, v in s.items()}
        crit = criterio_224(g1, s["miscela_G1_207A"], rif)
        return s, mis, crit

    if not chiuso:
        s, mis, crit = blocco(finestra, g1_dev, qA, qB)
        saved_A = pd.read_csv(RIS7 / "settimane_A.csv.gz", index_col=0)["netto"]
        saved_c = pd.read_csv(RIS7 / "conto_A.csv.gz", index_col=0)
        mix_224 = pd.read_csv(RIS24 / "miscela_G1_207_A.csv.gz", index_col=0)["netto"]
        dif = {"207A_netto_contro_settimane_A": float((s["207A_sola"] - saved_A.reindex(finestra)).abs().max()),
               "207A_netto_mercato_contro_conto_A": float((s["207A_sola_mercato"] - saved_c["netto_mercato"].reindex(finestra)).abs().max()),
               "miscela_contro_file_224": float((s["miscela_G1_207A"] - mix_224.reindex(finestra)).abs().max())}
        qt = quote_buchi(pan, ps, ok, A, Rb, sig, int(righe[0]), riga_ultima, lun, WA, ctx)
        out = {"commit": cm, "impronta_pannello": imp, "settimane": len(finestra), "differenze_massime": dif,
               "uguali_entro_1e-9": bool(all(v < 1e-9 for v in dif.values())), "criterio_224_sullo_sviluppo": crit,
               "miscela_e_riferimenti": {k: {x: mis[k][x] for x in ("rendimento_composto", "discesa_max", "sharpe_52")} for k in mis},
               "ordini_207A": dA.attrs.get("ordini"), "quote_buchi_sviluppo": qt}
        (RIS24 / "vault_secco.json").write_text(json.dumps(out, indent=1, default=b.conv))
        prove.registra(ID, "vault_secco", {"settimane": len(finestra), "da": int(finestra[0]), "impronta_pannello": imp, "peso_G1": PESO}, "settimanale",
                       len(finestra), {"differenze_massime": dif, "sharpe_miscela": crit["sharpe_miscela"], "discesa_miscela": crit["discesa_miscela"],
                                       "sharpe_rif": crit["sharpe_G1_piu_20_bitcoin"]},
                       "controllo a secco, non variante", note="periodo di sviluppo; nessun dato chiuso", seme=SEME, commit=cm)
        log(f"SECCO diff {json.dumps(dif)}")
        log(f"miscela {crit['sharpe_miscela']:.4f} disc {crit['discesa_miscela']:.4f} comp {crit['composto_miscela']:+.3f} | G1 {crit['sharpe_G1']:.4f} {crit['discesa_G1']:.4f} {crit['composto_G1']:+.3f}"
            f" | rif BTC {crit['sharpe_G1_piu_20_bitcoin']:.4f} {crit['discesa_G1_piu_20_bitcoin']:.4f}")
        log(f"BTC interruttore {mis['G1_piu_20_bitcoin_interruttore']['sharpe_52']:.4f} | tutte ammesse interruttore {mis['G1_piu_20_tutte_ammesse_interruttore']['sharpe_52']:.4f} "
            f"| 207A sola sharpe {mis['207A_sola']['sharpe_52']:.2f} | buchi: lunedi acceso con escluse {qt['lunedi_acceso_con_monete_escluse']}, <20 ammesse {qt['lunedi_acceso_con_meno_di_20_ammesse']}")
        log(f"FINITA {time.time() - t0:.0f}s")
        return 0 if out["uguali_entro_1e-9"] else 1

    # ---- periodo chiuso
    s, mis, crit = blocco(finestra, g1_c.reindex(finestra).astype(float), qA_c, qB_c)
    sd, misd, critd = blocco(dev_idx, g1_dev, qA, qB)                        # controllo: lo stesso conto sullo sviluppo, dentro la stessa esecuzione
    saved_A = pd.read_csv(RIS7 / "settimane_A.csv.gz", index_col=0)["netto"]
    ctrl = float((sd["207A_sola"] - saved_A.reindex(dev_idx)).abs().max())
    # regola della 207 (solo informazione): rendimento netto positivo e Sharpe almeno la meta' di quello dello sviluppo
    sh_dev = d207.misure(saved_A.reindex(dev_idx), len(dev_idx) * 7 / 365.25)["sharpe_52"]
    sh_chi = d207.misure(s["207A_sola"], len(finestra) * 7 / 365.25)["sharpe_52"]
    r207 = {"rendimento_netto_positivo": bool(d224.comp(s["207A_sola"]) > 0), "sharpe_52_chiuso": sh_chi, "sharpe_52_sviluppo": sh_dev,
            "sharpe_almeno_meta_sviluppo": bool(sh_chi >= 0.5 * sh_dev)}
    r207["superata"] = bool(r207["rendimento_netto_positivo"] and r207["sharpe_almeno_meta_sviluppo"])
    # miscela con F5 (solo informazione): 75% F5 + 25% 207 A, sulle settimane in cui esiste F5
    f5 = f5_serie(True)
    comuni = [int(d) for d in finestra if d in f5.index]
    f5info = {"settimane_con_F5": len(comuni)}
    if len(comuni) >= 26:
        ix = pd.Index(comuni)
        mf = d207.PESI_MISCELA["principale"] * f5.reindex(ix) + (1 - d207.PESI_MISCELA["principale"]) * s["207A_sola"].reindex(ix)
        f5info |= {"F5_sola": misura(f5.reindex(ix)), "miscela_75_25": misura(mf)}
    qt = quote_buchi(pan, ps, ok, A, Rb, sig, int(np.flatnonzero(ps["lunedi"] == finestra[0])[0]), riga_ultima, lun, WA, ctx)
    qtd = quote_buchi(pan, ps, ok, A, Rb, sig, int(righe[0]), int(np.flatnonzero(ps["lunedi"] == dev_idx[-1])[0]), lun, WA, ctx)
    # stesse misure su 207 A: ordini, spese, funding
    dd = dA.loc[(dA.index >= finestra[0]) & (dA.index <= ultima)]
    inm = dd["monete"] > 0
    cost207 = {"spese_annue": float(dd["spese"].mean() * 52), "funding_annuo": float(dd["funding"].mean() * 52), "giro_medio": float(dd["giro"].mean()),
               "costo_medio_per_unita_di_giro": float(dd["spese"].sum() / dd["giro"].sum()) if dd["giro"].sum() else None,
               "settimane_in_mercato": int(inm.sum()), "monete_medie_in_mercato": float(dd["monete"][inm].mean()) if inm.any() else 0.0,
               "ordini_207A_tutto_il_periodo_del_conto": dA.attrs.get("ordini")}
    res = {"commit": cm, "impronta_pannello": imp, "periodo": [sc.data(int(finestra[0])), sc.data(ultima + 6)], "settimane": len(finestra),
           "criterio_224_chiuso": crit, "regola_207_su_207A_sola_solo_informazione": r207, "misure": mis,
           "stesso_criterio_sullo_sviluppo": critd, "misure_sviluppo": {k: {x: v[x] for x in ("rendimento_composto", "discesa_max", "sharpe_52")} for k, v in misd.items()},
           "controllo_sviluppo_dentro_la_stessa_esecuzione_differenza_massima_207A": ctrl,
           "miscela_con_F5_solo_informazione": f5info, "quote_buchi_chiuso": qt, "quote_buchi_sviluppo": qtd, "costi_207A": cost207}
    (RIS24 / "vault_risultati.json").write_text(json.dumps(res, indent=1, default=b.conv))
    tab = pd.DataFrame(s)
    tab.index.name = "lunedi"
    vault_colonne = tab.copy()
    vault_colonne.to_csv(RIS24 / "vault_settimane.csv.gz")
    dd.to_csv(RIS7 / "vault_conto_A.csv.gz")
    for nome in ("miscela_G1_207A", "G1_piu_20_bitcoin_sempre", "G1_piu_20_bitcoin_interruttore", "G1_piu_20_tutte_ammesse_interruttore", "207A_sola", "G1"):
        m_ = mis[nome]
        prove.registra(ID, f"vault_{nome}", par | {"serie": nome}, scala, len(finestra),
                       {k: m_[k] for k in ("rendimento_composto", "annuo_composto", "discesa_max", "sharpe_52", "per_anno_composto")} |
                       ({"criterio_224": {k: crit[k] for k in ("a_composto_almeno_G1", "b_discesa_non_piu_profonda", "c_sharpe_sopra_G1_bitcoin", "superato")}} if nome == "miscela_G1_207A" else {}),
                       "periodo chiuso, da giudicare (revisore e proprietario)", note=f"periodo chiuso aperto per la 207; {par['periodo']}", seme=SEME, commit=cm)
    n_ = lambda k: f"comp {mis[k]['rendimento_composto']:+.3f} disc {mis[k]['discesa_max']:.3f} sh {mis[k]['sharpe_52']:.2f}"
    log(f"G1: {n_('G1')} | miscela 80/20: {n_('miscela_G1_207A')} | G1+BTC sempre: {n_('G1_piu_20_bitcoin_sempre')}")
    log(f"G1+BTC interruttore: {n_('G1_piu_20_bitcoin_interruttore')} | G1+tutte ammesse interruttore: {n_('G1_piu_20_tutte_ammesse_interruttore')} | 207A sola: {n_('207A_sola')}")
    log(f"criterio 224: composto {crit['a_composto_almeno_G1']} discesa {crit['b_discesa_non_piu_profonda']} sharpe {crit['c_sharpe_sopra_G1_bitcoin']} -> superato {crit['superato']}")
    log(f"regola 207 (informazione): {r207}")
    log(f"buchi: lunedi acceso {qt['lunedi_interruttore_acceso']}/{qt['lunedi']}, con escluse {qt['lunedi_acceso_con_monete_escluse']}, <20 ammesse {qt['lunedi_acceso_con_meno_di_20_ammesse']}, giorni buco comune {qt['giorni_con_buco_comune_30pc_numero']}")
    log(f"controllo sviluppo dentro la stessa esecuzione: differenza 207A {ctrl:.1e}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    a = sys.argv[1:]
    if not a or a[0] not in ("chiuso", "secco"):
        print(__doc__)
        sys.exit(2)
    sys.exit(main(a[0]))
