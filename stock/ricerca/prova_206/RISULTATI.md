# Prova 206: comprare le azioni uscite dagli indici S&P e tenerle un anno. Risultati (28/12/2026)

## Riepilogo
**La V0 non passa: nessuna delle 5 condizioni.** Rende il 12,07% l'anno contro il 14,66% dello SPY (2017-2024) con discesa -62,6% contro -33,8%.
Nessuna versione passa. A caso: 0 giri su 200 passano la lettura; la V0 sta al 61° centile (serviva sopra il 95°).

## La prova come è scritta e scala di tempo
Regole in `REGOLE.md` (commit 3e7b99b1, non controllato da me: la storia di git non andava letta), comprese le Precisazioni. Citazione: «Ingresso per tutte alla chiusura del giorno E
[...] Vendita alla chiusura dopo H sedute»; «V0 fissata: pure e scese di indice, 252; V1 126; V2 504; V3 solo uscite da 500 e 400, 252»; «Ogni posizione
aperta ha lo stesso peso, al massimo 4%; il resto in SPY». Scala: un giorno. Dati fino al 31/12/2024.

## Implementazione
`eventi.py`, `azioni.py`, `dati.py`, `conto.py`, `prova.py`, `controllo1.py`, `test_prova206.py` (4 test passati), in questa cartella. Non salvati in git.
Ordine: `eventi classi`, `eventi prezzi`, `controllo1`, `azioni`, `dati`, `prova corri` (moduli `stock.ricerca.prova_206.*`). Seme 206.
Dati intermedi in `stock/ricerca/dati/p206/` (circa 105 MB). `AMBIGUITA.md` scritto prima di ogni rendimento (punti 25-29 aggiunti dopo, già nel codice prima).

## Controlli
| Controllo | Esito | Numeri |
|---|---|---|
| 1. Eventi | Passa, **con un limite** | 30 a caso: titolo e motivo 30/30 contro il testo grezzo della pagina; data 29/30 (SWN 13/12/2019 è la data dell'annuncio); società della serie confermata dai prezzi 30/30. **Comunicati S&P non letti** (403 e lettura per altra strada vietata). |
| 2. Copertura | Passa | 2017 92%, 2018 92%, 2019 93%, 2020 83%, 2021 89%, 2022 91%, 2023 94%, 2024 98% (2016: 40%, fuori dal criterio) |
| 3. Scorpori | Passa | ILMN, WOR, MDU corretti; LGND non corretto (crollo finto del 14%): aggiunta OABI. Quinto caso, fuori dalle tenute: ARMK e XPO, nessun crollo finto |
| 4. Date | Passa | nessuna riga dal 2025; nessun acquisto prima di E |

Controllo 1, la data su tutti gli eventi: volume di E−1 mediano 18 volte il normale, oltre 3 volte nel 96% degli eventi. In 8 eventi (CVET, OII, GVA, LYV,
STE, SWN, ZBRA, VST) il picco arriva 2-5 sedute dopo: la data della pagina è quella dell'annuncio, si è comprato prima della vendita dei fondi.

Titoli: 417 eventi classificati (410 già classificati più 7 dalle righe senza classe), 358 ammessi. Scartati: prezzo sotto 1 $ 16, senza nome Alpaca 15,
nome diverso 11, senza barra a E 8, controvalore 6, meno di 20 sedute 2, legame diverso 1.

Spariti durante la tenuta di un anno (V0): 14, di cui 8 cancellati. A due anni (V2): 33, di cui 17 cancellati.

## Varianti provate
4 versioni (V0-V3), registrate in `varianti.csv` con le righe «accanto» e i 400 giri a caso (che non sono versioni).

## Risultati (2017-2024, 2.012 sedute)
| | V0 | V1 | V2 | V3 | SPY |
|---|---|---|---|---|---|
| Rendimento annuo | 12,07% | 5,90% | 9,78% | 11,81% | 14,66% |
| Rendimento totale | 148% | 58% | 111% | 144% | 198% |
| Discesa più grande | -62,6% | -58,5% | -71,6% | -63,2% | -33,8% |
| Sharpe oltre i contanti (252) | 0,44 | 0,27 | 0,38 | 0,44 | 0,73 |
| t robusto | 1,12 | 0,69 | 0,99 | 1,12 | |
| Anni sopra lo SPY (su 8) | 3 | 3 | 3 | 2 | |
| Probabilità, Sharpe sopra SPY, con sconto | 0,17 | 0,08 | 0,13 | 0,16 | |
| Probabilità, serie differenza, con sconto | 0,40 | 0,14 | 0,31 | 0,39 | |
| Annuo con spese doppie | 11,72% | 5,51% | 9,51% | 11,62% | |
| In più all'anno senza 2020 e 2021 | -6,8% | -7,1% | -10,7% | -8,5% | |
| Sensibilità al mercato (beta) | 1,32 | 1,25 | 1,32 | 1,30 | 1 |
| Operazioni | 358 | 358 | 348 | 226 | |
| Posizioni medie / massime | 38 / 115 | 21 / 84 | 61 / 176 | 25 / 54 | |

Costo medio (V0): la differenza fra spese normali e doppie è 0,35 punti l'anno, quindi le spese sui titoli valgono circa 0,35 punti l'anno.
Esame intero: nessuna versione passa (anni non positivi oltre i contanti: V0 e V3 2018 e 2022; V1 2018, 2022, 2023; V2 2018, 2022, 2024).

### Le condizioni della V0
1. Rende più dello SPY con discesa non peggiore: **no** (12,07% contro 14,66%; -62,6% contro -33,8%).
2. Sopra lo SPY in almeno 6 anni su 8: **no** (3: 2020, 2021, 2022).
3. Probabilità con sconto almeno 0,80, due numeri: **no** (0,17 e 0,40).
4. Con spese doppie batte lo SPY: **no** (11,72%).
5. Senza 2020 e 2021 il rendimento in più resta positivo: **no** (-6,8 punti l'anno).

### Anni (V0 contro SPY)
| | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| V0 | 15,2 | -8,5 | 28,1 | 37,5 | 34,2 | -15,2 | 12,0 | 5,0 |
| SPY | 21,7 | -5,0 | 31,1 | 18,5 | 28,6 | -18,2 | 26,2 | 24,9 |

### A caso (200 giri, seme 206)
| | annuo medio | 95° centile | V0 supera | passano 1-5 | media per operazione oltre SPY (95°) |
|---|---|---|---|---|---|
| Stessa liquidità | 11,53% | 15,47% | 61,5% | 0 | -4,28% (+0,74%) |
| Anche rendimento simile (entro 15 punti) | 14,45% | 24,28% | 37% | 0 | -3,70% (+1,64%) |
La V0 fa -6,35% per operazione. Nei giri «simili» entrano 348 eventi in media (i 2016 non hanno un anno di storia e altri non hanno candidati).

### Guadagno medio per operazione, dopo le spese (errore raggruppato per trimestre d'ingresso, 31 trimestri; V3 30)
| | oltre SPY | errore | oltre IWM | errore |
|---|---|---|---|---|
| V0 | -6,35% | 6,54 | -0,87% | 5,07 |
| V1 | -5,63% | 3,52 | -2,67% | 2,64 |
| V2 | -9,30% | 7,25 | +1,95% | 6,49 |
| V3 | -3,56% | 8,92 | +1,27% | 7,05 |
V0: mediana -12,4% oltre SPY, vince nel 38% dei casi. Per indice di uscita (oltre SPY): 500 +3,5% (69), 400 -6,7% (157), 600 -11,1% (132).
Uscite pure -8,4% (173), scese -4,4%. Senza gli acquisti del 2020 la media è -13,9% (quelli del 2020, 29: +79,5%).

### IWM al posto dello SPY (accanto)
V0 10,11% contro 7,76%, ma discesa -65,9% contro -41,3%, 3 anni su 8, probabilità 0,45 e 0,59, senza 2020-2021 -2,0 punti: non passa.

### Cancellati a ultimo prezzo meno 30% (accanto)
V0 11,37%, V1 5,05%, V2 8,77%, V3 11,65%.

## Variante migliore e vicine
La migliore è la V0 (scritta prima come giudice). V3 è quasi uguale (11,81%); V1 (metà tenuta) scende a 5,90%, V2 (doppia) a 9,78%.

## Cinque operazioni rifatte a mano (dai file dei prezzi)
DDS, MODV, MYE, CABO, TGNA: date, rendimento del titolo, SPY e netto coincidono (`risultati/controllo_a_mano.csv`).

## Anomalie e possibili errori di dati
* **Alto**: controllo 1 senza i comunicati S&P (403; lettura per altra strada vietata dal controllo automatico).
* **Medio**: 8 eventi su 358 con la data d'annuncio al posto di quella di entrata in vigore.
* **Medio (riguarda altre prove)**: i file di Alpaca ripetono l'ultimo prezzo con volume zero dopo l'uscita dalla borsa e poi riprendono con la società
  nuova (VAL: 0,33 diventa 23,70; DBD: 0,25 diventa 20,57). Qui le barre a volume zero sono tolte. Chi non le toglie può avere guadagni finti di decine di volte.
* **Medio (riguarda `rettifiche.py`)**: LGND/OABI non corretto e FF corretto alla data sbagliata; l'elenco comune rende neutro il 25/3/2024 di FF. Non modificato.
* **Basso**: WOR, ARMK, XPO: la correzione di Alpaca dello scorporo differisce dal valore alla chiusura del primo giorno di 3-9%. Lasciata com'è.
* **Basso**: `legame.py` e i nomi Alpaca di oggi usano notizie successive (solo per l'identità, non per la scelta). Perdere le società che hanno cambiato
  nome (CNX, ATI, MSTR, GPS, MPW e altre) può spostare il risultato in un verso non misurato.
* **Basso**: le serie pescate a caso non sono state controllate una per una.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
* Il controllo 1 contro la sola pagina salvata basta, o il proprietario vuole autorizzare la lettura dei comunicati S&P per un'altra strada?

## Periodo chiuso
Non aperto: la prova non passa.

## Letture delle regole
Elenco intero in `AMBIGUITA.md` (29 punti). Le principali: ribilancio anche nei giorni senza entrate o uscite se un peso è fuori di oltre un quarto;
spesa secondo l'indice di partenza; senza nome Alpaca serve la conferma di `legame.py`; barre a volume zero tolte; titolo sparito venduto la seduta dopo;
condizione 4 con anche la discesa; rimescolati pescati fra società con moduli SEC dei dirigenti, senza ripetere un titolo entro 504 sedute.
