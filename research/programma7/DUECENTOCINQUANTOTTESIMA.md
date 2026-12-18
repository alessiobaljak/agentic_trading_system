# Prova 258 (SG): le soglie dentro la giornata cercate sui dati (stop del giorno, presa di guadagno, uscita dal picco)

Regole della sessione principale del 18 dicembre 2026, **scritte prima di ogni calcolo**. Sostituiscono la prima stesura della stessa mattina
(commit f14c87f: cinque soglie fisse), riscritta prima di vedere qualunque numero: il proprietario non vuole soglie scelte da lui.

## Da dove viene
Il proprietario (18 dicembre 2026), dopo la prova 257: «devi trovare un modo per monetizzare di più queste strategie [...] perché non lo
facciamo con lo stop loss», e poi: «non è che io propongo il tuo 2% [...] voglio che analizzi tutti i giorni di tutte le strategie, giorno
per giorno [...] il numero esatto lo devi trovare tu, sia nello stop sia nei take profit [...] trova il numero corretto per [...] rendere
queste strategie più profittevoli». Una soglia cercata fra migliaia sembra sempre buona sui giorni su cui la si cerca: per sapere se è
vera, **la si sceglie sugli anni prima e la si prova sull'anno dopo** (in avanti, un anno alla volta).

## Le strategie, il motore, la giornata, i costi
G1, G11, F5 e **G1 neutra** (le strategie del paper e del demo che tengono posizioni ogni giorno; gli eventi no, non tengono un portafoglio)
al 300%, nel motore orario della prova 257 con **tutti** i punti della sua sezione «Chiuso prima del calcolo» (1-15): giorni fino al 29
dicembre 2024, ripartenza giusta dopo lo stop del conto vero, soglie guardate alle chiusure delle ore 0-22 (un bot che controlla ogni
ora), chiusura a mercato, riapertura alle 00:00 con le spese di apertura della strategia, funding con il pro rata dei motori. G1 neutra
entra come G11 (i suoi pesi di ogni giorno nel motore della 158, da `research/programma7/ventiseiesima.py`); se non si può senza cambiare
il motore, si salta e si scrive perché. Il codice importa il motore di `research/programma7/duecentocinquantasettesima.py` senza cambiarlo.

## Le regole cercate (le griglie sono fisse)
Dopo ogni chiusura il conto resta fermo fino alle 00:00 e poi riapre i pesi della strategia, come nella 257.
* **Stop e presa di guadagno insieme**: stop del giorno S = nessuno, oppure da 0,50% a 8,00% a passi di 0,25 (si chiude alla prima ora
  chiusa con guadagno del giorno ≤ −S); presa di guadagno T = nessuna, oppure da 1,00% a 12,00% a passi di 0,25 (si chiude alla prima ora
  chiusa con guadagno ≥ +T); vince la prima toccata. 32 × 46 = 1.472 coppie (con «nessuno, nessuna», che è la strategia senza regola).
* **Uscita dal picco**: quando il guadagno del giorno ha toccato almeno A a una chiusura oraria, si chiude alla prima chiusura che sta R
  sotto la più alta del giorno (l'ora che fa il massimo non chiude); A da 1,0% a 8,0% a passi di 0,5, R da 0,50% a 5,00% a passi di 0,25:
  15 × 19 = 285 coppie.
In tutto 1.757 regole per strategia, 7.028 con le quattro strategie.

## Come si sceglie (fisso)
Su un gruppo di anni, per ogni strategia e per ognuna delle due griglie, si sceglie la regola con il **guadagno composto più alto**, purché
la discesa più grande (alle chiusure orarie) non sia più profonda di quella della strategia senza regola sugli stessi anni. Per non
prendere un picco isolato, il guadagno di ogni regola è la media del logaritmo del guadagno composto sulla regola e sulle vicine della
griglia (le 8 intorno, quelle che esistono); a parità vince la regola più lontana da «nessuna regola» meno, cioè la più semplice: la soglia
più larga.

## La prova in avanti (decide)
Per ogni anno Y fra 2022, 2023 e 2024: la regola scelta sui giorni dal 4 gennaio 2021 al 31 dicembre di Y−1 si applica a Y. Il motore gira
sui giorni interi, cambiando regola ogni 1° gennaio. Le tre annate messe in fila (2022-2024) sono la serie in avanti di ogni strategia e di
ogni griglia: 8 serie.

## Quando passa (sulla serie in avanti 2022-2024, contro la stessa strategia senza regola sugli stessi giorni e nello stesso motore)
1. guadagno composto più alto **e** Sharpe dei giorni (annualizzato) almeno 0,10 sopra;
2. discesa più grande non più profonda;
3. nessun anno negativo;
4. l'esame in vigore (`research/programma6/asticella.py`, `esame`) sulle 8 serie in avanti, nella famiglia della prova 257.
Si scrive anche la differenza settimana per settimana contro la strategia senza regola (media, t con le settimane efficaci).

## Cosa si mostra (non decide)
* **I numeri che trova la ricerca su tutto il 2021-2024**: per ogni strategia la regola migliore di ogni griglia, le prime 10, e la mappa
  del guadagno sulla griglia S × T (per vedere se il buono è una zona larga o un punto solo);
* le regole scelte anno per anno nella prova in avanti (se cambiano molto da un anno all'altro, il numero «esatto» non esiste);
* **l'analisi di tutti i giorni**: per ogni strategia e ogni livello da −8% a +12% a passi di 0,5: quanti giorni lo toccano a una chiusura
  oraria, quanti poi finiscono oltre il livello (la giornata continua) e quanti tornano indietro, e il guadagno medio di fine giorno; per
  −5, −3, −2, +3, +5, +7 anche secondo l'ora del primo tocco (0-5, 6-11, 12-17, 18-22 UTC).

## Il periodo chiuso
Solo lo sviluppo (`research/VAULT.md`). Una regola che passa va dal revisore; poi il periodo chiuso si apre una volta sola, con la regola
scelta su tutto il 2021-2024 e lo stesso codice.

## Cosa si consegna
`research/programma7/duecentocinquantottesima.py`, `RISULTATI_DUECENTOCINQUANTOTTESIMA.md`, `risultati_duecentocinquantottesima/` con le 8
serie in avanti (`giorni_avanti_<strategia>_<griglia>.csv.gz`, colonne come nella 257), le mappe delle griglie e le tabelle dell'analisi dei
giorni. Ogni regola provata (le 7.028 sul 2021-2024 e quelle di ogni scelta anno per anno) è una riga del registro delle varianti
`research/trials/duecentocinquantottesima.csv`: strategia, griglia, soglie, periodo, guadagno composto, Sharpe, discesa. A schermo al
massimo 20 righe.

## Conto delle prove
7.028 regole cercate; la scelta in avanti tiene conto della ricerca, e nel conto delle prove entrano le 8 serie in avanti, nella famiglia
della prova 257 («chiudere il conto dentro la giornata»).

## Il periodo chiuso, aperto per decisione del proprietario (18 dicembre 2026, prima di aprirlo)
Il proprietario, dopo i risultati: «Perché F5 non basta per esame? Apri per tutte 2025 e 2026 e prima di qualsiasi decisione scrivi».
Nessuna delle 8 serie in avanti ha passato l'esame; il periodo chiuso si apre lo stesso, **una volta sola**, per sua scelta (come le prove
205 e 229). Cosa si calcola, scritto prima:
* per ognuna delle 4 strategie e delle 2 griglie, **la regola scelta su tutto il 2021-2024** con la procedura scritta sopra («Come si
  sceglie»), senza guardare il 2025-2026; le 8 regole si scrivono nel rapporto prima del calcolo sul periodo chiuso;
* la stessa regola, fissa, sui giorni dal 30 dicembre 2024 (primo lunedì dopo lo sviluppo) all'ultimo giorno con le candele a 1 ora per tutte le
  monete del motore, con lo stesso motore orario pieno (stop del conto vero compreso), contro la stessa strategia senza regola sugli stessi
  giorni;
* si scrivono, per le 8: guadagno composto, Sharpe dei giorni, discesa più grande, ogni anno (2025 e 2026 fin dove arrivano i dati), quante
  volte la regola è scattata, la differenza settimana per settimana (media e t con le settimane efficaci);
* nessuna decisione: i numeri vanno al proprietario prima di qualunque passo (paper compreso).
Il programma `duecentocinquantottesima_chiuso.py` si scrive e si controlla **prima** dell'apertura: sui giorni dello sviluppo deve ridare le
regole scelte e i numeri del 2021-2024 già scritti; solo dopo la sessione principale scrive l'apertura (`vault.segna_apertura(258, ...)`) e lo
si lancia una volta.
