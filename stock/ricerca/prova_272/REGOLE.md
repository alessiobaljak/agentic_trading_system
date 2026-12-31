# Prova 272 — Le mattine su e i pomeriggi giù, contati per un mese (Akbas, Boehmer, Jiang e Koch 2022)

Scritte il 31 dicembre 2026 da strategy-scout, prima di ogni calcolo. Nessun rendimento guardato. Non cambiano dopo.

## Perché
Akbas, Boehmer, Jiang, Koch, «Overnight returns, daytime reversals, and future stock returns», Journal of Financial Economics
145(3), 2022, 850-875 (doi 10.1016/j.jfineco.2021.09.019). Quando in un mese capitano più spesso del solito giorni con la notte in
salita e la seduta in discesa, il titolo rende di più dopo: all'apertura comprano i piccoli investitori, di giorno i professionisti
vendono e **correggono troppo**, scambiando per rumore anche notizie buone. Perde chi vende di giorno ciò che aveva una notizia vera.
Cosa non è verificato: ho letto solo il riassunto; la definizione del segnale è ricordata e fissata qui da noi; non ho potuto
confermare quanto resta fra i titoli grandi o a pesi per valore. È il punto debole dell'idea.

Parenti (solo nomi): azioni 13, 46, 176, 260. La domanda diversa: non la somma dei rendimenti di notte ma **quante volte** il mese
si è chiuso con il disaccordo notte-giorno, rispetto al solito di quel titolo, tenuto un mese.

## Dati
Barre giornaliere Alpaca `all` (apertura e chiusura) e `raw` (prezzo e volume), già in `stock/ricerca/dati/`; aste di apertura con
`scarica_aste.py`; SPY da `dati/SPY.csv`. Gratuito. Solo fino al 31/12/2024. L'apertura della barra non è sempre quella d'asta:
si usa per il segnale, mentre si scambia al prezzo d'asta.
Strumenti: `simboli_noti()`, `correggi()`; barre a volume zero buttate; FB e META una volta; fondi quotati esclusi con elenco proprio.

## Universo (ultimo giorno del mese t)
Le **500 azioni con il maggior controvalore scambiato** nei 63 giorni prima, chiusura `raw` almeno 5 $, con almeno 13 mesi di barre.

## Segnale (noto dopo la chiusura dell'ultimo giorno del mese t)
Giorno «rovesciato»: apertura `all` sopra la chiusura `all` del giorno prima e chiusura `all` sotto la propria apertura. F = quota
di giorni rovesciati nel mese. Segnale = F del mese t diviso la media di F nei 12 mesi prima (almeno 10 mesi con 15 barre).
Comprati i **50** con il segnale più alto, venduti allo scoperto i **50** più bassi; a parità, prima il controvalore più alto.
Dati dal 2016: la prima decisione è a fine gennaio 2017 (serie 2017-2024).

## Entrata, uscita, quote
Asta di apertura del primo giorno del mese t+1, fino a quella del mese dopo. Pesi uguali. Conto 10.000 $; comprati a frazioni,
venduti a quote intere in giù (si riporta quante posizioni corte restano vuote: con 60 $ per titolo saranno molte).

## Versioni (tre, nessun'altra)
* **V1 (fissata)**: SPY 100% + 30% comprati (50 titoli) + 30% venduti (50 titoli).
* V2: SPY 100% + 30% e 30% con 20 titoli per lato.
* V3: senza scoperto: SPY 70% + 30% nei 50 comprati.

## Spese
Quelle di `stock/README.md`: aste senza scarto, 0,0043 $ per azione per lato, tasse SEC e FINRA, prestito 3% sui corti (accanto 0% come
informazione), dividendi pagati sui corti, debito 6,75% sui lunghi oltre il 100%, margine dei corti controllato ogni giorno.

## Lettura, scritta prima (su V1)
1. Criterio del proprietario: più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di `stock/README.md`, tutte e due almeno 0,80, sconto per **3 versioni**.
3. Segnale rimescolato: 1.000 giri con titoli presi a caso dall'universo di ogni mese, stesse spese; il criterio 1 passa al massimo in
   5 giri su 100.
4. Esame intero: `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`, giudizio di `giudizio.py` (al massimo un anno
   in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80).

**Nel 2025-2026** (solo se passa tutto e il revisore dà PASS): stesso codice; più dello SPY con discesa non superiore, netto positivo,
Sharpe almeno metà di quello 2017-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
L'effetto vive nei titoli piccoli e fra i 500 più scambiati non c'è; con posizioni cambiate quasi tutte ogni mese le spese contano;
le posizioni corte non apribili con 10.000 $; pochi anni (8) per arrivare a t 3.

## Si consegna
`AMBIGUITA.md`, `varianti.csv`, `RISULTATI.md` con ogni condizione e il suo numero, tabella delle versioni contro lo SPY, corti non apribili.

## Stima di chi scrive (non è un risultato)
Se riesce: 1-3 punti l'anno sopra lo SPY. Probabilità di passare tutto fino al 2025-2026: circa 3 su 100.
