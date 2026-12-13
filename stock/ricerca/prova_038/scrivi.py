"""Prova 38: scrive RISULTATI.md dai numeri di risultati/risultati.json (e dalle note scritte a mano in risultati/note.md, se esistono).
Lancio dalla radice:  python3 -m stock.ricerca.prova_038.scrivi"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

QUI = Path(__file__).parent
RIS = QUI / "risultati"


def f(x, d=2):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


def pc(x, d=1):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x*100:.{d}f}%"


def main():
    j = json.loads((RIS / "risultati.json").read_text(encoding="utf-8"))
    V = j["varianti"]
    nomi = list(V)
    cm = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    prom = {n: bool(V[n]["passa_esame_e_confronto"] and V[n]["p_sconto_6"] >= 0.80) for n in nomi}
    best = max(nomi, key=lambda n: V[n]["sharpe"])
    s58 = j["sconto_58_calcolato"]
    L = ["# Prova 38: gli schemi giornalieri dello scanner della skill, 6 varianti (rapporto)\n",
         "Dati e codice: `stock/ricerca/prova_038/`. Regole: `REGOLE.md` (commit 82b2c90), letture scelte: `VERIFICA.md`. Non giudico la credibilità: la valuta il revisore; la promozione la decide il proprietario.\n",
         "## Riepilogo"]
    L.append(f"* Varianti calcolate **{len(nomi)}** su 6 (fallite: 0); registro `varianti.csv`. Giorni di borsa nella serie: {V[nomi[0]]['giorni']} (dal {V[nomi[0]]['inizio']} al 31/12/2024); titoli: i 500 più scambiati del mese prima, con i filtri dello scanner.")
    L.append("* **Esito secondo l'esame scritto prima** (`prova_001/esame.py` con confronto SPY a 0,80 **e** probabilità con sconto N = 6 almeno 0,80): "
             + "; ".join(f"{n}: **{'promettente' if prom[n] else 'non promettente'}**" for n in nomi) + ".")
    L.append("* Sharpe netto: " + "; ".join(f"{n} {f(V[n]['sharpe'])}" for n in nomi) + f". Sharpe dello SPY sugli stessi giorni: {f(V[best]['sharpe_spy'])}.")
    L.append("* Rendimento medio annuo (somma dei guadagni netti dei giorni diviso 5.000 $, senza composizione): " + "; ".join(f"{n} {pc(V[n]['annuo_somma'])}" for n in nomi) + ".\n")
    L.append("## La prova come è scritta (citata) e scala di tempo")
    L.append("«Gli schemi giornalieri dello scanner della skill, così come sono [...] con la catena della skill dopo: entrata con `trader-entry` sul livello dello schema, uscita con `trader-exit`, grandezza con `trader-budget`, limiti con `trader-risk` (valori di serie)». "
             "Schemi: `breakout_20d`, `bull_flag`, `reclaim_ma20`, `oversold`, `oversold_bounce`; filtri: prezzo almeno 5 $ (e, dal codice, almeno 1.000.000 azioni scambiate), elenco per dollari scambiati. "
             "Entrata alla prima barra da 5 minuti chiusa sopra il livello fra le 09:45 e le 15:30, al prezzo d'apertura del minuto dopo; stop = metà dell'intervallo d'apertura; obiettivo 2R; chiusura alle 15:55; conto 5.000 $, rischio 50 $, ordine massimo 4.000 $, posizione massima 75%, riserva 10%, al massimo 3 trade al giorno; costi 0,02% per lato più tasse. "
             "Scala di tempo: **giorni** per riconoscere lo schema (chiusure giornaliere), **minuti** per entrata e uscita (barre da 5 minuti e al minuto), tutto dentro la seduta.\n")
    L.append("## Implementazione (file, commit)")
    L.append("`schemi.py` (gli schemi dello scanner per tutti i giorni, vettorizzati), `segnali.py` (lista dei titoli segnalati per giorno, `risultati/segnali.csv.gz`), `scarica.py` (minuti dei soli titoli-giorno con segnale e non già nei file delle prove 19 e 37, in `stock/ricerca/dati/p38_min_*`), "
             "`motore.py` (copia di quello della 37 più l'entrata a livello), `prova.py` (6 varianti, registro, esame, sconto), `scrivi.py`, `test_prova038_schemi.py` e `test_prova038_giorno.py` (schemi ed entrata a livello confrontati con le funzioni delle skill importate come libreria; giorno). "
             f"Commit di base al lancio: {cm} (il codice della prova è committato dalla sessione principale dopo il rapporto).\n")
    L.append("## Varianti provate")
    L.append(f"Totale **{len(nomi)}** (nessun'altra): " + "; ".join(nomi) + ". Registro: `stock/ricerca/prova_038/varianti.csv` (una riga per variante, in sola aggiunta). Serie nette: `risultati/serie_nette.csv.gz`; operazioni: `risultati/operazioni.csv.gz`; numeri: `risultati/risultati.json`.\n")
    L.append("## Risultati")
    L.append("| variante | operazioni | rend. annuo (somma) | rend. annuo (composto) | discesa max | discesa max $ | Sharpe | t robusto | p vs SPY | p sconto N=6 | p sconto N=58 | anni non positivi | passa esame e confronto | promettente |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n in nomi:
        r = V[n]
        L.append(f"| {n} | {r['operazioni']} | {pc(r['annuo_somma'])} | {pc(r['annuo_composto'])} | {pc(r['discesa_max'])} | {f(r['discesa_max_usd'],0)} | {f(r['sharpe'])} | {f(r['t_robusto'])} | {f(r['p_batte_spy'])} | "
                 f"{f(r['p_sconto_6'])} | {f(r['p_sconto_58']) if s58 else 'non calcolato'} | {','.join(map(str, r['anni_non_positivi']))} | {'sì' if r['passa_esame_e_confronto'] else 'no'} | {'sì' if prom[n] else 'no'} |")
    L.append("\nSharpe su 252 giorni di borsa. Il t robusto usa i giorni efficaci (ritardi 20); con 65 ritardi: " + "; ".join(f"{n} {f(V[n]['t_robusto_65'])}" for n in nomi)
             + ". «p vs SPY» = probabilità di battere lo SPY (senza sconto). N = 58 = 6 + 4 (prova 37) + 48 (famiglia della prova 19)" + ("." if s58 else ": non calcolato, la prova 37 non aveva ancora scritto i risultati.")
             + " Motivi per cui l'esame non è passato: " + " | ".join(f"{n}: {'; '.join(V[n]['motivi']) or 'nessuno'}" for n in nomi) + ".\n")
    L.append("### Com'è fatta l'operazione media")
    L.append("| variante | operazioni | quota vinti (netto) | quota vinti (lordo) | R medio lordo | R medio netto | tocca l'obiettivo | tocca lo stop | nessuno dei due | netto medio $ | costo medio $ | costo medio (punti base) | valore medio $ | peggiore $ |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n in nomi:
        r = V[n]
        if r["operazioni"]:
            L.append(f"| {n} | {r['operazioni']} | {pc(r['quota_vinti_netto'])} | {pc(r['quota_vinti_lordo'])} | {f(r['R_medio_lordo'],3)} | {f(r['R_medio_netto'],3)} | {pc(r['quota_obiettivo'])} | {pc(r['quota_stop'])} | {pc(r['quota_nessuno'])} | "
                     f"{f(r['netto_medio_usd'])} | {f(r['costo_medio_usd'])} | {f(r['costo_medio_bp'],1)} | {f(r['valore_medio_usd'],0)} | {f(r['perdita_massima_singola_usd'],0)} |")
    L.append("\n### Giorni in guadagno")
    L.append("| variante | giorni della serie | giorni con operazioni | giorni in guadagno (su tutti i giorni) | giorni in guadagno (fra quelli con operazioni) | volatilità annua |\n|---|---|---|---|---|---|")
    for n in nomi:
        r = V[n]
        L.append(f"| {n} | {r['giorni']} | {r['giorni_con_operazioni']} | {pc(r['giorni_in_guadagno'])} | {pc(r['giorni_in_guadagno_fra_quelli_con_operazioni'])} | {pc(r['volatilita'])} |")
    L.append("\n### Rendimento medio annuo per anno (somma, senza composizione)")
    anni = sorted({a for n in nomi for a in V[n]["per_anno"]}, key=int)
    L.append("| variante | " + " | ".join(anni) + " |\n|---|" + "---|" * len(anni))
    for n in nomi:
        L.append(f"| {n} | " + " | ".join(pc(V[n]["per_anno"].get(a)) for a in anni) + " |")
    L.append("\n### Dall'idea all'ordine (somma su tutti i giorni)")
    L.append("«titoli con lo schema» = titoli-giorno liquidi con lo schema; «segnali» = quelli che chiudono sopra il livello dentro la seduta; i rifiuti sono prima dell'ordine (non contano fra le 3 operazioni del giorno).\n")
    L.append("| variante | titoli con lo schema | senza minuti | segnali | piano rifiutato (stop non sotto l'entrata o troppo stretto) | rifiutata dalla misura | blocco del rischio | senza minuto d'entrata | giorni-entrata con perdita già realizzata ≥ 150 $ |\n|---|---|---|---|---|---|---|---|---|")
    for n in nomi:
        s = V[n]["stat"]
        L.append(f"| {n} | {s['titoli_scansionati_con_schema']} | {s['senza_dati_minuti']} | {s['segnali']} | {s['rifiuto_piano']} | {s['rifiuto_misura']} | {s['blocco_rischio']} | {s['senza_ingresso']} | {s['perdita_realizzata_150']} |")
    L.append("\nMotivi del rifiuto della misura: " + " | ".join(f"{n}: " + ", ".join(f"{k} {v}" for k, v in V[n]["stat"]["dettaglio"].items()) for n in nomi) + f". Giorni a chiusura anticipata riconosciuti: {len(j['giorni_chiusura_anticipata'])}.\n")
    L.append("## Variante migliore e sua sensibilità alle varianti vicine")
    L.append(f"Migliore per Sharpe netto: **{best}**, Sharpe {f(V[best]['sharpe'])}, {V[best]['operazioni']} operazioni, probabilità con sconto N = 6: {f(V[best]['p_sconto_6'])}. "
             "Le varianti sono schemi diversi, non parametri vicini: non c'è un intorno di parametri da guardare; la sesta (tutti insieme) è la somma dei cinque insiemi di segnali con gli stessi limiti del giorno. Sharpe di ogni variante: "
             + "; ".join(f"{n} {f(V[n]['sharpe'])}" for n in nomi) + ".")
    note = RIS / "note.md"
    L.append("\n" + (note.read_text(encoding="utf-8") if note.exists() else "## Anomalie e possibili errori di motore o dati\n(da scrivere)\n"))
    (QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("scritto RISULTATI.md")


if __name__ == "__main__":
    main()
