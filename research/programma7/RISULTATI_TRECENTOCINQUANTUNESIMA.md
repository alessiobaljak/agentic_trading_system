# Prova 351 — risultati (2021-2024)

## Riepilogo
Nessuna delle tre versioni passa l'esame. Nessuna ha netto positivo sul conto composto, nessuna ha tutti gli anni positivi, il t robusto più alto è 0,51 (ne servono 3) e la probabilità che non sia fortuna più alta è 0,69 (ne serve 0,80). Il periodo chiuso non è stato letto.

| | A (principale) | B | C |
|---|---|---|---|
| netto composto | -69,2% | -79,6% | -2,5% |
| somma delle settimane | -95,7% | -117,4% | +55,4% |
| t robusto | -1,53 | -1,50 | 0,51 |
| probabilità che non sia fortuna | 0,06 | 0,06 | 0,69 |
| anni negativi | 2021, 2023, 2024 | 2021, 2022, 2023, 2024 (composto) | 2022, 2024 (composto) |
| esame | NON PROMETTENTE | NON PROMETTENTE | NON PROMETTENTE |

Per l'esame (somma delle settimane, anno del lunedì) gli anni non positivi sono 2021, 2023 e 2024 per A e B, e il solo 2022 per C.

## La prova come è scritta
File di regole `TRECENTOCINQUANTUNESIMA.md`, con i nove punti di «Chiuso prima del calcolo». Differenza annua del contratto a tre mesi in moneta sul perpetuo, media di 7 giorni, confronto la domenica con l'80° e il 20° percentile di 90 giorni. Ordini il lunedì alle 00:00, 50% Bitcoin e 50% Ether. A: venduto quando alta. B: venduto quando alta, comprato quando bassa. C: comprato quando non è alta.

## Implementazione
* Programma: `research/programma7/trecentocinquantunesima.py`, lanciato sul commit b9e6166e (non salvato in git: il commit spetta alla sessione principale).
* Dati: solo `lettori` (contratti a tre mesi, candele a 1 ora, funding). Nessuno scaricamento.
* File in `research/programma7/risultati_trecentocinquantunesima/`: `riassunto.json`, `settimane.csv`, `giorni.csv`, `operazioni.csv`, `giorni_segnale_domeniche.csv`.
* Seme 351. Commissione 0,05% e scarto 0,01% per lato, funding vero, quantità al passo e minimi veri.

## Versioni provate
Tre (A, B, C). Registro `research/trials/trecentocinquantunesima.csv`, sei righe: le prime tre «INTERROTTA» (errore mio, nome sbagliato della colonna del funding, nessun numero prodotto), le altre tre con i risultati.

## Risultati per versione

| | A | B | C |
|---|---|---|---|
| operazioni | 26 | 55 | 26 |
| durata media (giorni) | 32 | 29 | 80 |
| quota vinte | 46% | 51% | 54% |
| Sharpe settimanale (52) | -0,74 | -0,67 | 0,26 |
| Sharpe su 365 giorni | -0,68 | -0,58 | 0,27 |
| discesa a mezzanotte | -69,2% | -79,6% | -76,1% |
| discesa ai prezzi peggiori | -71,1% | -80,8% | -78,9% |
| spese (somma, quota del conto) | 1,8% | 3,4% | 1,7% |
| funding (+ incassato) | +33,0% | +29,4% | -25,3% |
| spese per operazione sul nozionale d'entrata | 0,13% | 0,12% | 0,13% |
| esposizione massima | 163% | 163% | 103% |
| ritocchi saltati per il minimo | 25 | 67 | 147 |

Nessuna apertura saltata per il minimo. I giorni 1-3 gennaio 2021 sono in contanti. Dopo il 29 dicembre 2024 resta solo il costo di chiusura (C: -0,06%).

## Per anno
Anni sui giorni veri. «Netto» è composto. Somma, lordo, spese e funding sono somme dei rendimenti giornalieri.

| | netto | somma | lordo | spese | funding | entrate | chiuse | durata | vinte | vincita media | perdita media | uscite per segnale / fine |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A 2021 | -29,8% | -24,4% | -44,5% | 0,68% | +20,7% | 10 | 10 | 24 | 50% | +5,0% | -17,7% | 10/0 |
| A 2022 | +24,4% | +24,1% | +24,2% | 0,15% | +0,1% | 3 | 3 | 19 | 100% | +16,2% | nessuna | 3/0 |
| A 2023 | -34,8% | -38,2% | -42,8% | 0,56% | +5,1% | 9 | 7 | 34 | 57% | +6,1% | -25,6% | 7/0 |
| A 2024 | -45,9% | -55,6% | -62,3% | 0,38% | +7,1% | 4 | 6 | 50 | 0% | nessuna | -22,0% | 6/0 |
| B 2021 | -45,4% | -37,2% | -55,5% | 0,86% | +19,2% | 13 | 13 | 31 | 46% | +4,6% | -19,6% | 13/0 |
| B 2022 | -5,4% | +4,1% | +5,9% | 0,90% | -0,9% | 16 | 16 | 22 | 62% | +9,5% | -15,4% | 16/0 |
| B 2023 | -27,0% | -25,8% | -29,5% | 1,00% | +4,7% | 17 | 15 | 25 | 67% | +4,9% | -15,3% | 15/0 |
| B 2024 | -45,8% | -53,2% | -59,0% | 0,64% | +6,4% | 9 | 11 | 39 | 18% | +10,0% | -17,4% | 11/0 |
| C 2021 | +54,2% | +68,9% | +84,0% | 0,59% | -14,5% | 10 | 8 | 49 | 88% | +26,5% | -22,2% | 8/0 |
| C 2022 | -54,8% | -57,1% | -54,4% | 0,20% | -2,5% | 3 | 3 | 224 | 0% | nessuna | -46,4% | 3/0 |
| C 2023 | +48,8% | +44,3% | +47,9% | 0,49% | -3,1% | 7 | 9 | 57 | 56% | +20,9% | -3,4% | 9/0 |
| C 2024 | -6,1% | +2,3% | +7,9% | 0,38% | -5,2% | 6 | 6 | 84 | 33% | +24,3% | -13,2% | 4/2 |

Vincite e perdite medie sono in percentuale del nozionale d'entrata. Tutti gli anni hanno meno di 30 operazioni: **pochi casi**.

**Perdite peggiori** (sul nozionale d'entrata):
* A: BTC -35,0% ed ETH -34,8% (venduti dal 21 ottobre al 16 dicembre 2024), ETH -28,8% (gennaio-marzo 2023).
* B: ETH -35,7% (ottobre-dicembre 2024), ETH -33,6% (comprato, maggio-agosto 2021), ETH -32,8% (comprato, gennaio-febbraio 2022).
* C: BTC -70,8% (dal 15 novembre 2021 al 25 luglio 2022), ETH -63,4% (fino al 31 ottobre 2022).

## Controlli scritti prima

| | A | B | C |
|---|---|---|---|
| solo Bitcoin (50%), netto composto | -34,6% | -41,3% | +14,0% |
| solo Ether (50%) | -47,3% | -61,0% | +13,1% |
| spostate: almeno altrettanto per netto (su 200) | 173 | 182 | 169 |
| spostate: almeno altrettanto per Sharpe | 165 | 181 | 167 |
| mediana delle spostate, netto | -45,7% | -31,9% | +69,9% |
| senza i 5 giorni migliori | -83,0% | -89,5% | -49,5% |
| senza la settimana migliore | -74,9% | -83,4% | -18,9% |
| un'ora più tardi | -70,4% | -79,5% | -10,4% |

**C contro il comprato sempre** (metodo, punto 58): non fa meglio. Comprato sempre: +112,3% composto, Sharpe settimanale 0,62, discesa -76,2% (anni +79,5%, -64,9%, +106,7%, +62,9%). C: -2,5% e 0,26.

**Sguardo nel futuro:** ogni domenica ricalcolata con i soli dati fino a quel giorno dà lo stesso stato (0 differenze).

**Domeniche non calcolabili:** solo il 3 settembre 2023, per Bitcoin ed Ether.

**Conteggi delle regole:** coincidono tutti (settimane alte e basse, entrate nello stato alta).

**Ricalcolo separato** (settimane dalle aperture del lunedì, senza arrotondamenti né spese): A -70,0%, B -80,8%, C -4,6%, correlazione settimanale con il programma da 0,9985 a 0,9999.

**Non fatti:** anni 2018-2020 (regole, punto 9); rilettura al minuto dei dieci giorni peggiori (solo per versioni che passano); nessun minuto scaricato.

## Sensibilità alle versioni vicine
Le tre versioni usano lo stesso segnale. A e B (che vendono) perdono molto; C (che lo usa come freno) resta intorno a zero e sotto il comprato sempre. Nessun altro valore è stato provato.

## Anomalie e possibili errori
* Nelle versioni che vendono l'esposizione sale fino al 163% del conto fra due lunedì (il prezzo sale e il conto scende). Il metodo, punto 53, lo ammette. La liquidazione non è simulata; il conto non è mai arrivato a zero.
* Il funding incassato da A e B (+33% e +29%) non compensa la perdita sul prezzo.
* La somma delle settimane di C è +55% mentre il conto composto è -2,5%.
* Il blocco sulle prove indipendenti ha fermato il primo comando: il programma scriveva la cartella dei risultati come modello con una variabile. L'ho riscritto con il nome per intero della cartella di questa prova. Nessun file di altre prove è stato letto.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole che ho dovuto scegliere
* Un'operazione è una moneta su un lato dall'apertura alla chiusura; i ritocchi del lunedì ne fanno parte.
* Nelle 200 estrazioni si spostano i 208 stati usati dal 4 gennaio 2021 al 23 dicembre 2024; il 30 dicembre si chiude comunque.
* «Giorno valido»: anche un volume zero del contratto lo avrebbe escluso (metodo, punto 10); non è mai successo.
* «Senza i 5 giorni migliori»: i cinque giorni contano zero.

## Fatti per la scheda
1. `lettori.funding` restituisce le colonne `ts` (millisecondi) e `tasso`.
2. Con il buco del 28-31 agosto 2023 nei contratti in moneta, una media di 7 giorni che ne chiede 5 validi non si calcola il 3 settembre 2023.
3. Il blocco sulle prove indipendenti ferma un comando che scrive la cartella dei risultati con una variabile nel nome: va scritta per intero.
