# Prova 044: tutti gli indicatori tecnici fra di loro, candele di 1 ora, 4 ore, un giorno

**Indistinguibile dalla fortuna** (sezione 10 delle regole): nessuno dei numeri veri supera il 95° valore del caso.

## Riepilogo
* Versioni G, M, S: **esame intero: no** tutte e tre, e nessuna regge il 2021-2024. La prova non passa.
* Nessuna singola scelta passa l'esame (0 su 14), nessuna regge il 2021-2024 (0 su 3 del gruppo, 0 su 11 delle coppie).
* Calcolo del 2 gennaio 2027, solo fino al 31/12/2024. Niente 2025-2026.

## La prova come è scritta
`forex/ricerca/prova_044/REGOLE.md` (salvata in git, commit 53093ce3): 68 segnali, 3.971 combinazioni per durata, due versi, 23.826 regole, 48 coppie (1.143.648 prove coppia-regola). Scelta sul 2016-2020, verifica sul 2021-2024, confronto con i segnali ruotati.

## Implementazione
File in `forex/ricerca/prova_044/` (nessun commit): `segnali.py`, `base.py` (candele, griglia, spese), `motore.py` (numba), `primo.py`, `secondo.py`, `caso.py`, `controlli.py`, `AMBIGUITA.md`. File di passaggio in `forex/ricerca/dati/p044/` (501 MB). Repository: 2,2 MB. Seme 44.

### Ore dei passaggi (UTC, 2 gennaio)
| Ora | Passaggio |
|---|---|
| 08:17 | ambiguità scritte |
| 08:18 | prova del programma su EURUSD e USDTRY (candele e segnali) |
| 08:19-08:21 | candele e segnali di tutte le 48 coppie (nessun rendimento) |
| 08:22 | controlli: programma, niente futuro, tre operazioni, segnale a caso |
| 08:23:20-08:23:54 | primo tempo, solo 2016-2020; liste salvate alle 08:23:54 |
| 08:24:34-08:27:22 | secondo tempo ed esame |
| 08:28-09:05 | 40 rotazioni del confronto con il caso |
| 09:05 | controllo a mano rieseguito dopo una pulizia del codice |

Il secondo programma ha controllato che le liste lette dai file siano quelle che si riottengono. Lo spostamento zero del confronto con il caso ridà esattamente i numeri veri. Calcolo in tutto circa 44 minuti: sopra i 40 perché il minimo di 40 rotazioni lo impone.

### Controlli
* Motore, miscela e un conto passo per passo in Python, 60 regole per 2 coppie: differenza massima in un giorno 0,000001%.
* Niente futuro: EURUSD, GBPJPY, USDTRY, dati troncati a tre date, tre durate, tutti i 68 segnali, le 4 tendenze lunghe e i 6 filtri: 29.753.568 valori, 0 diversi.
* Segnale a caso prima delle spese (candele di 1 ora, 28 coppie, 2016-2020, 20 estrazioni): t medio -0,17, dispersione 0,62.

### Tre operazioni rifatte a mano (regole prese a caso; prezzi dai file a un minuto, tassi da `tassi.csv`)
| Coppia e regola | Lato | Entrata e uscita (New York) | Notti | Movimento | Spese | Interessi | Netto a mano = programma |
|---|---|---|---|---|---|---|---|
| EURUSD, `4h:T5+T11:contrario` | compra | mar 5/12/2017 01:00, dom 10/12 21:00 | 6 (mercoledì triplo) | -0,7642% | 0,0148% | -0,0379% | -0,8169% |
| USDJPY, `1h:G4>T17b\|V2:contrario` | vende | ven 5/1/2018 15:00, lun 8/1 09:00 | 1 | +0,1881% | 0,0157% | -0,0062% | +0,1662% |
| GBPCHF, `1g:F2+F3:contrario` | compra | gio 28/3/2019 18:00, lun 1/4 18:00 | 2 | +0,5009% | 0,0392% | +0,0042% | +0,4659% |

Esecuzione sul primo minuto dopo la fine della candela. La spesa di compera è la tabella delle differenze più 0,007% di commissione; il valore della tabella e la regola delle notizie vengono dalle funzioni `spese.differenza` e dall'elenco del programma, non ricalcolati a mano.

## Versioni provate
Tre: G (miscela di 3 regole sul gruppo), M (la prima del gruppo), S (miscela di 11 coppia-regola). Registro: `varianti.csv.gz` (righe `VERSIONE G/M/S` e le 23.826 regole per i due gruppi); `famiglie.csv`, `per_coppia.csv`, `riassunto.json`.

## Quante passano e quante reggono, accanto al caso (40 rotazioni)
| Numero | Vero | Caso: media | Caso: 95° valore | Rotazioni almeno pari al vero |
|---|---|---|---|---|
| Regole del gruppo che passano il primo tempo | 4 | 11,0 | 81,2 | 13 su 40 |
| Scelte del gruppo | 3 | 2,5 | 11,1 | 11 su 40 |
| Scelte del gruppo che reggono | 0 | 0,03 | 0 | 40 su 40 |
| t di G sul 2021-2024 | +0,14 | -0,95 | +0,25 | 4 su 32 (in 8 rotazioni nessuna regola passa) |
| Coppie-regola che passano il primo tempo | 31 | 52,0 | 153,2 | 22 su 40 |
| Scelte delle coppie | 11 | 7,8 | 13 | 7 su 40 |
| Scelte delle coppie che reggono | 0 | 0,13 | 1 | 40 su 40 |

## Risultati per versione
| | G (28 coppie) | M | S |
|---|---|---|---|
| Esame intero | no | no | no |
| Netto positivo | sì | sì | sì |
| Anni in perdita | 2021, 2022 | 2021, 2022 | 2022, 2023 |
| t robusto (serve 3) | 2,81 | 2,15 | 4,25 |
| Probabilità che non sia fortuna (serve 0,80) | 0,10 | 0,01 | 0,22 |
| Sharpe 2016-2024 | 1,03 | 0,72 | 1,55 |
| Rendimento l'anno | 0,84% | 0,90% | 6,85% |
| Netto 2016-2020, t | +7,6%, 4,00 | +7,9%, 2,77 | +94,3%, 6,21 |
| Netto 2021-2024, t | +0,26%, 0,14 | +0,45%, 0,18 | -6,6%, -0,77 |
| Regge il 2021-2024 | no | no | no |
| Mesi in guadagno su 100 | 57,4 | 55,6 | 64,8 |
| Discesa più grande | -2,6% | -2,5% | -12,9% |
| Giorno peggiore alla chiusura | -0,37% | -0,72% | -1,52% |
| Perdita peggiore dentro il giorno | -0,45% (15/1/2016) | -1,24% (7/8/2024) | -1,63% (24/6/2016) |
| 7/10/2016, 3/1/2019, 5/8/2024 | 0,00; +0,39; -0,01% | 0,00; +0,36; -0,23% | -0,07; -0,15; -0,15% |
| Operazioni | 1.612 | 813 | 2.849 |
| Guadagno medio per operazione prima e dopo (valore di una coppia) | 0,061%, 0,044% | 0,139%, 0,094% | 0,108%, 0,078% |
| Movimento l'anno, prima delle spese | 1,16% | 1,35% | 9,34% |
| Differenza l'anno (commissione compresa) | 0,22% | 0,31% | 1,83% |
| Scarto l'anno | 0,03% | 0,04% | 0,35% |
| Interessi incassati / pagati l'anno | 0,03% / 0,11% | 0,04% / 0,12% | 0,25% / 0,70% |
| Coppie in guadagno | 21 su 28 | 22 su 28 | 10 su 11 |
| Valuta con la quota più alta del guadagno | sterlina, 29% | dollaro neozelandese, 31% | yen, 28% |
| Con differenza doppia: rendimento l'anno, anni in perdita | 0,63%; 2021-2023 | 0,59%; 2021, 2022, 2024 | 4,91%; 2021-2024 |

Con la differenza fra le voci annue (somma divisa per 9) e il rendimento composto ci sono scarti di pochi centesimi di punto.

Probabilità: la miglior versione senza valore fra quelle provate avrebbe per caso uno Sharpe di 1,48 (lista del gruppo) e di 1,82 (lista delle coppie).

Coppie di G: migliori GBPCAD +0,91%, GBPJPY +0,81%, EURJPY +0,74%; peggiori AUDCAD -0,35%, EURAUD -0,39%, USDCAD -0,46% (somma sul conto, 9 anni). Di S: GBPJPY +23,3% da sola, poi USDJPY +7,6%.

### Per anno
| Anno | G | M | S |
|---|---|---|---|
| 2016 | +3,16% | +1,71% | +30,21% |
| 2017 | +1,05% | +2,18% | +7,20% |
| 2018 | +0,50% | +1,04% | +6,09% |
| 2019 | +2,15% | +2,27% | +18,28% |
| 2020 | +0,52% | +0,50% | +10,91% |
| 2021 | -0,20% | -0,17% | +0,95% |
| 2022 | -0,43% | -0,37% | -3,09% |
| 2023 | +0,07% | +0,99% | -5,00% |
| 2024 | +0,82% | +0,01% | +0,46% |

## Le scelte
### Gruppo (ne esistono solo 3; conto a 3 volte, 3/28 per coppia)
Tutte candele di un giorno e verso contrario. Fra parentesi il netto sulle altre 20.
| Scelta | In parole semplici | 2016-2020 | 2021-2024 | Anni in perdita |
|---|---|---|---|---|
| 1 `G2>C2\|V3` (è M) | candela con ombra lunga d'accordo con la tendenza delle settimane (media 10 contro 50), tendenza forte; si fa il contrario | +7,9% (-2,5%) | +0,45% (+1,5%) | 2021, 2022 |
| 2 `F14+R1b` | più di 6 chiusure in salita su 10 e insieme indice di forza a 2 giorni molto basso (o lo specchio); si fa il contrario | +4,7% (-3,8%) | +0,90% (-1,4%) | 2022, 2023 |
| 3 `G2>A5\|V1` | uscita da una compressione d'accordo con la tendenza delle settimane, con ampiezza sopra la norma; si fa il contrario | +9,9% (-14,2%) | -0,73% (-3,7%) | 2021, 2022, 2023 |

### Coppie da sole, le prime cinque (conto a 1 volta)
| Coppia, candela | In parole semplici | 2016-2020 | 2021-2024 |
|---|---|---|---|
| EURCAD, 4 ore | supertendenza d'accordo con il canale di 20 giorni, bande strette; al contrario | +21,2% | -3,3% |
| NZDUSD, un giorno | curva di Coppock e linea psicologica d'accordo; al contrario | +36,5% | -7,2% |
| GBPUSD, 4 ore | stocastico in eccesso d'accordo con il canale di 20 giorni, bande strette; al contrario | +16,6% | -2,0% |
| CADCHF, 4 ore | oscillatore Awesome d'accordo con il canale di 20 giorni, bande strette; al contrario | +18,8% | -10,5% |
| AUDUSD, 4 ore | equilibrio compratori e venditori più figura di mezza ripresa; dritto | +8,4% | -4,0% |

Delle 11 scelte, 4 sono in guadagno netto nel 2021-2024 (GBPJPY, NZDCAD, USDJPY, EURJPY) ma tutte con almeno un anno in perdita.

## Il gruppo delle altre 20
| | G | M |
|---|---|---|
| Esame intero | no (netto non positivo) | no (netto non positivo) |
| Rendimento l'anno | -0,90% | -0,11% |
| 2016-2020 / 2021-2024 | -6,7% / -1,1% | -2,5% / +1,5% |
| Anni in perdita | 2016, 2017, 2018, 2020, 2021, 2023, 2024 | 2016, 2017, 2018, 2023, 2024 |

Interesse della lira più alto di 20 punti: non cambia l'esito (somma dei giorni di G sulle 20 da -7,99% a -8,13%, di M da -0,91% a -1,12%). Nelle scelte delle coppie non ci sono lire.

## Quale famiglia e quale durata va meno male
Media delle regole del gruppo, conto a 3 volte, per anno (`famiglie.csv`).
| Candela (tutte le regole, due versi) | Netto 2016-2020 | Netto 2021-2024 | Regole in guadagno 2016-2020 / 2021-2024 |
|---|---|---|---|
| un giorno | -1,5% | -1,5% | 25% / 21% |
| 4 ore | -5,4% | -5,8% | 2% / 5% |
| 1 ora | -22,8% | -24,0% | 0,3% / 0,2% |

* **Dopo le spese** vanno meno male le candele di un giorno e le combinazioni che scambiano poco: le figure di candele (terne con filtro -2,8% e -3,0% l'anno, coppie -1,5% e -1,6%); la peggiore è la forza (segnali da soli -28,8% e -30,3%).
* **Prima delle spese** (segnali da soli, per verso): sulle candele di 1 ora il più alto è il ritorno preso dritto (+8,6% e +5,2% l'anno), vicino alla forza presa al contrario (+7,5% e +3,7%): dopo le spese restano -35,6% e -41,9%. Sulle candele di un giorno la tendenza al contrario (+3,5% e +1,5%; netto -0,4% e -2,7%).
* Regole del gruppo in guadagno in tutti e quattro gli anni 2021-2024: 221 su 23.826. Coppie-regola in guadagno in tutti i nove anni: 246 su 1.143.648. La regola del gruppo con il t più alto sul 2016-2024 arriva a 2,63.

## Sensibilità alle versioni vicine
Non sono stati cambiati parametri (non previsto). Accanto: differenza doppia (peggiora, stesso esito), altre 20 coppie (netto negativo), singole scelte (nessuna passa).

## Anomalie e possibili errori
* Durante il secondo programma il sistema ha avvisato che il nucleo ha fermato almeno un processo per mancanza di memoria. Il programma è arrivato in fondo e ha scritto tutti i file; non so quale processo sia stato fermato (altre prove giravano accanto).
* `forex/README.md` dice che le notti del 25 dicembre e del 1° gennaio «non si contano» e insieme che questo fa lo 0,9% in più del vero; `spese.notte` conta ogni giorno lavorativo. Ho usato lo strumento com'è (effetto trascurabile). Frase da chiarire.
* Un comando fermato dal blocco, a lavoro finito: conteneva uno stato di git senza percorso (avrebbe elencato anche file non miei). Non l'ho rifatto; la lettura di `/home/user/agentic_trading_system/forex/ricerca/prova_044/per_coppia.csv`, che stava nello stesso comando, l'ho rilanciata da sola. Un primo stato di git senza percorso, alle 09:05, aveva elencato solo nomi di file di questa prova nelle righe mostrate. Non ho aperto file, registro o risultati di altre prove.
* Nessun errore del programma dopo aver visto risultati: niente è stato rifatto.

## Che cosa non è verificato
* La revisione indipendente.
* Gli indicatori non sono stati confrontati uno per uno con una seconda libreria: il controllo è solo sul futuro e sulla coerenza del conto.
* Nei controlli a mano spesa della tabella e notizie vengono dalle stesse funzioni del programma.
* La perdita dentro il giorno usa il prezzo di chiusura di ogni minuto, senza la fascia 16:55-18:00, e non il prezzo di acquisto per le vendite aperte.
* Confronto con il caso su 40 rotazioni (il minimo, non le 100 obiettivo).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna che cambi l'esito.

## Fatti per la scheda
* Sulle 28 coppie principali e incroci, 2016-2024, lunedì-giovedì, la differenza mediana di `spese.differenza` senza commissione è 0,021% alle 18:00 di New York, 0,014% alle 19:00 e 0,012% alle 9:00: chi esegue una candela di un giorno alla riapertura paga più che nelle ore di Londra.

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (26 letture e la tabella delle spese).

## Aggiunta della sessione principale (2 gennaio 2027), dopo i risultati: le regole senza anni in perdita
Domanda non prevista dalle regole, fatta guardando tutti e nove gli anni: **non decide**. Programma `nove_anni.py`, tabella `nove_anni.csv` (candele di un giorno e di 4 ore, gruppo delle 28).
* **8 regole su 23.826** sono in guadagno in ognuno dei nove anni. Sono otto varianti della stessa idea, su candele di un giorno: quando il canale di 20 settimane, un indicatore di tendenza e la forza della tendenza (ADX sopra 25) dicono tutti la stessa cosa, si va **contro**. La migliore (con la pendenza di 100 giorni): +5,4, +8,9, +7,2, +3,4, +0,2, +0,5, +1,9, +1,0, +17,2% dal 2016 al 2024; t 2,51.
* **Per caso** (60 rotazioni dei segnali): in media 0,65 regole così, al massimo 5; almeno una in 18 rotazioni su 60; con un t di almeno 2,51 in 5 su 60. Otto insieme non escono mai, ma sono quasi la stessa regola: contano come una.
* **Contro l'idea**: sulle altre 20 coppie la stessa regola perde in 8 anni su 9 (t −1,59), e dal 2020 al 2023 sulle 28 guadagna quasi niente. Non era fra le scelte perché il t sul 2016-2020 era 1,76, sotto la soglia di 2,0 scritta prima. Le mancano il t da 3 e la probabilità contando tutte le regole provate.
