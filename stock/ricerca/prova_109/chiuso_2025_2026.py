"""Prova 109, periodo chiuso 2025-2026 (17 dicembre 2026; ricerca/CHIUSO_TUTTE.md, sezione «Prove dalla 97 alla 110», fissata il 19 dicembre).
Versione fissata: V3 (raggruppamenti venduti allo scoperto, tenuti 126 giorni di borsa, coperti con lo SPY). Serie sul conto con i contanti dentro (oltre i contanti = serie - contanti).
Importa prova.py SENZA modificarlo (carica, eventi_validi, cand_da, seleziona, simula, VARIANTI): cambiano solo la cartella dei dati (dati_chiuso/, scaricata con scarica_chiuso.py:
eventi 2016-2026, barre raw e split dal 2015-06-01 al 11/12/2026 di tutti i simboli) e la fine dei dati (vault.FINE_SVILUPPO = 11/12/2026, a runtime) e i contanti (chiuso_g1.contanti).
Letture della prova mantenute: eventi con uscita (entrata + 126 giorni) oltre l'ultimo giorno tolti e contati; titolo senza barre chiuso all'ultima barra; tetto di 20 eventi aperti insieme.
La serie si rifa dal 2016 e si misura dal 2/1/2025. Lancio: python3 -m stock.ricerca.prova_109.chiuso_2025_2026"""
from __future__ import annotations

import json
from datetime import datetime, timezone

import numpy as np
import pandas as pd

from stock.ricerca import chiuso_g1 as g
from stock.ricerca import vault
from stock.ricerca.prova_109 import prova as P

NOME = "V3"
VERSIONE = "V3 (corto 126 giorni coperto SPY)"
QUI = P.QUI
RIS = QUI / "risultati"
DATI = QUI / "dati_chiuso"


def main() -> None:
    assert vault.aperta(109), "prova 109 non aperta (vault.segna_apertura va fatto prima)"
    g.sposta_fine()
    P.DATI = DATI
    P.contanti_giornalieri = g.contanti          # solo se simula lo chiamasse: gli passiamo comunque cont
    d = P.carica()
    ev = P.eventi_validi(d)
    p = P.VARIANTI[NOME]
    cand = P.cand_da(ev, d, p.get("rapporto_min"), p.get("calo126"))
    scelti, st = P.seleziona(d, cand, p["H"])
    idx = d.cal[d.T0:]
    cont = g.contanti(idx)
    x, evo = P.simula(d, scelti, p["hedge"], cont=cont.to_numpy())
    cal = d.cal
    FINE_OLD = pd.Timestamp("2024-12-31")
    INI = g.INI

    # --- classificazione degli eventi del 2025-2026 (data di entrata D+1 dal 2/1/2025)
    def dt(i): return cal[i]
    chiave_sc = {(c["symbol"], c["D"]) for c in scelti}
    n = dict(candidati=0, entrati=0, oltre_fine=0, senza_uscita=0, saltati_tetto=0)
    for c in cand:
        if dt(c["i1"]) < INI: continue
        n["candidati"] += 1
        k = (c["symbol"], c["D"])
        if k in chiave_sc: n["entrati"] += 1
        elif c["i1"] + p["H"] > d.T - 1: n["oltre_fine"] += 1
        elif min(c["i1"] + p["H"], int(d.ultimo[c["s"]])) <= c["i1"]: n["senza_uscita"] += 1
        else: n["saltati_tetto"] += 1
    e1 = ev[ev["D"] >= pd.Timestamp("2025-01-01")]
    n["eventi_2025_26_con_rapporto_2"] = int((d.ev["ex_date"] >= pd.Timestamp("2025-01-01")).sum())
    n["senza_barre_alpaca"] = int((e1["motivo"] == "senza_barre_alpaca").sum())
    n["scartati_filtri_entrata"] = e1[~e1["ok"] & (e1["motivo"] != "senza_barre_alpaca")]["motivo"].value_counts().to_dict()
    n["chiusi_all_ultima_barra"] = int(sum(1 for e in evo if dt(e["i1"]) >= INI and e["ex"] < e["i1"] + p["H"]))
    # eventi di fine 2024 (entrata nel 2024, uscita dal 2025): nella prova erano tolti
    n["entrati_2024_usciti_dal_2025"] = int(sum(1 for e in evo if dt(e["i1"]) <= FINE_OLD and dt(e["ex"]) >= INI))

    # --- serie misurata e SPY tenuto
    spy = pd.read_csv(DATI / "spy_all.csv", parse_dates=["data"]).set_index("data")["Close"]
    spy_r = spy.pct_change().reindex(idx)
    # giorni con posizione aperta (dopo l'entrata fino all'uscita compresa)
    npos = np.zeros(d.T)
    for e in evo: npos[e["i1"] + 1:e["ex"] + 1] += 1
    pos = pd.Series(npos[d.T0:], index=idx)
    # --- controllo sul 2016-2024
    vecchia = pd.read_csv(RIS / "giornaliero_V3.csv", index_col=0, parse_dates=True)["rendimento_oltre_contanti"]
    nuova = (x - cont)
    com = vecchia.index.intersection(nuova.index)
    dif = (vecchia[com] - nuova[com]).abs()
    corr = float(np.corrcoef(vecchia[com], nuova[com])[0, 1])
    fuori = dif[dif > 1e-6]
    # eventi diversi fra vecchia e nuova (chiave simbolo + D)
    evv = pd.read_csv(RIS / "eventi_V3.csv", parse_dates=["D"])
    ch_v = {(r.symbol, r.D) for r in evv.itertuples()}
    ch_n = {(e["symbol"], e["D"]) for e in evo if dt(e["i1"]) <= FINE_OLD}
    solo_nuovi, solo_vecchi = sorted(ch_n - ch_v), sorted(ch_v - ch_n)
    # eventi entrati nel 2024 con uscita oltre il 31/12/2024: erano tolti dalla prova
    # (i1+126 oltre l'ultimo giorno di allora)
    ultimo_vecchio = int(cal.searchsorted(FINE_OLD, side="right")) - 1
    solo_n_oltre = [k for k in solo_nuovi if any(e["symbol"] == k[0] and e["D"] == k[1] and e["i1"] + p["H"] > ultimo_vecchio for e in evo)]
    primo_diff = str(fuori.index[0].date()) if len(fuori) else "nessuno"
    controllo = dict(giorni=int(len(com)), scarto_massimo=float(dif.max()), correlazione=corr, giorni_scarto_sopra_1e6=int(len(fuori)), primo_giorno_con_scarto=primo_diff,
                     eventi_solo_nuovi=len(solo_nuovi), eventi_solo_vecchi=len(solo_vecchi), solo_nuovi_con_uscita_oltre_2024=len(solo_n_oltre),
                     solo_nuovi_esempi=[f"{a} {b.date()}" for a, b in solo_nuovi[:12]], solo_vecchi_esempi=[f"{a} {b.date()}" for a, b in solo_vecchi[:12]],
                     eventi_vecchi=len(ch_v), eventi_nuovi_fino_2024=len(ch_n))
    # serie sullo stesso periodo ma limitata alle date prima del primo evento diverso: scarto sui giorni precedenti
    if len(fuori):
        controllo["scarto_massimo_prima_del_primo_giorno_diverso"] = float(dif[dif.index < fuori.index[0]].max()) if (dif.index < fuori.index[0]).any() else 0.0
    # scarto massimo e correlazione senza gli ultimi giorni dopo l'inizio del 2025 non servono: tutto sul 2016-2024

    # --- elenco eventi con uscita dal 2/1/2025
    righe = []
    for e in evo:
        if dt(e["ex"]) < INI: continue
        r_netto = (e["pnl"] - e["costo"]) / e["N0"]
        righe.append(dict(symbol=e["symbol"], D=e["D"].date(), entrata=dt(e["i1"]).date(), uscita=dt(e["ex"]).date(), giorni=e["ex"] - e["i1"], chiuso_in_anticipo=e["ex"] < e["i1"] + p["H"],
                          dollari_medi=round(e["dv"]), N0=round(e["N0"], 6), pnl_su_posizione=round(e["pnl"] / e["N0"], 5), costo_su_posizione=round(e["costo"] / e["N0"], 5),
                          rendimento_netto_su_posizione=round(r_netto, 5), perde_oltre_una_posizione=bool(r_netto < -1.0),
                          entrata_nel_2024=bool(dt(e["i1"]) <= FINE_OLD)))
    el = pd.DataFrame(righe).sort_values(["entrata", "symbol"])
    el.to_csv(RIS / "chiuso_2025_2026_eventi.csv", index=False)
    perdenti = el[el["perde_oltre_una_posizione"]]
    nuovi25 = el[~el["entrata_nel_2024"]]

    nota = (f"dati Alpaca scaricati con scarica_chiuso.py fino all'11/12/2026 (eventi e barre dal 2015-06 rifatti per intero, perche' i raggruppamenti nuovi cambiano i prezzi aggiustati dei vecchi); "
            f"SPY tenuto = SPY Alpaca con dividendi; serie rifatta dal 2016, misurata dal 2/1/2025. Eventi con entrata dal 2/1/2025: candidati {n['candidati']}, entrati {n['entrati']}, "
            f"saltati per il tetto {n['saltati_tetto']}, tolti perche' l'uscita cade dopo l'11/12/2026 {n['oltre_fine']}, senza barre {n['senza_barre_alpaca']} (su tutti i raggruppamenti con rapporto almeno 2 del 2025-2026: {n['eventi_2025_26_con_rapporto_2']}); "
            f"entrati nel 2024 e usciti dal 2025: {n['entrati_2024_usciti_dal_2025']}; chiusi all'ultima barra: {n['chiusi_all_ultima_barra']}; tipo C0")
    riga = g.misura(x, 109, VERSIONE, QUI, "C0", spy=spy_r, nota=nota)
    # giorni in guadagno sui soli giorni con posizione (come gb.misura)
    xs = x[(x.index >= INI) & (x.index <= g.FIN)]
    c = g.contanti(xs.index)
    e_ = xs - c
    mask = pos.reindex(xs.index).fillna(0) > 0
    riga["giorni_con_posizione"] = int(mask.sum())
    riga["giorni_in_guadagno"] = float((e_[mask] > 0).mean()) if mask.any() else float("nan")
    riga["eventi_entrati_2025_26"] = n["entrati"]
    riga["eventi_con_uscita_dal_2025"] = int(len(el))
    riga["corti_con_perdita_oltre_1_posizione"] = int(len(perdenti))
    pd.DataFrame([riga]).to_csv(RIS / "chiuso_2025_2026.csv", index=False)
    # giornaliero: oltre i contanti e conto
    pd.DataFrame({"conto": xs, "oltre_contanti": e_, "posizioni_aperte": pos.reindex(xs.index), "spy_oltre_contanti": spy_r.reindex(xs.index) - c}).to_csv(RIS / "chiuso_2025_2026_giornaliero.csv")
    (RIS / "chiuso_2025_2026_conteggi.json").write_text(json.dumps(dict(conteggi=n, controllo=controllo, seleziona_tutto_il_periodo=st), indent=1, default=str, ensure_ascii=False), encoding="utf-8")

    come = ("Codice della prova importato (`carica`, `eventi_validi`, `cand_da`, `seleziona`, `simula`, variante V3): corto sul titolo dopo il raggruppamento (ordine alla chiusura di D+1), "
            "coperto con lo stesso importo lungo sullo SPY, tenuto 126 giorni di borsa, posizione 5% del conto, al massimo 20 eventi aperti, prestito 20% annuo, commissioni 0,05% e imposta SEC, "
            "scarti 0,10%/0,25% sul titolo e 0,01% sullo SPY, contanti DTB3 sul conto. Letture: eventi con uscita oltre l'ultimo giorno tolti e contati; titolo senza barre chiuso all'ultima barra; "
            "tetto 20 sul conto. Fine dei dati 11/12/2026.")
    g.scrivi_md(riga, QUI, come)
    pc = lambda v: f"{v * 100:+.1f}%"
    with open(QUI / "CHIUSO_2025_2026.md", "a", encoding="utf-8") as f:
        f.write("\n## Eventi del 2025-2026\n")
        f.write(f"* Raggruppamenti con rapporto almeno 2 nel 2025-2026 (dopo l'1/1/2025): {n['eventi_2025_26_con_rapporto_2']}; senza barre di Alpaca: {n['senza_barre_alpaca']}; scartati dai filtri di entrata: {n['scartati_filtri_entrata']}.\n")
        f.write(f"* Candidati con entrata dal 2/1/2025: {n['candidati']}; entrati: {n['entrati']}; saltati per il tetto di 20: {n['saltati_tetto']}; tolti perche' l'uscita cade dopo l'11/12/2026: {n['oltre_fine']}; senza giorno di uscita: {n['senza_uscita']}.\n")
        f.write(f"* Entrati nel 2024 e usciti dal 2025 (nella prova erano tolti): {n['entrati_2024_usciti_dal_2025']}. Chiusi all'ultima barra (titolo ritirato): {n['chiusi_all_ultima_barra']}.\n")
        f.write(f"* Eventi con uscita dal 2/1/2025: {len(el)} (elenco in `risultati/chiuso_2025_2026_eventi.csv`). Rendimento netto medio per evento: {pc(el['rendimento_netto_su_posizione'].mean())} della posizione; "
                f"mediana {pc(el['rendimento_netto_su_posizione'].median())}; migliore {pc(el['rendimento_netto_su_posizione'].max())}; peggiore {pc(el['rendimento_netto_su_posizione'].min())}.\n")
        f.write(f"* Corti che perdono piu' di 1 volta la posizione (netto): {len(perdenti)}")
        f.write((": " + "; ".join(f"{r.symbol} {r.entrata} {r.rendimento_netto_su_posizione:+.2f}" for r in perdenti.itertuples())) if len(perdenti) else "")
        f.write(".\n\n## Controllo sul 2016-2024 (serie rifatta contro `risultati/giornaliero_V3.csv`)\n")
        f.write(f"* Giorni confrontati {controllo['giorni']}; scarto massimo {controllo['scarto_massimo']:.4f}; correlazione {controllo['correlazione']:.5f}; giorni con scarto sopra 1e-6: {controllo['giorni_scarto_sopra_1e6']}; primo giorno con scarto: {controllo['primo_giorno_con_scarto']}.\n")
        f.write(f"* Eventi della prova: {controllo['eventi_vecchi']}; eventi della serie rifatta con entrata fino al 2024: {controllo['eventi_nuovi_fino_2024']}; solo nuovi: {controllo['eventi_solo_nuovi']} (di cui con uscita oltre il 31/12/2024: {controllo['solo_nuovi_con_uscita_oltre_2024']}); solo vecchi: {controllo['eventi_solo_vecchi']}.\n")
        f.write(f"* Esempi solo nuovi: {controllo['solo_nuovi_esempi']}; esempi solo vecchi: {controllo['solo_vecchi_esempi']}.\n")
        if "scarto_massimo_prima_del_primo_giorno_diverso" in controllo:
            f.write(f"* Scarto massimo prima del primo giorno con scarto: {controllo['scarto_massimo_prima_del_primo_giorno_diverso']:.2e}.\n")
        f.write(f"\nCodice: `chiuso_2025_2026.py`; dati: `dati_chiuso/` (scaricati con `scarica_chiuso.py`); apertura segnata in `stock/ricerca/aperture.json`. Conteggi completi: `risultati/chiuso_2025_2026_conteggi.json`.\n")
    print({k: riga[k] for k in ("giorni", "sharpe_oltre_contanti", "annuo_conto", "discesa_max", "giorni_in_guadagno", "anno_2025", "anno_2026", "spy_sharpe_oltre_contanti", "spy_anno_2025", "spy_anno_2026")})
    print(n)
    print({k: v for k, v in controllo.items() if "esempi" not in k})
    print("perdenti >1 posizione:", len(perdenti), list(zip(perdenti.symbol, perdenti.rendimento_netto_su_posizione)))


if __name__ == "__main__":
    main()
