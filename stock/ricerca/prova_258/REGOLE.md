# Prova 258: la notte fra azioni con il modello riaddestrato ogni tre mesi (regole scritte prima del calcolo, 30 dicembre 2026)

Variante della strategia del paper «la notte con il modello» (prova 176, versione V2: l'**originale**). Entra, se mai, **accanto**: l'originale resta com'è.

## Cosa cambia
L'originale riaddestra il modello una volta l'anno. La variante lo riaddestra **ogni tre mesi**, così impara anche dalle notti dell'anno in corso. **Tutto il resto è identico**: 25 dati d'ingresso, bersaglio
(rendimento della notte meno quello dello SPY, tagliato a più o meno 5%), impostazioni del modello, cinque semi, righe di allenamento (`prova_176/insieme.leggi`), titoli, 25 comprati e 25 venduti, divieti sui
venduti, asta di chiusura → asta d'apertura.

**Detto onestamente**: l'idea nasce dal piano di miglioramento, conoscendo gli anni dell'originale. Il 2018-2024 è già stato visto con l'originale; il riaddestramento più frequente non risulta mai calcolato.

## Il codice e lo sguardo in avanti
`prova_176/insieme.anni` allena solo per anni interi. Il modo di allenare non guarda avanti e basta allargarlo ai periodi. **Modifica che serve, in un file nuovo di `prova_258/`** (nessun file vecchio si tocca):
al posto di «anni prima dell'anno a» si usa «notti prima dell'inizio del periodo», lasciando fuori, come nell'originale, le ultime 5 (`gt[-6]`); le previsioni valgono solo per le notti del periodo. Il
bersaglio di una notte si conosce all'apertura dopo, quindi le 5 notti lasciate fuori bastano.
Le 25 colonne sul conto si ricostruiscono con `prova_188/prova.py` (`pannello_completo`, `righe`), solo con file già in casa; se manca un file, ci si ferma: nessuna richiesta ad Alpaca.
Solo dati fino al 31 dicembre 2024 (controllo nel codice su allenamento, previsioni e conto).

## Controlli prima di ogni rendimento
1. Le righe ricostruite hanno gli stessi giorni e titoli di `dati/p176d/tavola.parquet`, nello stesso ordine.
2. I modelli annuali salvati (semi 1-5) rifanno la colonna `V2` della tavola (differenza massima 1e-6).
3. Il modello del primo trimestre di un anno, riaddestrato dal codice nuovo, dà le stesse previsioni del modello annuale di quell'anno (stessi dati, stessi semi).
4. Per ogni modello si salva l'ultima notte usata: deve precedere il suo periodo di almeno 5 sedute.
Se uno fallisce ci si ferma e si cerca il perché.

## Le versioni (tre, tutte qui)
| Versione | Riaddestramento | |
|---|---|---|
| **V0** | ogni tre mesi (1/1, 1/4, 1/7, 1/10), con tutta la storia prima | **fissata** |
| V1 | ogni sei mesi (1/1, 1/7) | accanto |
| V2 | ogni mese | accanto |

Solo V0 decide; le altre non la sostituiscono.

## Il conto (decide il netto)
10.000 $, **azioni intere**, leva 1, 25 per lato: `prova_176/conto_vero.conto` con la pulizia dei prezzi `conto_finale.pulita`, più la commissione d'asta di **0,0043 $ per azione per lato** (come
`prova_193/misura.py`). Spese di `stock/README.md`: tassa SEC, tassa FINRA 0,000166 $ per azione venduta (massimo 8,30 $ a ordine, da aggiungere al conto), prestito 3% l'anno sui venduti, **0,01% di scarto per
lato** (più severo dello zero delle aste; accanto, solo come informazione, 0,02%), contanti al rendimento del buono del Tesoro. A leva 1 non c'è debito. Originale e varianti: stesso codice del conto.
Detto a parte: il piano di Alpaca che usa le aste chiede 30.000 $ di deposito; qui si conta su 10.000 $ come base di tutte le strategie, e non dice che il conto si possa aprire.

## Il caso dei semi
Il rendimento di questo modello cambia anche solo cambiando i semi. Per questo originale e V0 si calcolano con **cinque gruppi di cinque semi**, a coppie (stesso gruppo, stessi semi):
G1 = 1-5 (quelli del paper), G2 = 101-105, G3 = 106-110, G4 = 111-115, G5 = 116-120. V1 e V2 solo con G1. Le condizioni 1, 2, 4, 5, 6 e 7 si leggono su G1, perché è quello che andrebbe nel paper.

## La lettura, scritta prima (tutte, sulla V0, 2018-2024)
1. Rende l'anno (composto, netto) **più dello SPY** degli stessi giorni, con la discesa più grande non peggiore.
2. Rende **più dell'originale**, con la discesa al massimo 1 punto peggiore della sua.
3. **Non è il caso dei semi**, tutte e tre: (a) in tutti e cinque i gruppi la V0 rende più dell'originale con gli stessi semi; (b) la mediana delle cinque differenze annue è più grande della distanza fra il
   migliore e il peggiore dei cinque originali; (c) la differenza giorno per giorno (media dei cinque gruppi) ha t almeno 2, con la correzione per i giorni legati (20 ritardi).
4. Le due probabilità di battere lo SPY, tutte e due almeno 0,80, con `ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=` delle tre versioni, `n_versioni=3`).
5. **Segnale rimescolato**: 100 giri (seme 258) con punteggi a caso al posto del modello, stessi titoli ammessi, stesso conto. Al massimo 5 su 100 rendono quanto la V0 o di più.
6. **Esame intero** con `ricerca/giudizio.py`: al massimo un anno in perdita oltre gli interessi, t robusto almeno 3, probabilità almeno 0,80. Gli anni si guardano anche col guadagno composto: se quelli in
   perdita sono più di uno, non passa.
7. **Non solo due anni**: tolti il 2020 e il 2021, la V0 rende ancora più dell'originale.

Si riportano anche, senza decidere: anno per anno, discesa, commissione in dollari l'anno, prezzo medio dei titoli scelti, quanti nomi al giorno sono diversi dall'originale, il t con i giorni efficaci
limitati ai veri, la differenza trimestre per trimestre (il primo trimestre è identico per costruzione).

## Il periodo chiuso
Si apre solo se passano **tutte** le sette condizioni e il revisore scrive PASS; una volta sola, con lo stesso codice (i riaddestramenti del 2025-2026 usano solo le notti prima di ogni trimestre). Cosa deve
succedere: la V0 rende più dello SPY degli stessi giorni con discesa non peggiore **e** più dell'originale. Solo allora va nel paper, accanto all'originale. Il 2025-2026 di questa famiglia è già stato guardato
molte volte: non è una conferma pulita; la conferma vera sono le notti in avanti.

## Quando è fallita
Manca una sola condizione. Niente ritocchi a periodi, semi, soglie o titoli dopo il risultato.
