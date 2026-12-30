# Revisione del programma per il periodo chiuso della prova 331, prima di aprirlo

30 dicembre 2026, sera. Oggetto: `research/programma7/trecentotrentunesima_vault.py`, commit `4d12ae9` (21:25:35), regole nella sezione «Apertura del periodo chiuso» di `TRECENTOTRENTUNESIMA.md` (criterio `97c6a0e`, 21:02:02).
Il periodo **non è stato aperto**: nessuna corsa di `apri`, nessuna `segna_apertura` (la 331 non è in `research/vault/aperture.json`). Dal 1° gennaio 2025 ho guardato solo nomi dei contratti, date e presenza sì/no di candele, scambi e funding stimato. Tutti i calcoli sono sul 2021-2024.
Script: `audits/repro/prova331_apertura_2026-12-30.py` (con `prova331_apertura_resto_2026-12-30.py`); esiti in `audits/repro/prova331_apertura_2026-12-30_esito_<parte>.json`.

## Riepilogo e verdetto

**PASS: il programma fa quello che dicono le regole e si può usare com'è.** Nessun problema Bloccante, nessuno Alto. Due Medi, da sistemare in pochi minuti prima di segnare l'apertura: riguardano i dati, non il codice.

| Cosa regge | Cosa non regge (o va detto) |
|---|---|
| Ridà la 331 identica: C con F5 scarto 3,8e-13, con F5 con la tendenza 4,5e-13; compagne uguali al bit | 110 monete non hanno nessuna candela a 1 ora nel periodo nuovo: se pesano oltre l'1% di F5 il programma si ferma dopo aver segnato l'apertura |
| Nessuno sguardo nel futuro: con i dati tagliati 40 settimane prima, 0 giorni diversi su 420 | Lo stop sul conto intero (che non decide) prende quelle monete come ferme dentro il giorno, senza dirlo |
| Nessun contratto che non sia una moneta fra i 293 nati dopo il 2024 | Non resta scritto con quali dati è stato fatto il calcolo |
| I sei punti sono calcolati come scritti: rifatti a mano, stesso esito su due periodi | |
| I dati giornalieri sono interi: nessun giorno a metà, nessun funding stimato, 28 ottobre 2026 compreso | |

## 1. È lo stesso conto?

Sì (`parita`).
* I segnali, le posizioni, le spese, i passaggi e la leva vengono dalle funzioni delle prove 329, 330 e 331, chiamate e non copiate. `configura` cambia solo date e lettura dei dati.
* Parametri uguali prima e dopo: quota 20%, leva 1,5, passaggi 3 × 0,07%, durate 3/1/7 giorni, 50 USDT a posizione, tetto 20, minimo del Bitcoin 100, stop al 65% del massimo.
* Prima ho rifatto la C con i moduli originali intatti, poi con il programma: tutti e due contro `giorni_C.csv.gz`. Guadagno, spese, funding e carico delle compagne: scarto 0,0.
* La base F5 passa per `periodi_f5`, copia di `duecentocinquantasettesima.periodi_F5` con i lunedì da fuori. Il controllo del programma contro la funzione originale dà zero (`prova_vault.json`).
* **Prova a secco su altri lunedì** (`secco`): 100 settimane dal 30 gennaio 2023 al 23 dicembre 2024, pannello tagliato come farà `apri`. Marea: 420, 419 e 1.872 operazioni, identiche a quelle salvate. La C differisce dalla storia intera in 16 giorni, l'ultimo il 14 febbraio 2023: è la partenza da vuoto delle compagne, giusta e uguale a quella del 2021.

## 2. Sguardo nel futuro

Nessuno (`taglio`). Stessa partenza e fine 40 settimane prima: versione, base, sorelle, marea e carico uguali in 420 giorni su 420, con tutte e due le basi.
* Il riscaldamento (30 giorni di volume, 90 di correlazioni, 200 di storia per F5, le bande di F5) viene dal pannello intero, quindi dai giorni prima del 30 dicembre 2024.
* Le correlazioni usano i 90 giorni prima dell'esplosione, quel giorno escluso; l'universo i 30 giorni prima; entrata all'apertura dopo.
* Il funding è quello del giorno di tenuta. Lo stop legge le chiusure delle ore già passate.
* L'ultima uscita, il 30 novembre, usa solo l'apertura di quel giorno.

## 3. Contratti che non sono monete

A posto (`nomi`). Nel pannello ci sono 685 contratti, 293 nati dal 2025.
* 0 sono in `ESCLUSI`; 84 contratti su azioni, fondi e materie prime sono già tolti per tipo (`non_monete`), dalla tabella di Binance aggiornata oggi.
* Dei 293 nuovi, 292 sono «COIN» nella tabella. Manca solo BDXNUSDT, che è una moneta (Bondex), tolta dal listino prima della tabella.
* ANT, MDT e NU oggi sono azioni: nel pannello c'è solo la vecchia moneta (ultima candela 28 maggio 2024, 12 ottobre 2026, 15 febbraio 2022).
* CFG e MANTRA hanno l'etichetta «beni reali» ma sono monete.
* La 330 non guarda `ESCLUSI` per conto suo: si fida del pannello, che oggi è pulito.

## 4. Criterio e arresti

* **I sei punti** (`criterio`): rifatti senza le funzioni della prova (`mano`), stesso esito sul 2021-2024 (sei sì) e sulle ultime 100 settimane (cinque sì, manca il quinto). Settimana migliore, guadagni composti, somma delle due compagne, 52 settimane: come nei punti chiusi.
* **Arresti provati**: dati più corti dell'ultima uscita, giorno quasi vuoto, F5 con il 7,4% del peso senza candele a 1 ora. Si ferma sempre, prima di mostrare un risultato. Il ramo della ripartenza dopo uno stop, che sul 2021-2024 non scatta mai, gira senza errori con soglie finte (`stop`).
* **I dati veri** (`date`, `scambi`): pannello fino al 28 dicembre 2026; mai meno di 293 monete al giorno; nessun giorno sotto il 97% dei vicini prima del 28 dicembre; Bitcoin sempre presente; funding stimato 0; il 28 ottobre 2026 ha 511 monete scambiate come il 27.
* **Quanto vale un «sì»** (`forza`, 2.000 ricampionamenti di 100 settimane):

| vantaggio vero | dal 2021-2024 | dal 2022-2024 |
|---|---|---|
| come nello sviluppo | 50% di «sì» | 36% |
| nullo | 16% | 14% |

I due punti nuovi fanno meglio di prima solo in parte: un «sì» ora pesa circa 3 volte, ma un «no» capita almeno una volta su due anche se il vantaggio è vero. Sulle ultime 100 settimane del 2024 la C dà «no»: Sharpe 1,87 contro 2,12 di F5 con il 20% di Bitcoin. È un'informazione, non un motivo per cambiare il criterio.

## 5. Perché la base F5 di oggi è diversa da quella salvata

Sono arrivate candele a 1 ora che prima mancavano (`base`, `vecchia`). La base salvata è del 18 dicembre, quella con la tendenza del 22; i file orari mancanti sono stati scaricati il 24 (`docs/backlog.md`, P60).
* Una moneta senza ore resta ferma tutta la settimana e prende il guadagno all'ultima ora. Con le ore il guadagno cade nel giorno giusto: cambia il giorno, quasi mai la settimana.
* Il giorno da 5 punti è nella settimana del 7 novembre 2022 ed è FTT da sola: senza le sue ore torna il numero salvato (resto 0,003 punti).
* Lo stop in più del 30 maggio 2024 è FRONT: tolte le sue ore, lo stop sparisce.
* 58 settimane su 68 si spiegano così entro 0,1 punti (BTT, FRONT, MYRO, TOKEN, PERP, BOND, KEEP e altre). Le altre 10 hanno differenze fino a 1,1 punti in un giorno, spiegate solo in parte.
* **Non è un problema per il confronto**: versione e base usano le stesse candele, e quelle di oggi sono più complete. F5 passa da 132,48% a 132,44% l'anno; F5 con la tendenza da 209,3% a 207,1%, quasi tutto (97%) per la settimana dello stop di FRONT.

## Problemi

**Bloccanti: nessuno. Alti: nessuno.**

1. **Medio: 110 monete senza candele a 1 ora per tutto il periodo nuovo** (`ore_buchi`, solo date), fra cui SONIC, CROSS, DEEP, MANTRA, TAIKO, SLP, FORTH, METIS, RONIN; contando solo i lunedì, 115 monete con almeno 200 giorni di storia sono senza ore: il 15% delle monete-lunedì ammissibili. Quante stanno davvero in F5 non lo so senza aprire. Due effetti:
   * sopra l'1% del peso di F5 il programma si ferma: giusto, ma ad apertura già segnata;
   * `stop_conto_intero` le tiene ferme dentro il giorno e non lo scrive. Sul 2021-2024 era lo 0,2% del comprato delle compagne. Non decide.
   Correzione: prima di `segna_apertura` scaricare le ore di quelle monete, 125 nomi in tutto (`python3 -m research.programma6.scarico_ore <nomi>`; elenco in `..._esito_ore_buchi.json`, voci `elenco_vuote` e `con_200_giorni_e_ore_mancanti`). Il codice non si tocca.
2. **Medio: i dati usati non restano scritti.** Il punto 5 è proprio questo: arrivano file e la serie salvata non si rifà più. `scarico_ore.json` è cambiato e non è ancora committato. Correzione: committarlo prima di aprire e scrivere nella nota dell'apertura l'impronta del pannello (`p6g_pannello.pkl`).
3. **Basso**: il controllo dei giorni si ferma solo sotto le 100 monete; un giorno con 300 monete su 600 passerebbe. Oggi non ce ne sono.
4. **Basso**: il controllo «codice committato» guarda 4 file, non i moduli da cui dipende la base F5 (257, 174, 275, 278, 295 e quelli del programma 6). Basta un `git status` pulito su `research/programma6` e `research/programma7`.
5. **Basso**: nelle regole la riga «Quando» dice ancora 21-28 dicembre; vale la riga dei punti chiusi (100 settimane, ultima uscita 30 novembre 2026), scelta sulle date e prima di aprire.
6. **Basso**: manca la moneta T (P71), per la versione e per la base allo stesso modo.

## Checklist A-F (sul programma)

| Punto | Esito | Evidenza |
|---|---|---|
| A. Dati e funding | OK | `date`, `scambi`; candele a 1 ora: problema 1 |
| A. Periodi dichiarati | OK | `PRIMO_CHIUSO`, `ULTIMA_USCITA`, `LUN_CHIUSO` uguali ai punti chiusi, committati prima di aprire |
| B. Sguardo nel futuro, tempi, scale | OK | `taglio`, 0 su 420 |
| C. Costi, funding, stop | OK | `parita`, scarto 0,0; stesse funzioni |
| C. Leva, liquidazione, minimi, limiti fissi | OK con nota | invariati dalla prova: `2026-12-30-PROVA_331.md` (lorda 303%) |
| D. Misure | OK | 52 settimane, rifatte in `mano`; `apri` riporta gli anni ma non la concentrazione oltre al punto 6 |
| E. Varianti e criterio | OK | una versione, una base, sei punti; forza in `forza`. L'esame non cambia |
| E. Sensibilità | non rifatta | 50 su 50 nella revisione della prova; `apri` calcola una sola versione |
| F. Riproducibilità | OK | identica; `tests/test_vault.py`, `test_prove_indipendenti.py`, `test_paper_dopo_il_periodo_chiuso.py`: 57 passati |
| F. Parità con il bot | NON VERIFICABILE | nel bot non c'è codice per le compagne; serve prima del paper |

## Problemi tornati da audit precedenti
* Un giorno mancante che svuota l'universo (programma della 314): qui non succede, dati controllati per data.
* Candele a 1 ora mancanti nella copia locale (voci 25 e 57 del catalogo): tornato, problema 1.
* Problemi della revisione della prova: il criterio è stato rafforzato con due dei quattro punti chiesti; gli altri due (Sharpe +0,2 e sorelle contro il caso) si riportano senza decidere.

## Segnalazioni per live-path-reviewer
Nessuna nuova.

## Decisioni per Alessio
Nessuna: l'apertura è già decisa. Da sapere prima di leggere il risultato: un «no» capita almeno una volta su due anche se le compagne aiutano davvero.

## Domande aperte
1. Se dopo aver scaricato le ore il programma si ferma lo stesso, si completano i dati e si rilancia senza toccare il codice: è già scritto così nell'arresto. Va bene se nessun numero è stato mostrato.
