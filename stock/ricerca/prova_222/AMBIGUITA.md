# Prova 222: letture scelte prima di ogni rendimento

Scritto il 2026-12-30 11:12 UTC, prima di calcolare qualsiasi rendimento.

## Letture
1. **Prezzo d'asta**: quello ufficiale di Alpaca (`/v2/stocks/auctions`, lo scambio più grande con `scarica_aste.scegli`), non il primo scambio della barra giornaliera. Dove l'asta manca si usa la barra giornaliera e si conta.
2. **«La barra delle 09:31»**: l'apertura della barra al minuto marcata 09:31 di New York, non aggiustata.
3. **Dividendi**: dividendo in contanti di Alpaca (`/v1/corporate-actions`), accreditato a chi era comprato alla chiusura del giorno prima dello stacco, una volta sola; controllo incrociato con le barre corrette. Nessun dividendo sul corto aperto e chiuso nello stesso giorno.
4. **Numero di eventi**: comanda la regola (festa: giorno prima), quindi tutti i 108 mesi; i «106 eventi» della stima non cambiano il calcolo.
5. **Contanti**: il capitale fermo rende il tasso di `contanti.py` (buoni del Tesoro a 3 mesi), come vuole l'esame oltre i contanti. Nessun interesse nel giorno dell'evento. Si riporta accanto il numero senza interessi.
6. **Quote intere** in ogni ordine, per difetto (ordini d'asta e vendite allo scoperto senza frazioni). La quantità si calcola sul prezzo di esecuzione.
7. **Debito**: 6,75% / 360 per i giorni di calendario della notte, sulla parte comprata oltre il 100% del conto.
8. **Versione C**: SPY sempre tenuto a quote intere; la sera prima si aggiunge metà conto in SPY e metà in QQQ; all'apertura si vende tutto; alla chiusura si ricompra SPY al 100%.
9. **Rimescolato**: per ogni seme 0-99 e ogni mese un venerdì di calendario a caso fra quelli diversi dal terzo (stessa regola per le feste); escluso quello la cui sera prima è fuori dai dati (1 gennaio 2016).
10. **Criterio 3**: media per evento = media del rendimento netto del conto nel giorno dell'evento (notte più giorno, versione A). «Sopra il 95% dei giri» = strettamente maggiore di almeno 95 medie su 100. «Il criterio 1 passa al massimo in 5» = numero di giri con annuo sopra lo SPY e discesa non peggiore.
11. **Criterio 1**: annuo composto strettamente maggiore e discesa massima in valore assoluto non maggiore. SPY comprato e tenuto senza spese, chiusure d'asta più dividendi, dalla chiusura del 4 gennaio 2016.
12. **Criterio 2**: primo numero = `probabilita_di_battere_lo_spy` di `esame` (con i contanti); secondo = probabilità con lo sconto della serie strategia meno SPY, con gli Sharpe differenza delle 3 versioni e `n_versioni=3`.
13. **Fuori dal voto** (chiesti dalle regole, non sono versioni): solo giorno (B è già la sola notte), solo SPY, solo QQQ (A con tutto il conto su un fondo), 2016-2020 e 2021-2024.

## Dove sta ogni costo di `stock/README.md`
| Voce | Nel calcolo (`prova.py`) |
|---|---|
| Commissione Alpaca 0 | nessuna |
| Aste: 0,0043 $ per azione per lato, scarto 0 | ogni ordine «opg» e «cls» |
| Tassa SEC 20,60 $ per milione sulle vendite | ogni vendita (anche l'apertura del corto), tutto il periodo |
| FINRA 0,000166 $ per azione, massimo 8,30 $ | ogni ordine di vendita |
| Scarto 0,02% | solo sull'entrata corta delle 09:31 |
| Prestito titoli | 0: il corto dura solo in giornata (regole) |
| Dividendi | lettura 3 |
| Debito 6,75% su 360 | lettura 7 |
| Margine | lunghi 25%, corti il più alto fra 5 $ a quota e 30%: controllato a ogni posizione, si scrive il minimo |
| Ricavato dei corti | nessuna versione ha insieme corti e debito |
| Scorpori, bilanci, universo di titoli | non pertinenti (solo SPY e QQQ); le barre a volume zero si controllano |
| Base 10.000 $ | conto di partenza |

## Controllo dei dati (2026-12-30T11:15:36Z): FALLITO, prova ferma
Nessun rendimento calcolato. Dettagli in `RISULTATI.md`. Le letture sopra restano valide per la ripresa.

## Ripresa (2026-12-30 11:19 UTC, prima di ogni rendimento)
14. **Tre dividendi di SPY** (18/3/2016 1,050 $; 15/6/2018 1,246 $; 20/12/2024 1,966 $): aggiunti in `dati.py` come scritto in «Aggiunta sui dati» di `REGOLE.md`. Valgono per strategia, rimescolati e SPY di confronto.
15. **Soglie del mio controllo dei dati** (non sono soglie delle regole), corrette dopo il primo giro: i prezzi si controllano con la chiusura d'asta contro la chiusura Yahoo salvata (al massimo 0,2%), perché la barra giornaliera non è l'asta; l'apertura d'asta contro la barra si riporta soltanto; il confronto dividendi e barre corrette salta le due date dove le barre corrette non hanno il dividendo e tollera 0,2% (QQQ 19/9/2022: le barre corrette contano circa il doppio del dividendo in elenco; si usa l'elenco).
16. **Dettagli del conto**: la spesa di entrata alla chiusura sta nel giorno della sera prima. Nella versione B nessun interesse nel giorno dell'evento, come in A. I dividendi di C restano in contanti fino al riacquisto del mese.
