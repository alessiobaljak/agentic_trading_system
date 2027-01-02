# Prova 81, ricerca nei dati del giorno: risultati (2 gennaio 2027)

Solo anni di ricerca, 2016-2020. Il 2021-2024 non è stato letto, nemmeno per contare. I numeri qui sotto sono scelti guardando questi stessi anni: **sono più belli del vero**. Quanto, è scritto nella parte sui segnali mescolati.

## Riepilogo
Trovate due cose, indipendenti fra loro (legame zero), congelate in tre ricette.

1. **La fine del mese.** Se la borsa americana è salita nel mese, negli ultimi due giorni prima della fine il dollaro scende contro euro, sterlina e franco, e nei sei giorni dopo risale. Se è scesa, il contrario. Regge in ogni anno, in 122 versioni su 126, e sparisce se si sposta la data.
2. **Le nove valute principali fra loro.** Chi è salito troppo, o è troppo comprato dai fondi, torna indietro; chi ha sondaggi economici migliori del previsto sale. È più debole e meno sicura della prima.

| | Ricetta 1: mese + fra valute | Ricetta 2: solo mese | Ricetta 3: solo fra valute |
|---|---|---|---|
| Rendimento netto l'anno | **53,8%** | **42,7%** | **25,5%** |
| 2016 / 2017 / 2018 / 2019 / 2020 | 43,7 / 96,3 / 57,9 / 37,5 / 39,8 | 31,2 / 70,3 / 35,4 / 36,7 / 42,6 | 16,7 / 40,9 / 50,7 / 16,2 / 7,8 |
| Discesa più grande (contando i minuti) | -11,4% (-11,9%) | -10,1% (-12,0%) | -13,0% (-16,0%) |
| Sharpe / t robusto | 2,95 / 6,4 | 2,52 / 5,3 | 1,63 / 3,6 |
| Mesi in guadagno su 100 | 85 | 78 | 70 |
| Operazioni | 1.395 | 389 | 400 |
| Guadagno medio per operazione, prima e dopo le spese (punti base della quota) | 48,8 / 43,1 | 37,7 / 35,2 | 141,1 / 128,1 |
| Differenza fra i prezzi doppia | 50,7% l'anno | 41,0% l'anno | 24,3% l'anno |
| Peggior perdita dentro un giorno | -4,4% | -5,5% | -5,0% |

L'esame del forex chiede il 2016-2024: qui non si può fare. Sui soli cinque anni: nessun anno in perdita e t sopra 3 in tutte e tre.

## La prova come è scritta
Terreno in `forex/ricerca/prova_081/REGOLE.md`: tutti i dati del giorno insieme, tenute da un giorno a tre mesi, ricerca libera sul 2016-2020, giudizio di altri sul 2021-2024, leva al massimo 5, discesa fino al 30%.

## Le ricette, per intero
Ogni giorno alle 16:10 di Londra si decide e si scambia a mercato. Conto da 10.000 $, taglie da 1.000 unità, somma delle quote al massimo 4,6 volte il conto.

**Blocco mese.** Euro, sterlina e franco contro dollaro, un terzo ciascuna. B = andamento dell'indice della borsa americana nel mese diviso 1%, tagliato a ±1 (da un punto in su la quota è piena).
* Terzultimo e penultimo giorno lavorativo di Londra del mese: quota = +B (borsa salita: si comprano le tre valute, si vende il dollaro). B va dalla fine del mese prima alla chiusura di ieri.
* Ultimo giorno del mese e primi cinque del mese dopo: quota = -B, cioè il contrario. L'ultimo giorno B arriva a ieri; poi è il mese intero appena finito.
* Gli altri giorni (62 su 100) niente.
* Leva 4,6, ridotta in proporzione quando la volatilità annua delle tre valute passa il 6%.

**Blocco fra valute.** Euro, sterlina, yen, franco, dollaro australiano, neozelandese e canadese, corona svedese e norvegese. Punteggio di ogni valuta = somma delle tre famiglie, normalizzata, più il modello:
* *fondi*: contro le posizioni nette di gestori e fondi veloci (distanza dalla media di 26 settimane divisa per la dispersione);
* *ritorno*: contro la distanza dalla media di 60 e 130 giorni, contro il movimento proprio di 63 giorni tolto il dollaro, contro la distanza dalla media di tre anni;
* *fiducia*: a favore di chi ha avuto sondaggi (fiducia, direttori d'acquisto) sopra il previsto, somma che si dimezza in 63 giorni;
* *modello*: retta con freno su trenta misure di solo prezzo; media di nove versioni (orizzonti di 5, 10 e 21 giorni, riallenate ogni 1, 3 e 6 mesi, il primo del mese, solo sul passato dal 2015; il peso di un giorno si dimezza in un anno).

Punteggio diviso per la volatilità, somma zero, lisciato (metà in 8 giorni), portato al rischio annuo voluto con le covarianze passate. Le quote per valuta diventano coppie con il minor valore aperto e i minori scambi.

* **Ricetta 1**: blocco mese a leva 4,6 + blocco fra valute a rischio 8% l'anno.
* **Ricetta 2**: solo blocco mese a leva 4,6.
* **Ricetta 3**: solo blocco fra valute a rischio 15% l'anno.

## Chi paga
* **Fine mese: si capisce.** Fondi pensione, assicurazioni e fondi europei tengono azioni americane con il cambio coperto. Se la borsa sale hanno più dollari da coprire e li vendono, quasi tutti negli ultimi giorni del mese e al cambio di riferimento delle 16:00 di Londra, senza badare al prezzo. Spingono il prezzo fuori posto e chi sta dall'altra parte viene pagato per riportarlo indietro. Nei dati si vedono le impronte giuste: l'effetto è forte su euro, sterlina, franco (e corone, zloty, fiorino), molto meno sullo yen; cresce con la grandezza del mese di borsa; è massimo entrando e uscendo alle 11-13 di New York; con due giorni di ritardo sparisce; con il mese di borsa nel calcolo, titoli, oro, petrolio e dollaro non aggiungono niente alla gamba prima (nella gamba dopo l'oro qualcosa aggiunge, t 2,9: non usato, non ha un motivo chiaro). Che siano proprio questi fondi è l'ipotesi più semplice, non una cosa misurata.
* **Fra valute: si capisce a metà.** Paga chi compra tardi quello che è già salito e chi sta nelle posizioni affollate. Per i sondaggi non si capisce bene: il peso imparato sul 2008-2015 è zero.

## Che cosa si muove nei dati
* Dopo le spese, le idee di un giorno non reggono: la previsione c'è (Sharpe prima delle spese 1,0-1,5), la differenza fra i prezzi la mangia tutta.
* Il calendario dice una cosa sola: la fine del mese. Metà mese, terzo venerdì, primo venerdì, riunioni delle banche centrali e giorni della settimana non danno più di quello che dà il caso.
* Fra le nove valute, nel 2016-2020 seguire il movimento (da 10 giorni a un anno) ha perso e andargli contro ha reso, da 60 giorni a tre anni.
* Due cose che sembravano buone sono state tolte perché il passato più lungo insegna il contrario: il dollaro che torna indietro a inizio mese per conto suo, e la continuazione dopo i grandi movimenti (viveva del marzo 2020).

## La stessa ricerca su segnali mescolati
| Che cosa | Vero | Mescolato |
|---|---|---|
| Fine mese con la borsa: 126 versioni (giorni prima, giorni dopo, scala, gruppo), la migliore | 2,36 | borsa di altri periodi, 3.000 giri: media 0,46, 95 su 100 sotto 1,36, massimo 2,04. Segno a caso, 3.000 giri: media 0,28, massimo 1,95. **Nessun giro arriva al vero** |
| Stessa cosa, media delle 126 versioni | 1,68 | media -0,04, massimo 1,53 |
| Stessa cosa, fine mese spostata da 4 a 17 giorni prima, la migliore | 2,36 | da -0,85 a 0,90 |
| Stessa cosa, versione scelta ogni anno solo sugli anni prima (2017-2020) | 2,22 | |
| Tutte le finestre di tredici date fisse, scelte in metà degli anni e misurate nell'altra: t medio delle 50 migliori | fine mese 0,7-0,9 | le altre dodici date fra -0,7 e 0,3 |
| **Ricerca larghissima** (5.040 finestre per tutte le condizioni e i gruppi, la migliore prima e la migliore dopo) | 1,82 | date finte, 200 giri: media **1,91**, 95 su 100 sotto 2,47 |
| Ricerca automatica fra valute (83 misure, le sei migliori insieme), scelta e misurata sugli stessi anni | 1,19 | valute scambiate, 100 giri: media **1,41** |
| Stessa cosa, scelta su metà anni e misurata sull'altra metà (media delle due) | 0,37 | 7 volte su 100 fa meglio; media -0,30 |
| Modello di solo prezzo com'è nelle ricette (fuori dagli anni di allenamento) | 0,84, quattro anni su cinque | valute scambiate, 150 giri: media -0,45, massimo 0,40 |

Come si legge. Chi cerca alla cieca fra migliaia di finestre trova numeri belli anche nel rumore: la fine del mese è credibile perché il motivo dice prima quale finestra, quale verso e quali valute, e lì il caso non ci arriva. Il blocco fra valute, scelto sugli stessi anni, vale circa quanto il caso: quello che resta di sicuro è il piccolo guadagno fuori dagli anni di scelta (Sharpe 0,4-0,8), non l'1,6 della ricetta 3.

**Attesa onesta**, da stima e non da misura: ricetta 2 fra un terzo e metà di quello che si vede qui, ricetta 3 meno della metà.

## Risultati per anno (punti di conto)
| Ricetta 1 | prezzo | differenza | scarto | notti incassate | notti pagate | netto composto | operazioni | mesi in guadagno | discesa |
|---|---|---|---|---|---|---|---|---|---|
| 2016 | 40,5 | -1,5 | -0,4 | 0,4 | -1,4 | 43,7 | 249 | 8 | -7,0 |
| 2017 | 72,0 | -2,0 | -0,4 | 0,8 | -2,0 | 96,3 | 259 | 12 | -4,8 |
| 2018 | 50,8 | -2,2 | -0,5 | 1,3 | -2,6 | 57,9 | 298 | 11 | -5,5 |
| 2019 | 36,8 | -2,1 | -0,5 | 1,7 | -3,0 | 37,5 | 287 | 10 | -8,0 |
| 2020 | 39,6 | -2,2 | -0,5 | 0,2 | -2,2 | 39,8 | 302 | 10 | -11,4 |
| **Ricetta 2** | | | | | | | | | |
| 2016 | 30,1 | -0,9 | -0,3 | 0,1 | -0,7 | 31,2 | 87 | 8 | -9,9 |
| 2017 | 55,8 | -1,1 | -0,3 | 0,5 | -0,7 | 70,3 | 74 | 11 | -5,4 |
| 2018 | 33,7 | -1,4 | -0,4 | 1,1 | -1,6 | 35,4 | 78 | 8 | -6,6 |
| 2019 | 34,6 | -1,5 | -0,4 | 1,7 | -2,2 | 36,7 | 72 | 10 | -5,9 |
| 2020 | 39,5 | -1,3 | -0,4 | 0,2 | -1,2 | 42,6 | 78 | 10 | -9,8 |
| **Ricetta 3** | | | | | | | | | |
| 2016 | 17,8 | -0,5 | -0,1 | 0,7 | -1,7 | 16,7 | 84 | 7 | -6,9 |
| 2017 | 38,4 | -0,7 | -0,1 | 0,8 | -3,3 | 40,9 | 74 | 10 | -5,3 |
| 2018 | 45,1 | -0,8 | -0,1 | 1,2 | -3,3 | 50,7 | 86 | 9 | -9,8 |
| 2019 | 18,8 | -0,6 | -0,1 | 1,2 | -3,2 | 16,2 | 85 | 8 | -13,0 |
| 2020 | 12,1 | -0,8 | -0,1 | 0,2 | -2,5 | 7,8 | 71 | 8 | -12,7 |

Pezzo per pezzo (rendimento l'anno, Sharpe):
| | 2016 - giugno 2018 | luglio 2018 - 2020 | senza 20 febbraio - 15 aprile 2020 |
|---|---|---|---|
| Ricetta 1 | 68,6%, 3,58 | 40,3%, 2,33 | 52,5%, 2,95 |
| Ricetta 2 | 51,3%, 2,97 | 34,6%, 2,09 | 40,7%, 2,48 |
| Ricetta 3 | 29,2%, 1,90 | 21,9%, 1,38 | 26,9%, 1,78 |

Per coppia e per valuta: ricetta 2 in guadagno su tutte e tre le coppie (sterlina 43% del guadagno, euro 30%, franco 27%); ogni suo guadagno passa dal dollaro. Ricetta 1: 29 coppie su 32, sul dollaro circa il 38% della quota per valuta. Ricetta 3: 28 su 31, nessuna valuta oltre il 18%.
Giorni da guardare (ricetta 1 / 2 / 3): 24 giugno 2016 0,0 / 0,0 / -1,1%; 7 ottobre 2016 -1,2 / 0,0 / -2,2%; 3 gennaio 2019 +1,2 / +1,4 / -0,1%. Il 15 gennaio 2015 e il 5 agosto 2024 sono fuori dagli anni letti.
Leva: media 2,7 / 1,3 / 3,4; massima 4,80 / 4,75 / 4,83.

## Sensibilità alle versioni vicine (nel conto vero, `controlli_5.py`)
* Ricetta 2, rendimento l'anno (base 42,7%): un giorno prima 36,5; tre giorni prima 39,9; dopo 3, 4, 6, 7 giorni 33,0, 38,9, 42,5, 36,4; scala 0,5% 43,4, scala 2% 41,0; calendario semplice 42,1; cinque valute europee 38,5; nove valute 32,5; euro e sterlina 47,5; solo la gamba prima della fine 19,0; con metà dollaro 38,5. Ogni anno in guadagno in tutte.
* Ricetta 2, ora di New York: 3:10 25,0; 7:10 34,0; 9:10 33,2; 11:10 42,4; 13:10 39,3; 15:10 35,0. Ritardo di un giorno 25,5; di due giorni -4,0 (le due gambe si girano contro).
* Ricetta 3 (base 25,5%): solo famiglie 28,1; solo modello 13,3 (2020 -0,6%); senza fondi 22,7; senza ritorno 25,9; senza fiducia 21,2; lisciature 22,1 e 27,7; altre memorie 23,2-25,1. Uno o due giorni di ritardo non cambiano niente.
* Ricetta 1 (base 53,8%): leva del mese 3 43,0; rischio fra valute 5% 50,2, 12% 57,7.

## Implementazione
Commit di partenza 0466106e. In `forex/ricerca/prova_081/`: `ricette.py` (le ricette), `base.py` (prezzi del giorno dai minuti), `conto.py` (conto e spese), `coppie_giuste.py` (da valute a coppie); ricerca: `lab.py`, `segnali.py`, `mese.py`, `esplora_1.py` ... `esplora_48.py`, `mescolati_1.py` ... `mescolati_4.py`; controlli: `controlli_1.py` ... `controlli_6.py`, `dentro_il_giorno.py`. Seme 81. Le ricette non hanno niente di casuale.
Per il giudizio: prima `python3 -m forex.ricerca.prova_081.base 2` (qualche minuto, facoltativo), poi `python3 -m forex.ricerca.prova_081.ricette N`.

Controlli fatti:
* **Niente futuro**: con i dati tagliati al 27 giugno 2019 e tutto rifatto da capo, i 904 giorni prima sono identici in tutte e tre le ricette.
* **A mano**: quattro operazioni della ricetta 2 rifatte dai minuti con un conto separato (due comprate, due vendute, euro e sterlina, con notti pagate e incassate): prezzo, spese e notti coincidono, a parte la base del conto del giorno.
* Somma delle operazioni uguale alla somma della serie.
* **Seconda fonte**: il blocco mese rifatto con i cambi ufficiali della Banca centrale europea (stessi anni, senza spese) dà Sharpe 2,20, ogni anno in guadagno; con i prezzi a un minuto alla stessa ora circa 2,24.

## Versioni provate
Registro `varianti.csv`: 15 famiglie di ricerca, una di versioni vicine, due righe di segnali mescolati, tre ricette. Circa 53.400 casi, quasi tutti correlazioni o finestre di calendario contate da un programma; circa 1.700 sono strategie con le spese. In più circa 7.200 giri su segnali mescolati.

## Anomalie e possibili errori
* Nella prima prova mescolata fra valute le misure erano spostate nel tempo: le misure lunghe, riportate indietro, contenevano prezzi futuri. Rifatta scambiando le valute; i numeri qui sono quelli giusti.
* In un giro della prova mescolata del fine mese le feste di Londra contavano due volte l'ultimo giorno: corretto e rifatto; le ricette non avevano quel difetto.
* Il modello di solo prezzo è sensibile all'anno da cui comincia a imparare: partendo dal 2014 invece che dal 2015 rende meno. Per questo dimentica in un anno.
* Trimestri: a fine trimestre tutte e due le gambe del mese sono più deboli (19 casi, non basta per decidere). Non usato.
* Scambi rimandati per mancanza di prezzo: 14 coppie-giorno nella ricetta 1, 3 nella 2, 5 nella 3 (26 dicembre 2016 e 30 novembre 2020). Il 30 novembre 2020 era proprio l'ultimo giorno del mese.
* Un comando è stato fermato dal blocco: dentro avevo messo anche la lettura del registro delle varianti di un'altra prova, per copiarne le colonne. Non è stato letto niente e non l'ho rifatto.

## Versioni non previste che proporrei (non eseguite)
* Blocco mese a metà leva a fine trimestre.
* Uscita della prima gamba alle 12:10 di Londra dell'ultimo giorno, prima del cambio di riferimento.
* Conto dentro la giornata intorno alle 16:00 di Londra a fine mese (è un altro terreno).

## Che cosa non è verificato
* Il 2021-2024 e tutto quello che viene dopo.
* La differenza fra i prezzi **proprio a fine mese alle 16:10 di Londra**: la tabella è una media di mese, giorno e ora. Con la spesa doppia la ricetta 2 resta al 41% l'anno.
* L'indice della borsa americana non è stato confrontato con una seconda fonte (già scritto nel README).
* Che i dati del 2021-2024 (borsa, sondaggi, posizioni) siano completi: il programma avvisa se trova vuoti lunghi.
* Salti enormi del franco come il 15 gennaio 2015: le ricette 1 e 2 possono essere vendute di franchi per 1,5 volte il conto.

## Domande aperte
Nessuna che cambi le ricette.

## Fatti per la scheda
* Le 16:00 di Londra sono le 12:00 di New York in 15-20 giorni l'anno; nel 2016-2020 ci cadono tutti gli ultimi giorni di ottobre e quello di marzo 2019 (2 gennaio 2027).
* Nel 2016-2020 l'ultimo giorno lavorativo di Londra non è l'ultimo feriale del mese due volte: 29 marzo 2018 e 28 agosto 2020 (2 gennaio 2027).
* Per fare segnali finti non si spostano nel tempo le misure lunghe: riportate indietro contengono prezzi futuri; si scambiano le valute (2 gennaio 2027).
