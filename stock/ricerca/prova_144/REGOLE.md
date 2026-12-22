# Prova 144: gli accordi di acquisto per contanti con i simboli di allora (seguito delle 66, 70 e 77), regole scritte prima, 22 dicembre 2026

## Perché
Chi compra una società per contanti paga un prezzo fissato; il titolo resta sotto per mesi e chi non vuole aspettare vende (Mitchell e Pulvino 2001, Journal of Finance; Baker e Savasoglu 2002, Journal of Financial Economics). La 66 ha misurato +2,4% per accordo in circa 79 giorni su pochi casi; 70 e 77 si sono fermate perché le società uscite non avevano il simbolo. Ora il simbolo c'è.

## La fonte nuova dei simboli (misurata il 22 dicembre, nessun rendimento calcolato)
`www.sec.gov`, file «Fails-to-Deliver» (due al mese dal 2004, gratis): data, CUSIP, **simbolo di allora**, nome, prezzo del giorno prima. Scaricati i 240 file 2015-2024 (`scarica.py`). Lettura e conferma in `copertura.py`; l'elenco per evento è `copertura_eventi.csv` (colonna `unito`), che questa prova usa **così com'è**.
* Ordine delle fonti: simbolo dei «fails» (nome simile almeno 0,80 nei 365 giorni prima dell'evento, prezzo entro il 5% dalle barre); poi nome OpenFIGI (CUSIP della prova 48) o nome dell'archivio della 134; poi prefisso del documento (70). Fonti che si contraddicono: evento scartato. Ogni simbolo passa i controlli della 70 sui prezzi (presente in D, nessun vuoto lungo, storia, prezzo almeno 3 $, niente scambi oltre 30 giorni dopo il `25-NSE`).
* **Copertura: 1.365 eventi su 2.260 = 60,4%** (soglia 60%); per anno 51%-67%. Accordo fra le fonti: fails contro documento 99,6% (su 667), fails contro nome 98,8% (su 781). Da sole: documento 41,9%, nomi 47,3%, fails 44,3%.
* **Da dichiarare**: il margine sopra la soglia è di 9 eventi, e le regole di confronto dei nomi (abbreviazioni, sigle di Stato, coda «COM ...») sono state ritoccate guardando la sola copertura. Il 40% mancante non è a caso (fondi immobiliari non quotati, banche fuori borsa, compratori che depositano il modulo): il risultato vale per gli eventi coperti.

## Primo passo (prima di ogni guadagno)
1. Rilanciare `copertura.py`: stessi numeri, se no fermarsi.
2. Controllo a mano di 50 eventi coperti a caso (seme 144): simbolo giusto in almeno 48; se no fermarsi.
3. Barre Alpaca rettificate («all») per i simboli nuovi; confronto con le grezze come nella 70.

## Regole
Evento, prezzo inchiodato, ingresso all'apertura di D+6, uscita, scarti e frazionamenti: **identici a `prova_070/REGOLE.md`** (eventi 2016-2023). Peso di ogni accordo aperto = min(tetto, quota della gamba / numero di accordi). Commissione 0,05% e scarto 0,02% per lato; l'uscita per cancellazione è un incasso senza costo.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | SSO 50% + accordi 50% (tetto 5% del conto per accordo), ribilancio mensile della parte SSO; la parte accordi libera sta in contanti |
| V2 | solo accordi fino al 100% (tetto 10%), il resto in contanti |
| V3 | SPY 100% + accordi fino al 100% a debito (6,75%) |
| V4 | SSO 40% + SPY 20% + accordi 40% (tetto 5%) |
| V5 | come V1, ma i contanti liberi della parte accordi vanno in SPY |
| V6 | controllo: come V1 senza il filtro del prezzo inchiodato |

Versione **fissata ora** per il periodo chiuso: **V1**. Controllo accanto (informazione): V1 con la parte accordi in contanti; V1 sui soli eventi con simbolo dei «fails».

## Periodo, esame, costi, consegne (come le prove 134-143)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
