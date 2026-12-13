"""Prova 37: scrive RISULTATI.md dai numeri di risultati/risultati.json (e dalle note scritte a mano in risultati/note.md, se esistono).
Lancio dalla radice:  python3 -m stock.ricerca.prova_037.scrivi"""
from __future__ import annotations

import json
import subprocess
from pathlib import Path

import numpy as np

QUI = Path(__file__).parent
RIS = QUI / "risultati"
NOMI = {"1_di_serie": "1 di serie", "2_con_volume": "2 con volume", "3_obiettivo_1R": "3 obiettivo 1R", "4_macchina_del_tempo": "4 macchina del tempo"}


def f(x, d=2):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x:.{d}f}"


def pc(x, d=1):
    return "" if x is None or (isinstance(x, float) and not np.isfinite(x)) else f"{x*100:.{d}f}%"


def main():
    j = json.loads((RIS / "risultati.json").read_text(encoding="utf-8"))
    V = j["varianti"]
    nomi = list(V)
    cm = subprocess.run(["git", "rev-parse", "--short", "HEAD"], capture_output=True, text=True, cwd=QUI).stdout.strip()
    prom = {n: bool(V[n]["passa_esame_e_confronto"] and V[n]["p_sconto_4"] >= 0.80) for n in nomi}
    best = max(nomi, key=lambda n: V[n]["sharpe"])
    L = ["# Prova 37: la skill da trader così com'è, 4 varianti (rapporto)\n",
         "Dati e codice: `stock/ricerca/prova_037/`. Regole: `REGOLE.md` (commit 762ceb3), letture scelte: `VERIFICA.md`. Non giudico la credibilità: la valuta il revisore; la promozione la decide il proprietario.\n",
         "## Riepilogo"]
    L.append(f"* Varianti calcolate **{len(nomi)}** su 4 (fallite: 0); registro `varianti.csv`. Giorni di borsa nella serie: {V[nomi[0]]['giorni']} (dal {V[nomi[0]]['inizio']} al 31/12/2024), titoli: i 100 più scambiati del mese prima.")
    L.append("* **Esito secondo l'esame scritto prima** (esame di `prova_001/esame.py` con confronto SPY a 0,80 **e** probabilità con sconto N = 4 almeno 0,80): "
             + "; ".join(f"{NOMI[n]}: **{'promettente' if prom[n] else 'non promettente'}**" for n in nomi) + ".")
    L.append("* Sharpe netto: " + "; ".join(f"{NOMI[n]} {f(V[n]['sharpe'])}" for n in nomi) + f". Sharpe dello SPY sugli stessi giorni: {f(V[best]['sharpe_spy'])}.")
    L.append("* Rendimento medio annuo (somma dei guadagni netti dei giorni diviso 5.000 $, senza composizione): " + "; ".join(f"{NOMI[n]} {pc(V[n]['annuo_somma'])}" for n in nomi) + ".\n")
    L.append("## La prova come è scritta (citata) e scala di tempo")
    L.append("«Si rifà sul passato **la catena delle skill installate** (`trader-entry`, `trader-exit`, `trader-budget`, `trader-risk`, `trader-timemachine`) con i loro **valori di serie**, senza ritocchi, e la si giudica con il metodo di sempre. "
             "Il «trader che decide a mano» si simula come la skill gli dice di decidere: prende il trade solo se la «macchina del tempo» dà un verdetto a favore.» "
             "Catena: intervallo d'apertura dei primi 15 minuti, entrata alla prima chiusura di una barra da 5 minuti sopra il massimo (09:45-15:30), prezzo = apertura del minuto dopo; stop = metà intervallo, obiettivo = entrata + 2 × rischio, "
             "uscita alle 15:55; conto 5.000 $, rischio 50 $ a operazione, ordine massimo 4.000 $, posizione massima 75%, riserva 10%, azioni intere; al massimo 3 operazioni al giorno, perdita massima del giorno 150 $, guadagno/rischio almeno 1; "
             "scarto 0,02% per lato, tasse SEC e FINRA sulle vendite. Scala di tempo: **minuti** (barre da 5 minuti per il segnale, barre al minuto per entrata e uscita), tutto dentro la seduta, nessuna posizione la notte.\n")
    L.append("## Implementazione (file, commit)")
    L.append("`scarica.py` (scarico a gruppi dei minuti e delle barre da 5 minuti, un file per giorno in `stock/ricerca/dati/p37_*`, ignorato da git; riusa i minuti della prova 19), `motore.py` (segnale, piano, misura, storia della macchina del tempo, operazione, costi), "
             "`prova.py` (esegue le 4 varianti, registra, esame, sconto), `scrivi.py` (questo file), `test_prova037_motore.py` (10 controlli: piano, misura, segnale e storia confrontati con le funzioni delle skill importate come libreria su migliaia di casi inventati; "
             f"operazione, costi, aggregazione, contanti). Commit di base al lancio: {cm} (il codice della prova è committato dalla sessione principale dopo il rapporto).\n")
    L.append("## Varianti provate")
    L.append("Totale **4** (nessun'altra): " + "; ".join(f"{NOMI[n]}" for n in nomi) + ". Registro: `stock/ricerca/prova_037/varianti.csv` (una riga per variante, in sola aggiunta). Serie giornaliere nette: `risultati/serie_nette.csv.gz`; ogni operazione: `risultati/operazioni.csv.gz`; tutti i numeri: `risultati/risultati.json`.\n")
    L.append("1. skill di serie (obiettivo 2R); 2. in più volume della barra d'entrata ≥ 1,5 × la media delle barre dell'intervallo; 3. obiettivo 1R; 4. come la 1 ma solo se la storia a 60 giorni dello stesso titolo dà «obiettivo prima» in almeno il 38,3% delle sedute che toccano un lato.\n")
    L.append("## Risultati")
    L.append("| variante | operazioni | rend. annuo (somma) | rend. annuo (composto) | discesa max | discesa max $ | Sharpe | t robusto | p vs SPY | p sconto N=4 | p sconto N=52 | anni non positivi | passa esame e confronto | promettente |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n in nomi:
        r = V[n]
        L.append(f"| {NOMI[n]} | {r['operazioni']} | {pc(r['annuo_somma'])} | {pc(r['annuo_composto'])} | {pc(r['discesa_max'])} | {f(r['discesa_max_usd'],0)} | {f(r['sharpe'])} | {f(r['t_robusto'])} | {f(r['p_batte_spy'])} | "
                 f"{f(r['p_sconto_4'])} | {f(r['p_sconto_52'])} | {','.join(map(str, r['anni_non_positivi']))} | {'sì' if r['passa_esame_e_confronto'] else 'no'} | {'sì' if prom[n] else 'no'} |")
    L.append("\nSharpe su 252 giorni di borsa. Il t robusto usa i giorni efficaci (ritardi 20); con 65 ritardi: " + "; ".join(f"{NOMI[n]} {f(V[n]['t_robusto_65'])}" for n in nomi) + ". «p vs SPY» = probabilità di battere lo SPY (senza sconto). "
             "Motivi per cui l'esame non è passato: " + " | ".join(f"{NOMI[n]}: {'; '.join(V[n]['motivi']) or 'nessuno'}" for n in nomi) + ".\n")
    L.append("### Com'è fatta l'operazione media")
    L.append("| variante | operazioni | quota vinti (netto) | quota vinti (lordo) | R medio lordo | R medio netto | tocca l'obiettivo | tocca lo stop | nessuno dei due | guadagno medio $ (lordo) | netto medio $ | costo medio $ | costo medio (punti base) | valore medio $ | peggiore $ |\n|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for n in nomi:
        r = V[n]
        if r["operazioni"]:
            L.append(f"| {NOMI[n]} | {r['operazioni']} | {pc(r['quota_vinti_netto'])} | {pc(r['quota_vinti_lordo'])} | {f(r['R_medio_lordo'],3)} | {f(r['R_medio_netto'],3)} | {pc(r['quota_obiettivo'])} | {pc(r['quota_stop'])} | {pc(r['quota_nessuno'])} | "
                     f"{f(r['lordo_medio_usd'])} | {f(r['netto_medio_usd'])} | {f(r['costo_medio_usd'])} | {f(r['costo_medio_bp'],1)} | {f(r['valore_medio_usd'],0)} | {f(r['perdita_massima_singola_usd'],0)} |")
    L.append("\n### Giorni in guadagno")
    L.append("| variante | giorni della serie | giorni con operazioni | giorni in guadagno (su tutti i giorni) | giorni in guadagno (fra quelli con operazioni) | volatilità annua |\n|---|---|---|---|---|---|")
    for n in nomi:
        r = V[n]
        L.append(f"| {NOMI[n]} | {r['giorni']} | {r['giorni_con_operazioni']} | {pc(r['giorni_in_guadagno'])} | {pc(r['giorni_in_guadagno_fra_quelli_con_operazioni'])} | {pc(r['volatilita'])} |")
    L.append("\n### Rendimento medio annuo per anno (somma, senza composizione)")
    anni = sorted({a for n in nomi for a in V[n]["per_anno"]}, key=int)
    L.append("| variante | " + " | ".join(anni) + " |\n|---|" + "---|" * len(anni))
    for n in nomi:
        L.append(f"| {NOMI[n]} | " + " | ".join(pc(V[n]["per_anno"].get(a)) for a in anni) + " |")
    L.append("\n### Dall'idea all'ordine (conti delle varianti, somma su tutti i giorni)")
    L.append("«segnali» = titoli con un segnale in giornata; i rifiuti sono prima dell'ordine (non contano fra le 3 operazioni del giorno).\n")
    L.append("| variante | segnali | piano rifiutato (stop troppo stretto) | rifiutata dalla misura | blocco del rischio | senza minuto d'entrata | macchina: meno di 20 sedute o nessuna tocca un lato | macchina: verdetto contrario | giorni-entrata con perdita già realizzata ≥ 150 $ |\n|---|---|---|---|---|---|---|---|---|")
    for n in nomi:
        s = V[n]["stat"]
        L.append(f"| {NOMI[n]} | {s['segnali']} | {s['rifiuto_piano']} | {s['rifiuto_misura']} | {s['blocco_rischio']} | {s['senza_ingresso']} | {s['macchina_senza_verdetto']} | {s['macchina_contraria']} | {s['perdita_realizzata_150']} |")
    L.append("\nMotivi del rifiuto della misura: " + " | ".join(f"{NOMI[n]}: " + ", ".join(f"{k} {v}" for k, v in V[n]["stat"]["dettaglio"].items()) for n in nomi) + ".\n")
    L.append("## Variante migliore e sua sensibilità alle varianti vicine")
    L.append(f"Migliore per Sharpe netto: **{NOMI[best]}**, Sharpe {f(V[best]['sharpe'])}, {V[best]['operazioni']} operazioni, probabilità con sconto N = 4: {f(V[best]['p_sconto_4'])}, N = 52: {f(V[best]['p_sconto_52'])}. "
             "Le altre tre differiscono dalla variante 1 per una sola cosa (volume, obiettivo, macchina del tempo): Sharpe rispetto alla variante 1 → "
             + "; ".join(f"{NOMI[n]} {f(V[n]['sharpe'])} ({f(V[n]['sharpe']-V[nomi[0]]['sharpe'])})" for n in nomi[1:]) + ".")
    note = RIS / "note.md"
    L.append("\n" + (note.read_text(encoding="utf-8") if note.exists() else "## Anomalie e possibili errori di motore o dati\n(da scrivere)\n"))
    (QUI / "RISULTATI.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("scritto RISULTATI.md")


if __name__ == "__main__":
    main()
