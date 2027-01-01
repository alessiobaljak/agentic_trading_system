# Prova 332: richiamo dei titoli prestati prima dello stacco

## Riepilogo
**Esame intero: no** (V1, la versione fissata: perde il 2,5% l'anno; 5 anni in perdita: 2016, 2018, 2020, 2023, 2024). La lettura scritta prima non passa. Il 2025-2026 non è stato guardato.

| Condizione su V1 (24 maggio 2016 - 31 dicembre 2024) | Soglia | Trovato | Esito |
|---|---|---|---|
| Rendimento l'anno più alto dello SPY | 14,78% | -2,48% | no |
| Discesa non peggiore dello SPY | -33,7% | -25,0% | sì |
| Probabilità di avere uno Sharpe più alto dello SPY | 0,80 | 0,000 | no |
| Probabilità sulla differenza con lo SPY, con lo sconto per 3 versioni | 0,80 | 0,002 | no |
| Segnale rimescolato: il criterio passa al massimo in 5 giri su 100 | 5 | 0 | sì (ma non passa nemmeno V1) |
| Nessun anno in perdita oltre gli interessi | 0 anni | 5 anni | no |
| t robusto | 3 | -1,73 | no |
| Probabilità dell'esame | 0,80 | 0,012 | no |

Con i giorni efficaci mai sopra i veri: t -1,73, non cambia. Anni in perdita col guadagno composto: gli stessi 5.

## La prima fermata (1° gennaio 2027, 08:43, nessun rendimento calcolato)
Il primo controllo non passava: nelle cedole di Alpaca la data di registrazione manca su 75.388 righe su 75.398 del 2016-2018 (e sul 92% del 2019), e i casi di V1 del 2016 erano 83 contro i 100 richiesti. Risposte della sessione nella «Nota» in fondo a `REGOLE.md`: data di stacco al posto di registrazione e pagamento; il 2016 parte dalla prima operazione possibile; V2 non può passare; frazionamenti saltati; società di credito dall'elenco 2024 più i nomi; 30 legami da controllare a mano.

## La prova come è scritta
Si compra alla chiusura di X-5 (X = stacco) e si vende alla chiusura di X-1 chi ha una cedola ordinaria ed è nel 10% di tutto l'universo con più mancate consegne. 10 posti da 9,5%, IWM venduto per lo stesso valore. V2: da X-10. V3: primo 20%.

## Implementazione
`dati.py` (scarichi), `casi.py` (universo, legami, casi), `controllo_legami.py`, `aste.py` (prezzi d'asta), `conto.py` (conto, esame, rimescolato). Risultati in `risultati.json`, `serie_giornaliere.csv`, `operazioni_V*.csv`, `rimescolato.csv`, `conteggio_casi.csv`, `controllo_legami.csv`. Seme 332. Nessun salvataggio in git da parte mia. Dati in `../dati/p332/`.

Controlli prima dei rendimenti: legami fra mancate consegne e titolo 30 su 30 giusti (prezzi e nomi); casi di V1 per anno dal 2016 al 2024: 82, 262, 306, 270, 166, 159, 205, 272, 272 (minimo 100 dal 2017: passa).

## Versioni provate
Tre, tutte in `varianti.csv` (prima «non eseguita», poi «eseguita»).

| | V1 (fissata) | V2 (non può passare) | V3 | SPY |
|---|---|---|---|---|
| Operazioni | 1.887 | 1.519 | 3.391 | |
| Rendimento l'anno | -2,48% | -2,13% | -6,10% | 14,78% |
| Discesa più grande | -25,0% | -26,9% | -42,6% | -33,7% |
| Sharpe (252 giorni) | -0,34 | -0,17 | -0,59 | 0,86 |
| Spese (dollari, 8 anni e mezzo) | 2.684 | 2.066 | 3.838 | |
| Prestito di IWM (dollari) | 816 | 1.402 | 1.253 | |
| Conto finale da 10.000 | 8.055 | 8.312 | 5.819 | |
| Posti occupati in media (su 10) | 3,5 | 6,3 | 6,3 | |
| t robusto | -1,73 | -1,13 | -2,36 | |
| Rendimento l'anno con prestito zero | -1,45% | -0,38% | -4,25% | |
| Rendimento l'anno con prestito cinque volte più caro | -6,35% | -9,21% | -12,71% | |
| Esame intero | no | no | no | |

IWM copre il 99,9-100% del valore comprato. Margine mai sotto il minimo.

## Per anno (rendimento totale del conto)
| Anno | V1 | V2 | V3 | SPY | Guadagno medio per operazione di V1 oltre IWM |
|---|---|---|---|---|---|
| 2016 (dal 24 maggio) | -8,4 | -3,9 | -10,3 | 9,3 | -1,01 |
| 2017 | 7,4 | -9,2 | 4,1 | 21,7 | 0,55 |
| 2018 | -3,1 | -6,6 | -5,3 | -4,6 | 0,09 |
| 2019 | 8,3 | 3,5 | -1,4 | 31,2 | 0,51 |
| 2020 | -15,1 | -6,6 | -25,9 | 18,3 | -0,82 |
| 2021 | 6,9 | 23,1 | 12,7 | 28,7 | 0,70 |
| 2022 | 2,8 | 8,7 | 8,9 | -18,2 | 0,36 |
| 2023 | -11,2 | -18,1 | -15,8 | 26,2 | -0,42 |
| 2024 | -5,8 | -3,7 | -12,8 | 24,9 | -0,13 |

Tutti i numeri sono percentuali.

## Sensibilità alle versioni vicine e controlli informativi
* Per operazione, prima dei costi, V1 fa 0,23% (0,06% oltre IWM, mediana 0,04%): meno dei costi dei titoli (0,10% andata e ritorno) sommati a quelli della copertura. Lo studio parla di 1,1%.
* Allargare al 20% (V3) o cominciare prima (V2) non cambia l'esito.
* Metà con meno mancate consegne: 4.932 operazioni, 0,04% oltre IWM, -9,4% l'anno. Quasi come V1: la difficoltà così misurata separa poco.
* Immobiliari e di credito con mancate consegne alte: 709 operazioni, 0,32% oltre IWM (mediana 0,24%), +1,7% l'anno. Le regole si aspettavano vicino a zero. È un'informazione, non una versione, e non può passare.
* Rimescolato: media -3,36% l'anno, massimo +0,14%; V1 è sopra 69 giri su 100.

## Anomalie e possibili errori
* V2 supera il 200% di comprato più venduto in 14 giorni e V3 in 4 (massimo 2,07 e 2,15), per il movimento dei prezzi durante la tenuta: le regole non dicono di ribilanciare i titoli. V1 mai (massimo 1,96). Non cambia l'esito.
* Prezzo d'asta mancante o lontano oltre il 10% dalla barra (usata la chiusura): V1 45, V2 38, V3 90.
* Operazioni di V1 oltre il 30% in valore assoluto: 6. Le tre più grandi (OVV marzo 2020 -69%, NXH settembre 2019 +41%, RILY marzo 2024 +34%) seguono le barre giornaliere. Senza le estreme il guadagno medio oltre IWM resta 0,06%.
* Le cedole di Alpaca del 2016-2019 non hanno codice del titolo, registrazione e pagamento.
* Nel conteggio iniziale il controllo sulle «Partners» senza sigla non c'era; ora c'è e non ha tolto nessuna società.

## Versioni non previste che proporrei (non eseguite)
Nessuna: il guadagno prima dei costi è troppo piccolo perché un ritocco di finestra o di soglia sia giustificato.

## Domande aperte
Nessuna che cambi l'esito.

## Non verificato
* Società di credito: solo l'elenco SEC del 2024 più i nomi (3 serie riconosciute dal solo nome); quelle uscite prima del 2024 possono essere rimaste fra le azioni.
* Restano società con sede fuori dagli Stati Uniti che depositano il 10-K (per esempio Canadian Pacific, Genpact).
* Che X fosse noto a X-6 (e per V2 a X-11): la data di annuncio non è nei dati.
* La copertura delle cedole delle società uscite non è misurata.
* Difficoltà di prestito vera: non c'è, le mancate consegne sono un indizio.
* Nessuna revisione di un altro agente.

## Letture delle regole
In `AMBIGUITA.md` (tutte scritte prima dei rendimenti).
