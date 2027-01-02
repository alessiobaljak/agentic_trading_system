# Prova 359: le matricole che i fondi Russell devono comprare a marzo, settembre e dicembre

Scritta il 2 gennaio 2027 (cercatore di idee delle azioni), prima di ogni rendimento. Contati solo i casi. **In fondo alla fila**: il conto a mente della versione fissata non arriva allo SPY.

## 1. Perché dovrebbe funzionare
* L'indice Russell aggiunge le società appena quotate quattro volte l'anno, non solo a giugno. I fondi che lo copiano devono comprarle all'asta di chiusura del giorno in cui entrano (terzo venerdì di marzo, settembre e dicembre), qualunque sia il prezzo. Le matricole hanno poche azioni in circolazione: la domanda obbligata pesa molto. Chi paga: i soci di quei fondi.
* Fonti: Yanbin Wu, «Three Essays on Financial Economics», tesi alla Emory University, 2021, saggio sugli effetti dei fondi passivi sulle matricole (https://etd.library.emory.edu/concern/etds/8336h3081): nei periodi delle aggiunte trimestrali le matricole incluse hanno rendimenti anomali, poi tornano indietro. **Letto solo il riassunto trovato dalla ricerca: il testo chiede una verifica «non sono un robot», che non è stata fatta; la grandezza dell'effetto non è nota.**
* Contro: A. Micheli e E. Neuman, «Evidence of Crowding on Russell 3000 Reconstitution Events», arXiv 2006.07456, 2020: sulle aggiunte trimestrali non trovano una spinta di prezzo fuori dal normale (dopo il giorno di classifica, orizzonti di uno e due mesi). J. Lapalme e Z. Jelusic, progetto di master, Simon Fraser University, 2009: effetti misti.
* La domanda è aperta e sta su un orizzonte che i due studi contrari non guardano: le dieci sedute prima dell'ingresso e le cinque dopo.
* Parenti nel registro: 253 (chi entra a giugno: altra data, società già quotate), 292 (matricole grandi al quinto giorno di borsa, altri indici), 114, 138, 354.

## 2. Dati e disponibilità (tutti gratuiti, provati il 2 gennaio 2027)
* Indici trimestrali della SEC `www.sec.gov/Archives/edgar/full-index/AAAA/QTRn/master.gz`, 2015-2024 (al massimo 1 richiesta ogni 2 secondi, nome generico).
* Prezzi: `ricerca/dati/barre_tutte.parquet`; società: `ricerca/dati/legame_tutte.parquet`. `o_a` e `c_a` passano da `correggi()` di `ricerca/rettifiche.py`. Barre a volume zero tolte.
* IWM e SPY: Alpaca, barre giornaliere (una richiesta di prova: 252 giorni nel 2016 per IWM); rendimento totale dello SPY da `ricerca/dati/SPY.csv`. IWM con i dividendi (`adjustment=all`): chi è venduto li paga.
* Difetto noto: `barre_tutte` contiene solo serie che hanno avuto almeno due mesi sopra 0,5 milioni di dollari al giorno (guarda un poco in avanti; il filtro a 2 milioni qui sotto lo rende quasi ininfluente). Il legame con la società può mancare per qualche matricola: quante, non è verificato.

## 3. Universo (il codice è `prova_359/conta.py`: vale quello, senza ritocchi)
Una società entra nella finestra se sono vere **tutte** le condizioni:
1. ha depositato un modulo `424B4` (il primo che rispetta queste condizioni, per ogni società);
2. nei 540 giorni fino a quel modulo ha depositato **almeno uno** fra `S-1`, `S-1/A`, `S-11`, `S-11/A`;
3. nello stesso periodo **non** ha depositato `F-1` né `F-1/A`;
4. il suo primo `10-K` oppure `10-Q` negli indici dal 2015 **non** è più vecchio di 180 giorni rispetto al 424B4 (chi depositava già bilanci non è una matricola);
5. ha una serie di prezzi il cui primo giorno sta fra 3 giorni prima e 7 giorni dopo il 424B4, e non prima dell'11 gennaio 2016;
6. il nome negli indici (virgole tolte, maiuscolo) **non** contiene nessuno fra: `ACQUISITION`, ` L.P. `, ` LP `, ` FUND `, ` LTD`, ` PLC`, ` N.V`, ` S.A`, ` AG `;
7. le prime cinque chiusure grezze **non** stanno tutte fra 9,50 e 10,80 (società veicolo);
8. alla chiusura del giorno di classifica: almeno 5 sedute scambiate, **e** chiusura grezza di almeno 5 $, **e** mediana dei dollari scambiati nelle ultime 20 sedute (o in quelle che ci sono) di almeno 2 milioni.

Calendario:
* ingresso nell'indice (giorno E): terzo venerdì di marzo, settembre e dicembre;
* giorno di classifica: E meno 35 giorni;
* marzo prende chi ha il primo giorno di borsa dopo la classifica di dicembre fino alla classifica di marzo compresa; dicembre dopo quella di settembre fino a quella di dicembre; settembre dopo il secondo venerdì di maggio fino alla classifica di settembre;
* giugno non c'è (è il ricambio annuale).

Se in una finestra ci sono più di 25 nomi si tengono i 25 con la mediana dei dollari scambiati più alta al giorno di classifica.

## 4. Segnale, entrata, uscita, quote
Il segnale è noto alla chiusura del giorno di classifica (tutte le condizioni usano solo dati di prima).

**Versione A (fissata): prima comprate, poi vendute.**
* Prima gamba: alla chiusura di E meno 14 giorni (dieci sedute prima) si comprano i nomi della finestra, asta di chiusura; si vendono all'asta di chiusura di E. Contro ogni dollaro comprato, un dollaro di IWM venduto allo scoperto, stesse date.
* Seconda gamba: all'asta di chiusura di E si vendono allo scoperto gli stessi nomi e si compra IWM per lo stesso valore; si chiude alla chiusura della quinta seduta dopo E.
* Quota di ogni nome: il più piccolo fra 100% / numero dei nomi e 10%. Quote intere (arrotondate per difetto). IWM uguale al valore davvero aperto sui nomi. Il resto del conto in contanti con gli interessi. Mai oltre il 200% (comprato più venduto).
* Nome che il giorno E o il giorno prima ha toccato un calo del 10% sulla chiusura precedente (regola SEC 201): la vendita allo scoperto si salta.
* Prezzo che manca (uscita dalla borsa, sospensione): ultima chiusura disponibile.

**Versione B**: solo la prima gamba.
**Versione C (con la borsa sotto)**: SPY al 100% tutto l'anno; durante la prima gamba lo SPY è sostituito dai nomi della finestra (le quote non investite restano nello SPY). Nessuna vendita allo scoperto.

## 5. Spese
Come `stock/README.md`: commissioni 0; tasse SEC e FINRA sulle vendite; 0,0043 $ per azione per lato nelle aste; prestito 3% l'anno sui nomi venduti e su IWM, sul valore vero; dividendi. Lo scarto in asta per il README è 0: qui, per prudenza perché sono matricole, il conto che decide mette **0,05% per lato sui nomi** e 0,02% su IWM e SPY. Accanto, solo come informazione: scarto 0 sui nomi, prestito zero, prestito cinque volte, e senza i nomi che oggi Alpaca non fa vendere allo scoperto. Margine minimo dei corti come nel README.

## 6. Casi contati (non stimati), 2016-2024
* Moduli 424B4: 5.328; domestici con S-1 o S-11: 2.615; con una serie che parte quel giorno: 1.160; passano tutti i filtri: **458**.
* Per anno: 2016 26, 2017 35, 2018 51, 2019 39, 2020 87, 2021 167, 2022 12, 2023 13, 2024 28.
* Finestre con almeno un nome: 25 su 27 (vuote marzo 2016, per mancanza di dati prima, e settembre 2022); con almeno 5: 22. Mediana 13 nomi, massimo 71.
* Con il tetto di 25: **342 posizioni**. Con 10.000 $ nessuna è più cara della sua quota (0 non apribili). Quota media investita circa 78%.
* Dieci casi presi a caso e letta la copertina del prospetto: Redfin 2017, SiTime 2019, Dyne 2020, Taysha 2020, Certara 2020, Cullinan 2021, TaskUs 2021, Teknova 2021, Xilio 2021, OneStream 2024: tutti e dieci «initial public offering», nessuno risulta estero.

**Minimo di casi**: almeno 200 posizioni e 18 finestre con almeno 5 nomi nel 2016-2024, dopo i prezzi. Sotto, la prova si ferma e si dice.

## 7. Conto a mente (le grandezze dell'effetto sono ipotesi nostre, non dello studio)
3 finestre l'anno × 78% investito × (2% la prima gamba + 1,5% la seconda) = circa 8,2%; meno scarto e prestito circa 0,8%; più interessi sui contanti circa 1,5%: **circa 9% l'anno, sotto lo SPY degli stessi anni**. Arriva allo SPY solo se l'effetto è quasi il doppio. La versione C (SPY più circa 4%) ci arriva in un anno medio, ma non in un anno in cui la borsa scende. Per questo la prova va in fondo alla fila.

**Coerenza con l'esame**: la versione A non tiene la borsa (comprato e venduto pari, contanti il resto), quindi può chiudere in guadagno anche un anno in cui la borsa scende; il rischio è il 2022-2023, con 25 nomi in due anni.

## 8. Lettura, scritta prima
Passa solo se la versione A fa **tutte** queste cose sul 2016-2024:
1. più dello SPY degli stessi giorni con una discesa non peggiore;
2. le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. esame intero (`ricerca/giudizio.py`): **nessun anno del 2016-2024 in perdita** oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80;
4. segnale rimescolato, 100 giri con semi 1-100: ogni nome è sostituito da uno preso a caso fra le serie che alla stessa classifica hanno chiusura di almeno 5 $, mediana di almeno 2 milioni, mediana degli scambi nello stesso quinto e primo giorno di borsa da oltre 365 giorni; stesse date, quote e spese. Il criterio 1 passa al massimo in 5 giri su 100.

Accanto, solo come informazione: le due gambe separate; ogni versione senza la copertura; mesi in guadagno; anni contati col composto.

## 9. Periodo chiuso 2025-2026 (solo se passa tutto e il revisore dice PASS)
Stesso codice. Finestre: marzo, settembre e dicembre 2025, marzo e settembre 2026 (da dicembre 2026 l'indice fa il ricambio completo anche a dicembre: quella finestra non c'è). Passa se la versione A rende netto più dei contanti, più dello SPY degli stessi giorni con una discesa non peggiore; altrimenti non va nel paper. Nota: dal 2026 FTSE Russell ha anche un ingresso rapido per le matricole grandi; chi è già entrato così si tiene lo stesso (non lo si sa dai nostri dati).

## 10. Cosa la farebbe fallire
Nessuna spinta (come dicono Micheli e Neuman); i compratori arrivati prima hanno già alzato il prezzo; il rialzo delle matricole dipende solo dal momento del mercato (il segnale rimescolato e la copertura lo mostrano); pochi nomi dal 2022; vendite allo scoperto non possibili sulle matricole (seconda gamba).
