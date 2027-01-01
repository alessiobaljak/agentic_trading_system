# Prova 348: la notte con lo SPY al posto dei 25 venduti. Risultati (1° gennaio 2027)

## Riepilogo
**La V0 non passa**: passano le condizioni 1 e 6, mancano la 2, 3, 4, 5 e 7. **Esame intero: no** (anni in perdita 2018, 2019, 2022; t robusto 2,62). L'originale resta com'è. Il 2025-2026 non si apre. Solo dati fino al 31/12/2024, conto da 10.000 $. Non rivisto dal revisore.

Vendere lo SPY fa risparmiare circa 408 $ di commissioni l'anno, ma i 25 venduti dell'originale valevano molto di più: nel conto la gamba venduta pesa −1,2 punti l'anno con i titoli e −7,1 con lo SPY (somma media annua, spese comprese).

## La prova come è scritta e scala di tempo
`REGOLE.md` con la «Nota della sessione» (prezzi d'asta per lo SPY). «L'originale compra 25 titoli e ne vende 25 allo scoperto, dalla chiusura all'apertura. La variante compra **gli stessi 25** e, al posto dei 25 venduti, vende allo scoperto **lo SPY** per lo stesso valore.» Scala: una decisione al giorno, asta di chiusura → asta d'apertura. Letture scelte prima: `AMBIGUITA.md` (16 punti).

## Implementazione
`conto.py` (`parita`, `prova`, `rimescolati`). Numero di salvataggio in git: non letto. Seme 348 solo per il segnale rimescolato. Nessun modello riaddestrato.

## Controlli prima dei rendimenti (`parita.json`)
* Originale rifatto contro `originale_G1` della 258 (con 0,01% in più): 1.760 giorni, differenza massima 1e-16.
* Comprati di V0, V1, V2 identici all'originale.
* Prezzo d'asta dello SPY presente in tutte le 1.760 notti; nessuna oltre 1% da Yahoo (massimo 0,38%). `nspy`: 2 notti oltre 1% (informazione).
* Notti con la copertura saltata (regola SEC 201): 2 (16 e 17 marzo 2020).
* Un primo controllo, scritto contro `nspy`, era fallito e il calcolo si era fermato senza rendimenti delle versioni; la fonte dello SPY è stata cambiata dalla sessione dopo quello stop.

## Varianti provate
V0, V1, V2 e l'originale, ognuna anche con 0,01% in più (`varianti.csv`, 8 righe); 100 giri rimescolati (`rimescolati.csv`). Nessuna versione non prevista.

## Risultati 2018-2024 (1.760 giorni)
| | L'anno | Discesa | Mesi in guadagno su 100 | Anni in perdita oltre gli interessi | Commissioni l'anno | Con 0,01% in più: l'anno / discesa / mesi / anni in perdita |
|---|---|---|---|---|---|---|
| Originale | 23,21% | −9,0% | 63 | 2018 | 992 $ | 17,83% / −11,9% / 57 / 2018, 2019 |
| **V0** (solo SPY) | 16,21% | −12,9% | 58 | 2018, 2019, 2022 | 584 $ | 11,07% / −18,3% / 54 / 2018, 2019, 2022 |
| V1 (12 titoli + SPY) | 19,60% | −7,2% | 62 | 2018 | 805 $ | 14,31% / −14,1% / 55 / 2018, 2019, 2022 |
| V2 (SPY per sensibilità) | 13,10% | −14,5% | 55 | 2018, 2019, 2022 | 594 $ | 7,14% / −22,4% / 50 / 2018, 2019, 2022, 2023, 2024 |
| SPY | 13,64% | −33,7% | 64 | 2018, 2022 | | |

Anno per anno (conto, interessi compresi):
| | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| Originale | −2,9 | 5,0 | 87,5 | 47,9 | 11,6 | 14,7 | 18,7 |
| V0 | −4,8 | −0,9 | 82,2 | 33,6 | −3,9 | 11,6 | 16,0 |
| V1 | −3,6 | 3,1 | 81,0 | 39,3 | 6,2 | 12,9 | 16,3 |
| V2 | −6,8 | −2,4 | 73,7 | 28,4 | −2,6 | 9,2 | 9,3 |
| SPY | −5,1 | 32,3 | 15,6 | 31,3 | −19,0 | 26,0 | 25,6 |

## Le sette condizioni (V0, senza scarto in più)
| | Condizione | Numeri | Esito |
|---|---|---|---|
| 1 | più dello SPY, discesa non peggiore | 16,21 contro 13,64%; −12,9 contro −33,7% | sì |
| 2 | più dell'originale, discesa al massimo 1 punto peggiore | 16,21 contro 23,21%; −12,9 contro −9,0% | **no** |
| 3 | meglio dell'originale, due probabilità 0,80 | 0,17 e 0,003 (t della differenza −3,08) | **no** |
| 4 | battere lo SPY, due probabilità 0,80 | 0,95 e 0,42 | **no** |
| 5 | senza 2020 e 2021, più dell'originale | 3,26 contro 9,19% | **no** |
| 6 | rimescolati, al massimo 5 su 100 | 0 su 100 (mediana −3,2%, massimo −1,3%) | sì |
| 7 | nessun anno in perdita, t 3, probabilità 0,80 | 2018, 2019, 2022; t 2,62; probabilità 0,99 | **no** |

Giorni efficaci: 757 su 1.760 (V0), 871 (originale): nessun limite ai giorni veri cambia i numeri.

### Altro
* Commissioni e FINRA: comprati 557 $ l'anno in tutte; venduti in titoli 435 $ nell'originale, 234 $ nella V1; SPY 27 $ (V0).
* Gamba venduta, somma media annua sul conto: originale −1,2 punti, V1 −4,2, V0 −7,1, V2 −9,8. I comprati: +21,3.
* Notte dello SPY 2018-2024: 11,1% l'anno (somma media), positiva in tutti gli anni salvo il 2022.
* Investito medio: comprati 45% del conto; venduti 44% (originale) e 45% (V0).
* Sensibilità del conto alla notte dello SPY: originale 0,13, V0 0,21, V1 0,14, V2 0,10.
* Notte peggiore: originale −4,9%, V0 −3,0%, V1 −4,8%, V2 −3,0%.

## Variante migliore e sensibilità
La V1 è la migliore delle tre (19,60%, discesa −7,2%) ma rende meno dell'originale (t della differenza −3,19) e non decide. Più venduti restano in titoli, più il conto rende.

## Anomalie e possibili errori di motore o dati
* **Bloccanti e Alti**: nessuno trovato nei controlli fatti (non è una revisione).
* Medio, ereditato: il divieto di vendere i titoli non facili usa l'elenco di Alpaca del 24 dicembre 2026, che nel 2018-2024 non c'era; può gonfiare la gamba venduta dell'originale e della V1, quindi il vantaggio dell'originale sulla V0. Non misurato.
* Medio: `nspy` della tavola viene dalle barre giornaliere e non dalle aste (29 notti oltre 0,10%). Non controllato quali altre prove lo usino.
* Basso: l'originale qui è senza lo scarto di 0,01% (23,21%), nella 258 con (17,83%): con lo scarto anche il 2019 è in perdita oltre gli interessi.
* Basso: la «Nota della sessione» porta l'ora 14:45 UTC, ma il file è stato modificato alle 14:31:12, prima del controllo (14:31:41) e delle versioni (14:31:53): l'ordine è giusto, l'ora scritta no.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi il risultato. Non verificato: che il conto con le aste si possa aprire con 10.000 $; il prestito reale dei titoli venduti nel passato; il 2025-2026 (non aperto).

## Fatti per la scheda
* (1/1/2027) Le barre giornaliere di Alpaca non danno i prezzi d'asta dello SPY: sulle notti 2018-2024, 29 su 1.760 distano oltre 0,10% dalle aste ufficiali (`dati/aste1500`, che contiene anche lo SPY 2016-2024); `SPY.csv` di Yahoo 10.
* (1/1/2027) Lo SPY dalla chiusura all'apertura (aste, dividendi compresi) ha reso in media 11,1% l'anno nel 2018-2024 (somma delle medie giornaliere × 252), contro 14,7% da chiusura a chiusura.
