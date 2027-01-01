# Prova 347: madri e figlie quotate. Risultati 2016-2024

Calcolati il 1° gennaio 2027 (ora universale). Il 2025-2026 non è stato letto.

## Riepilogo
**Esame intero: no** (versione fissata A; anni in perdita oltre gli interessi: 2016 e 2020). La A rende 4,80% l'anno contro 14,60% dello SPY degli stessi giorni, con una discesa di 47,9% contro 33,7%. Nessuna delle tre versioni passa.

| Condizione della lettura (versione A) | Soglia | Numero | Esito |
|---|---|---|---|
| 1. Più dello SPY con discesa non peggiore | tutte e due | 4,80% contro 14,60%; -47,9% contro -33,7% | no |
| 2a. Probabilità di uno Sharpe sopra quello dello SPY | almeno 0,80 | 0,07 | no |
| 2b. Probabilità sulla serie differenza, 3 versioni | almeno 0,80 | 0,08 | no |
| 3. Segnale rimescolato, 100 giri | passa al massimo 5 volte | 0 volte | sì |
| 4. Casi | almeno 200 | 449 | sì |
| 5. Nessun anno in perdita | zero | 2016, 2020 | no |
| 5. t robusto | almeno 3 | 0,76 (0,74 con i giorni veri) | no |
| 5. Probabilità con 3 versioni | almeno 0,80 | 0,60 | no |

## La prova come è scritta
`REGOLE.md`: si confronta la madre con la sua fetta di figlia quotata (più SPY per il resto); quando in 5 sedute si stacca di almeno 2 deviazioni e del 3%, si scommette sul rientro per al massimo 10 sedute, 25% del conto per gamba, al massimo 4 posizioni, ordini in asta d'apertura.

## Implementazione
Nessun salvataggio fatto (non tocca a chi calcola). Tutto in `stock/ricerca/prova_347/`:
* `dati.py` (moduli della SEC 2014-2024, coppie, segnali), `sec.py` (settore e fondi), `scarica.py` e `scarica_correzioni.py` (aste e barre di Alpaca), `conto.py` (casi e conto), `prova.py` (versioni, esame, rimescolato).
* Per rifare tutto, in ordine: `dati/p347/tmp/scarica_moduli.sh`; poi `python3 -m stock.ricerca.prova_347.dati moduli`, `... .dati giorni`, `.sec`, `.scarica`, `.scarica_correzioni`, `.prova`. Seme 347.
* Uscite: `risultati.json`, `casi.csv`, `operazioni_A.csv` (B, C), `giornaliero_A.csv` (B, C), `rimescolato.csv`, `varianti.csv`, `AMBIGUITA.md`.
* Dati in `stock/ricerca/dati/p347/`: 455 MB (limite 800).

Controlli dei dati: 1.378 coppie «socio oltre il 10% quotato» nei moduli; 61 con casi. Il 2019 dà 46 casi con il blocco fisso di 10 sedute, come il conteggio dello scout; con lo stesso metodo i casi sono 419 nel 2016-2024 (contati prima della regola 201), con l'uscita per recupero 449. Vornado e JBG non compaiono: la regola dell'uscita toglie quella falsa coppia. 12 operazioni rifatte a mano dai prezzi d'apertura delle barre: tornano, salvo le differenze fra asta e primo scambio e tre casi in cui il mio rifacimento a mano prendeva la serie o il prezzo sbagliato (due con lo stesso simbolo per madre e figlia, uno chiuso all'ultima chiusura), poi ricontrollati.

## Versioni provate
Tre, quelle scritte (A, B, C), più sei righe di sola informazione per ognuna e il rimescolato. Registro: `varianti.csv`. È stata fatta **una seconda corsa** dopo aver visto la prima, per un errore di dati mio (AMBIGUITA punto 27): la prima usava aste di un'altra società per AM, SPB e WES. Prima corsa: A 4,61%, B 1,49%, C 6,06% l'anno; l'esito non cambia. Nessuna regola è stata modificata.

## Risultati per versione
Conto di partenza 10.000 $. Sharpe su 252 giorni, grezzo. Mesi in guadagno: quanti su cento.

| | A (fissata) | B (senza notizie proprie) | C (fetta da 0,5) | SPY |
|---|---|---|---|---|
| Casi / posizioni aperte | 449 / 419 | 316 / 309 | 205 / 202 | - |
| Rendimento l'anno | 4,80% | 1,50% | 6,01% | 14,60% |
| Discesa più grande | -47,9% | -39,3% | -26,9% | -33,7% |
| Sharpe | 0,37 | 0,18 | 0,60 | 0,85 |
| Mesi in guadagno su cento | 62 | 60 | 65 | 71 |
| Capitale finale | 15.234 $ | 11.427 $ | 16.890 $ | - |
| Commissioni e tasse | 674 $ | 507 $ | 468 $ | - |
| Prestito titoli / debito | 1.016 / 1 $ | 761 / 0 $ | 587 / 0 $ | - |
| Interessi incassati sui contanti | 1.390 $ | 1.479 $ | 1.998 $ | - |
| Gamba venduta, parte di quella scritta | 96% | 96% | 98% | - |
| Probabilità 2a / 2b | 0,07 / 0,08 | 0,01 / 0,03 | 0,13 / 0,06 | - |
| t robusto (con i giorni veri) | 0,76 (0,74) | 0,11 (0,10) | 1,51 (1,26) | - |
| Probabilità dell'esame | 0,60 | 0,35 | 0,77 | - |
| Anni in perdita | 2016, 2020 | 2016, 2020, 2023, 2024 | 2016, 2017, 2020 | - |

L'esame a volte conta più giorni efficaci di quelli veri (C: 3.253 su 2.263): con i giorni veri la probabilità 2a della C è 0,17, e l'esito non cambia. Gli anni in perdita col guadagno composto oltre gli interessi sono gli stessi.

## Per anno (guadagno composto del conto)
| Anno | A | A oltre interessi | B | C | SPY |
|---|---|---|---|---|---|
| 2016 | -14,8% | -15,1% | -10,2% | -3,1% | 13,6% |
| 2017 | 4,5% | 3,6% | 4,4% | -0,1% | 21,7% |
| 2018 | 8,4% | 6,5% | 11,7% | 14,1% | -4,6% |
| 2019 | 23,4% | 21,3% | 17,3% | 19,2% | 31,2% |
| 2020 | -28,0% | -28,4% | -29,3% | -17,2% | 18,3% |
| 2021 | 21,2% | 21,1% | 24,2% | 10,9% | 28,7% |
| 2022 | 10,4% | 8,4% | 4,0% | 9,5% | -18,2% |
| 2023 | 15,4% | 10,2% | 2,5% | 17,1% | 26,2% |
| 2024 | 15,2% | 10,1% | -0,8% | 8,9% | 24,9% |

Nelle operazioni della A: guadagno medio per caso 0,54% sulla gamba della madre (mediana 0,78%), 57% in guadagno, 37% usciti per recupero, durata media 8 sedute. L'ipotesi del conto a mente era 2%. La peggiore: EQT venduta ed Equitrans comprata il 28 febbraio 2020, -63% sulla gamba (circa -16% del conto).

## Sensibilità (solo informazione, fuori dall'esame)
| Variante | A | B | C |
|---|---|---|---|
| Prestito 0% | 6,11% | 2,30% | 6,61% |
| Prestito 15% | 0,29% | -1,99% | 3,62% |
| Scarto 0,05% per lato | 2,79% | -0,25% | 4,77% |
| Debito compensato | 4,80% | 1,50% | 6,01% |
| Solo titoli segnati facili oggi | 1,91% | 0,67% | 4,56% |
| Senza i soli segnati non facili | 1,11% | -0,71% | 5,46% |

Nessuna cambia l'esito. Con «solo facili oggi» la C ha 138 casi (sotto 200) e discesa 13,2%, ma rende 4,56% contro 14,60% dello SPY. Rimescolato: rendimento mediano -4,30% l'anno, massimo 3,34%.

## Anomalie e possibili errori
1. **Alto (dati comuni, segnalato e non corretto).** Le barre corrette non tolgono la distribuzione di Arlo agli azionisti di Netgear: il 2 gennaio 2019 la chiusura corretta di NTGR fa -36% finto, e `rettifiche_sbagliate.csv` non l'ha. Ne nasce un caso finto (NTGR e ARLO, in tutte le versioni) che guadagna 22% sulla gamba, circa 5 punti di conto: aiuta la strategia, quindi l'esito non cambia.
2. **Medio.** Chi scende sotto il 10% non deposita più moduli: l'ultima quota può restare vecchia (da guardare Windstream su Communications Sales & Lease 2017-2018 e Alcoa su Alcoa Upstream 2018). Non verificato caso per caso.
3. **Medio (mio, corretto).** Senza `asof` Alpaca dà, per un simbolo passato a un'altra società, la serie di quella: tre serie (1.896 giorni). Ora rifatte; dove la chiusura non torna entro il 10% non si usa l'asta.
4. **Basso.** Nessuna correzione per frazionamenti fra il modulo o il frontespizio e il giorno del segnale: w può essere sbagliato fino al deposito successivo.
5. **Basso.** 72 aperture usate su 1.796 senza asta: usata l'apertura della barra. Il comprato più venduto è arrivato al 216% del conto durante la tenuta (all'apertura al massimo 200%); nessuna chiusura forzata.
6. Regola 201: 13 casi saltati nella A. Madri finanziarie tolte: 6; fondi registrati: nessuno. 2 società senza comunicati nel file usato dalla B.
7. I file di passaggio miei in `dati/p347/tmp/` (`ctl*.py`, `nota.py`, `__pycache__`) **non sono stati cancellati**: il comando di pulizia è stato fermato dal blocco delle prove indipendenti e non l'ho rifatto. `scarica_moduli.sh` è rimasto lì e serve per rifare la prova; `conta.py` e `scarica.sh` dello scout restano.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. La distribuzione di Arlo del 2 gennaio 2019 va aggiunta a `rettifiche_sbagliate.csv`? La decide la sessione principale.
2. La pulizia dei file di passaggio in `dati/p347/tmp/` va fatta dalla sessione principale.

## Non verificato
Quali titoli fossero davvero prestabili in passato; le quote vecchie sotto il 10%; altre distribuzioni non corrette più piccole (ho guardato solo le cadute di un giorno oltre il 22%); nessuna revisione indipendente; la corsa finale non è stata ripetuta una seconda volta per confronto.

## Letture delle regole scelte (testo intero in `AMBIGUITA.md`, chiuse alle 14:28 prima di ogni rendimento)
* Coppie e quota come in `conta.py`; serie più scambiata a 20 sedute; v di ogni giorno nella finestra.
* Fondi registrati fuori; caso contato prima del limite di 4 posizioni.
* Quote intere decise alla chiusura del giorno del segnale, anche per chi compra; gambe in SPY non compensate.
* Interessi accreditati su conto meno comprato; regola 201 anche sullo SPY.
* Comunicati della B da 7 giorni di calendario prima fino alle 16 del giorno del segnale.
* «Non facili oggi» in due letture (con e senza i titoli assenti dall'elenco).

## Fatti per la scheda
* Alpaca senza `asof`: per un simbolo poi passato a un'altra società (AM, SPB, WES fino al 2018-2019) le barre e le aste storiche sono dell'altra; con `asof` sono quelle giuste.
* Le barre corrette di Alpaca non correggono la distribuzione di Arlo da Netgear (2 gennaio 2019, -36% finto).
* Un socio sceso sotto il 10% non deposita più i moduli 3, 4 e 5: l'ultima quota scritta può restare vecchia per anni.
