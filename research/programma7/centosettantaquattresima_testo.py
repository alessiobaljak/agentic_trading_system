"""Prova 174: scrive PER_IL_PROPRIETARIO.md dai file json dei risultati (solo lettura dei risultati, nessun calcolo nuovo).

Uso:  python3 -m research.programma7.centosettantaquattresima_testo
"""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

RIS = Path(__file__).resolve().parent / "risultati_centosettantaquattresima"
NOMI = ("F5", "A", "B")


def p(x, d=1, segno=True):
    s = f"{100 * x:+.{d}f}%" if segno else f"{100 * x:.{d}f}%"
    return s.replace(".", ",").replace("-", "−")


def riga(titolo, celle):
    return f"| {titolo} | " + " | ".join(celle) + " |"


def breve(data_ora: str) -> str:
    t = pd.Timestamp(data_ora.replace(" UTC", ""))
    mesi = ["gen", "feb", "mar", "apr", "mag", "giu", "lug", "ago", "set", "ott", "nov", "dic"]
    return f"{t.day} {mesi[t.month - 1]} {t.year}" + (f" ore {t.hour}" if ":" in data_ora else "")


def uni(valori):
    return valori[0] if len(set(valori)) == 1 else " / ".join(valori)


def main() -> None:
    r = json.loads((RIS / "risultati.json").read_text())
    a = json.loads((RIS / "avanti.json").read_text())
    R = r["risultati"]
    c = lambda f: [f(R[n]) for n in NOMI]
    s0 = lambda f: [f(R[n], R[n]["senza_stop"]) for n in NOMI]
    L = ["# Prova 174: F5 con più soldi in gioco (200%, 300%, 400%), per il proprietario",
         "Sul passato di Binance dal 4 gen 2021 al 4 ott 2026 (300 settimane), con lo stop del conto vero (tra parentesi: senza stop). "
         "Le colonne sono quanto vale in totale ciò che compri e vendi: 200% = F5 com'è (garanzia 40%), 300% (60%), 400% (80%). "
         "Oltre il 200% i limiti attuali vanno cambiati: decidi solo tu; questa prova non cambia niente.",
         "| | 200% (F5 com'è) | 300% | 400% |", "|---|---|---|---|"]
    for a_ in ("2021", "2022", "2023", "2024", "2025", "2026"):
        L.append(riga(f"Guadagno {a_}" + (" (parziale)" if a_ in ("2021", "2026") else ""),
                      [f"{p(R[n]['per_anno_composto'][a_], 0)} ({p(R[n]['senza_stop']['per_anno_composto'][a_], 0)})" for n in NOMI]))
    L.append(riga("Guadagno sul periodo", [f"{p(R[n]['rendimento_composto'], 0)} ({p(R[n]['senza_stop']['rendimento_composto'], 0)})" for n in NOMI]))
    L.append(riga("Guadagno annuo composto", [f"{p(R[n]['annuo_composto'], 0)} ({p(R[n]['senza_stop']['annuo_composto'], 0)})" for n in NOMI]))
    L.append(riga("Spese / funding incassato all'anno", [f"{p(R[n]['spese_annue_punti'], 1, False)} / {p(-R[n]['funding_annuo_punti'], 1, False)}" for n in NOMI]))
    for chiave, tit in (("discesa_fine_settimana", "Discesa più grande, a fine settimana"), ("discesa_fine_giorno", "a fine giornata (ore 23)"),
                        ("discesa_dentro_chiusure_orarie", "dentro la settimana, chiusure ogni ora"),
                        ("discesa_dentro_caso_peggiore", "dentro la settimana, caso peggiore di ogni ora")):
        L.append(riga(tit, [f"{p(R[n][chiave], 0, False)} ({p(R[n]['senza_stop'][chiave], 0, False)})" for n in NOMI]))
    L.append(riga("Ora peggiore: perdita in una sola ora, chiusure (" + uni([breve(R[n]["perdita_una_ora_chiusure_quando"]) for n in NOMI]) + ")",
                  [f"{p(R[n]['perdita_una_ora_chiusure'], 1, False)}" for n in NOMI]))
    L.append(riga("Ora peggiore: caso peggiore dell'ora (" + uni([breve(R[n]["perdita_una_ora_caso_peggiore_quando"]) for n in NOMI]) + ")",
                  [f"{p(R[n]['perdita_una_ora_caso_peggiore'], 0, False)}" for n in NOMI]))
    L.append(riga("Ora del punto più basso della discesa (chiusure)", [breve(R[n]["ora_punto_piu_basso_chiusure"]) for n in NOMI]))
    L.append(riga("Quante volte lo stop chiude tutto", [str(R[n]["stop_scatti"]) for n in NOMI]))
    L.append(riga("Liquidazioni del conto (1% e 2,5%), con stop (senza)", [f"{R[n]['liquidazioni_1pc']}/{R[n]['liquidazioni_2_5pc']} ({R[n]['senza_stop']['liquidazioni_1pc']}/{R[n]['senza_stop']['liquidazioni_2_5pc']})" for n in NOMI]))
    L.append(riga("Garanzia massima in settimana (ore oltre il 100%)", [f"{p(R[n]['garanzia']['max'], 0, False)} ({R[n]['garanzia']['ore_sopra_100']})" for n in NOMI]))
    L.append(riga("Peso massimo di una moneta (limite 60%)", [f"{p(R[n]['garanzia']['peso_moneta_max_lunedi'], 0, False)} lunedì, {p(R[n]['garanzia']['peso_moneta_max'], 0, False)} in settimana" for n in NOMI]))
    for n, nome in (("A", "300%"), ("B", "400%")):
        ev = R[n]["stop_eventi"]
        L.append(f"Stop a {nome}: " + (", ".join(f"{breve(e['data'])}" + (" (sotto il pavimento)" if e["pavimento_superato"] else "") for e in ev) or "nessuno")
                 + f"; settimane fuori {R[n]['settimane_fuori']}, rendimento perso fuori {p(R[n]['rendimento_perso_settimane_fuori_senza_stop'], 0)}.")
    t = a["tabella"]
    ic = a["settimana_in_corso"]
    L.append("In avanti, paper della ricerca dal 26 ott, 5 settimane intere (mercato / ordini limite): "
             + "; ".join(f"{x} {p(t[k + '_mercato']['composto'])} / {p(t[k + '_limite']['composto'])}" for x, k in (("200%", "F5"), ("300%", "A"), ("400%", "B")))
             + f"; settimana peggiore {p(t['F5_limite']['settimana_peggiore'], 2)} / {p(t['A_limite']['settimana_peggiore'], 2)} / {p(t['B_limite']['settimana_peggiore'], 2)} (nessuna settimana in perdita vera). "
             + f"Con la settimana in corso fino al {breve(ic['fino_al'])} (limite): "
             + " / ".join(p(ic[k]['fino_all_ultimo_giorno_composto_limite']) for k in NOMI) + ".")
    b = a["bot"]
    L.append(f"Il paper del bot (ordini limite, 200%): {p(b['composto_da_10000'])} su 10.000 all'ultima istantanea ({b['ultima']['ora_utc']} UTC); "
             f"la ricerca arriva solo al {breve(a['ultimo_giorno_pannello'])}, quindi i due numeri non sono sullo stesso intervallo.")
    ok = {n: R[n]["criteri_conto_vero"] for n in NOMI}
    L.append("Giudizio, solo descrittivo: sul passato 300% e 400% rendono più di F5 con lo stop (" + p(R["A"]["rendimento_composto"], 0) + " e " + p(R["B"]["rendimento_composto"], 0)
             + f" contro {p(R['F5']['rendimento_composto'], 0)}) senza liquidazioni, ma lo stop scatta {R['A']['stop_scatti']} e {R['B']['stop_scatti']} volte (il massimo scritto è 2) "
             f"e a 400% una moneta supera il 60% in {R['B']['lunedi_peso_moneta_oltre_60']} lunedì: non adatte al conto vero con le regole di oggi. "
             "Il giudizio sulla credibilità lo dà il revisore.")
    (RIS / "PER_IL_PROPRIETARIO.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(len(L), "righe")


if __name__ == "__main__":
    main()
