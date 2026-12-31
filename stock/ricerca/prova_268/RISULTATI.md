# Prova 268: ricambio trimestrale dei fondi di settore a pesi uguali (31 dicembre 2026)

## Riepilogo
**La prova non passa la lettura. Esame intero: no** (t robusto 2,78 sotto 3; 2 anni in perdita: 2018 e 2022, al massimo 0).
Con i giorni efficaci mai sopra i giorni veri il t della V1 è **2,41** e la probabilità di stare sopra lo SPY 0,58 (i giorni efficaci calcolati sono 3.009 su 2.264 veri): non passa nemmeno così.

Sviluppo 2016-2024. Il 2025-2026 non è stato aperto né guardato.

| Condizione (sulla V1) | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 16,27% l'anno contro 14,41%; discesa -29,2% contro -33,7% | sì |
| 2a. Probabilità di Sharpe sopra lo SPY, almeno 0,80 | 0,60 (con i giorni veri 0,58) | **no** |
| 2b. Probabilità della differenza con lo SPY, con lo sconto per 3 versioni, almeno 0,80 | 0,82 (con i giorni veri 0,82) | sì |
| 3. Segnale rimescolato: il criterio 1 passa al massimo in 5 giri su 100 | 18 su 100 | **no** |
| 4. Mesi veri sopra i mesi finti | +1,22% per cambio (t 1,66, 35) contro -0,40% (t -0,99, 70) | sì |
| 5. Esame intero | t 2,78; anni in perdita 2018 e 2022; probabilità con sconto 0,99 | **no** |

## La prova come è scritta
`REGOLE.md` in questa cartella, con la regola in fondo («nessun anno in perdita»). Scala di un giorno. Letture scelte prima di ogni rendimento: `AMBIGUITA.md`.

## Implementazione
Codice in questa cartella, niente salvato in git: `depositi.py`, `elenchi.py`, `abbina.py`, `scarica_barre.py`, `coperture.py`, `segnale.py`, `aste.py`, `conto.py`.
Dati in `stock/ricerca/dati/p268/` (44 MB). Si rifà nell'ordine: elenchi, abbina, scarica_barre ultimo, abbina, scarica_barre primo, abbina, coperture, segnale, aste, conto (seme 268).
Uscite: `esiti.json`, `anni.csv`, `operazioni.csv`, `mesi_finti.csv`, `rimescolati.csv`, `coppie.csv`, `varianti.csv`.

## Versioni provate
Tre (V1, V2, V3), tutte e sole quelle delle regole, in `varianti.csv` (le tre righe «non eseguita» del primo arresto restano). Sempre in `varianti.csv`, fuori dal conto delle versioni: tre varianti di sola informazione della V1 e i due controlli.

## Dati e controlli
* **Copertura** (l'unico controllo con soglia scritto nelle regole): tutti i 210 elenchi dei 35 cambi sopra il 90% per peso (minima 91,0%, mediana 100%). Coppie fondo-cambio saltate: **6 su 216 (2,8%, soglia di arresto 25%)**, tutte di marzo 2016 perché manca il prezzo di dicembre 2015: XBI, XHB, XOP, XRT, KRE, XME.
* Rispetto al primo arresto (39 coppie sotto soglia) la copertura è salita con lo scarico delle serie mancanti e con la correzione di difetti del mio abbinamento (nomi scritti in modo diverso; simbolo vecchio di una serie che in casa porta il simbolo nuovo).
* Prezzi: `barre_complete.parquet` più 207 serie scaricate. Aste di chiusura: 34.746 su 35.006 chieste; 72 lontane oltre il 10% dalla barra, scartate. Nella V1 18 scambi su 1.400 senza asta.
* Universo: mediana di 434 titoli per cambio; ogni lato ha sempre 10 titoli.
* Pressione oltre il 10% degli scambi medi: 6.364 titoli-cambio su 15.403; fra gli scelti 700 su 700.
* Controllo del conto: senza posizioni rende quanto lo SPY (scarto massimo di un giorno 0,0002%).

## Risultati per versione (2016-2024, conto da 10.000 $)
| | Operazioni | Rendimento l'anno | Discesa più grande | Sharpe (oltre i contanti) | Spese totali | Valore finale |
|---|---|---|---|---|---|---|
| V1 (lunedì → terzo venerdì) | 700 | 16,27% | -29,2% | 0,81 | 903 $ | 38.739 $ |
| V2 (mercoledì → terzo venerdì) | 700 | 14,94% | -34,1% | 0,75 | 669 $ | 34.925 $ |
| V3 (rovesciata, 5 sedute dopo) | 700 | 15,06% | -33,7% | 0,75 | 1.192 $ | 35.256 $ |
| SPY stessi giorni | - | 14,41% | -33,7% | 0,73 | - | - |

Spese della V1: commissioni e tasse 505 $, scarto 7 $, interessi 271 $, prestito 119 $.

| Versione | P sopra lo SPY | P differenza con sconto | P serie con sconto | t robusto (con giorni veri) |
|---|---|---|---|---|
| V1 | 0,60 | 0,82 | 0,99 | 2,78 (2,41) |
| V2 | 0,52 | 0,59 | 0,98 | 2,53 (2,25) |
| V3 | 0,52 | 0,55 | 0,98 | 2,41 (2,25) |

V2 batte lo SPY di poco ma con discesa peggiore; V3 batte lo SPY con discesa pari entro 0,05 punti (-33,68 contro -33,72): non sostituiscono la V1.

### Per anno (rendimento del conto / guadagno composto oltre gli interessi, %)
| Anno | V1 | V2 | V3 | SPY |
|---|---|---|---|---|
| 2016 | 13,3 / 12,9 | 12,6 / 12,3 | 8,5 / 8,2 | 12,0 |
| 2017 | 22,4 / 21,4 | 19,3 / 18,4 | 27,2 / 26,2 | 21,7 |
| 2018 | **-4,6 / -6,5** | **-3,5 / -5,5** | **-7,3 / -9,2** | -4,6 |
| 2019 | 25,9 / 23,8 | 28,7 / 26,6 | 40,3 / 38,2 | 31,2 |
| 2020 | 28,3 / 27,9 | 16,9 / 16,6 | 14,7 / 14,3 | 18,3 |
| 2021 | 25,9 / 25,9 | 31,6 / 31,6 | 28,1 / 28,1 | 28,7 |
| 2022 | **-13,5 / -15,5** | **-16,5 / -18,5** | **-22,5 / -24,5** | -18,2 |
| 2023 | 38,9 / 33,7 | 31,7 / 26,6 | 32,8 / 27,7 | 26,2 |
| 2024 | 19,8 / 14,8 | 23,7 / 18,6 | 29,8 / 24,7 | 24,9 |

Anni in perdita, contati con la somma dei giorni o col guadagno composto: gli stessi (2018 e 2022) per tutte le versioni. La V1 sta sotto lo SPY nel 2018, 2019, 2021 e 2024.

## Sensibilità
| V1, solo informazione | Rendimento l'anno | Discesa | Sharpe |
|---|---|---|---|
| Prestito zero | 16,34% | -29,2% | 0,81 |
| Scarto 0,05% per lato (asta non raggiunta) | 15,84% | -29,3% | 0,79 |
| Debito compensato dal ricavato dei corti | 16,45% | -29,2% | 0,81 |

Rimescolati: rendimento mediano 13,92% l'anno, massimo 16,82%; 3 giri su 100 rendono almeno quanto la V1. Il segnale vero sta in alto, ma il criterio dello SPY è troppo facile da superare a caso per i 5 giri su 100 chiesti.

## Anomalie e possibili errori
* Il guadagno è concentrato: 20 cambi positivi su 35; i tre migliori (marzo 2020 +7,0 punti, dicembre 2023 +4,7, marzo 2022 +4,4) fanno 16 punti su 21. Senza i tre migliori la media per cambio dei mesi veri scende da +1,22% a +0,33% (mediana +0,71%, mesi finti -0,40%).
* Il guadagno viene dai lunghi (+0,96% medio per posizione); sui corti i titoli sono scesi in media dello 0,26%.
* Giorni efficaci sopra i giorni veri in tutte le versioni (3.009, 2.873, 2.603 su 2.264).
* Elenco XOP del 30/9/2023 depositato due volte dalla SEC: contato una volta.
* Corti: non apribili 0 in tutte le versioni. **Sotto i 100 titoli 287 su 350 nella V1** (294 V2, 235 V3): se difficili da prestare, Alpaca conta la quota a lotti interi di 100. Sul passato non si sa quali lo fossero; il criterio usa il 3% l'anno come scritto.
* 12 titoli-evento hanno nella finestra un giorno di correzione sbagliata di Alpaca, neutralizzato con `correggi()`.
* Numero di azioni vecchio dopo fusioni e scorpori: non tocca la prova (non usa il valore di borsa).
* Chiusure forzate per margine: 0.
* Rendimenti del segnale estremi (fino a +1.592%, GameStop a marzo 2021): controllati sui prezzi grezzi, sono veri.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Cosa non è verificato
* Nessuna revisione indipendente del codice.
* L'abbinamento nome-simbolo è controllato col prezzo, non a mano riga per riga; a mano solo 5 elenchi contro i documenti SEC (`controllo_mano.txt`).
* Il raggiungimento delle aste di chiusura con ordini veri.
* Quali titoli fossero davvero prestabili e a che costo.
* Lo studio di Wang, Yao e Yelekenova è letto solo dal riassunto.
* La correzione dei dividendi e frazionamenti di Alpaca oltre all'elenco delle rettifiche note.

## Domande aperte
Nessuna.

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-24), scritte prima di ogni rendimento.
