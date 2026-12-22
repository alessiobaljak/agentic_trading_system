# Prova 133: fondo a 12 scadenze contro fondo a una scadenza (gas e petrolio), regole scritte prima del calcolo, 22 dicembre 2026

## Perché
Erb e Harvey 2006; Gorton, Hayashi e Rouwenhorst 2013: la forma della curva delle materie prime prevede il rendimento; Mou 2011: chi replica gli indici rinnova i contratti in date note e paga. UNG e USO tengono la scadenza vicina, UNL e USL le spalmano su 12 mesi: la differenza fra i due è la curva, senza bisogno dei dati dei futures (il motivo per cui il 19 dicembre l'idea era in coda). Non dipende dalla borsa. Dichiarato: UNL è sottilissimo (poche migliaia di quote al giorno); si sa a posteriori del crollo di USO nel 2020.

## Dati
Yahoo (e Alpaca dal 2016) giornalieri aggiustati di UNG, UNL, USO, USL, SPY; frazionamenti inversi controllati uno per uno.

## Segnale
Coppia gas e coppia petrolio. Pendenza = rendimento a 63 giorni del fondo a 12 mesi meno quello del fondo vicino. Decisione a fine mese, ordine alla chiusura del primo giorno dopo.

## Varianti (6); ogni coppia: un lato e l'altro per lo stesso valore
| V | Regola |
|---|---|
| V1 | sempre lungo il 12 mesi e corto il vicino, gas, 30% per lato, sopra 100% SPY |
| V2 | segno della pendenza (positiva: lungo il 12 mesi; negativa: il contrario), gas, 30% per lato, sopra 100% SPY |
| V3 | come V2 sul petrolio |
| V4 | V2 e V3 insieme, 20% per lato ciascuna, sopra 100% SPY |
| V5 | V4 senza SPY, 50% per lato ciascuna |
| V6 | come V1 sul petrolio |

Costi per lato: UNG e USO 0,05%, UNL e USL 0,30% (controllo 0,60%); prestito 3% (controllo 10% su UNG). Conto piccolo: l'ordine su UNL non oltre il 5% del controvalore medio con 25.000 $, altrimenti si scrive «non eseguibile».
Controlli: segno spostato a caso di mesi (1.000 volte); la coppia al contrario.

## Periodo, esame, consegne (uguali per le prove 128-133)
* Sviluppo: 1/1/2016 - 31/12/2024 (`stock/VAULT.md`, controllo di `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti il giorno prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)` (sempre oltre i contanti): t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016. Niente sconto per il numero delle prove (decisione dell'11 dicembre).
* Accanto, sempre: **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra quello dello SPY negli stessi giorni E discesa massima non peggiore di quella dello SPY. Si scrivono anche anni, beta, rendimento nel 2018, 2020 e 2022 e nei giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): debito oltre il 100% del conto 6,75% l'anno su 360 giorni; corti: prestito 3% l'anno, dividendi pagati, nessun interesse sul ricavato; margine controllato ogni giorno con chiusura forzata (regole del 19 dicembre), il conto non va sotto zero; somma di lunghi e corti mai oltre 2 volte il conto alla decisione; niente corti di frazioni; tassa SEC 0,00206% sulle vendite.
* Versione **fissata ora** per il periodo chiuso (2/1/2025-11/12/2026): **V2**. Si apre solo se la prova passa esame (o il criterio del proprietario, se il proprietario lo chiede) e revisione, con lo stesso codice.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, test sui conti. Serie controllate (buchi, frazionamenti, simboli riusati, società sparite) prima di entrare.
