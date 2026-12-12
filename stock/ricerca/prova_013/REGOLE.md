# Prova 13: La notte fra azioni con il costo d'asta misurato (regole scritte prima del calcolo, 12 dicembre 2026)

**Dichiarazione: il segnale è GIÀ STATO VISTO.** È lo stesso della prova 6 (variante W = 252 giorni, senza costi Sharpe 1,59, t 4,76), che
non passò perché i costi erano un'ipotesi prudente (metà dei costi pieni). Questa è una prova nuova della **stessa famiglia «notte fra
azioni»** (prove 6 e 12): nessuna finestra nuova, nessun segnale nuovo. Cambia una cosa sola: il costo delle aste non è più supposto ma
**misurato dai dati**. Se il costo misurato è più basso dell'ipotesi, il risultato migliora per una ragione di dati e non per una scelta sul
segnale; il revisore deve poterlo controllare (parte A separata dalla parte B).

## Parte A: misurare il costo degli ordini d'asta (si calcola per prima, scrive `risultati/costi_asta.csv`)
**Cosa si misura.** Lo scostamento fra il prezzo d'asta ufficiale e i prezzi scambiati subito prima e subito dopo, al minuto. Non misura
l'impatto del nostro ordine né il rischio di non essere eseguiti: dice solo quanto l'asta si discosta dal mercato vicino. [Limite scritto.]
* **Giorni**: un giorno di borsa ogni 10 (il 1°, l'11°, il 21° ... della serie dei giorni di SPY 2016-2024), circa 225 giorni. Dentro i giorni
  campionati, tutte le azioni dell'universo del mese (`dati_comuni.universo_mensile(500)`).
* **Dati**: barre Alpaca **non aggiustate** (`adjustment="raw"`: l'aggiustamento per i dividendi sposterebbe il confronto), al minuto e giornaliere,
  stesso giorno. Prezzo d'asta d'apertura A_o = Open della barra giornaliera; prezzo d'asta di chiusura A_c = Close della barra giornaliera.
  Controllo: A_c deve coincidere (entro 0,01%) con il Close della barra al minuto delle 16:00 in almeno il 90% dei casi, e A_o con l'Open della
  barra delle 09:30; se non coincide si scrive la quota e si cambia solo il riferimento, non il metodo.
* **Prezzi di riferimento** (media ponderata col volume: prezzo medio della barra × volume, sulle barre al minuto indicate):
  * Apertura: prima = barre 09:25-09:29 (pre-apertura), dopo = barre 09:31-09:35.
  * Chiusura: prima = barre 15:55-15:59, dopo = barre 16:01-16:05 (dopo la chiusura).
  Un caso (titolo, giorno, asta) si tiene solo se ciascuna delle due finestre ha almeno 2 barre con scambi; si scrive la quota tenuta per gruppo
  (le 100 azioni più scambiate / le altre 400, per mediana a 60 giorni del valore scambiato). Se la quota tenuta è sotto il 50% in un gruppo, lì si
  usa solo il riferimento «prima» (chiusura) o «dopo» (apertura), e lo si scrive.
* **Riferimento R** = media semplice dei due prezzi di riferimento (cancella la deriva lineare). Scarto di un caso = ln(A / R).
* **Le tre statistiche** (per gruppo × asta: mediana sui titoli della media sui giorni; scritte anche per 2016-18, 2019-21, 2022-24):
  1. **C_posizioni**: media di lato × ln(A/R) sui casi in cui la strategia ha davvero una posizione (lato +1 comprato, −1 venduto: alla chiusura
     comprano i lunghi e vendono i corti, all'apertura il contrario). Le posizioni di quei giorni si ricostruiscono con la regola della parte B.
     Se il valore è negativo (guadagno) per il verdetto vale 0.
  2. **C_assoluto** = media di |ln(A/R)| / 2: scenario prudente, come se il lato fosse sempre quello sfavorevole.
  3. **C_solo_tasse**: solo tassa SEC (0,00206% sulle vendite) e prestito, scarto zero: limite alto del guadagno.
* Errore di stima: intervallo al 95% con blocchi per mese (1000 ripetizioni, seme 13) accanto a ogni valore.

## Parte B: la notte con quei costi
* Segnale, universo, lunghi e corti, pesi, entrata alla chiusura di t−1 e uscita all'apertura di t, prestito 3%, tassa SEC: **identici alla prova 6
  variante 3 (W = 252 giorni)**, compresa la correzione dell'universo (`universo_mensile(500)`, `giornalieri_universo(500)`) e i prezzi aggiustati
  per il rendimento. Cambiano solo i costi, per gruppo (top 100 per scambi / altre 400) e per asta (chiusura / apertura), dalla parte A:

| Variante | Costo di ogni lato |
|---|---|
| 1 | C_posizioni (zero se negativo) |
| 2 | C_assoluto |
| 3 | controllo: la metà dei costi pieni come nella prova 6 (deve riprodurre il suo risultato; se la differenza di Sharpe è oltre 0,02 c'è un errore) |

Tre varianti, tutte e sole queste. Vietato cambiare W, 50/50, la parità.

## L'esame
* Serie dei rendimenti giornalieri netti, giorni di borsa 2016-2024. Niente sconto per le prove (decisione dell'11 dicembre 2026 per le azioni; scelta 3
  di `prova_001/VERIFICA.md`): probabilità che non sia fortuna = probabilità che lo Sharpe sia sopra 0 sui giorni efficaci (ritardi di 20 giorni,
  controllo a 65), soglia **0,80**. Accanto, non per il verdetto, lo stesso numero contando tutte le famiglie del registro.
* Anni solari positivi: **tutti** (anche i parziali). t robusto (ritardi di 20 giorni) **almeno 3**.
* Confronto con lo SPY: Sharpe più alto dello SPY tenuto negli stessi giorni (probabilità 0,80 che la differenza sia sopra zero) **e** beta verso lo
  SPY fra −0,3 e +0,3. Si scrivono: rendimento annuo, Sharpe, discesa più grande, beta, alfa con il suo t, giorni in guadagno, i 5 anni peggiori, gli
  ultimi 5 anni (2020-2024) a parte, e il risultato anche senza costi.
* Passa una variante solo se soddisfa tutto. Ogni variante si registra, anche fallita; il numero delle varianti non cambia dopo.
* Famiglia **notte fra azioni** (la stessa delle prove 6 e 12): il conteggio delle famiglie non sale. Si scrive che il segnale è già visto e che la
  parte A usa gli stessi giorni 2016-2024 del test: il costo misurato e il risultato non sono indipendenti. Per questo il periodo chiuso è essenziale.
* **Cosa non prova**: se sul demo gli ordini d'asta non si eseguono o pesano di più, la prova non lo vede; il demo viene prima di ogni soldo vero.

## Il periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`). Si apre una volta sola, per la variante che passa esame e revisione di backtest-auditor, con lo stesso codice: dal
1° gennaio 2025 rendimento netto positivo, Sharpe almeno metà di quello di sviluppo, discesa più grande non oltre 1,5 volte, Sharpe sopra lo SPY, beta
fra −0,3 e +0,3. Nel periodo chiuso si **rimisura** la parte A sui giorni dal 2025 (stessa regola, un giorno ogni 10) e si usa quel costo, non quello
dello sviluppo.

## Cosa si consegna
`RISULTATI.md` (al massimo 20 righe), `varianti.csv`, `prova.py` (parti A e B separate), `risultati/costi_asta.csv`, serie dei rendimenti
giornalieri, `VERIFICA.md` con le ambiguità chiuse, scritto prima del calcolo. **Dati che servono**: barre `raw` al minuto e giornaliere per
circa 225 giorni × 500 azioni (circa 112 mila casi, 4 finestre al minuto per caso): da scaricare, gratuito.
