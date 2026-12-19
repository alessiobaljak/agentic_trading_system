"""Prova 275 sul periodo chiuso (DUECENTOSETTANTACINQUESIMA.md, sezione «Il periodo chiuso, aperto per decisione del proprietario», regole 3f7fe22).
Importa il codice della 275 cosi' com'e' (`duecentosettantacinquesima.py`): stesso motore orario della 257, stesse tendenze, stessi pesi. Qui solo: le tre
varianti (T1_s scelta sul 2021, G1 com'e', T1_m solo da mostrare) con le esecuzioni della revisione (`audits/repro/prova275_2026-12-19.py`, `corri` e
`parte_orario`, copiate qui perche' lo script della revisione non si puo' importare).

Esecuzioni: tocco (ordini limite riempiti al tocco, la prova), misto27 (27% a mercato), mercato (tutto a mercato), orario_00 e orario_01 (entrata
all'apertura delle 00:00 e delle 01:00, tutto a mercato, senza stop, come la revisione).

Due opzioni:
  sviluppo  (python3 -m research.programma7.duecentosettantacinquesima_chiuso sviluppo)
      solo sviluppo (fino al 29 dicembre 2024): rifa' G1 e T1_s nel motore della prova e controlla ×17,096 (base_G1 della 257) e ×63,0 (giorni_T1_s.csv.gz),
      rifa' tutto a mercato e misto27 (e il tocco) e controlla i numeri di `audits/repro/prova275_2026-12-19_esito_costi.json`, rifa' l'entrata alle 00:00 e
      alle 01:00 e controlla `..._esito_orario.json`. Scrive `controllo_sviluppo.json`. Non registra niente.
  chiuso    (python3 -m research.programma7.duecentosettantacinquesima_chiuso chiuso)
      chiama PRIMA `vault._deve_essere_aperto(275)` e solo dopo legge pannello e ore del periodo aperto. Il motore parte dal 4 gennaio 2021, le serie si leggono
      dal 30 dicembre 2024 (giorno 20087) con il capitale riportato a 1. Ultimo giorno: il piu' piccolo fra l'ultimo giorno del pannello e l'ultimo lunedi'
      delle settimane intere piu' 6.
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma7 import duecentocinquantottesima as m8
from research.programma7 import duecentosettantacinquesima as p

QUI = Path(__file__).resolve().parent
RADICE = QUI.parents[1]
RIS = QUI / "risultati_duecentosettantacinquesima_chiuso"
ID = "duecentosettantacinquesima_chiuso"
PROVA = 275
SEME = 275
GIORNO_INIZIO_CHIUSO = 20087          # 30 dicembre 2024 (dall'epoca), lunedi'
VARIANTI = ("G1", "T1_s", "T1_m")     # T1_m solo da mostrare
ESECUZIONI = ("tocco", "misto27", "mercato")
ORARIE = (0, 1)
REV_COSTI = RADICE / "audits" / "repro" / "prova275_2026-12-19_esito_costi.json"
REV_ORARIO = RADICE / "audits" / "repro" / "prova275_2026-12-19_esito_orario.json"
BASE257 = RADICE / "research" / "programma7" / "risultati_duecentocinquantasettesima" / "base_G1.csv.gz"
GIORNI_T1S = p.RIS / "giorni_T1_s.csv.gz"


# ------------------------------------------------------------------------------------------------------------- contesto
def contesto_aperto(fine=None):
    """Come `duecentosettantacinquesima.contesto` (solo G1) ma con pannello e ore del periodo aperto, giorni dal 4 gennaio 2021 a `fine` compreso.
    Prima si controlla l'apertura scritta."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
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
    return {"Ud": Ud, "sig": sig, "idx": idx, "pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "giorni": giorni, "W": {"G1": W1}, "R": R, "F": F}


def pesi_varianti(cx):
    """G1 com'e', T1_s e T1_m (tendenza dei 20 giorni, modi s e m, con i pesi della 275)."""
    W1, sig = cx["W"]["G1"], cx["sig"]
    t1 = p.tendenze(cx["pan"], cx["idx"])["T1"]
    return {"G1": W1, "T1_s": p.pesi_sm(W1, sig, t1, "s")[0], "T1_m": p.pesi_sm(W1, sig, t1, "m")[0]}


# ------------------------------------------------------------------------------------------------------------- esecuzioni (copiate da `corri` della revisione)
def sp_mercato(cx, Wm):
    from research.programma6 import terza as te
    return te.conto(Wm, cx["R"], cx["F"], cx["costo"])["spese"].to_numpy()


def corri(cx, W, esecuzioni=ESECUZIONI):
    """Il motore della prova (periodi_G + simula, regola None, stop, ripartenza giusta) con una o piu' regole di costo. Ritorna anche il periodo P di ogni esecuzione."""
    P = p.periodi_G({**cx, "W": {"X": W}}, "X")
    Wm = W * p.MM
    out = {}
    base_sp, base_ap = P["sp_n"].copy(), P["apertura"]
    for c in esecuzioni:
        if c == "tocco":
            sp, ap = base_sp, base_ap
        elif c == "mercato":
            sp = sp_mercato(cx, Wm)
            ap = (lambda k, Wm=Wm: float((np.abs(Wm[k]) * cx["costo"]).sum()))
        elif c == "misto27":
            sp = 0.73 * base_sp + 0.27 * sp_mercato(cx, Wm)
            ap = (lambda k, Wm=Wm: 0.73 * base_ap(k) + 0.27 * float((np.abs(Wm[k]) * cx["costo"]).sum()))
        P2 = {**P, "sp_n": sp, "apertura": ap}
        out[c] = {"s": p.simula(P2, None, True, "giusto"), "P": P2}
    return out


def spese_dal(P, i0, E_atteso):
    """Le spese (punti di capitale, somma dei periodi) dal giorno di indice i0 in poi: spese totali meno quelle della corsa sui soli giorni prima di i0 (la
    corsa continua dipende solo dal passato: si controlla che la serie dei giorni prima sia uguale)."""
    n = i0
    Q = {**P, "n": n, "day0": P["day0"][:n], "nz": P["nz"][:n], "C": P["C"][:n], "w": P["w"][:n], "sp_n": P["sp_n"][:n], "lordo": P["lordo"][:n], "fund": P["fund"][:n]}
    s0 = p.simula(Q, None, True, "giusto")
    uguale = bool(np.array_equal(s0["E"], E_atteso[:n]))
    return s0["spese_tot"], uguale


def valori_orari(cx, W):
    """`parte_orario` della revisione: pesi decisi con i dati delle 00:00, entrata all'apertura dell'ora h e uscita all'ora h del giorno dopo, con le candele
    orarie (dove mancano, il rendimento del giorno); conto giornaliero senza stop, spese tutte a mercato (terza.conto). Ritorna {ora: tabella `conto`}."""
    from research.programma6 import terza as te
    giorni, simboli, ore = cx["giorni"], cx["simboli"], cx["ore"]
    R0 = np.nan_to_num(cx["R"])
    usate = np.flatnonzero(np.any([(w != 0).any(axis=0) for w in W.values()], axis=0))
    Rh = {h: R0.copy() for h in ORARIE}
    manca = 0
    for j in usate:
        o = ore(simboli[j])
        if not len(o):
            manca += 1
            continue
        o = o[~o.index.duplicated(keep="last")]["open"]
        for h in ORARIE:
            a = o.reindex(giorni * 24 + h).to_numpy(float)
            b = o.reindex((giorni + 1) * 24 + h).to_numpy(float)
            with np.errstate(all="ignore"):
                r = b / a - 1
            ok = np.isfinite(r)
            Rh[h][ok, j] = r[ok]
    out = {h: {nome: te.conto(w * p.MM, Rh[h], cx["F"], cx["costo"]) for nome, w in W.items()} for h in ORARIE}
    return out, {"monete_senza_ore": int(manca), "monete_usate": int(len(usate))}


# ------------------------------------------------------------------------------------------------------------- misure
def sh(x):
    x = np.asarray(x, float)
    return float(x.mean() / x.std(ddof=1) * math.sqrt(365))


def tdiff(d):
    from research.programma6 import asticella as ast
    d = np.asarray(d, float)
    n_eff = len(d) * ast.rapporto_robusto(d, ast.RITARDI)
    sd = d.std(ddof=1)
    return {"media_punti": float(d.mean() * 100), "t_settimane_efficaci": float(d.mean() / (sd / math.sqrt(n_eff))) if sd > 0 else 0.0,
            "settimane": int(len(d)), "settimane_efficaci": float(n_eff)}


def settimane_da_serie(E2, giorni_serie):
    """Rendimenti delle settimane lunedi'-lunedi' da un capitale a fine giorno gia' riportato a 1 (come `serie_in_avanti`)."""
    iM = int(np.flatnonzero(((giorni_serie + 3) % 7) == 0)[0])
    nw = (len(giorni_serie) - iM) // 7
    return np.array([E2[iM + 7 * w + 6] / (E2[iM + 7 * w - 1] if iM + 7 * w > 0 else 1.0) - 1 for w in range(nw)])


def misure_motore(s, giorni, i0, spese_periodo):
    """Dal giorno i0, capitale riportato a 1 (`serie_in_avanti` della 258) piu' le misure della regola."""
    s2 = {**s, "chiusure": [{"giorno": g} for g in [c["giorno"] for c in s["chiusure"]]]}
    m, rg, E2, wk, lun = m8.serie_in_avanti(s2, giorni, i0)
    gg = giorni[i0:]
    anno = m8.anno_di(gg)
    nd = len(rg)
    m["perdite_somma"] = float(rg[rg < 0].sum())
    m["giorni_in_perdita"] = int((rg < 0).sum())
    m["sharpe_per_anno"] = {int(a): sh(rg[anno == a]) for a in sorted(set(anno)) if (anno == a).sum() > 2}
    m["giorni_per_anno"] = {int(a): int((anno == a).sum()) for a in sorted(set(anno))}
    m["guadagno_annuo_composto"] = float((E2[-1]) ** (365.0 / nd) - 1) if E2[-1] > 0 else -1.0
    m["spese_l_anno_punti"] = float(spese_periodo / nd * 365)
    m["spese_medie_giorno_punti"] = float(spese_periodo / nd)
    m["giorno_peggiore"] = float(rg.min())
    return m, rg, E2, wk


def misure_orario(d, giorni, i0):
    """Misure di una corsa oraria senza stop (tabella `conto`) dal giorno i0, capitale a 1."""
    x = d["netto"].to_numpy()[i0:]
    gg = giorni[i0:]
    anno = m8.anno_di(gg)
    nd = len(x)
    E2 = np.cumprod(1 + x)
    Eall = np.concatenate([[1.0], E2])
    return {"rendimento_composto": float(E2[-1] - 1), "sharpe_365": sh(x), "discesa_fine_giorno": float((Eall / np.maximum.accumulate(Eall) - 1).min()),
            "per_anno_composto": {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))},
            "sharpe_per_anno": {int(a): sh(x[anno == a]) for a in sorted(set(anno)) if (anno == a).sum() > 2},
            "giorni": int(nd), "perdite_somma": float(x[x < 0].sum()), "giorni_in_perdita": int((x < 0).sum()),
            "guadagno_annuo_composto": float(E2[-1] ** (365.0 / nd) - 1) if E2[-1] > 0 else -1.0,
            "spese_l_anno_punti": float(d["spese"].to_numpy()[i0:].mean() * 365), "media_giorno_punti": float(x.mean() * 100), "giorno_peggiore": float(x.min())}, x, E2


# ------------------------------------------------------------------------------------------------------------- sviluppo
def _vicino(a, b, tol=1e-9):
    return bool(abs(a - b) <= tol * max(1.0, abs(b)))


def sviluppo() -> int:
    t0 = time.time()
    cm = p.commit()
    cx = p.contesto()
    giorni = cx["giorni"]
    assert len(giorni) == 1456 and giorni[-1] == 20086, (len(giorni), giorni[-1])
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    M21, M2224 = anno == 2021, anno >= 2022
    I21 = int(np.flatnonzero(M21)[-1])
    W = pesi_varianti(cx)
    ris = {"commit": cm, "giorni": len(giorni), "controlli": {}}
    fallite = []

    def esito(nome, ok, dettaglio):
        ris["controlli"][nome] = {"ok": bool(ok)} | dettaglio
        if not ok:
            fallite.append(nome)

    run = {}
    for v in VARIANTI:
        run[v] = corri(cx, W[v])
        print(f"[{v}] {time.time() - t0:.0f}s", flush=True)
    rev = json.loads(REV_COSTI.read_text())

    # 1. il motore contro la 257 e contro il file di T1_s
    rif = pd.read_csv(BASE257)
    g1 = run["G1"]["tocco"]["s"]["E"]
    d1 = float(abs(g1[-1] / rif["capitale_fine_giorno"].to_numpy()[-1] - 1))
    esito("G1_contro_base_G1_257", d1 < 1e-3 and abs(g1[-1] - 17.096) < 0.001, {"finale": float(g1[-1]), "differenza_finale": d1,
                                                                                  "differenza_massima_giornaliera": float(np.abs(g1 / rif["capitale_fine_giorno"].to_numpy() - 1).max())})
    sal = pd.read_csv(GIORNI_T1S)
    ts = run["T1_s"]["tocco"]["s"]["E"]
    dt_ = float(abs(ts[-1] / sal["capitale_fine_giorno"].to_numpy()[-1] - 1))
    esito("T1_s_contro_giorni_T1_s", dt_ < 1e-3 and abs(ts[-1] - 63.0) < 0.05 and abs((ts[-1] - 1) * 100 - 6196.8) < 0.1, {"finale": float(ts[-1]), "rendimento_percento": float((ts[-1] - 1) * 100),
                                                                                                                      "differenza_finale": dt_,
                                                                                                                      "differenza_massima_giornaliera": float(np.abs(ts / sal["capitale_fine_giorno"].to_numpy() - 1).max())})

    # 2. le esecuzioni contro i numeri del revisore (esito_costi.json)
    chiavi = {"G1": "G1", "T1_s": "T1_s", "T1_m": "T1_m"}
    for e in ESECUZIONI:
        for v in VARIANTI:
            r = rev[e].get(chiavi[v])
            if r is None:
                continue
            s = run[v][e]["s"]
            E = s["E"]
            rg = E / np.concatenate([[1.0], E[:-1]]) - 1
            m, _, _ = p.metriche(s, giorni, None)
            mio = {"finale": float(E[-1]), "comp_2021_2024": float(E[-1] - 1), "comp_2022_2024": float(E[-1] / E[I21] - 1), "sharpe_2021_2024": m["sharpe_365"], "sharpe_2022_2024": sh(rg[M2224]),
                   "perdite_2022_2024": float(rg[M2224 & (rg < 0)].sum()), "discesa_oraria": m["discesa_con_chiusure_orarie"], "costo_annuo": m["costo_annuo_punti"], "stop": m["stop_scatti"]}
            conf = {k: (_vicino(mio[k], r[k]) if k != "stop" else mio[k] == r[k]) for k in mio}
            conf["per_anno"] = all(_vicino(m["per_anno_composto"][int(a)], x) for a, x in r["per_anno"].items())
            esito(f"{v}_{e}_contro_revisore", all(conf.values()), {"mio": mio, "revisore_finale": r["finale"], "confronto_voce_per_voce": conf})

    # 3. l'entrata alle 00:00 e alle 01:00 (parte_orario)
    rev_o = json.loads(REV_ORARIO.read_text())
    dh, cnt = valori_orari(cx, W)
    for h in ORARIE:
        for v in VARIANTI:
            x = dh[h][v]["netto"].to_numpy()
            mio = {"composto_senza_stop": float(np.prod(1 + x) - 1), "sharpe": sh(x), "media_giorno_punti": float(x.mean() * 100), "sharpe_2022_2024": sh(x[M2224])}
            r = rev_o[v][f"ora_{h}"]
            conf = {k: _vicino(mio[k], r[k]) for k in mio}
            esito(f"{v}_orario_{h:02d}_contro_revisore", all(conf.values()), {"mio": mio, "confronto_voce_per_voce": conf})
    esito("orario_monete", cnt["monete_senza_ore"] == rev_o["monete_senza_ore"] and cnt["monete_usate"] == rev_o["monete_usate"], cnt)

    # 4. prova delle spese dal giorno i0 (serve al chiuso): la corsa sui giorni prima ridà la serie, e le due parti sommano al totale
    i0 = int(np.flatnonzero(giorni == (pd.Timestamp("2024-01-01") - pd.Timestamp("1970-01-01")).days)[0])
    for v in VARIANTI:
        for e in ("tocco", "mercato"):
            sp0, uguale = spese_dal(run[v][e]["P"], i0, run[v][e]["s"]["E"])
            tot = run[v][e]["s"]["spese_tot"]
            m, _, _ = p.metriche(run[v][e]["s"], giorni, None)
            esito(f"{v}_{e}_spese_dal_2024", uguale and 0 < sp0 < tot and _vicino(tot / len(giorni), m["costo_medio_giorno_punti"]),
                  {"spese_prima": float(sp0), "spese_totali": float(tot), "serie_prima_uguale": uguale})

    ris["tutti_passano"] = not fallite
    ris["fallite"] = fallite
    RIS.mkdir(parents=True, exist_ok=True)
    (RIS / "controllo_sviluppo.json").write_text(json.dumps(ris, indent=1, default=p.conv))
    print(f"controlli {len(ris['controlli'])}, falliti {len(fallite)} {fallite} ({time.time() - t0:.0f}s)")
    print(f"G1 finale {g1[-1]:.4f} (257: {rif['capitale_fine_giorno'].to_numpy()[-1]:.4f}), T1_s {ts[-1]:.3f} (+{(ts[-1] - 1) * 100:.1f}%)")
    return 0 if not fallite else 1


# ------------------------------------------------------------------------------------------------------------- chiuso
def tabella_md(titolo, righe):
    cols = ["variante", "giorni", "composto", "guadagno annuo", "2025", "2026", "Sharpe", "Sharpe 2025", "Sharpe 2026", "discesa", "perdite (somma)", "giorni in perdita", "spese l'anno", "stop"]
    o = [f"### {titolo}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for nome, m in righe:
        pa, ps_ = m["per_anno_composto"], m["sharpe_per_anno"]
        disc = m.get("discesa_con_chiusure_orarie", m.get("discesa_fine_giorno"))
        o.append(f"| {nome} | {m['giorni']} | {m['rendimento_composto'] * 100:+.1f}% | {m['guadagno_annuo_composto'] * 100:+.1f}% | {pa.get(2025, float('nan')) * 100:+.1f}% | "
                 f"{pa.get(2026, float('nan')) * 100:+.1f}% | {m['sharpe_365']:.2f} | {ps_.get(2025, float('nan')):.2f} | {ps_.get(2026, float('nan')):.2f} | {disc * 100:.1f}% | "
                 f"{m['perdite_somma'] * 100:.1f} | {m['giorni_in_perdita']} | {m['spese_l_anno_punti'] * 100:.1f} | {m.get('stop_scatti', '-')} |")
    return o + [""]


def chiuso() -> int:
    from research.src import prove, vault
    vault._deve_essere_aperto(PROVA)                      # prima di ogni lettura
    t0 = time.time()
    cm = p.commit()
    cx = contesto_aperto()                                 # fino al piu' piccolo fra l'ultimo giorno del pannello e l'ultimo lunedi' delle settimane intere + 6
    giorni = cx["giorni"]
    ultimo = int(giorni[-1])
    if ultimo < GIORNO_INIZIO_CHIUSO + 6:
        print("nessuna settimana intera nel periodo chiuso")
        return 1
    i0 = int(np.flatnonzero(giorni == GIORNO_INIZIO_CHIUSO)[0])
    nd = len(giorni) - i0
    ultimo_data = str(pd.to_datetime(ultimo * 86400, unit="s").date())
    W = pesi_varianti(cx)
    RIS.mkdir(parents=True, exist_ok=True)
    out = {"commit": cm, "ultimo_giorno": ultimo, "ultimo_giorno_data": ultimo_data, "giorni": nd, "esecuzioni": {}}
    serie = {}                  # (variante, esecuzione) -> (rg, E2, wk)
    run = {v: corri(cx, W[v]) for v in VARIANTI}
    print(f"[motore] {time.time() - t0:.0f}s ultimo giorno {ultimo_data} ({nd} giorni)", flush=True)
    for e in ESECUZIONI:
        out["esecuzioni"][e] = {}
        for v in VARIANTI:
            s, P = run[v][e]["s"], run[v][e]["P"]
            sp0, uguale = spese_dal(P, i0, s["E"])
            if not uguale:
                raise RuntimeError(f"la corsa sui giorni prima del chiuso non ridà la serie ({v}, {e}): spese non separabili")
            m, rg, E2, wk = misure_motore(s, giorni, i0, s["spese_tot"] - sp0)
            out["esecuzioni"][e][v] = m
            serie[(v, e)] = (rg, E2, wk)
    dh, cnt = valori_orari(cx, W)
    out["orario_conteggi"] = cnt
    for h in ORARIE:
        e = f"orario_{h:02d}"
        out["esecuzioni"][e] = {}
        for v in VARIANTI:
            m, x, E2 = misure_orario(dh[h][v], giorni, i0)
            out["esecuzioni"][e][v] = m
            serie[(v, e)] = (x, E2, settimane_da_serie(E2, giorni[i0:]))
    # differenze settimana per settimana contro G1 (stessa esecuzione, e T1 contro G1 al tocco)
    for e in list(ESECUZIONI) + [f"orario_{h:02d}" for h in ORARIE]:
        for v in ("T1_s", "T1_m"):
            out["esecuzioni"][e][v]["diff_settimane_contro_G1_stessa_esecuzione"] = tdiff(serie[(v, e)][2] - serie[("G1", e)][2])
            out["esecuzioni"][e][v]["diff_settimane_contro_G1_tocco"] = tdiff(serie[(v, e)][2] - serie[("G1", "tocco")][2])
            d = serie[(v, e)][0] - serie[("G1", e)][0]
            out["esecuzioni"][e][v]["diff_giorni_media_punti"] = float(d.mean() * 100)
    for (v, e), (rg, E2, wk) in serie.items():
        pd.DataFrame({"giorno": giorni[i0:], "rendimento": rg, "capitale_fine_giorno": E2}).to_csv(RIS / f"giorni_{v}_{e}.csv.gz", index=False)
    (RIS / "risultati_chiuso.json").write_text(json.dumps(out, indent=1, default=p.conv))
    for e, vv in out["esecuzioni"].items():
        for v, m in vv.items():
            prove.registra(ID, f"{v}_{e}", {"variante": v, "esecuzione": e, "periodo": f"{GIORNO_INIZIO_CHIUSO}..{ultimo}", "m": p.MM, "stop": 0.35 if not e.startswith("orario") else None},
                           "giornaliera con candele a 1 ora", nd, {k: x for k, x in m.items() if k in ("rendimento_composto", "sharpe_365", "per_anno_composto", "spese_l_anno_punti", "perdite_somma")},
                           "aperto una volta", note="periodo chiuso aperto una volta per la prova 275" + ("; solo da mostrare" if v == "T1_m" else ""), seme=SEME, commit=cm)

    # il rapporto
    md = ["# Prova 275, periodo chiuso (aperto una volta per decisione del proprietario)", "",
          f"Dal 30 dicembre 2024 al {ultimo_data}: {nd} giorni, capitale riportato a 1 al 30 dicembre 2024. Programma `research/programma7/duecentosettantacinquesima_chiuso.py`, commit {cm}. "
          "Nessuna decisione: i numeri vanno al proprietario. T1_m e' solo da mostrare. Perdite e spese in punti percentuali del capitale (perdite: somma dei rendimenti dei giorni in perdita).", ""]
    nomi = {"tocco": "Ordini limite al tocco (la prova)", "misto27": "27% a mercato", "mercato": "Tutto a mercato", "orario_00": "Entrata alle 00:00, tutto a mercato, senza stop",
            "orario_01": "Entrata alle 01:00, tutto a mercato, senza stop"}
    for e, tit in nomi.items():
        md += tabella_md(tit, [(v + (" (solo da mostrare)" if v == "T1_m" else ""), out["esecuzioni"][e][v]) for v in VARIANTI])
        md += ["| differenza settimanale contro G1 | media (punti) | t (settimane efficaci) | settimane | efficaci |", "|---|---|---|---|---|"]
        for v in ("T1_s", "T1_m"):
            d = out["esecuzioni"][e][v]["diff_settimane_contro_G1_stessa_esecuzione"]
            md.append(f"| {v} | {d['media_punti']:+.3f} | {d['t_settimane_efficaci']:+.2f} | {d['settimane']} | {d['settimane_efficaci']:.0f} |")
        md.append("")
    md += ["Le serie dei giorni sono in `giorni_<variante>_<esecuzione>.csv.gz` (colonne giorno, rendimento, capitale_fine_giorno). Il file completo dei numeri e' `risultati_chiuso.json`."]
    (QUI / "RISULTATI_DUECENTOSETTANTACINQUESIMA_CHIUSO.md").write_text("\n".join(md) + "\n")
    print(f"ultimo giorno {ultimo_data} ({nd} giorni) {time.time() - t0:.0f}s")
    for e in ("tocco", "mercato", "orario_01"):
        for v in ("G1", "T1_s"):
            m = out["esecuzioni"][e][v]
            print(f"{e:9s} {v:5s} composto {m['rendimento_composto'] * 100:+7.1f}% sharpe {m['sharpe_365']:.2f} anni {({a: round(x * 100, 1) for a, x in m['per_anno_composto'].items()})}")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "sviluppo":
        sys.exit(sviluppo())
    if modo == "chiuso":
        sys.exit(chiuso())
    print("uso: sviluppo | chiuso")
    sys.exit(2)
