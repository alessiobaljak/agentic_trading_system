# Prova 80 (lettura A, 4 mercati): posizioni dei commerciali e dei fondi gestiti nei futures di oro, argento, petrolio, rame (16 dicembre 2026)
**Cosa può sbagliare:** euro e yen mancano (non stanno nel rapporto per categoria); USO e CPER non seguono il prezzo a pronti (riporto dei contratti); CPER ha 2 coppie di salti opposti nel 2014-15 (non corretti, fuori dal giudizio); le cifre CFTC sono quelle di oggi; le date di pubblicazione sono assunte (venerdì), non vere; i dati stanno solo fino al 30/12/2024.
**Esito: non promettente.** 6 varianti (5 giudicate + il placebo), 2016-2024 (2.263 giorni), oltre i contanti, sconto N = 9. Nessuna passa. Registro: `risultati/varianti.csv` (6 righe), dettagli `risultati/varianti.json`.
| Variante | Operazioni | Annuo | Discesa | Sharpe | t robusto | Prob. N=9 | Batte paniere / placebo | Anni non positivi |
|---|---|---|---|---|---|---|---|---|
| 1 commerciali contro la folla | 39 | -3,0% | -55% | -0,33 | -1,03 | 0,02 | 0,01 / 0,04 | 2016, 2018, 2020, 2021 |
| 2 solo lunghi (migliore) | 20 | +2,6% | -28% | 0,11 | 0,33 | 0,23 | 0,19 / 0,38 | 2018, 2020 |
| 3 fondi gestiti affollati | 50 | -1,3% | -43% | -0,25 | -0,68 | 0,05 | 0,03 / 0,10 | 2017, 2018, 2020, 2021, 2024 |
| 4 accordo dei due | 78 | -2,8% | -60% | -0,31 | -0,85 | 0,03 | 0,02 / 0,07 | 2017, 2018, 2020, 2021 |
| 5 260 settimane, 90/10 | 25 | -1,4% | -46% | -0,25 | -0,72 | 0,04 | 0,03 / 0,09 | 2018, 2020, 2021 |
| 6 placebo (sfasato 52 sett.) | 44 | +4,0% | -36% | 0,22 | 0,64 | 0,34 | 0,29 / 0,50 | 2017, 2018, 2022 |
Paniere dei 4 fondi sempre lunghi: Sharpe 0,41. Il placebo (media del periodo) fa meglio di V1, V3, V4, V5: i segnali sulle posizioni non portano niente. Con N = 6 la V2 ha 0,28; con N = tutte le varianti (4.019) 0,01 (accanto, non giudicate).
**Migliore (V2), annua in eccesso per anno:** 2018 -4,2%, 2020 -27,0%, 2021 +2,9%, 2022 +9,6% (mesi in `varianti.json`, `mesi_speciali`). Lettura larga delle compagne: nessuna variante la soddisfa.
**Costi e operazioni:** costo annuo 0,1% (V2) - 0,9% (V4). Lordo medio per operazione su posizione: V2 +3,4% (costo 0,14%, rapporto 25), V1 -2,3% (costo 0,64%, rapporto -3,6), V6 +4,3%. Tenuta media 77-166 giorni. Mercati positivi su 4: V2 3, V1 2.
**Sensibilità (non giudicata):** V1 con 104 settimane Sharpe -0,47, con 208 -0,08; prestito 0%: V1 -0,28, 5%: -0,40 (V2 non cambia: pochi corti). Colonna 2009-2015: V1 0,13, V2 0,13, V6 -0,47.
**Anomalie:** nessun errore di motore; CPER sopra. **Varianti non previste:** nessuna proposta. **Domande aperte:** nessuna che cambi l'esito.
Letture mie (VERIFICA.md, punti 1-15): pubblicazione = venerdì (festa: lunedì dopo), ordine strettamente dopo; indice = quota dei valori ≤ (finestra minima 104); inversione all'estremo opposto; settimane del governo chiuso con ultimo valore noto; paniere ribilanciato ogni giorno senza costi; contanti sulla media della quota; operazione = tratto di quota costante; il primo run ha registrato le 6 righe e si è fermato nelle parti accanto per lentezza (cache poi aggiunta); la rieseguzione senza registro ha dato gli stessi numeri.
