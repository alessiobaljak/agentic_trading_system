"""Prova 273 sul periodo chiuso (DUECENTOSETTANTATREESIMA.md, sezione «Il periodo chiuso, aperto per decisione del proprietario», regole 23efee6).
Importa il codice della 273 cosi' com'e' (`duecentosettantatreesima.py`): stesso motore, stesse spese, stessa regola A. Qui solo: a = 3 e a = 2 con
nessuno stop (indici 5 e 4 di AV, b = 0), contro G1 com'e' (nessuna uscita).

Due opzioni:
  sviluppo  (python3 -m research.programma7.duecentosettantatreesima_chiuso sviluppo)
      rifa' a = 3 e a = 2 senza stop sul 2021-01-04..2024-12-29 con il pannello dello sviluppo e controlla ×52,4 e ×11,8 (composto +51,41 e +10,84 della
      mappa) e G1 com'e' (base_G1 della 257 byte per byte).
  chiuso    (python3 -m research.programma7.duecentosettantatreesima_chiuso chiuso)
      chiama PRIMA `vault._deve_essere_aperto(273)` e solo dopo legge pannello (`vault.pannello_aperto(273)`) e ore (`vault.ore_aperte(273, simbolo)`).
      Il motore parte dal 4 gennaio 2021 (lo stato del conto e i pesi dipendono dal passato) e le serie si leggono dal 30 dicembre 2024 (giorno 20087),
      con il capitale riportato a 1 come `serie_in_avanti`. L'ultimo giorno e' l'ultimo giorno del pannello in cui ogni moneta tenuta da G1 ha tutte le 24
      candele a 1 ora; i giorni dopo si tagliano.
"""
from __future__ import annotations

import gzip
import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantasettesima as m7
from research.programma7 import duecentocinquantottesima as m8
from research.programma7 import duecentosettantatreesima as m73

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentosettantatreesima_chiuso"
ID = "duecentosettantatreesima_chiuso"
PROVA = 273
SEME = 273
GIORNO_INIZIO_CHIUSO = 20087          # 30 dicembre 2024 (dall'epoca)
VARIANTI = {"G1_com_e": (0, 0), "a3_senza_stop": (5, 0), "a2_senza_stop": (4, 0)}   # indici di AV: 5 = 3 sigma, 4 = 2 sigma


def contesto_aperto(fine=None):
    """Come `duecentocinquantasettesima.contesto` (G1 e G11, senza F5) ma con pannello e ore del periodo aperto, giorni da INIZIO a `fine` compreso.
    Prima si controlla l'apertura scritta."""
    from research.programma6 import cinquantaseiesima as cs, ottava as ot, seconda as sc, sesta as se, terza as te
    from research.programma6 import ventiquattresima as vq
    from research.programma7 import prima as pr
    from research.src import vault
    vault._deve_essere_aperto(PROVA)
    pan = vault.pannello_aperto(PROVA)
    ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)
    cache = {}

    def ore(s):
        if s not in cache:
            cache[s] = vault.ore_aperte(PROVA, s)
        return cache[s]

    simboli = pan["simboli"]
    costo = sc.costi_moneta(simboli)
    if fine is None:
        fine = min(int(pan["t0"]) + int(pan["close"].shape[0]) - 1, int(ps["lunedi"][-1]) + 6)
    giorni = np.arange(se.INIZIO, fine + 1, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W1 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    return {"pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "giorni": giorni, "W": {"G1": W1}, "R": R, "F": F}


def ultimo_giorno_completo(cx):
    """L'ultimo giorno in cui ogni moneta tenuta da G1 ha tutte le 24 candele a 1 ora (None se nessuno)."""
    giorni, W, simboli, ore = cx["giorni"], cx["W"]["G1"], cx["simboli"], cx["ore"]
    ultimo = None
    for k in range(len(giorni) - 1, -1, -1):
        ok = True
        for j in np.flatnonzero(W[k] != 0):
            b = ore(simboli[j])
            h = np.arange(int(giorni[k]) * 24, int(giorni[k]) * 24 + 24)
            if b.empty or not np.isfinite(b["close"].reindex(h).to_numpy(float)).all():
                ok = False
                break
        if ok:
            ultimo = int(giorni[k])
            break
    return ultimo


def solo_giorno(cx, P, T, i0_giorno):
    """Opzione «esteso» (regola della 258 sul periodo chiuso, nota abb7d19): dai giorni da `i0_giorno` in poi, la moneta tenuta senza tutte le 24 chiusure a 1 ora
    quel giorno si tratta con il solo giorno (rapporti 1 fino alle 23, chiusura = 1 + rendimento del giorno) e non puo' uscire (come la 272). Ritorna il conto."""
    R0 = np.nan_to_num(cx["R"])
    giorni, simboli, ore = cx["giorni"], cx["simboli"], cx["ore"]
    n_tot = n_solo = 0
    for k in range(len(giorni)):
        if int(giorni[k]) < i0_giorno:
            continue
        nz = P["nz"][k]
        h = np.arange(int(giorni[k]) * 24, int(giorni[k]) * 24 + 24)
        for q, j in enumerate(nz):
            n_tot += 1
            b = ore(simboli[j])
            if (not b.empty) and np.isfinite(b["close"].reindex(h).to_numpy(float)).all() and np.isfinite(b["open"].reindex(h[:1]).to_numpy(float)).all():
                continue
            n_solo += 1
            P["C"][k][:23, q] = 1.0
            P["C"][k][23, q] = 1 + R0[k, j]
            T[k]["hi"][:, q] = P["C"][k][:, q]
            T[k]["lo"][:, q] = P["C"][k][:, q]
            T[k]["senza_candele"][q] = True
        w = P["w"][k]
        lungo = w > 0
        T[k]["fav"] = np.where(lungo[None, :], T[k]["hi"] - 1, 1 - T[k]["lo"])
        T[k]["adv"] = np.where(lungo[None, :], T[k]["lo"] - 1, 1 - T[k]["hi"])
    return {"monete_giorno_tenute": n_tot, "monete_giorno_con_solo_il_giorno": n_solo}


def calcola(cx, i0_giorno, esteso=False):
    """Le tre serie (G1 com'e', a=3, a=2, senza stop) nel motore della 273; ritorna anche il periodo intero per i controlli."""
    from research.programma6 import cinquantunesima as cu
    P = m7.periodi_G(cx, "G1")
    giorni = cx["giorni"]
    pan = cx["pan"]
    idx = giorni - pan["t0"]
    T = m73.costruisci_tabelle(cx, P)
    conto_solo = solo_giorno(cx, P, T, i0_giorno) if esteso else None
    D = cu.variazioni(cx["W"]["G1"] * m7.MM, cx["R"])
    costi = m73.Costi(cx)
    sig, vx, fp = m73.livello_dati(pan["close"], pan["quote_volume"], pan["funding"], idx)
    m73.tabelle_A(T, P, sig)
    day0, costo = P["day0"], P["costo"]
    out = {}
    for nome, (a, b) in VARIANTI.items():
        if a == 0:
            esc = lambda *x: None
        else:
            esc = m73.esc_A(T, None, lambda g, a=a, b=b: (a, b), day0, costo)
        out[nome] = m73.simula5(P, T, cx, D, costi, esc)
    out["_conto_solo_giorno"] = conto_solo
    return P, out


def sviluppo() -> int:
    from research.src import prove
    t0 = time.time()
    cm = m7.commit()
    cx = m7.contesto()
    P, s = calcola(cx, None)
    s.pop("_conto_solo_giorno")
    giorni = cx["giorni"]
    ris = {n: float(x["E"][-1] - 1) for n, x in s.items()}
    rg0 = s["G1_com_e"]["E"] / np.concatenate([[1.0], s["G1_com_e"]["E"][:-1]]) - 1
    with gzip.open(m7.RIS / "base_G1.csv.gz", "rb") as f:
        ok0 = bool(f.read() == m73.csv_bytes(giorni, rg0, s["G1_com_e"]["E"]))
    att = {"a3_senza_stop": 51.41144315089328, "a2_senza_stop": 10.844952934009893}
    ok = {n: bool(abs(ris[n] - att[n]) < 1e-9) for n in att}
    par = {"composto": ris, "moltiplicatori": {n: 1 + v for n, v in ris.items()}, "atteso_mappa_273": att, "tornano": ok, "G1_com_e_uguale_base_257_byte_per_byte": ok0, "giorni": len(giorni)}
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "controllo_sviluppo.json").write_text(json.dumps(par, indent=1))
    prove.registra(ID, "controllo_sviluppo", {"controllo": "a=3 e a=2 senza stop sul 2021-2024 contro la mappa della 273 (+51,41 e +10,84)"}, "giornaliera con candele a 1 ora", len(giorni), par,
                   "tornano" if (all(ok.values()) and ok0) else "NON tornano", note="controllo prima dell'apertura, non variante", seme=SEME, commit=cm)
    print(json.dumps(par, indent=1), f"{time.time() - t0:.0f}s")
    return 0 if (all(ok.values()) and ok0) else 1


def chiuso(esteso=False) -> int:
    from research.programma6 import asticella as ast
    from research.src import prove, vault
    vault._deve_essere_aperto(PROVA)                      # prima di ogni lettura
    t0 = time.time()
    cm = m7.commit()
    cx = contesto_aperto()                                 # fino all'ultimo giorno del pannello; si taglia sotto
    fine_pan = int(cx["giorni"][-1])
    D = fine_pan if esteso else ultimo_giorno_completo(cx)
    if D is None or D < GIORNO_INIZIO_CHIUSO:
        print("nessun giorno completo nel periodo chiuso")
        return 1
    if D < fine_pan:
        cx = contesto_aperto(D)
    P, s = calcola(cx, GIORNO_INIZIO_CHIUSO, esteso)
    conto_solo = s.pop("_conto_solo_giorno")
    suf = "_esteso" if esteso else ""
    giorni = cx["giorni"]
    i0 = int(np.flatnonzero(giorni == GIORNO_INIZIO_CHIUSO)[0])
    mm, rr, EE, wk, lun = {}, {}, {}, {}, {}
    for nome, x in s.items():
        x["chiusure"] = [{"giorno": g} for g, _ in x["uscite"]]
        mm[nome], rr[nome], EE[nome], wk[nome], lun[nome] = m8.serie_in_avanti(x, giorni, i0)
    RIS.mkdir(parents=True, exist_ok=True)
    nd = len(giorni) - i0
    ris = {"ultimo_giorno": D, "ultimo_giorno_data": str(pd.to_datetime(D * 86400, unit="s").date()), "giorni": nd, "conto_monete_giorno": conto_solo}
    for nome in ("a3_senza_stop", "a2_senza_stop"):
        x = s[nome]
        diff = pd.Series(wk[nome] - wk["G1_com_e"])
        neff = len(diff) * ast.rapporto_robusto(diff.to_numpy(), ast.RITARDI)
        sdv = diff.std(ddof=1)
        tt = float(diff.mean() / (sdv / math.sqrt(neff))) if sdv > 0 else 0.0
        ris[nome] = {"con_regola": mm[nome], "G1_com_e": mm["G1_com_e"], "prese_al_giorno_sui_giorni_attivi": float(x["ex_giorno"][i0:].sum() / max(1, int(x["attivo"][i0:].sum()))),
                     "prese_totali": int(x["ex_giorno"][i0:].sum()), "diff_settimane_media": float(diff.mean()), "diff_settimane_t_efficaci": tt, "settimane_efficaci": float(neff),
                     "costo_medio_giorno_punti": float(x["spese_g"][i0:].sum() / nd), "costo_medio_giorno_punti_G1": float(s["G1_com_e"]["spese_g"][i0:].sum() / nd)}
        prove.registra(ID, f"chiuso{suf}_{nome}", {"variante": nome, "periodo": f"{GIORNO_INIZIO_CHIUSO}..{D}", "a_sigma": float(m73.AV[VARIANTI[nome][0]]), "stop": None}, "giornaliera con candele a 1 ora", nd,
                       ris[nome], "aperto una volta", note="periodo chiuso aperto una volta per la prova 273", seme=SEME, commit=cm)
    for nome in s:
        pd.DataFrame({"giorno": giorni[i0:], "rendimento": rr[nome], "capitale_fine_giorno": EE[nome]}).to_csv(RIS / f"giorni_chiuso{suf}_{nome}.csv.gz", index=False)
    (RIS / f"risultati_chiuso{suf}.json").write_text(json.dumps(ris, indent=1, default=m7.conv))
    print(f"ultimo giorno {ris['ultimo_giorno_data']} ({nd} giorni) {time.time() - t0:.0f}s")
    for nome in ("a3_senza_stop", "a2_senza_stop"):
        r = ris[nome]
        m = r["con_regola"]
        b = r["G1_com_e"]
        print(f"{nome}: composto {m['rendimento_composto']:+.2f} (G1 {b['rendimento_composto']:+.2f}) sharpe {m['sharpe_365']:.2f} ({b['sharpe_365']:.2f}) disc {m['discesa_con_chiusure_orarie']:.3f} "
              f"({b['discesa_con_chiusure_orarie']:.3f}) anni {m['per_anno_composto']} prese/giorno {r['prese_al_giorno_sui_giorni_attivi']:.2f} diff t {r['diff_settimane_t_efficaci']:.2f}")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "sviluppo":
        sys.exit(sviluppo())
    if modo == "chiuso":
        sys.exit(chiuso())
    if modo == "esteso":
        sys.exit(chiuso(True))
    print("uso: sviluppo | chiuso")
    sys.exit(2)
