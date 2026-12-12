"""Prova 187 (CENTOTTANTASETTESIMA.md): il tetto per moneta (40% del conto) di F5 al 300%, varianti A (tetto e basta) e B (tetto e ridistribuzione).
Motore = quello della 174 (centosettantaquattresima.py, usato come e'), tagliato al periodo di sviluppo (research/VAULT.md, research/src/vault.py).

Uso (dalla radice del repo):  python3 -m research.programma7.centottantasettesima
Scrive in research/programma7/risultati_centottantasettesima/ e in research/trials/centottantasettesima.csv.
"""
from __future__ import annotations

import json
import sys
import time
import traceback
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import centosettantaquattresima as b
from research.programma7.centottantatreesima import nw_t

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantasettesima"
ID = "centottantasettesima"
SEME = 187
M = 1.5                                   # F5 al 300%
TETTO = 0.40
RIPARTENZE = {"lunedi_dopo": "1", "174_piu_3_giorni": "lunedi"}      # nome -> codice di b.simula (attesa)
PRINCIPALE = "lunedi_dopo"
FINESTRA = 52


def tetto_A(W: np.ndarray, c: float = TETTO) -> np.ndarray:
    return np.clip(W, -c, c)


def tetto_B(W: np.ndarray, c: float = TETTO) -> np.ndarray:
    """Per ogni riga e ogni lato: peso oltre c portato a c, eccesso ridistribuito in proporzione ai pesi sulle monete dello stesso lato
    non ancora al tetto, ripetendo finche' nessuna supera c; se non resta nessuna moneta sotto il tetto l'eccesso si perde."""
    out = W.copy()
    for k in range(W.shape[0]):
        for segno in (1.0, -1.0):
            idx = np.flatnonzero(out[k] * segno > 0)
            if len(idx) == 0:
                continue
            w = np.abs(out[k, idx])
            for _ in range(100):
                sopra = w > c + 1e-12
                if not sopra.any():
                    break
                eccesso = float((w[sopra] - c).sum())
                w[sopra] = c
                sotto = w < c - 1e-12
                if not sotto.any():
                    break
                w[sotto] += eccesso * w[sotto] / w[sotto].sum()
            out[k, idx] = segno * w
    return out


def contesto_sviluppo():
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.src import vault
    pan = vault.pannello_sviluppo()
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    lun = ps["lunedi"] - pan["t0"]
    sig = ot.sigma_30(pan, lun)
    S7 = se.funding_7(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_sviluppo(s)
        return cache[s]

    ctx = {"pan": pan, "ps": ps, "W5": W5, "R": ps["R"], "F": ps["F"], "simboli": ps["simboli"], "costo": sc.costi_moneta(ps["simboli"]),
           "lunedi": ps["lunedi"], "ore": ore}
    return ctx


def rischio_stop(ctx, righe, lg, G, d, ap) -> dict:
    """Partendo da ogni lunedi' (conto 1, fase nuova, apertura dal vuoto), lo stop scatta entro FINESTRA settimane? Stessa regola di stop di b.simula."""
    n = len(righe)
    W5 = ctx["W5"]
    lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
    primo = np.full(n, -1)            # settimana (indice) del primo stop dopo la partenza, -1 se mai entro la finestra/fine
    for s in range(n):
        cap = massimo = cap_fase = 1.0
        for k in range(s, min(s + FINESTRA, n)):
            nz, C, Lo, Hi = G[k]
            w = W5[righe[k], nz]
            sp = ap(k) if k == s else sp_n[k]
            Vc = 1 + (C - 1) @ w - sp
            run_max, hs = massimo, None
            for h in range(b.H):
                v = cap * Vc[h]
                run_max = max(run_max, v)
                if v <= max(b.SOGLIA_STOP * run_max, b.SOGLIA_STOP * cap_fase):
                    hs = h
                    break
            if hs is not None:
                primo[s] = k
                break
            cap *= 1 + (lordo[k] - sp - fund[k])
            massimo = max(run_max, cap)
    complete = np.arange(n) + FINESTRA <= n
    scatta = primo >= 0
    return {"partenze_con_52_settimane_complete": int(complete.sum()), "con_stop_entro_52_complete": int((scatta & complete).sum()),
            "quota_complete": float((scatta & complete).sum() / complete.sum()),
            "partenze_totali": n, "con_stop_entro_52_o_fine_dati_tutte": int(scatta.sum()), "quota_tutte": float(scatta.mean()),
            "primo_stop_settimana_dalla_partenza_mediana": float(np.median((primo - np.arange(n))[scatta & complete])) if (scatta & complete).any() else None}


def pesi_dentro(ctx, righe, G, d, s_eventi, fuori, m=1.0) -> dict:
    """Peso massimo per moneta (descrittivo): lunedi' e dentro la settimana (chiusure orarie), solo ore tenute; spese normali del giro."""
    W5 = ctx["W5"]
    sp_n = d["spese"].to_numpy()
    stop_ora = {}
    for e in s_eventi:
        stop_ora[e["data"]] = e["ora"]
    from research.programma6 import seconda as sc
    lg = ctx["lunedi"][righe]
    pm_sett = []
    for k in range(len(righe)):
        if k in set(fuori.tolist()):
            continue
        nz, C, Lo, Hi = G[k]
        w = W5[righe[k], nz] * m
        last = stop_ora.get(sc.data(int(lg[k])), b.H - 1)
        Vc = 1 + (C[:last + 1] - 1) @ w - sp_n[k]
        val = np.abs(w) * C[:last + 1]
        pm = (val / Vc[:, None]).max(axis=1) if val.shape[1] else np.zeros(last + 1)
        pm_sett.append(float(pm.max()))
    pm_sett = np.array(pm_sett)
    return {"settimane_giocate": len(pm_sett), "peso_massimo_dentro": float(pm_sett.max()), "settimane_sopra_40_dentro": int((pm_sett > 0.40 + 1e-9).sum()),
            "settimane_sopra_60_dentro": int((pm_sett > 0.60 + 1e-9).sum())}


def composto_senza(x: np.ndarray, i: int) -> float:
    return float(np.prod(np.delete(1 + x, i)) - 1)


def main() -> int:
    from research.programma6 import asticella as ast, cinquantaseiesima as cs, seconda as sc, sesta as se, terza as te
    from research.src import prove, vault
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    ctx = contesto_sviluppo()
    ps, W5, R, simboli, costo = ctx["ps"], ctx["W5"], ctx["R"], ctx["simboli"], ctx["costo"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all + 6 <= vault.GIORNO_FINE))
    assert righe[0] + len(righe) - 1 == righe[-1]
    nrow = int(righe[-1]) + 1
    lg = lun_all[righe]
    assert int(lg[-1]) + 6 <= vault.GIORNO_FINE
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    anni_tot = len(righe) * 7 / 365.25
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} (+6 giorni) commit {cm}")

    Wm = W5 * M
    Wv = {"R": Wm, "A": tetto_A(Wm), "B": tetto_B(Wm)}
    par_comune = {"m": M, "esposizione_lorda": 3.0, "stop": 0.35, "pavimento": 0.65, "margine": b.MARGINE, "spese": "a limite", "tetto": TETTO,
                  "periodo": f"2021-01-04..{sc.data(int(lg[-1]))} (+6 giorni)"}
    par = {"R": par_comune | {"variante": "riferimento, nessun tetto"},
           "A": par_comune | {"variante": "tetto 40% senza ridistribuzione"},
           "B": par_comune | {"variante": "tetto 40% con ridistribuzione sullo stesso lato"}}
    scala = "settimanale (lunedi' a lunedi'), ordini limite con candele a 1 ora, sviluppo fino al 31 dicembre 2024"

    # il tetto: cosa cambia il lunedi'
    riga_att = (np.abs(Wm[righe]) > TETTO + 1e-9).any(axis=1)
    info_tetto = {"settimane_con_peso_oltre_40_il_lunedi": int(riga_att.sum()), "oltre_60": int((np.abs(Wm[righe]) > 0.60 + 1e-9).any(axis=1).sum()),
                  "peso_massimo_lunedi_riferimento": float(np.abs(Wm[righe]).max()),
                  "peso_massimo_lunedi_A": float(np.abs(Wv["A"][righe]).max()), "peso_massimo_lunedi_B": float(np.abs(Wv["B"][righe]).max()),
                  "lato_150_perso_B_settimane": int(sum(1 for k in righe if abs(Wv["B"][k][Wv["B"][k] > 0].sum() - Wm[k][Wm[k] > 0].sum()) > 1e-9
                                                     or abs(Wv["B"][k][Wv["B"][k] < 0].sum() - Wm[k][Wm[k] < 0].sum()) > 1e-9)),
                  "somma_pesi_media_A": float(np.abs(Wv["A"][righe]).sum(axis=1).mean()), "somma_pesi_media_B": float(np.abs(Wv["B"][righe]).sum(axis=1).mean()),
                  "somma_pesi_media_R": float(np.abs(Wm[righe]).sum(axis=1).mean())}
    ap_cache = {}

    def apertura_di(nome, ctx2):
        def f(k):
            if (nome, k) not in ap_cache:
                W2 = np.vstack([np.zeros(W5.shape[1]), ctx2["W5"][righe[k]]])
                s_, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ctx["ore"])
                ap_cache[(nome, k)] = float(s_[1])
            return ap_cache[(nome, k)]
        return f

    ris, sett, sett_alt, sen, rischio, pesi, ctxv = {}, {}, {}, {}, {}, {}, {}
    for nome in ("R", "A", "B"):
        tv = time.time()
        try:
            ctx2 = dict(ctx, W5=Wv[nome])
            ctxv[nome] = ctx2
            tr = b.conta(ctx2, 1.0, nrow)
            d = tr.iloc[righe[0]:nrow].copy()
            d.attrs["ordini"] = tr.attrs["ordini"]
            assert len(d) == len(righe)
            sen[nome] = d
            G, stc = b.rapporti_orari(ctx2, righe, lg, anno)
            ap = apertura_di(nome, ctx2)
            r = {"ordini_limite": d.attrs["ordini"], "candele": {k_: stc[k_] for k_ in ("coppie", "totale", "quota_peso_senza_candele")}}
            for rn, att in RIPARTENZE.items():
                s = b.simula(ctx2, righe, lg, G, d, 1.0, True, att, ap)
                m_, ws = b.metriche(s, lg, anno, d["netto"].to_numpy())
                m_["costo_medio_per_unita_di_giro"] = float(d["spese"].sum() / d["giro"].sum())
                m_["giro_medio"] = float(d["giro"].mean())
                m_["pesi_dentro"] = pesi_dentro(ctx2, righe, G, d, s["eventi"], s["fuori"])
                m_["composto_senza_settimana_migliore"] = composto_senza(s["rit"], int(np.argmax(s["rit"])))
                m_["_rit"] = s["rit"]
                r[rn] = m_
                (sett if rn == PRINCIPALE else sett_alt)[nome] = ws
                vault.controlla_serie(ws, "settimane")
            s0 = b.simula(ctx2, righe, lg, G, d, 1.0, False, "1", ap)
            m0, ws0 = b.metriche(s0, lg, anno, d["netto"].to_numpy())
            r["senza_stop"] = m0
            r["_rit_senza_stop"] = s0["rit"]
            r["pesi_lunedi"] = {"peso_massimo": float(np.abs(Wv[nome][righe]).max()),
                                "settimane_sopra_40": int((np.abs(Wv[nome][righe]) > 0.40 + 1e-9).any(axis=1).sum()),
                                "settimane_sopra_60": int((np.abs(Wv[nome][righe]) > 0.60 + 1e-9).any(axis=1).sum())}
            pd.DataFrame({"lunedi": lg, "rendimento": r[PRINCIPALE]["_rit"]}).to_csv(RIS / f"ore_{nome}_con_stop.csv.gz", index=False)
            sett[nome].rename("netto").to_csv(RIS / f"settimane_{'riferimento' if nome == 'R' else nome}.csv.gz")
            sett_alt[nome].rename("netto").to_csv(RIS / f"settimane_{'riferimento' if nome == 'R' else nome}_ripartenza174.csv.gz")
            ws0.rename("netto").to_csv(RIS / f"settimane_{'riferimento' if nome == 'R' else nome}_senza_stop.csv.gz")
            rischio[nome] = rischio_stop(ctx2, righe, lg, G, d, ap)
            ris[nome] = r
            log(f"[{nome}] {time.time() - tv:.0f}s stop {r[PRINCIPALE]['stop_scatti']}/{r['174_piu_3_giorni']['stop_scatti']} liq {r[PRINCIPALE]['liquidazioni_1pc']} "
                f"comp {r[PRINCIPALE]['rendimento_composto']:+.2f}")
        except Exception as e:                       # una variante fallita si registra lo stesso
            prove.registra(ID, {"R": "riferimento", "A": "A", "B": "B"}[nome], par[nome], scala, len(righe), {"errore": repr(e)}, "fallita",
                           note=traceback.format_exc()[-400:], seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise

    # ---------- esame in vigore (mazzo tagliato al periodo di sviluppo, come le prove 184-186) ----------
    ultimo_lunedi = vault.GIORNO_FINE - 6
    serie_m, soli = ast.mazzo(None)
    serie_m = {n: s[s.index <= ultimo_lunedi] for n, s in serie_m.items()}

    def mis(nome):
        r = ris[nome][PRINCIPALE]
        return {**te.numeri_settimana(sett[nome]), "annuo": r["annuo_composto"], "per_anno": r["per_anno_composto"]}
    ex = ast.esame({"187 A": sett["A"], "187 B": sett["B"]}, {"187 A": mis("A"), "187 B": mis("B")}, base=(serie_m, soli))
    ex_r = ast.esame({"187 R": sett["R"]}, {"187 R": mis("R")}, base=(serie_m, soli))
    (RIS / "esame.json").write_text(json.dumps({"A_B": {k: v for k, v in ex.items() if k != "gruppi"}, "riferimento": {k: v for k, v in ex_r.items() if k != "gruppi"}},
                                              indent=1, default=b.conv))
    esami = {"A": ex["candidate"]["187 A"]["in_vigore"], "B": ex["candidate"]["187 B"]["in_vigore"], "R": ex_r["candidate"]["187 R"]["in_vigore"]}
    log(f"[esame] {time.time() - t0:.0f}s")

    # ---------- contro il riferimento ----------
    confr, esito = {}, {}
    rr = ris["R"]
    for nome in ("A", "B"):
        r = ris[nome]
        c = {}
        for rn in RIPARTENZE:
            x, y = r[rn], rr[rn]
            diff = x["_rit"] - y["_rit"]
            i_peso = int(np.argmax(np.abs(diff)))
            cond = {"zero_liquidazioni_1pc_e_2_5pc_con_stop": x["liquidazioni_1pc"] == 0 and x["liquidazioni_2_5pc"] == 0,
                    "zero_liquidazioni_senza_stop": r["senza_stop"]["liquidazioni_1pc"] == 0 and r["senza_stop"]["liquidazioni_2_5pc"] == 0,
                    "stop_non_piu_del_riferimento": x["stop_scatti"] <= y["stop_scatti"],
                    "discesa_caso_peggiore_non_piu_profonda": x["discesa_dentro_caso_peggiore"] >= y["discesa_dentro_caso_peggiore"] - 1e-12,
                    "annuo_almeno_90pc_del_riferimento": x["annuo_composto"] >= 0.9 * y["annuo_composto"]}
            c[rn] = {"condizioni": cond, "rapporto_annuo_su_riferimento": x["annuo_composto"] / y["annuo_composto"],
                     "t_robusto_differenza_settimanale": nw_t(diff), "media_differenza_settimanale": float(diff.mean()),
                     "composto_senza_settimana_migliore": x["composto_senza_settimana_migliore"], "composto_riferimento_senza_settimana_migliore": y["composto_senza_settimana_migliore"],
                     "settimana_con_la_differenza_piu_grande": sc.data(int(lg[i_peso])), "differenza_piu_grande": float(diff[i_peso]),
                     "composto_senza_quella_settimana": composto_senza(x["_rit"], i_peso), "composto_riferimento_senza_quella_settimana": composto_senza(y["_rit"], i_peso)}
        dsen = r["_rit_senza_stop"] - rr["_rit_senza_stop"]
        c["tetto_attivo"] = {"settimane": int(riga_att.sum()), "somma_differenze_settimanali_senza_stop_nelle_settimane_attive": float(dsen[riga_att].sum()),
                             "somma_differenze_settimanali_senza_stop_nelle_altre": float(dsen[~riga_att].sum()),
                             "composto_variante_nelle_sole_settimane_attive": float(np.prod(1 + r["_rit_senza_stop"][riga_att]) - 1),
                             "composto_riferimento_nelle_sole_settimane_attive": float(np.prod(1 + rr["_rit_senza_stop"][riga_att]) - 1)}
        c["esame_in_vigore"] = {k: esami[nome][k] for k in ("esito", "probabilita", "t", "settimane_efficaci", "ogni_anno_positivo", "per_anno")}
        for rn in RIPARTENZE:
            c[rn]["promettente"] = bool(all(v for k, v in c[rn]["condizioni"].items() if k != "zero_liquidazioni_senza_stop") and esami[nome]["esito"] == "PROMETTENTE")
        confr[nome] = c
        esito[nome] = "promettente" if c[PRINCIPALE]["promettente"] else "non promettente"
    for nome in ("R", "A", "B"):
        r = ris[nome]
        p = r[PRINCIPALE]
        misure = {"principale_" + PRINCIPALE: {k: p[k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore",
                                                             "discesa_dentro_chiusure_orarie", "stop_scatti", "liquidazioni_1pc", "liquidazioni_2_5pc", "settimane_fuori")},
                  "ripartenza_174": {k: r["174_piu_3_giorni"][k] for k in ("rendimento_composto", "annuo_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore",
                                                                           "stop_scatti", "liquidazioni_1pc", "liquidazioni_2_5pc")},
                  "senza_stop": {k: r["senza_stop"][k] for k in ("rendimento_composto", "discesa_dentro_caso_peggiore", "liquidazioni_1pc", "liquidazioni_2_5pc")},
                  "rischio_stop_52_settimane": rischio[nome], "t": p["settimanale_da_equity"]["t"]}
        if nome != "R":
            misure["esame_in_vigore"] = confr[nome]["esame_in_vigore"] | {}
            misure["condizioni_principale"] = confr[nome][PRINCIPALE]["condizioni"]
        prove.registra(ID, {"R": "riferimento", "A": "A", "B": "B"}[nome], par[nome], scala, len(righe), misure,
                       esito.get(nome, "riferimento"), note="riferimento, non variante" if nome == "R" else "", seme=SEME, commit=cm)

    def pulisci(o):
        if isinstance(o, dict):
            return {k: pulisci(v) for k, v in o.items() if not str(k).startswith("_")}
        return o
    out = {"commit": cm, "periodo": par_comune["periodo"], "settimane": len(righe), "tetto": info_tetto, "risultati": pulisci(ris), "rischio_stop": rischio,
           "confronto": confr, "esame_riferimento": esami["R"], "esito": esito}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=b.conv))
    for nome in ("R", "A", "B"):
        p = ris[nome][PRINCIPALE]
        log(f"{nome} {esito.get(nome, 'rif')} comp {p['rendimento_composto']:+.2f} annuo {p['annuo_composto']:+.3f} disc {p['discesa_fine_settimana']:.3f}/{p['discesa_dentro_caso_peggiore']:.3f} "
            f"stop {p['stop_scatti']}/{ris[nome]['174_piu_3_giorni']['stop_scatti']} liq {p['liquidazioni_1pc']}/{p['liquidazioni_2_5pc']} "
            f"rischio52 {rischio[nome]['quota_complete']:.2f}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


if __name__ == "__main__":
    sys.exit(main())
