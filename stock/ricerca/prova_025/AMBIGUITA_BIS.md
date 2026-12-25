# Prova 25 bis: ambiguità delle regole e come le chiudo (modalità verifica)

Scritto il 25/12/2026 PRIMA di calcolare somiglianze, coperture di peso o rendimenti. Già visto prima di scrivere (solo struttura dei dati, nessun prezzo):
conteggio dei documenti, quota di documenti con voce trovata per anno (circa 98% per i rischi), numero di parole, date di inizio delle tavole.
Regole: `REGOLE_BIS.md`. Risultato di `git status -sb`: albero pulito, quindi il file delle regole è salvato (la storia di git non si legge: il codice del commit non è registrato, registro l'impronta dei file).

## Date e universo
1. La tavola `p176_500_sviluppo` comincia il 1° aprile 2016 e `p176_sviluppo` il 3 gennaio 2017. Uso le tavole come scritto: V0, V1, V2 e le loro basi partono dalla chiusura di aprile 2016; V3 dalla chiusura di gennaio 2017 (V3 non ha il 2016).
2. «Ultima seduta di ogni mese» = ultima seduta del calendario SPY; universo = i simboli con una riga nella tavola in quel giorno. Ultima decisione 29/11/2024; rendimenti fino al 31/12/2024.
3. L'anno 2016, parziale, conta fra i 9 anni della condizione 2.
4. Società: `moduli()` con data di deposito strettamente prima di g e non più vecchia di 540 giorni; con più moduli nella stessa data la società più frequente (come `legame()` della prova 184). Simbolo senza società: non è un cambiatore, resta nella cesta, conta come «senza coppia».
5. Due classi della stessa società hanno lo stesso segnale; il tetto del 5% vale per titolo (simbolo), come scritto.

## Somiglianze
6. Coppia: il 10-K precedente della stessa società accettato fra 275 e 455 giorni prima; se ce n'è più di uno, il più recente. Documenti con lo stesso codice di deposito per più società: resta una sola società (difetto dello scaricatore).
7. tf = numero di volte della parola; idf = ln((1+N)/(1+df)), con N e df sui documenti della stessa parte (testo intero o rischi, non vuoti) accettati in [ora del nuovo − 365 giorni, ora del nuovo), il nuovo escluso. Parola presente ovunque: peso zero.
8. Jaccard: dalle due liste si tolgono le parole con df/N > 0,9 nella stessa finestra.
9. Voce dei rischi non trovata (n = 0) in uno dei due documenti: niente coppia per i rischi.
10. Soglia: 20° percentile (interpolazione lineare) delle somiglianze di TUTTE le coppie (tutte le società) accettate nei 365 giorni strettamente prima del documento; cambiatore se strettamente sotto. Se nella finestra ci sono meno di 100 coppie, il documento non è un cambiatore (si conta). La soglia di un documento è fissata al suo deposito e non cambia dopo.
11. Stato di una società al giorno g: vale solo il suo ultimo 10-K accettato entro le 15:30 di New York di g, se ha al massimo 455 giorni. Se quell'ultimo non ha coppia o voce, non è un cambiatore anche se lo era il precedente.

## Cesta, prezzi, spese
12. Barre giornaliere Alpaca scaricate di nuovo dal 2015 (rettificate `all` e non rettificate `raw`) in `dati/p025bis/`, per i soli simboli delle due tavole.
13. Controvalore = chiusura non rettificata × volume non rettificato; mediana sulle 252 sedute fino a g−1, sui giorni con barra (almeno 20; se meno, peso zero e si conta).
14. Prezzo di ogni giorno = asta di chiusura ufficiale × (chiusura rettificata / chiusura non rettificata) della stessa barra; senza asta, la chiusura rettificata (si conta). Titolo senza più prezzi: resta all'ultimo prezzo noto fino al ribilancio, poi esce; si conta il peso delle uscite.
15. Tetto 5%: i pesi oltre il tetto si tagliano e l'eccesso si ridistribuisce in proporzione finché nessuno supera il 5%.
16. «Le 100 più scambiate» = le prime 100 per la mediana del punto 13 nell'universo del giorno (universo 500). Per l'universo 501-1.500 nessun titolo è fra le 100 più scambiate: 0,05% su tutti (lettura prudente).
17. Spese sul cambiamento di peso rispetto ai pesi spostati dai prezzi; tassa SEC 0,00206% sulle vendite; acquisto iniziale compreso. «Scarto zero» = solo la tassa SEC (e lo 0,01% sullo SPY azzerato).
18. SPY: chiusura rettificata Alpaca, 0,01% sull'acquisto iniziale.

## Controlli
19. Copertura: a ogni decisione, quota del peso della base con una coppia valida (ultimo 10-K di al massimo 455 giorni con coppia); media delle decisioni dell'anno; almeno 70% in ogni anno, separatamente per universo e per parte. Lettura severa: V0 e V3 chiedono la coppia dei RISCHI sopra il 70% del peso (oltre alla voce trovata nel 70% dei documenti); V1 e V2 chiedono la coppia del testo intero. Se una versione non passa nel suo universo, non si calcola e non si sostituisce.
20. «La voce dei rischi si trova in almeno il 70% dei documenti»: documenti con n > 0 per la parte R, per anno di accettazione.
21. 50 documenti a caso (seme 25) fra tutti i 25.246, anche quelli senza voce trovata. Giusto = l'inizio è l'inizio della voce 1A (non l'indice né un rimando) e la fine è la fine della voce (prima della 1B o della 2). Senza voce trovata conta sbagliato, salvo che il documento non abbia davvero la voce.
22. 20 ore: a caso (seme 25) fra gli stessi documenti; pagina indice del deposito, campo «Accepted».
23. Settore per il controllo 4: le divisioni standard del codice SIC (dal file `dati/p184/settori.csv`); accanto il SIC a due cifre.

## Esame
24. Rendimento e discesa della condizione 1: composto annuo e discesa sulle serie giornaliere intere (non oltre i contanti), SPY sugli stessi giorni.
25. Condizione 2: composto annuo della V0 sopra la base; differenza per anno = rendimento composto dell'anno V0 meno base, positiva in almeno 6 dei 9; t robusto (20 ritardi, come `esame.py`) della differenza giornaliera almeno 2.
26. Condizione 3, «due numeri» (come nelle prove 184, 70 bis e 72 bis): (a) `probabilita_di_battere_lo_spy` di `esame` (Sharpe oltre i contanti della V0 contro quello del confronto); (b) `sconto.probabilita` di `esame` sulla serie differenza versione − confronto, con gli Sharpe delle 4 serie differenza e n = 4. Tutti e due almeno 0,80, contro lo SPY e contro la base: quattro numeri. L'«esame intero» (`esame` del conto con gli Sharpe delle 4 versioni) si riporta accanto.
27. Rimescolati: in ogni mese di calendario (di New York) le somiglianze coseno dei rischi si permutano fra i documenti che ne hanno una (semi 2500-2519), poi si rifanno soglie, cambiatori e conto della V0; gli Sharpe di V1-V3 restano quelli veri. «La differenza vera» = differenza di rendimento composto annuo V0 − base; 95° percentile delle 20 rimescolate con interpolazione lineare.

## Misura
28. A pesi uguali, ribilancio mensile, stessi prezzi: media dei non cambiatori (tutti gli altri dell'universo, anche senza coppia) meno media dei cambiatori; si riporta per i quattro segnali (V0-V3, ognuno nel suo universo) e in più il segnale della V0 sull'universo 501-1.500 è la V3 stessa. «Prima» = senza spese; «dopo» = scarto e tassa sulle due gambe e prestito 3% l'anno sulla gamba dei cambiatori (giorni di calendario / 360).
29. «Il quinto più cambiato da solo» = la gamba dei cambiatori (soglia del 20° percentile), a pesi uguali: rendimento annuo, contro SPY e contro tutto l'universo a pesi uguali.

## Nota del 25/12/2026, dopo il messaggio della sessione principale: testi difettosi e riestratti
* **Nessun rendimento calcolato né visto**, con i testi vecchi o in altro modo. Nessuna lettura delle regole è cambiata.
* Visto con i testi vecchi (`dati/bilanci`), tutto senza prezzi: quota di voce dei rischi trovata per anno (circa 98%), numero di parole e di coppie (21.290 rischi, 21.744 testo intero);
  controllo 2 **non superato** (34 giuste su 50, soglia 45: 15 pezzi cominciavano da un rimando, 1 voce presente e non trovata; `risultati_bis/controllo_campione_giudizio.csv`);
  controllo 3 superato (20 ore uguali su 20; non dipende dall'estrazione). Controlli 1 e 4 non eseguiti; coperture di peso e cambiatori non visti.
* I testi nuovi sono in `dati/bilanci2` (testo ripulito in `dati/bilanci_testi`, estrazione `ricerca/estrai_voci.py`). Il controllo 2 si ripete sugli stessi 50 documenti (seme 25),
  letti dal testo salvato, con gli stessi criteri del punto 21. Somiglianze calcolate sui testi vecchi: cancellate.

## Nota del 25/12/2026, secondo giro (testi di `dati/bilanci2`)
Controllo 2: 50 su 50. Controllo 1: V0 sotto la soglia nel 2016 (68,8%) secondo il punto 19, che non cambio dopo aver visto il numero. Conto non eseguito; nessun rendimento visto. Esito in `RISULTATI_BIS.md`.

## Terzo giro (25/12/2026): letture nuove per il «Completamento dei dati e risposte», scritte PRIMA di coperture e rendimenti sui dati completi
30. Prima decisione: l'universo resta quello delle tavole scritte nelle regole, che cominciano ad aprile 2016 (500) e gennaio 2017 (501-1.500). Con i 10-K del 2014 il segnale sarebbe pronto da gennaio 2016, ma senza tavola non c'è universo: prima decisione **29 aprile 2016** (V0, V1, V2), **31 gennaio 2017** (V3). Non costruisco un universo diverso per gennaio-marzo 2016.
31. Depositi comuni: ogni documento vale per tutte le società che in `depositi.parquet` hanno lo stesso codice di deposito con modulo 10-K; la coppia si cerca per società. Ogni documento conta una volta sola nell'idf; nella soglia del 20° percentile conta una volta sola ogni coppia distinta (documento nuovo, documento precedente).
32. Rimescolati (integra il punto 27): si permutano i valori fra le righe società-documento con somiglianza dello stesso mese; la soglia usa, per ogni coppia distinta, il primo valore assegnato.
33. 10 documenti del 2014: a caso (seme 2014) fra tutti i documenti del 2014 ordinati per codice; criteri del punto 21.
34. Il conto (scritto in `bis_prova.py` prima di eseguirlo): ribilancio alla chiusura di ogni decisione, poi i valori seguono i prezzi; il rendimento del giorno comprende le spese del ribilancio fatto a quella chiusura; le spese dell'acquisto iniziale pesano sul primo giorno. SPY con 0,01% sull'acquisto iniziale sul primo giorno.
35. Misura a pesi uguali «dopo»: ogni gamba paga scarto e tassa sui propri cambi di peso (0,02% sulle 100 più scambiate, 0,05% sulle altre); il prestito 3% sulla gamba dei cambiatori. Il t robusto è calcolato sulle differenze giornaliere (20 ritardi). Un mese senza cambiatori: gamba ferma a zero e differenza zero.

## Correzione dei dati (25/12/2026, dopo il primo conto; non è una lettura delle regole né una variante)
Indicata dalla sessione principale: asta oltre il 20% dalla barra sostituita con la barra rettificata, poi `rettifiche.correggi(P, mercato=SPY)` sulla tavola finale dei prezzi. Pesi (chiusure grezze), segnale, regole ed esame invariati. Numeri di prima in `risultati_bis/prima_della_correzione/`.
