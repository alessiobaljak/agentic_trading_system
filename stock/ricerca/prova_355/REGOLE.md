# Prova 355: vendere allo scoperto le società dove il sindacato vince un'elezione, coperte con l'IWM

Scritta dallo scout il 1° gennaio 2027, prima di ogni rendimento. **Stato: NON PRONTA. Manca il conteggio dei casi. In fondo alla fila.**

## Perché dovrebbe funzionare, e la fonte
* David S. Lee e Alexandre Mas, «Long-Run Impacts of Unions on Firms: New Evidence from Financial Markets, 1961-1999» (bozza NBER w14709, poi Quarterly Journal of Economics). Dopo una vittoria del sindacato il titolo perde lentamente per 15-18 mesi; l'effetto sta nelle vittorie larghe, quelle quasi pari valgono circa zero.
* Chi paga: chi tiene il titolo e aggiorna piano il valore (salari più alti, meno libertà di riorganizzare).
* Contro, detto prima: lo studio è su dati vecchi; una tesi dell'Università della California a Santa Barbara, vista solo in un riassunto di ricerca e non letta, trova un effetto nullo dopo il 2000 e pochi casi che rispettano i criteri originali.
* Dato mai usato nella ricerca: gli esiti delle elezioni sindacali del National Labor Relations Board. Doppioni cercati (sindac, scioper, NLRB, Lee, Mas): nessuno.

## Dato e disponibilità
* Pagina pubblica `nlrb.gov/reports/graphs-data/recent-election-results`, con esportazione. Una richiesta piccola ha risposto 200. Il `robots.txt` non vieta quel percorso (vieta `/search`).
* **Non controllato**: da che anno parte, quali colonne ha, se si scarica per intero. Il secondo comando su quella pagina è stato fermato dal blocco delle prove indipendenti e non è stato rifatto per altra via.
* Serve almeno il 2016-2024. Prezzi: `barre_tutte.parquet`, società da `attacca_serie()` con `legame_tutte.parquet`; IWM da Alpaca.

## Universo
* Datore di lavoro che è una società quotata, o una sua controllata con la capogruppo scritta in un elenco di abbinamento fatto prima dei rendimenti (regola scritta: nome uguale dopo aver tolto le forme societarie; i dubbi si scartano).
* Il giorno del segnale: prezzo da 5 $, mediana degli scambi di 60 sedute da 2 milioni di dollari. Fuori fondi e titoli di prova.
* Elezione per ottenere il sindacato (non per toglierlo), vinta, almeno 100 aventi diritto (soglia nostra, per tenere le unità che pesano), quota di voti per il sindacato da 60% in su.
* Una società già in portafoglio non si ripete.

## Segnale, entrata, uscita, quote
* Noto: 10 sedute dopo la data dello spoglio (margine per la pubblicazione). Entrata all'asta di apertura dell'11ª seduta; uscita dopo 250 sedute, in chiusura.
* Venduto: 5% del conto per titolo, al massimo 100% in tutto (20 posti; se pieni il caso si salta, in ordine di data, a pari data il più scambiato). Comprato: IWM per lo stesso valore. Il resto in contanti. Con meno casi si resta meno investiti.
* Tutte e due le gambe riportate al peso una volta al mese. Quote intere allo scoperto; chi costa più della quota si salta. Regola SEC 201: la vendita si salta.

## Spese (`stock/README.md`)
* Azioni 0,05% per lato (0,02% le 100 più scambiate), IWM 0,02%, aste 0 di scarto più 0,0043 $ per azione per lato; tasse SEC e FINRA; prestito 3% l'anno; dividendi pagati sui venduti e incassati sull'IWM; margini e limite del 200%.

## Versioni (tre, la 1 fissata)
1. Come sopra: quota dal 60%, 250 sedute.
2. Come la 1, 125 sedute.
3. Come la 1, tutte le vittorie (quota sopra il 50%).

## Il conto a mente
Lo studio dà circa 10 punti persi in 15-18 mesi, circa 7 l'anno. Con 100% venduto e 100% IWM: 7 meno 3 di prestito meno circa 0,3 di spese, quindi circa 4 punti l'anno sopra i contanti. **Non arriva allo SPY**: per questo è in fondo alla fila.
Un anno di borsa in forte calo: non c'è esposizione netta, il guadagno dipende solo dai venduti contro l'IWM.

## Conteggio dei casi (da fare PRIMA di ogni rendimento)
Contare un anno intero (il 2019) con tutti i filtri e leggere a mano 10 casi (società giusta, data, voti). Per riempire i 20 posti servono circa 20 casi l'anno. Se sono molto meno, si scrive il numero e la prova non si calcola.

## La lettura scritta prima
* Criterio del proprietario: più dello SPY degli stessi giorni con discesa non peggiore.
* Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
* Esame intero (`giudizio.py`): t robusto da 3, probabilità da 0,80, **nessun anno 2016-2024 in perdita** oltre gli interessi sui contanti.
* Segnale rimescolato, 100 giri: stesse date, società a caso della stessa fascia di scambi; il criterio passa al massimo 5 volte.
* 2025-2026 (solo se tutto passa e il revisore dà PASS): stesso codice, più dello SPY con discesa non peggiore.

## Cosa la fa fallire
Pochi casi abbinati a società quotate; unità troppo piccole rispetto alla società per muovere il prezzo; effetto sparito dopo il 1999; rialzo dell'IWM più debole dei titoli venduti; prestito e dividendi.
