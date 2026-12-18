"""Prova 98: la prova 91 senza sguardo nel futuro (uscita con la data dei conti del collega stimata solo dal passato).
Regole: REGOLE.md; letture: VERIFICA.md. Il codice della 91 si importa e non si modifica: qui cambiano l'uscita, le varianti, lo sconto (N=17) e il registro.

    python3 -m stock.ricerca.prova_098.prova            # 6 varianti, registrate in varianti.csv (solo aggiunta)
    python3 -m stock.ricerca.prova_098.prova --prova    # come sopra senza registrare
    python3 -m stock.ricerca.prova_098.prova --poche    # solo per provare: 20 estrazioni del controllo, senza registrare

Periodo di sviluppo: nessun dato dopo il 31/12/2024 (stock/VAULT.md). Seme 7 (controllo a caso).
"""
from __future__ import annotations

import csv
import json
import sys
import traceback
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

from stock.ricerca import vault
from stock.ricerca.contanti import contanti_giornalieri
from stock.ricerca.prova_001 import esame as E
from stock.ricerca.prova_091 import prova as P

QUI = Path(__file__).parent
RIS = QUI / "risultati"
REGISTRO = QUI / "varianti.csv"
COMMIT_REGOLE = "(da REGOLE.md del 18/12/2026)"
N_SCONTO = 17
N_ALTRI = {"N=6": 6, "N=88": 88}
P.N_SCONTO, P.N_ALTRI = N_SCONTO, N_ALTRI          # lo sconto della 91 e' una variabile del suo modulo: qui N=17
SEME, N_CASO = P.SEME, P.N_CASO
RIPIEGO = 10                                        # ultimo giorno tenuto R+10 (come la 91 V5: 5 giorni = R+5)
SCALA = P.SCALA
# tipo di stima, giorni di borsa fra l'ultimo giorno tenuto e il giorno stimato (parentesi delle regole, VERIFICA.md 1), ripiego
VAR = {"V1": ("anno", 2, True), "V2": ("anno", 1, True), "V3": ("trim", 2, True), "V4": (None, 0, True), "V5": ("anno", 2, False), "V6": ("anno", 2, True)}
VARIANTI = {"V1": "S_anno, uscita alla chiusura di stima-2, T=5%, ripiego R+10", "V2": "S_anno, uscita alla chiusura di stima-1 (margine 0), T=5%, ripiego R+10",
            "V3": "S_trim (ultimo 2.02 + 91 giorni), margine 2, T=5%, ripiego R+10", "V4": "tenuta fissa 10 giorni, nessuna data, T=5%",
            "V5": "come la 1 senza ripiego (senza stima il collega non entra)", "V6": "controllo a caso: come la 1, colleghi di un altro settore SIC3, 1000 estrazioni, seme 7"}
COLONNE = ["ora_utc", "prova", "variante", "parametri", "impronta_parametri", "scala_di_tempo", "commit", "commit_regole", "seme", "giorni", "operazioni",
           "sharpe_oltre_contanti", "annuo_composto_oltre_contanti", "annuo_composto_conto", "discesa_max", "t_robusto", "prob_sconto17", "prob_N6", "prob_N88",
           "prob_battere_spy", "prob_battere_spy_con_sconto", "anni_non_positivi", "esito", "note"]


# ------------------------------------------------------------------ stime della data dei conti del collega (solo dati fino a R)
def stima_reazione(M, j: int, R: int, e: int, tipo: str):
    """Riga di borsa stimata della reazione ai prossimi conti del collega j, con i soli comunicati con reazione <= R. None se manca."""
    rd = M.rea[M.cik[j]][0]
    dR = M.date[R]
    k = int(np.searchsorted(rd, dR, side="right"))
    passati = rd[:k]
    if len(passati) == 0:
        return None
    if tipo == "anno":
        dist = (dR - passati).astype(int)
        ok = np.where((dist >= 305) & (dist <= 425))[0]
        if len(ok) == 0:
            return None
        i = min(ok, key=lambda q: (abs(int(dist[q]) - 365), -int(dist[q])))        # il piu' vicino a R-365; a parita' il piu' vecchio
        data = passati[i] + np.timedelta64(365, "D")
    else:
        data = passati[-1] + np.timedelta64(91, "D")
    S = int(np.searchsorted(M.date, data, side="left"))
    return None if S < e else S


def ultimo_giorno(M, j: int, R: int, e: int, var: str):
    """(ultimo giorno tenuto o None se il collega non entra, stima o None)."""
    tipo, off, ripiego = VAR[var]
    S = stima_reazione(M, j, R, e, tipo) if tipo else None
    if S is not None:
        x = min(S - off, e + P.TENUTA_MAX - 1)
    elif ripiego:
        x = e + RIPIEGO - 1
    else:
        return None, None
    x = min(x, int(M.ultimo[j]), M.n - 1)
    return (x if x >= e else None), S


def colleghi98(M, ev: dict, var: str, dire: int, settore: str | None = None) -> list:
    """[(colonna, ultimo giorno tenuto, riga vera della reazione del collega o None, stima o None)]. La riga vera non decide niente: serve al rapporto."""
    R, e = ev["R"], ev["e"]
    sec = settore if settore is not None else ev["sic3"]
    if sec is None:
        return []
    membri = M.sic_membri.get((ev["mese"], sec), [])
    if settore is None and len(membri) < P.MIN_SETTORE:
        return []
    out = []
    for j, prox in P.non_ancora_usciti(M, membri, R, ev["cik"], e):
        if dire < 0 and not M.vendibile.get(j, False):
            continue
        x, S = ultimo_giorno(M, j, R, e, var)
        if x is None:
            continue
        out.append((j, x, prox, S))
    return out


def intervalli98(M, evs, var, rng=None, dettaglio=False):
    ci, ei, xi, wi, info, pos = [], [], [], [], [], []
    saltati = 0
    for k, ev in enumerate(evs):
        dire = 1 if ev["A"] > 0 else -1
        if rng is None:
            col = colleghi98(M, ev, var, dire)
        else:
            col = []
            altri = [s for s in M.settori_mese.get(ev["mese"], []) if s != ev["sic3"]]
            for _ in range(P.MAX_RIPESCA):
                if not altri:
                    break
                s = altri[int(rng.integers(0, len(altri)))]
                col = colleghi98(M, ev, var, dire, settore=s)
                if col:
                    break
            if not col:
                saltati += 1
        if not col:
            info.append({"evento": k, "n": 0, "lordo_eta": None})
            continue
        w = dire * P.PESO_EVENTO / len(col)
        lordo = np.zeros(P.TENUTA_MAX) if dettaglio else None
        for j, x, prox, S in col:
            ci.append(j); ei.append(ev["e"]); xi.append(x); wi.append(w)
            if dettaglio:
                a, b = ev["e"], x
                r = M.RET[a:b + 1, j].copy(); r[0] = M.ENTRY[a, j]
                s = M.RET[a:b + 1, M.spy].copy(); s[0] = M.ENTRY[a, M.spy]
                lordo[:len(r)] += w * (r - s)
                ecc = float(np.prod(1 + r) - np.prod(1 + s))                      # rendimento del collega meno SPY, entrata-uscita
                pos.append({"evento": k, "anno": int(M.cal[ev["R"]].year), "col": j, "e": a, "x": b, "prox": prox, "S": S, "dire": dire,
                            "prima": prox is not None and prox <= b, "eccesso_segno": dire * ecc})
        info.append({"evento": k, "n": len(col), "lordo_eta": lordo})
    return np.array(ci, int), np.array(ei, int), np.array(xi, int), np.array(wi, float), info, saltati, pos


# ------------------------------------------------------------------ registro
def riga_da(nome, par, r, ops, seme="nessuno", errore=None, controllo=False, note="") -> dict:
    base = {"ora_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"), "prova": 98, "variante": nome, "parametri": json.dumps(par, ensure_ascii=False),
            "impronta_parametri": P.impronta(par), "scala_di_tempo": SCALA, "commit": P.commit(), "commit_regole": COMMIT_REGOLE, "seme": seme}
    if r is None:
        return {**base, "esito": "FALLITA", "note": (errore or "")[:300]}
    f = P._f
    riga = {**base, "giorni": r["giorni"], "operazioni": ops, "sharpe_oltre_contanti": f(r["sharpe"]), "annuo_composto_oltre_contanti": f(r["annuo_composto_oltre"]),
            "annuo_composto_conto": f(r["annuo_composto_conto"]), "discesa_max": f(r["discesa_max"]), "t_robusto": f(r["t_robusto"]),
            "prob_sconto17": f(r["prob_sconto11"]), "prob_N6": f(r["prob_altri_N"]["N=6"]), "prob_N88": f(r["prob_altri_N"]["N=88"]),
            "prob_battere_spy": f(r["prob_battere_spy"]), "prob_battere_spy_con_sconto": f(r.get("prob_battere_spy_con_sconto", float("nan"))),
            "anni_non_positivi": ",".join(map(str, r["anni_non_positivi"]))}
    riga["esito"] = "controllo (non si giudica)" if controllo else ("passa esame" if r["passa"] else "non promettente")
    riga["note"] = "; ".join(r["motivi"]) + (" | " + note if note else "")
    return riga


def registra(riga: dict) -> None:
    RIS.mkdir(exist_ok=True)
    for f in (REGISTRO, RIS / "varianti.csv"):
        nuovo = not f.exists()
        with f.open("a", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, fieldnames=COLONNE)
            if nuovo:
                w.writeheader()
            w.writerow({k: riga.get(k, "") for k in COLONNE})


# ------------------------------------------------------------------ principale
def principale(registrare: bool = True, n_caso: int = N_CASO):
    RIS.mkdir(exist_ok=True)
    M = P.Mondo()
    cal, n = M.cal, M.n
    c_all = contanti_giornalieri(cal)
    vault.controlla_serie(c_all)
    c = c_all.to_numpy(float)
    c_s = c_all.iloc[1:]
    spy_s = pd.Series(M.RET[1:, M.spy], index=cal[1:])
    ev5 = P.eventi(M, 0.05)
    sim, inte, errori, posiz = {}, {}, {}, {}
    for v in ("V1", "V2", "V3", "V4", "V5"):
        try:
            ci, ei, xi, wi, info, _, pos = intervalli98(M, ev5, v, dettaglio=True)
            inte[v] = (ev5, ci, ei, xi, wi, info); posiz[v] = pd.DataFrame(pos)
            sim[v] = simula(M, ci, ei, xi, wi, c)
            sim[v + "_p0"] = simula(M, ci, ei, xi, wi, c, prest=(0.0, 0.0))
            sim[v + "_p3"] = simula(M, ci, ei, xi, wi, c, prest=(0.03, 0.01))
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    fin = [v for v in ("V1", "V2", "V3", "V4", "V5") if v in sim]
    caso = None
    try:
        rng = np.random.default_rng(SEME)
        sh_caso = np.empty(n_caso); saltati_tot = 0
        for q in range(n_caso):
            ci, ei, xi, wi, _, salt, _p = intervalli98(M, ev5, "V6", rng=rng)
            saltati_tot += salt
            sh_caso[q] = E.sharpe(simula(M, ci, ei, xi, wi, c)["x"] - c_s)
        sh = {v: E.sharpe(sim[v]["x"] - c_s) for v in fin}
        caso = {"mediana": float(np.median(sh_caso)), "p5": float(np.percentile(sh_caso, 5)), "p95": float(np.percentile(sh_caso, 95)), "min": float(sh_caso.min()),
                "max": float(sh_caso.max()), "sharpe": sh, "rango": {v: float((sh_caso < s).mean()) for v, s in sh.items()},
                "estrazioni": n_caso, "eventi_saltati_medi": saltati_tot / n_caso}
        pd.DataFrame({"sharpe_oltre_contanti": sh_caso}).to_csv(RIS / "controllo_a_caso.csv", index_label="estrazione")
    except Exception as e:
        errori["V6"] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    tutti = [{"sharpe": E.sharpe(sim[v]["x"] - c_s), "giorni": len(c_s)} for v in fin]
    ris = {}
    for v in fin:
        try:
            ris[v] = P.valuta(v, sim[v]["x"], c_s, spy_s, tutti, caso)
            ris[v]["motivi"] = [m.replace("N=11", f"N={N_SCONTO}") for m in ris[v]["motivi"]]
            ris[v]["controllo_sopra_p95"] = bool(caso and ris[v]["sharpe"] > caso["p95"])
        except Exception as e:
            errori[v] = f"{e!r} | {traceback.format_exc(limit=4)}".replace("\n", " | ")
    if ris:
        migliore = max(ris, key=lambda v: ris[v]["sharpe"])
        if not ris[migliore]["controllo_sopra_p95"]:
            ris[migliore]["motivi"].append(f"la migliore fra 1 e 5 ({migliore}) non supera il 95 percentile del controllo ({ris[migliore]['sharpe']:.2f} contro {caso['p95'] if caso else float('nan'):.2f})")
        for v in ris:
            ris[v]["passa"] = not ris[v]["motivi"]
    # ----- accanto, senza giudicare
    ev_info, accanto = {}, {}
    for v in fin:
        evs, ci, ei, xi, wi, info = inte[v]
        righe = []
        for ev, inf in zip(evs, info):
            righe.append({"anno": int(cal[ev["R"]].year), "sic3": ev["sic3"], "R": str(cal[ev["R"]].date()), "A": ev["A"], "n_colleghi": inf["n"],
                          "lordo": float(inf["lordo_eta"].sum()) if inf["lordo_eta"] is not None else 0.0,
                          "lordo_3gg": float(inf["lordo_eta"][:3].sum()) if inf["lordo_eta"] is not None else 0.0})
        d = pd.DataFrame(righe); d.to_csv(RIS / f"eventi_{v}.csv", index=False)
        ent = d[d["n_colleghi"] > 0]
        ev_info[v] = {"eventi_con_soglia": len(d), "eventi_con_colleghi": len(ent), "colleghi_medio": float(ent["n_colleghi"].mean()) if len(ent) else float("nan"),
                      "eventi_per_anno": ent.groupby("anno").size().to_dict(), "lordo_medio_per_evento": float(ent["lordo"].mean()) if len(ent) else float("nan"),
                      "quota_lordo_primi3giorni": float(ent["lordo_3gg"].sum() / ent["lordo"].sum()) if len(ent) and ent["lordo"].sum() != 0 else float("nan"),
                      "costo_reale_annuo": float(sim[v]["costo"].mean() * P.GIORNI), "prestito_reale_annuo": float(sim[v]["prestito"].mean() * P.GIORNI),
                      "lordo_reale_annuo": float(sim[v]["g"].mean() * P.GIORNI), "giorni_tetto": sim[v]["giorni_tetto"], "giorni_conflitto": sim[v]["giorni_conflitto"],
                      "ordini": sim[v]["ordini"]}
        ps = posiz[v]
        if len(ps):
            ps.to_csv(RIS / f"posizioni_{v}.csv", index=False)
            ha = ps[ps["S"].notna() & ps["prox"].notna()]
            err = (ha["prox"] - ha["S"]).astype(float)
            pr = ps[ps["prima"]]; dopo = ps[~ps["prima"]]
            accanto[v] = {"posizioni": len(ps), "con_stima": int(ps["S"].notna().sum()), "con_stima_e_data_vera": len(ha),
                          "quota_conto_vero_prima_dell_uscita": float(ps["prima"].mean()), "guadagno_medio_di_chi_lo_subisce": float(pr["eccesso_segno"].mean()) if len(pr) else float("nan"),
                          "guadagno_medio_degli_altri": float(dopo["eccesso_segno"].mean()) if len(dopo) else float("nan"),
                          "errore_medio_giorni": float(err.mean()) if len(err) else float("nan"), "errore_assoluto_medio_giorni": float(err.abs().mean()) if len(err) else float("nan"),
                          "errore_mediano_giorni": float(err.median()) if len(err) else float("nan"), "quota_errore_entro_2_giorni": float((err.abs() <= 2).mean()) if len(err) else float("nan"),
                          "colleghi_per_anno": ps.groupby("anno").size().to_dict()}
    per = {}
    for v in fin:
        x = sim[v]["x"]
        per[v] = {"2016_2019": P.sotto_periodo(x, c_s, spy_s, "2016-01-01", "2019-12-31"), "2020_2024": P.sotto_periodo(x, c_s, spy_s, "2020-01-01", "2024-12-31"),
                  "prestito": {lab: {"sharpe": E.esame(sim[k]["x"], spy_s, contanti=c_s)["misure"]["sharpe"]} for lab, k in (("0%/0%", v + "_p0"), ("2%/1% (regola)", v), ("3%/1%", v + "_p3"))}}
    ser = pd.DataFrame(index=cal[1:])
    for v in fin:
        ser[f"conto_{v}"] = sim[v]["x"]; ser[f"oltre_contanti_{v}"] = sim[v]["x"] - c_s
    ser["SPY_tenuto_conto"] = spy_s; ser["SPY_tenuto_oltre_contanti"] = spy_s - c_s; ser["contanti"] = c_s
    vault.controlla_serie(ser)
    ser.to_csv(RIS / "rendimenti_giornalieri.csv", index_label="data")
    scrivi_controllo(M, ev5, inte, ev_info, accanto, caso)
    (RIS / "varianti.json").write_text(json.dumps({"risultati": ris, "caso": caso, "eventi": ev_info, "accanto": accanto, "periodi_e_prestito": per, "errori": errori},
                                                   indent=1, ensure_ascii=False, default=str), encoding="utf-8")
    for v in VARIANTI:
        par = {"descrizione": VARIANTI[v], "tipo_stima": VAR[v][0], "uscita_prima_della_stima": VAR[v][1], "ripiego": VAR[v][2] and f"R+{RIPIEGO}", "costo_lato": P.LATO,
               "scarto_titoli": P.SLIP_T, "scarto_spy": P.SLIP_S, "sec_vendite": P.SEC, "prestito_titoli": P.PREST_T, "prestito_spy": P.PREST_S, "peso_evento": P.PESO_EVENTO,
               "tenuta_max": P.TENUTA_MAX, "N_sconto": N_SCONTO, "seme": SEME}
        if v == "V6":
            if caso is None:
                if registrare:
                    registra(riga_da(v, par, None, 0, errore=errori.get("V6", "?")))
                continue
            nan = float("nan")
            rg = {"giorni": len(c_s), "sharpe": caso["mediana"], "annuo_composto_oltre": nan, "annuo_composto_conto": nan, "discesa_max": nan, "t_robusto": nan, "prob_sconto11": nan,
                  "prob_altri_N": {"N=6": nan, "N=88": nan}, "prob_battere_spy": nan, "anni_non_positivi": [], "motivi": [], "passa": False}
            nota = (f"Sharpe mediano delle {n_caso} estrazioni; p5 {caso['p5']:.3f}; p95 {caso['p95']:.3f}; min {caso['min']:.3f}; max {caso['max']:.3f}; "
                    + "; ".join(f"{k} {caso['sharpe'][k]:.3f} rango {caso['rango'][k]:.3f}" for k in caso["sharpe"]))
            if registrare:
                registra(riga_da(v, par, rg, 0, seme=str(SEME), controllo=True, note=nota))
        elif v in ris:
            if registrare:
                registra(riga_da(v, par, ris[v], sim[v]["ordini"], note="prestito: " + "; ".join(f"{k} Sharpe {p['sharpe']:.2f}" for k, p in per[v]["prestito"].items())))
        elif registrare:
            registra(riga_da(v, par, None, 0, errore=errori.get(v, "?")))
    for v, rs in ris.items():
        print(f"{v}: sharpe {rs['sharpe']:.2f} annuo oltre {rs['annuo_composto_oltre']*100:.1f}% dd {rs['discesa_max']*100:.0f}% t {rs['t_robusto']:.2f} "
              f"p17 {rs['prob_sconto11']:.2f} spy {rs['prob_battere_spy']:.2f}/{rs['prob_battere_spy_con_sconto']:.2f} neg {rs['anni_non_positivi']} {'passa' if rs['passa'] else 'no'}")
    if ris:
        r0 = ris[next(iter(ris))]
        print(f"SPY: sharpe {r0['sharpe_spy']:.2f} annuo oltre {r0['annuo_composto_spy_oltre']*100:.1f}% dd {r0['discesa_spy']*100:.0f}%")
    if caso:
        print(f"caso ({n_caso}): mediana {caso['mediana']:.2f} p95 {caso['p95']:.2f} ranghi " + " ".join(f"{k} {r:.2f}" for k, r in caso["rango"].items()))
    for v, a in accanto.items():
        if v in ("V1", "V3"):
            print(f"{v}: conto vero prima dell'uscita {a['quota_conto_vero_prima_dell_uscita']*100:.0f}% (guadagno medio loro {a['guadagno_medio_di_chi_lo_subisce']*100:.2f}%, altri {a['guadagno_medio_degli_altri']*100:.2f}%); errore stima medio {a['errore_medio_giorni']:.1f} gg, assoluto {a['errore_assoluto_medio_giorni']:.1f}")
    print("errori", errori)


simula = P.simula


def scrivi_controllo(M, ev5, inte, ev_info, accanto, caso):
    u = pd.DataFrame(M.righe_universo, columns=["mese", "simbolo", "cik", "sic"])
    u = u[u["mese"] >= pd.Timestamp("2016-02-01")]
    giorni_mese = pd.Series(1, index=M.cal).groupby(M.cal.to_period("M").to_timestamp()).sum()
    u["g"] = u["mese"].map(giorni_mese).fillna(0)
    righe = ["# Controllo dei dati (prova 98)", "",
             f"* Quota azioni-giorno con CIK {float((u['g']*u['cik']).sum()/u['g'].sum())*100:.1f}%; con CIK e SIC {float((u['g']*u['sic']).sum()/u['g'].sum())*100:.1f}% (limite scritto: societa' quotate oggi, SIC di oggi).",
             f"* Calendario: {M.cal[0].date()} - {M.cal[-1].date()} ({M.n} giorni); ultimo giorno <= 31/12/2024: {bool(M.cal[-1] <= vault.FINE_SVILUPPO)}.",
             f"* Eventi con |A| >= 5%: {len(ev5)}.", "", "| variante | eventi con colleghi | colleghi medio | colleghi con stima | conto vero prima dell'uscita | errore medio stima (gg) | giorni tetto | ordini |", "|---|---|---|---|---|---|---|---|"]
    for v, d in ev_info.items():
        a = accanto.get(v, {})
        cs = a.get("con_stima", 0) / a["posizioni"] * 100 if a.get("posizioni") else float("nan")
        righe.append(f"| {v} | {d['eventi_con_colleghi']} su {d['eventi_con_soglia']} | {d['colleghi_medio']:.1f} | {cs:.0f}% | {a.get('quota_conto_vero_prima_dell_uscita', float('nan'))*100:.0f}% | "
                     f"{a.get('errore_medio_giorni', float('nan')):.1f} | {d['giorni_tetto']} | {d['ordini']} |")
    righe += ["", "Eventi con colleghi per anno: " + "; ".join(f"{v}: " + ", ".join(f"{k}:{c}" for k, c in d["eventi_per_anno"].items()) for v, d in ev_info.items())]
    if caso:
        righe.append(f"* Controllo a caso: {caso['estrazioni']} estrazioni, seme {SEME}, eventi saltati per estrazione: {caso['eventi_saltati_medi']:.1f}.")
    (RIS / "controllo_dati.md").write_text("\n".join(righe) + "\n", encoding="utf-8")


if __name__ == "__main__":
    poche = "--poche" in sys.argv
    principale(registrare=not ("--prova" in sys.argv or poche), n_caso=20 if poche else N_CASO)
