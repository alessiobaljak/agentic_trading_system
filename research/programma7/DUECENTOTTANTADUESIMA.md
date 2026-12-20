# Prova 282 (FS): F5 con la tendenza, con lo stop controllato al minuto e un tetto per moneta

Regole della sessione principale del 20 dicembre 2026, **scritte prima di ogni calcolo**.

## Da dove viene
F5 con la tendenza dei 20 giorni (F5T, prova 278, variante T1_s) è nel paper dal 19 dicembre accanto a F5; il conto vero di gennaio eseguirà F5
(decisione del proprietario del 3 dicembre). Prima di poter proporre F5T per il demo o per il conto vero, la revisione della 278
(`audits/reports/2026-12-19-PROVA278.md`) chiede due cose:
* **lo stop al minuto (problema Alto)**: il motore controlla lo stop del conto vero (−35% dal massimo) sulle chiusure orarie, il conto vero lo controlla
  ogni minuto sul prezzo mark (`bot/portafoglio/demo_binance.py`, `OGNI_CONTROLLO_STOP_S = 60`); sul periodo chiuso uno stop in più il 2 settembre 2026,
  e il risultato scende da circa +3.414% a circa +2.440% (stima della revisione, non il motore);
* **un tetto per moneta (problema Medio)**: una moneta arriva all'82,8% del capitale al lunedì (ATOM, 20 aprile 2026) e fino al 99,5% a metà settimana;
  il bot rifiuta tutta la decisione se una moneta supera il 90%.
Qui si misurano tutte e due le cose sul periodo di sviluppo, con il motore e non con una stima.

## Le strategie e il motore
F5 e F5T **al 300%** con lo stop del conto vero, dal motore della prova 278 (`research/programma7/duecentosettantottesima.py`, con le sue chiusure; motore
orario della 257, `periodi_F5` e `simula`), copiato nel file della prova. Senza le due novità il motore deve ridare
`risultati_duecentosettantottesima/giorni_F5_T1_s.csv.gz` e la base di F5 della 257 (capitale finale entro
lo 0,1%).

## Lo stop al minuto
Per ogni ora del motore si calcola un **valore prudente** del conto: ogni moneta al suo prezzo peggiore dell'ora (il minimo per le comprate, il massimo per
le vendute, dalle candele a 1 ora). Se il valore prudente non arriva alla soglia dello stop, lo stop di quell'ora non può scattare al minuto e il motore
resta com'è. Se ci arriva, per quel giorno si leggono le candele **a 1 minuto del prezzo mark** di tutte le monete tenute
(data.binance.vision, `futures/um/daily/markPriceKlines/<SIMBOLO>/1m`, solo i giorni che servono, solo con script, file in una cartella della prova) e il conto
si segue minuto per minuto con la chiusura di ogni minuto: lo stop scatta alla prima chiusura di minuto sotto la soglia, la chiusura è a mercato a quel
prezzo con i costi di sempre, poi la ripartenza come nel motore. Se per un giorno a rischio mancano le candele a 1 minuto di una moneta con più del 5% del
peso, quel giorno si tiene il controllo orario e si conta (si scrive quanti giorni e quanto peso).

## Il tetto per moneta
Al lunedì, dopo il filtro e il 300%, nessuna moneta può pesare più di `c` del capitale: la parte sopra `c` si ridistribuisce sulle altre monete dello
stesso lato in proporzione al loro peso, ripetendo finché nessuna supera `c`; se il lato non ha abbastanza monete per farlo, la parte che resta sta in
contanti. Il tetto vale solo al lunedì (a metà settimana i pesi si muovono con i prezzi, come nel bot).

## Le varianti
* **A**: F5T con lo stop al minuto, senza tetto;
* **B**: F5T con lo stop al minuto e il tetto `c` = 50%;
* **C**: F5T con lo stop al minuto e il tetto `c` = 30%;
* **R** (riferimento, non è una variante): F5 com'è con lo stop al minuto.
3 varianti. Le stesse quattro serie anche con lo stop orario (come la 278), accanto, per misurare quanto cambia lo stop al minuto.

## Cosa si misura (sul 2021-2024 e sul 2022-2024)
Per ognuna: composto e guadagno l'anno, ogni anno, Sharpe dei giorni, discesa più grande (al minuto dove letto, se no oraria), stop scattati, peso massimo
di una moneta al lunedì e in settimana, spese l'anno, differenza settimanale contro F5 con lo stop al minuto (media e t con le settimane efficaci).

## Quando passa
Per la variante con il tetto (B o C) che si proporrebbe per il demo: sul 2022-2024, contro F5 con lo stop al minuto, (1) composto più alto e più alto in
almeno 2 anni su 3; (2) Sharpe non più basso; (3) discesa non più profonda di oltre 3 punti; (4) l'esame in vigore (`asticella.esame`) con le 3 varianti nel
conto e nessun anno negativo; (5) almeno il 70% del vantaggio di A su F5 (il tetto non deve togliere la parte grossa). Il punto dei giorni in perdita della
275 non si usa qui: la prova misura l'esecuzione, non il filtro. Se passano B e C, si propone quella con il tetto più basso.

## Il periodo chiuso
Solo lo sviluppo, fino al 31 dicembre 2024 (`research/VAULT.md`). Il periodo chiuso è stato aperto per la prova 278; questa è un'altra prova: una sua
apertura la decide il proprietario.

## Cosa si consegna
`research/programma7/duecentottantaduesima.py`, `RISULTATI_DUECENTOTTANTADUESIMA.md`, `risultati_duecentottantaduesima/` con
`giorni_F5T_<variante>.csv.gz` e `research/trials/duecentottantaduesima.csv`. A schermo al massimo 20 righe.

## Conto delle prove
3 varianti, nella famiglia della 275 («la tendenza del prezzo come filtro delle scelte del funding»).

## Chiuso prima del calcolo (verifica di strategy-researcher, 20 dicembre 2026; letture della sessione principale)
Si accettano **tutte le 17 proposte** di `verifica_duecentottantaduesima.md`, così come sono scritte lì (quel file fa parte delle regole). Le risposte alle
quattro domande aperte, tutte come proposto:
1. Il filtro dei giorni a rischio usa il **massimo per eccesso** (le comprate al loro massimo dell'ora, le vendute al minimo) e un **margine del 3%** sulla
   soglia, con il minimo e il massimo del giorno dal pannello per le monete senza candele a 1 ora, e il controllo che ogni stop orario cada in un giorno a
   rischio.
2. Nei giorni letti al minuto il controllo al minuto **sostituisce** quello orario: uno stop orario non confermato dal prezzo mark non scatta, e si conta.
3. Il punto 5 dei criteri è sul rendimento composto del 2022-2024, `(B − R)/(A − R)`; nell'esame le candidate sono B e C insieme.
4. I file del mark a 1 minuto vanno in `research/programma7/risultati_duecentottantaduesima/mark_1m/`, ignorata da git (riga aggiunta a `.gitignore`).

## Correzione dei limiti dopo la prima passata (20 dicembre 2026, prima di ogni calcolo dei rendimenti)
La prima passata, senza scaricare niente e senza calcolare rendimenti, ha trovato **405 giorni a rischio** e circa **18.012 file** del mark a 1 minuto
(limiti scritti 150 e 1.800; F5 tiene circa 44 monete a settimana). Il filtro resta com'è (è il limite sicuro chiesto dalla revisione). **I limiti salgono
a 450 giorni e 20.000 file**, anche durante il calcolo (giorni nuovi dopo uno stop diverso); oltre, ci si ferma di nuovo. Per non riempire il disco: ogni
file si scarica, se ne tengono solo le chiusure del minuto delle monete e dei giorni che servono in un archivio compatto della prova (in `mark_1m/`,
ignorata da git), e lo zip si cancella subito. Nel valore al minuto si sottraggono le spese di apertura della settimana, come fa il motore (lettura del
ricercatore, accettata: va nel verso prudente).

## Il periodo chiuso, per richiesta del proprietario (20 dicembre 2026, prima di aprirlo)
Il proprietario: «aggiungi alla simulazione anche F5 con tendenza e tetto» (la simulazione dal 2021 a oggi con 1.000 e 10.000 USDT, il guadagno reinvestito e
lo stop che chiude tutto). Il periodo chiuso si apre **una volta sola** per la prova 282, **dopo** la revisione in corso sullo sviluppo (se la revisione chiede
correzioni al programma, si fanno prima di aprire). Cosa si calcola, scritto prima: le stesse quattro serie (R, A, B, C) con lo stop al minuto sul prezzo mark,
con il codice della prova senza cambiarlo, dal 4 gennaio 2021 (lo stato dello stop e della banda viene dal passato) e lette dal 30 dicembre 2024 al 13
dicembre 2026 con il capitale riportato a 1; stessi limiti dei file del mark (450 giorni a rischio e 20.000 file in tutto, oltre ci si ferma). Per ognuna: 2025
e 2026 separati, composto, Sharpe, discesa al minuto, stop, peso massimo di una moneta. Nessuna decisione: i numeri al proprietario. Il programma
`duecentottantaduesima_chiuso.py` si controlla prima sullo sviluppo (deve ridare le quattro serie della prova) e legge il periodo chiuso solo dopo che
l'apertura è scritta (`vault._deve_essere_aperto(282)`).

## Dopo la revisione, prima di aprire il periodo chiuso (20 dicembre 2026)
Revisione PASS tecnico per C e B (`audits/reports/2026-12-20-PROVA282.md`), con due problemi Medi sullo stop un po' più largo di quello del bot. Prima
dell'apertura si decide così:
1. **I file giornalieri del mark che mancano** su data.binance.vision si prendono dai file mensili dello stesso archivio (la revisione: identici dove ci
   sono tutti e due, 153 confronti). È un completamento dei dati, non una regola nuova; vale sul chiuso e, accanto, sullo sviluppo.
2. **Accanto**, solo da mostrare, la versione con **lo stop come il bot**: il massimo del conto stimato per eccesso anche nei giorni non letti al minuto, le
   monete senza candele a 1 ora che partono dalla chiusura del giorno prima, il funding nel valore. Sullo sviluppo deve ridare i numeri della revisione per C
   (+2.334/+2.348% sul 2022-2024).
La versione della prova (codice com'è, con il punto 1) resta quella principale; le due si scrivono una accanto all'altra.

## Correzione dei limiti sul periodo chiuso (20 dicembre 2026, prima di ogni rendimento del chiuso)
La prima passata del chiuso si è fermata prima di calcolare: **572 giorni a rischio in tutto (167 nel chiuso) e 26.461 file**, oltre i 450 e 20.000 contati
su sviluppo e chiuso insieme (la versione «come il bot» aggiunge giorni suoi). I file dello sviluppo sono già nell'archivio compatto: il limite serviva a
non scaricare troppo. **I limiti diventano 650 giorni e 30.000 file in tutto**, e al più 12.000 file nuovi da scaricare; oltre, ci si ferma di nuovo.
