# Prova 73 — i perdenti dell'anno venduti allo scoperto nei giorni prima della fine del mese, contro lo SPY

Regole scritte il 7 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, committate prima del programma. È l'idea I116 di
`REGISTRO.md`, nella sola variante che lo scettico ha lasciato aperta («come pezzo della miscela, una sola variante»: `IDEE_DA_SSRN.md`,
pista 4 e allegato 1). Il proprietario l'ha approvata il 7 dicembre («Sì va bene»). Conta come **2 prove**: la strategia da sola e la
miscela con lei. Valgono le regole di `METODO.md`.

## Perché potrebbe funzionare

* **Lo studio.** Nathan, Suominen e Tasa, «The Intramonth Momentum Cycle» (2026; appendice
  https://danielrnathan.com/assets/pdf/The_Intramonth_Momentum_Cycle_Appendix.pdf). Il guadagno del momento (comprati i titoli saliti
  di più nell'anno, venduti quelli scesi di più) si concentra nei giorni prima della fine del mese.
* **Il motivo** (Etula, Rinne, Suominen e Vaittinen, *Review of Financial Studies* 33, 2020): a fine mese i fondi devono pagare in
  contanti e vendono; vendono soprattutto i titoli già deboli, che in quei giorni scendono di più.
* **Il lato che conta qui**: i perdenti contro il mercato, a pesi per capitalizzazione, nella finestra: −9,65 punti base al giorno
  (t −4,14), tabella IA.4 dell'appendice, 1980-2001 (numero controllato alla fonte dallo scettico il 7 dicembre).

## Sospetti, scritti prima

* **Prima del 2002 la concentrazione non è significativa**: vincenti meno perdenti 10,24 punti base al giorno nella finestra contro 7,01
  nel resto del mese, differenza 3,23 (t 0,84) (tabella IA.4). Il guadagno può essere il momento di sempre, non la fine del mese.
* **Il nostro periodo è dentro il campione degli autori** (1980-2025): non è una conferma indipendente.
* **Solo con i pesi per capitalizzazione**: a pesi uguali la finestra dà −6,01 punti base al giorno (t −2,76) per vincenti meno
  perdenti, cioè il contrario.
* **Il momento è bocciato da noi** (prova 13: Sharpe con i costi 0,59 contro 0,84 dello SPY) e la fine del mese anche (prove 6, 9, 14,
  40, 66 e 66b).
* **Stima dello scettico** (non una misura): solo perdenti contro lo SPY, t con i costi circa 1,8, 0,96 con i costi doppi.

## Previsione scritta prima

Da sola **non passa** (lo Sharpe del conto non può battere lo SPY stando nel mercato 6 giorni al mese). Nella miscela, probabilità di
passare circa **25%**: la parte più debole è il t con i costi doppi e senza marzo 2020.

## La regola (i numeri sono quelli dello studio e dello scettico, nessuno provato)

* **Il calendario.** I giorni di borsa sono quelli con la chiusura dello SPY di Alpaca. Per ogni mese, **τ** è l'ultimo giorno di borsa
  del mese; **τ−k** è il k-esimo giorno di borsa prima di τ.
* **Titoli.** L'S&P 500 del giorno τ−10, come le prove 11, 12, 31 e 70: composizione storica, cambi di simbolo, nessun sopravvissuto
  scelto dopo.
* **Il momento 12-2.** Per il mese m, il rendimento dalla chiusura dell'ultimo giorno di borsa del mese m−13 a quella dell'ultimo giorno
  di borsa del mese m−2 (11 mesi; l'ultimo mese saltato), con le chiusure rettificate per dividendi, frazionamenti e scissioni, come la
  prova 13. Servono le due chiusure, almeno 200 chiusure fra le due e la chiusura di τ−11; chi non le ha resta fuori.
* **I perdenti.** Fra i titoli con il momento: il **10% con il momento più basso** (il numero è n/10 per difetto; a pari valore in ordine
  alfabetico). Con meno di 300 titoli con il momento, quel mese si resta fuori.
* **I pesi: per capitalizzazione.** Capitalizzazione = azioni in circolazione × chiusura **non rettificata** di τ−11.
  * Le azioni sono quelle dichiarate alla SEC (`dei:EntityCommonStockSharesOutstanding`, `stock/prove/dati/P039_azioni.csv.gz`,
    `stock/dati/azioni_circolazione.py`): l'ultimo deposito **depositato** entro τ−11, riportato alla data di τ−11 con i frazionamenti
    avvenuti dopo la sua data di riferimento.
  * Un perdente senza il numero di azioni resta fuori e si conta. Se in un mese più del 20% dei perdenti non ha il numero di azioni, il
    mese si fa lo stesso con quelli che ce l'hanno, e si scrive.
* **Posizioni.**
  * All'asta di chiusura di τ−10: **venduti allo scoperto i perdenti per il 95% del valore del conto**, con i pesi per capitalizzazione,
    e **comprato lo SPY per il 95%**. Somma 1,9 volte il conto, sotto il limite di un conto con margine (2 volte), come le prove 29, 31
    e 70; il simulatore esegue le vendite prima degli acquisti. Le quantità si calcolano con il valore del conto e le chiusure di τ−10
    (come la prova 66: è solo la misura degli ordini), in azioni intere.
  * All'asta di chiusura di τ−4 si chiude tutto. Il conto tiene così i rendimenti da chiusura a chiusura dei giorni da τ−9 a τ−4 (sei
    giorni). Negli altri giorni il conto è in contanti.
* **I titoli che spariscono** dentro la finestra si chiudono come nella prova 70 (`liquida_dopo` 5).
* **Periodo.** Finestre da gennaio 2016 a dicembre 2024 (108 finestre al massimo). Il conto parte alla chiusura del 31 dicembre 2015 e
  finisce alla chiusura del 31 dicembre 2024.

## I costi (fissati prima, come la prova 70)

* I costi della prova 31 (`p011.costi_per`) per ogni titolo e per lo SPY: metà della mediana dello scarto misurato più 0,5 punti base di
  slittamento dove c'è, altrimenti 5 punti base più 2. Gli ordini all'asta di chiusura pagano come un ordine a mercato.
* Commissioni di Interactive Brokers «fisso».
* Prestito dei titoli venduti allo scoperto: **0,5% l'anno**, ogni notte sul valore venduto, come la prova 70.
* I contanti al tasso dei buoni del Tesoro, come le prove dalla 54.
* Versione con **tutti i costi raddoppiati**: il prestito all'1%.

## L'esame (uguale alla prova 70, oltre i contanti)

**Da sola**, devono essere vere tutte:
1. Sharpe oltre i contanti, con i costi, più alto del tenere lo SPY sugli stessi giorni;
2. Sharpe corretto ≥ 0,80, con tutte le serie del conto;
3. Sharpe oltre i contanti con i costi doppi sopra zero;
4. almeno il 60% dei trimestri in guadagno oltre i contanti.

**Per entrare nella miscela**, devono essere vere tutte:
1. costi doppi sopra zero;
2. correlazione con la miscela della prova 25 sotto 0,3;
3. miscela nuova (tre quarti la miscela, un quarto lei) più alta della miscela e dello SPY;
4. t della parte almeno 1,3, anche senza marzo 2020;
5. 80% dei 2000 campionamenti;
6. **condizione dello scettico, scritta prima**: i perdenti devono andare peggio dello SPY nella finestra più che nei giorni da 5 a 8 del
   mese. Si misura così: per ogni mese, il rendimento dei perdenti (gli stessi titoli, gli stessi pesi) meno lo SPY, da chiusura a
   chiusura, in punti base al giorno, prima dei costi, (a) nella finestra (da τ−10 a τ−4) e (b) dalla chiusura del 4° giorno di borsa
   del mese a quella dell'8°. La media di (a) deve essere più bassa della media di (b). Se no, quello che resta è il momento di sempre,
   non la fine del mese, e l'esame non è passato.

Le funzioni sono quelle delle prove 59-70.

**Da leggere accanto (non cambiano l'esito):**
* le tre letture di `confronti.righe`;
* l'alfa contro lo SPY con il suo t, e il beta;
* (a) e (b) della condizione 6, ciascuna con il t, e la stessa lettura nel resto del mese;
* la stessa regola **a pesi uguali** (lo studio dice che lì l'effetto si rovescia);
* la forma intera dello studio, da leggere: vincenti (il 10% con il momento più alto) comprati e perdenti venduti, pesi per
  capitalizzazione, 47,5% per lato, nella stessa finestra, con i costi;
* anno per anno, il 2020 e il 2022 a parte;
* quanti perdenti per mese, quanti senza il numero di azioni, i settori più presenti se la composizione storica li ha;
* i costi pagati, il prestito compreso;
* l'esame rifatto con le frazioni di azione, come la prova 70 (sola lettura).

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso, dal 2 gennaio 2025 al 30 settembre 2026, una volta. È la
prima apertura della famiglia «il momento dei titoli» (la prova 13 non l'ha aperto).

## Precisazioni prima del calcolo (7 dicembre 2026, dopo il programma e prima di qualsiasi esecuzione sui dati veri)

Il programma (`prove/p073.py`) chiude i punti che le regole lasciavano aperti; l'elenco intero è nella lista `AMBIGUITA` del
programma, che finisce anche nei risultati. Le scelte che contano di più:

* **La prima finestra è febbraio 2017, non gennaio 2016.** I prezzi di Alpaca partono fra novembre 2015 e gennaio 2016, e il momento
  12-2 chiede la chiusura della fine del mese m−13: come la prova 13 (dal 2017-02-01), le finestre con le posizioni sono al massimo
  95. Il conto parte lo stesso alla chiusura del 31 dicembre 2015 e i mesi prima stanno in contanti (la lettura più severa). *(8
  dicembre: ora il programma la fissa, anche se i prezzi cominciano a novembre 2015; vedi sotto.)*
* **La composizione dell'indice a τ−10** è quella dell'ultima fine mese uguale o prima di τ−10 (il file della composizione ha solo
  le fine mese), come le prove 30 e 58.
* **Un'azienda con più simboli nell'indice** (per esempio GOOG e GOOGL) pesa una volta sola: la sua capitalizzazione si divide fra i
  suoi simboli.
* **Un perdente senza il numero di azioni non viene sostituito**; se nessun perdente l'ha, il mese resta in contanti.
* **Condizione 6, punto (b)**: i pesi di τ−11 contengono già il guadagno dei giorni 5-8 dello stesso mese, che renderebbe la
  condizione più facile. Decide la versione con i pesi riportati alla chiusura del 4° giorno di borsa del mese (il peso per il
  guadagno del titolo dal 4° giorno a τ−11 all'indietro, poi rinormalizzato); la versione con i pesi di τ−11 tali e quali si scrive
  accanto e non decide.
* **L'asta di chiusura** si simula con barre che hanno apertura, massimo e minimo uguali alla chiusura: l'ordine si esegue alla
  chiusura di τ−10 e paga metà scarto e slittamento come un ordine a mercato.

### Precisazioni dopo la revisione separata, prima del primo calcolo (8 dicembre 2026)

Due revisori separati hanno letto regole, programma e test (7 dicembre). La prova **non è ancora stata calcolata**: queste
precisazioni vengono prima della prima esecuzione sui dati veri, e il programma le segue (le stesse frasi sono nella lista `AMBIGUITA`,
che finisce nei risultati). Sono scelte della sessione principale.

* **Il momento si calcola per azienda, non per simbolo.** Con i prezzi «di allora» di Alpaca un simbolo nuovo comincia il giorno del
  cambio: senza correzione chi cambia nome (UTX→RTX, FB→META e gli altri) resterebbe senza il momento per circa un anno.
  * **Quali cambi.** Quelli di `stock/universo/cambi_di_nome.csv` (18), più quelli che il file della composizione mostra e quel file
    non ha (il simbolo vecchio esce e il nuovo entra nello stesso mese, la stessa azienda con un nome nuovo): PX→LIN, HCP→PEAK,
    SYMC→NLOK, BBT→TFC, CBS→VIAC, IR→TT, ARNC→HWM, MYL→VTRS, LB→BBWI, COG→CTRA, VIAC→PARA, DISCA→WBD, FISV→FI, CDAY→DAY (14, con il
    primo giorno del mese del cambio). Un'azienda che cambia due volte (HCP→PEAK→DOC) usa la storia già unita.
  * **La storia dell'azienda.** Prima del cambio le chiusure rettificate «di allora» del simbolo vecchio, poi quelle del nuovo. La
    giunta: J0 è la prima barra del nuovo dal giorno del file in poi; L l'ultima barra del vecchio prima di J0; J la prima barra del
    nuovo dopo L. Così un giorno del file in anticipo (HRS→LHX è scritto il 1° giugno 2019) o in ritardo non lascia buchi, e le barre
    del simbolo nuovo prima del cambio, quando era di un'altra azienda (DOC fino al 1° marzo 2024 era Physicians Realty), non entrano.
  * **Il guadagno del giorno del cambio** (da L a J): la chiusura non rettificata del nuovo in J per il suo frazionamento di quel giorno,
    divisa per la chiusura non rettificata del vecchio in L meno i dividendi di quel giorno (le scissioni valutate come dividendi, come
    `prepara_titolo`), meno 1. Gli stacchi del giorno si prendono dalle barre del nuovo; se lì manca un tipo (frazionamento o
    dividendo), da quelli che Alpaca ha scritto sotto il simbolo vecchio con la data dopo L e fino a J. La parte vecchia si riporta alla
    scala della nuova con quel guadagno. Senza la chiusura del vecchio in L la storia comincia in J, e si conta.
  * **Dove vale.** Per il momento (e per la chiusura di τ−11 che il momento chiede) nelle finestre con τ−11 da J in poi. Per entrare
    serve sempre la barra del simbolo stesso a τ−11; capitalizzazione, ordini e condizione 6 usano il simbolo con le sue barre, come
    prima. Un simbolo vecchio ancora nella composizione dopo la sua ultima barra resta «senza la chiusura di τ−11», come prima.
  * **I simboli passati a un'altra azienda** senza un buco nelle barre: UA (le azioni A fino al 7 aprile 2016, poi le C), JCI
    (Johnson Controls Inc., poi l'ex Tyco dal 6 settembre 2016), FOXA e FOX (21st Century Fox, poi Fox Corporation dal 20 marzo 2019),
    DOW (Dow Chemical fino all'agosto 2017, poi Dow Inc. dal 1° aprile 2019), IR (Ingersoll-Rand plc, poi l'ex Gardner Denver dal 2
    marzo 2020), ARNC (Arconic Inc., poi la nuova Arconic Corp. dal 1° aprile 2020). Una finestra con la fine di m−13 prima del giorno
    del cambio e τ−4 da quel giorno in poi lascia il titolo «senza il momento»: il titolo resta fuori finché non ha 12 mesi di storia
    sua (e non si tiene una posizione a cavallo del cambio). DOC non serve qui: lo copre il cambio PEAK→DOC. Solo per FOXA e FOX
    nella finestra di marzo 2019 il cambio cade fra τ−11 e τ−4: togliere il titolo da quel mese usa un giorno che a τ−11 non era
    ancora passato (l'operazione era annunciata); si accetta, perché se no il conto terrebbe una posizione che a metà finestra
    cambia azienda.
  * **Un buco di più di 7 giorni di calendario** fra due barre consecutive, dall'ultimo giorno di m−13 all'ultimo di m−2, lascia il
    titolo «senza il momento». Nessun controllo sui salti di prezzo.
  * **Nei risultati**: quanti «senza il momento» per cambio di simbolo e per un buco (in tutto e per anno), e ogni giunta con il suo
    guadagno del giorno del cambio, da leggere (un salto grande vorrebbe dire uno stacco che Alpaca non ha).
* **Le azioni in circolazione.** La dichiarazione scelta deve avere la data di riferimento al massimo 400 giorni prima di τ−11;
  altrimenti il titolo è «senza il numero di azioni» (si conta). Così sparisce anche il problema dei frazionamenti fra la data di
  riferimento e l'inizio delle barre. Un numero sotto 1 milione di azioni, o una capitalizzazione (il numero per la chiusura non
  rettificata di τ−11) sotto 100 milioni di dollari, conta come «senza il numero di azioni». I «senza» si contano per motivo.
* **Correzione di una frase delle precisazioni del 7 dicembre**: il numero della SEC non è «la somma delle classi». È il numero che
  l'azienda scrive in copertina: per un'azienda con più classi può essere la somma o il numero di una classe sola, e nei dati della prova
  39 spesso manca (GOOGL, UA, NWS, META) o è vecchio. La regola resta (un'azienda con più simboli fra i membri pesa una volta sola, la
  capitalizzazione divisa fra i suoi simboli); il peso di un'azienda con più classi può quindi essere sbagliato: si accetta e si dice.
* **La prima finestra è febbraio 2017, fissata nel programma** (`PRIMA_FINESTRA`): i mesi da gennaio 2016 a gennaio 2017 restano in
  contanti anche se i prezzi cominciano a novembre 2015 (così l'universo dei primi mesi non lo decide l'archivio di Alpaca). La frase
  delle precisazioni del 7 dicembre («la prima finestra è febbraio 2017», «al massimo 95») ora vale comunque. **Il primo giorno della
  serie** (il primo di borsa del 2016) non ha una chiusura prima nella serie: niente interessi e niente da togliere, il suo guadagno
  oltre i contanti è zero anche se il simulatore comincia nel novembre 2015.
* **Lo SPY dell'esame** («tenere lo SPY sugli stessi giorni») comincia dalla chiusura del giorno di borsa prima del primo giorno della
  serie (il 31 dicembre 2015): il suo primo rendimento è quello del 4 gennaio 2016, come la serie. Viene dall'archivio dello SPY scaricato
  come i titoli (dal novembre 2015, lo stesso del calendario), con la stessa rettifica di `p070.spy_vero`; se i giorni non sono quelli
  della serie, il programma si ferma. Per questo i giorni dello SPY devono avere la chiusura del 31 dicembre 2015 (prima bastava
  cominciare entro metà gennaio 2016): se non l'hanno, il programma si ferma prima di leggere i prezzi dei titoli.
* **Il calendario.** I giorni dello SPY si confrontano con il calendario di Alpaca (`alpaca.calendario`, dal 2 novembre 2015 al 31
  dicembre 2024, come la prova 70): dal primo giorno dello SPY devono essere gli stessi, uno a uno; se differiscono anche di un giorno
  il programma si ferma (un giorno mancante sposterebbe τ−k di quel mese senza dirlo).
* **Dopo il secondo controllo separato** (8 dicembre, sempre prima del primo calcolo; scelte della sessione principale). Il revisore ha
  trovato un problema Alto, uno Medio e quattro Bassi; il programma ora fa così.
  * **I cambi «all'indietro» della composizione.** Il file della composizione scrive alcune aziende con il simbolo di oggi anche negli
    anni prima del cambio: con i prezzi «di allora» quel simbolo non ha barre prima, e l'azienda restava fuori prima del cambio (senza
    la chiusura di τ−11) e senza il momento per un anno dopo. Si aggiungono ai cambi 16 coppie (`INDIETRO` nel programma), con il primo
    giorno di borsa del simbolo nuovo preso dai fatti pubblici (comunicati delle società e avvisi delle borse): MHFI→SPGI 28 aprile
    2016, UA→UAA 8 aprile 2016, AA→ARNC 1° novembre 2016, YHOO→AABA 19 giugno 2017, BHI→BHGE 5 luglio 2017, TSO→ANDV 1° agosto 2017,
    COH→TPR 31 ottobre 2017, Q→IQV 15 novembre 2017, DLPH→APTV 5 dicembre 2017, PCLN→BKNG 27 febbraio 2018, HCN→WELL 28 febbraio
    2018, CBG→CBRE 20 marzo 2018, LUK→JEF 24 maggio 2018, WYN→WYND 1° giugno 2018, DPS→KDP 10 luglio 2018, KORS→CPRI 2 gennaio 2019.
    Le ha trovate un controllo sulla composizione e sui codici SEC della prova 39 (nessun prezzo): un simbolo con il primo codice più
    di 75 giorni dopo la prima comparsa nella composizione. Gli altri simboli trovati così non sono cambi all'indietro (BRK.B, GOOGL e
    KMX hanno depositi con un altro simbolo o radi; BALL, CPAY, ELV e PARA sono cambi già nella lista); fra gli 11 simboli senza codici
    solo CCEP lo è (CCE→CCEP, maggio 2016), e non serve, perché esce dall'indice prima della prima finestra. Il giorno scritto conta poco:
    la regola della giunta trova il giorno vero nelle barre (per AA, DLPH e UA, riusati da un'altra azienda, il giorno scritto è
    quello vero o prima).
  * **Prima del cambio il simbolo della composizione si legge con quello vecchio per tutto**: barre, chiusura di τ−11, momento, numero
    di azioni, ordini, condizione 6 e settore, nelle finestre con τ−11 prima della prima barra del simbolo nuovo (J; senza la giunta,
    il giorno scritto). A τ−11 si sa già se il nuovo ha cominciato, quindi non si guarda nel futuro. Dopo, il momento usa la storia
    dell'azienda come per gli altri cambi. I simboli vecchi si chiedono ai prezzi anche se la composizione non li scrive mai.
    Un'azienda scritta due volte nello stesso mese (KORS e CPRI nel 2016-2018) conta una volta.
  * **Il codice SEC dei cambi all'indietro.** I simboli vecchi non sono nei codici della prova 39 (tranne KORS e UA): se il codice del
    simbolo manca, si usa quello del primo deposito del simbolo nuovo fino al 31 dicembre 2024, che è la stessa azienda; lo stesso per
    il simbolo nuovo nei giorni fra il cambio e il suo primo deposito. BHI aveva un codice diverso da BHGE (che ha le dichiarazioni solo
    dal 2023): prima del cambio resta «senza il numero di azioni», come BHGE dopo, e si conta. Il settore che manca a uno dei due
    simboli si prende dall'altro.
  * **AA e DLPH fra i simboli passati a un'altra azienda** (dal 1° novembre 2016 la nuova Alcoa, dal 5 dicembre 2017 Delphi
    Technologies): una finestra a cavallo del cambio non mescola due aziende. Una posizione nel simbolo vecchio quando il cambio cade
    fra τ−11 e τ−4 (con i giorni scritti succede per YHOO a giugno 2017, CBG a marzo 2018 e LUK a maggio 2018) si chiude con la regola
    dei 5 giorni senza barre, come per gli altri cambi.
  * **La regola del 15% sul giorno del cambio.** Se il guadagno dall'ultima chiusura del simbolo vecchio (L) alla prima del nuovo (J)
    si scosta da quello dello SPY rettificato negli stessi giorni di più del 15% in valore assoluto, la storia comincia dal simbolo
    nuovo (come senza il vecchio): uno stacco di quel giorno che Alpaca non scrive (le scissioni di UTX→RTX, IR→TT, ARNC→HWM, LB→BBWI,
    DWDP→DD, i contanti di WRK→SW, BHI→BHGE e DPS→KDP) diventerebbe un crollo finto che per un anno spinge l'azienda fra i perdenti, e
    la prova si lancia una volta sola. Il caso si conta e si elenca nei risultati, con il guadagno del titolo e quello dello SPY. Questa
    regola sostituisce «nessun controllo» sul giorno del cambio scritto sopra (la frase «nessun controllo sui salti di prezzo» resta per
    il momento).
  * **Nei risultati**, in più: le giunte scartate dalla regola del 15%; i titoli-mese letti con il simbolo vecchio, coppia per coppia;
    e, simbolo per simbolo con i mesi, i membri senza la barra di τ−11 che hanno barre solo più avanti («simbolo di oggi nella
    composizione»: se resta qualcuno, è un cambio all'indietro che manca).
  * **I costi dello SPY.** Gli scarti misurati sono quelli di `dati/ESITO_CONTROLLI_UNIVERSO.md` e, per i simboli che quella tabella non
    ha, quelli di `dati/ESITO_CONTROLLI.md`. Lo SPY non è nella prima ed è misurato nella seconda (0,37 punti base di mediana): paga
    metà della mediana (0,185 punti base) più 0,5 di slittamento per ordine, come le prove 15, 16 e 25, e non i 5 + 2 punti base dei
    titoli non misurati. Il motivo è la regola delle prove, «scarto misurato dove c'è»: sono i costi veri, non una soglia più bassa
    (lo stesso vale per BRK.B se è fra i titoli). I risultati scrivono lo scarto usato e quanto ha pagato lo SPY.
  * **I test nuovi**: un simbolo della composizione che esiste solo dopo il suo cambio ha il momento a 12 mesi dal cambio con la storia
    del vecchio, e prima del cambio è letto con il vecchio (anche il numero di azioni); un simbolo nuovo che prima del cambio era
    nell'indice come un'altra azienda (come DD) ha il suo momento prima di J; il calendario di Alpaca senza un giorno ferma il
    programma; uno stacco del vecchio dopo J non conta; il simbolo vecchio che la composizione non scrive mai si chiede ai prezzi; uno
    stacco mancante fa scattare la regola del 15%; lo SPY paga lo scarto misurato.
* **I controlli del programma** (test, senza rete): un titolo rinominato ha il momento nella finestra dopo il cambio, un simbolo
  riassegnato non mescola due aziende; nessuno sguardo nel futuro dentro il mese (prezzi stravolti da τ−10 in poi in due mesi, luglio
  2020 e marzo 2022: i piani del mese, i perdenti, i senza azioni e i momenti restano gli stessi); la condizione 6 decide con (b) a
  pesi riportati al 4° giorno anche quando (a) sta fra le due versioni di (b); la serie della miscela è 3/4 la miscela della prova 25 e
  1/4 la strategia sui giorni in comune; con il calendario finto dal 2 novembre 2015 la prima finestra resta febbraio 2017, la serie
  comincia il 4 gennaio 2016 e il primo giorno ha un guadagno oltre i contanti uguale a zero.

### Precisazione del 10 dicembre 2026, dopo il primo lancio fermato prima di ogni calcolo

Il primo lancio (10 dicembre 2026, 21:23 UTC) si è fermato al controllo dei giorni: le barre di Alpaca dello SPY cominciano il **4 gennaio 2016**, non c'è la chiusura del 31 dicembre 2015 che le precisazioni chiedevano. Il conto parte quindi dalla **prima chiusura disponibile** (4 gennaio 2016) e la serie dal giorno dopo; lo SPY dell'esame sugli stessi giorni (la proposta del primo revisore: «il 31 dicembre 2015 o l'ultima chiusura disponibile»). Non cambia niente dell'esame: fino alla prima finestra (febbraio 2017) il conto è tutto in contanti. Nessun risultato è stato calcolato prima di questa riga.

Il secondo lancio (21:30 UTC) si è fermato a un secondo controllo, sempre prima di ogni calcolo: la serie cominciava ancora il 4 gennaio. Ora il conto parte alla chiusura del 4 gennaio 2016 e **la serie comincia il 5 gennaio 2016** (`CONTO_DAL`), con lo SPY dell'esame dalla stessa chiusura.
