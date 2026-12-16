# Prova 229 (SE): il selettore, ogni giorno la strategia giusta per il momento

Regole della sessione principale del 16 dicembre 2026, **scritte prima di ogni calcolo della prova**.

## Da dove viene
Il proprietario (16 dicembre 2026, dopo il no della prova 228): «io voglio che tu faccia in modo di usare la strategia migliore nel momento
migliore, quelle che voglio, e che crei un algoritmo che negli ultimi 4 giorni avrebbe usato G11 invece delle altre». Nel paper, dal 12 al
16 dicembre: G11 +2,92%, G1 −0,58%, G1 neutra −0,90%, F5 −1,40% (`ops/results/0826`, `0835`).
La prova 228 sceglieva guardando solo chi aveva reso di più prima, e a settimane: no. Qui si sceglie **ogni giorno** e guardando **il
mercato**, con un perché per ciascuna strategia:
* **G11** è G1 con il segnale che pesa anche il funding dell'ultimo giorno (`tredicesima.py`): serve quando il funding di ieri è diverso
  da quello della settimana, cioè quando il funding cambia in fretta (crolli, ondate di liquidazioni, come il 15 dicembre);
* **G1** decide ogni giorno sul funding dei 7 giorni: serve quando la classifica del funding cambia da un giorno all'altro, ma non di colpo;
* **F5** è la stessa idea decisa una volta a settimana: serve quando la classifica è ferma (meno spese);
* **G1 neutra** è G1 senza l'esposizione al mercato: serve quando il mercato scende forte.

## Le strategie fra cui si sceglie (quelle in corso nel paper, escluso eventi)
G1, G11, G1 neutra, F5, al 200% come nelle loro prove. Per ciascuna si calcolano **i rendimenti netti giornalieri e i pesi di ogni giorno**
con il codice delle loro prove, importato e non modificato: G1 `research/programma7/prima.py` e `revisione_g1n/nucleo.py`, G11
`research/programma7/tredicesima.py`, G1 neutra `research/programma7/ventiseiesima.py`, F5 `research/programma6/ventiquattresima.py` (pesi
del lunedì tenuti fino alla domenica). **Controllo di parità**: le settimane composte dai giorni devono stare entro 0,10 punti in media
assoluta dalle serie settimanali delle prove (`risultati_prima/settimane_G1.csv.gz`, `risultati_tredicesima/settimane_G11.csv.gz`,
`risultati_ventiseiesima/settimane_G1N.csv.gz`, `programma6/risultati_controllo_parita/settimane_F5.csv.gz`, vedi sotto); se una non ci sta, ci si
ferma e lo si scrive.
Periodo di sviluppo: dal primo giorno in cui esistono tutte e quattro al **31 dicembre 2024** (`research/src/vault.py`, `pannello_sviluppo`).

## Le misure del mercato (tutte con i dati fino a ieri, nell'universo di G1 del giorno)
* **distacco** = 1 − correlazione dei ranghi (Spearman) fra il funding dell'ultimo giorno e la media dei 7 giorni;
* **velocità** = 1 − correlazione dei ranghi fra la media dei 7 giorni di ieri e quella di 7 giorni prima;
* **dispersione** = scarto tipo fra le monete della media dei 7 giorni;
* **mercato**: rendimento del Bitcoin a 7 e a 30 giorni, volatilità del Bitcoin a 7 e a 30 giorni (rendimenti giornalieri, ×√365);
* **funding medio** dell'universo (media dei 7 giorni);
* **andamento proprio**: rendimento di ciascuna strategia nei 5 e nei 20 giorni prima.

## Le varianti (fissate prima)
La decisione si prende ogni giorno alle 00:00 UTC e vale per il giorno; per i primi 365 giorni si tiene F5.
* **A, la regola con il perché**: ogni giorno si calcolano i terzili di distacco e velocità sui 365 giorni prima (solo passato). Distacco nel
  terzo alto → **G11**; altrimenti velocità nel terzo alto → **G1**; velocità nel terzo basso → **F5**; altrimenti si resta sulla
  strategia del giorno prima (all'inizio F5). G1 neutra al posto di quella scelta quando il Bitcoin ha perso più del 15% nei 7 giorni.
* **B, il modello che impara (lineare)**: ogni primo del mese, su tutti i giorni prima, si stima per ciascuna strategia una regressione
  ridge (misure standardizzate con media e scarto dei soli giorni di stima, alfa 10) del rendimento del giorno dopo **meno la media delle
  quattro**; ogni giorno si sceglie quella con la previsione più alta, e si cambia solo se il guadagno previsto sulla strategia tenuta
  supera la spesa del cambio.
* **C, il modello che impara (alberi)**: come B con `sklearn.ensemble.HistGradientBoostingRegressor` (profondità 3, 200 alberi, passo
  0,05, `random_state=229`).

## Le spese del cambio
Il giorno in cui la strategia tenuta cambia da X a Y si toglie **0,07% × somma dei |peso di Y oggi − peso di X ieri|** (0,05% a mercato più
0,02% di scarto), oltre alle spese proprie della serie di Y (scelta prudente: un po' contate due volte). Sensibilità, non per scegliere:
spese doppie.

## I confronti (sugli stessi giorni)
F5 da sola; G11 da sola; le quattro a quote fisse (25% ciascuna, ribilanciate ogni giorno senza spese aggiuntive); **la scelta perfetta**
(ogni giorno la migliore del giorno, solo come tetto, mai come obiettivo); **la scelta a caso** con la stessa frequenza di cambio della
variante (200 giri, seme 229, stesse spese).

## Quando una variante passa (tutte, sul periodo di sviluppo; serie portata a settimane da lunedì a domenica)
1. l'esame di `research/programma6/asticella.esame` (probabilità da 0,80, ogni anno positivo, t robusto da 3; le tre varianti sono una
   famiglia nuova);
2. Sharpe (52 settimane) almeno **0,10 sopra** F5 da sola e sopra le quattro a quote fisse;
3. discesa più grande non più profonda di quella di F5 da sola;
4. anni negativi non più di quelli di F5 da sola;
5. Sharpe sopra il **95° percentile** della scelta a caso.

## Il periodo chiuso e gli ultimi giorni (richiesta del proprietario del 16 dicembre 2026)
Il proprietario ha chiesto di vedere cosa avrebbe scelto il selettore negli ultimi giorni. Per questo, **dopo** il calcolo sul periodo di
sviluppo e con **lo stesso codice senza cambiamenti**, il periodo chiuso si apre una volta sola per questa prova
(`vault.segna_apertura(229, ...)`, eccezione del proprietario come per le prove 205, 207 e 223), dal 1° gennaio 2025 all'ultimo giorno dei
dati. I risultati vanno in file `vault_`. Lì una variante regge se: rendimento composto almeno pari a quello di F5 da sola e a quello delle
quattro a quote fisse, discesa più grande non oltre 1,5 volte quella del periodo di sviluppo. Si scrive anche, per ogni variante, la
strategia scelta in ciascuno degli ultimi 10 giorni e il rendimento che ne viene.
**Nessun ritocco dopo aver visto il periodo chiuso**: un ritocco è una prova nuova, e si giudica solo in avanti. Prima di ogni decisione i
risultati vanno al proprietario.

## Cosa si scrive comunque (descrittivo)
Quota di giorni in ciascuna strategia, numero di cambi e spese dei cambi in punti l'anno, risultati per anno, quanto della distanza fra le
quattro a quote fisse e la scelta perfetta ogni variante recupera; per A, il rendimento medio di ciascuna strategia nei giorni di ciascun
terzile (per vedere se il perché regge).

## Cosa si consegna
`research/programma7/duecentoventinovesima.py` (e, se serve, `duecentoventinovesima_chiuso.py` per il periodo chiuso con lo stesso calcolo),
`RISULTATI_DUECENTOVENTINOVESIMA.md`, `risultati_duecentoventinovesima/` con `settimane_A.csv.gz`, `settimane_B.csv.gz`, `settimane_C.csv.gz`
(indice in giorni dall'epoca, colonna `netto`, solo il periodo di sviluppo), `giorni_A/B/C.csv.gz` e la tabella dei confronti; i file del
periodo chiuso con il nome che comincia per `vault_`. Libreria nuova: `scikit-learn` (se non è in `requirements-ricerca.txt`, lo si scrive).
A schermo al massimo 20 righe.

## Conto delle prove
Tre varianti (A, B, C), una famiglia nuova: «il selettore fra le strategie in corso».

## Chiuso prima del calcolo (16 dicembre 2026, dopo la verifica di strategy-researcher, prima di ogni risultato)
* **Il riferimento di F5 per la parità** è `programma6/risultati_controllo_parita/settimane_F5.csv.gz` (lo stesso di `prima.py`), non
  `programma6/risultati_ventiquattresima/settimane_F5.csv.gz` scritto prima: quel file non ha la correzione del funding del 23 ottobre
  (differenza media 0,24 punti a settimana, massimo 7,9). Con il riferimento corretto la parità di F5 è 0,0155 punti (G1 0,022, G11 0,031,
  G1 neutra 0,021): sta sotto 0,10.
* Settimana = somma dei netti giornalieri (come `prima.per_settimana`), non il composto.
* Le serie di A, B e C comprendono i primi 365 giorni con F5 tenuta; anni e discesa sono su tutto il periodo; accanto, solo da mostrare, i
  numeri dal giorno 365 in poi.
* F5 giornaliera: pesi del lunedì tenuti («compra e tieni») fino alla domenica, a somma settimanale esatta; le spese proprie stanno nel
  lunedì; per le spese del cambio si usano i pesi nominali del lunedì.
* A: «la strategia del giorno prima» è lo stato della regola; G1 neutra è solo un'uscita e non cambia lo stato. Terzo alto = sopra il taglio
  dei 2/3, terzo basso = sotto il taglio di 1/3, tagli sui 365 giorni prima.
* B e C: l'andamento proprio è quello della strategia stessa (5 e 20 giorni, composto), più le 8 misure del mercato; con le spese doppie
  raddoppia anche la soglia del cambio.
* Distanza recuperata = (variante − quote fisse) / (perfetta − quote fisse), sul rendimento annuo e sullo Sharpe.
* Periodo chiuso: composto e discesa sui giorni; nello sviluppo si salva anche la discesa giornaliera, per il tetto di 1,5 volte.
* L'esame conta le tre varianti nelle famiglie per correlazione, come la prova 228.
* Il 30 e il 31 dicembre 2024 stanno in una settimana incompleta: sono nei file giornalieri, non in quelli settimanali.
