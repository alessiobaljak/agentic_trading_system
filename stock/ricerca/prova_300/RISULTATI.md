# Prova 300: lettere di chiarimenti della SEC, quando diventano pubbliche

## 1. Riepilogo
**La prova non passa. Esame intero: no** (anni in perdita per la V1: 2016, 2017, 2018, 2019, 2020, 2021, 2023). La versione fissata perde il 3,98% l'anno contro il +14,60% dello SPY degli stessi giorni, con discesa -45,8% contro -33,7%.
Il periodo chiuso non va aperto. I dati si fermano al 31 dicembre 2024.

Condizioni della lettura scritta prima (V1):
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | -3,98% contro +14,60% l'anno; -45,8% contro -33,7% | no |
| 2a. Probabilità con lo sconto per 3 versioni, almeno 0,80 | 0,021 | no |
| 2b. Probabilità di battere lo SPY, almeno 0,80 | 0,000 | no |
| 3. Rimescolato: il criterio 1 passa al massimo 5 volte su 100 | 0 su 100 | sì (ma non passa nemmeno la V1) |
| 4. Nessun anno in perdita oltre gli interessi | 7 anni in perdita | no |
| 4. t robusto da 3 | -2,03 (a 65 giorni -1,79; con i giorni veri -1,99) | no |
| 4. Probabilità da 0,80 | 0,021 | no |

## 2. La prova come è scritta
`REGOLE.md` con la «Nota della sessione»; letture in `AMBIGUITA.md`.

**Condizione zero, passata**: su 30 lettere a caso la data dell'elenco giornaliero non è mai uguale a quella del modulo (da 28 giorni in su); la prima riga del file porta la stessa data dell'elenco 30 volte su 30 (`condizione_zero.csv`).

**Conteggio prima dei prezzi (soglia passata)**: V1 667 eventi (servivano 300), minimo 44 l'anno (ne servivano 15).
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | 67 | 89 | 116 | 90 | 76 | 44 | 47 | 60 | 78 |
| V2 | 521 | 672 | 454 | 283 | 270 | 265 | 353 | 318 | 372 |

Passaggi: 179.970 lettere negli elenchi, 60.145 scambi, 6.668 con un titolo nell'universo quel giorno, 8.752 lettere lette.

## 3. Implementazione
Tutto in `stock/ricerca/prova_300/`, **non salvato in git** (nessun commit, come da incarico): `sec.py`, `condizione_zero.py`, `indici.py`, `candidati.py`, `testi.py`, `eventi.py`, `insider.py`, `conto.py`, `verifica.py`.
Dati in `stock/ricerca/dati/p300/` (27 MB; solo righe e segni, nessun testo). Seme 300. Si rifà con, nell'ordine: `indici.py`, `candidati.py`, `testi.py`, `eventi.py`, `insider.py` (dalla cartella della prova), poi dalla radice `python3 -m stock.ricerca.prova_300.conto` e `... .verifica`.

## 4. Versioni provate
Tre (V1 fissata, V2, V3), calcolate una volta, registrate in `varianti.csv`; le righe «informazione» sono le letture accanto (prestito zero, scarto, senza lotti, rimescolato), non versioni.

## 5. Risultati
Conto da 10.000 $, 2016-2024. SPY degli stessi giorni: +14,60% l'anno, discesa -33,7%, Sharpe 0,85 (su 252 giorni).
| | V1 | V2 | V3 |
|---|---|---|---|
| Eventi / posizioni aperte | 667 / 559 | 3.508 / 870 | 413 / 387 |
| Operazioni, compreso IWM | 1.871 | 2.372 | 1.365 |
| Rendimento l'anno | -3,98% | -7,81% | -2,99% |
| Discesa più grande | -45,8% | -64,3% | -39,8% |
| Sharpe | -0,43 | -0,87 | -0,41 |
| Spese (prestito, interessi sul debito, commissioni) | 2.720 $ | 3.855 $ | 1.903 $ |
| Interessi incassati sui contanti | 517 $ | 146 $ | 840 $ |
| Valore finale | 6.945 $ | 4.816 $ | 7.612 $ |
| t robusto / probabilità con sconto | -2,03 / 0,021 | -3,10 / 0,001 | -2,00 / 0,021 |
| Esame intero | no | no | no |
| Saltati: conto pieno / una azione costa più della quota | 96 / 12 | 2.585 / 53 | 16 / 10 |
| Chiusure forzate per margine | 0 | 0 | 0 |
| Difficili da prestare (segno di oggi) | 57 | 73 | 38 |

Anni in perdita oltre gli interessi (uguali contando la somma dell'esame e il composto): V1 2016, 2017, 2018, 2019, 2020, 2021, 2023; V2 2017-2023; V3 2017, 2018, 2019, 2020, 2021, 2023.

Rendimento di ogni anno (conto, non oltre gli interessi):
| | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| V1 | -1,0% | +0,5% | -11,1% | -9,1% | -24,0% | -1,8% | +6,5% | -6,2% | +15,8% |
| V2 | +12,5% | -5,0% | -14,2% | -9,0% | -20,2% | -23,8% | -12,2% | +2,0% | +6,2% |
| V3 | +6,7% | -3,5% | -6,9% | -10,1% | -20,4% | -2,2% | +5,4% | -3,7% | +11,7% |
| SPY | +13,6% | +21,7% | -4,6% | +31,2% | +18,3% | +28,7% | -18,2% | +26,2% | +24,9% |

Per operazione, V1: il titolo venduto sale in media del 2,23% in 50 sedute, IWM del 2,07%; IWM meno titolo -0,15% (t per mesi di entrata -0,29): prima delle spese non c'è differenza misurabile. V2 -0,52% (t -0,36), V3 -0,71% (t -1,05). Dettaglio in `anni_*.csv` e `operazioni_*.csv`.

## 6. Sensibilità
| Rendimento l'anno / discesa | V1 | V2 | V3 |
|---|---|---|---|
| Come da regole | -3,98% / -45,8% | -7,81% / -64,3% | -2,99% / -39,8% |
| Difficili senza lotti da 100 | -2,27% / -37,9% | -5,12% / -55,0% | -1,94% / -34,0% |
| Prestito zero | -0,42% / -33,2% | -3,06% / -47,6% | -0,77% / -30,5% |
| Scarto 0,05% per lato | -4,67% / -47,8% | -8,46% / -66,1% | -3,45% / -41,6% |

Nessuna si avvicina allo SPY. Rimescolato (società a caso, stesse date): mediana -2,79% l'anno, 95° percentile +1,43%; il 32% dei giri fa peggio della V1.

## 7. Anomalie e possibili errori
* **Lotti da 100 sui difficili**: pesano 1,7 punti l'anno sulla V1. Il segno è quello di oggi applicato al passato, e `stock/README.md` direbbe di scartare quei titoli. Non cambia l'esito.
* **Giorni efficaci**: per la V1 l'esame ne conta 2.368 su 2.263 veri; con i giorni veri t -1,99 e probabilità di battere lo SPY 0,000. Non cambia l'esito.
* **Blocchi della SEC**: più volte non ha risposto per alcuni minuti; il programma è ripartito da dove era; alla fine 0 lettere mancate. Un riavvio della macchina ha interrotto lo scarico degli elenchi, ripreso senza buchi. All'inizio una richiesta di prova alla ricerca a testo intero è partita mentre girava lo scarico (oltre il ritmo, una sola).
* 5 lettere senza testo leggibile (meno di 200 caratteri) su 8.752.
* Giorni senza elenco che non sono feste federali: 5/12/2018 e le vigilie del 2018, 2019, 2020, 2024 (uffici chiusi). 69 giorni hanno l'elenco ma nessuna lettera (controllato a campione su uno).
* `verifica.json`: rifatte dalle barre tutte le operazioni chiuse (551, 850, 382), 0 differenze oltre un millesimo; entrata sempre alla prima seduta dopo la pubblicazione; 544 su 551 della V1 chiuse a 50 sedute (le altre: serie finita). Questo conto a parte non rifà spese, interessi né margine.
* Il controllo a mano del tema è su 6 eventi della V1: tutti con oggetto 10-K; in 5 la frase è nella prima risposta, in 1 è in un'altra lettera (trovata dalla ricerca, non riletta).

## Non verificato
* 149 eventi della V1 hanno il tema solo dalla ricerca a testo intero (la lettera con la frase non è stata riletta).
* Fondi e società veicolo esclusi per nome e codice di settore: le società sparite senza nome nell'elenco di Alpaca possono essere passate; nel rimescolato possono esserci società estere non riconoscibili dal nome.
* Lettura dell'oggetto («10-K», «10-Q») non controllata a mano oltre i 6 casi.
* IWM: le quote intere sono contate sul prezzo corretto (quello non corretto non è in casa).
* Il campione dello studio e l'articolo originale: non letti.
* Nessun revisore ha ancora guardato la prova.

## 8. Versioni non previste
Nessuna proposta.

## 9. Domande aperte
Nessuna che cambi l'esito.

## 10. Letture delle regole
Tutte in `AMBIGUITA.md` (chiuse il 31 dicembre 2026 alle 14:57 UTC, prima di ogni rendimento, più l'aggiunta del 1° gennaio 2027).
