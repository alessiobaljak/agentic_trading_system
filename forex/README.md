# Forex: la scheda del mercato

Area «forex», sessione «trading forex», aperta il 1° gennaio 2027. Regole: `REGOLE_COMUNI.md` (valgono tutte), `AREE.md` (qui si scrive solo in `forex/`, `dashboard/app/components/forex/`, `ops/aree/forex/`). **Questa è la scheda dei fatti dell'area** (`REGOLE_COMUNI.md`, sezione 4): la leggono sempre chi scrive e chi calcola. Ogni riga deve superare una domanda: «sarebbe vero anche se non avessimo mai provato nessuna strategia?». Mai rendimenti, mai il nome o il numero di una prova. Chi calcola propone al massimo tre righe a fine lavoro; le scrive la sessione principale, con la data.

**La regola di pietra** (il proprietario, 29 dicembre 2026; testo intero in `REGOLE_COMUNI.md`, sezione 4): **OGNI STRATEGIA È INDIPENDENTE**. Per il forex: una strategia nuova si scrive e si prova senza vedere né gli anni né i
risultati delle altre, nemmeno di crypto e azioni; vede prima il **2016-2024** (calcolo, esame, revisore); solo se passa vede il **2025-2026**, una volta sola, con lo stesso codice e il criterio scritto prima; solo se passa anche quello va nel **paper**. L'ordine non si salta.

## I file dell'area
| File | Cosa tiene |
|---|---|
| `STATO.md` | il progetto in corso e i prossimi passi |
| `REGISTRO.md` | tutte le prove, numerate da 1; non si tronca mai |
| `VAULT.md`, `INCARICHI.md` | i due periodi; gli incarichi fissi agli agenti |
| `leve_di_profitto.md`, `da_fare_proprietario.md`, `backlog.md` | le idee in ordine di guadagno atteso; cosa serve da lui; difetti e cose da fare |
| `ricerca/` | strumenti comuni, tabelle delle spese, una cartella `prova_NNN/` per prova |
| `paper/`, `insieme/`, `miglioramenti/`, `revisioni/` | i conti finti; il regista; il miglioratore; i rapporti dei revisori |

## Il mercato
* **48 coppie** (`ricerca/coppie.py`): 7 principali, 21 incroci fra le valute più scambiate, 6 scandinave, 11 emergenti (lira turca, rand, peso messicano, fiorino, zloty, corona ceca), 2 con Singapore, Hong Kong. Tre hanno il cambio fisso o quasi (`LEGATE`).
* **Il gruppo di coppie si decide prima** e la regola si giudica su tutto il gruppo. Mai scegliere la coppia migliore dopo.
* **Tutte le coppie si provano** (il proprietario, 1° gennaio 2027: «usare tutti i tipi di pair e monete»). Una regola che si può scrivere per ogni coppia si calcola su tutte le 48: il gruppo deciso prima, le altre, e ogni coppia da sola. Una coppia da sola passa solo se supera l'esame contando nella probabilità **tutte** le coppie provate.
* Conto: **10.000 $ per strategia**; leva scritta nelle regole, al massimo 5 volte (somma dei valori in dollari di tutte le posizioni aperte, divisa per il conto **quando si apre**; se dopo una perdita sale oltre 5 non si taglia, ma si scrive il massimo raggiunto). Il 25 dicembre non è nel calendario: un'operazione di quel giorno si somma al giorno dopo. Anno = 260 giorni di scambi.

## Gli orari (ora del posto; cambiano con l'ora legale di ciascuno, che non scatta lo stesso giorno)
| Cosa | Quando |
|---|---|
| Settimana | da domenica 17:00 a venerdì 17:00 di New York |
| Giorno di scambio | dalle 17:00 alle 17:00 di New York: lì si contano gli interessi della notte |
| Notte tripla | mercoledì alle 17:00; **giovedì** per USDCAD e USDTRY (si regolano in un giorno) |
| Piazze più attive | Tokyo 9-15, Londra 8-16, New York 8-17; Londra e New York insieme è l'ora che costa meno |
| Cambi di riferimento | Tokyo 9:55, Banca centrale europea 14:15 di Francoforte, Londra 16:00 |
| Dati americani | quasi tutti alle 8:30 di New York, altri alle 10:00; l'occupazione privata (un mercoledì al mese) alle 8:15 |
| Dati britannici | dal 2020 alle 7:00 di Londra, prima alle 9:30 (da controllare sul calendario quando una regola scambia a quell'ora) |
| Banca centrale europea | decisione alle 13:45 di Francoforte fino a giugno 2022, alle 14:15 da luglio 2022 |

## Le spese vere (per le prove): `ricerca/spese.py`, sempre accese
| Voce | Valore | Fonte |
|---|---|---|
| Differenza fra acquisto e vendita | tabella per coppia, mese, giorno della settimana e ora di New York (`ricerca/differenze.csv`): `differenza(coppia, istanti)`. Ogni giro di andata e ritorno ne paga una intera, **all'ora in cui si compra** | **misurata** sugli archivi tick di HistData, che hanno tutti e due i prezzi: un mese a campione per anno (due nel 2020: marzo vale per marzo e aprile, agosto per il resto), mai sotto la mediana degli anni; **USDTRY ed EURTRY mese per mese**. Fra le 16:55 e le 17:00 di New York la funzione aggiunge 0,01% (28 coppie principali e incroci) o 0,054% (le altre). Sono prezzi **all'ingrosso**: la funzione aggiunge già la commissione qui sotto |
| Scarto di ogni ordine a mercato o a stop | 0,002% fra valute principali, 0,01% se c'è un'emergente: `scarto(coppia)` | stima prudente, da confermare nel paper |
| Notizie forti e salti | entro 5 minuti da un dato forte o da una riunione di banca centrale: differenza del mercato e scarto **per 3**, la commissione no: `differenza(coppia, istanti, forti)` | stima prudente |
| Interessi della notte | `notte(coppia, giorni, lato)`: differenza fra i due tassi ufficiali, meno il margine dell'intermediario in **tutti e due** i versi: 0,75% l'anno; 2% corona ceca, fiorino, rand, peso e zloty; 4% lira turca | tassi: Banca dei regolamenti internazionali e Banca centrale europea (`ricerca/tassi.csv`); margini: OANDA, «Financing fees», letta il 1° gennaio 2027 con una ricerca (peso e zloty a 2% per prudenza nostra) |
| Commissione dell'intermediario | **0,007% per ogni giro** di andata e ritorno, **già dentro** `differenza`; non si triplica mai | **listino vero**: Dukascopy Bank, Ginevra, 35 dollari per milione a ogni ordine (33 da 5.000 dollari sul conto, 30 da 10.000), [pagina](https://www.dukascopy.com/swiss/english/forex/forex_trading_accounts/commission-policy/) letta il 2 gennaio 2027. Le prove 1-41 usavano 0,010%, stima dalle quotazioni di Swissquote, e la triplicavano con le notizie: rifatte, `ricerca/controllo_spese/` |

* **Lira turca**: dal 2018 il tasso fuori dalla Turchia è stato spesso molto più alto di quello ufficiale (in certi giorni del 2019 oltre il 100%). Con il tasso ufficiale, chi è **venduto** in lire paga troppo poco. Una regola che vende lire (compra USDTRY o EURTRY) riporta anche il conto con l'interesse pagato più alto di 20 punti; se cambia l'esito, si scrive in cima.
* Singapore non ha un tasso ufficiale: stima (tasso americano meno 0,75 punti).
* Gli interessi sui contanti fermi del conto non si contano, né a favore né contro.
* **Ordini in attesa**: un ordine a limite è eseguito quando il prezzo del lato giusto (d'acquisto per chi compra, di vendita per chi vende) supera il livello di almeno lo scarto, e si paga il livello; un ordine a stop si riempie al livello più lo scarto, o all'apertura del minuto se il prezzo ha saltato. Se nello stesso minuto si toccano stop e obiettivo, vale lo stop.

### Quanto è grande una candela rispetto alla spesa
`ricerca/candele_spese.csv` (rifatto con `ricerca/candele_spese.py`): ampiezza mediana, dal minimo al massimo, di una candela fra le 8 e le 17 di Londra, divisa per la spesa di un giro intero. Serve per il conto a mente di chi scambia in giornata; non dice niente su chi guadagna.
| Coppia | Spesa di un giro | 5 minuti | 15 minuti | 1 ora | 4 ore |
|---|---|---|---|---|---|
| EURUSD | 0,014% | 2,8 | 5,0 | 10,5 | 17,7 |
| GBPUSD | 0,018% | 2,8 | 5,1 | 10,6 | 17,9 |
| GBPJPY | 0,023% | 2,5 | 4,5 | 9,2 | 15,7 |
| USDJPY | 0,016% | 2,4 | 4,3 | 8,9 | 15,0 |
| USDZAR | 0,070% | 1,3 | 2,4 | 5,0 | 8,4 |
| EURTRY | 0,097% | 0,7 | 1,3 | 2,7 | 4,5 |

## I dati
| Dato | Da dove | Note |
|---|---|---|
| Prezzi a un minuto 2016-2024 | HistData, `ricerca/scarica.py`, letti con `ricerca/dati.py` | è il prezzo di **vendita**: chi compra paga `prezzo × (1 + differenza)` |
| Prezzi di acquisto e vendita a ogni scambio | HistData, archivi tick, mese per mese (fino a 100 MB l'uno) | solo se la prova ne ha bisogno, pochi mesi |
| Tassi ufficiali | Banca dei regolamenti internazionali, Banca centrale europea, FRED | lo yen alla fonte manca da aprile 2001 a febbraio 2006 e da aprile 2013 a settembre 2016 (`tassi.csv` è già riempito dal 2016); `spese.tassi()` li sposta di un giorno: nessuno sguardo avanti |
| Posizioni dei grandi operatori | CFTC, `publicreporting.cftc.gov` (gratis, senza chiave) | fotografia del martedì, **pubblicata il venerdì alle 15:30** di New York. Il dollaro neozelandese manca quasi sempre nel 2000-2005 e l'australiano ha buchi nel 2000-2002. Nelle settimane di festa il rapporto porta la data del lunedì: si sceglie per data, non cercando il martedì. In ritardo: dicembre 2018 - 8 marzo 2019 e 31 gennaio - 21 marzo 2023 (1° gennaio 2027) |
| Decisioni delle banche centrali 2016-2024 | `ricerca/banche_centrali.csv` (banca, data, ora locale, pagina): Stati Uniti, area euro, Inghilterra, Giappone, Australia, Svizzera, Svezia, Norvegia; 542 riunioni programmate e tenute (tolta quella americana del 18 marzo 2020, cancellata) | date controllate a campione; le ore di Australia, Svizzera, Svezia e Norvegia no. **Il Giappone non ha un'ora fissa**: fino al 2 gennaio 2027 il file diceva 11:00 per tutte, sbagliato; ora 57 ore su 72 sono misurate sul dollaro-yen (`ricerca/ora_giappone.py`, solo ampiezza; mediana 11:56 di Tokyo) e 15 stimate alle 11:50, scritto nella colonna `nota`. La decisione inglese del settembre 2022 è del 22, non del 15 (rinviata; corretta il 2 gennaio 2027). Canada e Nuova Zelanda da qui rifiutano la richiesta. Nell'ora dopo l'annuncio la valuta si muove oltre il doppio del normale in 68 casi su 100 (1° gennaio 2027) |
| Cambi giornalieri dal 1999 | Banca centrale europea, `eurofxref-hist.zip`: un prezzo di mezzo al giorno, 14:15 di Francoforte, contro euro (le coppie si ricavano) | contro HistData nel 2013-2015 la mediana dello scarto è sotto 0,05% e 99 casi su 100 stanno sotto 0,12%. Solo per segnali lenti; spese non misurate prima del 2016. Un file intero contiene anche il 2025-2026: si taglia appena letto (1° gennaio 2027) |
| Indici di borsa giornalieri | Yahoo, `query1.finance.yahoo.com/v8/finance/chart/<simbolo>`, gratis (tabella dei simboli in `ricerca/prova_031/INDICI.csv`) | 15 valute su 16 dal 2015; Danimarca dal 19 dicembre 2016 (9 giorni in quell’anno); mancano Polonia, Ungheria e Cechia. Non confrontati con una seconda fonte (1° gennaio 2027) |
| Volumi dei contratti a termine sulle valute | Yahoo (`6E=F`, `6B=F`, `6J=F`, `6A=F`, `6C=F`) | **non usarli**: dal 2017 circa 63 giorni su 100 sono di un contratto quasi fermo; `6S=F` e `6N=F` non mostrano il difetto. Quelli giusti (tutte le scadenze) stanno alla borsa di Chicago o da Databento, con registrazione; costo non verificato (1° gennaio 2027) |
| Petrolio e oro a un minuto | HistData: `BCOUSD` (Brent) e `XAUUSD`, 2016-2024 completi, ora giusta con `scarica.ora_vera` (`ricerca/prova_038/controllo_brent.csv`) | `WTIUSD` finisce il 1° dicembre 2023 e il 2024 non si scarica. Pausa: oro 17-18, Brent 17-20 di New York (1° gennaio 2027) |
| Seconda fonte dei prezzi a un minuto | archivio pubblico di FXCM, `candledata.fxcorporate.com/m1/COPPIA/ANNO/SETTIMANA.csv.gz`, vendita e acquisto, ora di Greenwich, gratis e senza registrazione (`ricerca/seconda_fonte.py`) | 25 fra principali e incroci più la lira contro dollaro. **Conferma i prezzi di HistData**: 2023 intero su 28 coppie e due settimane l'anno 2016-2024 su quattro coppie, stesso orologio, distanza mediana fra 0 e 1,2 punti base. Riempie le ore che mancavano nel 2023 sulle 28 (da 793 ore mancanti a 48 sull'euro); **le frasi sui buchi del 2023 qui sotto valgono per le altre 20 coppie e per le prove fino alla 68**, che si rifanno identiche con `FOREX_PREZZI=prima` (2 gennaio 2027) |
| Calendario economico con previsto e pubblicato | copia pubblica di Forex Factory, `huggingface.co/datasets/Ehsanrs2/Forex_Factory_Calendar`, 2007 - 7 aprile 2025 | l'ora è persa in un terzo delle righe: si usa il giorno, «ora di Teheran più 1 ora»; occupati americani e canadesi uguali al primo pubblicato in 20 casi su 20; inflazione di Canada, area euro, Regno Unito e Svizzera uguale all'ente in 20 casi su 20; in Giappone l'inflazione di Tokyo e quella nazionale escono in giorni diversi; contiene anche le decisioni straordinarie sui tassi (marzo 2020): chi entra prima di una riunione deve toglierle, perché non si conoscevano; l'ampiezza del prezzo da sola non prova il giorno (2 gennaio 2027) |
| Esportazioni per paese e merce; prezzi mensili delle merci | Nazioni Unite, `comtradeapi.un.org/public/v1/preview`; FRED, serie del Fondo monetario | gratis e senza chiave; i prezzi mensili sono completi da dicembre 2010 a novembre 2024; mancano latte e platino (2 gennaio 2027) |
| Aste dei titoli del Tesoro americano | `api.fiscaldata.treasury.gov`, `auctions_query` | gratis e senza chiave; 1.021 aste di titoli a cedola nel 2015-2024 (2 gennaio 2027) |
| Indice della borsa americana a un minuto | HistData `SPXUSD`, 2016-2024 (`ricerca/prova_051/scarica_indice.py`) | ora giusta, la stessa delle coppie (legame al minuto con il dollaro australiano contro yen massimo a ritardo zero ogni anno; quello con dollaro-yen invece cambia: 0,4 nel 2016-2019, zero nel 2021, negativo nel 2022-2023); nel 2023 solo 140 giorni quasi pieni, negli altri anni 229-251. Non confrontato con una seconda fonte (2 gennaio 2027) |
| Altre borse, petrolio e oro a un minuto | HistData `JPXJPY`, `GRXEUR`, `UKXGBP`, `AUXAUD`, `HKXHKD`, `BCOUSD`, `XAUUSD`, `SPXUSD`, 2013-2024 (`ricerca/prova_089/scarica_guide.py`) | ogni anno c'è; Hong Kong comincia alle 9:15 e l'Australia alle 9:50 locali (contratti a termine); in `SPXUSD` i minuti di chiusura sono spesso più ampi di quello di apertura: l'orologio si controlla con il legame al minuto con le valute, non col minuto più agitato. Da non usare: giapponese nel 2022 e inglese nel 2017 (legame fuori posto nelle settimane fra i due cambi d'ora) |
| Cambio fissato dalla Cina | ente dei cambi cinese, `safe.gov.cn`, gratis (`ricerca/prova_052/scarica_fixing.py`) | 242-244 giorni l'anno dal 2015; `chinamoney.com.cn` rifiuta dopo poche richieste (2 gennaio 2027) |
| Prezzi al consumo | Banca dei regolamenti internazionali, `WS_LONG_CPI` (gratis, file intero) | Australia e Nuova Zelanda ripetono il valore del trimestre nei suoi tre mesi: prendere il mese da solo guarda avanti. Sono i valori di oggi, non quelli pubblicati allora (1° gennaio 2027) |
| Prezzi di adesso | Swissquote, quotazioni pubbliche con i due prezzi | per il paper |
| Dukascopy | il sito da qui non risponde o dice «troppe richieste» | non contarci; c'è la copia qui sotto |
| Offerte in acquisto e in vendita con le quantità | copia pubblica di Dukascopy, `huggingface.co/datasets/vessel888/dukascopy-ticks`, senza registrazione (`ricerca/offerte.py`, ridotta al minuto) | euro-dollaro, sterlina-dollaro, oro e argento 2016-2024; dollaro-yen fino a ottobre 2022; franco e australiano incompleti. Sono offerte di un solo intermediario, non scambi. L'ora coincide con i nostri minuti (legame al minuto 0,97-0,99 a ritardo zero, 2016-2020); nel 2020 i nostri prezzi sono gli stessi. Il sito rallenta dopo poche decine di file: uno ogni 4 secondi |
| Quote giornaliere dei fondi quotati | iShares, ProShares, State Street; indirizzi in `ricerca/prova_087/REGOLE.md` | **da iShares non si scarica più con programmi**: le condizioni d'uso di BlackRock (`blackrock.com/corporate/compliance/terms-and-conditions`) vietano robot e altri mezzi automatici senza permesso (letto il 2 gennaio 2027, dopo la prova 87). Le condizioni di State Street non hanno una clausola così; quelle di ProShares non sono state lette |
| Notizie giapponesi sui cambi, volatilità attesa | MINKABU, `fx.minkabu.jp` | **non si scarica**: condizioni d'uso, articolo 7, punti 18 e 19 |
| Posizioni aperte dei risparmiatori giapponesi | borsa finanziaria di Tokyo, `tfx.co.jp`, un file al giorno dal 2005 (`ricerca/prova_091/scarica_tokyo.py`) | gratis, dati storici offerti per lo scarico; i numeri non si ripubblicano |

**Difetti noti dei prezzi** (`ricerca/controllo_dati.py`, tabella `ricerca/controllo_dati.csv`):
* **L'ora**: la fonte dichiara «New York senza ora legale», ma non è vero. Misurato con l'apertura della domenica, la chiusura del venerdì e i dati delle 8:30: fino al 2018 segue l'ora legale di New York, dal 2019 quella di Londra meno 5 ore. `scarica.ora_vera` la corregge; i file salvati e `dati.py` sono in **ora di Greenwich**. Chi scarica altro da HistData usa la stessa funzione.
* **L'ora, controllo indipendente** (`ricerca/orologio_bce.py`, tabella `ricerca/orologio_bce.csv`, 1° gennaio 2027): contro il cambio ufficiale della Banca centrale europea, tutte le coppie dal 2013 al 2024 e nove dal 2000 al 2012. Ora giusta entro 10 minuti in 1.306 controlli su 1.332; gli altri sono quasi tutti cambi legati (Danimarca, Hong Kong, Cechia 2016-2017), che non si muovono abbastanza da dirlo.
* **Il lato del prezzo cambia nel 2009** (revisore, 1° gennaio 2027, `revisioni/2027-01-01-prove-028-029.md`): dal 2000 ad aprile 2009 i minuti di HistData sono il prezzo di **acquisto**, da giugno 2009 quello di vendita. Anche negli archivi degli scambi le due colonne sono invertite: `scarica.differenze` fino al 2009 prende la larghezza senza segno (2 gennaio 2027). Per gli ordini a mercato non cambia niente (si paga comunque una differenza a giro); protezioni, obiettivi e ordini a limite prima di giugno 2009 vanno guardati sull'altro lato. Differenza vera alle 16:00 di New York, senza ricarico, sulle nove coppie col dollaro: 4,4 punti base nel 2000-2003, 4,0 nel 2004-2012.
* **La differenza di una volta era molto più larga**: dollaro-yen nelle ore di Tokyo, senza commissione, da 3,4 a 4,7 punti base nel 2000-2008, da 2,0 a 3,7 nel 2009-2014, contro 0,5-1,25 di media nel 2016-2024 (un mese per anno, 2 gennaio 2027). Marzo e aprile 2002 non hanno giovedì né venerdì.
* **Gli anni prima del 2016 non si usano per giudicare** (il proprietario, 2 gennaio 2027): solo storia per i segnali.
* **Anni 2000-2012**: il 2000 comincia il 30 maggio; fino al 2002 la domenica apre alle 19:00 di New York e fino al 2006 il venerdì finisce verso le 16:30; nel 2004-2005 ci sono prezzi sparsi di sabato (`dati.pulisci` li toglie, `scarica.controlla_ora` invece si ferma anche se l'ora è giusta); dollaro neozelandese dal 2005, corone svedese e norvegese dal 2008, australiano quasi vuoto nel 2000; EURUSD senza prezzi dal pomeriggio del 12 al 17 agosto 2003.
* **Buchi del 2023**: dal 20 febbraio al 28 luglio manca circa **metà** dei minuti fra le 6 e le 20 di New York (il 13% dei minuti dell'anno), in ore diverse da coppia a coppia, anche negli archivi degli scambi. Una protezione toccata in un buco non si vede. Un'ora che manca non si riempie: se manca il prezzo del segnale o dell'entrata, quel giorno non si entra; se manca quello dell'uscita, si esce al primo prezzo dopo. Il numero dei giorni saltati si scrive nei risultati.
* **Settimana mancante**: dal 20 al 24 febbraio 2017 non ci sono prezzi per lira turca, rand, peso, EURPLN, USDPLN, USDHUF e USDCZK. GBPCAD manca il 3 e 4 gennaio 2019.
* **EURHUF**: dal 2019 non ha prezzi fra mezzanotte e le 2 di New York. Le coppie meno scambiate (EURHUF, EURDKK, EURCZK, USDHKD, USDTRY) hanno molti minuti vuoti nelle ore calme: contare i giorni saltati.
* **Giorni quasi vuoti su tutte le coppie**: 26 dicembre 2016, 30 novembre 2020, 31 maggio 2021, 7 aprile 2023 (e il 25 dicembre).
* Mancano un'ora la domenica di fine marzo e, nel 2024, una di fine ottobre. Le feste hanno pochi minuti: `giorni()` scarta i giorni con meno di 60 minuti e ha la colonna `minuti`.
* Nel 2023, fra le 3 e le 12 di New York, alla fine di una candela di 1, 2 o 4 ore il prezzo manca per oltre 5 minuti da 6 a 16 volte su 100; negli altri anni quasi mai (1° gennaio 2027).
* Fine mese (1° gennaio 2027): 16 ultimi giorni del mese su 108 hanno una riunione di banca centrale (11 del Giappone); nel 2023, a fine mese, il prezzo delle 16:00 di Londra manca per oltre 5 minuti in circa 20 casi su 100.
* Nel 2023, sulle 28 coppie principali e incroci, sono incomplete o mancanti circa 10 candele di 1 ora su 100 e 23 di 4 ore su 100 fra quelle che finiscono dalle 19 alle 13 di New York; negli altri anni meno di 1 su 100 (1° gennaio 2027).
* Chi entra a mercato alla fine di una candela di ore cade spesso in un'ora con la spesa per 3: 7:00 e 12:00 di Londra, 10:00 e 14:00 di New York (1° gennaio 2027).
* Incroci (1° gennaio 2027): fra le otto valute più scambiate il prezzo dell'incrocio e quello ricavato dalle coppie col dollaro differiscono in mediana di 0,005% e in 99 casi su 100 di meno di 0,055% (2014-2024).
* Nel 2023 solo 142 giorni hanno per tutte le sette principali sia il prezzo prima delle 15:00 del giorno prima sia quello delle 8:14 di New York (1° gennaio 2027).
* Da luglio 2022 la banca centrale europea annuncia alle 14:15 di Francoforte, di norma le 8:15 di New York: chi entra alle 8:20 sta sul bordo della finestra con la spesa per 3 (1° gennaio 2027).
* In 124 giorni su 2.336 (116 nel 2023) almeno una delle nove coppie col dollaro non ha prezzi fra le 11:30 e le 11:59 di New York (1° gennaio 2027).
* Cambi legati, 2016-2024 (1° gennaio 2027): EURDKK e USDHKD costano 1,4-2,9 punti base a giro (mediane annue, ore 9, 16 e 19 di New York). I tassi ufficiali di euro e Danimarca differiscono al più di 0,65 punti: con il margine di 0,75% l'interesse si paga in tutti e due i versi.
* Ultimi giorni del mese senza prezzi: il 30 novembre 2020 e il 31 maggio 2021 alle 16:00 di New York l'ultimo prezzo delle coppie col dollaro è di 16 ore prima o più; nel 2023, all'ultimo giorno di diversi mesi, manca da 1 a 3 ore (1° gennaio 2027).
* `tassi.csv` comincia il 28 dicembre 2015: per un conto a parte sul 2015 (per esempio il 15 gennaio) `spese.notte` non ha i tassi (1° gennaio 2027).
* Novembre 2024: i venerdì 1, 8 e 15 finiscono alle 15:59 di Greenwich per una parte delle coppie (2 gennaio 2027).
* Nel 2023 l'ultimo prezzo prima delle 15:00 di New York del venerdì è più vecchio di 30 minuti in 529 coppie-venerdì su 2.448; negli altri anni al massimo 46 (2 gennaio 2027).
* Un buco può andare dal venerdì al lunedì (EURHUF, 19-22 maggio 2023): anche chi chiude in giornata può ritrovarsi con una notte da pagare (1° gennaio 2027).
* Nel 2023 mancano spesso anche il venerdì fra le 15 e le 16 e la domenica fra le 18 e le 19 di New York (642 e 411 coppie-settimana su 2.544); in quelle ore EURHUF, EURTRY e USDTRY non hanno prezzi in molte settimane di tutti gli anni (1° gennaio 2027).
* Nelle settimane in cui l'ora legale di New York e di Londra non coincide, le 3:00 di New York sono le 7:00 di Londra: lì la spesa va per 3 (1° gennaio 2027).
* Nel 2023 mancano spesso, anche dal lunedì al giovedì, i prezzi fra le 16 e le 17 di New York: un'uscita fissata alle 16:40 paga la notte circa 19 volte su 100. Lo stesso alle 11:50 di Londra: il primo prezzo arriva alle 12:00, dove la spesa va per 3 (1° gennaio 2027).
* Il 10 marzo 2023 più coppie principali non hanno prezzi dalle 16:00 di New York fino alla domenica sera: un'uscita che slitta per un buco può dare un guadagno finto, quindi le uscite slittate si contano a parte (2 gennaio 2027).
* Le 15:00 di Tokyo, con l'ora legale britannica, sono le 7:00 di Londra: dal 2020 la spesa va per 3 (1° gennaio 2027).
* **Anni 2013-2015**: prezzi di tutte le 48 coppie già scaricati, orologio controllato (144 file su 144; dati americani alle 8:30 anche nelle settimane fra i due cambi d'ora). Le spese non sono misurate prima del 2016: servono a insegnare o a dare storia a un segnale, non a giudicare.
* Manca la candela prima (meno di 15 minuti presenti per ora) nel 2,0% delle candele di 4 ore che cominciano fra le 21 e le 13 di New York e nel 4,2% di quelle di 1 ora, su 48 coppie nel 2016-2024. EURDKK ha tante ore quasi vuote che 1.000 ore di fila ne contengono spesso meno di 720 valide (1° gennaio 2027).
* USDHUF dal 2020 non ha prezzi fra le 16 e le 17 di New York (1° gennaio 2027).
* ZARJPY non ha quasi prezzi dal 1° al 3 settembre 2021 (1° gennaio 2027).
* `dati.pulisci` toglie i prezzi isolati che si staccano oltre il 2% e tornano indietro; un salto vero resta.

## Le scelte fisse: se le regole di una prova non dicono altro, vale questo (1° gennaio 2027)
* **Differenza**: una volta sola per giro, dentro i prezzi, all'ora in cui si compra (non metà e metà: i prezzi sono di vendita). Chi compra a mercato paga `prezzo × (1 + differenza)`, chi vende riceve `prezzo`. Un livello di chi compra è un prezzo d'acquisto; in prezzo di vendita vale `livello / (1 + differenza)`.
* **Protezione e obiettivo**: di chi ha comprato si guardano sul prezzo di vendita, di chi ha venduto sul prezzo d'acquisto. Nel minuto dell'entrata vale la protezione, non l'obiettivo. Se il minuto apre già oltre la protezione si esce all'apertura.
* **Niente acquisti in attesa fra le 16:55 e le 18:00 di New York**: in quella fascia un ordine a limite di chi compra, o la chiusura a limite di chi ha venduto, non si considera eseguito. Il prezzo d'acquisto lì è ricostruito male: da 21 a 40 esecuzioni su 100 sarebbero finte (misurato sugli scambi veri).
* **Un segnale o un filtro non usa la tabella delle differenze** (contiene anche anni futuri, serve alle spese). Unica eccezione: il prezzo di mezzo, `prezzo × (1 + differenza/2)`, che serve quando un segnale è misurato vicino alle 17:00 di New York o alla riapertura della domenica.
* **Leva e perdita nel giorno**: accanto alla discesa si scrive la perdita peggiore **dentro** il giorno, minuto per minuto, non solo alle 17:00. Movimenti da ricordare contro il giorno prima: sterlina-yen −15,6% (24 giugno 2016), dollaro-lira +20,2% (10 agosto 2018) e −16,7% (21 dicembre 2021), dollaro-peso +13,4% (9 novembre 2016). Una coppia sola a 5 volte il conto lo azzererebbe.
* **Ore in cui la spesa va per 3**, ogni giorno, per 5 minuti (non abbiamo un calendario dei dati economici; per le banche centrali c'è `ricerca/banche_centrali.csv`): 8:30, 10:00 e 14:00 di New York; 7:00 (dal 2020), 9:30 (prima) e 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte.
* **Prezzo mancante**: si entra solo se c'è entro 5 minuti (30 per le candele di ore); si esce al primo prezzo dopo, e se nel frattempo passano le 17:00 di New York si conta la notte.
* **Candele di ore**: cominciano dalle 17:00 di New York; valgono con almeno 15 minuti presenti per ogni ora.
* **Guadagno in dollari**: il guadagno nasce nella seconda valuta e si converte al cambio del momento in cui si conta (l'uscita dell'operazione, o la sera per una posizione aperta). Fino alla prova 56 si usava il cambio del giorno prima: sulle coppie con il dollaro davanti dà un po' di più a chi è comprato e un po' di meno a chi è venduto, circa il quadrato del movimento del giorno (prova 45, 2 gennaio 2027). Posizioni aperte valutate ogni giorno alle 17:00 di New York.
* **Coppia da sola**: posizione pari a 1 volta il conto; `sharpe_versioni` = gli Sharpe di tutte le coppie provate.
* **Controllo a mano** prima del calcolo intero: almeno un acquisto, una vendita, una protezione e una notte di interessi, quando ci sono.
* **Nei file salvati niente prezzi** (il repository è pubblico); operazioni sempre compresse (`.csv.gz`).

## Errori di programma da non rifare (1° gennaio 2027)
* Un programma che impara con ogni esempio messo anche a rovescio (coppia girata) non può dare peso da soli all'ora, al giorno o all'ampiezza: vanno moltiplicati per qualcosa che ha un verso.
* Una tabella tagliata per il controllo «niente futuro» deve essere lunga quanto la finestra più lunga, altrimenti sembra che il passato cambi.
* `differenze.csv` ha la colonna del mese dal 1° gennaio 2027: non leggerla a mano e non copiare i programmi di controllo più vecchi, usare `spese.differenza`.
* Una coppia senza operazioni fa fermare i programmi che non la prevedono: la sua serie è tutta zeri.
* L'ultimo prezzo «prima delle 17:00» o «delle 16:00» può essere vecchio di ore nei giorni con buchi: controllare quanti minuti ha.
* Sulle coppie poco scambiate la differenza può essere più larga della distanza di una protezione stretta: l'operazione si chiude nel minuto in cui nasce.
* Il segno degli interessi cambia con il lato e con quale valuta sta davanti: controllarlo a mano su una coppia con il dollaro davanti e una con il dollaro dietro.
* «La sera prima» scritta come «ora di Londra dalle 20» e raggruppata per giorno di New York prende la sera dello **stesso** giorno, cioè guarda avanti: usare sempre il giorno di scambio (2 gennaio 2027).
* L'indice di `dati.minuti` è in microsecondi: cercare con un istante in nanosecondi converte ogni volta tutta la colonna e rallenta di decine di volte. Prima del ciclo si porta tutto alla stessa unità.

## Gli strumenti comuni (`ricerca/`)
* `dati.minuti / candele / giorni / in_dollari / calendario / guadagno`: una candela si conosce solo **alla sua fine**; si entra al prezzo dopo.
* `spese.differenza / scarto / notte`; `vault.taglia / controlla_serie`; `esame.esame(serie, sharpe_versioni)`.
* La serie dell'esame è il guadagno netto del conto in frazione, un numero per ogni giorno di `calendario()` (se ne manca anche uno `esame` si ferma), 0 nei giorni fermi, posizioni aperte valutate ogni giorno.
* **Gli strumenti sono stati rivisti** il 1° gennaio 2027 (`revisioni/`): ora, prezzi, interessi, dollari ed esame giusti sul 2016-2024; un segnale a caso fa zero prima delle spese e le perde dopo. Oltre la fine delle tabelle `spese.notte` e `spese.differenza` si fermano con un errore.
* Gli interessi si contano su 360 giorni per tutte le valute; le notti del 25 dicembre e del 1° gennaio non si contano (insieme, 0,9% in più del vero).
* Dati nuovi di una prova: `ricerca/dati/pNNN/`, mai nel repository.
* **La differenza alle 16:00 di Londra** (2 gennaio 2027, `ricerca/controllo_spese/cambio_di_londra.py`): fra le 15:55 e le 16:10 non si allarga rispetto alla media dell'ora che usa la tabella. FXCM 2023, 25 coppie, alle 16:01: 1,00 volte la media dell'ora, 1,08 negli ultimi tre giorni del mese (al massimo 1,28, franco contro australiano e neozelandese); Dukascopy agosto 2018 e aprile 2023, 4 coppie: 0,94 e 0,91. La nostra tabella resta sopra tutte e due le fonti su ogni coppia guardata.
* **La differenza contro ogni cambio di offerta di Dukascopy** (2 gennaio 2027, `ricerca/controllo_spese/offerte_vere.py`, 2016-2020, media di tutte le ore tranne 16-18 di New York, senza commissione, in punti base): euro-dollaro misurata 0,24-0,29, tabella 0,32-0,37; dollaro-yen misurata 0,24-0,37, tabella 0,43-0,52; **sterlina-dollaro misurata 0,61-0,83, tabella 0,69-0,83** (la tabella è più bassa di 0,13 nel 2016 e di 0,08 nel 2019). Con la commissione di 0,70 il giro intero della tabella sta fra il 9% sotto e il 26% sopra il misurato. La tabella non si cambia.
* **Date di Yahoo** (2 gennaio 2027): la data si ricava con il fuso della borsa (`tz_convert(meta["exchangeTimezoneName"])`), **mai con `gmtoffset`**, che è l'ora di oggi: per i contratti a termine (petrolio, oro, rame, ferro, tassi) d'estate la chiusura finirebbe al giorno prima, cioè uno sguardo avanti.
* **Tasso americano a tre mesi di FRED** (`IR3TIB01USM156N`): manca aprile 2020. I file della banca norvegese, del ministero delle Finanze giapponese e della stima di Cleveland arrivano fino a oggi: si tagliano appena letti; in quello di Cleveland la data buona è quella scritta dentro ogni valore.
* **Tasso dell'euro**: la Banca dei regolamenti dà il tasso principale, `spese.tassi()` usa quello sui depositi, fino a 0,5 punti più basso. **Cambi di FRED prima del 1999**: Singapore dal 1981, rand dal 1980 (due cambi fino a marzo 1995), peso messicano dal novembre 1993.
* **Fra le 16:35 e le 17:35 di Francoforte** il prezzo manca in 347 coppie-giorni su 112.128 (48 coppie, 2016-2024).
* **Le offerte fra le 17 e le 19 di New York** (Dukascopy 2016-2020, mediane al minuto contro le 8-12): euro-dollaro 0,22 volte i cambi di offerta, 65% della quantità, differenza 2,5 volte; sterlina-dollaro 0,21, 83%, 2,5; dollaro-yen 0,32, 72%, 2,9. Nelle offerte dell'argento salite e discese non si bilanciano: non usarle.
* **Alle 19:01 di New York, 2021-2024**: differenza misurata sulle offerte di Dukascopy, senza commissione, 0,43 punti base su euro-dollaro (tabella 0,43) e 1,06 su sterlina-dollaro (tabella 1,05); nel 2023 la tabella è più bassa del misurato (0,37 contro 0,50 e 1,00 contro 1,30). La copia pubblica delle offerte per il 2024 finisce al 13 dicembre.
* **L'ultima domenica di marzo** (2019 e 2020) alle 19:01 di New York mancano i prezzi: chi ordina a quell'ora salta il giorno.
* **Rendimenti di Stato a due anni**: Regno Unito 250-254 giorni l'anno nell'archivio della Banca d'Inghilterra (dentro c'è anche un libro dal 2025: non si apre); Australia dal 2 settembre 2013.
* **Alle 8:05 di Londra** il prezzo delle sette coppie col dollaro manca da 3 a 5 giorni su 2.336 (2016-2024).
* Nel 2023, su 260 giorni, l'ultimo prezzo prima delle 17:00 di New York è più vecchio di 30 minuti in 62 giorni per EURSEK, 49 per EURNOK, 52 per USDSEK, 60 per USDNOK (5 per EURUSD e GBPUSD): le scandinave non sono riempite dalla seconda fonte (2 gennaio 2027).
* Le feste di Londra spostate o aggiunte (8 maggio 2020, 2 e 3 giugno 2022, 19 settembre 2022, 8 maggio 2023) non si ricavano dalle regole delle feste fisse: chi conta i giorni lavorativi di Londra le scrive a mano; il 30 maggio 2022 era un giorno normale (2 gennaio 2027).

## L'esame
Guadagno netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, contando solo le versioni di questa prova (la dispersione si misura sulle versioni con il t fra −3 e +3, come crypto e azioni). Il calcolo copre tutto il 2016-2024. Lo fa `ricerca/esame.py`, che scrive «esame intero: passa» oppure «esame intero: no» con il motivo.
Accanto, senza decidere: **quanti mesi su 100 sono in guadagno** (`mesi_in_guadagno`; l'obiettivo del conto intero è ogni mese quando si può, ogni anno sempre: il proprietario, 1° gennaio 2027); i giorni peggiori (15 gennaio 2015 franco, 7 ottobre 2016 sterlina, 3 gennaio 2019 e 5 agosto 2024 yen), la quota di guadagno che viene da una sola valuta, lo stesso conto con la differenza fra i prezzi doppia.
