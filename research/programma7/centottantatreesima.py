"""Prova 183 (CENTOTTANTATREESIMA.md, regole a07dc9e): lo stop del conto di F5 al 300% guardato a fine settimana.
Base: la prova 174 (centosettantaquattresima.py), usata com'e': contesto, conta, rapporti_orari, metriche e la simula del riferimento.
Uso (dalla radice del repo):
  python3 -m research.programma7.centottantatreesima rif     # solo il ricalcolo del riferimento e il confronto con la tabella della 174
  python3 -m research.programma7.centottantatreesima         # tutto: riferimento, A, B, esame, confronto
Scrive in research/programma7/risultati_centottantatreesima/ e in research/trials/centottantatreesima.csv.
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

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_centottantatreesima"
RIS174 = QUI / "risultati_centosettantaquattresima"
SEME = 183
ID = "centottantatreesima"
MM = 1.5                      # F5 al 300%
H, SOGLIA_STOP, EMERGENZA = b.H, b.SOGLIA_STOP, 0.50
MARGINE, MARGINE_ALTO = b.MARGINE, b.MARGINE_ALTO
lun_ok = b.lun_ok


def simula183(ctx, righe, lunedi_giorni, G, d, m, modo, apertura):
    """Come b.simula (stessa costruzione), ma lo stop (-35% dal massimo, pavimento 65% del capitale della fase) si guarda solo
    alla chiusura della settimana (ora 167, domenica 24:00 UTC); modo 'B': in piu' emergenza a -50% dal massimo, ora per ora.
    Il massimo e' quello di tutte le ore. Ripartenza come la 174: primo lunedi' con data >= giorno dello stop + 3."""
    from research.programma6 import seconda as sc
    W5, costo = ctx["W5"], ctx["costo"]
    n = len(righe)
    lordo, fund, sp_n = d["lordo"].to_numpy(), d["funding"].to_numpy(), d["spese"].to_numpy()
    cap, massimo, cap_fase, fuori_fino = 1.0, 1.0, 1.0, -1
    capS, rit, spD, fuD = np.zeros(n + 1), np.zeros(n), np.zeros(n), np.zeros(n)
    X, Y = np.full((n, H + 1), np.nan), np.full((n, H + 1), np.nan)
    eventi, liq1, liq25, fuori = [], [], [], []
    gar = {"max": 0.0, "max_lunedi": None, "ore_sopra_100": 0, "prima_sopra_100": None, "esposizione_max": 0.0, "peso_moneta_max": 0.0,
           "settimane_peso_moneta_oltre_60": 0, "peso_moneta_max_lunedi": 0.0, "lunedi_oltre_60": 0}
    nuova = False
    for k in range(n):
        capS[k] = cap
        if k < fuori_fino:
            fuori.append(k)
            X[k, :] = cap
            Y[k, :] = cap
            continue
        if k == fuori_fino:
            cap_fase, massimo, nuova = cap, cap, True
        nz, C, Lo, Hi = G[k]
        w = W5[righe[k], nz] * m
        sp = apertura(k) if (nuova and k > 0) else sp_n[k]
        nuova = False
        Vc = 1 + (C - 1) @ w - sp
        peg = np.where(w > 0, Lo, Hi)
        Vw = 1 + (peg - 1) @ w - sp
        Pw = peg @ np.abs(w)
        l1 = np.flatnonzero(Vw <= MARGINE * Pw)
        l2 = np.flatnonzero(Vw <= MARGINE_ALTO * Pw)
        h_stop, tipo, run_max = None, None, massimo
        for h in range(H):
            v = cap * Vc[h]
            run_max = max(run_max, v)
            if modo == "B" and v <= EMERGENZA * run_max:
                h_stop, tipo = h, "emergenza -50% dentro la settimana"
                break
            if h == H - 1 and v <= max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase):
                h_stop, tipo = h, "fine settimana"
        last = H - 1 if h_stop is None else h_stop
        data_l = sc.data(int(lunedi_giorni[k]))
        if len(l1) and l1[0] <= last:
            liq1.append((data_l, int(l1[0]), float(Vw[l1[0]]), float(Pw[l1[0]])))
        if len(l2) and l2[0] <= last:
            liq25.append((data_l, int(l2[0])))
        X[k, 0], Y[k, 0] = cap, cap
        X[k, 1:last + 2] = cap * Vc[:last + 1]
        Y[k, 1:last + 2] = cap * Vw[:last + 1]
        aw = np.abs(w)
        val = C[:last + 1] * aw
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.where(Vc[:last + 1] > 0, val.sum(axis=1) / 5 / Vc[:last + 1], np.inf)
            esp = np.where(Vc[:last + 1] > 0, val.sum(axis=1) / Vc[:last + 1], np.inf)
            pm = np.where(Vc[:last + 1, None] > 0, val / Vc[:last + 1, None], np.inf).max(axis=1) if val.shape[1] else np.zeros(last + 1)
        gar["max"] = max(gar["max"], float(g.max()))
        gar["esposizione_max"] = max(gar["esposizione_max"], float(esp.max()))
        gar["peso_moneta_max"] = max(gar["peso_moneta_max"], float(pm.max()))
        gar["settimane_peso_moneta_oltre_60"] += int((pm > 0.60).any())
        pl = float(aw.max()) if len(aw) else 0.0
        gar["peso_moneta_max_lunedi"] = max(gar["peso_moneta_max_lunedi"], pl)
        gar["lunedi_oltre_60"] += int(pl > 0.60 + 1e-9)
        gar["max_lunedi"] = float(aw.sum() / 5)
        so = np.flatnonzero(g > 1.0)
        gar["ore_sopra_100"] += len(so)
        if len(so) and gar["prima_sopra_100"] is None:
            gar["prima_sopra_100"] = f"{data_l} ora {int(so[0])}"
        if h_stop is None:
            r = lordo[k] - sp - fund[k]
            spD[k], fuD[k] = sp, fund[k]
            rit[k] = r
            cap *= 1 + r
            massimo = max(run_max, cap)
        else:
            chius = float((aw * C[h_stop] * costo[nz]).sum())
            f = fund[k] * (h_stop + 1) / H
            r = (Vc[h_stop] - 1) - f - chius
            spD[k], fuD[k] = sp + chius, f
            rit[k] = r
            livello = max(SOGLIA_STOP * run_max, SOGLIA_STOP * cap_fase) if tipo == "fine settimana" else EMERGENZA * run_max
            valore_stop = cap * Vc[h_stop]
            cap *= 1 + r
            X[k, h_stop + 2:] = cap
            Y[k, h_stop + 2:] = cap
            D = int(lunedi_giorni[k]) + h_stop // 24
            tgt = lun_ok(D + 3)
            fuori_fino = int(np.searchsorted(lunedi_giorni, tgt, side="left"))
            eventi.append({"data": data_l, "ora": h_stop, "tipo": tipo, "valore_conto_allo_stop_su_capitale_lunedi": float(Vc[h_stop]),
                           "livello": float(livello), "sotto_il_livello_di": float(livello - valore_stop),
                           "pavimento_superato": bool(valore_stop < SOGLIA_STOP * cap_fase),
                           "riparte": sc.data(int(lunedi_giorni[fuori_fino])) if fuori_fino < n else "dopo la fine",
                           "settimane_fuori": int(min(fuori_fino, n) - k - 1), "conto_dopo": float(cap)})
    capS[n] = cap
    return {"capitale": capS, "rit": rit, "spese": spD, "funding": fuD, "eventi": eventi, "liq1": liq1, "liq25": liq25,
            "fuori": np.array(fuori, dtype=int), "X": X, "Y": Y, "garanzia": gar}


def nw_t(x: np.ndarray, lag: int = 4) -> float:
    """t della media con errore di Newey e West (4 ritardi, pesi di Bartlett)."""
    x = np.asarray(x, float)
    n = len(x)
    u = x - x.mean()
    s = (u * u).sum() / n
    for l in range(1, lag + 1):
        s += 2 * (1 - l / (lag + 1)) * (u[l:] * u[:-l]).sum() / n
    return float(x.mean() / np.sqrt(s / n))


def cluster_diff(r1: np.ndarray, r0: np.ndarray, tol: float = 1e-9):
    """Gruppi di settimane consecutive in cui le due serie differiscono; ritorna lista (inizio, fine incluso, contributo log)."""
    dif = np.abs(r1 - r0) > tol
    out, k = [], 0
    n = len(r1)
    while k < n:
        if dif[k]:
            j = k
            while j + 1 < n and dif[j + 1]:
                j += 1
            out.append((k, j, float(np.log1p(r1[k:j + 1]).sum() - np.log1p(r0[k:j + 1]).sum())))
            k = j + 1
        else:
            k += 1
    return out


def main(solo_rif: bool) -> int:
    from research.programma6 import asticella as ast, seconda as sc, sesta as se, terza as te
    from research.programma6 import cinquantaseiesima as cs
    from research.programma7 import prima as pr
    from research.src import prove
    RIS.mkdir(parents=True, exist_ok=True)
    t0 = time.time()
    cm = b.commit()
    log = lambda s: print(s, flush=True)
    ctx = b.contesto()
    ps, W5, simboli, costo = ctx["ps"], ctx["W5"], ctx["simboli"], ctx["costo"]
    lun_all = ps["lunedi"]
    righe = np.flatnonzero((lun_all >= se.INIZIO) & (lun_all < pr.FINE))
    nrow = int(righe[-1]) + 1
    assert len(righe) == 300 and righe[0] + 299 == righe[-1], len(righe)
    lg = lun_all[righe]
    anno = pd.to_datetime(lg * 86400, unit="s").year.to_numpy()
    log(f"[pronto] {time.time() - t0:.0f}s settimane {len(righe)} {sc.data(int(lg[0]))}..{sc.data(int(lg[-1]))} commit {cm}")

    tr = b.conta(ctx, MM, nrow)
    d = tr.iloc[righe[0]:nrow].copy()
    d.attrs["ordini"] = tr.attrs["ordini"]
    G, stc = b.rapporti_orari(ctx, righe, lg, anno)
    log(f"[ore] {time.time() - t0:.0f}s monete-settimana senza candele {stc['coppie']}/{stc['totale']}")
    ap_cache = {}

    def apertura(k):
        if k not in ap_cache:
            W2 = np.vstack([np.zeros(W5.shape[1]), W5[righe[k]] * MM])
            s, *_ = cs.spese_a_limite(W2, np.zeros_like(W2), np.array([lg[k], lg[k]]), simboli, costo, ore_di=ctx["ore"])
            ap_cache[k] = float(s[1])
        return ap_cache[k]

    netto_ns = d["netto"].to_numpy()
    # ---------- riferimento: la A della 174 con il codice della 174 ----------
    s_rif = b.simula(ctx, righe, lg, G, d, MM, True, "lunedi", apertura)
    ris_rif, w_rif = b.metriche(s_rif, lg, anno, netto_ns)
    vecchio = json.loads((RIS174 / "risultati.json").read_text())["risultati"]["A"]
    sv = pd.read_csv(RIS174 / "settimane_A.csv.gz", index_col=0)["netto"]
    dmax = float(np.abs(sv.to_numpy() - w_rif.to_numpy()).max()) if len(sv) == len(w_rif) else float("inf")
    conf = {"composto_oggi": ris_rif["rendimento_composto"], "composto_174": vecchio["rendimento_composto"],
            "annuo_oggi": ris_rif["annuo_composto"], "annuo_174": vecchio["annuo_composto"],
            "discesa_sett_oggi": ris_rif["discesa_fine_settimana"], "discesa_sett_174": vecchio["discesa_fine_settimana"],
            "discesa_caso_peggiore_oggi": ris_rif["discesa_dentro_caso_peggiore"], "discesa_caso_peggiore_174": vecchio["discesa_dentro_caso_peggiore"],
            "stop_oggi": [e["data"] for e in ris_rif["stop_eventi"]], "stop_174": [e["data"] for e in vecchio["stop_eventi"]],
            "liq1_oggi": ris_rif["liquidazioni_1pc"], "liq1_174": vecchio["liquidazioni_1pc"],
            "differenza_massima_settimana_per_settimana": dmax, "senza_candele": stc["coppie"], "ordini_oggi": d.attrs["ordini"],
            "ordini_174": vecchio.get("ordini"), "garanzia_max_oggi": ris_rif["garanzia"]["max"], "garanzia_max_174": vecchio["garanzia"]["max"]}
    (RIS / "confronto_riferimento.json").write_text(json.dumps(conf, indent=1, default=b.conv))
    log(f"[rif] composto {conf['composto_oggi']:+.4f} (174: {conf['composto_174']:+.4f}) differenza massima per settimana {dmax:.2e} stop {conf['stop_oggi']} (174 {conf['stop_174']})")
    if solo_rif:
        return 0

    # ---------- varianti ----------
    esiti_def, sett, ris, ser = {}, {"RIF": w_rif}, {"RIF": ris_rif}, {"RIF": s_rif}
    prove.registra(ID, "riferimento", {"m": MM, "stop": "-35% dal massimo ora per ora, pavimento 65%", "ripartenza": "primo lunedi' >= stop + 3 giorni",
                                       "spese": "a limite", "periodo": "2021-01-04..2026-10-04"}, "settimanale con candele a 1 ora", len(righe),
                   {k: ris_rif[k] for k in ("rendimento_composto", "annuo_composto", "discesa_fine_settimana", "discesa_dentro_caso_peggiore",
                                            "stop_scatti", "liquidazioni_1pc", "liquidazioni_2_5pc")} | {"differenza_con_174": dmax},
                   "riferimento", note="la A della 174 ricalcolata con il codice della 174", seme=SEME, commit=cm)
    for nome in ("A", "B"):
        tv = time.time()
        par = {"m": MM, "stop": "-35% dal massimo e pavimento 65%, guardato solo alla chiusura della settimana (ora 167)",
               "emergenza_dentro_la_settimana": "-50% dal massimo, ora per ora" if nome == "B" else "nessuna",
               "ripartenza": "primo lunedi' >= giorno dello stop + 3", "spese": "a limite", "margine": [MARGINE, MARGINE_ALTO], "periodo": "2021-01-04..2026-10-04"}
        try:
            s = simula183(ctx, righe, lg, G, d, MM, nome, apertura)
            r, w = b.metriche(s, lg, anno, netto_ns)
            sett[nome], ris[nome], ser[nome] = w, r, s
            w.rename("netto").to_csv(RIS / f"settimane_{nome}.csv.gz")
            pd.DataFrame({"lunedi": lg, "capitale_inizio_settimana": s["capitale"][:-1], "rendimento": s["rit"], "spese": s["spese"], "funding": s["funding"]}
                         ).to_csv(RIS / f"ore_{nome}.csv.gz", index=False)
            log(f"[{nome}] {time.time() - tv:.0f}s composto {r['rendimento_composto']:+.3f} stop {r['stop_scatti']} liq {r['liquidazioni_1pc']}/{r['liquidazioni_2_5pc']}")
        except Exception as e:                       # una variante fallita si registra lo stesso
            prove.registra(ID, nome, par, "settimanale con candele a 1 ora", len(righe), {"errore": repr(e)}, "fallita", note=traceback.format_exc()[-400:],
                           seme=SEME, commit=cm)
            log(f"[{nome}] FALLITA {e!r}")
            raise

    # ---------- esame in vigore ----------
    def mis(nome):
        r = ris[nome]
        return {**te.numeri_settimana(sett[nome]), "annuo": r["annuo_composto"], "per_anno": r["per_anno_composto"]}
    ex = ast.esame({"183 A": sett["A"], "183 B": sett["B"]}, {"183 A": mis("A"), "183 B": mis("B")})
    (RIS / "esame.json").write_text(json.dumps({k: v for k, v in ex.items() if k != "gruppi"}, indent=1, default=b.conv))
    esami = {"A": ex["candidate"]["183 A"], "B": ex["candidate"]["183 B"]}

    # ---------- contro il riferimento ----------
    rr = s_rif["rit"]
    i22 = int(np.searchsorted(lg, se_giorno_2022(sc)))
    confr = {}
    for nome in ("A", "B"):
        rv = ser[nome]["rit"]
        diff = rv - rr
        cl = cluster_diff(rv, rr)
        # episodio piu' grande = il gruppo di settimane con piu' contributo (in valore assoluto) alla differenza del composto in log
        if cl:
            ep = max(cl, key=lambda c: abs(c[2]))
            rv2, rr2 = rv.copy(), rr.copy()
            rv2[ep[0]:ep[1] + 1] = 0.0
            rr2[ep[0]:ep[1] + 1] = 0.0
            senza = {"episodio": [sc.data(int(lg[ep[0]])), sc.data(int(lg[ep[1]])), ep[2]],
                     "composto_variante_senza_episodio": float(np.prod(1 + rv2) - 1), "composto_riferimento_senza_episodio": float(np.prod(1 + rr2) - 1)}
            senza["resta_sopra_il_riferimento"] = senza["composto_variante_senza_episodio"] > senza["composto_riferimento_senza_episodio"]
        else:
            senza = {"episodio": None, "resta_sopra_il_riferimento": False}
        comp = lambda x, a=0: float(np.prod(1 + x[a:]) - 1)
        anni_22 = (len(rv) - i22) * 7 / 365.25
        confr[nome] = {
            "composto": comp(rv), "composto_riferimento": comp(rr), "annuo": ris[nome]["annuo_composto"], "annuo_riferimento": ris_rif["annuo_composto"],
            "composto_dal_2022-01-03": comp(rv, i22), "composto_riferimento_dal_2022-01-03": comp(rr, i22),
            "annuo_dal_2022-01-03": float((1 + comp(rv, i22)) ** (1 / anni_22) - 1), "annuo_riferimento_dal_2022-01-03": float((1 + comp(rr, i22)) ** (1 / anni_22) - 1),
            "t_robusto_differenza_settimanale": nw_t(diff), "media_differenza_settimanale": float(diff.mean()),
            "gruppi_di_differenza": [(sc.data(int(lg[a])), sc.data(int(lg[c])), v) for a, c, v in cl],
            "senza_episodio_piu_grande": senza,
            "rende_piu_del_riferimento": comp(rv) > comp(rr),
            "zero_liquidazioni_1pc": ris[nome]["liquidazioni_1pc"] == 0, "zero_liquidazioni_2_5pc": ris[nome]["liquidazioni_2_5pc"] == 0,
            "liquidazioni_riferimento_1pc_2_5pc": [ris_rif["liquidazioni_1pc"], ris_rif["liquidazioni_2_5pc"]]}
        c = confr[nome]
        c["promettente_secondo_la_condizione"] = bool(c["rende_piu_del_riferimento"] and c["zero_liquidazioni_1pc"] and c["zero_liquidazioni_2_5pc"]
                                                     and senza.get("resta_sopra_il_riferimento", False))
        iv = esami[nome]["in_vigore"]
        misure = {k: ris[nome][k] for k in ("rendimento_composto", "annuo_composto", "per_anno_composto", "discesa_fine_settimana", "discesa_fine_giorno",
                                            "discesa_dentro_chiusure_orarie", "discesa_dentro_caso_peggiore", "stop_scatti", "liquidazioni_1pc",
                                            "liquidazioni_2_5pc", "settimane_fuori")}
        misure |= {"t": ris[nome]["settimanale_da_equity"]["t"], "esame_in_vigore": {"esito": iv["esito"], "probabilita": iv["probabilita"], "t": iv["t"]},
                   "confronto": {k: c[k] for k in ("rende_piu_del_riferimento", "t_robusto_differenza_settimanale", "promettente_secondo_la_condizione")},
                   "resta_senza_episodio_piu_grande": senza.get("resta_sopra_il_riferimento")}
        esiti_def[nome] = "promettente" if c["promettente_secondo_la_condizione"] else "non promettente"
        prove.registra(ID, nome, {"m": MM, "stop": "-35% e pavimento 65% solo a fine settimana", "emergenza": "-50% ora per ora" if nome == "B" else "nessuna",
                                  "ripartenza": "primo lunedi' >= stop + 3 giorni", "spese": "a limite"}, "settimanale con candele a 1 ora", len(righe),
                       misure, esiti_def[nome], seme=SEME, commit=cm)
    out = {"commit": cm, "riferimento": ris_rif, "A": ris["A"], "B": ris["B"], "confronto": confr, "esami": esami, "esiti": esiti_def, "candele_a_1_ora": stc,
           "confronto_riferimento_con_174": conf}
    (RIS / "risultati.json").write_text(json.dumps(out, indent=1, default=b.conv))
    for nome in ("A", "B"):
        r, c = ris[nome], confr[nome]
        iv = esami[nome]["in_vigore"]
        log(f"{nome} {esiti_def[nome]} comp {r['rendimento_composto']:+.2f} (rif {ris_rif['rendimento_composto']:+.2f}) annuo {r['annuo_composto']:+.3f} "
            f"disc {r['discesa_fine_settimana']:.3f}/{r['discesa_dentro_caso_peggiore']:.3f} t {iv['t']:.2f} p {iv['probabilita']:.2f} stop {r['stop_scatti']} "
            f"liq {r['liquidazioni_1pc']}/{r['liquidazioni_2_5pc']} senza-episodio {c['senza_episodio_piu_grande'].get('resta_sopra_il_riferimento')}")
    log(f"FINITA {time.time() - t0:.0f}s")
    return 0


def se_giorno_2022(sc) -> int:
    return sc.giorno(2022, 1, 3)


if __name__ == "__main__":
    sys.exit(main(len(sys.argv) > 1 and sys.argv[1] == "rif"))
