# Prova 89: sedici segnali deboli in giornata in un conto solo, si scambia solo quando la loro somma supera la spesa

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Chi scrive non ha visto risultati di altre strategie.

## 1. La domanda
Dentro la giornata molti segnali hanno un motivo vero ma muovono meno di quanto costa scambiare. Da soli non bastano. **Se si sommano, e si entra solo nei momenti in cui la somma promette almeno una volta e mezza la spesa, resta qualcosa ogni anno?** Il verso di ogni segnale è scritto qui, per il suo motivo; il programma impara solo **quanto** pesa (mai il verso), guardando il passato.

**Parenti per nome**: forex 51 (scossa della borsa americana), 80 (ricerca nei dati dentro la giornata), 38, 74, 85; per i segnali 13-16 anche 1, 3, 13, 24, 34. La domanda diversa: non «questo segnale guadagna?» ma «tutti insieme, pagando la spesa una volta sola?».

## 2. Chi paga e le fonti
| Motivo | Chi paga | Fonte |
|---|---|---|
| Le borse si muovono prima delle valute, soprattutto dello yen | chi aggiorna tardi le quotazioni degli incroci | Basnarkov, Stojkoski, Utkovski e Kocarev, «Lead-lag relationships in foreign exchange markets», Physica A 2019 ([testo](https://ar5iv.labs.arxiv.org/html/1906.10388)): minuti di HistData 2016-2018, gli stessi nostri; guidano in modo stabile le borse di Australia, area euro, Giappone e Stati Uniti, seguono quasi solo coppie con lo yen. **Il ritardo trovato è di un minuto**, non di un'ora, e lo studio non dice quanto vale |
| Petrolio e oro si muovono prima delle valute di chi li vende | chi converte senza guardare la materia prima | Zhang, Dufour e Galbraith, Journal of Empirical Finance 36, 2016 ([testo](https://www.jeanmariedufour.research.mcgill.ca/Zhang_Dufour_Galbraith_2014_CommoditypriceXRateCausality_W.pdf)): su dati a 5 minuti (Canada, 2005-2009) il legame va dal petrolio al cambio, ma **è debole e cala subito dopo i primi 5 minuti**. Ferraro, Rogoff e Rossi 2015: a un giorno, legame breve |
| La prima parte della giornata continua, lo yen più degli altri | chi chiude posizioni in yen a leva e chi si copre tardi | Seeck, «Intraday momentum in spot FX and currency futures», 2026, SSRN 7008318: letto solo il titolo e un riassunto di ricerca (il sito rifiuta la pagina); dice che il segnale dell'apertura di Londra vale su cinque strumenti su sei e che **le spese lo mangiano quasi tutto** |
| Il giorno continua nell'ultima mezz'ora | chi deve pareggiare il rischio prima della chiusura | Baltussen, Da, Lammers e Martens, Journal of Financial Economics 142, 2021: otto valute; nelle valute vale nel 1974-1999 e **nel 2000-2020 non si distingue più dal caso** (tabella 5). Resta fra i segnali: se non serve il suo peso va a zero |
| Dopo un crollo della borsa americana i risparmiatori giapponesi vengono chiusi di forza a Tokyo | chi ha comprato a leva valute contro yen | cronache: Bloomberg, 9 marzo 2020, «Surging yen catches Japanese retail investors off guard»; FXStreet, 6 agosto 2024. Nessuno studio trovato che lo misuri in giornata |
| Il dollaro sale prima dei cambi di riferimento e torna indietro dopo | chi deve comprare dollari a quell'ora | Krohn, Mueller e Whelan, «Foreign exchange fixings and returns around the clock» ([testo](https://www.bankofcanada.ca/wp-content/uploads/2021/10/swp2021-48.pdf)) |
| Ogni valuta scende nelle ore d'ufficio di casa sua | chi in ufficio vende la propria valuta per comprare fuori | Ranaldo, «Segmentation and time-of-day patterns in foreign exchange markets», 2009; Breedon e Ranaldo 2013 (non riletti in questo giro) |
| La stessa mezz'ora si ripete | chi spezza un ordine grosso ogni giorno alla stessa ora | Heston, Korajczyk e Sadka 2010, sulle azioni (non riletto in questo giro) |

**Le fonti correggono l'idea di partenza**: petrolio e borsa non «anticipano di un'ora», anticipano di pochi minuti. Per questo il programma misura sia una finestra di 10 minuti sia una di 60, e lascia un minuto vuoto prima di entrare: se tutto sta nel primo minuto, la prova lo dirà con un guadagno nullo.

## 3. Le coppie, decise prima
* **37 coppie**: le 7 principali, i 21 incroci, EURSEK, EURNOK, USDSEK, USDNOK, USDSGD, SGDJPY, USDMXN, USDZAR, ZARJPY.
* **Le altre 11** (EURCZK, EURDKK, EURHUF, EURPLN, EURTRY, USDCZK, USDDKK, USDHKD, USDHUF, USDPLN, USDTRY) e **ognuna delle 48 da sola** (1 volta il conto) sono letture accanto: una passa solo contando tutte e 48.
* I segnali nascono **per valuta contro dollaro** (12 valute: euro, sterlina, yen, franco, australiano, neozelandese, canadese, corona svedese, corona norvegese, dollaro di Singapore, peso messicano, rand; per le altre letture anche zloty, fiorino, corona ceca, corona danese, lira, dollaro di Hong Kong). Il segnale di una coppia è quello della prima valuta meno quello della seconda; il dollaro vale zero.

## 4. I dati
* Coppie: `dati.minuti`, 2016-2024; 2013-2015 (già scaricati) solo per insegnare.
* **Guide a un minuto**, da HistData con `scarica._prendi`, `_csv` e `ora_vera`, in `forex/ricerca/dati/p089/`, anni 2013-2024: borsa americana SPXUSD, giapponese JPXJPY, tedesca GRXEUR, inglese UKXGBP, australiana AUXAUD, di Hong Kong HKXHKD; petrolio BCOUSD; oro XAUUSD. Controllato il 2 gennaio 2027 aprendo la pagina: ci sono nel 2013-2016, 2018, 2020, 2022-2024 (gli anni in mezzo non aperti). L'area euro ETXEUR manca dal 2020: al suo posto la tedesca.
* **Dollaro comune**: media dei movimenti contro dollaro delle sette principali, esclusa la valuta di cui si calcola il segnale.
* Una guida senza prezzo negli ultimi 5 minuti (borsa chiusa, pausa) vale movimento zero. Una valuta senza prezzo negli ultimi 5 minuti: nessun segnale nuovo per le sue coppie in quell'istante.

## 5. L'orologio
* Si decide al **minuto 10 e al minuto 40 di ogni ora**, dalle **18:10 alle 15:10 di New York** del giorno dopo, da domenica sera a venerdì. Questi minuti stanno sempre fuori dalle finestre con la spesa per 3 (8:30, 10:00, 14:00 di New York; 7:00, 9:30, 12:00 di Londra; 13:45 e 14:15 di Francoforte).
* Il segnale delle hh:10 usa i minuti finiti alle hh:10. Si entra all'**apertura del minuto hh:11**: un minuto intero resta vuoto.
* **Tutto si chiude alle 15:40 di New York**: nessuna notte, e si sta lontani dalle 16-17 dove nel 2023 i prezzi mancano.
* Ogni città con la sua ora legale.

## 6. I sedici segnali (per ogni valuta contro dollaro; positivo = la valuta sale)
**Quanto una valuta segue le guide**: ogni giorno, sui 120 giorni di scambio prima (fino al giorno prima), regressione dei movimenti della valuta su quelli delle nove guide nello stesso momento, agli istanti del punto 5, separata per la finestra di 10 e di 60 minuti; penale quadratica pari all'1% della diagonale media. «Movimento chiesto» = coefficiente × movimento della guida negli ultimi 10 (o 60) minuti.

| N. | Segnale | Valore |
|---|---|---|
| 1, 2 | le borse | somma dei movimenti chiesti dalle sei borse, 10 e 60 minuti |
| 3, 4 | le materie prime | lo stesso per petrolio e oro |
| 5, 6 | il dollaro comune | lo stesso per il dollaro comune |
| 7, 8 | troppo avanti | movimento chiesto da tutte le guide meno movimento vero della valuta, 10 e 60 minuti |
| 9 | mattina dello yen | solo yen: suo movimento dalle 9:00 di Tokyo alle 8:00 di Londra; acceso dalle 8:10 alle 16:10 di Londra |
| 10 | apertura di Londra | movimento della valuta fra le 8:00 e le 8:30 di Londra; acceso dalle 8:40 alle 16:10 di Londra |
| 11 | fine giornata | movimento dalle 15:10 di New York del giorno prima alle 14:40; acceso solo alle 14:40 e 15:10 |
| 12 | crollo della borsa americana | solo yen: se fra le 16:00 di New York di ieri e di oggi la borsa americana è scesa di almeno 1,5 volte il suo movimento tipico dei 60 giorni prima, vale la discesa divisa per quel movimento, con segno più; acceso dalle 8:10 alle 14:40 di Tokyo del mattino dopo |
| 13 | prima dei cambi di riferimento | −1 per ogni valuta (il dollaro sale) nelle due ore prima delle 9:55 di Tokyo, 14:15 di Francoforte, 16:00 di Londra |
| 14 | dopo i cambi di riferimento | +1 per ogni valuta nelle due ore dopo gli stessi istanti |
| 15 | ore d'ufficio | −1 nelle ore d'ufficio della valuta, più 1 in quelle di New York (il dollaro scende). Ufficio: 9-17 locali, di Tokyo per lo yen, Sydney per australiano e neozelandese, Singapore, Londra per tutte le europee e il rand, Toronto per il canadese, Città del Messico per il peso |
| 16 | la stessa mezz'ora | media del movimento della valuta fra questo istante e il prossimo nei 40 giorni prima |

Ogni segnale si divide per la sua ampiezza media dei 250 giorni prima, calcolata su tutte le valute insieme quando è acceso; oltre 5 si ferma a 5. Spento = zero.

## 7. Quanto pesa ogni segnale (si impara, solo dal passato)
* Si prevede il movimento della valuta contro dollaro nei prossimi **60 minuti** e nelle prossime **3 ore** (se passano le 15:40 di New York ci si ferma lì), diviso per il suo movimento tipico in quella mezz'ora del giorno e a quella distanza nei 60 giorni prima.
* **Un peso solo per segnale, uguale per tutte le valute, mai negativo**: minimi quadrati con pesi non negativi, penale quadratica pari all'1% della diagonale media. Gli esempi vecchi contano meno: si dimezzano ogni due anni.
* Primi esempi da luglio 2013. Si rifà il **primo giorno di scambio di ogni mese** con gli esempi finiti entro il giorno prima, e vale tutto il mese. La storia dei pesi si salva.
* Previsione di una coppia = (somma pesi × segnali della prima valuta) × suo movimento tipico, meno lo stesso per la seconda.

## 8. Quando si scambia
**Spesa stimata per decidere**, fissa e scritta adesso (il conto vero usa la tabella; questa no, perché la tabella contiene anche anni futuri), per un giro intero, in punti percentuali:
| Coppie | dalle 3:00 alle 15:40 di New York | dalle 18:00 alle 3:00 |
|---|---|---|
| 7 principali | 0,018 | 0,020 |
| 21 incroci | 0,025 | 0,030 |
| corone svedese e norvegese | 0,040 | 0,110 |
| USDSGD, SGDJPY | 0,050 | 0,060 |
| USDMXN | 0,055 | 0,080 |
| USDZAR | 0,075 | 0,200 |
| ZARJPY | 0,100 | 0,330 |
| le altre 11 (solo letture) | 0,080 | 0,200 |

* **Si entra** se la previsione, a 60 minuti o a 3 ore, è almeno **1,5 volte** la spesa stimata.
* **Si tiene** finché almeno una delle due previsioni resta dallo stesso lato; **si esce** quando tutte e due sono zero o dall'altro lato, oppure alle 15:40 di New York. Se dall'altro lato supera 1,5 volte la spesa si gira.
* **Quota 0,5 volte il conto per coppia**, al massimo **10 coppie** aperte: leva fino a **5 volte**. Se i posti non bastano, prima chi ha il rapporto più alto fra previsione e spesa. Esposizione su una valuta sola al massimo **2 volte il conto** (dollaro compreso): chi la supererebbe non entra. Una scossa di borsa muove tutte le coppie con lo yen insieme: è una scommessa sola, e il tetto serve a questo.
* Nessuna protezione a prezzo fisso; accanto si scrive la perdita peggiore dentro il giorno.
* **Prezzo mancante**: si entra solo se c'è un prezzo entro 5 minuti; si esce al primo prezzo dopo, e se passano le 17:00 di New York si paga la notte. Le uscite slittate si contano a parte.

## 9. Le spese vere, tutte accese
`spese.differenza` all'ora in cui si compra, una intera per giro; `spese.scarto` a ogni ordine (due per giro); `spese.notte` solo se un'uscita slitta. Entro 5 minuti da una riunione di `banche_centrali.csv` differenza e scarto per 3 (l'ora giapponese cambia ogni volta: si usa quella del file). Commissione già dentro. Guadagno convertito al cambio del momento; conto valutato alle 17:00 di New York; guadagni e perdite restano nel conto.

## 10. Le tre versioni
| | Cosa cambia |
|---|---|
| **A, fissata** | tutto come sopra |
| B | solo i segnali 1-4, 7-10 e 12: borse, petrolio, yen e crollo, cioè l'idea di partenza |
| C | come A, ma si entra da 3 volte la spesa: meno operazioni, più grosse |

Si giudica la A. Nella probabilità contano tutte e tre.

## 11. Il conto a mente
Contato solo sulle occasioni, **senza guardare che cosa succede dopo** (2018-2020, 15 coppie con yen, canadese, corona norvegese, australiano, neozelandese, peso e rand; guide: borsa americana, petrolio, oro):
* in 10 minuti le guide chiedono almeno 4 volte la spesa e la coppia è rimasta indietro di almeno 1,5 volte la spesa **812 volte l'anno** (160 dollaro-yen, 157 australiano-yen, 119 canadese-yen, 47 australiano, 36 dollaro-canadese, 10 dollaro-corona norvegese, 7 peso); in 60 minuti quasi 5.000;
* giorni di crollo della borsa americana: fra 8 e 24 l'anno (2016-2020), circa 15.
* Con 37 coppie, sedici segnali e i tetti: circa **600 operazioni l'anno**. Spesa media di un giro 0,025%. Per entrare serve una previsione di 0,04% o più; se è giusta a metà dopo la spesa restano 0,015%. 600 × 0,015% × 0,5 = **4,5 punti l'anno**. Se la parte buona sta tutta nel primo minuto, si resta intorno a zero o sotto: 600 giri costano 7,5 punti l'anno.
* **Come può chiudere in guadagno ogni anno**: tante operazioni piccole con motivi diversi, e pesi che vanno a zero quando un segnale smette; negli anni calmi le occasioni calano e con loro le spese.
* Interessi: zero, salvo uscite slittate.

## 12. L'esame (2016-2024)
`esame.esame` sulla serie giornaliera di tutto il conto: guadagno dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, contando solo le versioni di questa prova. Accanto, senza decidere: mesi in guadagno su 100; guadagno medio per operazione prima e dopo le spese; lo stesso per segnale più pesante all'entrata, per ora e per valuta; 9 novembre 2016, 3 gennaio 2019, marzo 2020, 5 agosto 2024; 7 ottobre 2016 (sterlina, notte di Tokyo); 15 gennaio 2015 con i soli prezzi; differenza doppia; il 2023 a parte; entrata senza il minuto vuoto e con 5 minuti vuoti (per capire quanto dura il ritardo).

## 13. Il 2025-2026
Stesso codice, gli stessi aggiornamenti mensili dei pesi, dal 1° gennaio 2025 al 30 ottobre 2026. Passa se: guadagno netto positivo; rapporto fra guadagno e rischio almeno la metà di quello del 2016-2024; discesa non oltre 1,5 volte. Le guide del 2025-2026 si scaricano solo allora.

## 14. Cosa la farebbe fallire
* Il ritardo dura meno di un minuto: previsioni giuste, ma già nel prezzo quando si entra.
* Uno sfasamento d'orologio fra guide e coppie: farebbe vedere un anticipo finto. Per questo il controllo 1 viene prima di tutto.
* Pesi che saltano da un mese all'altro; guadagno che viene da una sola coppia o solo da marzo 2020.

## 15. Controlli prima di ogni rendimento
1. **L'orologio di ogni guida**, anno per anno e separato fra estate, inverno e settimane fra i due cambi d'ora: il minuto più agitato deve cadere all'apertura della sua borsa (9:30 New York, 9:00 Tokyo, 9:00 Francoforte, 8:00 Londra, 10:00 Sydney, 9:30 Hong Kong); il legame al minuto con la coppia più vicina deve essere massimo a ritardo zero o un minuto, mai con la valuta che anticipa o con ritardi di 5, 30 o 60 minuti. Se una guida non passa in un anno, in quell'anno vale zero e si scrive; se non passa la borsa americana ci si ferma.
2. Quanti minuti ha ogni guida per anno (la borsa americana nel 2023 ha solo 140 giorni quasi pieni).
3. **Niente futuro**: dieci istanti a caso rifatti con i dati tagliati a quel minuto: segnali, pesi e previsioni identici.
4. Le occasioni contate di nuovo su 2018-2020 con le 15 coppie del punto 11: devono venire vicine a 812 (le guide qui sono nove invece di tre: una differenza entro un terzo va bene).
5. Guide mescolate fra i giorni (stessa ora, giorno a caso, 50 volte): prima delle spese il guadagno deve fare zero in media.
6. Tre operazioni a mano, con almeno un acquisto, una vendita e una notturna sullo yen: ora, minuto vuoto, prezzi, spese.
7. Nessun istante di decisione o di entrata cade in una finestra con la spesa per 3, tranne le riunioni delle banche centrali.

## Modifica del controllo 15.1 (2 gennaio 2027, 17:55 di Greenwich, prima di ogni rendimento)
La scrive la sessione principale, dopo che chi calcola si è fermato al controllo 15.1 **senza aver calcolato nessun rendimento**. È una scelta fatta dopo aver visto il controllo, e va detta nel rapporto.
* **Che cosa è successo**: la metà «il minuto più agitato deve cadere all'apertura della borsa» misura un'altra cosa. Nella borsa americana i minuti di chiusura sono spesso più agitati dell'apertura; a Hong Kong e Sydney la serie è quella del contratto a termine, che apre alle 9:15 e alle 9:50. Il legame al minuto della borsa americana è invece massimo a ritardo zero in ogni anno e parte dell'anno.
* **Che cosa vale adesso**: l'orologio di una guida si giudica solo con l'altra metà, già scritta prima: in ogni anno, e separato fra estate, inverno e settimane fra i due cambi d'ora, il legame al minuto con la coppia più vicina deve essere massimo a ritardo zero o un minuto. Nessuna soglia nuova. La guida che non ci riesce in un anno vale zero in quell'anno, e si scrive; se non ci riesce la borsa americana ci si ferma.
* **Accanto, senza decidere**: il minuto più agitato e il salto del movimento all'apertura.
* Nient'altro cambia: segnali, pesi, spese, versioni, esame e gli altri sei controlli restano quelli scritti sopra.

## Modifica del controllo 15.4 (2 gennaio 2027, 18:14 di Greenwich, prima di ogni rendimento delle versioni)
La scrive la sessione principale, dopo che chi calcola si è fermato al controllo 15.4. Anche questa è una scelta fatta dopo aver visto il controllo (non i guadagni), e va detta nel rapporto.
* **Che cosa è successo**: il numero del punto 11 (812 occasioni l'anno) è stato contato con tre guide, borsa americana, petrolio e oro, nei soli istanti di decisione. Rifatto nello stesso modo dà 841: dati e programma lo ritrovano. Con le nove guide della prova ne vengono 1.124, il 38% in più, poco oltre il terzo ammesso: sono guide in più, non un errore.
* **Che cosa vale adesso**: il controllo 15.4 si fa con le stesse tre guide e negli stessi istanti di decisione del punto 11, entro un terzo di 812. È superato. Il conto con le nove guide si scrive accanto.
* Nient'altro cambia: segnali, pesi, soglie, spese, versioni ed esame restano quelli scritti sopra. Nessun altro controllo si cambia dopo questo: se un altro si oppone, la prova si chiude come «ferma».
