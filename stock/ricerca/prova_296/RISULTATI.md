# Prova 296: la notte dello stacco della cedola. Fermata prima di ogni rendimento

**Aggiornamento: la prova è poi ripartita ed è finita. Esito: esame intero: no. Vedi la sezione «Ripresa» in fondo; quello che segue subito è il primo tentativo, lasciato com'era.**

## Riepilogo
Il controllo dei dati scritto nelle regole non passa: su 50 titoli, **62 cedole su 1.129 non tornano con Yahoo (5,49%, limite 5%, cioè una su venti)**. Come dicono le regole e l'incarico, mi sono fermato. **Nessun rendimento è stato calcolato o guardato. L'esame non è stato eseguito** (quindi né «passa» né «no»).
Dall'analisi delle differenze: quasi tutte vengono da errori di Yahoo o da società estere; serve una decisione scritta della sessione per ripartire.

## La prova come è scritta
`REGOLE.md`, compresa la nota della sessione. Letture chiuse alle 14:00 del 31/12/2026 in `AMBIGUITA.md`, prima di aste e controlli.

## Implementazione (nessun salvataggio in git)
`dati.py` (cedole, operazioni societarie, cambi di simbolo, moduli dei fondi), `casi.py` (legame cedola-serie, universo), `aste.py` (aste), `aste_mancanti.py`, `controllo.py` (Yahoo, `controllo_yahoo.csv`), `fondi_esclusi.csv`. Il calcolo del conto (`conto.py`) **non è scritto**. Dati in `stock/ricerca/dati/p296/` (101 MB). Seme 296.

## Versioni provate
Zero eseguite. Le tre dichiarate sono in `varianti.csv` come non eseguite.

## Controlli dei dati fatti
| Controllo | Numero | Limite | Esito |
|---|---|---|---|
| Cedole Alpaca contro Yahoo | 62 su 1.129 (5,49%), in 9 titoli su 50 | 5% | **non passa** |
| Casi di V1 (V2, V3) | 23.417 (8.680, 23.599) | almeno 5.000 in V1 | passa |
| Casi senza asta, V1 | 46 (0,20%) | 5% | passa |
| Sedute di SPY senza asta | 1 chiusura su 2.264 | | |

Yahoo non ha 18 titoli estratti (quasi tutti usciti dalla borsa), sostituiti con i successivi: il controllo vede poco le società sparite.

### Le 62 differenze
* **International Paper, 36**: rapporto costante 1,118 fra Alpaca e Yahoo dal 2016 al 2024. I bilanci depositati alla SEC (`CommonStockDividendsPerShareCashPaid`: 1,7825 $ nel 2016, 1,85 $ nel 2024) danno ragione ad Alpaca: Yahoo ha ritoccato le cedole all'indietro.
* **Società estere che Alpaca non segna come estere, 22**: ENI 5, ArcelorMittal 2, Smith & Nephew 8, Telekom Indonesia 5, Magna 2 (per Magna la data è spostata di un giorno: 22/11/2016 contro 23/11).
* **Altre 4**: Atlas Energy 2 (Alpaca 0,40 e 0,25, Yahoo 0,20), Expand Energy 1 (Alpaca 0,63, Yahoo 1,18: ad Alpaca manca una parte), Mid-America 1 (data che Yahoo non ha). Non verificate con una terza fonte.

Senza International Paper: 26 su 1.093 (2,4%). Senza anche le estere: 4 su 1.055 (0,4%). **Queste due percentuali sono fatte dopo aver visto il fallimento**: da sole non riaprono la prova.

## Risultati per versione e per anno, sensibilità
Non calcolati.

## Anomalie e possibili errori
1. **Alto.** La colonna `foreign` di Alpaca non riconosce diverse società estere quotate con certificati di deposito (ENI, ArcelorMittal, Smith & Nephew, Telekom Indonesia) né la canadese Magna, e il filtro sul nome non le prende. Senza un'altra regola entrano nell'universo «società americane»; per loro l'importo (ENI: 0,72 di Yahoo) e la ritenuta non sono quelli delle regole.
2. **Alto, da controllare prima di ripartire.** Le società in accomandita quotate restano nell'universo (le regole escludono fondi ed estere). Chi non è americano subisce sulle loro vendite e distribuzioni ritenute molto più alte del 15% (per quanto ne so: 10% del ricavo della vendita e circa 37% sulle distribuzioni; non verificato qui).
3. Il limite di richieste dichiarato da Alpaca nelle risposte è 200 al minuto; ne ho usate meno di 40. Nessun 429 visto.
4. Il cambio di simbolo: le serie portano il simbolo di oggi e le cedole quello di allora; per legarle ho scaricato l'elenco dei cambi fino al 30/12/2026 (solo nomi, nessun prezzo).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. **Il controllo con Yahoo si considera fallito?** Proposta: la sessione scrive, prima di ogni rendimento, che le differenze dove una terza fonte (bilanci SEC) dà ragione ad Alpaca non contano. Con questa regola International Paper esce e il controllo passa (2,4%). L'alternativa è lasciare la prova ferma.
2. **Estere.** Proposta: escludere chi deposita i moduli delle società estere (20-F, 40-F, 6-K) nell'indice trimestrale della SEC, oltre alla colonna `foreign`.
3. **Società in accomandita.** Proposta: escluderle, perché la ritenuta del 15% delle regole non vale per loro.

## Come ripartire
Le aste sono già scaricate. Manca: chiudere le tre domande, scrivere `conto.py` secondo `AMBIGUITA.md`, eseguire.

## Letture scelte
Le 14 di `AMBIGUITA.md`. In particolare il «caso» del controllo è la singola cedola (scritto prima); contando per titolo (9 su 50, 18%) non passerebbe comunque.

---

# Ripresa (31 dicembre 2026, seconda nota delle regole)

## Riepilogo
**Esame intero: no.** Anni in perdita nell'esame: 2018 e 2022 (col guadagno composto oltre gli interessi anche il 2020). V1 rende **1,7% l'anno contro il 14,6% dello SPY**, con una discesa peggiore (-39,8% contro -33,7%). Il prezzo scende in media dell'86% della cedola (mediana 88%): più dell'85% che resta dopo la ritenuta.

## La prova come è scritta
`REGOLE.md` con le due note. Letture 1-20 in `AMBIGUITA.md`, tutte prima di ogni rendimento. Il 2025-2026 non è stato guardato.

## Implementazione (nessun salvataggio in git)
`dati.py`, `casi.py`, `corretto.py` (estere e accomandite), `aste.py`, `aste_mancanti.py`, `controllo.py`, `controllo2.py`, `conto.py`. Uscite: `risultati.json`, `serie_giornaliere.csv`, `esclusi_estere_accomandite.csv`, `fondi_esclusi.csv`. Seme 296 (controllo nuovo 2961).

## Universo corretto e controllo nuovo
Fuori 157 serie estere (1.034 cedole in universo) e 73 accomandite (1.013). Con «Partners» nel nome e senza sigla nessuna esce (sono società per azioni).
| Controllo nuovo, 50 titoli mai estratti, 1.373 cedole | Errori | Limite | Esito |
|---|---|---|---|
| Col solo Yahoo | 42 (3,06%) | 5% | passa |
| Con la SEC | 3 (0,22%) | 5% | passa |

Yahoo non ha 16 titoli estratti, sostituiti. Errori rimasti: Lazard 9/2/2016 (cedola mancante in parte, 1 caso nel campione), Allstate 30/3/2023, Newell 30/6/2021. Danno ragione ad Alpaca: Crane 28, BGC 9, Broadcom 2.

## Versioni provate
Tre, tutte in `varianti.csv`.

## Risultati per versione (5 gennaio 2016 - 31 dicembre 2024, 2.263 sedute)
| | V1 (fissata) | V2 | V3 | SPY |
|---|---|---|---|---|
| Casi | 21.646 | 7.317 | 21.826 | |
| Acquisti fatti (non comprabili) | 21.444 (186) | 7.313 (2) | 21.600 (210) | |
| Rendimento l'anno | 1,68% | 5,32% | 0,91% | 14,60% |
| Discesa più grande | -39,8% | -36,1% | -39,8% | -33,7% |
| Sharpe (252 giorni) | 0,18 | 0,38 | 0,14 | 0,85 |
| Spese in 9 anni | 3.379 $ | 2.070 $ | 3.330 $ | |
| Conto finale da 10.000 $ | 11.616 $ | 15.930 $ | 10.852 $ | |
| Cedola lorda, rendimento / discesa | 18,0% / -34,7% | 15,6% / -34,9% | 18,0% / -34,7% | 14,6% / -33,7% |
| Tutto netto | 1,49% / -40,2% | 5,08% / -36,1% | 0,72% / -40,2% | 14,31% / -33,8% |
| Titoli con le frazioni | 1,14% / -40,8% | 5,08% / -36,1% | 0,31% / -40,7% | |

Anche con la cedola lorda la lettura 1 non passa: la discesa è peggiore di quella dello SPY.

## Lettura scritta prima (V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY, discesa non peggiore | 1,68% contro 14,60%; -39,8% contro -33,7% | no |
| 2a. Probabilità di Sharpe sopra lo SPY | 0,013 (0,023 con i giorni veri) | no |
| 2b. Probabilità sulla differenza, con lo sconto per 3 versioni | 0,000 | no |
| 3. Segnale rimescolato: passa al massimo 5 volte su 100 | 0 su 100 (media 11,5% l'anno, migliore 14,2%) | condizione rispettata, ma V1 fa molto peggio dei titoli a caso |
| 4. t robusto da 3 | 0,25 (0,23 con i giorni veri) | no |
| 4. Probabilità da 0,80 | 0,46 | no |
| 4. Nessun anno in perdita | 2018, 2022 | no |

V2: t 0,90 (0,80), probabilità 0,68, probabilità contro lo SPY 0,057 (0,079). V3: t 0,11 (0,10), probabilità 0,41, contro lo SPY 0,009 (0,017). L'esame conta 2.792 giorni efficaci su 2.263 veri: col tetto non cambia nessun esito.
Cose che la fanno fallire, dalle regole: il prezzo scende più della cedola netta (sì). Almeno 5.000 casi (21.646) e aste mancanti (16 casi, 0,07%) a posto.

## Per anno (rendimento composto, lordo di interessi)
| Anno | V1 | V2 | V3 | SPY | V1: notte del caso meno notte SPY |
|---|---|---|---|---|---|
| 2016 | 2,7% | 4,1% | 2,7% | 13,6% | -0,060% |
| 2017 | 10,7% | 10,3% | 10,7% | 21,7% | -0,065% |
| 2018 | -15,9% | -11,0% | -15,9% | -4,6% | -0,080% |
| 2019 | 16,9% | 21,5% | 16,9% | 31,2% | -0,065% |
| 2020 | -0,8% | 4,9% | -1,6% | 18,3% | -0,139% |
| 2021 | 11,9% | 22,3% | 8,2% | 28,7% | -0,116% |
| 2022 | -23,7% | -22,7% | -24,7% | -18,2% | -0,063% |
| 2023 | 7,5% | 13,6% | 6,6% | 26,2% | -0,057% |
| 2024 | 14,1% | 13,9% | 13,5% | 24,9% | -0,043% |

## Informazioni accanto
* Discesa del prezzo in rapporto alla cedola: media 0,86, mediana 0,88.
* Notte del caso (cedola netta): media -0,039%. Gli stessi titoli nelle notti senza stacco: +0,046%.
* Per scambi medi al giorno (notte del caso): 5-20 milioni -0,039% (6.950 casi), 20-100 milioni -0,021% (7.928), oltre 100 milioni -0,061% (6.752).

## Sensibilità alle versioni vicine
Alzare la soglia a 1% migliora (5,3% l'anno) ma resta lontano dallo SPY; aggiungere le straordinarie peggiora (0,9%). Nessuna si avvicina.

## Anomalie e possibili errori
1. Fra i titoli senza stacco del segnale rimescolato ci sono 40 notti oltre il 50%: alcune sono operazioni societarie che l'elenco di Alpaca non ha (Waste Connections 1/6/2016, SITE Centers 21/5/2018, Keurig Dr Pepper 10/7/2018). Sono rare e non cambiano lo 0 su 100. Nei casi veri le notti oltre il 20% sono 4; le più grandi (Occidental 9/3/2020, Hawaiian Electric 17/8/2023) coincidono con fatti noti a memoria, non ricontrollati.
2. Ad Alpaca mancano in parte alcune cedole (Lazard, Expand Energy): il rendimento dei casi è un poco sottostimato.
3. La cedola è reinvestita subito, mentre è pagata settimane dopo: un piccolo vantaggio per la strategia.
4. Il filtro delle accomandite si basa sulla sigla nella ragione sociale: toglie anche qualche accomandita tassata come società (per esempio Plains GP).

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna per chiudere la prova. Non verificato: la regola dei trader giornalieri presso Alpaca (serve solo prima di un eventuale conto, che qui non si pone).

## Letture scelte
Le 20 di `AMBIGUITA.md`.
