# Prova 272 (TS): presa di guadagno e stop su ogni moneta di G1, dalle candele di ogni giorno

Regole della sessione principale del 19 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
Il proprietario, 19 dicembre 2026: «non ti ho chiesto di prevedere il massimo di ogni giorno... ti ho chiesto tu sai dal 2021 ad oggi quale è stato il
massimo ed il minimo di ogni giorno tipo candle stick per G1 per ogni moneta in modo tale da capire se un TP e SL avrebbero senso, ma per farlo devi sapere
il max e min che si sono raggiunti ogni gg prima della chiusura». Le prove 257, 258 e 271 hanno guardato il **conto intero**; nessuna prova ha messo una
presa di guadagno e uno stop **su ogni moneta** di G1 (le prove 58 e 60 li avevano su operazioni in giornata di un'altra strategia).

## Le candele di ogni moneta (si consegnano comunque)
G1 al 300% nel motore orario della prova 257 (punti 1-15 della sua sezione «Chiuso prima del calcolo»), giorni dal 4 gennaio 2021 al 29 dicembre 2024.
Per ogni giorno e ogni moneta tenuta da G1: lato e peso alle 00:00; dalle candele a 1 ora della moneta, rispetto al prezzo delle 00:00, **il massimo, il
minimo e la chiusura del giorno**, e l'ora del massimo e del minimo; nel verso della posizione: **il guadagno più alto toccato** (per una comprata il
massimo, per una venduta il minimo) e **la perdita più grande toccata**. Riassunto: per ogni livello da 1% a 20% quante posizioni lo toccano a favore e
contro, e per quelle la chiusura media; il guadagno medio lasciato fra il punto più alto a favore e la chiusura.

## Le regole provate (griglia fissa, su ogni moneta)
* Presa di guadagno TP = nessuna, oppure 2, 3, 4, 5, 7, 10, 15% a favore dal prezzo delle 00:00; stop SL = nessuno, oppure 2, 3, 4, 5, 7, 10, 15% contro.
  8 × 8 = 64 coppie (con «nessuna, nessuno», che è G1 com'è).
* Una moneta che tocca TP o SL in un'ora (massimo o minimo della candela a 1 ora) si chiude a quel prezzo: **lo stop** a mercato con lo scarto di METODO più
  lo 0,05% (nei cali il prezzo salta), **la presa di guadagno** con un ordine limite (0,02%, scarto 0). Se nella stessa ora si toccano tutte e due, vale lo
  stop (la lettura peggiore). La moneta chiusa resta ferma fino alle 00:00, poi torna ai pesi di G1 con le spese di apertura della strategia. Il resto del
  conto non cambia. Lo stop del conto vero resta come nel motore.

## Come si sceglie e la prova in avanti (come la 258)
Su un gruppo di anni si sceglie la coppia con il guadagno composto più alto (media del logaritmo sulla coppia e le sue vicine della griglia), purché la
discesa più grande non sia più profonda di G1 com'è sugli stessi anni; a parità la più larga. Per ogni anno Y fra 2022, 2023, 2024 la coppia scelta sui
giorni dal 4 gennaio 2021 al 31 dicembre di Y−1 si applica a Y. Si scrivono anche la coppia migliore su tutto il 2021-2024 e la mappa delle 64.

## Quando passa (sulla serie in avanti 2022-2024, contro G1 com'è nello stesso motore)
1. Sharpe dei giorni almeno 0,10 sopra e guadagno composto più alto; 2. discesa non più profonda; 3. nessun anno negativo; 4. l'esame in vigore
(`research/programma6/asticella.py`, `esame`), nella famiglia della 257.

## Il periodo chiuso
Solo lo sviluppo (`research/VAULT.md`); le candele del 2025-2026 sono chiuse (si aprono solo con una regola che passa, o per decisione del proprietario).

## Cosa si consegna
`research/programma7/duecentosettantaduesima.py`, `RISULTATI_DUECENTOSETTANTADUESIMA.md`, `risultati_duecentosettantaduesima/` con **le candele delle
posizioni** (`candele_posizioni_G1.csv.gz`: giorno, moneta, lato, peso, massimo, minimo, chiusura, ore), la mappa, `giorni_avanti_TS.csv.gz` (colonne
della 257); ogni coppia nel registro delle varianti. A schermo al massimo 20 righe.

## Conto delle prove
64 coppie cercate; nel conto entra la serie in avanti (come la 258).
