# Prova 254 — NF: Bitcoin ed Ether in acquisto con un'unica previsione da 14 indicatori, sei dei quali sul flusso netto di acquisti a mercato (Neely e altri 2014), a settimana

Bozza di strategy-scout del 17 dicembre 2026 (libreria del proprietario, parte generale: LIB-0086, LIB-0517, LIB-0087), **scritta prima di ogni calcolo**: nessun rendimento di Bitcoin o di Ether
messo accanto a un indicatore, nessun grafico. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor se promettente. È una **compagna per i rialzi** (richiesta del
12 dicembre: «devi per forza trovare qualcosa per fare bene quando il mercato sale»), non una variante di F5 o G1.

## 1. Il perché
* **Studio**: Neely, Rapach, Tu e Zhou, «Forecasting the Equity Risk Premium: The Role of Technical Indicators», Management Science 2014 (LIB-0086): 14 indicatori tecnici (medie mobili, momento,
  **volume a saldo** OBV), combinati in **una sola previsione con le componenti principali** invece di sceglierne uno, prevedono fuori campione il rendimento del mese successivo e aggiungono
  alle variabili macro, soprattutto nelle discese. Granville 1963 (LIB-0517) ha inventato l'OBV; Han, Yang e Zhou 2013 (LIB-0087) mostrano le medie mobili sulle azioni più rischiose. **Contro**
  (scritto prima): Bajgrowicz e Scaillet, JFE 2012 (LIB-0088): le regole tecniche prese una a una sono false scoperte; qui **non se ne sceglie nessuna**, si usa la previsione unica con l'insieme
  di indicatori fissato ora.
* **Che cosa è nuovo per noi** (registro 17 dicembre, `--cerca` OBV, flusso, taker, volume: nessuna prova usa il flusso netto come regola nel tempo per Bitcoin ed Ether; le prove 9, 11, 20, 63, 101, 133 e 242 lo
  usano **fra monete** o sul quarto d'ora; le prove sul tempo di Bitcoin sono 44, 47, 125, 129, 205, 206, 209, 219, 227, 235, 236: nessuna con un insieme di indicatori combinato, e la 182 sceglie la migliore
  combinazione **per moneta e per mese**, non una previsione unica). Il **dato** è meglio dell'OBV delle azioni: nel pannello c'è `taker_buy_quote_volume`, cioè il volume in dollari comprato a mercato dai
  compratori aggressivi; il flusso netto `2·acquisti a mercato − volume` è il **segno vero** del volume (l'OBV classico lo deduce dal segno del rendimento).
* **Chi perde dall'altra parte**: chi vende alla leggera nelle settimane in cui il flusso aggressivo di acquisto cresce con il prezzo sopra le sue medie (la folla che segue la tendenza è in ritardo, e i corti
  sono liquidati: prove 112, 133). Rischio dichiarato: i soli indicatori sul prezzo perdono dopo i costi (lezione del registro: prove 1, 3, 10, 46); qui il 43% degli indicatori (6 su 14) è sul flusso, e il controllo
  «solo prezzo» (sezione 5) dice se il flusso aggiunge qualcosa.
* **Stima onesta su 1.000 USDT**: probabilità **0,06**; se passa, a mercato fermo e con la discesa tagliata, circa +10 punti l'anno sul solo Bitcoin tenuto accanto a F5 (+50 USDT su 500 USDT dedicati). **Atteso circa 3 USDT l'anno.**

## 2. Dati e indicatori (fissi)
Solo `vault.pannello_sviluppo()` (mai oltre il **31 dicembre 2024**; nessun file `vault_`, nessun `aperture.json`), colonne `BTCUSDT` ed `ETHUSDT` di `open`, `close`, `quote_volume`, `taker_buy_quote_volume`, `funding`.
Nessun dato nuovo da scaricare. Tutto è calcolato con i dati **fino alla chiusura della domenica** (il lunedì k il giorno più recente è k−1).
* `MA_n` = media delle chiusure degli ultimi n giorni (compreso k−1).
* **Prezzo (8)**: `MA(s,l)`: indicatore 1 se `MA_s ≥ MA_l`, altrimenti 0, con s ∈ {7, 14, 21} giorni e l ∈ {63, 84} giorni (6 indicatori); **momento** `m` ∈ {63, 84}: 1 se `close[k−1] ≥ close[k−1−m]` (2 indicatori).
* **Flusso (6)**: `F[d] = 2·taker_buy_quote_volume[d] − quote_volume[d]` (flusso netto in dollari del giorno d); `OF[d]` = somma cumulata di `F` dal primo giorno del pannello; indicatore 1 se `MA_s(OF) ≥ MA_l(OF)`, con gli stessi s e l (6 indicatori).
* Il pannello comincia il 1° gennaio 2020 (da controllare nella verifica: giorno `t0`): i 14 indicatori sono validi dal giorno 84. Un indicatore con deviazione standard zero nell'addestramento è tolto in quel lunedì.

## 3. La previsione e la regola (fisse)
Ogni lunedì k (decisione alle 00:00 UTC, ordine all'apertura):
1. **Rendimento della settimana j**: `apertura del lunedì j+7 / apertura del lunedì j − 1` (aperture del pannello); l'indicatore della settimana j è quello del lunedì j.
2. **Addestramento**: tutte le settimane j la cui settimana è finita **prima** del lunedì k (finestra che si allarga dalla prima settimana con i 14 indicatori validi, circa fine marzo 2020); servono **almeno 78 settimane**:
   il primo lunedì operativo è quindi circa ottobre 2021 (si scrive la data vera; prima: contanti). Nessuna ri-scelta di parametri.
3. **Previsione unica**: si standardizzano i 14 indicatori con media e deviazione dell'addestramento; **componenti principali** della matrice di addestramento; si tengono le **prime 3**; regressione lineare con costante del
   rendimento della settimana sulle 3 componenti; `ŷ_k` = valore adattato per il lunedì k (con le stesse standardizzazioni e le stesse 3 direzioni).
4. **Regola**: **in acquisto** della moneta (100% del capitale proprio, nessuna leva) per la settimana se `ŷ_k > 0`, altrimenti contanti (rendimento zero). Nessuna vendita allo scoperto.
5. **Esecuzione e costi**: ordine a mercato all'apertura delle 00:00 del lunedì sul perpetuo, 0,05% di commissione e scarto 0,01% (BTC ed ETH); si paga solo quando la posizione cambia da una settimana all'altra; funding vero
   mentre è in acquisto.
6. **Varianti (le sole due)**: **A** Bitcoin, **B** Ether (previsione e addestramento separati per moneta). Conto delle prove **+2**. Il resto è descrittivo e non entra nel conto: **C** gli stessi 8 indicatori del solo prezzo
   (senza flusso), **D** Bitcoin/Ether tenuti nelle stesse settimane di tutto il periodo, **E** la media di A e B.
7. **Periodo**: dal primo lunedì operativo al lunedì 23 dicembre 2024 (settimana fino al 29 dicembre). Dal 1° gennaio 2025 **periodo chiuso** (`research/VAULT.md`).

## 4. Cancello 0 contro F5 e G1
La regola non sceglie monete per rango, quindi la quota sullo stesso lato non c'è. Il cancello guarda:
1. **Correlazione settimanale** della serie con F5 (sugli stessi lunedì, dal motore o da `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`) e con G1 (serie «57 G1» di `asticella.serie_nuove()` portata a settimane): si ferma e si scrive
   «non è una compagna indipendente» se **|ρ| ≥ 0,50** (come la scelta della prova 224).
2. **«Non ha deciso niente»**: si ferma se in acquisto in **più del 90%** delle settimane, o in meno del 10%.
3. **Non è la media dei 100 giorni con un altro nome** (prova 206/219): quota delle settimane in cui la posizione coincide con «chiusura del 7 giorno prima sopra la media dei 100 giorni»: si ferma se **≥ 85%** per A o B.
4. Descrittivo: quota delle settimane in acquisto, coincidenza con il solo prezzo (C).
Se si ferma, nessun rendimento: si scrive e basta.

## 5. Cosa si misura e «promettente»
Per A e B, e per D, C ed E sulle stesse settimane: composto, Sharpe a 52 settimane, volatilità, discesa a fine settimana, ogni anno (2022 si guarda a parte: è l'anno di discesa), settimane in acquisto, spese e funding.
**A mercato fermo**: `e_k = rendimento della regola − c · rendimento della moneta tenuta`, con `c` = quota delle settimane in acquisto; media di `e` e t robusto di Newey e West (4 ritardi). **Controllo contro il caso**: 100 giri (semi =
numero della prova + i) con la stessa quota di settimane in acquisto messe in **blocchi di 4 settimane mescolati a caso**; percentile dello Sharpe di A e B. **Compagne** (regola del 15 dicembre, `DUECENTOVENTIQUATTRESIMA.md`):
accanto a F5 e a G1 con 80% base + 20% candidata, ribilancio settimanale, confrontata con la base da sola e con la base + 20% della moneta tenuta (`DUECENTOVENTIQUATTRESIMA.md`, criteri 1-5, calcolati sullo sviluppo).
Esame in vigore `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (Sharpe corretto 0,80, t robusto da 3, V simmetrica).
**Promettente** (A o B; tutte): 1. cancello 0 passato; 2. `e` positivo con **t robusto ≥ 2**; 3. Sharpe almeno **0,10 sopra** la moneta tenuta nelle stesse settimane e discesa **meno profonda**; 4. nel 2022 rendimento sopra la
moneta tenuta; 5. sopra il **95° percentile** del caso; 6. la miscela 80/20 passa i criteri 1-5 della scelta della 224 accanto a F5 **o** a G1; 7. il solo prezzo (C) fa peggio di A (o B) in Sharpe (altrimenti «il flusso non aggiunge» e si scrive).
La conferma 2025-2026 **non si apre**: «passa la scelta, conferma da fare», la decide la sessione principale dopo la revisione.

## 6. Cosa si consegna
`research/programma7/<nome>.py`, `RISULTATI_<nome>.md`, serie settimanali di A, B (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare), la serie delle previsioni `ŷ_k` e delle posizioni, la data del primo lunedì
operativo. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto o stampato.

## Riga del registro proposta
`NF: Bitcoin (A) ed Ether (B) in acquisto a settimana se la previsione unica (prime 3 componenti principali di 14 indicatori: 6 medie mobili, 2 momento, 6 sul flusso netto di acquisti a mercato) è sopra zero (Neely-Rapach-Tu-Zhou 2014; Granville 1963); controllo con il solo prezzo e con il caso; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout (libreria del proprietario del 17 dicembre, Neely, Rapach, Tu e Zhou 2014; strategy-scout), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_indicatori_con_flusso_bitcoin_ether_2026-12-17.md`).
F5 di confronto: dal suo motore sugli stessi giorni, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).

## Chiuso prima del calcolo (17 dicembre 2026, sessione principale, dopo il cancello 0 e prima di ogni rendimento)
* Il cancello 0 si legge **variante per variante**: B (Ether) è ferma (in acquisto il 98,2% delle settimane, sopra il 90%: è il solo
  prezzo); **A (Bitcoin) passa e si calcola da sola**; il conto delle prove sale di 1 per A.
* Cancello 3: si scrivono le due letture (chiusura del giorno prima e del settimo giorno prima sopra la media dei 100 giorni): non cambiano
  l'esito. «Validi dal giorno 84»: il primo lunedì valido è il 30 marzo 2020 in tutte e due le letture.
