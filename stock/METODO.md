# Il metodo delle azioni (approvato il 24 ottobre 2026)

Proposta della sessione «trading stock» dopo le indicazioni del proprietario del 24 ottobre 2026: «i mercati stock direi America …
obbiettivo è di creare profitto ovviamente, sempre back testing se possibile poi paper demo live e poi soldi veri, non ho una strategia
particolare puoi vendere e comprare in giornata puoi tenere per più giorni [...] per le strategie di ingresso e uscita o indicatori da
usare scegli tu [...] direi di concentrarci per il momento sulle 10 top stock e poi capire se estendere».

Le parti segnate **(approvato)** sono state **approvate dal proprietario il 24 ottobre 2026** («Sì alle proposte del metodo»).
Nessun calcolo è stato fatto: le regole di ogni prova si scrivono prima, in un file loro, con la riga in `REGISTRO.md`.

## 1. L'asticella: battere chi compra e tiene

Una strategia vale solo se fa meglio, **dopo i costi**, che comprare e tenere l'indice (lo SPY, che segue l'S&P 500) e che comprare e
tenere gli stessi titoli che usa. Il motivo: nel 2025 il 79% dei fondi attivi sulle grandi aziende americane ha fatto peggio
dell'S&P 500, e su 15 anni (fino a fine 2024) l'89,5% [1]. Sono professionisti con molti mezzi: battere l'indice è difficile, e se non
ci riusciamo la risposta onesta è «compra l'indice».

Accanto all'asticella dell'indice resta quella delle crypto: lo Sharpe corretto per i tentativi, con il conto di tutte le prove (anche le
bocciate) in `REGISTRO.md` (`LEZIONI_DALLE_CRYPTO.md`, punto 2).

**Le prove che perdono di sicuro (27 novembre 2026, scritto prima della prova 54).** Come promette `LEZIONI_DALLE_CRYPTO.md` e come fanno
le crypto (`research/programma6/ASTICELLA.md`, sezione 5), un gruppo di prove con il t dello Sharpe **sotto −3** (Sharpe giornaliero
della sua serie media × √giorni) conta nel numero dei gruppi ma **non nella varianza**. Il codice lo aveva dimenticato: dalla prova 35
(Sharpe −5,58 con i costi) la soglia chiedeva uno Sharpe annuo di circa 2,4-3 e lo Sharpe corretto usciva sempre 0,00 (audit,
`AUDIT_2026-11-27.md`). Rifatto il conto, nessun esito già scritto cambia (il più alto è la miscela della prova 25: 0,37). Si riportano
sempre i due valori; la regola vale dalla prova 54 e non rivalida le prove già viste.

**La soglia: 0,80 (27 novembre 2026, decisione del proprietario: «abbassa a 0,80»).** Come le crypto dal 9 novembre; prima era 0,95.
Vale dalla prova 54, insieme alle altre condizioni dell'esame. Rifatto il conto con 0,80, nessun esito delle prove già fatte cambia: la
più alta resta la miscela della prova 25 (0,37 con la regola qui sopra); la prova 15 aveva 0,79 con il conto di allora.

**Il conto delle crypto decide anche qui (8 dicembre 2026, decisione del proprietario: «Lo sharp deve rimanere 0.80 [...] Se l'abbiamo sistemato sulle crypto perché qui no?»).** La soglia resta 0,80. Lo Sharpe corretto della condizione (2) si conta come le crypto dal 27 novembre 2026 (`docs/decisioni_del_proprietario.md`): la dispersione simmetrica (fuori dalla varianza i gruppi con il t dello Sharpe sotto −3 **e sopra +3**, che restano nel numero dei gruppi) e la probabilità sui **giorni efficaci** (i giorni per la varianza semplice divisa per quella di lungo periodo di Newey e West, pesi di Bartlett, **20 giorni di borsa** di ritardo: le 4 settimane delle crypto). La regola di prima resta scritta accanto, da leggere. Il resto dell'esame non cambia (battere lo SPY, costi doppi, trimestri, miscela). Vale per ogni calcolo dopo questa riga (il banco di prova, la prova 73 e le seguenti). Le prove già fatte si ricontano tutte con il conto nuovo: una prova già vista che ora passasse l'esame intero va dal revisore separato prima del demo, come nelle crypto. Le 18 idee del banco provate il 7 dicembre avevano già il conto accanto: la più alta 0,06 (I118), nessuna cambia.

**L'asticella non cambia e ogni idea si giudica solo sui suoi dati (11 dicembre 2026, decisione del proprietario: «Ma chi ti ha detto di alzare l'asticella? Quella deve sempre rimanere stabile .. ogni nuova idee deve vedere solo i propio dati chiusi non avere accesso agli altri anche sé altre strategie sono state aperte»; poi «Sì procedi»).** Sostituisce il conto delle prove nella condizione (2) (lo Sharpe corretto con tutte le prove, nella versione di prima e in quella delle crypto dell'8 dicembre, che restano scritte accanto, da leggere):
1. **Sul passato (2016-2024), solo con i dati dell'idea.** La condizione (2) dell'esame da sola diventa: **la probabilità che lo Sharpe dell'idea sia davvero più alto di quello dello SPY sugli stessi giorni, almeno 0,80**, cioè Φ(z) con lo z di Jobson e Korkie corretto da Memmel sui rendimenti oltre i contanti (`simulatore/confronti.differenza_sharpe`). Non dipende da quante altre idee sono state provate. Restano le condizioni (1) Sharpe con i costi sopra lo SPY, (3) costi doppi sopra zero, (4) 60% dei trimestri, e quelle della miscela.
2. **Sui dati chiusi dell'idea.** Un'idea che passa il punto 1 si calcola sul periodo chiuso (dal 2 gennaio 2025 al 30 settembre 2026) con le stesse regole, una volta, anche se altre idee lo hanno già aperto: deve avere lo Sharpe oltre i contanti con i costi più alto di quello dello SPY sugli stessi giorni. È il controllo che toglie le idee fortunate (prima era «una volta per famiglia»).
3. **Chi passa tutti e due**: il revisore separato controlla il programma (i conti e i dati del futuro, non l'idea: l'idea la giudicano i dati), poi la proposta al proprietario per il demo.

Il rischio scritto prima: senza lo sconto per le prove, circa un'idea senza valore su cinque passa il punto 1 per caso; il punto 2 ne toglie la maggior parte, ma 21 mesi sono pochi e qualche idea fortunata arriverà al demo (soldi finti: costa solo tempo). Le prove già fatte si ricontano con il punto 1 (`prove/RICONTO_SPY.md`); quelle che lo passano vanno ai loro dati chiusi.

**Tre letture accanto all'esame (2-3 dicembre 2026, idee I76, I77 e I78 dell'audit, scritte prima della prova 61).** Dalla prova 61 i
risultati di ogni prova riportano, accanto alle condizioni (non le cambiano):
* **l'alfa contro lo SPY**: la regressione dei rendimenti giornalieri della parte su quelli dello SPY, tutti e due oltre i contanti, con
  l'alfa all'anno, il beta e il t dell'alfa con l'errore di Newey-West (ritardi 4·(n/100)^(2/9)). Lo Sharpe conta come bravura anche il
  premio del mercato: una parte che tiene lo SPY metà del tempo sembra brava solo perché il mercato è salito;
* **lo Sharpe contro quello dello SPY come differenza vera**: lo z di Jobson e Korkie con la correzione di Memmel (2003), con la
  correlazione delle due serie, e il suo p a una coda. La condizione (1) chiede solo che la stima sia più alta; lo z dice se la
  differenza si distingue dal caso;
* **senza il mese migliore**: lo Sharpe e il t della parte senza i giorni del suo mese di calendario migliore, e lo SPY senza lo stesso
  mese (senza un mese buono scende lo Sharpe di chiunque: il confronto giusto è con lo SPY privato dello stesso mese). Una parte può
  vivere di un solo mese diverso da marzo 2020 (la prova 52 di febbraio 2018); la condizione sul t «anche senza marzo 2020» della miscela
  resta com'è.
Le funzioni sono in `stock/simulatore/confronti.py` (`righe` dà le tre righe pronte). La misura 76 (`prove/M076_risultati.md`) le ha
calcolate per tutte le serie già salvate.

**Allineamento alle regole comuni (11 dicembre 2026, sessione «trading stock» nuova).** Il periodo chiuso ora ha le sue regole e il suo
controllo nel codice: `VAULT.md`, `stock/vault.py`. L'esame che decide resta quello del proprietario per le azioni dell'11 dicembre qui
sopra (probabilità di battere lo SPY almeno 0,80 con i soli dati dell'idea, poi i suoi dati chiusi). Le regole comuni (`REGOLE_COMUNI.md`,
punto 4.4) chiedono in più ogni anno positivo, il t robusto almeno 3 e lo sconto contando le famiglie di prove: aggiungerli alzerebbe
l'asticella, che il proprietario ha detto di non alzare («chi ti ha detto di alzare l'asticella?»). Finché il proprietario non sceglie
(`da_fare_proprietario.md`), dalla prova scritta dopo questa riga i risultati **riportano accanto** le tre letture comuni (anni positivi,
t robusto con i giorni efficaci di Newey e West a 20 sedute, probabilità con le famiglie come le crypto), senza che decidano. Gli agenti
sono quelli comuni di `.claude/agents/`, chiamati dicendo che il mercato sono le azioni americane.

## 2. I titoli **(approvato)**

* **Per il paper e il conto vero:** le 10 azioni americane più scambiate, come chiesto. Sono anche le più economiche da comprare e
  vendere (lo scarto fra acquisto e vendita è il più piccolo del mercato).
* **Per le prove sul passato: le 10 più scambiate *di allora*, non quelle di oggi.** Le 10 più grandi di oggi sono le vincitrici degli
  ultimi dieci anni: provarle sul passato vuol dire sapere già chi ha vinto. È l'errore dei «titoli sopravvissuti» delle crypto
  (`LEZIONI_DALLE_CRYPTO.md`). In ogni mese si prendono le 10 con più dollari scambiati nei tre mesi prima (prezzo per volume: serve solo
  il dato che abbiamo già). Il serbatoio da cui sceglierle sono le aziende che sono state nell'S&P 500 in quel momento (l'elenco storico
  pubblico è da verificare: per esempio https://github.com/fja05680/sp500).
* **In più, gli indici: SPY (S&P 500) e QQQ (Nasdaq 100).** Hanno più storia, costi bassissimi e nessun rischio del singolo titolo;
  molte delle idee studiate (sezione 6) sono nate proprio sull'indice.

## 3. I dati

* **Barre al minuto e al giorno dal 2016**, tutte le borse americane, da Alpaca: il piano gratuito dà la storia dal 2016, con il solo
  limite degli ultimi 15 minuti [2]. Serve una chiave gratuita di Alpaca, che **non entra mai nel repository**: va messa nelle
  impostazioni dell'ambiente della sessione.
* Verificato il 24 ottobre da questa sessione: Alpaca risponde ma chiede la chiave (codice 401); Yahoo rifiuta per troppe richieste
  (429); Stooq non è raggiungibile; GitHub sì.
* Ogni prezzo va corretto per frazionamenti e dividendi; il dato di un giorno si usa solo dopo che è stato pubblicato.
* **I prezzi scaricati non entrano nel repository**: sono grandi, e di regola la licenza dei dati di borsa non permette di
  ripubblicarli (il repository è pubblico; i termini di Alpaca sono da verificare). Ogni sessione li scarica e li tiene in locale; nel
  repository vanno solo il programma che li scarica, i controlli e i risultati.
* Le chiavi le legge solo una sessione aperta **dopo** che sono state messe nell'ambiente: il 24 ottobre questa sessione (aperta prima)
  non le vedeva, e Alpaca rispondeva 401.
* **Verificato il 24 ottobre (sessione nuova, con le chiavi):** Alpaca risponde 200 per le barre al giorno e al minuto dal 2016, le
  quotazioni, i frazionamenti e i dividendi, il calendario della borsa. Gli ultimi 15 minuti non si possono chiedere (risposta 403
  «subscription does not permit querying recent SIP data»): il programma tira indietro la fine di 16 minuti.
* **I dividendi di Alpaca non sono completi.** Sullo SPY, fra il 2016 e il 2024, l'elenco dei dividendi ne ha 33 su 36: mancano lo
  stacco del 18 marzo 2016, del 15 giugno 2018 e del 20 dicembre 2024; i primi due mancano anche nei prezzi rettificati di Alpaca
  (`stock/dati/ESITO_CONTROLLI.md`). Vuol dire che il comprare e tenere lo SPY, cioè l'asticella, con i dati di Alpaca rende un po'
  meno del vero (fra lo 0,3 e lo 0,6% per ogni dividendo mancante: è la misura dei 34 trovati nei prezzi rettificati): un'asticella più bassa del giusto. Prima di qualsiasi confronto con
  l'indice i dividendi mancanti vanno presi da una seconda fonte (per lo SPY, lo storico delle distribuzioni pubblicato
  dall'emittente) e scritti a mano, con la fonte.

## 4. I periodi **(approvato)**

* **Ricerca: gennaio 2016 → dicembre 2024**, con le finestre che avanzano come sulle crypto: le regole si scelgono su 12 mesi e si
  provano sui 3 dopo, poi si avanza di 3 mesi.
* **Periodo chiuso: gennaio 2025 → settembre 2026.** Nessuno lo guarda finché una strategia non ha passato la ricerca e il revisore; si
  apre una volta sola, e se la strategia lì non regge è bocciata.

* **Due campioni per le idee giornaliere su indici e fondi (28 novembre 2026, idea I73, scritto prima della prova 54).** Lo SPY ha
  Sharpe 0,84 nel 2016-2024 ma 0,55 nel 1993-2015 (audit del 27 novembre): il periodo di ricerca ha un'asticella alta e una sola crisi
  vera. Per un'idea che usa solo indici o fondi a chiusure giornaliere (Yahoo, CBOE, FRED hanno gli anni prima del 2016; i titoli
  singoli no, perché Yahoo ha solo i sopravvissuti) si calcola anche il **1994-2015**, con lo stesso esame. Gli anni prima del 2016
  valgono come **secondo periodo chiuso** per una famiglia che ha già usato il suo (2025-2026), aperto una volta sola; **non valgono**
  come conferma quando sono gli anni in cui lo studio di partenza ha trovato l'effetto: lì si leggono e basta, e la prova scritta lo dice.
* **I contanti fermi rendono il tasso dei buoni del Tesoro (28 novembre 2026, idea I74, scritto prima della prova 54).** Dalla prova 54
  i contanti di una prova rendono ogni giorno di calendario il tasso dei buoni del Tesoro a tre mesi del giorno prima (FRED, serie DTB3,
  gratuita, divisa per 360); lo Sharpe resta calcolato sui rendimenti grezzi, come per lo SPY. Prima i contanti rendevano zero e chi
  sta spesso fuori dal mercato partiva penalizzato (circa 0,1 di Sharpe ai tassi del 2016-2024). Non rivalida le prove già viste.
* **Lo Sharpe dell'esame si conta oltre i contanti (30 novembre 2026, scritto prima della prova 59).** Con i contanti al tasso dei
  buoni del Tesoro e lo Sharpe sui rendimenti grezzi, una strategia che non fa niente passerebbe l'esame: i contanti salgono ogni giorno
  e quasi non oscillano (Sharpe annuo sopra 5). Visto nel riesame della prova 55: metà comprata e metà venduta, il conto è quasi tutto in
  contanti, e il solo tasso ha portato lo Sharpe senza costi da 0,99 a 2,11. Dalla prova 59 ogni Sharpe dell'esame (della strategia,
  con i costi e con i costi doppi, dello SPY, della miscela e della miscela nuova; il t dello Sharpe; l'asticella) si calcola sui
  rendimenti **meno il rendimento dei contanti dello stesso giorno** (`prove/riesame_contanti.py`, `oltre_i_contanti`), e i trimestri in
  guadagno si contano oltre i contanti. Le serie salvate restano i rendimenti con i contanti. Le prove 54-58 sono bocciate anche con
  il conto di prima, più largo: l'esito non cambia. È una regola più severa, non più larga.

## 5. I costi

* Commissioni del broker scelto (da verificare sul suo listino quando sarà scelto).
* Scarto fra acquisto e vendita: **misurato** sulle quotazioni dello stesso minuto, non inventato.
* Ordini limite: eseguiti solo se il prezzo **passa oltre** il livello, non se lo tocca appena (lezione delle crypto).
* Ogni risultato si mostra anche con i costi raddoppiati: se regge solo con i costi bassi, non regge.

## 6. Le idee da cui partire

Non si parte dagli indicatori in sé (sulle crypto le regole con gli indicatori tecnici, da sole, hanno perso dopo i costi in decine di
prove: `LEZIONI_DALLE_CRYPTO.md`), ma da **effetti studiati con una ragione economica**; gli indicatori servono a misurarli. La coda,
con l'ordine e il motivo, è in `REGISTRO.md`, sezione 2.

**Decidono i dati, non una stima (7 dicembre 2026, decisione del proprietario: «non è lo scettico [...] ma i dati che devono dirci
se una strategia è valida oppure no, se queste non sono passate dai dati abbiamo un problema serio anche su quelle idee passate,
sistema immediatamente»).**
* **Nessuna idea si scarta prima del calcolo.** Da oggi nessun agente (scettico, revisore delle idee, filtro) può bocciare un'idea
  con una stima del suo t: ogni idea della coda diventa una prova sui nostri dati, con le regole scritte prima e l'esame di sempre.
  Le stime si scrivono nelle regole come «previsione scritta prima», e basta.
* **Le sole idee che restano senza prova** sono quelle per cui il dato **non esiste** gratis o non esiste affatto (per esempio le
  posizioni dei fondi giorno per giorno): si scrive quale dato manca, quanto costa e dove si compra, e la scelta passa al proprietario.
  Un dato che costa solo lavoro (scaricarlo, pulirlo) non è un motivo per non provare.
* **Gli scarti prima del calcolo fatti fino al 7 dicembre** (35 dagli scettici della ricerca negli studi, 18 dal revisore delle idee)
  e le idee rimaste aperte o «per ora no» si riaprono tutte: la coda è in `REGISTRO.md`, sezione «La coda della prova sui dati».
* **Il revisore dopo il calcolo resta** (chi scrive una strategia non la valuta): controlla i conti di una prova che passa, non le
  idee prima dei dati.
* **Come si fanno tante prove senza alzare troppo l'asticella.** Ogni prova in più alza un poco lo Sharpe corretto richiesto a tutte:
  per questo ogni idea si prova in **una sola variante** (più la miscela), le idee dello stesso meccanismo stanno nella stessa
  famiglia (l'asticella conta le famiglie), e lo stesso programma comune (`prove/banco.py`) fa le forme che si ripetono (un segnale
  per titolo ogni mese, lo SPY dentro o fuori, un evento seguito per N giorni, una rotazione fra fondi), così le regole di ogni idea
  stanno in una scheda corta e i conti sono sempre gli stessi.

## 7. Dal passato al demo, dal demo ai soldi veri **(approvato)**

Le condizioni si scrivono **adesso**, prima di vedere qualsiasi risultato:

1. **Al demo** va una strategia che ha passato la ricerca, il revisore separato e il periodo chiuso, battendo l'indice dopo i costi.
2. **Ai soldi veri** solo dopo almeno 3 mesi di demo in cui i risultati stanno dentro quello che il passato prevedeva (lo stesso numero
   di operazioni, lo stesso costo misurato, un risultato non peggiore del 5% più sfortunato delle simulazioni), **e** dopo la richiesta
   esplicita, ripetuta e consapevole del proprietario (regola del progetto, `CLAUDE.md`).
3. **Prima dei soldi veri, le tasse svizzere.** Chi vende titoli tenuti meno di sei mesi, o compra e vende in un anno più di cinque
   volte il proprio patrimonio, o guadagna in borsa più della metà del proprio reddito, rischia di essere considerato «commerciante
   professionale di titoli»: i guadagni diventano reddito tassato (e le perdite si deducono) [3]. Comprare e vendere in giornata
   rientra nel primo criterio. Va chiesto a un consulente fiscale prima del passaggio ai soldi veri; per il demo non conta.

## 8. Come è fatto il programma

Tutto in `stock/`, separato dalle crypto:

| Parte | Cosa fa |
|---|---|
| `stock/dati/` | scarica e controlla i prezzi (frazionamenti, buchi, orari), li salva fuori dal repository se sono grandi |
| `stock/strategie/` | una strategia = una funzione che dai prezzi fino a *ora* dice cosa fare; **la stessa funzione** serve alle prove sul passato e al demo |
| `stock/simulatore/` | prova sul passato con i costi della sezione 5 e le finestre della sezione 4 |
| `stock/esecutore/` | manda gli ordini al conto demo del broker scelto; **rifiuta ogni conto che non sia demo** (come `DRY_RUN` per le crypto) |
| `stock/registro/` | tiene ogni ordine, ogni esecuzione e il confronto con quello che il passato prevedeva |
| `dashboard/app/components/stock/` | la scheda delle azioni nella dashboard |

## Fonti

1. S&P Dow Jones Indices, SPIVA U.S. Year-End 2025 (79% su un anno) — https://www.spglobal.com/spdji/en/spiva/article/spiva-us-year-end-2025/ ; SPIVA U.S. Year-End 2024 (89,5% su 15 anni) — https://spglobal.com/spdji/en/spiva/article/spiva-us-year-end-2024 (letti tramite i risultati della ricerca)
2. Alpaca, «About Market Data API» — https://docs.alpaca.markets/docs/about-market-data-api (letto tramite i risultati della ricerca)
3. VZ VermögensZentrum, «Wann Privatanleger Kursgewinne versteuern müssen» (aggiornato il 3 gennaio 2026), che riprende la circolare dell'Amministrazione federale delle contribuzioni — https://www.vermoegenszentrum.ch/ratgeber/wissensbeitrage/privatkunden/steuern-sparen/profis-mussen-kursgewinne-versteuern.html (letto direttamente). Il testo ufficiale della circolare non l'ho letto: **da verificare**.
