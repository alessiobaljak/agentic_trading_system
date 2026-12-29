# Prova 214: le notizie dei vicini di casa (società con sede nella stessa zona, settori diversi)

Regole scritte il 29 dicembre 2026, prima di ogni calcolo di rendimento. Ogni strategia è indipendente (`REGOLE_COMUNI.md`, sezione 4).

## Perché dovrebbe funzionare
Società con sede nella stessa zona condividono lavoro, clienti, affitti e clima degli affari. Gli analisti però sono divisi **per settore**, non per zona:
quello che si vede nel prezzo del vicino di un altro settore arriva con ritardo. Chi paga: chi non guarda fuori dal proprio settore.

Fonte: Parsons, Sabbatucci, Titman, «Geographic Lead-Lag Effects», Review of Financial Studies 33(10), 2020
(econpapers.repec.org/RePEc:oup:rfinst:v:33:y:2020:i:10:p:4721-4770.): ordinamento sul rendimento del mese prima dei vicini di altri settori, tenuta un mese,
circa 5-6 punti l'anno corretti per il rischio, lungo e corto. Dopo la pubblicazione può reggere meno. Nessun video specifico.

Parenti per nome: 82 (settori che anticipano il mercato), 187 (gemelli di testo). Domanda diversa: il legame è la **sede**, fra settori diversi.

## Dati (gratuiti)
* Sede al momento del deposito: file trimestrali della SEC «Financial Statement Data Sets» (`sec.gov/files/dera/data/financial-statement-data-sets/AAAAqN.zip`),
  `sub.txt`: `cik`, `sic`, `cityba`, `stprba`, `zipba`, `filed`. Dal 2015 al 2024 (controllato il 29 dicembre sul primo trimestre 2024: 4.595 società americane,
  81 città con almeno 10). Circa 124 MB a file: si legge e si tiene solo `sub.txt` ridotto. User-Agent generico del codice.
* Prezzi: barre Alpaca dal 2016 (anche società uscite), `rettifiche.correggi()`, via le barre a volume zero, legame società e prezzi con `legame.attacca()`.

## Universo e segnale
* Universo, rifatto ogni mese: le 1.500 azioni ordinarie americane con più scambio in dollari nei 12 mesi prima (quelli disponibili all'inizio), prezzo almeno 5 $.
* Zona: le prime 3 cifre del codice postale della sede dell'ultimo 10-K o 10-Q depositato prima della fine del mese.
* Settore: i 12 gruppi di Fama e French dal codice SIC.
* Segnale: media semplice del rendimento del mese appena chiuso delle società della stessa zona e di **settore diverso** (almeno 5 vicini, altrimenti il titolo è fuori),
  meno la media dell'universo. Noto alla chiusura dell'ultima seduta del mese.

## Esecuzione e quote
* Entrata alla chiusura della **prima seduta del mese dopo** (un giorno di margine per calcolare), tenuta un mese.
* V1: 70% SPY, 30% lungo il quinto più alto, 30% corto il quinto più basso, parti uguali (lunghi 100%, nessun debito).
* V2: 70% SPY, 30% lungo il quinto più alto.
* Spese per lato: 0,02% fra le 100 più scambiate, 0,05% le altre; prestito dei corti 3% l'anno, corti non facili da prestare esclusi quando si sa; tasse SEC e FINRA;
  dividendi; margine dei corti di `stock/README.md`.

## Versioni (due, scritte ora; fissata V1)
V1 e V2.

## Lettura scritta prima (febbraio 2016 - 2024)
V1 passa solo se valgono tutte:
1. rendimento annuo composto sopra lo SPY degli stessi giorni **e** discesa più grande non peggiore (criterio del proprietario);
2. probabilità, con lo sconto per le 2 versioni, che lo Sharpe di V1 sia sopra quello dello SPY almeno 0,80 (`prova_001/esame.py`, `esame(x, confronto=spy, contanti=c, sharpe_versioni=[V1,V2], n_versioni=2)`);
3. la serie differenza V1 meno SPY, con lo sconto per le 2 versioni, ha probabilità almeno 0,80 (`n_versioni=2`).
4. con il segnale rimescolato (sotto) la condizione 1 passa al massimo in 5 giri su 100.
Accanto, sempre riportato e fuori dalla lettura: l'esame intero (ogni anno positivo, t da 3), come dice `stock/VAULT.md` (23 dicembre 2026).
**Segnale rimescolato**: 1.000 volte, le sedi si assegnano a caso fra le società (stesso numero di società per zona, settori invariati); si conta quante volte
passano le condizioni 1, 2 e 3, e la 1 da sola.

## Periodo chiuso (solo se passa e il revisore dice PASS)
Stesso codice, solo V1: nel 2025-2026 rende più dello SPY degli stessi giorni con discesa non peggiore.

## Cosa la farebbe fallire
Effetto consumato; lavoro da casa dal 2020 (la sede conta meno); il segnale è solo tendenza di settore travestita; giro mensile intero che mangia il margine.

## Stima di chi propone (giudizio, non misura)
Se riesce: 0,5-2 punti l'anno sopra lo SPY. Probabilità di passare il criterio del proprietario 0,2; tutta la lettura 0,06.

## Correzione prima del calcolo (sessione principale, 29 dicembre 2026)
La condizione 2 chiedeva l'esame intero, con ogni anno positivo: per `stock/VAULT.md` quello si riporta accanto, e la lettura è il criterio del proprietario più la probabilità. Aggiunta la soglia del segnale
rimescolato (condizione 4). Nessun rendimento guardato.
