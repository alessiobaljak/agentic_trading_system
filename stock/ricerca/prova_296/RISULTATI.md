# Prova 296: la notte dello stacco della cedola. Fermata prima di ogni rendimento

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
