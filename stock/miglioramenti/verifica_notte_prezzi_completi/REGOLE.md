# Verifica (voce 6 del piano): la notte con il modello (176, versione V2) con le società che mancavano dal file dei prezzi

Regole scritte il 31 dicembre 2026, prima di ogni rendimento. **È una verifica, non una variante**: non passa e non boccia niente, non cambia la
strategia nel paper, non apre il 2025-2026. Solo dati fino al 31/12/2024. Quello che si impara qui non va negli incarichi di chi cerca strategie nuove.

## La domanda
Di quanto cambia il risultato 2018-2024 della 176 V2 se, con le stesse regole e gli stessi modelli, entrano anche le società scaricate da
`../../ricerca/prova_272/completa.py` (31 simboli, `dati/p272/giorni_mancanti.parquet`)?

## 1. Conteggio già fatto (nessun rendimento; `conta.py`, `conta_entrati.py`, `conteggio.csv`, `giorni_idonei.csv`)
La 176 non usa solo `p176d_barre.parquet`: legge anche i file giornalieri di `dati/p167/`. Per questo molte delle 31 c'erano già.

| Voce | Numero |
|---|---|
| Società (simboli) che mancano dalla tavola del conto in almeno un giorno idoneo | **24 su 31** |
| Giorni-società mancanti | **1.814** su 23.751 idonei (in media 1 titolo al giorno, su circa 1.435) |
| Mesi-società toccati / mesi di calendario toccati | 156 / 77 su 84 |
| Giorni mancanti per anno, 2018-2024 | 441, 198, 130, 440, 299, 233, 73 |
| Quota fra i 500 più scambiati | 37% |
| Società assenti dalle barre mensili, che ora entrano nell'universo (mesi) | FSR 39, LLL 20, ESV 15, GOEV 9, CCIV 7, AYRO 2, MULN 2 = 94 mesi-società (escono 94 titoli in coda ai 1.500) |
| Giorni mancanti in quei mesi / in mesi dove la società era già in elenco | 1.657 / 157 |
| I buchi più grandi (giorni) | FSR 806, LLL 375, ESV 249, GOEV 186, AMR 42, MULN 30, ACHR 20 |
| Giorni già presenti sotto un altro simbolo (non si aggiungono) | 760: AYRO come FABC, CCIV come LCID, DWDP come DD, ECA come OVV |

«Idoneo»: nell'universo del mese, chiusura non rettificata di almeno 5 $, 60 sedute di storia. Sotto lo stesso simbolo la chiusura già in tavola e
quella scaricata distano oltre il 2% in 3 casi su 21.177: i dati nuovi riempiono solo buchi.

## 2. File, passi che si rifanno e che no
**Si rifanno**, con codice nuovo in questa cartella:
1. universo del mese: `conta.universo_nuovo` (la regola di `completo_sviluppo.elenco` più le barre mensili delle società assenti);
2. pannello dei prezzi: copia di `prova_188/prova.py::pannello_completo` (stessi dati di `prova_176/completo_conto.py`), con le aggiunte;
3. righe e 25 dati d'ingresso: `prova_188/prova.py::righe`, per i gruppi 500 e 1500. I posti fra i titoli di ogni giorno si ricalcolano per tutti;
4. previsioni: i modelli salvati `dati/p176/v2_2018..2024.joblib`;
5. conto: corti vietati come in `prova_176/conto_vero.py::tavola`, poi `conto_finale.prudente` e `conto_vero.conto(Z, 10.000, 1, 25, 0,0001)`, come la prova 189.

**Regole delle aggiunte**, fissate adesso:
* la società entra sotto il suo simbolo; si riempiono solo i giorni che non hanno già una barra: dove c'è un dato di prima, vince quello;
* nei giorni già coperti sotto un altro simbolo (ultima riga della tabella) non si aggiunge, per non tenere due volte la stessa società;
* gli scorpori sbagliati si correggono con `rettifiche.correggi()` solo sulle serie aggiunte (avviso di `serie_complete.py`); si scrive quanti giorni cambiano;
* volume rettificato dalle barre giornaliere «all» di Alpaca (il file scaricato dalla 272 ha quello non rettificato);
* un'asta di un giorno senza barra di quella società non vale (il simbolo può essere passato ad altri); se manca l'asta d'uscita la notte vale zero, come nel conto di oggi, e si contano i casi.

**Non si rifanno**: modelli (salvo la riga a parte del punto 3), parametri, 25 titoli per lato, leva, soglia del −7%, elenco dei non prestabili, costi, i doppioni di simbolo già
presenti nell'originale. Niente 2025-2026. **Non si lanciano** `completo_sviluppo.py` e `completo_conto.py`: riscriverebbero la tavola, l'elenco e i risultati di oggi.
I file nuovi vanno in `stock/ricerca/dati/p176d_v6/` e in `risultati/` qui.

## 3. I modelli
**La risposta principale usa i modelli già allenati**: sono quelli del numero che si legge e del paper, e così l'unica cosa che cambia è l'universo del conto.

Accanto, **solo come informazione** e dopo aver scritto la risposta principale: gli stessi anni, parametri e semi 1-5, aggiungendo alle righe di allenamento le righe nuove dal 2018 in poi
(cambiano i modelli 2019-2024; nessuna richiesta in più). Si fa solo se resta sotto 3 GB, con un processo, entro un'ora; altrimenti si scrive «non fatto». Non è un
allenamento sull'elenco completo: le righe di allenamento di oggi non hanno nemmeno le altre società uscite dalla borsa, e questa verifica non le aggiunge.

## 4. Cosa si scarica (Alpaca, sola lettura dei dati; al massimo 25 richieste al minuto, uno scarico lungo usa il resto)
| Dato | Mancante | Richieste (stima) |
|---|---|---|
| Aste di chiusura del giorno e di apertura del giorno dopo | 1.657 e 1.657 su 1.814 giorni-società | meno di 30 (intervallo 2016-2024, più simboli insieme: serve anche la storia delle notti) |
| Barre al minuto 15:40-15:44 | 1.670 | 1.241 (una per giorno di borsa) |
| Barre al minuto 15:13-15:29 | 1.661 | 1.234 |
| Barre giornaliere «all» (volume) | 24 società | meno di 10 |
| **Totale** | | **circa 2.520, cioè circa 100 minuti a 25 al minuto** |

Nessuna data oltre il 31/12/2024. Simboli chiesti come per le barre della 272 (impostazione di Alpaca per la data del simbolo, `asof`, non indicata). Ciò che è già in casa non si richiede.

## 5. La lettura, scritta prima
**Controllo prima di tutto**: senza aggiunte, il codice nuovo deve ridare le stesse righe della tavola e il conto di riferimento, **30,4% l'anno e −8,6% di discesa**
(±0,1; prova 189). Se non torna, ci si ferma.

**Tabella principale**, sugli stessi 1.761 giorni (2/1/2018 - 31/12/2024), 10.000 $, azioni intere, leva 1, 0,01% di scarto per lato; colonne: originale, con le società, differenza:
guadagno l'anno composto, discesa peggiore, t (semplice, e accanto quello robusto), anni in perdita **oltre gli interessi sui contanti**, guadagno anno per anno. SPY degli stessi giorni
accanto. In breve anche: quota di posizioni sulle società aggiunte e loro resa media per lato, casi senza asta, le dieci notti-titolo aggiunte più grandi (per trovare errori di dato).
Solo come informazione: scarto 0 e 0,02%, e la linea con in più 0,0043 $ per azione per lato.

**Quando il cambio è «dentro il caso»**. Il metro è la prova 189: dieci gruppi di cinque semi danno 29,0%-30,6% l'anno (1,6 punti di larghezza) e discesa da −8,6% a −7,4% (1,2 punti).
È dentro il caso se **tutte** queste valgono:
1. guadagno l'anno cambiato di non più di **1,6 punti**;
2. discesa peggiore cambiata di non più di **1,2 punti**;
3. t cambiato di non più della larghezza dei t dei dieci gruppi (si calcola da `prova_189/risultati/serie.csv.gz` e si scrive **prima** di calcolare il conto con le aggiunte);
4. stessi anni in perdita; un anno che cambia segno conta come caso solo se anche i dieci gruppi stanno a cavallo dello zero in quell'anno.

La differenza si legge nei due versi: un miglioramento grande vale quanto un peggioramento grande.

**Cosa si fa dopo**
* Dentro il caso: si scrive in `RISULTATI.md`, nel piano e nel `LOG.md`; il numero di riferimento resta quello di oggi.
* Più grande: prima si controllano gli errori di dato nelle notti aggiunte, poi si scrive e la sessione principale chiama il revisore (backtest-auditor).
* In ogni caso la strategia **non si spegne, non si cambia e non si ritocca**, e il conto con le società non diventa una nuova versione.
