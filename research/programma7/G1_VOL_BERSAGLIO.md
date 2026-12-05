# Prova 173 (numero proposto, la sessione principale controlla che sia libero) — G1 con la volatilità a bersaglio

Regole scritte il 5 dicembre 2026 alle 01:50 da strategy-improver, **prima di ogni calcolo** (nessun risultato guardato). Idea del
proprietario del 5 dicembre («modelli matematici, adjusting for volatility»). La esegue strategy-improver con le regole qui; il giudizio
lo dà backtest-auditor. Non spegne e non sostituisce niente: G1 sul demo e nel paper restano come sono; la variante vive solo nella ricerca.

## Già provato?
* **Prova 42 (F6)**: stessa idea di Moreira e Muir (2017) su **F5** (settimanale), esposizione 0,30/σ con σ delle 13 settimane prima, al massimo 2:
  Sharpe 1,71 contro 1,93 di F5, 2021 +65,9% contro +122,6%: «tenere meno nelle settimane agitate toglie a F5 le sue settimane migliori».
* **Prova 155** (freno con il DVOL, rango sopra l'80%): discesa −30,1% → −21,6% ma Sharpe e rendimento non migliorano (corretto 0,51). **Prova 92**
  (clima): discesa uguale, −5 punti l'anno. **Prova 158**: leva ×1,5 e ×2, stesso Sharpe. **Prova 88**: G1 neutra al beta, stesso Sharpe.
* **Non provato**: la volatilità a bersaglio sulla serie **giornaliera di G1** (volatilità recente dei rendimenti di G1 stessa, non del
  mercato e non di un indice), con la banda sui passi di esposizione e le spese ricalcolate. Quindi si prova, sapendo che la 42 e la 155
  sono un precedente sfavorevole (lo dico prima, non cambia le regole).

## Cosa cambia (una sola cosa)
Le scelte delle monete e i pesi di G1 non si toccano (`W` di `prima.py`, come nelle prove 155 e 158). Ogni giorno D il peso di G1 si moltiplica
per un fattore **m(D)** noto a mezzanotte: `W_variante(D) = m(D) × W(D)`.

## La stima della volatilità (scelta e motivata prima)
* Serie usata: i **rendimenti giornalieri netti di G1 non scalata** (m = 1, con spese e funding, come nel riferimento), **solo i giorni
  D−20 … D−1** (20 giorni, scarto tipo con ddof = 1), moltiplicati per √365 (anno di 365 giorni come nelle prove 155 e 158).
* **Una sola finestra: 20 giorni.** Motivo: Moreira e Muir (2017) usano la varianza realizzata del mese prima, calcolata sui giorni; la
  volatilità delle crypto si raggruppa nel tempo e 60 giorni reagirebbero tardi. Non si prova anche 60.
* Si usa la serie di G1 non scalata (non quella della variante) perché la serie della variante dipende dall'esposizione scelta e farebbe un giro
  vizioso; è anche la scelta di Moreira e Muir (volatilità del fattore non gestito).
* Primi 20 giorni dal 4 gennaio 2021: nessuna stima, **m = 1**. **Tutti i confronti si fanno dal ventunesimo giorno in avanti** (primo giorno
  con m calcolato), con G1 sugli stessi giorni.

## Il bersaglio
* Fisso e tondo, scritto prima: **A = 25%** di volatilità annua, **B = 20%**. Motivo: G1 sul passato ha volatilità 27,5% (prova 120,
  `RISULTATI_PRIMA.md`: già pubblicata, non la ricalcolo per scegliere): con 25% si riduce solo quando il mercato è più agitato della media
  di G1; con 20% anche quando è nella media. Nessun bersaglio dal «primo anno» (userebbe numeri che vedo solo calcolando).
* `m(D) = clip( arrotondato a 0,1 ( bersaglio / σ(D) ) , 0,3 , 1,0 )` con σ(D) la volatilità annua dei 20 giorni.
* **Tetto 1,0**: la somma dei pesi di G1 è già 2,0, il limite del conto vero e del demo (`bot/portafoglio/conto_vero.py`, `LEVA` 5 e
  `SOMMA_PESI_MASSIMA` 2,0). Il fattore non sale mai sopra 1: nei giorni calmi la variante resta uguale a G1, non va oltre. **Conseguenza dichiarata**:
  la variante può solo togliere esposizione, mai aggiungerne; non può avere più rendimento di G1 per mezzo della leva.
* **Minimo 0,3** per non restare quasi fuori mercato; **passi da 0,1** perché il fattore cambia solo se la stima si sposta almeno di mezzo passo
  (così non si ricalcolano tutti i pesi ogni giorno e le spese non esplodono).

## Le spese
* Pesi `m(D) × W(D)` passati a `te.conto` e `cs.spese_a_limite` (ordine limite 0,02% dove l'ora lo permette, poi mercato 0,05%; scarto 0,01%
  su BTC, ETH e SOL, 0,02% sulle altre; confermati il 7 novembre): il cambio di esposizione paga le spese come ogni variazione di peso.
  Niente scorciatoie. Il funding si ricalcola sulla matrice nuova.
* Si scrivono le spese annue di G1 e delle due varianti, e quante giornate hanno m diverso da 1.

## Varianti (fissate, al massimo 2; nessun'altra dopo i risultati)
* **A**: 20 giorni, bersaglio 25%. **B**: 20 giorni, bersaglio 20%. Riferimento: G1 non scalata, stessi giorni. Contano 2 prove.

## Il controllo di parità (prima di ogni altra cosa)
Con m = 1 il conto di oggi coincide con `risultati_prima/giorni_G1.csv.gz` su lordo, funding, giro e monete entro 1e-12 fino al 29 settembre 2026
(regola della prova 155; le spese del riferimento differiscono per le candele a 1 ora). Se non coincide, ci si ferma e lo si scrive.

## L'esame
1. L'esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7, decisione del 27 novembre; `asticella.esame` con la V simmetrica, le settimane
   efficaci e il t robusto): netto positivo, ogni anno positivo (2021 e 2026 parziali compresi), t robusto almeno 3, probabilità che non sia fortuna
   almeno 0,80. Calcolati come nella prova 155 (`corretto_famiglie`, settimane da lunedì); si scrive anche il numero di `asticella.esame` se la
   funzione si chiama su queste serie, altrimenti si dice perché no.
2. Il confronto con G1 sugli stessi giorni e settimane: Sharpe (giornaliero e sulle settimane), rendimento annuo, volatilità, **discesa massima**,
   **peggior anno** (rendimento annualizzato medio dell'anno solare, come `per_anno` delle prove 155 e 158), giorno peggiore, spese annue.
3. In più, per dire «migliore di G1» (non è parte dell'esame): Sharpe sopra G1 **sia giornaliero sia sulle settimane**, e differenza giornaliera con G1
   a t semplice almeno 2 (come nella 155) **e** discesa massima più bassa. Una variante che non batte G1 nello Sharpe ma taglia la discesa si scrive
   com'è (è il caso della 155); non si dà nessun giudizio sulla credibilità.
4. Sensibilità descrittive, non varianti: con un giorno di ritardo in più nella stima (finestra D−21 … D−2); quota di giorni con m < 1 per anno;
   rendimento di G1 nei giorni con m < 1 contro gli altri.

## Cosa si consegna
`research/programma7/g1_vol_bersaglio.py`, serie in `research/programma7/risultati_g1_vol_bersaglio/`, rapporto `RISULTATI_G1_VOL_BERSAGLIO.md`,
registro delle varianti in `research/trials/g1_vol_bersaglio.csv` (anche fallite; mai troncato), nota nel diario di `MIGLIORARE_G1.md`, riga in
`research/miglioramenti/LOG.md`. Non si tocca `research/REGISTRO.md`. Nessun vault per data. A schermo al massimo 20 righe.

regole scritte alle 01:50

## Correzione del controllo di parità, 5 dicembre (poco dopo le 01:50), dopo il primo lancio e **prima di vedere un solo numero delle varianti**
Il primo lancio ha eseguito solo il controllo di parità e si è fermato: il riferimento `giorni_G1.csv.gz` (prova 120) non coincide più con G1
ricalcolato oggi (lordo fino a 0,014 al giorno, 1.205 giorni di spese diverse). Causa nota e scritta: il commit 732047e8 del 27 novembre ha cambiato
il motore della ricerca (funding vero dopo il 31 ottobre, contratti che non sono monete fuori dal pannello, simboli rilanciati divisi); dichiarato
lì: «G1 della prova 57 Sharpe 1,9815 → 1,9846». Non è un errore della prova 173. La parità con il file vecchio quindi **non blocca più**; resta come
controllo che si scrive (differenze per anno, giorni diversi, Sharpe di G1 oggi contro quello del riferimento, atteso entro circa 0,05). Il riferimento
per le varianti è **G1 ricalcolato oggi con m = 1 sullo stesso pannello e le stesse spese** (come già scritto al punto 3 della 158). Nessun parametro
delle varianti cambia. Il lancio fermato è nel registro `research/trials/g1_vol_bersaglio.csv` (riga `G1_parita`, «NON ok»).
