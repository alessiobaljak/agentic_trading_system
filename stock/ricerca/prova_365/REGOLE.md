# Prova 365: ricerca automatica di formule (regole scritte prima di ogni rendimento, 2 gennaio 2027)
Idea del proprietario: «prova tutti gli indicatori tecnici tra di loro» e poi «Perché due a due e perché quelli più comuni, perché ti limiti, non ragionare come un umano ragiona come un intelligenza che è in grado di fare calcoli e relazioni molto più complesse».
I mattoni, le operazioni e lo pseudocodice sono in `MATTONI.md`, che fa parte di queste regole.

## Perché potrebbe funzionare, e perché probabilmente no
* Un programma che compone formule prova relazioni che nessun indicatore ha: altri mercati, notte e giorno, volumi, confronto fra titoli, condizioni. Tante formule deboli e poco legate fra loro, sommate, possono dare un segnale più forte di ognuna (Yu e altri, «Generating Synergistic Formulaic Alpha Collections via Reinforcement Learning», KDD 2023, arXiv 2306.12964; codice https://github.com/RL-MLDM/alphagen; Kakushadze, «101 Formulaic Alphas», 2016).
* Contro: Allen e Karjalainen, «Using genetic algorithms to find technical trading rules», Journal of Financial Economics 51, 1999: regole cresciute da un programma sullo S&P 500 (1928-1995), dopo le spese niente di più del comprare e tenere fuori dal periodo di ricerca. Più è potente la ricerca più trova cose che non esistono: Sullivan, Timmermann e White, Journal of Finance 1999; White 2000 («Reality Check»); Bailey e López de Prado 2014 (Sharpe scontato).
* Chi paga, se c'è: chi scambia per obbligo o con ritardo (ribilanci, coperture, fondi che inseguono). Non lo sappiamo in anticipo: è il limite di questa prova.
* Video visti (solo spunti, nessuno con regole complete): «AI Creates New Trading Indicators with Genetic Programming (Python)», https://www.youtube.com/watch?v=7tbKgl1yep8 ; «How Overfit Is Your Backtest? Lopez de Prado on the Probability of Backtest Overfitting», https://www.youtube.com/watch?v=T-W0OzzoMKM (autore del canale e data non controllati).
* Parenti, domanda diversa (là segnali scritti a mano o modelli su segnali dati; qui è il programma a costruire le formule): azioni 18, 29, 31, 46, 166, 175, 196; crypto 252; forex 22.

## Conto a mente e probabilità (stime, non misure)
* Circa 56 fondi, decisione ogni giorno, tenuta circa 5 sedute. Se la somma delle formule avesse un legame di 0,02 col rendimento dei 5 giorni dopo, con l'equivalente di 250-500 scommesse indipendenti l'anno verrebbe un rapporto guadagno/rischio di 0,3-0,45 sopra il comprare e basta: con 10 punti di scostamento dallo SPY, 3-4 punti lordi; spese stimate 1-2,5 punti (il capitale gira 25-50 volte l'anno per 0,05%). Restano 1-3 punti.
* Probabilità stimata di battere lo SPY con discesa non peggiore sul 2016-2024: 15 su 100. Di passare l'esame intero con questo sconto: 2 su 100. Se riesce: 3-6 punti l'anno. Va in fondo alla fila per probabilità, non per importanza: è una richiesta del proprietario e si fa.
* Un anno di forte calo: la versione fissata non tiene la borsa per forza; può stare in titoli di Stato, oro, materie prime o contanti.

## Dati e disponibilità (nessuno scarico nuovo)
`query1.finance.yahoo.com/robots.txt` vieta tutto (`Disallow: /`, letto il 2 gennaio 2027): **non si chiede niente a Yahoo**, si usano le copie già in casa, tagliate al 31/12/2024. Alpaca e SEC: nessuna richiesta.
**Fondi (56)**, colonne apertura, massimo, minimo, chiusura, chiusura corretta, volume; cartella `stock/ricerca/dati/`:
| Gruppo | Fondi | File |
|---|---|---|
| paesi (dal 1996) | EWA EWC EWD EWG EWH EWI EWJ EWK EWL EWM EWN EWO EWP EWQ EWS EWU EWW | `p28_yahoo_<S>.csv` |
| settori e industrie (dal 1998-2006) | XLB XLE XLF XLI XLK XLP XLU XLV XLY IYZ IYR IBB OIH SOXX IGV IYT VNQ KBE KIE XBI XHB IHI ITA ITB GDX KRE XME XOP XRT | `p213/yahoo_<S>.csv` |
| indici | SPY, QQQ, DIA, IWM, RSP | `SPY.csv`, `QQQ.csv`, `p256/yahoo_DIA.csv`, `p256/yahoo_IWM.csv`, `yahoo_RSP.csv` |
| altro | IEF, TLT, GLD, HYG, DBC | `p224/p28_yahoo_IEF.csv`, `p224/p28_yahoo_TLT.csv`, `p28_yahoo_GLD.csv`, `p42_yahoo_HYG.csv`, `p224/p61_yahoo_DBC.csv` |
Solo come mercati da guardare (non si comprano): VIX `p40c_yahoo_VIX.csv` (dal 1993), dollaro UUP `p224/p61_yahoo_UUP.csv` (dal 2007).
Controllato oggi: tutti i 58 file ci sono, con tutte le colonne, fino a dicembre 2024 (`dati/p365/tmp/storia.py`); per 21 fondi dal 2006 anche zero buchi, zero volumi vuoti, zero barre storte (`controllo_dati.py`).
**Azioni** (solo versione C): `barre_tutte.parquet` (apertura e chiusura corrette, chiusura grezza, dollari; dal 2016; **non ha massimo e minimo**), `legame_tutte.parquet`, `rettifiche.correggi()`, SPY da `SPY.csv`.
**Contanti**: `contanti.py` (buoni a 3 mesi) meno 0,14% l'anno di spese del fondo.

**Controlli obbligatori prima di ogni rendimento** (non fatti da chi ha scritto le regole: il comando è stato fermato): per i 56 fondi buchi, volumi a zero, massimo = minimo per decennio (in particolare paesi prima del 2003); per le azioni titoli per mese, titoli diversi e 10 casi letti a mano. Se un fondo ha più del 2% di giorni mancanti dalla nascita, si toglie; se le azioni ammesse sono meno di 250 in oltre 3 mesi, la versione C non si calcola e lo si scrive.

## Segnale, entrata, uscita, quote, spese (fondi)
* Segnale noto alla chiusura di t; ordine a mercato «day», in quote frazionarie, all'apertura di t+1; prezzo = apertura. Rendimento del giorno t = da apertura t+1 ad apertura t+2. Lo SPY di confronto è misurato sugli stessi giorni, con i dividendi.
* Dal punteggio `s[t,i]` (MATTONI.md): `a = max(s,0)/σ60`; esposizione `E = min(1, 2 × quota dei fondi con s>0)`; peso `w = E·a/Σa`, al massimo 15% per fondo (l'eccesso resta in contanti). Il portafoglio voluto è la media dei `w` degli ultimi 5 giorni. Posizioni sotto 50 $ non si aprono. Con 10.000 $ e frazioni si aprono tutte le altre.
* Spese per lato: 0,02% SPY, QQQ, IWM; 0,05% gli altri fondi ed EWJ; 0,10% gli altri fondi paese. Tassa SEC 20,60 $ per milione sulle vendite. Lo scambio si conta rispetto ai pesi andati alla deriva col prezzo.
* Nessuna vendita allo scoperto nei fondi.

## Le tre versioni (la procedura intera; A è fissata)
* **A (fissata)**: ricerca sui fondi 1999-2015, come in MATTONI.md; giudizio sul 2016-2024 **mai visto dalla ricerca**; esposizione al massimo 100%.
* **B**: le stesse formule, `E × 1,5`, tetto 22,5% per fondo, debito al 6,75%/360 sopra il 100%.
* **C**: fino al 2017 uguale ad A; dal 2018 metà conto come A e metà in azioni: ricerca in avanti a finestra (MATTONI.md), 30 azioni comprate con il punteggio più alto (metà della parte azioni) e SPY venduto allo scoperto per lo stesso valore (quote intere, per difetto; prestito 3% l'anno, dividendi pagati). Spese 0,02% sulle 100 più scambiate, 0,05% le altre. Una serie che finisce mentre è in mano esce all'ultima chiusura (accanto, solo informazione: con −30%). Vendite solo sullo SPY, quindi la regola SEC 201 pesa solo su quello (se scatta, la vendita in più si salta).

## Come si evita di premiare la fortuna
1. **La ricerca non vede il 2016-2024.** Il codice della ricerca riceve matrici tagliate al 31/12/2015; l'esame è un programma separato che parte solo dopo che l'elenco delle formule scelte è scritto su file, con la sua impronta (sha256). Fra ricerca (fino al 2011) e conferma (2012-2015), e fra conferma ed esame, si saltano 10 sedute.
2. **Scelta e conferma**: si cresce e si ordina sul 1999-2011 in tre blocchi; si tiene solo ciò che guadagna anche nel 2012-2015, mai usato per crescere.
3. **Stabilità**: ogni formula scelta deve reggere con tutte le finestre moltiplicate per 1,25 e per 0,8.
4. **Molte insieme, pesi uguali**: almeno 30 posti; i posti vuoti valgono zero. Nessun peso stimato.
5. **Controllo contro il caso che rifà tutta la ricerca** (MATTONI.md): 20 giri interi per A e B, 10 per C. Rendimenti spostati in tondo nel tempo, mattoni invariati. Limite dichiarato: 20 e 10 giri misurano la percentuale solo a grandi passi (di 5 e di 10 punti).
6. **Sconto**: `n_versioni` = numero vero di formule diverse valutate (fondi, vicine della stabilità, azioni) + 3; `sharpe_versioni` = Sharpe oltre i contanti 2016-2024 del portafoglio di ogni formula dei fondi da sola, calcolati in un secondo passaggio dopo la scelta salvata (servono solo a misurare la dispersione; non rientrano nella scelta).

## La lettura (scritta prima)
Per la versione fissata A, sul 2016-2024, tutte insieme:
1. rende più dello SPY degli stessi giorni con una discesa non peggiore;
2. le due probabilità di battere lo SPY almeno 0,80: (a) `probabilita_di_battere_lo_spy` di `esame`; (b) la serie «strategia meno SPY» passata a `esame` con lo stesso sconto;
3. esame intero di `prova_001/esame.py` letto da `giudizio.py`, con `contanti=`, `sharpe_versioni=`, `n_versioni=`: nessun anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80;
4. contro il caso: il punto 1 passa in al massimo 1 giro rimescolato su 20 (per C: in nessuno dei 10), e lo Sharpe oltre i contanti vero supera quello di almeno 19 giri su 20 (C: di tutti e 10).
B e C si leggono con le stesse regole ma non sostituiscono A dopo aver visto i numeri. Si riportano anche i mesi in guadagno su cento, quante formule restano, quanto si è investiti, le spese l'anno e le 10 formule scelte per prime, scritte in chiaro.

## Periodo chiuso 2025-2026 (solo se A passa e il revisore dà PASS)
Stesse formule dei fondi salvate, senza rifare la ricerca (per C, la ricerca delle azioni impara fino al 31/12/2024, una volta). Passa se rende più dello SPY con discesa non peggiore, netto positivo, Sharpe almeno metà di quello del 2016-2024 e discesa non oltre 1,5 volte.

## Cosa la fa fallire
Meno dello SPY o discesa peggiore; un anno in perdita; t sotto 3 o una probabilità sotto 0,80; la ricerca sul caso che passa 2 volte su 20; meno di 10 formule rimaste dopo conferma e stabilità (allora la prova è «non passa» senza altri tentativi); spese che mangiano più di metà del guadagno lordo sopra lo SPY.
Difetti noti da scrivere nel rapporto: i fondi sono quelli vivi oggi; le industrie sono cambiate nel tempo (OIH, XLK); i prezzi vecchi di Yahoo dei fondi paese possono avere aperture ferme.

## Per chi calcola
Memoria: `stock/ricerca/dati/p365/`, al massimo 2.000 MB, file di passaggio cancellati. 4 processi, al massimo 6 ore in tutto (conto in MATTONI.md). Si salvano: impronte dei dati, ogni formula valutata (testo, fitness per blocco) in `formule_<giro>.parquet`, l'elenco scelto con sha256, le serie giornaliere delle versioni, `varianti.csv` (tre righe, più una per giro contro il caso).
