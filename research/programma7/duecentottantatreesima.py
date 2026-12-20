"""Prova 283 (DUECENTOTTANTATREESIMA.md, regole 214050a): G1, F5 e le versioni con la tendenza con 1.000 e con 10.000 USDT veri (i minimi di Binance).
Letture delle regole scelte: `verifica_duecentottantatreesima.md`.

Il conto con i minimi (da `ottantaseiesima.conto_vero`, ma con il capitale che cresce): ogni giorno di decisione l'obiettivo di una moneta e' peso x valore del conto,
l'ordine e' la differenza con la posizione arrotondata verso zero al passo; si salta sotto la quantita' minima e sotto il valore minimo, tranne la chiusura intera
(come il bot di oggi, `ordine_saltato`). Spese: ordini limite all'apertura per un'ora, poi a mercato (`cinquantaseiesima.costo_limite`), solo sugli ordini eseguiti.

Due opzioni:
  sviluppo  (python3 -m research.programma7.duecentottantatreesima sviluppo)
      2021-2024 (fino al 29 dicembre 2024). Controlli: senza minimi contro il conto giornaliero delle prove (capitale finale entro 0,1%), a capitale fisso 280 USDT
      contro la variante A della 148 (Sharpe entro 0,02), prova a secco del calcolo del chiuso dal 1 gennaio 2024. Poi le 15 serie. Registra in trials/.
  chiuso    (python3 -m research.programma7.duecentottantatreesima chiuso)
      chiama PRIMA `vault._deve_essere_aperto(283)`; poi pannello e ore del periodo aperto; i conti partono vuoti il 30 dicembre 2024 (giorno 20087).
"""
from __future__ import annotations

import json
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

from research.programma6.motore import MAKER

QUI = Path(__file__).resolve().parent
RIS = QUI / "risultati_duecentottantatreesima"
ID = "duecentottantatreesima"
PROVA = 283
SEME = 283                       # nessun caso nel calcolo: seme scritto per il registro
MM = 1.5                         # 300%
CAPITALI = (10000.0, 1000.0)
GIORNO_INIZIO_CHIUSO = 20087     # 30 dicembre 2024, lunedi'
GIORNO_FINE_SVILUPPO = 20086     # 29 dicembre 2024
GIORNO_PROVA_SECCO = 19723       # 1 gennaio 2024, lunedi' (solo per la prova a secco del chiuso)
NOMI = ("G1", "G1 T1_s", "G1 T1_m", "F5", "F5 T1_s")
SCALA = {"G1": "giornaliera con candele a 1 ora", "F5": "settimanale con candele a 1 ora"}
EPS = 1e-6
FILE_148 = QUI / "risultati_ottantaseiesima" / "giorni.csv.gz"
RIS_148 = QUI / "risultati_ottantaseiesima" / "risultati.json"


def commit() -> str:
    from research.programma7 import duecentosettantacinquesima as p
    return p.commit()


def conv(o):
    if isinstance(o, np.integer):
        return int(o)
    if isinstance(o, np.floating):
        return float(o)
    if isinstance(o, np.ndarray):
        return o.tolist()
    return str(o)


def etichetta(nome: str) -> str:
    return nome.replace(" ", "_")


# ------------------------------------------------------------------------------------------------------------- contesto
def contesto_chiuso():
    """Come `duecentosettantottesima_chiuso.contesto_aperto` (G11 e F5) piu' i pesi di G1, ma per la prova 283. Prima si controlla l'apertura scritta."""
    from research.programma6 import ottava as ot, seconda as sc, sesta as se, terza as te, ventiquattresima as vq
    from research.programma7 import prima as pr, tredicesima as tre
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
    fine = min(int(pan["t0"]) + int(pan["close"].shape[0]) - 1, int(ps["lunedi"][-1]) + 6)
    giorni = np.arange(se.INIZIO, fine + 1, dtype=np.int64)
    idx = giorni - pan["t0"]
    Ud = pr.universo_del_giorno(giorni, ps["lunedi"], ps["U"])
    sig = ot.sigma_30(pan, idx)
    W1 = vq.pesi_banda(np.where(np.isfinite(sig), -se.funding_7(pan, idx), np.nan), Ud, sig)
    W11 = vq.pesi_banda(np.where(np.isfinite(sig), tre.segnale_fresco(pan, idx, Ud), np.nan), Ud, sig)
    R = sc.rendimenti(pan)[idx]
    F = np.nan_to_num(pan["funding"][idx])
    lun = ps["lunedi"] - pan["t0"]
    sig_s = ot.sigma_30(pan, lun)
    W5 = vq.pesi_banda(np.where(np.isfinite(sig_s), -se.funding_7(pan, lun), np.nan), ps["U"], sig_s)
    ctx5 = {"W5": W5, "R": ps["R"], "F": ps["F"], "simboli": simboli, "costo": costo, "lunedi": ps["lunedi"], "ore": ore}
    return {"Ud": Ud, "sig": sig, "idx": idx, "pan": pan, "ps": ps, "ore": ore, "simboli": simboli, "costo": costo, "giorni": giorni, "W": {"G1": W1, "G11": W11},
            "R": R, "F": F, "ctx5": ctx5, "W5": W5}


def pesi_strategie(cx):
    """Pesi (senza il 300%) giornalieri delle cinque strategie: G1, G1 T1_s, G1 T1_m dal codice della 275; F5 e F5 T1_s dal codice della 278 (`prepara`), una riga per
    lunedi' ripetuta sui 7 giorni. Ritorna (pesi, decide): decide = giorni in cui si mandano ordini (G1 ogni giorno, F5 il lunedi' alle 00:00)."""
    from research.programma7 import duecentosettantacinquesima_chiuso as c275, duecentosettantottesima_chiuso as c278
    g = c275.pesi_varianti(cx)
    pr = c278.prepara(cx)
    righe = pr["righe"]
    nd = len(cx["giorni"])
    pes = {"G1": g["G1"], "G1 T1_s": g["T1_s"], "G1 T1_m": g["T1_m"]}
    for nome, v in (("F5", "base"), ("F5 T1_s", "T1_s")):
        pes[nome] = np.repeat(pr["W"]["F5"][v][righe], 7, axis=0)
    assert all(w.shape[0] == nd for w in pes.values()), {k: w.shape for k, w in pes.items()}
    lun = (np.arange(nd) % 7 == 0)
    assert (cx["giorni"][0] + 3) % 7 == 0, "il primo giorno non e' un lunedi'"
    decide = {n: (lun if n.startswith("F5") else np.ones(nd, bool)) for n in NOMI}
    return pes, decide


def costi_limite(cx, usate):
    """Costo per unita' di ogni (giorno, moneta) per un acquisto e per una vendita: come `cinquantaseiesima.spese_a_limite` (limite riempito se il minimo, o il massimo,
    dell'ora 00 passa l'apertura: MAKER; altrimenti mercato piu' il movimento fino all'apertura delle 01; senza candele a 1 ora il costo a mercato)."""
    giorni, simboli, costo, ore = cx["giorni"], cx["simboli"], cx["costo"], cx["ore"]
    T = len(giorni)
    Cb, Cs = np.tile(costo, (T, 1)), np.tile(costo, (T, 1))
    h = giorni * 24
    senza = 0
    for j in usate:
        b = ore(simboli[j])
        if b is None or len(b) == 0:
            senza += 1
            continue
        a, a1 = b.reindex(h), b.reindex(h + 1)
        ok = np.isfinite(a.to_numpy(float)).all(axis=1) & np.isfinite(a1.to_numpy(float)).all(axis=1)
        o, hi, lo, o1 = a["open"].to_numpy(float), a["high"].to_numpy(float), a["low"].to_numpy(float), a1["open"].to_numpy(float)
        with np.errstate(all="ignore"):
            buy = np.where(lo < o, MAKER, costo[j] + (o1 / o - 1))
            sell = np.where(hi > o, MAKER, costo[j] + (1 - o1 / o))
        Cb[ok, j], Cs[ok, j] = buy[ok], sell[ok]
    return Cb, Cs, senza


# ------------------------------------------------------------------------------------------------------------- il motore
def motore(W, R, F, O, decide, cap0, vmin, passo, qmin, Cb, Cs, minimi=True, cresce=True, regola="bot"):
    """Il conto giorno per giorno. W: pesi voluti (frazione del conto, gia' x1,5), R: rendimento apertura-apertura, F: funding, O: prezzi di apertura, decide: giorni con ordini.
    cresce: l'obiettivo e' peso x valore del conto (che si ricalcola ogni giorno); altrimenti capitale fisso cap0 (come la 148).
    regola: 'bot' = la chiusura intera (obiettivo zero) non si salta sotto il valore minimo (bot di oggi); 'A' = si salta anche quella (148 variante A).
    Ritorna rendimento del giorno (frazione del valore del conto a inizio giorno), valore del conto a fine giorno, spese, e i conteggi."""
    T, S = W.shape
    R0 = np.nan_to_num(R)
    vivo = np.isfinite(O) & (O > 0)
    O0 = np.where(vivo, O, 0.0)
    sv = passo * O0
    sv1 = np.where(sv > 0, sv, 1.0)
    P = np.zeros(S)
    cap = float(cap0)
    x, capf, spe = np.zeros(T), np.zeros(T), np.zeros(T)
    voluti = saltati = 0
    fuori, giorni_dec = 0.0, 0
    fermato = None
    for k in range(T):
        if cap <= 0:
            fermato = k
            break
        base = cap if cresce else float(cap0)
        spese_u = 0.0
        if decide[k]:
            obi = W[k] * cap
            delta = obi - P
            da_fare = np.abs(delta) > 1e-9
            if minimi:
                q = np.where(sv[k] > 0, np.floor(np.abs(delta) / sv1[k] + EPS) * sv[k], np.abs(delta))
                chiude = (obi == 0)
                q = np.where(chiude & (np.abs(delta) - q < sv[k] + 1e-12), np.abs(delta), q)       # la chiusura e' della posizione intera
                ok = vivo[k] & (q > 1e-12) & (q >= qmin * O0[k] - 1e-12)
                if regola == "bot":
                    ok &= (chiude | (q >= vmin - 1e-12))
                else:
                    ok &= (q >= vmin - 1e-12)
                d = np.where(ok & da_fare, np.sign(delta) * q, 0.0)
            else:
                d = np.where(da_fare, delta, 0.0)
            voluti += int(da_fare.sum())
            saltati += int((da_fare & (d == 0)).sum())
            P = P + d
            spese_u = float((np.abs(d) * np.where(d > 0, Cb[k], Cs[k])).sum())
            fuori += float(np.abs(P / cap - W[k]).sum())
            giorni_dec += 1
        lordo = float(P @ R0[k])
        fund = float(P @ F[k])
        netto = lordo - spese_u - fund
        x[k] = netto / base
        spe[k] = spese_u / base
        P = P * (1 + R0[k])
        if cresce:
            cap += netto
        capf[k] = cap if cresce else cap0 * np.prod(1 + x[:k + 1])
    if fermato is not None:
        capf[fermato:] = 0.0
    return {"x": x, "cap": capf, "spese": spe, "ordini_voluti": voluti, "ordini_saltati": saltati, "fuori_dai_pesi": fuori / max(1, giorni_dec),
            "fermato_al_giorno": fermato}


def misure(r, giorni, cap0):
    x = r["x"]
    E = np.concatenate([[1.0], np.cumprod(1 + x)])
    anno = pd.to_datetime(giorni * 86400, unit="s").year.to_numpy()
    nd = len(x)
    return {"giorni": int(nd), "saldo_finale_usdt": float(cap0 * E[-1]), "rendimento": float(E[-1] - 1),
            "per_anno": {int(a): float(np.prod(1 + x[anno == a]) - 1) for a in sorted(set(anno))},
            "giorni_per_anno": {int(a): int((anno == a).sum()) for a in sorted(set(anno))},
            "sharpe_365": float(x.mean() / x.std(ddof=1) * math.sqrt(365)) if x.std(ddof=1) > 0 else 0.0,
            "discesa_fine_giorno": float((E / np.maximum.accumulate(E) - 1).min()),
            "quota_ordini_saltati": float(r["ordini_saltati"] / max(1, r["ordini_voluti"])), "ordini_voluti": r["ordini_voluti"], "ordini_saltati": r["ordini_saltati"],
            "fuori_dai_pesi_media": float(r["fuori_dai_pesi"]), "costo_medio_giorno_punti": float(r["spese"].mean() * 100), "spese_l_anno_punti": float(r["spese"].mean() * 365 * 100),
            "fermato_al_giorno": r["fermato_al_giorno"]}


# ------------------------------------------------------------------------------------------------------------- le 15 serie su una finestra
def prepara_dati(cx):
    from research.programma7 import ottantaseiesima as o86
    pes, decide = pesi_strategie(cx)
    usate = np.flatnonzero(np.any([(w != 0).any(axis=0) for w in pes.values()], axis=0))
    Cb, Cs, senza = costi_limite(cx, usate)
    vmin, passo, qmin = o86.carica_filtri(cx["simboli"])
    O = np.asarray(cx["pan"]["open"], float)[cx["idx"]]
    return {"pes": pes, "decide": decide, "Cb": Cb, "Cs": Cs, "vmin": vmin, "passo": passo, "qmin": qmin, "O": O, "monete_usate": int(len(usate)), "monete_senza_ore": int(senza)}


def corri_finestra(cx, dt, i0):
    """Le 15 serie dal giorno di indice i0 (conto vuoto): per ogni strategia senza minimi (riferimento), con 10.000 e con 1.000 USDT. Ritorna {(nome, chiave): (misure, risultato)}."""
    g = cx["giorni"][i0:]
    out = {}
    for n in NOMI:
        W = dt["pes"][n][i0:] * MM
        arg = (W, cx["R"][i0:], cx["F"][i0:], dt["O"][i0:], dt["decide"][n][i0:])
        ref = motore(*arg, 1000.0, dt["vmin"], dt["passo"], dt["qmin"], dt["Cb"][i0:], dt["Cs"][i0:], minimi=False)
        out[(n, "senza_minimi")] = (misure(ref, g, 1000.0), ref)
        for cap in CAPITALI:
            r = motore(*arg, cap, dt["vmin"], dt["passo"], dt["qmin"], dt["Cb"][i0:], dt["Cs"][i0:], minimi=True)
            m = misure(r, g, cap)
            m["rapporto_guadagno_con_minimi_su_senza"] = float(m["rendimento"] / out[(n, "senza_minimi")][0]["rendimento"]) if out[(n, "senza_minimi")][0]["rendimento"] else None
            out[(n, str(int(cap)))] = (m, r)
    return out


def salva_e_registra(out, giorni, periodo, cm, note, registra=True, salva=True, pre=""):
    from research.src import prove, vault
    for (n, ch), (m, r) in out.items():
        cap0 = 1000.0 if ch == "senza_minimi" else float(ch)
        if salva:
            df = pd.DataFrame({"giorno": giorni, "rendimento": r["x"], "saldo_usdt": cap0 * np.cumprod(1 + r["x"])})
            if periodo == "sviluppo":
                vault.controlla_serie(pd.Series(r["x"], index=giorni), "giorni")
            df.to_csv(RIS / f"{pre}serie_{etichetta(n)}_{ch}_{periodo}.csv.gz", index=False)
        if registra:
            parm = {"strategia": n, "capitale": ch, "periodo": periodo, "m": MM, "minimi": ch != "senza_minimi", "regola_chiusure": "bot (chiusura intera esente)",
                    "stop": None, "filtri": "listino 2026-11-06"}
            mis = {k: m[k] for k in ("saldo_finale_usdt", "rendimento", "per_anno", "sharpe_365", "discesa_fine_giorno", "quota_ordini_saltati", "fuori_dai_pesi_media",
                                      "costo_medio_giorno_punti", "rapporto_guadagno_con_minimi_su_senza") if k in m}
            prove.registra(ID, f"{etichetta(n)}_{ch}_{periodo}", parm, SCALA["F5" if n.startswith("F5") else "G1"], m["giorni"], mis,
                           "riferimento" if ch == "senza_minimi" else "calcolata", note=note, seme=SEME, commit=cm)


def tabella(out, periodo):
    anni = sorted({a for (m, _) in out.values() for a in m["per_anno"]})
    cols = ["strategia", "conto", "giorni", "saldo da 1.000", "saldo da 10.000"] + [f"{a}" for a in anni] + ["Sharpe", "discesa", "ordini saltati", "fuori dai pesi", "costo l'anno", "guadagno con/senza"]
    o = [f"### {periodo}", "", "| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    for n in NOMI:
        for ch in ("senza_minimi", "10000", "1000"):
            m, _ = out[(n, ch)]
            s1 = m["rendimento"] + 1
            saldo = (f"{1000 * s1:,.0f}", f"{10000 * s1:,.0f}") if ch == "senza_minimi" else ((f"{m['saldo_finale_usdt']:,.0f}", "") if ch == "1000" else ("", f"{m['saldo_finale_usdt']:,.0f}"))
            rap = f"{m['rapporto_guadagno_con_minimi_su_senza']:.2f}" if m.get("rapporto_guadagno_con_minimi_su_senza") is not None else "-"
            o.append(f"| {n} | {'senza minimi' if ch == 'senza_minimi' else ch + ' USDT'} | {m['giorni']} | {saldo[0]} | {saldo[1]} | "
                     + " | ".join(f"{m['per_anno'].get(a, float('nan')) * 100:+.1f}%" for a in anni)
                     + f" | {m['sharpe_365']:.2f} | {m['discesa_fine_giorno'] * 100:.1f}% | {m['quota_ordini_saltati'] * 100:.1f}% | {m['fuori_dai_pesi_media'] * 100:.1f}% | "
                     f"{m['spese_l_anno_punti']:.1f} | {rap} |")
    return o + [""]


# ------------------------------------------------------------------------------------------------------------- sviluppo
def sviluppo() -> int:
    from research.programma6 import cinquantaseiesima as cs, terza as te
    from research.programma7 import duecentosettantacinquesima as p, ottantaseiesima as o86
    from research.programma7.revisione_g1n import analisi as an
    from research.src import prove
    t0 = time.time()
    cm = commit()
    cx = p.contesto()
    giorni = cx["giorni"]
    assert len(giorni) == 1456 and giorni[-1] == GIORNO_FINE_SVILUPPO, (len(giorni), giorni[-1])
    dt = prepara_dati(cx)
    RIS.mkdir(parents=True, exist_ok=True)
    print(f"[dati] {time.time() - t0:.0f}s monete {dt['monete_usate']} senza ore {dt['monete_senza_ore']}", flush=True)
    ris = {"commit": cm, "giorni": len(giorni), "controlli": {}}
    fallite = []

    def esito(nome, ok, dett):
        ris["controlli"][nome] = {"ok": bool(ok)} | dett
        if not ok:
            fallite.append(nome)

    # controllo 1: senza minimi contro il conto giornaliero delle prove (terza.conto con le spese a limite)
    ps = cx["ps"]
    righe = np.flatnonzero(ps["lunedi"] >= giorni[0])
    for n in NOMI:
        W = dt["pes"][n] * MM
        r = motore(W, cx["R"], cx["F"], dt["O"], dt["decide"][n], 1000.0, dt["vmin"], dt["passo"], dt["qmin"], dt["Cb"], dt["Cs"], minimi=False)
        mio = np.cumprod(1 + r["x"])
        if n.startswith("F5"):
            Wr, Rr, Fr, Lr = W[::7], ps["R"][righe], ps["F"][righe], ps["lunedi"][righe]
            assert len(Wr) == len(righe)
            d = te.conto(Wr, Rr, Fr, cx["costo"])
            sp = cs.spese_a_limite(Wr, Rr, Lr, cx["simboli"], cx["costo"], ore_di=cx["ore"])[0]
            netto = d["lordo"].to_numpy() - sp - d["funding"].to_numpy()
            rif = np.cumprod(1 + netto)
            dif = float(abs(mio[-1] / rif[-1] - 1))
            conf = mio[6::7] / rif - 1
        else:
            d = te.conto(W, cx["R"], cx["F"], cx["costo"])
            sp = cs.spese_a_limite(W, cx["R"], giorni, cx["simboli"], cx["costo"], ore_di=cx["ore"])[0]
            netto = d["lordo"].to_numpy() - sp - d["funding"].to_numpy()
            rif = np.cumprod(1 + netto)
            dif = float(abs(mio[-1] / rif[-1] - 1))
            conf = mio / rif - 1
        esito(f"senza_minimi_contro_conto_delle_prove_{etichetta(n)}", dif < 1e-3, {"finale_mio": float(mio[-1]), "finale_prove": float(rif[-1]), "differenza_finale": dif,
                                                                                      "differenza_massima_sulla_curva": float(np.abs(conf).max())})
    # controllo 2: capitale fisso 280 contro la variante A della 148 (pesi al 200%, regola A: anche le chiusure si saltano)
    r280 = motore(dt["pes"]["G1"], cx["R"], cx["F"], dt["O"], dt["decide"]["G1"], 280.0, dt["vmin"], dt["passo"], dt["qmin"], dt["Cb"], dt["Cs"], minimi=True, cresce=False, regola="A")
    mio_s = an.sintesi(pd.DataFrame({"netto": r280["x"]}, index=giorni))
    a148 = pd.read_csv(FILE_148, index_col=0)["A, 280 USDT"]
    a148 = a148[a148.index <= GIORNO_FINE_SVILUPPO]                    # subito tagliato allo sviluppo: il resto del file non si usa
    s148 = an.sintesi(pd.DataFrame({"netto": a148.to_numpy()}, index=a148.index.to_numpy()))
    stessi = bool(len(a148) == len(giorni) and (a148.index.to_numpy() == giorni).all())
    ds = float(abs(mio_s["sharpe"] - s148["sharpe"]))
    esito("capitale_fisso_280_contro_variante_A_148", stessi and ds <= 0.02, {"sharpe_mio": mio_s["sharpe"], "sharpe_148": s148["sharpe"], "differenza": ds, "stessi_giorni": stessi,
                                                                              "annuo_mio": mio_s["annuo"], "annuo_148": s148["annuo"], "discesa_mia": mio_s["discesa"], "discesa_148": s148["discesa"],
                                                                              "ordini_saltati_mio": r280["ordini_saltati"], "ordini_voluti_mio": r280["ordini_voluti"]})
    # a capitale fisso 280 anche con la regola del bot (solo per mostrare quanto cambia la lettura delle chiusure)
    rb = motore(dt["pes"]["G1"], cx["R"], cx["F"], dt["O"], dt["decide"]["G1"], 280.0, dt["vmin"], dt["passo"], dt["qmin"], dt["Cb"], dt["Cs"], minimi=True, cresce=False, regola="bot")
    sb = an.sintesi(pd.DataFrame({"netto": rb["x"]}, index=giorni))
    ris["per_capire_280_regola_bot"] = {"sharpe": sb["sharpe"], "annuo": sb["annuo"], "discesa": sb["discesa"]}
    # controllo 3: prova a secco del calcolo del chiuso (conti vuoti dal 1 gennaio 2024, lunedi')
    i0s = int(np.flatnonzero(giorni == GIORNO_PROVA_SECCO)[0])
    assert i0s % 7 == 0
    secco = corri_finestra(cx, dt, i0s)
    ok_secco = all(m["saldo_finale_usdt"] > 0 and m["fermato_al_giorno"] is None for (m, _) in secco.values())
    esito("prova_a_secco_chiuso_dal_2024", ok_secco, {"giorni": int(len(giorni) - i0s), "saldi": {f"{n}|{ch}": m["saldo_finale_usdt"] for (n, ch), (m, _) in secco.items()}})
    ris["tutti_passano"] = not fallite
    ris["fallite"] = fallite
    (RIS / "controllo_sviluppo.json").write_text(json.dumps(ris, indent=1, default=conv))
    print(f"[controlli] {len(ris['controlli'])}, falliti {len(fallite)} {fallite} ({time.time() - t0:.0f}s)", flush=True)
    # le 15 serie del 2021-2024
    out = corri_finestra(cx, dt, 0)
    nota = "sviluppo 2021-2024; controlli: " + ("tutti passati" if not fallite else "FALLITI " + ",".join(fallite))
    salva_e_registra(out, giorni, "sviluppo", cm, nota)
    for nome_c, c in ris["controlli"].items():
        prove.registra(ID, "controllo_" + nome_c, {"controllo": nome_c}, "controllo", ris["giorni"], {k: v for k, v in c.items() if k != "ok"}, "regge" if c["ok"] else "NON regge",
                       note="controllo, non variante", seme=SEME, commit=cm)
    ris_s = {f"{n}|{ch}": m for (n, ch), (m, _) in out.items()}
    (RIS / "risultati_sviluppo.json").write_text(json.dumps({"commit": cm, "giorni": len(giorni), "serie": ris_s}, indent=1, default=conv))
    (RIS / "tabella_sviluppo.md").write_text("\n".join(tabella(out, "Sviluppo 2021-2024")) + "\n")
    print("strategia | senza minimi x | saldo 10.000 | saldo 1.000 | Sharpe (sm/10k/1k) | saltati 10k/1k")
    for n in NOMI:
        a, b, c = out[(n, "senza_minimi")][0], out[(n, "10000")][0], out[(n, "1000")][0]
        print(f"{n:8s} x{a['rendimento'] + 1:6.2f} | {b['saldo_finale_usdt']:10,.0f} | {c['saldo_finale_usdt']:9,.0f} | {a['sharpe_365']:.2f}/{b['sharpe_365']:.2f}/{c['sharpe_365']:.2f} | "
              f"{b['quota_ordini_saltati'] * 100:.0f}%/{c['quota_ordini_saltati'] * 100:.0f}%")
    print(f"fatto {time.time() - t0:.0f}s")
    return 0 if not fallite else 1


# ------------------------------------------------------------------------------------------------------------- chiuso
def chiuso() -> int:
    from research.src import vault
    vault._deve_essere_aperto(PROVA)                       # prima di ogni lettura
    t0 = time.time()
    cm = commit()
    cx = contesto_chiuso()
    giorni = cx["giorni"]
    ultimo = int(giorni[-1])
    if ultimo < GIORNO_INIZIO_CHIUSO + 6:
        print("nessuna settimana intera nel periodo chiuso")
        return 1
    i0 = int(np.flatnonzero(giorni == GIORNO_INIZIO_CHIUSO)[0])
    assert i0 % 7 == 0
    dt = prepara_dati(cx)
    out = corri_finestra(cx, dt, i0)
    ultimo_data = str(pd.to_datetime(ultimo * 86400, unit="s").date())
    RIS.mkdir(parents=True, exist_ok=True)
    salva_e_registra(out, giorni[i0:], "chiuso", cm, f"periodo chiuso aperto una volta per la prova 283, fino al {ultimo_data}")
    (RIS / "risultati_chiuso.json").write_text(json.dumps({"commit": cm, "ultimo_giorno": ultimo, "ultimo_giorno_data": ultimo_data, "giorni": len(giorni) - i0,
                                                          "serie": {f"{n}|{ch}": m for (n, ch), (m, _) in out.items()}}, indent=1, default=conv))
    md = ["# Prova 283, periodo chiuso (aperto una volta per decisione del proprietario)", "",
          f"Dal 30 dicembre 2024 al {ultimo_data}: {len(giorni) - i0} giorni, conti vuoti il 30 dicembre 2024. Programma `research/programma7/duecentottantatreesima.py`, commit {cm}. "
          "Nessuna decisione: i numeri vanno al proprietario.", ""] + tabella(out, "Chiuso 2025-2026")
    (QUI / "RISULTATI_DUECENTOTTANTATREESIMA_CHIUSO.md").write_text("\n".join(md) + "\n")
    print(f"ultimo giorno {ultimo_data} ({len(giorni) - i0} giorni) {time.time() - t0:.0f}s")
    for n in NOMI:
        a, b, c = out[(n, "senza_minimi")][0], out[(n, "10000")][0], out[(n, "1000")][0]
        print(f"{n:8s} senza minimi x{a['rendimento'] + 1:7.2f} | 10.000 -> {b['saldo_finale_usdt']:11,.0f} | 1.000 -> {c['saldo_finale_usdt']:9,.0f}")
    return 0


def continuo() -> int:
    """Richiesta del proprietario del 20 dicembre 2026 («dal 2021 ad oggi al 300% e con il capitale guadagnato che viene sempre reinvestito»): le 15 serie
    in una corsa sola dal 4 gennaio 2021 all'ultimo giorno del periodo chiuso, conti che partono da 1.000 e da 10.000 USDT il 4 gennaio 2021 e crescono.
    Stesso motore e stessi dati del `chiuso` (apertura 283); nessuno stop, come il resto della prova."""
    from research.src import vault
    vault._deve_essere_aperto(PROVA)                       # prima di ogni lettura
    t0 = time.time()
    cm = commit()
    cx = contesto_chiuso()
    giorni = cx["giorni"]
    ultimo_data = str(pd.to_datetime(int(giorni[-1]) * 86400, unit="s").date())
    dt = prepara_dati(cx)
    out = corri_finestra(cx, dt, 0)
    RIS.mkdir(parents=True, exist_ok=True)
    salva_e_registra(out, giorni, "continuo", cm, f"corsa continua dal 2021-01-04 al {ultimo_data}, richiesta del proprietario del 20 dicembre 2026")
    (RIS / "risultati_continuo.json").write_text(json.dumps({"commit": cm, "dal": str(pd.to_datetime(int(giorni[0]) * 86400, unit="s").date()), "al": ultimo_data,
                                                            "serie": {f"{n}|{ch}": m for (n, ch), (m, _) in out.items()}}, indent=1, default=conv))
    md = ["# Prova 283, dal 2021 a oggi in una corsa sola (richiesta del proprietario del 20 dicembre 2026)", "",
          f"Dal 4 gennaio 2021 al {ultimo_data}, conti da 1.000 e da 10.000 USDT che crescono (il guadagno si reinveste), al 300%, con i minimi degli ordini di "
          f"Binance; nessuno stop. Programma `research/programma7/duecentottantatreesima.py`, commit {cm}.", ""] + tabella(out, "Dal 2021 a oggi")
    (QUI / "RISULTATI_DUECENTOTTANTATREESIMA_CONTINUO.md").write_text("\n".join(md) + "\n")
    print(f"dal 2021 al {ultimo_data} ({len(giorni)} giorni) {time.time() - t0:.0f}s")
    for n in NOMI:
        a_, b, c = out[(n, "senza_minimi")][0], out[(n, "10000")][0], out[(n, "1000")][0]
        print(f"{n:8s} senza minimi x{a_['rendimento'] + 1:9.1f} | 10.000 -> {b['saldo_finale_usdt']:14,.0f} | 1.000 -> {c['saldo_finale_usdt']:12,.0f} | "
              f"discesa {c['discesa_fine_giorno']:.1%}")
    return 0


if __name__ == "__main__":
    modo = sys.argv[1] if len(sys.argv) > 1 else ""
    if modo == "sviluppo":
        sys.exit(sviluppo())
    if modo == "chiuso":
        sys.exit(chiuso())
    if modo == "continuo":
        sys.exit(continuo())
    print("uso: sviluppo | chiuso | continuo")
    sys.exit(2)
