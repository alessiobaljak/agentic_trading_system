# Prova 311: ambiguità chiuse (31 dicembre 2026, ore 20:15 UTC, prima di ogni rendimento)

1. Entrata: apertura della prima seduta con data successiva a quella dell'accettazione SEC (anche se accettato prima dell'apertura).
2. «Il giorno prima»: ultima seduta prima della data di accettazione (chiusura grezza almeno 1 $) e mediana dei dollari scambiati delle ultime 20 sedute con volume, o quante ce ne sono; senza barre negli ultimi 10 giorni il caso non vale.
3. Fondi: esclusi i depositanti senza codice di settore SEC; società veicolo: codice 6770.
4. Documento letto: il file principale del deposito (o il deposito intero se manca), primi 30.000 caratteri. «Primo documento» = il primo per data, fra quelli trovati dalle due frasi, che passa il riconoscimento; il filtro di prezzo si applica a quello (se non passa, la società è fuori).
   Il riconoscimento: un programma segna i documenti in cui un verbo di approvazione sta vicino al piano; le frasi segnate si leggono a mano, prima di ogni rendimento, e le scelte stanno in `scelte.csv`.
5. Serie della società da `legame_tutte.parquet`; se più d'una, la più scambiata.
6. Prezzi: grezzi (apertura grezza = o_a x c_r / c_a), più i dividendi in contanti e i frazionamenti dalle operazioni societarie di Alpaca, accreditati al giorno di stacco. Così le somme non si contano due volte. Controllo accanto: lo stesso periodo con i prezzi corretti da Alpaca dopo `correggi()`, con le differenze grandi elencate.
7. Uscita: chiusura della 252a seduta dopo quella d'entrata; se la serie finisce prima, ultima chiusura con scambi; posizioni ancora aperte al 31/12/2024 valutate a quella chiusura, senza vendita.
8. Quote: intere (le frazioni ammesse sul passato non si sanno: lettura prudente). Quota = 10% del conto alla chiusura del giorno prima; non oltre i contanti (nella V2, lo SPY) disponibili. Segnali in più: saltati, non recuperati.
9. V2: tutto ciò che non è nelle posizioni è nello SPY (rendimento totale Yahoo, `dati/SPY.csv`), venduto all'apertura quando si compra, ricomprato alla chiusura quando si vende.
10. V3: per ogni società il primo documento definitivo (DEF 14A o DEFM14A) che passa il riconoscimento, col filtro di prezzo a quella data.
11. Caso: stesse date, serie legata a una società nella stessa data, con prezzo grezzo e scambi mediani fra metà e il doppio di quelli del caso vero (se sono meno di 5, fra un quarto e quattro volte); fuori le serie il cui nome è di società veicolo («Acquisition»). Stesse regole di uscita, spese, dividendi.
12. Controllo delle somme (10 casi): presi a caso (seme 311) fra le posizioni della V1, confrontati con i comunicati 8-K del periodo in cui la posizione è tenuta.

## Dove stanno i costi di stock/README.md
| Costo | Dove |
|---|---|
| Commissione 0 | `motore.py` |
| Tassa SEC 20,60 $ per milione venduto e FINRA 0,000166 $ per azione (max 8,30 $) | `motore.py`, su ogni vendita di azioni; tassa SEC anche sullo SPY venduto |
| Scarto 0,05% per lato (0,10% sotto 1 milione al giorno), SPY 0,02% | `motore.py` |
| Dividendi incassati | `motore.py` (operazioni societarie); SPY rendimento totale |
| Interessi sui contanti liberi | `ricerca/contanti.py` |
| Debito, prestito dei corti, margine, adesioni volontarie | non si presentano: niente debito, niente corti, nessuna adesione |

## Aggiunta delle 21:33 UTC
Prova ferma prima di ogni rendimento: 13 casi. Sohu contata fra i 13 (lettura letterale); senza sarebbero 12. `motore.py` e `dati.py` mai eseguiti.

## Seconda ricerca (31 dicembre 2026, prima di ogni rendimento)
Frase aggiunta «plan of liquidation», stesso riconoscimento. Lette a mano le società nuove: Earthstone e Griffin non mettono il piano ai voti; Altaba è registrata come fondo (esclusa); Equity Commonwealth, New York REIT e Fresh Tracks lo mettono ai voti. Casi: 15. Prova chiusa, non misurabile. Senza `asof`: non è servito, nessuna richiesta ad Alpaca.
