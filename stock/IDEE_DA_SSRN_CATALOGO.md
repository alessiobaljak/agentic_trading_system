# Il giro su tutto il catalogo di SSRN: cosa c'è per le azioni americane (7 dicembre 2026)

> Rapporto della sessione delle azioni. Il proprietario, dopo il primo giro (`IDEE_DA_SSRN.md`, circa 240 studi): «sei sicuro di
> non perderti nulla? Quel sito conteneva migliaia di studi». Qui c'è il giro su **tutti** i titoli e i riassunti di SSRN che sono
> pubblici, con i numeri di ogni passo, quello che si è trovato e quello che **non** si è potuto vedere.

> **Aggiornamento del 7 dicembre 2026, decisione del proprietario: «i dati devono dirci se una strategia è valida oppure no».** I
> verdetti degli scettici qui sotto sono **stime scritte prima**, non bocciature: le 29 idee (I127-I155) e le altre scartate prima del
> calcolo si provano tutte sui dati (`REGISTRO.md`, «La coda della prova sui dati»; `METODO.md`, sezione 6). Anche le 27 famiglie nuove
> giudicate con la raccolta pubblica (sezione 5) passeranno dal nostro esame, dopo la coda.

**Esito in breve.**

- **Nemmeno il catalogo intero dà un'idea nuova che regga.** Abbiamo scaricato tutto il catalogo pubblico di SSRN (1.521.644
  studi) e fatto leggere dagli agenti oltre 113 mila titoli e riassunti: ne sono rimasti 11.146, raggruppati in 152 famiglie. Le 29
  famiglie nuove con un numero forte sono state lette a fondo e attaccate da uno scettico: **tutte e 29 smontate** (sezione 4).
- **Il motivo è quasi sempre lo stesso.** L'effetto c'è nello studio, ma vive nelle aziende piccole, oppure si è ridotto dopo la
  pubblicazione o già negli ultimi anni del campione degli autori. Sulle 500 più grandi, dopo i nostri costi, resta un t atteso fra
  −1 e +1 su 9 anni, contro il 2,3 che servirebbe da sola e l'1,3 per la miscela.
- **Le idee forti le avevamo già incontrate.** Dei 131 studi con il voto più alto, 84 stanno in famiglie che abbiamo già provato e
  32 in famiglie già scartate (sezione 3).
- **Cosa non abbiamo visto** (sezione 2): SSRN non si apre, quindi molti studi recenti si giudicano dal riassunto; 641.766
  riassunti e 747.383 titoli non li ha letti nessun agente, perché il filtro a parole li ha esclusi. Due campioni a caso di 2.000
  studi ciascuno, letti la sera dopo: 18 idee provabili, **nessun meccanismo nuovo**. Gli 8.192 studi sotto la soglia del punteggio,
  letti tutti: 11 meccanismi nuovi, entrati nella coda della prova sui dati.
- **Nel registro:** le 29 idee lette a fondo (I127-I155), le 11 nuove trovate sotto la soglia più l'indice geopolitico (I156-I166,
  I194) e le 27 famiglie giudicate solo con la raccolta pubblica (I167-I193): **tutte da provare sui dati** con il banco di prova.

**Avvertenza sui numeri.** Ogni numero ha la sua fonte. Quando viene da un riassunto di terzi è scritto; quando è una stima nostra
e non una misura, è scritto. **Il periodo chiuso (2 gennaio 2025 - 30 settembre 2026) non è stato usato.** Niente prezzi di
mercato. Le cartelle delle crypto non sono state toccate.

---

## 1. Come si è letto tutto senza aprire SSRN

SSRN rifiuta gli accessi automatici e il blocco **non è stato aggirato**: nessuna pagina di ssrn.com, nessun link che porti lì,
nessuna copia in cache o specchio. Però ogni studio di SSRN ha un codice pubblico (il prefisso 10.2139) e **Crossref**, il registro
pubblico di questi codici, dà gratis titolo, anno, autori e, per circa metà degli studi, il riassunto. Abbiamo scaricato **tutto il
catalogo** da Crossref (`https://api.crossref.org/prefixes/10.2139/works`, pagine da 1.000, al massimo 5 richieste al secondo, un
nome generico nell'intestazione, nessun dato personale). Poi:

| Passo | Quanti studi | Chi l'ha fatto |
|---|---|---|
| Catalogo di SSRN su Crossref | **1.521.644** (753.779 con il riassunto, 767.865 con il solo titolo; Crossref ne dichiarava 768.006 senza riassunto: 141 non scaricati per errori del servizio) | programma |
| Con il riassunto: filtro largo a parole (finanza e rendimenti; via le crypto nel titolo) | 112.013 passano, 641.766 no | programma |
| … con un punteggio a parole sopra la soglia | 91.365 | programma |
| … letti da un agente (titolo e inizio del riassunto) | 91.365, **17.160 tenuti** | agenti, a lotti da 1.500 |
| … sotto la soglia | 20.648: 8.192 con parole di borsa letti da un agente: 699 tenuti al primo vaglio, 105 dopo la rilettura con il riassunto intero (94 in famiglie note, 11 meccanismi nuovi: I156-I166, più l'indice geopolitico I194, nella coda della prova sui dati); 12.456 senza parole di borsa lasciati (sezione 2, punto 4) | |
| I 17.160 riletti con il riassunto intero | **6.713 tenuti**, con meccanismo, dati e voto da 1 a 3 | agenti, a lotti da 250 |
| Con il solo titolo: titoli scelti a parole e letti da un agente | 20.482 letti, **4.433 tenuti** | agenti |
| Studi tenuti in tutto | **11.146** (131 con voto 3, 2.332 con voto 2, 8.683 con voto 1) | |
| Raggruppati per meccanismo | 1.121 gruppi nei 22 pezzi, uniti in **152 famiglie**; 2 studi (voto 1) fuori da ogni famiglia | agenti, poi un agente che unisce |
| Ogni famiglia confrontata con il registro | 52 nuove, 7 già in coda, 48 già provate, 28 già scartate, 17 non fattibili | agenti, con grep su `REGISTRO.md`, `IDEE_DA_SSRN.md`, `IDEE_DA_GITHUB.md` |
| Lette a fondo (testi liberi fuori da SSRN) e attaccate da uno scettico **29**: 22 famiglie nuove, 4 controlli su studi con voto 3 messi fra le famiglie già provate o scartate, 3 famiglie segnalate dal controllo delle nuove non lette (sezione 5). **Nessuna regge** | un lettore e uno scettico per famiglia |

---

## 2. Quello che non si è potuto vedere (i limiti, detti chiari)

1. **SSRN non si apre.** Degli studi abbiamo il riassunto che dà Crossref; il testo intero solo dove esiste una copia libera fuori
   da SSRN (sito degli autori, università, NBER, RePEc, riviste aperte). Per molti studi recenti (2024-2026) il testo c'è **solo** su
   SSRN: lì lo scettico ha giudicato sul riassunto, sugli studi gemelli e sulle repliche. Questo è scritto famiglia per famiglia
   nell'allegato C.
2. **641.766 studi con il riassunto non li ha visti nessun agente**: non hanno passato il filtro a parole (finanza e rendimenti).
   Uno studio di borsa scritto senza quelle parole può essere sfuggito. Per misurare quanti, un campione a caso di 2.000 viene
   letto da un agente: letto la sera del 7 dicembre: su 2.000 studi a caso, 6 idee provabili, tutte in famiglie già note, nessun meccanismo nuovo. Stima per proporzione: circa 1.900 studi provabili mai letti fra i 641.766, quasi tutti in famiglie note; con 0 nuovi su 2.000 il limite alto al 95% è circa 960 studi con un meccanismo nuovo (studi, non meccanismi).
3. **747.383 studi con il solo titolo non li ha visti nessun agente** (ne abbiamo letti 20.482, scelti a parole). Campione a caso di
   2.000: letto la sera del 7 dicembre: su 2.000 studi a caso, 12 idee provabili, tutte in famiglie già note, nessun meccanismo nuovo. Stima: circa 4.500 studi provabili mai letti fra i 747.383, quasi tutti in famiglie note; limite alto al 95% dei nuovi circa 1.120 studi.
4. **20.648 studi con il riassunto stavano sotto la soglia del punteggio** (per esempio perché parlano di un altro paese o di teoria).
   Di questi, 8.192 hanno parole di borsa e vengono letti da un agente: letti tutti e 8.192 la sera del 7 dicembre: 699 tenuti al primo vaglio, 105 dopo la rilettura con il riassunto intero, di cui 94 in famiglie già note e 11 meccanismi nuovi, entrati nella coda della prova sui dati (I156-I166, lotto 7). Gli altri 12.456 non hanno nemmeno quelle
   parole (sono di diritto, medicina, economia di altri paesi; abbiamo guardato a caso 25 titoli: nessuno di borsa).
5. **Gli studi su un altro paese hanno avuto un punteggio più basso.** Un'idea nata in Cina o in Europa che si potrebbe portare
   sulle azioni americane può essere stata scartata più facilmente.
6. **Una parte del vaglio l'ha fatta un modello più veloce.** Qualche volta ha restituito lotti finti (risultati vuoti con scritto
   «letti»): li abbiamo trovati e rifatti con il modello più potente.
7. **Il raggruppamento può aver messo uno studio nella famiglia sbagliata.** Per controllarlo: (a) i 4 studi con voto 3 più forti
   messi fra le famiglie già provate o scartate sono stati riletti a parte (sezione 4: nessuno cambia esito); (b) le 30 famiglie
   nuove non lette a fondo sono state confrontate una per una con i segnali rifatti dalla raccolta Open Source Asset Pricing
   (sezione 5): 3 sono state lette a fondo, le altre 27 hanno un motivo scritto.
8. **Le stime del t sono degli scettici**, fatte con i numeri degli studi, il calo dopo la pubblicazione e i nostri costi: non sono
   misure sui nostri dati.

---

## 3. Le 152 famiglie

Ogni studio tenuto è entrato in una famiglia di studi con lo stesso meccanismo. Ogni famiglia è stata confrontata con il registro
(`REGISTRO.md`), con il primo giro (`IDEE_DA_SSRN.md`) e con la ricerca su GitHub (`IDEE_DA_GITHUB.md`):

| Stato | Famiglie | Studi |
|---|---|---|
| Nuove (mai provate) | 52 | 1.270 |
| Già in coda nel registro | 7 | 516 |
| Già provate | 48 | 5.099 |
| Già scartate | 28 | 3.218 |
| Non fattibili con i nostri dati o il nostro conto | 17 | 1.056 |

**Il dato più importante:** dei 131 studi con il voto più alto (3), 84 stanno in famiglie **già provate** da noi e 32 in famiglie
già scartate (classificazione dei pezzi; 11 in famiglie nuove, tutte lette a fondo nella sezione 4). Il catalogo intero conferma che le idee forti degli studi le avevamo già incontrate quasi tutte.

La tabella completa, con per ogni famiglia il numero di studi, il voto più alto e dove è già nel registro, è nell'allegato A.

---

## 4. Le 29 famiglie lette a fondo: nessuna regge

Per ognuna: un lettore ha cercato il testo libero (mai SSRN) e ne ha tolto regola e numeri; poi uno scettico, che doveva provare a
smontarla, ha ricontrollato i numeri alla fonte e ha fatto i conti per noi: 2016-2024, azioni dell'S&P 500, metà dell'effetto dopo
la pubblicazione (in media ne resta circa metà), i nostri costi (`METODO.md` sezione 5). Per passare da sola serve un t di circa
2,3 (lo Sharpe 0,78 dello SPY per la radice di 9 anni) e più ancora per lo Sharpe corretto; nella miscela un t di 1,3 anche senza marzo
2020.

| # | Famiglia | Studi letti (fonte) | t atteso per noi, 2016-2024, con i costi (stima dello scettico) | Perché no |
|---|---|---|---|---|
| 1 | Annunci di dividendi speciali, inizi, riprese, aumenti | Ahn 2026 (solo su SSRN: numeri non verificati); Chou, Liu e Zantout 2009; Boehme e Sorescu 2002 (riassunti) | circa 0,6 (da −0,2 a 1,5) | Il numero a favore non si verifica fuori da SSRN e il suo campione contiene il nostro; gli studi indipendenti sugli speciali non trovano un guadagno che regga; inizi e riprese reggono solo a pesi uguali. |
| 2 | Numeri tondi e cifra di sinistra | Zhang 2024 (testo intero, copia AFA); Johnson, Johnson e Shanthikumar 2008 (testo intero) | da −7 a −13 con i costi (prima dei costi da +1 a +1,9) | Fra le grandi manca il lato venduto (chi chiude appena sotto un tondo non scende); il rimbalzo fra denaro e lettera si mangia metà dell'effetto; si gira ogni giorno. |
| 3 | Volatilità dei fondamentali di bilancio | Tien, Yao e Zhang 2026 (solo il riassunto) | circa 0,7 (da 0,3 a 1,8) | Testo solo su SSRN; la famiglia dei conti è già bocciata tre volte (prove 31, 39, 41); un segnale parente della raccolta non tiene fra le grandi. |
| 4 | Scelta degli ETF di paese con l'indicatore anticipatore OCSE | Zaremba e altri, Journal of Financial Markets 2022 (riassunto su RePEc) | circa 0,5 (caso migliore 1,27) | Pochi paesi negoziabili, l'indicatore viene rivisto dopo, Sharpe ben sotto lo SPY anche nel caso migliore. |
| 5 | Misure nuove dai rendimenti giornalieri (DRIF) | studio del 2026 (solo il riassunto) | circa 0,25 | Mette insieme proprio le anomalie dei rendimenti giornalieri già bocciate da noi fra le grandi (prove 3, 11, 57, 70). |
| 6 | Lettere di commento della SEC | replica del 2026 con il codice dell'autore (letto) | circa 0,6-0,9 | Nel codice dell'autore chi riceve la lettera va **meglio**, non peggio: l'idea ha il verso sbagliato; dentro il campione l'effetto è nullo. |
| 7 | Rendimento di chi compra un'altra azienda | NBER 9523; Savor e Lu; Lipson, Mortal e Schill (testi letti) | circa 0,3-0,6 | Il solo metodo negoziabile (un portafoglio al mese) non trova perdite significative per chi compra; l'evidenza è vecchia. |
| 8 | Voti del Congresso sulle leggi che toccano le industrie | «Legislating Stock Prices» (tavola III) | circa 0,25-0,45 | Già nello studio lo Sharpe è circa 0,56; oggi le leggi votate così sono meno; pochi mesi utili. |
| 9 | Azioni sovrappesate dai fondi attivi (il giorno dopo) — controllo su uno studio con voto 3 | «Tomorrow Is Another Day» (riassunto) e il seguito degli autori del 2026 | circa 1,0 | Diventa un peso sul mercato che cambia ogni giorno: costi circa 5% l'anno; Sharpe sotto lo SPY anche con l'effetto intero. |
| 10 | Forma del percorso dei prezzi (convessità, rugosità) | Gulen e Woeppel, JFQA 2025 (testo intero); Atilgan e altri 2026 (solo frasi del riassunto) | circa 0,3, sotto zero con le commissioni | Fra le grandi lo Sharpe annuo è 0,66 già prima dei costi e del calo dopo la pubblicazione; dal 1993 l'effetto è più debole. |
| 11 | Giorni dei dati settimanali EIA sul gas | Prokopczuk, Wese Simen e Wichmann (testo intero) | da −1,0 a +0,3 | Dopo il 2011, e nel 2014-2018, l'effetto non c'è più (tabelle 7, 8 e A.3 dello studio). |
| 12 | Squilibrio fra giorni su e giù del mese («binary bias») | Fattinger, Hanspal e altri 2026 (solo su SSRN) | circa −0,8 con i costi | Nessun numero verificabile; per passare servirebbe fra le grandi più di quanto gli autori trovano su tutto il mercato. |
| 13 | Classifica di lungo periodo fra ETF (2-4 anni) e «Dogs of the World» | Li, Teo e Yang 2019 (riassunto di terzi, CXO Advisory) | circa 1,0 (0,7-1,4) | Con finestre così lunghe le scommesse indipendenti sono poche; la famiglia del momento è bocciata (prove 5, 13, 26, 33). |
| 14 | Tempi dei flussi di cassa dentro l'esercizio | Hu, Li e Zhang (bozza PHBS 2022, letta) | circa 0,2 | Il premio sta nelle aziende piccole e vincolate; fra chi paga dividendi è 0,36% l'anno (t 0,26). |
| 15 | Industrie guida e grandi che anticipano le piccole | Simin 2026 (copia dell'autore) e altri due studi | circa 0,7 (0,4-1,3) | Vive nelle azioni piccolissime; con i fondi (IJR o IWM contro lo SPY) è troppo debole per 9 anni. |
| 16 | Cambi di statuto (8-K voce 5.03) e piani azionari dei dipendenti | «Reading the Bylaws» (solo su SSRN); studio sui piani dei dipendenti | circa 0,5 | Lo studio sullo statuto non è leggibile e non c'è una regola da copiare; i piani dei dipendenti hanno pochi casi fra le grandi. |
| 17 | Disciplina nei depositi alla SEC — controllo su uno studio con voto 3 | bozza del 2019 (copia di terzi, letta) | circa 0,8-1,0 con i costi minimi, zero o meno con i costi visti nelle prove 39 e 41 | È il meccanismo già fallito sui nostri dati (prova 58); a 18 mesi l'effetto è zero. |
| 18 | Operazioni dichiarate dai senatori — controllo su uno studio con voto 3 | Lazzaretto (solo su SSRN; il riassunto è verificato sulla pagina dell'autore) | circa 1,6 nel caso migliore; Sharpe corretto circa 0,05 | L'autore scrive che la spinta dopo la dichiarazione «è solo temporanea»: è chi copia, non un'informazione. |
| 19 | Attenzione misurata con le visite a Wikipedia | Storms e altri 2015 (testo intero); Pyun 2024 (riassunto di terzi) | fra −4 e −1,5 | Lo studio sul Russell 1000 è solo su SSRN; nella famiglia gli effetti hanno segni opposti; con il giro settimanale i costi lo cancellano. |
| 20 | Effetto disposizione e plusvalenze latenti (forma a V) | An (bozza, letta); An e Argyle | fra −0,05 e 0,38 prima dei costi | Il portafoglio negoziabile non è significativo (t 1,53); lo Sharpe 1,6 dell'abstract viene da una regressione; fra le grandi non c'è. |
| 21 | Acquisti aggregati dei dirigenti come segnale sull'indice | Huang, Lin e Zheng (bozza mai pubblicata, solo riassunti) | circa 0,9 | È la forma «SPY dentro o fuori», bocciata cinque volte; una probabilità su tre di arrivare a 1,3, prima della condizione senza marzo 2020. |
| 22 | Prezzo nominale e azioni a prezzo simile | Birru e Wang 2016 (testo intero) | da −1,1 a −1,5 | Fra le grandi +0,05% al mese (t 0,36) a pesi di valore. |
| 23 | Giorno dello stacco del dividendo | Graham, Michaely e Roberts (copia Duke) e altri | da +1 a −3 | Guadagno di 1-5 punti base per stacco contro 4-5 di costo per giro. |
| 24 | Profilo di sopravvalutazione e manipolazione degli utili (ratei, M-score) | Beneish, Lee e Nichols 2013 (testo intero) | circa 0,5 | Già sparito nel 2002-2010, nel campione degli stessi autori. |
| 25 | Orario e giorno dei depositi alla SEC (sera, venerdì) | «Night Fever», LSE 2023 (testo intero) | da −2 a −4 | Non dà un segnale usabile: bisognerebbe sapere prima se la notizia è buona o cattiva. |
| 26 | Indagine della Fed sui prestiti bancari — controllo su uno studio con voto 3 | Goyal, Welch e Zafirov (testo intero) | circa 0,4-0,5 | «Dal 2003 il rendimento è insignificante»: quasi tutto viene dai primi quattro anni; ed è la forma «SPY dentro o fuori». |
| 27 | Ritardo fra le aziende della stessa città | Parsons, Sabbatucci e Titman, RFS 2020 (testo intero) | circa −0,3 | Già nello studio lo Sharpe è 0,50 fra le grandi e l'effetto si stava indebolendo; i costi lo portano sotto zero. |
| 28 | Momento geografico delle multinazionali americane | Huang; Bae, Da e Zurita 2024 (testo intero) | circa 0 | La replica del 2024 trova che i settori esteri non prevedono più (t 0,84 con i controlli). |
| 29 | Premio del volume alto dopo giorni di scambi insoliti | Gervais, Kaniel e Mingelgrin (bozza Wharton 1999, letta) e altri | circa 0 | Fra le grandi era già il più piccolo e non reggeva lo scarto fra denaro e lettera; uno studio recente lo dà in calo. |

**Quello che le unisce.** Quasi sempre l'effetto c'è nello studio, ma vive nelle aziende piccole, si è ridotto dopo la
pubblicazione o già nella seconda metà del campione degli autori, e sulle 500 più grandi, dopo i nostri costi, resta un t fra −1 e
+1. In tre casi lo studio dice il contrario di come era stato riassunto (le lettere della SEC, il «binary bias» non verificabile,
la famiglia di Wikipedia con effetti di segno opposto).

---

## 5. Le 30 famiglie nuove non lette a fondo: perché

Un agente le ha confrontate con i 207 segnali pubblicati che la raccolta Open Source Asset Pricing ha rifatto (rendimenti dal 2015 al
2024 dopo la pubblicazione, calcolo nostro, mesi dal 2025 tolti):

- **9 sono coperte dalla raccolta e lì non tengono** fra le grandi né con i pesi per valore: fattori macro e incertezza, beta verso
  il VIX, rischio di liquidità, illiquidità, ritardo del prezzo, crescita degli attivi, cassa e debito, durata dei flussi, azioni
  del vizio.
- **18 non tengono per un altro motivo**: sono della famiglia del momento o dell'inversione (bocciate, prove 13 e 33), della forma
  «SPY dentro o fuori» (bocciata cinque volte), con pochi eventi, con dati che non sono gratuiti, solo sulla Cina, oppure lo studio
  migliore dice da solo che l'effetto è sparito.
- **3 andavano lette**: il ritardo fra le aziende della stessa città, il momento geografico delle multinazionali e il premio del
  volume alto. Sono state lette a fondo (righe 27-29 della tabella della sezione 4): nessuna regge.

Tabella con i t della raccolta e il motivo di ognuna: allegato B.

---

## 6. Cosa abbiamo capito

- **Il catalogo intero non cambia il quadro del primo giro.** Su 1,5 milioni di studi, 11.146 parlano di qualcosa che si potrebbe
  provare, raggruppati in 152 famiglie; quelle nuove con un numero forte erano 29, e lette a fondo nessuna arriva al nostro esame.
- **Il filtro che separa le idee vere da quelle che non passano è sempre lo stesso**: quante scommesse indipendenti in 9 anni, se
  l'effetto vive nelle grandi, se c'è ancora dopo la pubblicazione, quanto costa girare il portafoglio. Uno studio con uno Sharpe
  lordo sotto 1 sulle grandi non può passare il nostro esame.
- **Una cosa da capire, non da provare subito: il momento.** Nella raccolta il momento a 6 mesi e quello «fuori stagione» tengono
  anche fra le grandi e con i pesi per valore nel 2015-2024 (t 2,24 e 2,92; 2,26 e 2,11; allegato B, casi al limite), mentre le
  nostre prove 13 e 33 sono bocciate. La differenza può venire dalla forma: la prova 13 comprava solo i 50 migliori a pesi uguali
  contro lo SPY, la raccolta compra i migliori e vende i peggiori. È la stessa domanda della redditività lorda (`IDEE_DA_SSRN.md`,
  pista 1). La prova 73 tocca già questa famiglia dal lato dei perdenti: il suo esito dirà se vale la pena di andare a fondo.
- **Molte idee nuove del 2024-2026 esistono solo su SSRN.** Non si possono verificare senza aprirlo: per queste resta scritto quando
  si riaprono (allegato C), di solito quando esce una copia libera o una replica indipendente.

## 7. Cosa entra nel registro

**Aggiornamento del 7 dicembre 2026 (decisione del proprietario «decidono i dati»).** Le 29 famiglie lette a fondo (I127-I155) non sono
scartate: le stime degli scettici restano scritte come previsioni e ogni idea si prova sui dati con il banco di prova
(`prove/BANCO.md`), nei lotti della coda (`REGISTRO.md`, «La coda della prova sui dati»). Entrano in coda anche gli 11 meccanismi
nuovi trovati sotto il primo filtro più l'indice del rischio geopolitico (I156-I166 e I194, lotto 7) e le 27 famiglie nuove giudicate
solo con la raccolta pubblica (I167-I193, lotto 8).

---

## Allegato A: le 152 famiglie

Il voto più alto è quello dato dal vaglio agli studi della famiglia (3 = numero forte e recente, 1 = idea senza numeri). La colonna «dove» è scritta dagli agenti che hanno raggruppato gli studi e controllato il registro con grep.


### Nuove (mai provate): 52 famiglie, 1270 studi

| Famiglia | Studi | Voto più alto | Dove o perché |
|---|---|---|---|
| Ratei (accruals), qualità degli utili, manipolazione (M-score) e profilo di sopravvalutazione | 176 | 3 | Mai nominata nel registro (grep accrual: zero). Quattro pezzi la davano scartata: famiglia «conti» (prove 31, 39, 41) e filtro della raccolta (Accruals non è fra i segnali nuovi e fattibili che tengono nel 2015-2024: deduzione da IDEE_DA_SSRN sez. 2) |
| Umore: meteo, luce, luna, sport, tempeste geomagnetiche, eventi naturali | 110 | 2 | Mai nominata (grep meteo/luna: zero); cinque pezzi la davano scartata come i calendari rari; il calcio è fra i dati che non abbiamo (5b) |
| Ricerca e sviluppo, brevetti, pubblicità e capitale organizzativo | 105 | 3 | Mai nominata (grep R&S/brevetti: zero). Brevetti non fattibili (PatentsRD con dati finiti prima del 2015, manca il collegamento brevetti-ticker); R&S e spese generali dai 10-K fattibili; RD, AdExp e OrgCap della raccolta non fra i nuovi che tengono (deduzione); quattro pezzi la davano scartata |
| Premio di illiquidità (Amihud, spread, giorni a zero, rotazione bassa) | 88 | 2 | Mai provata come fattore (grep illiquid/Amihud: zero). Tre pezzi la davano non fattibile: il premio vive nei titoli che costano di più, dove le prove sulle piccole (27, 29, 32, 34) sono morte per i costi; 1089824 e 7365338 dicono che è sparito |
| Rischio di crollo del singolo titolo (crash risk, Trouble Score) | 88 | 2 | Mai provata (grep: zero). Un pezzo (59 studi) la dava scartata come parente della coasimmetria (I118), della lotteria (prova 70) e dello «SPY a tempo» |
| Altro: studi isolati nuovi senza meccanismo comune | 82 | 2 | Isolati, quasi tutti voto 1 e solo titolo: nessuna priorità |
| Crescita degli attivi e degli investimenti | 45 | 3 | Mai nominata (grep: zero); un pezzo la dava scartata con la famiglia «conti»; AssetGrowth è nella raccolta e non fra i nuovi che tengono (deduzione); parente della prova 39 |
| Beta del titolo verso il VIX e la volatilità aggregata | 37 | 2 | Mai provata per titolo (le prove 44, 52, 69 usano il VIX sull'indice). Un pezzo la metteva con la coasimmetria (I118). Lo studio 3088749 dice che l'alfa è sparito dopo il 2000; betaVIX è nella raccolta Open Source Asset Pricing e non compare fra i segnali nuovi che tengono (deduzione da IDEE_DA_SSRN sez. 2) |
| Esposizione dei titoli a fattori macro e d'incertezza (beta all'EPU, inflazione, disoccupazione, dispersione, capitale degli intermediari; azioni procicliche) | 36 | 2 | Mai provata per titolo (la prova 50 usa l'EPU solo sull'indice; I58). Un pezzo vedeva il capitale degli intermediari come altro «SPY a tempo». Beta stimati: t atteso basso su 9 anni |
| Altri eventi societari rari (statuto 8-K 5.03, ESPP, pensioni, classifiche dei marchi, premi IR) | 36 | 2 | Mai provati (grep: zero); un pezzo li metteva con la famiglia degli eventi (prove 10, 46, 51); pochi eventi l'anno fra le grandi |
| Cassa, debito, leva e linee di credito delle aziende | 35 | 2 | Mai provata (grep: zero); un pezzo la dava scartata (cfp scartato in 5b); Cash e Leverage della raccolta non fra i nuovi che tengono (deduzione) |
| Attenzione misurata con le visite a Wikipedia e le ricerche (Google, SEC) | 34 | 2 | Mai provata (grep Wikipedia: zero). Un pezzo la dava non fattibile per Google Trends, ma le visite a Wikipedia sono gratuite dal luglio 2015 |
| Chi compra: rendimento dell'acquirente dopo l'acquisizione (letta a fondo) | 27 | 2 | Mai provato il lato dell'acquirente (la prova 51 compra la preda); dati come la prova 51 (archivio notizie di Alpaca) |
| Volume anomalo e premio del volume alto (riconoscimento degli investitori) | 27 | 2 | Mai provato il premio del volume alto (grep: zero); tre pezzi lo davano scartato o provato: VolumeTrend scartato in 5b (t 1,3 a pesi per valore), I96 scartata, prova 35 in giornata |
| Prezzo nominale dell'azione e azioni a prezzo simile | 26 | 2 | Mai provata come segnale (grep: zero); un pezzo la dava scartata con la dimensione; parente lontana della lotteria (prova 70); il segnale Price della raccolta non è fra i nuovi che tengono (deduzione) |
| Inversione di medio e lungo periodo (perdenti di 1-5 anni) | 24 | 2 | Mai provata (grep: zero); tre pezzi la davano non fattibile (2 finestre indipendenti di 3-5 anni nel 2016-2024) o scartata; LRreversal della raccolta non fra i nuovi che tengono (deduzione) |
| Giorno della settimana, effetto lunedì e fine settimana | 23 | 1 | Mai provata a sé (grep lunedì: solo la prova 48). Due pezzi la davano scartata: famiglia dei giorni speciali bocciata quattro volte (prove 6, 9, 14, 40) e forma «SPY a tempo»; effetto noto e in gran parte sparito |
| Industrie guida e grandi che anticipano le piccole (letta a fondo) | 22 | 2 | Mai provato il ritardo fra industrie o fra grandi e piccole (la prova 56 usa i legami delle notizie); un pezzo la metteva con la 56; IndRetBig della raccolta non fra i nuovi che tengono (deduzione); in giornata non fattibile |
| Premi nuovi dai conti e dai rischi (tempi dei flussi di cassa, riallocazione del capitale, rischio di salto) | 17 | 2 | Mai provata (grep: zero); non nella raccolta |
| Numeri tondi e cifra di sinistra (letta a fondo) | 16 | 3 | La prova 61 usa supporti e resistenze a 50 sedute, non i numeri tondi (grep tond: zero); un pezzo la dava provata con la 61 |
| Geografia: economia locale, prezzi delle case e distanza della sede | 16 | 2 | Mai provata (grep: zero); sede dalla SEC e dati FRED per Stato; pochi titoli per Stato |
| Reputazione: dipendenti e clienti soddisfatti, aziende ammirate | 15 | 2 | Mai provata (grep: zero); due pezzi la davano non fattibile: ACSI, Fortune e Glassdoor senza storico gratuito comodo; segnali annuali (circa 9 osservazioni) |
| Giorno dello stacco del dividendo (ex-day) (letta a fondo) | 15 | 2 | Mai provato il giorno dello stacco (grep stacco/ex-div nel registro: zero; le prove 40 e 55 guardano pagamento e mese); due pezzi lo davano provato con quelle |
| Annunci di dividendi: speciali, inizi, riprese, aumenti (letta a fondo) | 13 | 3 | Mai provati (le prove 40 e 55 sono di calendario; grep speciale: zero) |
| Scelta degli ETF di paese con dati del paese (indicatore anticipatore OCSE, qualità) | 13 | 2 | Mai provato l'indicatore anticipatore (le prove 5 e 26 usano la tendenza); un pezzo dava non fattibili gli altri dati per paese (valutazioni, flussi) |
| Frazionamenti e raggruppamenti di azioni (eventi) | 12 | 2 | Nel registro «split» compare solo come correzione dei prezzi (prova 39); pochi casi nell'S&P 500 per anno |
| Parità di rischio fra azioni, obbligazioni, oro e materie prime | 12 | 2 | Mai provata a pesi fissi (grep: zero); un pezzo la dava provata con la gestione per volatilità (prova 15); vicine prove 26, 37, 66 e I85; non è un vantaggio sullo SPY ma una costruzione |
| Effetto disposizione e plusvalenze latenti (forma a V) e altri errori di giudizio | 10 | 2 | Mai provata (grep disposizione/plusvalenze: zero); un pezzo la dava scartata con il massimo di 52 settimane |
| Forma del percorso dei prezzi (convessità, R², entropia, rugosità, Hurst, ambiguità) | 10 | 3 | Mai provata (grep convessità/Hurst: zero); un pezzo metteva Hurst ed entropia con la bassa volatilità |
| Rischio di liquidità (beta verso la liquidità del mercato, liquidità estrema) | 9 | 2 | Mai provata (grep: zero); calcolabile con prezzi e volumi; beta stimato, t atteso basso; il beta di Pastor-Stambaugh è nella raccolta e non fra i nuovi che tengono (deduzione) |
| Multinazionali, vendite all'estero ed esposizione al cambio | 9 | 2 | Mai provata; vendite estere dai 10-K da verificare |
| Durata dei flussi di cassa (duration) dell'azione | 8 | 2 | Mai provata (grep: zero); vicina a valore e redditività (prove 12, 31); EquityDuration è nella raccolta (deduzione) |
| Acquisti aggregati dei dirigenti come segnale sull'indice (letta a fondo) | 8 | 3 | Mai provata sull'indice; dati già nostri (moduli 4); forma «SPY al 98% o al 49%» bocciata più volte (prove 15, 16, 49, 50, 69) |
| Decisioni della FDA ed esiti delle sperimentazioni cliniche | 8 | 2 | Mai provata (grep FDA: zero); openFDA gratuito, ma biotech piccole e poco prestabili; un pezzo la dava non fattibile |
| Esposizione a un tema nelle notizie e instabilità linguistica | 7 | 2 | Mai provata (le prove 28, 29, 53 usano il tono); studio principale sulla Cina |
| Rendimenti dei mercati esteri che prevedono i singoli titoli americani | 7 | 1 | Mai provata in questa direzione (la prova 65 è l'inverso); un pezzo la metteva con la 65 |
| Cambi di nome verso un tema di moda (IA, .com) | 6 | 2 | Mai provata; 38 annunci in 10 mercati 2022-2026, quasi tutti nel periodo chiuso, piccole |
| Misure nuove dalla distribuzione dei rendimenti giornalieri (DRIF, semivarianza) | 6 | 3 | Mai provata; dichiara di assorbire anomalie già bocciate da noi (prove 3, 11, 57, 70) |
| REIT: prevedibilità, liquidità e ritardi regionali | 5 | 1 | Mai provata; pochi ETF e dati di settore |
| Ritardo del prezzo nel seguire le notizie del mercato (price delay) | 3 | 2 | Mai provata (grep: zero); PriceDelay è nella raccolta e non fra i nuovi che tengono (deduzione) |
| Volatilità dei fondamentali di bilancio (letta a fondo) | 3 | 3 | Mai provata; famiglia «conti» (prove 31, 39, 41 bocciate); parente di EarningsConsistency (scartato in 5b, t 1,3 a pesi per valore) |
| Il dollaro e la politica monetaria come segnale sulle azioni | 3 | 2 | Mai provata (la prova 43 è il carry delle valute); sull'indice è la forma «SPY a tempo» |
| Classifica di lungo periodo fra ETF (2-4 anni) e Dogs of the World (letta a fondo) | 3 | 3 | Mai provato l'orizzonte 2-4 anni su ETF né l'inversione annuale fra ETF di paese (prove 5, 13, 26, 33 su altri orizzonti) |
| Orario e giorno dei depositi alla SEC (sera, venerdì) (letta a fondo) | 2 | 1 | Mai provata come segnale a sé (la prova 58 guarda il ritardo sui conti); l'orario di accettazione è nei nostri dati SEC |
| Voti del Congresso sulle leggi che toccano le industrie (letta a fondo) | 2 | 2 | Mai provata; diversa dalle operazioni dei parlamentari (scartate) |
| Lettere di commento della SEC e richieste FOIA | 2 | 2 | Mai provata (grep: zero); dati EDGAR gratuiti ma serve il segreto SEC_CONTATTO (come la prova 42) |
| Azioni del vizio (tabacco, alcol, gioco) | 2 | 2 | Mai provata; sinAlgo della raccolta non fra i nuovi che tengono (deduzione) |
| Accelerazione del momento | 2 | 2 | Mai provata; famiglia del momento bocciata |
| Squilibrio fra giorni su e giù del mese (binary bias) (letta a fondo) | 2 | 3 | Mai provata (grep: zero); parente dell'inversione a un mese (prove 3, 11, 57) e della lotteria (prova 70) |
| Giorni dei dati EIA sulle scorte di gas (letta a fondo) | 1 | 2 | Mai provata: nessuna materia prima nel registro (grep UNG/gas: zero) |
| Attività degli sviluppatori su GitHub | 1 | 1 | Mai provata; campione di 90 giorni e pochi titoli |
| Momento dello stesso giorno della settimana | 1 | 2 | Mai provata; famiglia del momento bocciata |

### Già in coda nel registro: 7 famiglie, 516 studi

| Famiglia | Studi | Voto più alto | Dove o perché |
|---|---|---|---|
| Posizioni dei gestori e degli istituzionali (13F, idee migliori, herding) | 270 | 3 | I70 «per ora no» (45 giorni di ritardo, serve SEC_CONTATTO); IDEE_DA_SSRN 5b (13F con 3-4 titoli per gamba) |
| Coppie e arbitraggio statistico (azioni ed ETF) | 102 | 2 | I71 «per ora no» (famiglia del rimbalzo, vantaggio quasi sparito dopo il 2002) |
| Modelli linguistici e agenti che scelgono i titoli | 49 | 1 | I24 solo in avanti (il modello ha già letto il passato); area trader_ai/ |
| SKEW, VIX a 9 giorni, VVIX e dispersione implicita | 33 | 2 | I72 aperta; I95 scartata |
| Attivisti (13D) e passaggio da 13G a 13D | 30 | 2 | Prova 42 ferma in attesa del segreto SEC_CONTATTO; I43 |
| Dimensionamento e leva (Kelly, tetto al drawdown, leva sulla miscela) | 22 | 1 | I85 (leva 1,25 e 1,5); prove 14, 15 |
| Volatilità e straddle prima dei conti | 10 | 1 | I64 (dati delle opzioni da verificare) |

### Già provate: 48 famiglie, 5099 studi

| Famiglia | Studi | Voto più alto | Dove o perché |
|---|---|---|---|
| Deriva dopo i conti e reazione alle sorprese (anche filtrata per attenzione, testo, scoperto) | 371 | 3 | Prove 10, 20, 21, 34; I6, I13, I36; Martineau «Rest in peace PEAD»; versioni non americane non fattibili |
| Momento dei titoli (12 mesi, solo lungo, condizionato, crolli del momento) | 358 | 3 | Prova 13 (Sharpe 0,59 contro 0,84), I15; IDEE_DA_SSRN 5b (momento di giorno, Mom12mOffSeason) |
| Tono e sentimento delle notizie sul titolo (anche con modelli linguistici) | 318 | 3 | Prove 28, 29, 46, 53, 56; I26; IDEE_DA_SSRN 5b (notizie della notte) |
| Acquisti e vendite dei dirigenti (Form 4), piani 10b5-1 e opzioni ai dirigenti | 295 | 3 | Prove 18, 19, 27, 36 (bocciate: il vantaggio vive fuori seduta); I18-I22, I54; IDEE_DA_SSRN 5b. Le assegnazioni di opzioni (649804, un pezzo le dava nuove) sono nei moduli 4, mai provate a sé |
| Bassa volatilità, beta basso (BAB), volatilità idiosincratica e minima varianza | 282 | 3 | Prova 12 (Sharpe 0,64 contro 0,84, bocciata), I14; IDEE_DA_SSRN 5a (bassa beta). Le aziende con dividendo come difesa nei ribassi (2520913, un pezzo la dava nuova) sono la stessa inclinazione difensiva |
| Modelli di previsione della volatilità (HAR, GARCH, reti) | 219 | 2 | Solo per dimensionare (prove 15, 69); non è un segnale di direzione |
| Vendite allo scoperto: interesse corto, volume FINRA, scoperto prima degli eventi | 207 | 2 | Prove 24, 32, 49, 60; I34, I72 |
| Redditività, qualità e formule di bilancio (utile lordo, QMJ, Piotroski, Magic) | 203 | 3 | Prova 31 (t 1,06, FAIL del revisore), I33, I66, I124 (pista 1), prova 63; IDEE_DA_SSRN 5b FSCORE |
| Giorni della banca centrale e degli annunci macro programmati | 195 | 3 | Prova 7 (bocciata per poco, nella miscela), prove 9, 14, 54; I102 (notti prima dei dati) in coda; I67; banche centrali estere non negoziabili sul demo |
| VIX, premio per la varianza e paura come segnale sull'indice | 190 | 3 | Prove 15, 44, 52, 69; I104 scartata; I112 |
| Aziende collegate: clienti, fornitori, concorrenti, notizie e comovimento | 190 | 3 | Prova 56 (t −0,22), I63; IDEE_DA_SSRN 5a (Cohen-Frazzini, Pinchuk) e 5b (Hoberg-Phillips). Concorrenti dopo licenziamenti o cambi del capo (un pezzo li dava nuovi) stessa famiglia |
| Analisi tecnica: medie, oscillatori, supporti, figure, Fibonacci | 159 | 2 | Prova 61 (sei indicatori), 68, I82 |
| Inversione di breve periodo e rimbalzo dopo forti movimenti | 145 | 3 | Prove 3, 11, 57; I3, I68; IDEE_DA_SSRN 5b (inversione di fine giornata, rimbalzo intorno ai conti) |
| Gestione con la volatilità e relazione rischio-rendimento dell'indice | 130 | 3 | Prova 15 (nella miscela), I16, I85 |
| Testi dei bilanci, dei depositi SEC e delle chiamate sui conti | 127 | 3 | Prova 41 (lazy prices, t 0,79), prove 28-29; I40; IDEE_DA_SSRN 5b (densità del linguaggio, concorrenti nei 10-K); trascrizioni non gratuite |
| Vendere o comprare volatilità (future VIX, VXX, SVXY, opzioni sull'indice) | 127 | 3 | Prove 44, 52, 59, 64; I119 scartata |
| Tendenza su indici, titoli ed ETF (medie mobili, time series momentum) | 117 | 3 | Prove 5, 26, 61 |
| Azioni lotteria (MAX), asimmetria realizzata, salti e azioni meme | 110 | 3 | Prova 70 (t −0,17), I113; IDEE_DA_SSRN 5a (MaxRet t 0,6) |
| Rotazione fra classi, paesi ed ETF (momento duale, GTAA) | 103 | 3 | Prove 5, 26, 33; I28; IDEE_DA_SSRN 5a (Faber) |
| Rendimento della notte contro il giorno | 93 | 3 | Prova 4 (SPY e QQQ solo di notte: Sharpe con i costi 0,54 e 0,60 contro 0,87 e 0,92, bocciata); I9 (ordini d'asta) in coda; IDEE_DA_SSRN 5b: Night Moves, tiro alla fune, il giorno distrugge la notte scartati |
| Quotazioni, lock-up, SPAC e IPO sopra la forchetta | 93 | 3 | Prova 62 (bocciata), I86; lock-up e scoperto su titoli appena quotati non fattibili (I49); IPO sopra la forchetta (7150578, un pezzo la dava nuova) solo 98 casi e serve lo scoperto |
| Schemi in giornata: aperture, ultima mezz'ora, VWAP, rotture, gap | 90 | 3 | Prove 1, 2, 17, 22, 47, 68, 71, 72 bocciate; il riempimento del gap (un pezzo lo dava nuovo) non provato a sé ma stessa famiglia uccisa dai costi |
| Emissione netta, aumenti di capitale, convertibili e finanziamento esterno | 86 | 3 | Prova 39 (t 0,53, bocciata), I42, I66; IDEE_DA_SSRN 5a (XFIN, NetEquityFinance). Gli annunci di convertibili come evento (430982, un pezzo li dava nuovi) non provati; convertibili a prezzo variabile non fattibili |
| Cambio del mese, fine mese e giorni speciali dell'indice (corsa ai contanti) | 79 | 3 | Prove 6, 9, 14, 40, 66 e 66b bocciate; I116 scartata, I91; IDEE_DA_SSRN 5b: paga a metà mese, momento nella prima metà del mese (Hong e Yu) |
| Entrate e uscite dagli indici e ricostituzioni | 79 | 2 | Prova 8 (−1,56% per evento, t −0,8), I12; I89 e I90 scartate; Greenwood e Sammon: effetto sotto l'1% |
| Fusioni e acquisizioni: arbitraggio sulla preda, voci, scorpori | 69 | 2 | Prova 51 (t 5,68 sui chiusi ma Sharpe 0,28), I59; I90 (scorpori) scartata |
| Rotazione e momento dei settori | 67 | 3 | Prova 33 (t 0,07); I35; I126 in coda (pista 5) |
| Informazione dalle opzioni sull'indice (put/call, distribuzione implicita, rendimenti delle opzioni) | 64 | 1 | Prove 59, 64, 69; I62, I84; put/call non gratuiti |
| Giudizi, previsioni, guidance e copertura degli analisti | 58 | 2 | Prova 53 (bocciata), prova 62; I61 e I86 in coda; stime IBES e consenso non gratuiti |
| Sconto e premio di fondi chiusi ed ETF sul valore netto | 50 | 2 | Prove 67 e 67b, I101; I110 scartata; arbitraggio in giornata fra ETF gemelli non fattibile |
| Copertura dei market maker, 0DTE, scadenze e pinning | 48 | 3 | Prove 45, 45b, 47, 48; I52, I55, I56; pinning non fattibile |
| Premio dei giorni dei conti e rendimento intorno al comunicato | 41 | 3 | Prova 30 (t −1,19), I32; I121 scartata; plusvalenze latenti e volume all'annuncio come filtro di questa famiglia |
| Incertezza della politica economica sull'indice | 40 | 2 | Prova 50 (bocciata), I58 |
| Dividendi regolari: mese, giorni di pagamento e reinvestimento | 39 | 3 | Prove 40 e 55 (+0,17% al mese lordo, cancellato dai costi), I41, I46, I69, I80 |
| Mercati esteri e orari diversi (fondi dei paesi esteri, ADR, Tokyo-New York) | 38 | 2 | Prova 65 (Sharpe −1,88 con i costi), I87; IDEE_DA_SSRN 5b (IBS) |
| Autocorrelazione e rimbalzo dell'indice dopo cadute | 34 | 3 | Prova 61 (RSI a 2 sedute: effetto sparito); IDEE_DA_SSRN 5a (Baltussen) |
| Dimensione: piccole contro grandi | 29 | 2 | Prove 27, 29, 32, 34 e 63 bocciate; IDEE_DA_SSRN 5a (dimensione fra i fattori classici) |
| Pesi uguali contro capitalizzazione e indicizzazione per fondamentali | 27 | 2 | Confronto nelle prove 11-13: Sharpe 0,72-0,73 contro 0,84-0,91 dello SPY |
| Eventi negativi dell'azienda (Wells notice, attacchi informatici 8-K 1.05, cause, frodi, scandali) | 25 | 2 | Famiglia della prova 46 (il calo arriva prima di poter entrare); Wells notice e 8-K 1.05 mai provati a sé (grep: zero); lato corto su titoli in difficoltà poco prestabile |
| Stop-loss, stop mobile e uscite | 18 | 2 | Stop dentro le prove 2, 17, 47; tre pezzi la davano nuova: come regola a sé mai provata, ma non è un segnale e gli studi dicono che gli stop stretti tolgono rendimento |
| Data e ritardi dei comunicati e dei depositi | 17 | 3 | Prova 58 (t −0,65), I65 |
| Stagionalità dello stesso mese per titoli e fattori | 14 | 3 | Prova 38 (t −0,28, bocciata), I45; IDEE_DA_SSRN 5a (MomSeasonShort t 0,4) |
| Obbligazioni del Tesoro, aste e correlazione azioni-obbligazioni | 14 | 2 | Prove 37 e 66 (bocciate); I48 non si prova (dopo il 2014 l'effetto delle aste non c'è); I91, I100 |
| Carry delle valute e cambi su azioni e paesi | 13 | 1 | Prova 43 (bocciata), I47; IDEE_DA_SSRN 5b valute fra i mercati che non abbiamo; I99 scartata |
| Uscite e successioni del capo azienda e governo d'impresa | 9 | 2 | Prova 46 (il calo arriva prima di poter entrare), I54; governance a pagamento |
| Coperture dalle code e parti che guadagnano nelle crisi | 9 | 1 | I44, I53; prove 37b, 44, 45b, 59 |
| Ribilanciamento dei fondi 60/40 | 5 | 2 | Prove 37 e 37b |
| Ampiezza del mercato e nuovi massimi/minimi come timing | 5 | 2 | Prova 16 |

### Già scartate: 28 famiglie, 3218 studi

| Famiglia | Studi | Voto più alto | Dove o perché |
|---|---|---|---|
| Previsione del rendimento dell'indice con valutazioni, macro, consumi e dati aggregati | 688 | 3 | I109 scartata (Goyal, Welch e Zafirov); IDEE_DA_SSRN 5a |
| Apprendimento automatico, reti neurali, rinforzo e alfa formulaici | 389 | 2 | I108 scartata il 6 dic 2026 (dopo i costi e dopo il 2005 non regge); IDEE_DA_GITHUB sez. 5; IDEE_DA_SSRN 5b (Alpha191, Singha) |
| Metodo: zoo dei fattori, decadimento dopo la pubblicazione, test multipli, trappole del backtest, costi | 296 | 2 | Non è una strategia; già usato: IDEE_DA_SSRN sez. 1-2, I73-I78, I79, METODO.md |
| Regimi, bolle, crolli e allarmi per uscire dall'indice (HMM, LPPLS, correlazioni) | 243 | 3 | IDEE_DA_SSRN 5b (modello a salti, sesta prova dello «SPY dentro o fuori»); prove 5, 15, 16; LPPLS (3076609, un pezzo la dava nuova) stessa famiglia |
| Tempismo, momento e miscela dei fattori, anche condizionati al sentimento | 235 | 3 | IDEE_DA_SSRN 5b: i fattori puri non si negoziano; famiglia del momento bocciata |
| Valore e fattori classici (B/M, E/P, multipli, cfp) | 193 | 3 | IDEE_DA_SSRN 5a fattori classici (prove 12, 13, 31, 39 bocciate); 5b cfp t 0,6-1,4 sulle grandi; Chen e Velikov (IDEE_DA_GITHUB) |
| Calendari rari: gennaio e vendite fiscali, vendi a maggio/Halloween, feste, ora legale, venerdì 13; stagionalità opposta dei Treasury | 120 | 2 | IDEE_DA_SSRN 5b nomina gennaio e «vendi a maggio» fra i calendari rari (2-9 casi per idea nel 2016-2024). Due pezzi davano nuove le vendite fiscali (grep perdite fiscali: zero) e la stagionalità dei Treasury (891215), che è lo specchio di «vendi a maggio» su IEF/TLT; la prova 66 è un'altra idea |
| Rischio di fallimento, dissesto, leva e vincoli finanziari (OScore) | 112 | 2 | IDEE_DA_SSRN 5b: OScore sulle grandi t 0,7, gamba corta di 44 titoli; Chapter 11 e piccole in dissesto non fattibili |
| Sentimento aggregato e sondaggi (Baker-Wurgler, AAII, fiducia) | 106 | 2 | I94 e I105 scartate; famiglia «SPY al 98% o al 49%» (prove 49, 50, 69); il sondaggio AAII (un pezzo lo dava nuovo) ha la stessa forma |
| Ordini e comportamento dei piccoli investitori (Robinhood, squilibrio) | 104 | 2 | IDEE_DA_SSRN 5b (replica: dal 2016 non prevede più le grandi; servono gli scambi uno per uno); IDEE_DA_GITHUB sez. 5 |
| Elezioni, presidenti, partiti e ciclo politico | 100 | 2 | IDEE_DA_SSRN 5b calendari rari (elezioni); prova 50 |
| Petrolio, oro, materie prime e noli come segnale per borsa e settori (anche litio) | 83 | 3 | IDEE_DA_SSRN 5b: «il petrolio prevede la borsa» morto dopo la pubblicazione; I93 e I98 scartate; prova 26. Il litio (un pezzo lo dava nuovo) è la stessa idea |
| Eventi rari e geopolitici (guerre, dazi, terrorismo, pandemia, disastri, uragani) | 81 | 2 | IDEE_DA_SSRN 5b calendari rari; eventi unici senza regola ripetibile. Uragani e assicurazioni (960999, un pezzo li dava nuovi): due soli uragani nello studio |
| Coasimmetria, beta di coda e rischio di coda nel cross-section | 74 | 2 | I118 scartata dallo scettico (1994-2014: 0,03% al mese, t 0,18), solo in avanti dal gennaio 2027 (pista 3). Un pezzo dava nuovo il beta di coda di Kelly e Jiang: è lo stesso meccanismo |
| Riacquisti di azioni proprie | 65 | 3 | I122 scartata dallo scettico (pista 6: si riapre con almeno 300 casi); IDEE_DA_SSRN 5b finestre dei riacquisti |
| Fondi a leva: decadimento, ribilanciamento di fine giornata, flussi | 63 | 3 | IDEE_DA_SSRN 5b (vendere TQQQ e SQQQ insieme: niente storico del prestito); I51; I105-I107; un pezzo dava nuovo il decadimento: è la stessa idea |
| Tono, testo e sorprese della politica monetaria (comunicati, verbali, discorsi, slancio monetario) | 46 | 2 | I123 scartata (t −0,69 già nello studio, IDEE_DA_SSRN sez. 4 n. 8); prove 7, 14, 54 |
| Massimo di 52 settimane, momento residuo e ancoraggi ai prezzi di riferimento | 36 | 3 | IDEE_DA_SSRN 5a fattori classici; 5b tendenza sui massimi storici |
| Costruzione del portafoglio (Markowitz, pesi parametrici, LASSO) | 35 | 2 | Miscela a pesi fissi (prova 25, I30): con dati corti l'ottimizzatore stima rumore; IDEE_DA_GITHUB sez. 5 |
| Regimi macro, inflazione e rotazione dei settori | 33 | 2 | IDEE_DA_SSRN 5b (bussola dell'inflazione: periodo chiuso, famiglia della prova 33); prova 33 bocciata (t 0,07). Il pezzo nuovo 6370278 è la stessa rotazione |
| Tassi, curva, spread di credito e recessioni come segnale per la borsa (anche HYG contro IEF) | 29 | 3 | I99 e I109 scartate; famiglia «SPY dentro o fuori»; la rotazione HYG/IEF (un pezzo la dava nuova, un solo studio, voto 1) è la stessa forma |
| Operazioni dei parlamentari e dei politici | 25 | 3 | IDEE_DA_GITHUB sez. 5: 26 pb peggio del mercato in sei mesi (Belmont e altri 2022); un pezzo dava nuovo lo studio sui senatori |
| Altro: isolati già coperti | 17 | 2 | Condizionano anomalie già bocciate sulle grandi |
| Aste di chiusura e pressione dei prezzi alla chiusura | 15 | 1 | I92 scartata dal revisore il 5 dic 2026; prove 1, 45, 47; IDEE_DA_SSRN 5b anomalie alla chiusura |
| Stagionalità della mezz'ora e ora del giorno (aste di apertura) | 10 | 3 | IDEE_DA_SSRN 5b: due giri al giorno o pochi pb a mezz'ora; secondo gli autori serve a scegliere quando eseguire |
| Altri segnali isolati della raccolta (roaq, cfp, portafoglio ordini, EarningsConsistency) | 10 | 3 | IDEE_DA_SSRN 5b: t 0,6-1,4 sulle grandi o a pesi per valore |
| Azioni a doppia classe e ADR | 7 | 2 | I103 scartata dal revisore |
| Stagionalità degli utili, delle vendite e dei ratei per trimestre | 3 | 2 | I117 scartata dallo scettico (Sharpe lordo 0,49, costi 30-36 pb); I125 (stagionalità delle vendite) in coda come pista 2 |

### Non fattibili con i nostri dati o il nostro conto: 17 famiglie, 1056 studi

| Famiglia | Studi | Voto più alto | Dove o perché |
|---|---|---|---|
| Social, forum, meme, influencer e attenzione online dei piccoli | 248 | 2 | IDEE_DA_SSRN 5b: social fra i dati che non abbiamo; Twitter, Reddit, StockTwits senza storico gratuito |
| ESG, clima, carbonio e azioni responsabili | 138 | 1 | IDEE_DA_SSRN 5b: ESG fra i dati che non abbiamo |
| Segnali dalle opzioni dei singoli titoli | 130 | 2 | IDEE_DA_SSRN 5b: non gratuite; il demo non fa opzioni |
| Flussi dei fondi comuni ed ETF, vendite forzate, window dressing, proprietà degli ETF | 121 | 3 | IDEE_DA_SSRN 5b (fondi comuni non gratuiti); I105-I107 scartate |
| Altro: isolati non fattibili | 93 | 2 | Mercati o dati che non abbiamo |
| Microstruttura: flusso degli ordini, PIN, VPIN, book, alta frequenza | 89 | 2 | IDEE_DA_SSRN 5b: servono gli scambi uno per uno; il VPIN (un pezzo lo dava nuovo) si calcola con le barre ma prevede un solo episodio (flash crash 2010) |
| Costo del prestito, vincoli allo scoperto, mancate consegne, short squeeze | 51 | 3 | Storico del costo del prestito a pagamento (I110); Alpaca presta solo titoli facili (I49) |
| Disaccordo e dispersione delle stime | 44 | 2 | Stime degli analisti e dispersione con opzioni non gratuite (IDEE_DA_SSRN 5a e 5b) |
| Dati alternativi e capitale umano (offerte di lavoro, reclami, classifiche, demografia) | 37 | 2 | Dati non gratuiti o non puntuali |
| Sorprese dei dati macro e dell'inflazione: reazione di indice e settori | 33 | 2 | Mai provata (grep inflazione/CPI: zero); un pezzo la dava nuova, ma la sorpresa va misurata contro il consenso, che non è gratuito; i prezzi alla produzione per industria (BLS) lo sono; I102 copre le notti prima dei dati |
| Future: momento, carry, base, CTA e posizioni CFTC | 20 | 2 | IDEE_DA_SSRN 5b: future non sul demo; I93 scartata |
| Banche: capitale, dimensione e rischio sistemico | 17 | 2 | Poche decine di banche nell'S&P 500, Call Report non usati; un pezzo la dava nuova, uno scartata |
| L'intelligenza artificiale come evento (shock dei modelli, aziende esposte) | 16 | 2 | Eventi unici 2022-2026, quasi tutti nel periodo chiuso |
| Registri degli accessi e scaricamenti da EDGAR | 7 | 2 | IDEE_DA_SSRN 5b: registri EDGAR fra i dati che non abbiamo |
| Declassamenti e credit watch del rating sulle azioni | 5 | 2 | Mai provata sulle azioni (I97 riguarda le obbligazioni); rating storici non gratuiti |
| Mercati di previsione (Polymarket, Kalshi) | 5 | 2 | Storico corto, quasi tutto nel periodo chiuso |
| Le obbligazioni di un'azienda anticipano la sua azione | 2 | 2 | Prezzi TRACE non pronti gratis (IDEE_DA_SSRN 5b) |

---

## Allegato B: le 30 famiglie nuove non lette a fondo, confrontate con la raccolta


**Fonte dei t.** il file dei segnali del primo giro (`IDEE_DA_SSRN.md`, sezione 2) (calcolo nostro sui rendimenti della raccolta di Chen e Zimmermann, release ottobre 2026; mesi dal gennaio 2025 tolti). Per ogni segnale tre t nel 2015-2024 dopo la pubblicazione: **tutte** (colonna `anni_2015_2024_dopo_pubbl_t`) / **solo grandi**, sopra il 20° percentile NYSE (colonna `solo_grandi_20pct_nyse_2015_2024_dopo_pubbl_t`) / **pesi per valore** (colonna `pesi_valore_2015_2024_dopo_pubbl_t`). I placebo hanno solo la prima versione («n.d.» nelle altre due). t semplice, senza costi; con 207 segnali a t ≥ 2 se ne aspettano circa 5 per caso.

**Regole del verdetto.** «Coperta dalla raccolta e non tiene» = i segnali che misurano lo stesso meccanismo (o i suoi parenti stretti, detto nel motivo) non arrivano a t ≥ 2 né fra le grandi né a pesi per valore. «Non tiene per un altro motivo» = c'è un segnale sopra 2 ma è di una famiglia già bocciata o smontata, oppure il meccanismo non è nella raccolta e la famiglia non ha un numero forte, ha pochi eventi, dati non gratuiti o la forma di una prova bocciata. «DA LEGGERE» = il meccanismo non è nella raccolta e ha un numero forte (indicativamente almeno 5% l'anno corretto per il rischio, detto anche fuori dalle piccole), oppure un segnale tiene fra le grandi senza essere di una famiglia bocciata. Nessun prezzo di mercato scaricato; nessun numero dei mesi dal 2 gennaio 2025.

**Altre fonti.** i file di lavoro del giro (meccanismo, evidenza e studio migliore), i riassunti degli studi tenuti (i file di lavoro del giro, i file di lavoro del giro, ricerca per parole), `stock/REGISTRO.md` (grep), `stock/IDEE_DA_SSRN.md` sezioni 2, 4 e 5b.

**Conto:** 9 coperte dalla raccolta e non tengono; 18 non tengono per un altro motivo; 3 DA LEGGERE.

| # | Famiglia | Segnali della raccolta e t (tutte / grandi / pesi per valore) | Verdetto | Motivo |
|---|---|---|---|---|
| 1 | Giorno della settimana, effetto lunedì e fine settimana (23 studi, voto max 1) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Forma «SPY a tempo» per giorno: la famiglia dei giorni speciali è bocciata quattro volte (prove 6, 9, 14, 40) e la settimana della scadenza è sparita (prova 48, dal 2020 t −1,14); voto massimo 1, lo studio migliore dice «profitti extra solo in una minoranza di casi»; 4 dei 5 studi tenuti trovati per parole hanno «nessun numero». |
| 2 | Esposizione dei titoli a fattori macro e d'incertezza (beta all'EPU, inflazione, disoccupazione, dispersione, capitale degli intermediari; azioni procicliche) (36 studi, voto max 2) | BetaBDLeverage (placebo) -0,97 / n.d. / n.d.; betaVIX 0,83 / 0,72 / 0,83; BetaTailRisk 0,82 / 0,99 / 1,57; BetaLiquidityPS -1,33 / -0,93 / -1,33; DownsideBeta (placebo) 1,01 / n.d. / n.d. | coperta dalla raccolta e non tiene | Il beta all'EPU per titolo non è nella raccolta, ma i beta verso fattori aggregati che ci sono (capitale degli intermediari, VIX, coda, liquidità) restano tutti sotto 2 fra le grandi e a pesi per valore; l'EPU sull'indice è la prova 50 (bocciata); il numero dello studio è +4,6% l'anno su 23 paesi (campione non visto) e non dice nulla delle grandi americane dopo il 2015. |
| 3 | Beta del titolo verso il VIX e la volatilità aggregata (37 studi, voto max 2) | betaVIX 0,83 / 0,72 / 0,83; BetaTailRisk 0,82 / 0,99 / 1,57; DownsideBeta (placebo) 1,01 / n.d. / n.d. | coperta dalla raccolta e non tiene | betaVIX (Ang e altri 2006) 0,72 fra le grandi e 0,83 a pesi per valore; il premio dichiarato è circa 2,5% l'anno. |
| 4 | Rischio di liquidità (beta verso la liquidità del mercato, liquidità estrema) (9 studi, voto max 2) | BetaLiquidityPS -1,33 / -0,93 / -1,33; betaRR (placebo) 0,62 / n.d. / n.d.; betaNet (placebo) 0,30 / n.d. / n.d.; betaCR (placebo) 0,10 / n.d. / n.d.; betaRC (placebo) -0,45 / n.d. / n.d.; betaCC (placebo) -0,51 / n.d. / n.d. | coperta dalla raccolta e non tiene | Il beta di Pastor-Stambaugh è negativo nelle tre versioni; i cinque beta di liquidità di Acharya-Pedersen (placebo) sotto 1 in valore; lo studio della liquidità estrema (+5,88% l'anno) si ferma al 2014. |
| 5 | Premio di illiquidità (Amihud, spread, giorni a zero, rotazione bassa) (88 studi, voto max 2) | Illiquidity -0,66 / -0,50 / -1,19; BidAskSpread -0,93 / -0,48 / -1,22; BidAskTAQ (placebo) -0,85 / n.d. / n.d.; zerotrade1M 0,21 / 0,18 / -0,40; zerotrade6M -0,03 / 0,13 / -0,46; zerotrade12M -0,04 / 0,05 / -0,59; std_turn 0,36 / 1,66 / -0,14; DolVol -0,17 / -1,68 / -2,15; ShareVol -0,32 / -0,92 / -0,21; VolMkt 1,25 / 0,18 / -1,16 | coperta dalla raccolta e non tiene | Nessuna misura di illiquidità arriva a 2 fra le grandi o a pesi per valore (Amihud −0,50 / −1,19); il volume in dollari è rovesciato (−2,15 a pesi per valore); la volatilità dello spread chiede le quotazioni TAQ, non gratuite. |
| 6 | Ritardo del prezzo nel seguire le notizie del mercato (price delay) (3 studi, voto max 2) | PriceDelayTstat -1,11 / -1,63 / -1,54; PriceDelaySlope -1,18 / -1,59 / -1,51; PriceDelayRsq -1,22 / -2,60 / -3,12; DelayAcct (placebo) -1,08 / n.d. / n.d.; DelayNonAcct (placebo) -0,36 / n.d. / n.d. | coperta dalla raccolta e non tiene | Tutte e tre le misure di Hou e Moskowitz sono negative; PriceDelayRsq è rovesciata fra le grandi (−2,60) e a pesi per valore (−3,12): hanno reso di più i titoli «veloci», cioè i giganti (Size a pesi per valore −1,71); è il contrario del meccanismo, non una conferma (lettura nostra). |
| 7 | Frazionamenti e raggruppamenti di azioni (eventi) (12 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Non è nella raccolta, ma i 3 studi tenuti sui frazionamenti trovati per parole non danno numeri (uno solo 2002-2006) e gli eventi fra le grandi sono pochi: i raggruppamenti sono quasi solo nelle piccole (numero degli eventi nell'S&P 500 stimato, non contato). |
| 8 | Rischio di crollo del singolo titolo (crash risk, Trouble Score) (88 studi, voto max 2) | Coskewness 2,25 / 2,41 / 2,25; CoskewACX 0,61 / 1,57 / 0,30; ReturnSkew 1,28 / 0,39 / 0,93; ReturnSkew3F 1,25 / 0,41 / 0,16; IdioVol3F 0,47 / 0,93 / 0,47; RealizedVol -0,32 / 0,09 / -0,32; MaxRet 0,58 / -0,03 / 0,58; OScore 2,96 / 0,70 / 0,75; FailureProbability (placebo) 1,21 / n.d. / n.d.; ZScore (placebo) 0,06 / n.d. / n.d.; AbnormalAccruals -0,53 / 0,85 / 0,25 | non tiene per un altro motivo | L'unico segnale sopra 2 fra le grandi è Coskewness (2,41 / 2,25), già smontata dallo scettico (I118, IDEE_DA_SSRN sezione 4, riga 3: zero nel 1994-2014); asimmetria, volatilità, rischio di fallimento e opacità restano sotto 2; MaxRet è la prova 70 (t −0,17). |
| 9 | Crescita degli attivi e degli investimenti (45 studi, voto max 3) | AssetGrowth 1,27 / 1,55 / -0,25; InvGrowth 2,00 / 0,48 / 0,64; ChInv 1,10 / -0,48 / -0,13; grcapx 1,74 / 1,51 / 0,81; grcapx3y 0,91 / 1,27 / -0,12; Investment 0,80 / 0,04 / 0,80; InvestPPEInv 0,25 / -0,28 / -2,06; ChInvIA -0,52 / -0,99 / 0,07; dNoa 0,39 / 0,06 / 0,18; NOA -0,26 / 0,81 / 1,51; GrLTNOA -1,45 / -1,74 / -1,24; DelLTI 1,30 / 1,35 / 1,35; hire 0,80 / 0,81 / -1,65; ChEQ 1,70 / 1,40 / 0,44; AssetGrowth_q (placebo) -0,39 / n.d. / n.d. | coperta dalla raccolta e non tiene | Il «20% l'anno anche fra le grandi» dello studio del 2008 non regge dopo: AssetGrowth 1,55 fra le grandi e −0,25 a pesi per valore; nessuna delle 15 misure di crescita arriva a 2 fra le grandi o a pesi per valore. |
| 10 | Cassa, debito, leva e linee di credito delle aziende (35 studi, voto max 2) | Cash -0,43 / -0,16 / 0,81; Leverage 0,70 / 0,89 / -0,56; BookLeverage -1,17 / -1,05 / -1,10; NetDebtFinance 1,13 / 0,13 / -2,44; NetDebtPrice 0,28 / -0,65 / 0,23; DebtIssuance -0,50 / -0,45 / 1,20; CompositeDebtIssuance -0,27 / -0,83 / -1,63; DelFINL 0,11 / 0,26 / -1,85; DelNetFin -0,61 / -0,26 / -0,60; ConvDebt 1,46 / 0,93 / -0,05; BPEBM -0,44 / -0,01 / 1,69; cashdebt (placebo) 1,52 / n.d. / n.d.; secured (placebo) 0,99 / n.d. / n.d.; KZ (placebo) 1,19 / n.d. / n.d.; WW (placebo) -0,80 / n.d. / n.d. | coperta dalla raccolta e non tiene | Cassa, leva, debito e vincoli finanziari tutti sotto 2 fra le grandi e a pesi per valore (NetDebtFinance rovesciato, −2,44); le linee di credito non usate non sono nella raccolta: caso al limite (+3,88-5,74% l'anno, studio del 2023, campione non visto), parenti tutti morti. |
| 11 | Durata dei flussi di cassa (duration) dell'azione (8 studi, voto max 2) | EquityDuration -0,28 / -1,18 / -0,28 | coperta dalla raccolta e non tiene | EquityDuration (Dechow, Sloan, Soliman 2004) −0,28 / −1,18 / −0,28: segno opposto a quello dello studio. |
| 12 | Ricerca e sviluppo, brevetti, pubblicità e capitale organizzativo (105 studi, voto max 3) | RD -0,58 / 0,46 / -0,30; RDcap -0,86 / 0,48 / -0,86; RDS -1,01 / 0,23 / -0,96; OperProfRD 1,41 / 1,84 / 1,41; CitationsRD 0,93 / 1,06 / 0,93; RDAbility 0,78 / -0,32 / -0,68; SurpriseRD -0,18 / -0,10 / 1,90; RDIPO 2,32 / 2,36 / 1,29; PatentsRD n.d. / 1,93 / n.d.; OrgCap 1,69 / 1,36 / 1,69; AdExp -0,33 / 0,20 / -0,75; GrAdExp 0,50 / 0,69 / 0,20; BrandInvest -1,02 / -0,01 / -1,10; BrandCapital (placebo) -1,08 / n.d. / n.d.; rd_sale (placebo) -1,37 / n.d. / n.d.; RD_q (placebo) -0,56 / n.d. / n.d. | non tiene per un altro motivo | L'unico sopra 2 fra le grandi è RDIPO (2,36; 1,29 a pesi per valore): vende le quotazioni recenti senza R&S, gamba corta di 29 titoli, fuori dall'S&P 500 (per entrarvi servono 12 mesi dalla quotazione); le misure di R&S, pubblicità, marchio e capitale organizzativo restano sotto 2 (OrgCap 1,36 / 1,69). |
| 13 | Reputazione: dipendenti e clienti soddisfatti, aziende ammirate (15 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Dati non gratuiti in forma storica comoda (ACSI, Fortune, Glassdoor) e segnale annuale (circa 9 decisioni nel 2016-2024); l'alfa scende da 6,91% a 3,16% con il quinto fattore. |
| 14 | Esposizione a un tema nelle notizie e instabilità linguistica (7 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Solo Cina 2010-2024 (anni del periodo chiuso compresi), nessun numero americano; i segnali dai testi delle notizie e dei bilanci sono bocciati tre volte (prove 28, 29, 41) e i giudizi degli analisti dalle notizie (prova 53). |
| 15 | Cambi di nome verso un tema di moda (IA, .com) (6 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | 38 annunci in 10 mercati 2022-2026, quasi tutti nel periodo chiuso e su piccole; gli studi vecchi sono 1978-2008 e Regno Unito, voto 1. |
| 16 | Decisioni della FDA ed esiti delle sperimentazioni cliniche (8 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Biotecnologie piccole e poco prestabili; i 7,0 punti a sei settimane hanno la finestra scelta dopo e il campione arriva al 2025 (periodo chiuso). |
| 17 | Umore: meteo, luce, luna, sport, tempeste geomagnetiche, eventi naturali (110 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Lo studio migliore è un test preregistrato dopo la pubblicazione: sopravvive 1 test su 9, circa 2 pb per deviazione standard di nuvolosità; la luna (3-5% l'anno sugli indici) è la forma «SPY a tempo»; meteo globale Sharpe 0,462 fino al 2012. |
| 18 | Geografia: economia locale, prezzi delle case e distanza della sede (16 studi, voto max 2) | IndRetBig 1,66 / 1,00 / 0,12; CustomerMomentum 0,69 / 0,94 / 0,69; iomom_cust -0,62 / -0,27 / 0,70; iomom_supp -0,42 / 0,00 / 0,96 | **DA LEGGERE** | Il ritardo geografico non è nella raccolta e ha un numero forte: 5-6% l'anno corretto per il rischio «anche fuori dalle piccole poco seguite» (2780139); sede dalla SEC e prezzi gratuiti. Contro: i ritardi fra aziende legate che ci sono (settore, clienti, fornitori) sono sotto 2 fra le grandi, e la prova 56 (legami dalle notizie) ha t −0,22. |
| 19 | Multinazionali, vendite all'estero ed esposizione al cambio (9 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | **DA LEGGERE** | Non nella raccolta; la ricerca per parole negli studi tenuti trova «Geographic Momentum» (1785641): i rendimenti dei mercati esteri pesati per le vendite estere prevedono le multinazionali americane, 135 pb al mese (16,2% l'anno) corretti per il rischio; dati: segmenti geografici dei 10-K e fondi esteri. Il numero della famiglia (+22 pb al mese) è debole; non verificato in quale famiglia sia finito lo studio 1785641. |
| 20 | Il dollaro e la politica monetaria come segnale sulle azioni (3 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Sull'indice è la forma «SPY a tempo» (IDEE_DA_SSRN sezione 4, riga 5: «settima prova»; prove 15, 16, 49, 50 bocciate); la parte sugli esportatori (due settimane) non ha numeri di profitto. |
| 21 | Parità di rischio fra azioni, obbligazioni, oro e materie prime (12 studi, voto max 2) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Non è un vantaggio sullo SPY ma un modo di pesare; le classi (TLT, IEF, GLD, DBC) sono già nella prova 26 (bocciata) e la gestione per volatilità nella prova 15 (bocciata dall'asticella); gli studi tenuti trovati per parole non danno numeri («miglior Sharpe», «nessun numero»). |
| 22 | Rendimenti dei mercati esteri che prevedono i singoli titoli americani (7 studi, voto max 1) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Voto 1, nessun numero («previsione fuori campione per un sottoinsieme di titoli»); il meccanismo dei mercati esteri si legge con la famiglia delle multinazionali (Geographic Momentum); il verso opposto è la prova 65 (bocciata per i costi). |
| 23 | REIT: prevedibilità, liquidità e ritardi regionali (5 studi, voto max 1) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Voto 1, nessun numero; circa 30 REIT nell'S&P 500 (stima), lo studio migliore riguarda spread e dimensione dei REIT. |
| 24 | Azioni del vizio (tabacco, alcol, gioco) (2 studi, voto max 2) | sinAlgo 0,72 / 0,95 / -0,51 | coperta dalla raccolta e non tiene | sinAlgo (Hong e Kacperczyk 2009) 0,95 fra le grandi, −0,51 a pesi per valore. |
| 25 | Attività degli sviluppatori su GitHub (1 studi, voto max 1) | — (nessun segnale della raccolta misura questo meccanismo) | non tiene per un altro motivo | Un solo studio, campione di 90 giorni e pochi titoli, voto 1. |
| 26 | Inversione di medio e lungo periodo (perdenti di 1-5 anni) (24 studi, voto max 2) | LRreversal -0,47 / 0,28 / 0,25; MRreversal -0,12 / 0,11 / 0,16; MomOffSeason 0,61 / 0,80 / 0,35; MomOffSeason06YrPlus 0,21 / 0,75 / 1,13; MomOffSeason11YrPlus -0,17 / -0,03 / -1,14; MomRev 0,93 / 1,84 / 2,31 | non tiene per un altro motivo | L'inversione pura non tiene (LRreversal 0,28 / 0,25; MRreversal 0,11 / 0,16). L'unico sopra 2 è MomRev (2,31 a pesi per valore, 1,84 fra le grandi), che combina momento e inversione: il momento puro fa di più (Mom6m 2,92 a pesi per valore), quindi lo porta il momento, famiglia bocciata (prove 13 e 33). Lo studio del 2026 (7442431) non mostra numeri. |
| 27 | Accelerazione del momento (2 studi, voto max 2) | Mom6m 1,83 / 2,24 / 2,92; Mom12m 1,91 / 1,50 / 1,79; IntMom 0,97 / -0,18 / 0,97; Mom12mOffSeason 2,17 / 2,26 / 2,11; ResidualMomentum 1,12 / 0,43 / 0,08 | non tiene per un altro motivo | Variante del momento, famiglia bocciata (prove 13 e 33) e già messa da parte in IDEE_DA_SSRN 5b nonostante Mom6m e Mom12mOffSeason sopra 2 fra le grandi; il numero dello studio (circa 2,5% l'anno lungo-corto) è debole. |
| 28 | Momento dello stesso giorno della settimana (1 studi, voto max 2) | Mom6m 1,83 / 2,24 / 2,92; Mom12m 1,91 / 1,50 / 1,79 | non tiene per un altro motivo | È una scomposizione del momento (il 70% viene dallo stesso giorno), non un premio nuovo; famiglia del momento bocciata (prove 13 e 33); l'analogo «momento dei soli rendimenti di giorno» fra le grandi rende meno del momento normale (IDEE_DA_SSRN 5b). |
| 29 | Volume anomalo e premio del volume alto (riconoscimento degli investitori) (27 studi, voto max 2) | VolumeTrend 2,83 / 2,18 / 1,35; MomVol 2,68 / 2,03 / 1,95; VolSD -0,32 / 0,31 / 0,03; std_turn 0,36 / 1,66 / -0,14; VolMkt 1,25 / 0,18 / -1,16; ShareVol -0,32 / -0,92 / -0,21; DolVol -0,17 / -1,68 / -2,15 | **DA LEGGERE** | Un segnale del volume tiene fra le grandi (VolumeTrend 2,18; MomVol 2,03, gamba di 16 titoli); il premio del volume alto dopo un giorno insolito (Gervais, Kaniel, Mingelgrin) non è nella raccolta e mai provato; studi tenuti (trovati per parole) con 6,42% l'anno dopo 3 fattori (riconoscimento dei piccoli investitori) e fino all'11% l'anno (volume e plusvalenze latenti). Contro: VolumeTrend 1,35 a pesi per valore e già scartato in 5b «senza un perché»; I96 (seguito del mese nelle grandi molto scambiate) scartata dal revisore. |
| 30 | Altro: studi isolati nuovi senza meccanismo comune (82 studi, voto max 2) | DivInit 1,09 / -0,12 / -1,04; DivOmit 2,53 / 1,11 / 1,31; DivYieldST 1,67 / 0,78 / -0,65 | non tiene per un altro motivo | Studi isolati senza meccanismo comune, quasi tutti voto 1 e solo titolo; la parte misurabile nella raccolta (iniziare o togliere il dividendo) resta sotto 2 fra le grandi e a pesi per valore. |

### Casi al limite (non segnati da leggere, ma il motivo è più debole degli altri)

* **Linee di credito non usate** (famiglia 10): non nella raccolta, +3,88-5,74% l'anno (studio del 2023), dati forse ricavabili dai bilanci XBRL della SEC (da verificare); scartata perché sotto la soglia del numero forte e perché cassa, leva e vincoli finanziari sono tutti morti dopo il 2015.
* **PriceDelayRsq rovesciato** (famiglia 6): t −2,60 fra le grandi e −3,12 a pesi per valore; non si legge perché è il contrario del meccanismo degli studi e somiglia alla vittoria dei giganti 2015-2024 (lettura nostra, non verificata con una regressione).
* **Il momento nella raccolta** (famiglie 26, 27, 28): Mom6m (2,24 / 2,92) e Mom12mOffSeason (2,26 / 2,11) tengono fra le grandi e a pesi per valore, mentre le nostre prove 13 e 33 sono bocciate; la decisione di non riaprire la famiglia è di IDEE_DA_SSRN 5b, non di questo controllo.

### Fatte e mancanti

Fatte tutte e 30. Non fatto: il conto degli eventi nell'S&P 500 per frazionamenti e REIT (le cifre nel motivo sono stime), e la verifica della famiglia in cui il raggruppamento ha messo lo studio 1785641 (Geographic Momentum).


---

## Allegato C: le fonti lette e quando si riapre ogni famiglia

Le fonti sono quelle che il lettore e lo scettico hanno aperto davvero (mai SSRN). «Quando si riapre» è la condizione scritta dallo scettico.

**1. Annunci di dividendi speciali, inizi, riprese, aumenti.**

- Fonti: NBER w4778, Michaely-Thaler-Womack, 'Price Reactions to Dividend Initiations and Omissions: Overreaction or Drift?' (solo la scheda/abstract, https://www.nber.org/papers/w4778.marc) · IDEAS/RePEc: Chou, Liu, Zantout (2009), 'Long-term stock performance following extraordinary and special cash dividends', Quarterly Review of Economics and Finance 49(1), 54-73 (solo abstract) · EconPapers/RePEc: Boehme e Sorescu (2002), Journal of Finance 57(2), 871-900, 'The long-run performance following dividend initiations and resumptions: underreaction or product of chance?' (solo abstract)

- Si riapre: Solo se si trova una copia leggibile fuori da SSRN dello studio sugli speciali (Ahn). Deve avere: il risultato per i titoli grandi (quintile più alto o S&P 500) separato dal resto, a pesi per valore, in portafogli nel tempo; il dopo-2015 separato; almeno 0,8% netto per evento nelle grandi. E la data di dichiarazione deve essere disponibile in modo affidabile (da verificare se Alpaca la dà, altrimenti archivio delle notizie dal 2016). Anche così, sul 2016-2024 varrebbe solo come lettura: la conferma vera sarebbe solo in avanti.

**2. Numeri tondi e cifra di sinistra.**

- Fonti: Xiao Zhang (Univ. del Maryland), «Limit Order Clustering and Stock Price Movements», versione 1 giugno 2024, testo intero 48 pagine, copia sul sito dell'AFA (afajof.org/management/viewp.php?n=131712, scaricata come PDF; non e' SSRN). Titolo SSRN 4718961 in uso · Edward Johnson, Nicole Bastian Johnson, Devin Shanthikumar, «Round Numbers and Security Returns», bozza agosto 2008, testo intero (copia ospitata su chesler.us/resources/academia/RoundNumbersandReturns.pdf, non e' la copia degli autori ne' SSRN: verificare la  · Riassunto di TERZI: CXO Advisory (Steve LeCompte, 19 ottobre 2007), cxoadvisory.com/animal-spirits/99-cents-is-not-a-sale-price, sullo studio Johnson-Johnson-Shanthikumar.

- Si riapre: Solo se esce una replica indipendente con dati dopo il 2015, sulle grandi americane, con l'ingresso all'apertura dopo (o al prezzo medio) e un guadagno lordo di almeno 8-10 pb al giorno sul lungo-corto. Oppure se il conto diventa così grande da pagare meno di 1 pb a ordine e si trova un modo vero di eseguire all'asta di chiusura conoscendo la cifra del prezzo. Lo studio di arXiv dell'ottobre 2026 (Jung e Lee) va letto solo se è leggibile: se ha numeri del 2025-2026, si scrive solo che esistono.

**3. Volatilità dei fondamentali di bilancio.**

- Fonti: Solo elenchi di risultati della ricerca web (nessun PDF scaricato né letto per intero). · Chiave di ricerca: titolo esatto, numero 7753885, alfa dopo FF5 e q, +0,93% al mese: nessun risultato non-SSRN con quel titolo. · Risultati vicini ma di un altro concetto, visti solo come titolo/riassunto di terzi: Herskovic, Kelly, Lustig, Van Nieuwerburgh «The Common Factor in Idiosyncratic Volatility» (NBER w20076, copia Stern/Wharton): ha una sezione sulla volatilità dei fondamentali

- Si riapre: Solo se si trova il testo intero senza passare da SSRN (copia degli autori, di Iowa, NBER o di una rivista) e il testo mostra tutte e tre queste cose: (1) l'effetto c'è già prima del 2016, cioè non viene dagli ultimi anni; (2) regge sulle aziende grandi (sopra la mediana NYSE o le prime 500) a pesi per valore, con un t di almeno 3; (3) il giro del portafoglio è basso. Oppure se esce una replica indipendente sulle grandi dopo il 2016. Anche allora il 2016-2024 non conterebbe come conferma, e il periodo chiuso della famiglia «conti delle aziende» è già prenotato per I66. L'unica misura onesta […]

**4. Scelta degli ETF di paese con l'indicatore anticipatore OCSE.**

- Fonti: RePEc/IDEAS, pagina dell'articolo (titolo, autori, abstract, DOI 10.1016/j.finmar.2022.100736): https://ideas.repec.org/a/eee/finmar/v61y2022ics1386418122000295.html (fonte non SSRN, solo abstract) · Riassunto di terzi (ricerca web) che ripete il 1,43% al mese fra quintili e la dicitura «campione di 39 paesi, sei decenni»; nessuna tabella letta · OpenAlex (metadati): conferma che l'unica copia libera indicata è SSRN, quindi non aperta; editore chiuso; 24 citazioni

- Si riapre: Solo se si trova una copia libera del testo intero, non da SSRN (degli autori, di un'università o dell'editore tramite il proprietario), che mostri due cose: lo scarto con l'indicatore dell'epoca e almeno un mese di ritardo resta sopra l'1% al mese con t da 3 sui soli paesi sviluppati; e c'è un sottoperiodo recente (dopo il 2010) che regge. Oppure se esce una replica indipendente con gli stessi requisiti. Fino ad allora l'idea resta scartata.

**5. Misure nuove dai rendimenti giornalieri (DRIF).**

- Fonti: https://www.cxoadvisory.com/technical-trading/applying-machine-learning-to-recent-daily-returns/ (riassunto di terzi, parziale, a pagamento) · Risultati di ricerca web (riassunti di terzi) che citano Alpha Architect (alphaarchitect.com/daily-stock-returns/), non aperto direttamente · Titolo e abstract riportati dai risultati di ricerca (non letti su SSRN)

- Si riapre: Solo in uno di questi due casi. - Esce una copia libera fuori da SSRN (testo degli autori o rivista) che mostra, per le azioni più grandi (sopra la mediana NYSE o le prime 500) e dopo il 2015, una differenza lorda di almeno 1,3% al mese con un giro fino al 93%. - Compare una replica indipendente sugli anni dopo il 2024 con numeri simili. Senza una di queste due cose resta chiusa: i suoi pezzi sono già bocciati nelle prove 3, 11, 57, 70 e 12.

**6. Lettere di commento della SEC.**

- Fonti: Ryans (2021), «Textual classification of SEC comment letters», Review of Accounting Studies 26: 37-80, versione accettata (LBS Research Online), PDF scaricato e letto con pdftotext: Tabella 1 (descrittive), Tabella 4 (univariata), sezione 3 (dati) · Repository GitHub «Crane-lupert/sec-comment-letter-alpha» (https://github.com/Crane-lupert/sec-comment-letter-alpha): README letto tramite WebFetch (riassunto di un modello piccolo, non il testo intero). Non è provato che sia dell'autore dello studio: lo dico  · Pre-registrazione del repository (docs/preregistration_day4_event_study.md, raw.githubusercontent.com), letta tramite WebFetch riassunta

- Si riapre: Servono tutte e tre le condizioni: * uno studio indipendente, leggibile fuori da SSRN, con dati dopo il 2016, che mostri un calo dopo la pubblicazione nelle aziende grandi (S&P 500), con la data di pubblicazione su EDGAR e senza la condizione delle visite; * il segreto `SEC_CONTATTO` disponibile; * un elenco di parole fisso scritto prima del 2016, non un modello linguistico.

**7. Rendimento di chi compra un'altra azienda.**

- Fonti: LETTO PER INTERO: Moeller, Schlingemann, Stulz, «Do Shareholders of Acquiring Firms Gain from Acquisitions?», NBER Working Paper 9523, febbraio 2003 (nber.org/papers/w9523.pdf, copia dell'ente; è lo studio SSRN 383560; PDF e testo in .../ssrn_tutto/letture/acq · Solo abstract (IDEAS/RePEc, ideas.repec.org/a/cup/jfinqa/v50y2015i03p477-507_00.html, e sintesi di terzi nei risultati di ricerca): Mortal e Schill, «The Post-Acquisition Returns of Stock Deals: Evidence of the Pervasiveness of the Asset Growth Effect», Journa · Studio collegato letto in parte (grep su testo): Lipson, Mortal, Schill, «On the Scope and Drivers of the Asset Growth Effect», JFQA 46(6), 2011 (copia dell'università dell'Alabama; campione 1968-2006, 468 mesi). Serve solo per l'effetto della crescita degli a

- Si riapre: Solo se si trova una copia libera (non SSRN) di uno studio con un portafoglio mensile fra le grandi aziende americane dopo il 2010, cioè uno Sharpe misurato e non un confronto con un'azienda abbinata, che dia per chi paga in azioni un alfa con t sopra 3 anche dopo il fattore investimento (per esempio il testo intero di Mortal e Schill 2015, se ha questa tabella). Oppure se una prova futura sulla crescita degli attivi o sull'emissione netta nell'S&P 500 passasse l'esame: allora questa sarebbe una sua variante, da giudicare dentro la stessa famiglia.

**8. Voti del Congresso sulle leggi che toccano le industrie.**

- Fonti: Testo intero della versione di lavoro NBER 18291 (agosto 2012)(testo in w.txt). Numeri dalle Tavole I, II, III, V-IX e dal testo. · Ricerche web (riassunti di terzi, solo per gli estremi): pagine NBER e RePEc/IDEAS; pubblicato sul Journal of Financial Economics 110(3), dicembre 2013, pp. 574-595.

- Si riapre: Solo se esce una replica indipendente sui voti del 2010-2024 con un t sopra 2 dopo i costi (oggi non ce n'è). Oppure se un'altra prova costruisce comunque l'abbinamento fra leggi e settori, e allora il controllo costa poco. Altrimenti resta chiusa: con il Senato di oggi gli eventi sono meno della metà di quelli dello studio.

**9. Azioni sovrappesate dai fondi attivi (il giorno dopo) — controllo su uno studio con voto 3.**

- Fonti: Testo intero (copia degli autori, versione 12 febbraio 2022, 3123 righe estratte con pdftotext)(dati), 4.1-4.2.4, conclusione, tabelle 1-4, 7, B3, B4 e la figura 1 · Pagina riassuntiva Harvard Kennedy School (di terzi): https://www.hks.harvard.edu/centers/mrcbg/programs/growthpolicy/tomorrow-another-day-stocks-overweighted-active-mutual-funds · Pagina degli autori di un lavoro successivo, 'Between the Bells' (Shuaiyu Chen e Cynthia Yin; solo abstract): https://www.shuaiyuchen.com/publication/between-the-bells--active-management-and-the-aggregation-of-market-wide-information/

- Si riapre: Si riapre solo se succedono due cose insieme. Primo: il lavoro nuovo degli autori («Between the Bells», Chen e Yin, 2026) si può leggere fuori da SSRN (rivista o copia degli autori) e dà, dopo il 2015 e al netto dei costi, uno Sharpe sopra 1 su un fondo come lo SPY. Secondo: si trova una fonte gratuita, già ordinata, delle quote dei fondi attivi per titolo dal 2016. Senza tutte e due non si riapre.

**10. Forma del percorso dei prezzi (convessità, rugosità).**

- Fonti: LETTO A FONDO (copia libera, versione pubblicata JFQA 2025): Gulen e Woeppel, «Price-Path Convexity and Short-Horizon Return Predictability», https://jfqa.org/wp-content/uploads/2025/05/25822_Price-path-convexity.pdf (salvato e letto con pdftotext in .../scrat · RIASSUNTO DI TERZI: pagina GitHub di alexchen66, «rough-vol-cross-section» (replica di terzi di Glasserman-He su CRSP 2005-2023), https://github.com/alexchen66/rough-vol-cross-section (letta tramite lo strumento di lettura web, cioe' riassunta da un modello: n · RIASSUNTO DI TERZI: newsletter QuantSeeker del 26 nov 2026, https://www.quantseeker.com/p/weekly-research-recap-021 (su «Price-Path Convexity Around the World» di Atilgan, Demirtas, Gunaydin, Tosun).

- Si riapre: Si riapre solo in tre casi: (1) una copia libera di «Price-Path Convexity Around the World» (non SSRN) mostra l'effetto netto dei costi fra le grandi dopo il 2015, con il giro del portafoglio; (2) l'erratum del JFQA su Gulen e Woeppel cambia la tabella delle grandi; (3) il registro apre una famiglia sulle aziende piccole fuori dall'S&P 500, con dati senza solo i sopravvissuti e commissioni per ordine molto più basse. Lì l'effetto è più forte: 1,11% al mese, t 8,27 (IA6, pannello C). La rugosità si riapre solo con dati storici delle opzioni per titolo da prima del 2016.

**11. Giorni dei dati settimanali EIA sul gas.**

- Fonti: Testo integro della versione accettata (autori, University of Reading CentAUR): https://centaur.reading.ac.uk/90003/1/NG_paper_final_round.pdf (bozza del 25 novembre 2019, con appendice online in coda al PDF). Salvato in .../scratchpad/ssrn_tutto/letture/gas_e · Pagina della rivista e RePEc/IDEAS (solo abstract e dati bibliografici, risultati della ricerca web; testo completo ad accesso ristretto): https://ideas.repec.org/a/sae/enejou/v42y2021i2p91-112.html

- Si riapre: Solo se esce uno studio indipendente con dati dopo il 2018 (fuori dal periodo chiuso), in cui la finestra intorno al dato EIA torna sopra lo 0,3% lordo a evento. Oppure se una prova futura scarica comunque i minuti di UNG per un altro motivo: allora si può misurare il 2019-2024 con la regola scritta prima e contarla come prova.

**12. Squilibrio fra giorni su e giù del mese («binary bias»).**

- Fonti: Registro studio sociale AEA 15973, Binary Investment Bias (pagina aperta): solo il piano dell'esperimento di laboratorio, nessun risultato sui prezzi: https://www.socialscienceregistry.org/trials/15973 · Riassunto di terzi (Larry Swedroe, Evidence-Based Investor, set 2022) del lavoro precedente Koval e Steshkova 'Do Investors Care About Negative Returns?', ago 2022: https://www.evidenceinvestor.com/post/do-recency-bias-and-loss-aversion-lead-to-mispricings · Riassunto di terzi (Papers With Backtest) dello stesso lavoro precedente: https://paperswithbacktest.com/strategies/do-investors-care-about-negative-returns

- Si riapre: Solo se esce una copia libera fuori da SSRN (rivista, sito dell'autore, NBER) del lavoro del 2026 con tutte e tre queste cose: - per le aziende grandi (sopra il 20° percentile NYSE o S&P 500) e a pesi per valore; - con un giorno di distanza fra il segnale e la tenuta; - con uno scarto dopo i costi di almeno circa 1% al mese negli anni dopo il 2010, che non stia in piedi solo grazie al 2020. Fino ad allora resta chiusa, contata nella famiglia dell'inversione.

**13. Classifica di lungo periodo fra ETF (2-4 anni) e «Dogs of the World».**

- Fonti: Riassunto di terzi di CXO Advisory su ETF Momentum: https://www.cxoadvisory.com/momentum-investing/multi-year-etf-momentum/ (letto per intero, e' la fonte dei numeri) · Abstract di ETF Momentum riportato dai risultati di ricerca (record del repository SMU, ink.library.smu.edu.sg/lkcsb_research/6446, solo come estratto del motore di ricerca; la pagina aperta era vuota) · Riassunto di terzi di CXO Advisory sui Dogs of the World: https://cxoadvisory.com/technical-trading/stock-market-dogs-of-the-world

- Si riapre: Solo la metà del momento degli ETF, e solo se succedono tutte e due queste cose. Primo: si trova da una fonte permessa (copia degli autori, rivista, NBER o RePEc, mai SSRN) il testo completo con la differenza fra decili, un t da almeno 3,5 sulla sola combinazione scelta prima, l'esclusione degli ETF a leva e inversi e la versione solo comprata contro lo SPY. Secondo: c'è una replica indipendente dopo giugno 2018 che conferma l'effetto. Servono inoltre l'elenco storico degli ETF americani, chiusi compresi, e il loro patrimonio: oggi non li abbiamo gratis. Dogs of the World non si riapre: il […]

**14. Tempi dei flussi di cassa dentro l'esercizio.**

- Fonti: Working paper PHBS 20220907, testo intero letto con pdftotext (copia degli autori ospitata dalla università): https://english.phbs.pku.edu.cn/uploadfile/2022/0929/20220929054129737.pdf (salvato in .../letture/cft/wp.pdf) · Abstract della versione pubblicata JFE 157 (2024), RePEc/IDEAS: https://ideas.repec.org/a/eee/jfinec/v157y2024ics0304405x24000783.html (solo abstract; è lì che compare il «6,8%») · Replica australiana Mo, Tian, Zhong (2025), Pacific-Basin Finance Journal 93, solo abstract su IDEAS: https://ideas.repec.org/a/eee/pacfin/v93y2025ics0927538x25002446.html (riassunto, non il testo intero)

- Si riapre: Si riapre con una di queste due fonti: - una replica indipendente dopo il 2019 sulle aziende grandi (S&P 500, o sopra la mediana NYSE con pesi per capitalizzazione) con premio alto meno basso di almeno 4% l'anno, t sopra 2 fuori dal campione degli autori e una correzione per settore; - una raccolta pubblica (per esempio Open Source Asset Pricing) che aggiunga lo YCC con i rendimenti dopo la pubblicazione e mostri lo stesso fra le grandi. Anche allora non come prova nuova sul 2016-2024: solo come segnale della famiglia «conti delle aziende», giudicato una volta sul periodo chiuso già prenotato […]

**15. Industrie guida e grandi che anticipano le piccole.**

- Fonti: Tesi di dottorato di Qi Jin, Università di Oxford, luglio 2025, capitolo 4 «Detecting Lead-Lag Relationships in Stock Returns and Portfolio Strategies» (copia libera ORA, https://ora.ox.ac.uk/objects/uuid:173a88b2-f00c-4346-8868-aabbd97ec8d7/files/dt722h970m). · Dou, Johnson, Shao, Wu (versione precedente con titolo «Competition Network: Distress Spillovers and Predictable Industry Returns»), copia libera dal sito di Paris December Finance Meeting 2022, https://www.paris-december.eu/sites/default/files/papers/2022/174 · Pagina dell'autore (Wharton) con l'abstract della versione di agosto 2023 di Dou e Wu: https://finance-faculty.wharton.upenn.edu/wdou/?p=697 (solo abstract; il link porta a SSRN, che non ho aperto).

- Si riapre: Solo se arriva una replica fuori dal campione degli autori (dopo aprile 2026) che dia l'effetto ancora vivo nelle aziende di media grandezza (decimi 3-5, o IWM e IJR contro lo SPY) con un t lordo di almeno 2 su 9 anni. Una via è il pacchetto di replica di Simin con i decimi 3-5 dopo il 2001 separati. Senza questo, si può solo misurare in avanti, con la regola congelata oggi.

**16. Cambi di statuto (8-K voce 5.03) e piani azionari dei dipendenti.**

- Fonti: ESPP: Babenko e Sen, diapositive della versione di lavoro 'Do non-executive employees have information?', 28 dic 2010 (https://beleconomy.org/upload/iblock/f47/f475a2e097901c9e981666bc03050a20.pdf), copia degli autori, non SSRN, letta con pdftotext · ESPP: scheda IDEAS/RePEc della versione pubblicata, Management Science 62(7), 2016, pp. 1878-1898 (https://ideas.repec.org/a/inm/ormnsc/v62y2016i7p1878-1898.html), solo riassunto · 8-K 5.03, solo studio vicino: Lerman, 'The New Form 8-K Disclosures', Univ. di New York (https://pages.stern.nyu.edu/~jlivnat/f8k%20current.pdf), 8-K del 2005-2006, Tabelle 1, 3, 4, 5

- Si riapre: Statuto 8-K 5.03: solo se lo studio 'Reading the Bylaws' (o un altro) si trova fuori da SSRN, con una regola precisa e un risultato dopo il 2015 sulle grandi aziende con t almeno 3 dopo i costi. ESPP: solo se esce una replica indipendente dopo il 2010 sulle grandi (S&P 500) con un alfa del lungo-corto di almeno 4% l'anno e t almeno 2, e insieme il campo ESPP si trova (XBRL o testo dei 10-K) per almeno circa 150 membri dell'S&P 500 l'anno. Nessuna delle due cose oggi è vera.

**17. Disciplina nei depositi alla SEC — controllo su uno studio con voto 3.**

- Fonti: BFS: Bannouh, Geng, Peeters, «Filing, Fast and Slow: Reporting Lag and Stock Returns», bozza del 5 agosto 2019, PDF di terzi (assets.ctfassets.net, NN Investment Partners)(pp. 10-12, tabella 2). · Registro nostro: stock/REGISTRO.md riga della prova 58 e stock/prove/P058_conti_in_ritardo.md (regole). · Lo studio indicato (Zhu, «Filing Discipline...») NON letto: nessuna copia libera trovata. Del suo contenuto ho solo il riassunto prodotto dal motore di ricerca (terzi), ottenuto senza aprire la pagina: tre misure dai tempi di EDGAR (ritardo del rapporto trimes

- Si riapre: Quando una copia libera (non SSRN) dello studio di Zhu, o una replica indipendente, mostra lo spread fra le grandi aziende (S&P 500 o le 500 più grandi) dopo il 2019 con t di almeno 2 dopo i costi, e con il giro del portafoglio dichiarato. Allora una prova sola: quintili mensili del ritardo del 10-Q (dalla fine del periodo al deposito, letto il mese dopo il deposito) sull'S&P 500 di allora, metà del conto lunga e metà corta, 2016-2024, sapendo che il 2016-2018 è dentro il campione di BFS. Fino ad allora resta in coda nel registro come idea scartata prima del calcolo, nella famiglia delle […]

**18. Operazioni dichiarate dai senatori — controllo su uno studio con voto 3.**

- Fonti: NBER w26975, Belmont, Sacerdote, Sehgal, Van Hoek, aprile 2020 (PDF intero letto: https://www.nber.org/system/files/working_papers/w26975/w26975.pdf; tabelle 2a e 6, pagine 5-12) · Abstract di Lazzaretto, marzo 2024, tramite riassunti di terzi: CRA Literature Watch Q2 2024 (https://www.crai.com/insights-events/publications/insider-trading-market-manipulation-literature-watch-q2-2024/) e il ricercatore di terzi su QuantConnect (https://ww · IDEAS/RePEc, abstract di Belmont e altri, Journal of Public Economics 207 (2022) (https://ideas.repec.org/a/eee/pubeco/v207y2022ics0047272722000044.html)

- Si riapre: Solo se valgono tutte e due le condizioni. (1) Esce una copia libera del testo di Lazzaretto (pagina dell'autore o rivista) che mostra, per i soli acquisti e sulle grandi aziende (S&P 500), almeno 0,9% nel mese dopo la dichiarazione, con un t robusto di almeno 3, presente anche dopo il 2020 e oltre il rimbalzo di breve dei titoli scesi. (2) C'è una fonte gratuita e lecita delle dichiarazioni del Senato con la data di deposito per tutto il 2016-2024, comprese quelle su carta, e il proprietario dà l'ok sul divieto di uso commerciale del sito del Senato. Fino ad allora va annotata nel registro […]

**19. Attenzione misurata con le visite a Wikipedia.**

- Fonti: Storms, Kapraun, Rudolf, «In Search of Alpha - trading on limited Investor Attention» (versione 17 nov 2015), PDF intero letto dalla copia dell'università WHU: https://opus4.kobv.de/opus4-whu/files/696/In_Search_of_Alpha_2015.pdf (copia locale: .../scratchpad/ · Wei e Wang (Oxford), «Wikipedia and Stock Return», WWW'16 Companion, pagine 591-: https://archives.iw3c2.org/www2016/WWW2016-Proceedings/companion/p591.pdf (letta solo la prima parte: introduzione, dati, metodo) · Pyun (2024), «The Wikipedia Effect», Economics Letters vol. 241, doi 10.1016/j.econlet.2024.111836: solo scheda RePEc/IDEAS https://ideas.repec.org/a/eee/ecolet/v241y2024ics0165176524003203.html (testo intero non aperto)

- Si riapre: Solo se compare una copia legale (pagina degli autori, arXiv, RePEc, rivista) dello studio Russell 1000, o di un altro studio, che mostri sulle grandi un guadagno NETTO dei costi con il ribilanciamento mensile o più lento, oppure un giro che cambia al massimo circa il 15% dei titoli a settimana. Oppure se le visite si usano non come strategia da sola ma come filtro senza costi in più dentro una prova già scritta: per esempio per togliere i titoli con un picco di visite dal rimbalzo settimanale, già nella famiglia «rimbalzo», con le regole scritte prima. Anche allora il 2016-2024 non vale come […]

**20. Effetto disposizione e plusvalenze latenti (forma a V).**

- Fonti: Copia dell'autore (bozza di lavoro del 27 novembre 2014, 6 pagine di PDF dal sito Columbia dell'autore, letta quasi per intero: introduzione, sezioni 2-4, 7, 8, tabelle 3, 7, 9): http://www.columbia.edu/~la2329/Asset%20Pricing%20When%20Traders%20Sell%20Extreme · Studio successivo dello stesso autore, An e Argyle, «Overselling winners and losers», Journal of Financial Markets 55 (2021) 100580 (PDF di 20 pagine dal sito PBC School of Finance, Tsinghua), letto in parte (introduzione, dati, sottocampioni, tabella 6): stes · Riassunto di terzi (CFA Institute, digest 2016): trovato nei risultati di ricerca ma NON aperto.

- Si riapre: Solo se arriva una di queste due cose. (a) Una replica indipendente dopo il 2011 sui prezzi e volumi (non sulle posizioni dei fondi) che trovi il 5-1 grezzo significativo con i pesi per capitalizzazione, o almeno fra le azioni medie (S&P 400). (b) Un universo gratuito di azioni medie e piccole senza il problema dei sopravvissuti, con lo scarto misurato e il costo di prestito. In quel caso la prova si farebbe fuori dall'S&P 500, dove lo studio dice che l'effetto vive. Senza una delle due, no: sulle 500 grandi lo studio stesso dice che il portafoglio non guadagna.

**21. Acquisti aggregati dei dirigenti come segnale sull'indice.**

- Fonti: LETTO PER INTERO (testo estratto con pdftotext): Lakonishok e Lee, «Are Insider Trades Informative?», Review of Financial Studies 14(1), 2001, copia lsvasset.com/pdf/research-papers/Insider-Trades-Informative.pdf (sezione 4, tabella 4, pp. 90-94 e 108) - studi · LETTO (solo intestazione e introduzione, 55 pagine): Brochet, «Insider Sentiment and Market Returns – International Evidence», agosto 2013, tuck.dartmouth.edu/uploads/content/insider_sentiment_stock_returns.pdf - 39 paesi, cita gli Stati Uniti solo come uno de · LETTO (solo intestazione): Knewtson, Sias e Whidbee, «Style Timing with Insiders», Financial Analysts Journal 66(4), 2010, ivey.uwo.ca - non riguarda l'indice

- Si riapre: Solo in uno di questi casi: 1) una replica indipendente, sull'S&P 500 pesato per capitalizzazione e sul periodo dopo il 2015, con un R² fuori campione mensile almeno del 5-6%, o con un t della strategia di tempo almeno 2,5 su un periodo lungo come il nostro; 2) il testo completo di Huang, Lin e Zheng, o una versione pubblicata su rivista, leggibile senza SSRN, che mostri questi numeri; 3) il proprietario cambia le condizioni della miscela (t della parte o correlazione).

**22. Prezzo nominale e azioni a prezzo simile.**

- Fonti: Birru e Wang, «The Nominal Price Premium», marzo 2016, PDF dell'autore (ivey.uwo.ca/media/3775564/birru.pdf), letto per intero con pdftotext: Tabelle 4, 5, 6, 9, 10. NON è uno dei due studi indicati, ma è lo studio gemello sul prezzo nominale. · Pagine degli autori Jianfeng Yu (sites.google.com/site/yujianfengaca) e Huaixin Wang (sites.google.com/view/huaixin-wang): confermano titolo, autori (Liu, Wang, Wang, Yu), data (febbraio 2026, working paper), nessun PDF libero. · Pagina della scuola di Shanghai Jiaotong (acem.sjtu.edu.cn/news/96344.html), riassunto di terzi in cinese del seminario: idea, esperimento con gli split, nessun numero.

- Si riapre: Si riapre solo se capita una di due cose. (a) Esce una copia libera (non SSRN) o la versione pubblicata di Liu, Wang, Wang e Yu, e mostra l'effetto anche nelle grandi (il quinto più grande con le soglie di New York, o l'S&P 500), a pesi di valore, con t di almeno 2 e con anni dopo il 2015 fuori dal campione con cui la regola è stata scelta. (b) L'area delle azioni si apre alle piccole con dati senza il problema dei sopravvissuti e con lo scarto e il prestito misurati sulle piccole. Anche allora il calcolo va confrontato prima con i costi della prova 56 (circa 3% l'anno con il ricambio […]

**23. Giorno dello stacco del dividendo.**

- Fonti: Isaksson e Islam, «The Ex-Dividend-Day Price Behaviour of Blue-Chip Stocks: International Evidence», Asian Journal of Finance & Accounting 5(1), 2013, pp. 73-88, testo intero (copia dell'universita' Chalmers: publications.lib.chalmers.se/records/fulltext/20585 · Graham, Michaely, Roberts, «Do Price Discreteness and Transactions Costs Affect Stock Returns? Comparing Ex-Dividend Pricing before and after Decimalization», Journal of Finance 58(6), 2003, 2611-2636 (copia dell'autore: people.duke.edu/~jgraham/website/ExDay_ · Ainsworth, Lee, Walter, «Do Frictions Associated with Market Microstructure Explain the Ex-Dividend Day Anomaly?» (bozza dell'universita' del Queensland, business.uq.edu.au/.../terry_walter_paper.pdf): letti soltanto l'abstract, l'introduzione e le righe con i

- Si riapre: Solo con un fatto nuovo, non prima: (a) uno studio libero (non SSRN) con dati dopo il 2015 che misuri sulle grandi azioni americane un rendimento dello stacco dalla chiusura all'apertura di almeno 10 pb per evento, dopo la parità fiscale del 2003; (b) oppure una copia libera dello studio di Sperling e Schlie con una misura dell'esercizio anticipato ricavabile da dati gratuiti. Anche allora va trattata come famiglia «dividendi», con le prove 40 e 55 e l'idea I80.

**24. Profilo di sopravvalutazione e manipolazione degli utili (ratei, M-score).**

- Fonti: LETTO PER INTERO (copia dell'università del Delaware, rivista accessibile): Beneish, Lee, Nichols, «Earnings Manipulation and Expected Returns», Financial Analysts Journal 69(2), 2013, pp. 57-82. È la versione pubblicata dello studio «Fraud Detection and Expec · SOLO ABSTRACT (IDEAS/RePEc): Beneish e Nichols, «Identifying Overvalued Equity», Review of Financial Economics 41(4), 2023, pp. 408-436, doi 10.1002/rfe.1182: https://ideas.repec.org/a/wly/revfec/v41y2023i4p408-436.html · RIASSUNTO DI TERZI: Stockopedia 2011 sull'O-score di Beneish e Nichols: https://www.stockopedia.com/content/the-beneish-amp-nichols-o-score-identifying-overvalued-stocks-for-short-selling-amp-loss-avoidance-57608/

- Si riapre: Si riapre in uno di questi due casi: 1. **Una replica indipendente dopo il 2013 sulle aziende grandi** (S&P 500 o pesi per valore). Deve dare per i segnalati, rispetto ai non segnalati, almeno 4 punti l'anno dopo i costi con t ≥ 2. Oppure il coefficiente di M nella regressione con i controlli deve essere significativo dopo il 2010. 2. **Il testo intero di Beneish e Nichols 2023**, in copia libera degli autori o della rivista, con anni, ipotesi di costo e risultati sulle grandi dopo il 2010. Se il suo campione copre il 2016-2024, quegli anni non valgono come conferma. In più, non prima che la […]

**25. Orario e giorno dei depositi alla SEC (sera, venerdì).**

- Fonti: Testo integro della versione successiva dello studio, con titolo cambiato: Cuñat e Groen-Xu, «Timing Complex News to Target Attention», marzo 2023 (LSE FMG DP876, PDF libero https://www.fmg.ac.uk/sites/default/files/2023-06/DP876.pdf; pubblicato su Management  · Riassunto di terzi (gli autori stessi) sul blog di diritto commerciale di Oxford, 1 febbraio 2017, che descrive il «Night Fever» originale: https://blogs.law.ox.ac.uk/business-law-blog/blog/2017/02/what%E2%80%99s-nice-disclosure-you-doing-place · Riassunti di terzi sui venerdì: sintesi di DellaVigna e Pollet (NBER w11683, via risultati di ricerca) e post di Harvard Law Forum su Michaely, Rubin e Vedrashko (https://corpgov.law.harvard.edu/2016/10/23/are-friday-announcements-special-overcoming-selection-

- Si riapre: Solo se una fonte libera (non SSRN) mostra, su dati dopo il 2012 e per le grandi aziende, una deriva dopo l'apertura di almeno 0,3% a operazione per le schede 8-K notturne senza conoscere il segno futuro (o con un segno noto in tempo reale), oppure se una misura nostra trova un costo fuori orario sotto circa 5 punti base per lato sull'S&P 500 (oggi circa 20, misura 36b). Prima va anche verificato che la SEC tenga ancora in coda fino alle 6:00 le schede accettate dopo le 17:30.

**26. Indagine della Fed sui prestiti bancari — controllo su uno studio con voto 3.**

- Fonti: Riassunto di terzi (CXO Advisory): https://www.cxoadvisory.com/equity-premium/exploiting-credit-standard-changes-to-time-the-stock-market/ (legge solo la parte visibile, il resto è a pagamento) · Pagina RePEc/IDEAS dell'articolo, abstract: https://ideas.repec.org/a/eee/finlet/v54y2023ics154461232300106x.html · Sintesi di terzi tramite ricerca web: Swedroe su Advisor Perspectives (pagina non aperta, 403; numeri citati solo dal risultato della ricerca: periodo T3 2005 - T1 2022, Sharpe oltre 1,9 contro 0,335)

- Si riapre: Da sola non si riapre. Si riapre solo se esce una replica indipendente, non dell'autore, che mostri il segnale fuori campione dopo il 2015 con t ≥ 2 sul premio dell'S&P 500. In più la parte (timing meno SPY) dovrebbe avere correlazione con la miscela sotto 0,3. Anche in quel caso si giudica solo in avanti, perché il 2016-2022 è nel campione degli autori.

**27. Ritardo fra le aziende della stessa città.**

- Fonti: Testo intero (65 pagine) della versione del 18 dicembre 2019, copia di conferenza dell'AEA: https://www.aeaweb.org/conference/2020/preliminary/paper/SfTyaRaf . Le citazioni sotto sono di questo testo: Tabelle 4, 5, A2, A3, A5 e sezioni 2, 4.1, 4.2, 5. · Scheda di terzi (non gli autori): https://zizouhe.github.io/reading-notes/notes/Parsons_2020_rfs.html (solo conferma regola: ordine mensile, un mese di tenuta, pesi per valore) · Pagina IDEAS/RePEc e riassunti di terzi dei risultati di ricerca (abstract della rivista, DOI 10.1093/rfs/hhz145)

- Si riapre: Solo se escono, fuori da SSRN, numeri indipendenti del dopo 2013 con un compra-vendi fra le grandi americane di almeno 0,3% al mese prima dei costi, e se si trova una forma con pochi cambi (per esempio il segnale della città su 6-12 mesi: lo studio dice che l'effetto si accumula per 12 mesi senza tornare indietro, Figura 4). Anche allora solo come parte della miscela, mai da sola: lo Sharpe dello studio (0,50-0,56) è sotto lo SPY.

**28. Momento geografico delle multinazionali americane.**

- Fonti: LETTO PER INTERO: Finke e Weigert, «Does Foreign Information Predict the Returns of Multinational Firms Worldwide?», versione di ottobre 2015 (poi Review of Finance 21(6), 2017), copia dell'università di San Gallo (ux-tauri.unisg.ch/RePEc/usg/sfwpfi/WPF-1519.p · Di terzi (solo abstract e riassunti): Nguyen «Geographic Momentum»; Xing Huang «Thinking Outside the Borders» (RFS 28(11), 3109-3152, 2015) da RePEc/IDEAS e dal sito dell'autore; arXiv 2504.07855 (Wei Jiao). · Wei Jiao «Who Disseminates Foreign Information into Stock Prices?» (copia AEA 2020): letta con grep, usata solo come fonte indiretta (campione 1999-2015).

- Si riapre: Non in questa forma. Si riapre solo se uno studio indipendente mostra la regola di Huang viva dopo il 2015 nelle grandi aziende americane: rendimenti dei settori per paese pesati per le vendite, con t ≥ 2 e il giro o i costi riportati. Nota a parte per lo scout: la sola parte che sopravvive in Bae, Da e Zurita è lo shock delle valute pesato per le vendite all'estero (FOREXS, circa 6,74% l'anno di rendimento anomalo, campione fino a gennaio 2018, pubblicato online a giugno 2023). È un'idea diversa e andrebbe giudicata da sola. Ha però lo stesso ostacolo delle vendite per paese e lo stesso giro […]

**29. Premio del volume alto dopo giorni di scambi insoliti.**

- Fonti: Gervais, Kaniel, Mingelgrin, «The High Volume Return Premium», bozza di lavoro del Rodney L. White Center (Wharton), n. 001-99, 1999: https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2014/04/9901.pdf (letta in buona parte: abstract, sezioni 2-4,  · Kaniel, Ozoguz, Starks, «The high volume return premium: Cross-country evidence», Journal of Financial Economics 103 (2012) 255-279, testo intero (copia dall'archivio researcher.life): letti abstract, dati, tabelle 2 e 3, sezione sui costi (tabella 9) e conclu · Lerman, Livnat, Mendenhall, «The High-Volume Return Premium and Post-Earnings Announcement Drift», bozza del 18 aprile 2008, copia dell'archivio NYU (https://archive.nyu.edu/bitstream/2451/27578/2/SSRN-id1122463.pdf; il file si chiama SSRN-id ma è ospitato da 

- Si riapre: Si riapre solo se una fonte fuori da SSRN misura, sulle grandi azioni americane dopo il 2016, un premio della sola parte comprata di almeno 0,4% a 20 giorni dopo lo scarto. Per esempio, se lo studio di Kang e Chae esce in una rivista o in una copia degli autori e mostra le grandi separate. Un conto senza commissione minima da solo non basta: anche senza minimo il t atteso è 0,7.
