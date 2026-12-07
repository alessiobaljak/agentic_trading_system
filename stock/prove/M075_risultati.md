# Misura 75 — i giorni nuovi dal 1° ottobre 2026, e il demo contro le sue regole: risultati

Regole: `M075_giorni_nuovi.md` (scritte e committate prima del calcolo). Ogni rifatta si aggiunge in cima, con la sua data. Le rifatte non decidono niente da sole: valgono la segnalazione e le tolleranze delle regole. Una serie segnalata non si spegne e non si cambia: va in `STATO.md` e, per le parti sul demo, al proprietario nel messaggio del lunedì.

## Rifatta del 2026-12-07 12:17 UTC: dal 2026-10-01 al 2026-12-04 (46 sedute)

Calcolato da `python -m stock.prove.m075` con le regole di `M075_giorni_nuovi.md` (committate prima). È una misura: nessun esame, nessuna serie salvata, nessuna decisione. Prezzi: Alpaca (feed sip, prezzi non rettificati, rettificati da noi), nei tipi d'archivio `1Day_raw_nuovi`, `azioni_nuovi`, `1Min_raw_nuovi` (fuori dal repository). Nessun rendimento di una strategia prima del 2026-10-01: i prezzi di prima servono solo per gli indicatori. Con così poche sedute si vedono solo le differenze grosse (lo Sharpe di 45 giorni ha un errore di circa 2,4): non si conferma né si boccia un vantaggio.

### 1. Le sei parti e la miscela sui giorni nuovi

* **La partenza** (ordini la sera del 2026-09-30, eseguiti all'apertura del 2026-10-01): calma decisa il 2026-09-25 (quota SPY 1.4883, QQQ 0.9920); ampiezza decisa il 2026-09-30 (42.4% dei membri sopra la media → quota 0.49); banca centrale fuori.
* **La banca centrale**: comunicati nella finestra 2026-10-28; saltati SPY nessuno, QQQ nessuno; giorni con minuti mancanti SPY nessuno, QQQ nessuno; giorni senza barre al minuto nessuno.
* **I dividendi di Alpaca** nella finestra (da leggere: l'elenco di Alpaca non è completo, `METODO.md` sezione 3): SPY 0, QQQ 0.
* **I titoli che contano nell'ampiezza a tavolino** (con 200 chiusure valide, sui membri dell'elenco): 2026-09-30 500 su 503; 2026-10-30 500 su 503; 2026-11-30 500 su 503.
* **L'elenco dei membri** per l'ampiezza: 2026-09-30 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27); 2026-10-30 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27); 2026-11-11 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27); 2026-11-30 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27); 2026-12-04 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27). Titoli: 503; senza prezzi utilizzabili 0; download falliti 0.
* Giorni della miscela senza tutte e sei le parti: nessuno. Ordini rifiutati dal simulatore: 0.

| Serie | Sedute | Guadagno con i costi | SPY stessi giorni | Differenza | Giorni investiti | Esposizione media | Ordini (passato per le stesse sedute) | Beta (dal 2026-10-02) |
|---|---|---|---|---|---|---|---|---|
| P007_SPY | 46 | +0.20% | -4.53% | +4.73% | 4% | 2% | 2 (2.9) | 0.00 |
| P007_QQQ | 46 | +0.25% | -4.53% | +4.78% | 4% | 2% | 2 (2.9) | 0.00 |
| P015_SPY | 46 | -5.72% | -4.53% | -1.19% | 100% | 112% | 5 (2.6) | 1.00 |
| P015_QQQ | 46 | -9.41% | -4.53% | -4.88% | 100% | 70% | 5 (3.4) | 0.89 |
| P016_SPY | 46 | -4.34% | -4.53% | +0.19% | 100% | 74% | 2 (0.3) | 0.92 |
| P016_QQQ | 46 | -8.73% | -4.53% | -4.20% | 100% | 74% | 2 (0.3) | 1.38 |
| P025_miscela | 46 | -4.56% | -4.53% | -0.03% | 100% | 56% | 18 (12.4) | 0.70 |

### Il confronto con il passato (tutte le finestre di N sedute delle serie salvate 2016-2024, N le sedute nuove)

| Serie | Finestre di N sedute (N; primo giorno della prima → dell'ultima) | Percentile del guadagno | **1.** Differenza (percentile; soglia: il 5° percentile) | **2.** Beta senza il primo giorno (intervallo del passato, 5°–95°) | Da guardare |
|---|---|---|---|---|---|
| P007_SPY | 2218 (46; 2016-01-05 → 2024-10-25) | 53.1 | +4.73% (percentile 88.3; soglia -10.50%) | 0.00 (-0.01 – 0.06) | no |
| P007_QQQ | 2218 (46; 2016-01-05 → 2024-10-25) | 47.3 | +4.78% (percentile 88.2; soglia -10.20%) | 0.00 (-0.03 – 0.09) | no |
| P015_SPY | 2195 (46; 2016-02-08 → 2024-10-25) | 9.9 | -1.19% (percentile 25.6; soglia -3.44%) | 1.00 (0.56 – 1.45) | no |
| P015_QQQ | 2195 (46; 2016-02-08 → 2024-10-25) | 4.0 | -4.88% (percentile 7.2; soglia -5.49%) | 0.89 (0.56 – 1.86) | no |
| P016_SPY | 2009 (46; 2016-11-01 → 2024-10-25) | 10.6 | +0.19% (percentile 89.2; soglia -4.49%) | 0.92 (0.47 – 0.98) | no |
| P016_QQQ | 2009 (46; 2016-11-01 → 2024-10-25) | 6.3 | -4.20% (percentile 11.1; soglia -5.60%) | 1.38 (0.53 – 1.47) | no |
| P025_miscela | 2009 (46; 2016-11-01 → 2024-10-25) | 7.2 | -0.03% (percentile 67.0; soglia -5.03%) | 0.70 (0.36 – 0.95) | no |

Serie da guardare: nessuna.

* **Il caso, scritto prima**: una serie che si comporta come il passato viene segnalata per caso circa una volta su sette; su sette serie se ne aspetta circa una. Una sola è attesa; sono un segnale due serie segnalate (0 oggi), oppure una segnalazione che si ripete nelle rifatte dei lunedì dopo (segnalate anche nella rifatta del 2026-12-06 12:07: nessuna).
* Da leggere accanto, senza contare per la segnalazione: SPY -4.53% (percentile 10.5 fra le finestre di 46 sedute del 2016-2024); QQQ -11.54% (percentile 4.6 fra le finestre di 46 sedute del 2016-2024).

### 2. Il demo contro le sue regole

#### archivio fino al 4 dicembre 2026 (`avanti/archivio/2026-12-04/miscela_diario.csv`)

Sere «sera» confrontate: 18; sere mancanti (sedute senza riga «sera»): 0; altre righe del diario (non confrontate): nessuna.

| Sera | Banca centrale (demo / regola) | Calma SPY (demo / regola) | Calma QQQ (demo / regola) | Ampiezza (demo / regola; titoli validi su membri) | Decisioni (demo / regola) | Esito |
|---|---|---|---|---|---|---|
| 2026-11-11 | 0 / 0 | 0.7239 / 0.7239 | 0.4474 / 0.4474 | 0.98 (66.5%) / 0.98 (67.0%); 500 su 503 | calma e ampiezza / nessuna | partenza del demo (sezione a parte): oltre la tolleranza decisione (calma), decisione (ampiezza) |
| 2026-11-12 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-12 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | (stesso giorno) | uguale |
| 2026-11-13 | 0 / 0 | 0.7239 / 0.7332 | 0.4474 / 0.4518 | 0.98 / — | calma / calma | uguale |
| 2026-11-16 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-17 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-18 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-19 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-20 | 0 / 0 | 0.7239 / 0.6250 | 0.4474 / 0.4116 | 0.98 / — | calma / calma | uguale |
| 2026-11-23 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-24 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-25 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-27 | 0 / 0 | 0.5065 / 0.5065 | 0.3342 / 0.3342 | 0.98 / — | calma / calma | uguale |
| 2026-11-30 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 (60.6%) / 0.98 (60.6%); 500 su 503 | ampiezza / ampiezza | uguale |
| 2026-12-01 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-12-02 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-12-03 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-12-04 | 0 / 0 | 0.5065 / 0.5152 | 0.3342 / 0.3352 | 0.98 / — | calma / calma | uguale |

**La partenza del demo (deviazione scritta)**: la prima sera del diario, il 2026-11-11. Alla partenza il demo decide subito la calma e l'ampiezza (`MISCELA.md`, «La partenza»): questa sera sta fuori dalle differenze oltre la tolleranza e dal conto degli errori possibili. I confronti, da leggere:

* banca centrale: uguale (demo 0, ricerca 0).
* calma SPY: uguale (partenza: demo 0.7239, ricerca 0.7239).
* calma QQQ: uguale (partenza: demo 0.4474, ricerca 0.4474).
* ampiezza: uguale (demo 0.98 (66.5%), ricerca 0.98 (67.0%); 500 titoli validi su 503 membri).
* decisione (calma): oltre (demo sì, regola no).
* decisione (ampiezza): oltre (demo sì, regola no).

**Differenze oltre la tolleranza: 0**.

Ogni differenza oltre la tolleranza è un errore possibile del demo: la correzione passa dal revisore del percorso degli ordini e dall'ok del proprietario, come ogni cambio al demo.

Da leggere accanto: il valore della miscela nel diario contro la miscela a tavolino (senza leva, con i costi).

| Sera | Demo, il giorno | A tavolino, gli stessi giorni | Demo dalla prima sera | A tavolino dalla prima sera |
|---|---|---|---|---|
| 2026-11-12 | +0.00% | -0.18% (1 g) | +0.00% | -0.18% |
| 2026-11-13 | -0.74% | -0.41% (1 g) | -0.74% | -0.59% |
| 2026-11-16 | -0.84% | -1.22% (1 g) | -1.57% | -1.80% |
| 2026-11-17 | +0.03% | -0.48% (1 g) | -1.55% | -2.27% |
| 2026-11-18 | -0.16% | +0.01% (1 g) | -1.70% | -2.27% |
| 2026-11-19 | -1.43% | -1.12% (1 g) | -3.10% | -3.36% |
| 2026-11-20 | -1.61% | -2.46% (1 g) | -4.66% | -5.73% |
| 2026-11-23 | +2.14% | +3.08% (1 g) | -2.62% | -2.83% |
| 2026-11-24 | -0.80% | -0.62% (1 g) | -3.40% | -3.43% |
| 2026-11-25 | +0.13% | -0.24% (1 g) | -3.27% | -3.66% |
| 2026-11-27 | +0.92% | +1.09% (1 g) | -2.38% | -2.61% |
| 2026-11-30 | +0.50% | +0.42% (1 g) | -1.89% | -2.20% |
| 2026-12-01 | +0.47% | +0.60% (1 g) | -1.43% | -1.61% |
| 2026-12-02 | -0.31% | -0.13% (1 g) | -1.73% | -1.74% |
| 2026-12-03 | +0.34% | +0.20% (1 g) | -1.41% | -1.54% |
| 2026-12-04 | -1.18% | -0.95% (1 g) | -2.57% | -2.47% |

I prezzi a cui il demo ha comprato e venduto: non disponibili (il diario non li scrive; il conto demo vecchio non si legge più).

#### diario nuovo dopo la ripartenza (`avanti/miscela_diario.csv`)

Sere «sera» confrontate: 1; sere mancanti (sedute senza riga «sera»): 0; altre righe del diario (non confrontate): nessuna.

| Sera | Banca centrale (demo / regola) | Calma SPY (demo / regola) | Calma QQQ (demo / regola) | Ampiezza (demo / regola; titoli validi su membri) | Decisioni (demo / regola) | Esito |
|---|---|---|---|---|---|---|
| 2026-12-04 | 0 / 0 | 0.5152 / 0.5152 | 0.3352 / 0.3352 | 0.98 (62.6%) / 0.98 (62.2%); 498 su 503 | calma e ampiezza / calma | partenza del demo (sezione a parte): oltre la tolleranza decisione (ampiezza) |

**La partenza del demo (deviazione scritta)**: la prima sera del diario, il 2026-12-04. Alla partenza il demo decide subito la calma e l'ampiezza (`MISCELA.md`, «La partenza»): questa sera sta fuori dalle differenze oltre la tolleranza e dal conto degli errori possibili. I confronti, da leggere:

* banca centrale: uguale (demo 0, ricerca 0).
* calma SPY: uguale (partenza: demo 0.5152, ricerca 0.5152).
* calma QQQ: uguale (partenza: demo 0.3352, ricerca 0.3352).
* ampiezza: uguale (demo 0.98 (62.6%), ricerca 0.98 (62.2%); 498 titoli validi su 503 membri).
* decisione (ampiezza): oltre (demo sì, regola no).

**Differenze oltre la tolleranza: 0**.

Ogni differenza oltre la tolleranza è un errore possibile del demo: la correzione passa dal revisore del percorso degli ordini e dall'ok del proprietario, come ogni cambio al demo.

I prezzi a cui il demo ha comprato e venduto: non disponibili (il diario non li scrive; il conto demo vecchio non si legge più).

### Le scelte dove le regole lasciano spazio (scritte prima di vedere il risultato)

* **Il confronto della calma con il demo** (la scelta che pesa di più). Nel diario la calma è la quota *tenuta* dal demo, che cambia solo se la quota nuova si sposta di più del 10% del conto (|nuova − tenuta| × 0,98 > 0,10, `avanti/miscela.py`); quando non la cambia, il diario non scrive la quota calcolata. Si confronta quindi **sera per sera, partendo dalla quota tenuta dal demo la sera prima** («le regole della ricerca sugli stessi giorni»: una quota sbagliata si vede in un giorno solo): le sere in cui il demo cambia la quota, la quota del demo contro quella della ricerca dello stesso giorno, entro 0,02 (e il cambio deve superare la soglia); le sere di decisione in cui il demo non la cambia, va bene se una quota entro 0,02 da quella della ricerca resta dentro la soglia (|ricerca − tenuta| − 0,02 ≤ 0,10 / 0,98); le altre sere la quota non deve cambiare. Non si confronta con il percorso a tavolino dal 1° ottobre: il demo è partito l'11 novembre con le sue quote (deviazione scritta in `MISCELA.md`), e le differenze sarebbero tutte della partenza, non del codice.
* **L'arrotondamento della calma** (dopo la revisione): il demo salva la quota con 4 decimali, quindi nei controlli della soglia sulla quota del diario si dà il margine di mezzo decimo di millesimo: un cambio è «sotto la soglia» solo se (|tenuta − prima| + 0,00005) × 0,98 ≤ 0,10, e nelle sere senza cambio il margine si toglie anche dalla distanza dalla soglia.
* **La prima sera di ogni diario** (dopo la revisione) è la partenza del demo: alla prima sera il demo decide subito la calma e l'ampiezza (`MISCELA.md`, «La partenza»; deviazione scritta). Va in una sezione sua, con i confronti delle quote e il loro esito, ma **fuori dalle differenze oltre la tolleranza e fuori dal conto degli errori possibili**; a schermo si dice se una quota di quella sera è oltre la tolleranza.
* **Le sere di decisione.** Del demo: una sera con «calma {…}» nelle note ha ricalcolato la calma, una con «ampiezza …%» l'ampiezza. Della ricerca: l'ultimo giorno di borsa della settimana (la seduta dopo è in un'altra settimana) e del mese. Con più righe «sera» nello stesso giorno (una sera rifatta a mano) le decisioni si contano una volta per giorno; le quote su ogni riga. La sera di decisione della ricerca senza la nota del demo si confronta anche nelle quote, come una sera di decisione.
* **Le sere mancanti** (dopo la revisione): il confronto va su tutte le sedute del calendario di Alpaca fra la prima e l'ultima sera del diario. Una seduta senza riga «sera» si scrive «sera mancante»; se era una sera di decisione della ricerca conta come differenza, salvo che la prima sera dopo nel diario riprenda quella decisione con la nota «calma decisa in ritardo» (o «ampiezza decisa in ritardo»). La sera che riprende in ritardo resta una differenza sulle sere di decisione, con la sua causa.
* **Le cause** (dopo la revisione): si scrive una causa solo se spiega davvero la differenza: la decisione in ritardo (nota del diario), l'ingresso della banca centrale saltato (riga «SALTATA»), l'ampiezza della ricerca a meno di 2 punti dal 50%, l'elenco dei membri del demo letto dopo quella sera (con quanti titoli sono entrati e usciti all'ultima lettura). Altrimenti «causa non trovata dal programma».
* **La banca centrale nel confronto**: la sera della vigilia di un comunicato la regola è dentro (si compra alle 14:00 e si tiene la notte), le altre sere fuori. **L'ampiezza nel confronto**: la quota del demo deve essere uguale a quella della ricerca (0,98 dal 50% in su, 0,49 sotto) anche quando l'ampiezza è a meno di 2 punti dal 50% (la causa lo dice); la quota dei membri sopra la media si confronta dove il diario la scrive, con il numero del diario (arrotondato a un decimale), entro 2 punti. «Entro» vuol dire ≤.
* **I titoli che contano nell'ampiezza** (dopo la revisione): per ogni sera si scrive quanti membri hanno 200 chiusure valide su quanti membri ha l'elenco; sotto il 90% (il controllo dei dati del demo) la sera è «non confrontabile». Nei giorni di decisione a tavolino sotto il 90% si scrive un avviso e si va avanti (la regola della prova 16 non ha quel controllo).
* **I diari**: sempre l'archivio fino al 4 dicembre; dopo la ripartenza anche il diario nuovo (`avanti/miscela_diario.csv`) quando ha righe «sera», con le stesse tolleranze (la sua prima sera è la partenza del demo nuovo). Le regole dicono «invece dell'archivio»: l'archivio non cambia e rifarlo non costa niente, quindi resta (un controllo in più, non in meno).
* **L'elenco dei membri**: quello della ricerca (`p011.membri_dell_indice`) copre un giorno se il file della composizione ha una data uguale o successiva; altrimenti l'elenco del demo di oggi (`avanti/sp500_membri.csv`, con la sua data di lettura), che per i giorni prima della lettura può avere qualche titolo entrato dopo (pochi su 503). I titoli senza prezzi su Alpaca, o senza 200 chiusure, non contano (come `ampiezza.serie_ampiezza`); si scrive quanti sono.
* **L'ultima seduta chiusa**: la più recente del calendario di Alpaca finita, dopo borsa compreso (le 20:00 di New York), almeno 16 minuti prima del calcolo (il limite del piano gratuito di Alpaca sui dati recenti): la barra del giorno non cambia più. Se le barre al giorno di SPY o QQQ, o quelle al minuto della seduta usate dalla prova 7, non arrivano a quella seduta, il calcolo si ferma (dopo la revisione).
* **La partenza.** La calma: la quota decisa l'ultimo giorno di borsa della settimana prima del 1° ottobre, con le 21 sedute fino a quel giorno; le azioni si contano con la chiusura dell'ultimo giorno di borsa prima del 1° ottobre e il capitale di 100'000 (quota × 98% del conto, come `strategia_calma`) e si comprano all'apertura del 1° ottobre con i costi. L'ampiezza: la decisione dell'ultimo giorno di borsa di settembre, la stessa che la regola prende quella sera. Gli ordini della partenza contano fra gli ordini.
* **Il primo giorno**: le parti entrano all'apertura del 1° ottobre, quindi il loro rendimento del 1° ottobre va dall'apertura (con i costi) alla chiusura; quello dello SPY e del QQQ da chiusura a chiusura, come lo SPY delle prove. Guadagno e differenza contano dal 1° ottobre; **il beta dei giorni nuovi si calcola dal giorno di borsa dopo** (il giorno d'ingresso resta fuori, dopo la revisione), e allo stesso modo il beta di ogni finestra del passato lascia fuori il suo primo giorno (finestre di N sedute, beta sulle ultime N − 1).
* **La banca centrale a tavolino**: contano i comunicati dopo il 1° ottobre fino all'ultima seduta chiusa; un comunicato dopo l'ultima seduta non entra, anche se la vigilia è dentro («solo se il calcolo arriva fin lì»). Un giorno con meno del 95% dei minuti salta l'evento, come la prova 7.
* **Giorni investiti ed esposizione**: un giorno è investito se la parte ha azioni alla chiusura del giorno prima o in un momento del giorno (per la prova 7, a una barra al minuto); l'esposizione è il valore delle azioni diviso il valore della parte alla chiusura, in media sui giorni. Per la miscela: la media delle esposizioni delle sei parti; un giorno è investito se almeno una parte lo è; gli ordini sono la somma delle sei.
* **Il percentile**: la quota delle finestre del passato con un valore più basso (metà per i pari), in percento. Il 5° percentile della differenza e l'intervallo del beta dal 5° al 95° sono quantili delle finestre del passato con l'interpolazione lineare (`numpy.quantile`); «sotto» e «fuori» sono stretti; nei risultati accanto al percentile ci sono il valore della serie e quello della soglia. Il beta è cov(serie, SPY) / var(SPY) sui rendimenti di ogni giorno; con la varianza dello SPY fino a 1e-12 (lo SPY fermo, anche con gli errori di arrotondamento) non c'è beta: la finestra non conta, e sui giorni nuovi è solo un **avviso** che non rende la serie «da guardare» (valgono solo le due condizioni delle regole).
* **Le finestre del passato**: sui giorni che hanno sia la serie salvata sia il rendimento dello SPY del passato (`p001.comprare_e_tenere`, l'archivio della ricerca 2016-2024 con i dividendi aggiunti a mano): un giorno senza il rendimento dello SPY (il primo dell'archivio) resta fuori; il primo e l'ultimo giorno di partenza sono nella tabella. N è il numero delle sedute nuove di ciascuna serie (le stesse per tutte, se nessun giorno manca). Lo SPY e il QQQ «da leggere»: tutte le finestre di N sedute del loro 2016-2024.
* **Gli ordini del passato per N sedute**: gli ordini dei risultati committati (prova 7: due per evento, 71 eventi per titolo; prove 15 e 16: «Ordini eseguiti») diviso i giorni della serie salvata, per N. La miscela: la somma delle sei.
* **La miscela sui giorni nuovi**: la media di ogni giorno delle sei serie con i costi (come `p025.py`), sui giorni che le hanno tutte e sei; senza leva, contanti a zero come nelle prove 7, 15 e 16.
* **I dividendi** (dopo la revisione): le prove e il simulatore li contano il giorno di stacco. Se nella finestra un dividendo di SPY o QQQ ha la data di stacco ma non è pagato entro il giorno del calcolo (data di pagamento di Alpaca, `alpaca.dividendi_pagati`), o la data di pagamento manca, si scrive un avviso; non cambia il calcolo.
* **Il valore del demo contro la miscela a tavolino** (da leggere): dal valore della prima sera del diario (l'ultima riga di ogni giorno); i giorni a tavolino fra due sere del diario si compongono. Per il diario nuovo anche 1,5 volte la miscela (la leva moltiplica e basta, misura 85). **I prezzi a cui il demo ha comprato e venduto** non ci sono: il diario non li scrive e il conto demo vecchio non si legge più (`avanti/archivio/2026-12-04/LEGGIMI.md`).

## Rifatta del 2026-12-06 12:07 UTC: dal 2026-10-01 al 2026-12-04 (46 sedute)

Calcolato da `python -m stock.prove.m075` con le regole di `M075_giorni_nuovi.md` (committate prima). È una misura: nessun esame, nessuna serie salvata, nessuna decisione. Prezzi: Alpaca (feed sip, prezzi non rettificati, rettificati da noi), nei tipi d'archivio `1Day_raw_nuovi`, `azioni_nuovi`, `1Min_raw_nuovi` (fuori dal repository). Nessun rendimento di una strategia prima del 2026-10-01: i prezzi di prima servono solo per gli indicatori. Con così poche sedute si vedono solo le differenze grosse (lo Sharpe di 45 giorni ha un errore di circa 2,4): non si conferma né si boccia un vantaggio.

### 1. Le sei parti e la miscela sui giorni nuovi

* **La partenza** (ordini la sera del 2026-09-30, eseguiti all'apertura del 2026-10-01): calma decisa il 2026-09-25 (quota SPY 1.4883, QQQ 0.9920); ampiezza decisa il 2026-09-30 (42.4% dei membri sopra la media → quota 0.49); banca centrale fuori.
* **La banca centrale**: comunicati nella finestra 2026-10-28; saltati SPY nessuno, QQQ nessuno; giorni con minuti mancanti SPY nessuno, QQQ nessuno; giorni senza barre al minuto nessuno.
* **I dividendi di Alpaca** nella finestra (da leggere: l'elenco di Alpaca non è completo, `METODO.md` sezione 3): SPY 0, QQQ 0.
* **I titoli che contano nell'ampiezza a tavolino** (con 200 chiusure valide, sui membri dell'elenco): 2026-09-30 500 su 503; 2026-10-30 500 su 503; 2026-11-30 500 su 503.
* **L'elenco dei membri** per l'ampiezza: 2026-09-30 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27); 2026-10-30 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27); 2026-11-11 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27); 2026-11-30 demo (`avanti/sp500_membri.csv`, letto il 2026-11-27). Titoli: 503; senza prezzi utilizzabili 0; download falliti 0.
* Giorni della miscela senza tutte e sei le parti: nessuno. Ordini rifiutati dal simulatore: 0.

| Serie | Sedute | Guadagno con i costi | SPY stessi giorni | Differenza | Giorni investiti | Esposizione media | Ordini (passato per le stesse sedute) | Beta (dal 2026-10-02) |
|---|---|---|---|---|---|---|---|---|
| P007_SPY | 46 | +0.20% | -4.53% | +4.73% | 4% | 2% | 2 (2.9) | 0.00 |
| P007_QQQ | 46 | +0.25% | -4.53% | +4.78% | 4% | 2% | 2 (2.9) | 0.00 |
| P015_SPY | 46 | -5.72% | -4.53% | -1.19% | 100% | 112% | 5 (2.6) | 1.00 |
| P015_QQQ | 46 | -9.41% | -4.53% | -4.88% | 100% | 70% | 5 (3.4) | 0.89 |
| P016_SPY | 46 | -4.34% | -4.53% | +0.19% | 100% | 74% | 2 (0.3) | 0.92 |
| P016_QQQ | 46 | -8.73% | -4.53% | -4.20% | 100% | 74% | 2 (0.3) | 1.38 |
| P025_miscela | 46 | -4.56% | -4.53% | -0.03% | 100% | 56% | 18 (12.4) | 0.70 |

### Il confronto con il passato (tutte le finestre di N sedute delle serie salvate 2016-2024, N le sedute nuove)

| Serie | Finestre di N sedute (N; primo giorno della prima → dell'ultima) | Percentile del guadagno | **1.** Differenza (percentile; soglia: il 5° percentile) | **2.** Beta senza il primo giorno (intervallo del passato, 5°–95°) | Da guardare |
|---|---|---|---|---|---|
| P007_SPY | 2218 (46; 2016-01-05 → 2024-10-25) | 53.1 | +4.73% (percentile 88.3; soglia -10.50%) | 0.00 (-0.01 – 0.06) | no |
| P007_QQQ | 2218 (46; 2016-01-05 → 2024-10-25) | 47.3 | +4.78% (percentile 88.2; soglia -10.20%) | 0.00 (-0.03 – 0.09) | no |
| P015_SPY | 2195 (46; 2016-02-08 → 2024-10-25) | 9.9 | -1.19% (percentile 25.6; soglia -3.44%) | 1.00 (0.56 – 1.45) | no |
| P015_QQQ | 2195 (46; 2016-02-08 → 2024-10-25) | 4.0 | -4.88% (percentile 7.2; soglia -5.49%) | 0.89 (0.56 – 1.86) | no |
| P016_SPY | 2009 (46; 2016-11-01 → 2024-10-25) | 10.6 | +0.19% (percentile 89.2; soglia -4.49%) | 0.92 (0.47 – 0.98) | no |
| P016_QQQ | 2009 (46; 2016-11-01 → 2024-10-25) | 6.3 | -4.20% (percentile 11.1; soglia -5.60%) | 1.38 (0.53 – 1.47) | no |
| P025_miscela | 2009 (46; 2016-11-01 → 2024-10-25) | 7.2 | -0.03% (percentile 67.0; soglia -5.03%) | 0.70 (0.36 – 0.95) | no |

Serie da guardare: nessuna.

* **Il caso, scritto prima**: una serie che si comporta come il passato viene segnalata per caso circa una volta su sette; su sette serie se ne aspetta circa una. Una sola è attesa; sono un segnale due serie segnalate (0 oggi), oppure una segnalazione che si ripete nelle rifatte dei lunedì dopo.
* Da leggere accanto, senza contare per la segnalazione: SPY -4.53% (percentile 10.5 fra le finestre di 46 sedute del 2016-2024); QQQ -11.54% (percentile 4.6 fra le finestre di 46 sedute del 2016-2024).

### 2. Il demo contro le sue regole

#### archivio fino al 4 dicembre 2026 (`avanti/archivio/2026-12-04/miscela_diario.csv`)

Sere «sera» confrontate: 18; sere mancanti (sedute senza riga «sera»): 0; altre righe del diario (non confrontate): nessuna.

| Sera | Banca centrale (demo / regola) | Calma SPY (demo / regola) | Calma QQQ (demo / regola) | Ampiezza (demo / regola; titoli validi su membri) | Decisioni (demo / regola) | Esito |
|---|---|---|---|---|---|---|
| 2026-11-11 | 0 / 0 | 0.7239 / 0.7239 | 0.4474 / 0.4474 | 0.98 (66.5%) / 0.98 (67.0%); 500 su 503 | calma e ampiezza / nessuna | partenza del demo (sezione a parte): oltre la tolleranza decisione (calma), decisione (ampiezza) |
| 2026-11-12 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-12 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | (stesso giorno) | uguale |
| 2026-11-13 | 0 / 0 | 0.7239 / 0.7332 | 0.4474 / 0.4518 | 0.98 / — | calma / calma | uguale |
| 2026-11-16 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-17 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-18 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-19 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-20 | 0 / 0 | 0.7239 / 0.6250 | 0.4474 / 0.4116 | 0.98 / — | calma / calma | uguale |
| 2026-11-23 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-24 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-25 | 0 / 0 | 0.7239 / — | 0.4474 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-11-27 | 0 / 0 | 0.5065 / 0.5065 | 0.3342 / 0.3342 | 0.98 / — | calma / calma | uguale |
| 2026-11-30 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 (60.6%) / 0.98 (60.6%); 500 su 503 | ampiezza / ampiezza | uguale |
| 2026-12-01 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-12-02 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-12-03 | 0 / 0 | 0.5065 / — | 0.3342 / — | 0.98 / — | nessuna / nessuna | uguale |
| 2026-12-04 | 0 / 0 | 0.5065 / 0.5152 | 0.3342 / 0.3352 | 0.98 / — | calma / calma | uguale |

**La partenza del demo (deviazione scritta)**: la prima sera del diario, il 2026-11-11. Alla partenza il demo decide subito la calma e l'ampiezza (`MISCELA.md`, «La partenza»): questa sera sta fuori dalle differenze oltre la tolleranza e dal conto degli errori possibili. I confronti, da leggere:

* banca centrale: uguale (demo 0, ricerca 0).
* calma SPY: uguale (partenza: demo 0.7239, ricerca 0.7239).
* calma QQQ: uguale (partenza: demo 0.4474, ricerca 0.4474).
* ampiezza: uguale (demo 0.98 (66.5%), ricerca 0.98 (67.0%); 500 titoli validi su 503 membri).
* decisione (calma): oltre (demo sì, regola no).
* decisione (ampiezza): oltre (demo sì, regola no).

**Differenze oltre la tolleranza: 0**.

Ogni differenza oltre la tolleranza è un errore possibile del demo: la correzione passa dal revisore del percorso degli ordini e dall'ok del proprietario, come ogni cambio al demo.

Da leggere accanto: il valore della miscela nel diario contro la miscela a tavolino (senza leva, con i costi).

| Sera | Demo, il giorno | A tavolino, gli stessi giorni | Demo dalla prima sera | A tavolino dalla prima sera |
|---|---|---|---|---|
| 2026-11-12 | +0.00% | -0.18% (1 g) | +0.00% | -0.18% |
| 2026-11-13 | -0.74% | -0.41% (1 g) | -0.74% | -0.59% |
| 2026-11-16 | -0.84% | -1.22% (1 g) | -1.57% | -1.80% |
| 2026-11-17 | +0.03% | -0.48% (1 g) | -1.55% | -2.27% |
| 2026-11-18 | -0.16% | +0.01% (1 g) | -1.70% | -2.27% |
| 2026-11-19 | -1.43% | -1.12% (1 g) | -3.10% | -3.36% |
| 2026-11-20 | -1.61% | -2.46% (1 g) | -4.66% | -5.73% |
| 2026-11-23 | +2.14% | +3.08% (1 g) | -2.62% | -2.83% |
| 2026-11-24 | -0.80% | -0.62% (1 g) | -3.40% | -3.43% |
| 2026-11-25 | +0.13% | -0.24% (1 g) | -3.27% | -3.66% |
| 2026-11-27 | +0.92% | +1.09% (1 g) | -2.38% | -2.61% |
| 2026-11-30 | +0.50% | +0.42% (1 g) | -1.89% | -2.20% |
| 2026-12-01 | +0.47% | +0.60% (1 g) | -1.43% | -1.61% |
| 2026-12-02 | -0.31% | -0.13% (1 g) | -1.73% | -1.74% |
| 2026-12-03 | +0.34% | +0.20% (1 g) | -1.41% | -1.54% |
| 2026-12-04 | -1.18% | -0.95% (1 g) | -2.57% | -2.47% |

I prezzi a cui il demo ha comprato e venduto: non disponibili (il diario non li scrive; il conto demo vecchio non si legge più).

### Le scelte dove le regole lasciano spazio (scritte prima di vedere il risultato)

* **Il confronto della calma con il demo** (la scelta che pesa di più). Nel diario la calma è la quota *tenuta* dal demo, che cambia solo se la quota nuova si sposta di più del 10% del conto (|nuova − tenuta| × 0,98 > 0,10, `avanti/miscela.py`); quando non la cambia, il diario non scrive la quota calcolata. Si confronta quindi **sera per sera, partendo dalla quota tenuta dal demo la sera prima** («le regole della ricerca sugli stessi giorni»: una quota sbagliata si vede in un giorno solo): le sere in cui il demo cambia la quota, la quota del demo contro quella della ricerca dello stesso giorno, entro 0,02 (e il cambio deve superare la soglia); le sere di decisione in cui il demo non la cambia, va bene se una quota entro 0,02 da quella della ricerca resta dentro la soglia (|ricerca − tenuta| − 0,02 ≤ 0,10 / 0,98); le altre sere la quota non deve cambiare. Non si confronta con il percorso a tavolino dal 1° ottobre: il demo è partito l'11 novembre con le sue quote (deviazione scritta in `MISCELA.md`), e le differenze sarebbero tutte della partenza, non del codice.
* **L'arrotondamento della calma** (dopo la revisione): il demo salva la quota con 4 decimali, quindi nei controlli della soglia sulla quota del diario si dà il margine di mezzo decimo di millesimo: un cambio è «sotto la soglia» solo se (|tenuta − prima| + 0,00005) × 0,98 ≤ 0,10, e nelle sere senza cambio il margine si toglie anche dalla distanza dalla soglia.
* **La prima sera di ogni diario** (dopo la revisione) è la partenza del demo: alla prima sera il demo decide subito la calma e l'ampiezza (`MISCELA.md`, «La partenza»; deviazione scritta). Va in una sezione sua, con i confronti delle quote e il loro esito, ma **fuori dalle differenze oltre la tolleranza e fuori dal conto degli errori possibili**; a schermo si dice se una quota di quella sera è oltre la tolleranza.
* **Le sere di decisione.** Del demo: una sera con «calma {…}» nelle note ha ricalcolato la calma, una con «ampiezza …%» l'ampiezza. Della ricerca: l'ultimo giorno di borsa della settimana (la seduta dopo è in un'altra settimana) e del mese. Con più righe «sera» nello stesso giorno (una sera rifatta a mano) le decisioni si contano una volta per giorno; le quote su ogni riga. La sera di decisione della ricerca senza la nota del demo si confronta anche nelle quote, come una sera di decisione.
* **Le sere mancanti** (dopo la revisione): il confronto va su tutte le sedute del calendario di Alpaca fra la prima e l'ultima sera del diario. Una seduta senza riga «sera» si scrive «sera mancante»; se era una sera di decisione della ricerca conta come differenza, salvo che la prima sera dopo nel diario riprenda quella decisione con la nota «calma decisa in ritardo» (o «ampiezza decisa in ritardo»). La sera che riprende in ritardo resta una differenza sulle sere di decisione, con la sua causa.
* **Le cause** (dopo la revisione): si scrive una causa solo se spiega davvero la differenza: la decisione in ritardo (nota del diario), l'ingresso della banca centrale saltato (riga «SALTATA»), l'ampiezza della ricerca a meno di 2 punti dal 50%, l'elenco dei membri del demo letto dopo quella sera (con quanti titoli sono entrati e usciti all'ultima lettura). Altrimenti «causa non trovata dal programma».
* **La banca centrale nel confronto**: la sera della vigilia di un comunicato la regola è dentro (si compra alle 14:00 e si tiene la notte), le altre sere fuori. **L'ampiezza nel confronto**: la quota del demo deve essere uguale a quella della ricerca (0,98 dal 50% in su, 0,49 sotto) anche quando l'ampiezza è a meno di 2 punti dal 50% (la causa lo dice); la quota dei membri sopra la media si confronta dove il diario la scrive, con il numero del diario (arrotondato a un decimale), entro 2 punti. «Entro» vuol dire ≤.
* **I titoli che contano nell'ampiezza** (dopo la revisione): per ogni sera si scrive quanti membri hanno 200 chiusure valide su quanti membri ha l'elenco; sotto il 90% (il controllo dei dati del demo) la sera è «non confrontabile». Nei giorni di decisione a tavolino sotto il 90% si scrive un avviso e si va avanti (la regola della prova 16 non ha quel controllo).
* **I diari**: sempre l'archivio fino al 4 dicembre; dopo la ripartenza anche il diario nuovo (`avanti/miscela_diario.csv`) quando ha righe «sera», con le stesse tolleranze (la sua prima sera è la partenza del demo nuovo). Le regole dicono «invece dell'archivio»: l'archivio non cambia e rifarlo non costa niente, quindi resta (un controllo in più, non in meno).
* **L'elenco dei membri**: quello della ricerca (`p011.membri_dell_indice`) copre un giorno se il file della composizione ha una data uguale o successiva; altrimenti l'elenco del demo di oggi (`avanti/sp500_membri.csv`, con la sua data di lettura), che per i giorni prima della lettura può avere qualche titolo entrato dopo (pochi su 503). I titoli senza prezzi su Alpaca, o senza 200 chiusure, non contano (come `ampiezza.serie_ampiezza`); si scrive quanti sono.
* **L'ultima seduta chiusa**: la più recente del calendario di Alpaca finita, dopo borsa compreso (le 20:00 di New York), almeno 16 minuti prima del calcolo (il limite del piano gratuito di Alpaca sui dati recenti): la barra del giorno non cambia più. Se le barre al giorno di SPY o QQQ, o quelle al minuto della seduta usate dalla prova 7, non arrivano a quella seduta, il calcolo si ferma (dopo la revisione).
* **La partenza.** La calma: la quota decisa l'ultimo giorno di borsa della settimana prima del 1° ottobre, con le 21 sedute fino a quel giorno; le azioni si contano con la chiusura dell'ultimo giorno di borsa prima del 1° ottobre e il capitale di 100'000 (quota × 98% del conto, come `strategia_calma`) e si comprano all'apertura del 1° ottobre con i costi. L'ampiezza: la decisione dell'ultimo giorno di borsa di settembre, la stessa che la regola prende quella sera. Gli ordini della partenza contano fra gli ordini.
* **Il primo giorno**: le parti entrano all'apertura del 1° ottobre, quindi il loro rendimento del 1° ottobre va dall'apertura (con i costi) alla chiusura; quello dello SPY e del QQQ da chiusura a chiusura, come lo SPY delle prove. Guadagno e differenza contano dal 1° ottobre; **il beta dei giorni nuovi si calcola dal giorno di borsa dopo** (il giorno d'ingresso resta fuori, dopo la revisione), e allo stesso modo il beta di ogni finestra del passato lascia fuori il suo primo giorno (finestre di N sedute, beta sulle ultime N − 1).
* **La banca centrale a tavolino**: contano i comunicati dopo il 1° ottobre fino all'ultima seduta chiusa; un comunicato dopo l'ultima seduta non entra, anche se la vigilia è dentro («solo se il calcolo arriva fin lì»). Un giorno con meno del 95% dei minuti salta l'evento, come la prova 7.
* **Giorni investiti ed esposizione**: un giorno è investito se la parte ha azioni alla chiusura del giorno prima o in un momento del giorno (per la prova 7, a una barra al minuto); l'esposizione è il valore delle azioni diviso il valore della parte alla chiusura, in media sui giorni. Per la miscela: la media delle esposizioni delle sei parti; un giorno è investito se almeno una parte lo è; gli ordini sono la somma delle sei.
* **Il percentile**: la quota delle finestre del passato con un valore più basso (metà per i pari), in percento. Il 5° percentile della differenza e l'intervallo del beta dal 5° al 95° sono quantili delle finestre del passato con l'interpolazione lineare (`numpy.quantile`); «sotto» e «fuori» sono stretti; nei risultati accanto al percentile ci sono il valore della serie e quello della soglia. Il beta è cov(serie, SPY) / var(SPY) sui rendimenti di ogni giorno; con la varianza dello SPY fino a 1e-12 (lo SPY fermo, anche con gli errori di arrotondamento) non c'è beta: la finestra non conta, e sui giorni nuovi è solo un **avviso** che non rende la serie «da guardare» (valgono solo le due condizioni delle regole).
* **Le finestre del passato**: sui giorni che hanno sia la serie salvata sia il rendimento dello SPY del passato (`p001.comprare_e_tenere`, l'archivio della ricerca 2016-2024 con i dividendi aggiunti a mano): un giorno senza il rendimento dello SPY (il primo dell'archivio) resta fuori; il primo e l'ultimo giorno di partenza sono nella tabella. N è il numero delle sedute nuove di ciascuna serie (le stesse per tutte, se nessun giorno manca). Lo SPY e il QQQ «da leggere»: tutte le finestre di N sedute del loro 2016-2024.
* **Gli ordini del passato per N sedute**: gli ordini dei risultati committati (prova 7: due per evento, 71 eventi per titolo; prove 15 e 16: «Ordini eseguiti») diviso i giorni della serie salvata, per N. La miscela: la somma delle sei.
* **La miscela sui giorni nuovi**: la media di ogni giorno delle sei serie con i costi (come `p025.py`), sui giorni che le hanno tutte e sei; senza leva, contanti a zero come nelle prove 7, 15 e 16.
* **I dividendi** (dopo la revisione): le prove e il simulatore li contano il giorno di stacco. Se nella finestra un dividendo di SPY o QQQ ha la data di stacco ma non è pagato entro il giorno del calcolo (data di pagamento di Alpaca, `alpaca.dividendi_pagati`), o la data di pagamento manca, si scrive un avviso; non cambia il calcolo.
* **Il valore del demo contro la miscela a tavolino** (da leggere): dal valore della prima sera del diario (l'ultima riga di ogni giorno); i giorni a tavolino fra due sere del diario si compongono. Per il diario nuovo anche 1,5 volte la miscela (la leva moltiplica e basta, misura 85). **I prezzi a cui il demo ha comprato e venduto** non ci sono: il diario non li scrive e il conto demo vecchio non si legge più (`avanti/archivio/2026-12-04/LEGGIMI.md`).
