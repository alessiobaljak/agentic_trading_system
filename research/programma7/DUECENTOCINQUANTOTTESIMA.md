# Prova 258 (SG): lo stop del giorno e la vendita di metà, dentro la giornata

Regole della sessione principale del 18 dicembre 2026, **scritte prima di ogni calcolo** (dopo i risultati della prova 257, prima di
guardare qualunque numero sulle perdite dentro la giornata).

## Da dove viene
Il proprietario (18 dicembre 2026), dopo la prova 257: «devi trovare un modo per monetizzare di più queste strategie [...] perché non lo
facciamo con lo stop loss, che quando fa il 2 ci fermiamo? [...] ci sono stati giorni in cui eravamo sempre in negativo e potevamo
chiudere al 2 dove magari abbiamo chiuso al 4?». La prova 257 ha chiuso solo sui guadagni; nessuna prova del registro ha chiuso il conto
dentro la giornata su una perdita del giorno (le prove 158 e 174 hanno solo lo stop del conto vero a −35% dal massimo).

## Il motore, la giornata, i costi
Gli stessi della prova 257, con **tutti** i punti della sua sezione «Chiuso prima del calcolo» (1-15): G1, G11 e F5 al 300% ora per ora,
giorni fino al 29 dicembre 2024, ripartenza giusta dopo lo stop del conto vero, soglie guardate alle chiusure delle ore 0-22, chiusura a
mercato, riapertura alle 00:00 con le spese di apertura della strategia, funding con il pro rata dei motori. Il codice importa il motore di
`research/programma7/duecentocinquantasettesima.py` senza cambiarlo; i riferimenti senza regola sono quelli della 257.

## Le varianti (fisse)
* **A, stop del giorno a −2%** (il numero del proprietario): alla prima ora chiusa con il guadagno del giorno ≤ −2%, si chiude tutto a
  quella chiusura e si resta fermi fino alle 00:00;
* **B, −3%**; **C, −5%**: come A con un'altra soglia;
* **D, −2% e +5% insieme**: si chiude tutto alla prima delle due soglie toccata (in ordine di ora);
* **E, metà a +5%**: alla prima ora chiusa con il guadagno del giorno ≥ +5% si chiude **metà** di ogni posizione a mercato (costi sulla
  metà); l'altra metà resta fino alle 00:00; alle 00:00 si torna ai pesi pieni (spese di apertura sulla metà riaperta).
Lo stop del conto vero resta come nei motori; vince il primo evento in ordine di ora. Le soglie non si cambiano dopo i risultati.

## L'analisi giorno per giorno (si consegna comunque)
Per ogni strategia: quanti giorni toccano −2%, −3%, −5% a una chiusura oraria (ore 0-22); per quelli il guadagno medio di fine giorno, quanti
finiscono **sotto** la soglia (dove fermarsi avrebbe aiutato) e quanti **sopra** (dove si sarebbe venduto prima della risalita); la
scomposizione dell'effetto della regola A in punti (giorni sotto, giorni sopra, giorno dopo con la riapertura), come nella 257.

## Quando passa
Gli stessi quattro punti della prova 257, contro la stessa strategia senza la regola nello stesso motore: Sharpe dei giorni almeno 0,10
sopra e guadagno composto più alto; discesa più grande non più profonda; nessun anno negativo; l'esame in vigore
(`research/programma6/asticella.py`, `esame`). La differenza settimana per settimana (media, t con le settimane efficaci) da mostrare.

## Il periodo chiuso
Solo lo sviluppo (`research/VAULT.md`). Una variante che passa va dal revisore prima di aprire il periodo chiuso.

## Cosa si consegna
`research/programma7/duecentocinquantottesima.py`, `RISULTATI_DUECENTOCINQUANTOTTESIMA.md`, `risultati_duecentocinquantottesima/` con le
serie `giorni_<strategia>_<variante>.csv.gz` (colonne come nella 257) e la tabella delle perdite dentro la giornata. A schermo al massimo
20 righe. Ogni variante nel registro delle varianti (`research/trials/duecentocinquantottesima.csv`), anche fallita.

## Conto delle prove
15 varianti (5 regole × 3 strategie), nella stessa famiglia della prova 257 («chiudere il conto dentro la giornata»), che arriva a 27.
