# Ricerca negli studi sul trading (SSRN e dintorni): strategie sulle azioni americane (7 dicembre 2026)

> Rapporto della sessione delle azioni, chiesto dal proprietario: «Hai provato ad accedere a SSRN so che lì ci sono centinaia
> o migliaia di studi sul trading. Fai una cosa accedi analizzali tutti e cerca di capire se tra tutti gli articoli c'è
> qualcosa di interessante che possiamo tramutare in strategie». Lavoro di più agenti: un calcolo sui segnali pubblicati,
> quattro ricerche, un filtro e un revisore scettico per ognuna delle idee scelte. Il registro (`REGISTRO.md`) non è stato
> cambiato e niente è stato committato da chi ha scritto questo file.

> **Aggiornamento del 7 dicembre 2026, decisione del proprietario: «i dati devono dirci se una strategia è valida oppure no».** Le
> idee «smontate» dagli scettici qui sotto (I116-I123) non sono bocciate: si provano sui dati (`REGISTRO.md`, «La coda della prova sui
> dati»).

**Esito in breve.**

- **Nessuna idea nuova resta dopo gli scettici.** Il filtro ne ha scelte 8, gli 8 scettici le hanno smontate tutte (sezione 4).
- **Il motivo comune:** anche se l'effetto dello studio fosse rimasto intero, sui nostri 9 anni (2016-2024) la prova avrebbe
  un t atteso intorno a 1-2, mentre l'esame chiede t 3 (o t 1,3 per entrare nella miscela). In più, in quasi tutti i casi il
  2016-2024 sta già dentro il campione degli autori, o è proprio il periodo che ha fatto scegliere l'idea: una prova lì non
  sarebbe una conferma.
- **Fra i segnali pubblicati rifatti da una raccolta seria** (207 ordinabili), 28 hanno t ≥ 2 nel 2015-2024 dopo la
  pubblicazione, ma metà può essere fortuna; solo 5 reggono anche sulle aziende grandi e con i pesi per valore, e nessuno di
  questi è insieme nuovo per noi, fattibile e sopravvissuto agli scettici (sezione 2).
- **Una cosa da capire:** la redditività lorda nella raccolta rende molto più che nella nostra prova 31 (sezione 3, pista 1).

**Avvertenza sui numeri.** Ogni numero ha accanto la sua fonte. Quando viene da un riassunto di terzi è scritto. Quando è una
stima nostra e non una misura, è scritto. **Il periodo chiuso (2 gennaio 2025 - 30 settembre 2026) non è stato usato**: dove una
fonte riporta numeri di quei mesi è scritto solo che esistono. Niente prezzi di mercato. Le cartelle delle crypto non sono state
toccate.

---

## 1. Il quadro

### SSRN non si apre, e come abbiamo coperto gli studi lo stesso

**«Tutti» non si può**: SSRN rifiuta gli accessi automatici (risponde 403) e il blocco **non è stato aggirato** (niente copie in
cache, proxy o specchi; evitate anche le copie su Scribd, che sono specchi). Gli studi sul trading però non vivono solo lì: la
maggior parte passa da SSRN e poi esce in una rivista, in un lavoro NBER, su arXiv o sul sito degli autori, e i più noti sono
stati **rifatti da raccolte indipendenti**. Abbiamo lavorato su queste, in cinque blocchi:

| Blocco | Cosa ha coperto | Cosa ha letto davvero | Candidati portati |
|---|---|---|---|
| **Raccolta Open Source Asset Pricing** (Chen e Zimmermann, versione di ottobre 2026) | 212 segnali pubblicati sulle azioni americane, rifatti come negli studi, più 114 «placebo» di controllo | Rendimenti mensili dei portafogli, ricalcolati da noi (sezione 2) | Segnali in sezione 2 |
| **Quantpedia** (catalogo e blog) | Le 82 strategie libere dello Screener, confrontate con il registro; 82 pagine del blog, 723 titoli unici, circa 576 dopo aver tolto crypto, valute, materie prime e annunci, scorsi tutti | 17 schede, 43 articoli sulle azioni e i fondi americani, 4 PDF in parte (appendice di Nathan-Suominen-Tasa, Zarattini-Pagani-Wilcox, Guo-Wachter, Vojtko-Hanicová) | 8 |
| **Autori pratici** (Concretum, Quantifiable Edges, Robot Wealth, CSS Analytics, Allocate Smartly) e studi su giorno e notte, mezz'ora, chiusura, fondi a leva, calendario | Circa 50 studi con almeno abstract o scheda, più circa 120 titoli scorsi per nome | 9 PDF o slide (5 dei 15 studi di Concretum) | 1 |
| **arXiv** (sezioni q-fin.TR, q-fin.PM, q-fin.ST, q-fin.CP, dal 2018 al 7 dicembre 2026) | 229 interrogazioni all'API pubblica, 1'349 lavori diversi, tutti i titoli scorsi; 614 tolti da un filtro sul testo (reti neurali, modelli linguistici, mercati non americani, crypto), ma i 46 con azioni americane e una prova fuori campione ricontrollati a mano | Circa 75 riassunti, 4 testi interi, 4 in parte | 2 (più 1 in coda) |
| **Riviste e NBER** | Circa 50 studi, più la tabella di Goyal, Welch e Zafirov con 46 predittori del mercato | 11 testi o PDF, il resto come abstract o riassunto di terzi; una decina citati da memoria e segnati come non aperti | 10 |

In tutto: **circa 240 studi o strategie guardati almeno nell'abstract** (contando i doppioni fra le ricerche), **circa 2'200 titoli
scorsi**, **326 segnali ricalcolati**. Ogni candidato è stato cercato con grep in `stock/REGISTRO.md` e `stock/IDEE_DA_GITHUB.md`
per parole chiave e autori. Il filtro ha unito i doppioni e diviso i candidati in tre gruppi: **8 scelti**, **21 già nel
registro**, **35 scartati** (sezione 5). Poi un revisore scettico per ognuno degli 8 è tornato alla fonte, ha rifatto i conti e
ha dato il verdetto (sezioni 3 e 4).

Una osservazione della ricerca su arXiv: il q-fin di arXiv è soprattutto teoria (prezzi delle opzioni, esecuzione, libro degli
ordini, crypto); le anomalie classiche delle azioni stanno su SSRN e nelle riviste, ed è per questo che la raccolta di repliche
è la fonte più utile.

### Cosa dicono le raccolte sul calo dopo la pubblicazione

| Fonte | Cosa dice | Indirizzo |
|---|---|---|
| **Open Source Asset Pricing**, calcolo nostro sui loro rendimenti | Del rendimento dello studio resta in media il **62%** dopo la fine del campione, il **47%** dopo la pubblicazione (mediana 0,41) e il **44%** nel 2015-2024 | https://huggingface.co/datasets/OpenSourceAP/CrossSection ; https://www.openassetpricing.com/data/ |
| **McLean e Pontiff**, Journal of Finance 71 (2016) | Versione pubblicata, dal riassunto dello studio (non dal testo): rendimenti più bassi del 26% fuori campione e del 58% dopo la pubblicazione, cioè ne resta circa il 74% e il 42%. Versione di lavoro del 2013, letta da uno scettico: circa −35% dopo la pubblicazione, **più forte nelle azioni con poco rischio proprio, cioè le grandi come le nostre** | https://doi.org/10.1111/jofi.12365 ; https://ivey.uwo.ca/media/3775549/pontiff.pdf |
| **Chen e Velikov**, FEDS 2020-039 (sintesi letta) | Contando scarto, pubblicazione ed era del trading moderno, l'anomalia media rende **8 punti base al mese**, le più forti 10-20 | https://www.federalreserve.gov/econres/feds/zeroing-in-on-the-expected-returns-of-anomalies.htm |
| **Bowles, Reed, Ringgenberg, Thornock**, «Anomaly Time» (versione di lavoro 2019), tabella 3 | Il guadagno dei 30 giorni dopo l'uscita dei conti scende da 1,08% (1998-2007) a 0,72% (2008-2017); la redditività lorda nei primi 5 giorni del 2008-2017 rende 0,05% (p 0,68): le anomalie «vengono arbitrate più in fretta» | https://jacobslevycenter.wharton.upenn.edu/wp-content/uploads/2019/09/Anomaly-Time.pdf |
| **Hou, Xue, Zhang**, NBER w23394 (2017), tabella 3, pannello F (solo questo letto) | La coasimmetria è fra le anomalie che non si replicano con i punti di taglio NYSE e i pesi per valore: −0,10% al mese (t −0,85) | https://www.nber.org/system/files/working_papers/w23394/w23394.pdf |
| **Haghani, Ragulin, Dewey**, «Night Moves» (copia di Elm Wealth) | Il guadagno dei titoli che salgono di notte, con 1 punto base a operazione, negli ultimi otto anni non avrebbe guadagnato | https://elmwealth.com/?p=5383 |
| **Quantpedia**, note sulle prove dopo la pubblicazione (riassunti di terzi) | Rimbalzo intorno ai conti (So e Wang; Milian): «OOS back-test shows slightly negative performance»; FSCORE con il rimbalzo: negativo; petrolio che prevede la borsa: con dati fino al 2015 non prevede più le borse del G7 | https://quantpedia.com |

**Cosa ne segue per noi.** È lo stesso quadro della ricerca su GitHub (`IDEE_DA_GITHUB.md`, sezione 1): gli effetti pubblicati
sono veri sul passato degli studi, ma dopo la pubblicazione ne resta circa metà, sulle aziende grandi meno ancora, e dopo i costi
l'anomalia media vale pochi punti base al mese.

---

## 2. I numeri di tutti i segnali pubblicati

**Dati.** Open Source Asset Pricing di Chen e Zimmermann, versione di ottobre 2026, scaricata con curl da
https://huggingface.co/datasets/OpenSourceAP/CrossSection (ramo `Data-Release-2026.10`, pagina del progetto
https://www.openassetpricing.com/data/). Contiene i rendimenti mensili dei portafogli comprati e venduti fatti come negli studi,
fino a dicembre 2025. **I mesi dal 2025 sono stati tolti appena letti: nessun conto li usa.** I segnali dalle opzioni dei
singoli titoli finiscono a gennaio 2023. SSRN non è stato toccato.

**Controllo.** Per i periodi «nel campione» e «dopo il campione, prima della pubblicazione», medie, t e mesi coincidono con il
riepilogo della raccolta (`PredictorSummary.xlsx`): differenza massima 0,005 nella media. **I numeri sono calcolati da noi sui
loro rendimenti**, non presi da riassunti di terzi.

**Quanti segnali.** 212 predittori (165 «chiari» e 47 «probabili») più 114 placebo usati come controllo. Se ne possono ordinare
207: gli altri 5 hanno dati finiti prima del 2015 (Activism1, Governance, PatentsRD, Activism2, ProbInformedTrading).

**Quanti tengono con t ≥ 2 nel 2015-2024 dopo la pubblicazione:**

- **28 su 207**, di cui 4 con t ≥ 3.
- Fra i placebo, 8 su 114 (7%): a quel ritmo ne aspetteremmo circa 14 dei 28 per caso. **Metà può essere fortuna.**
- Solo aziende sopra il 20° percentile NYSE: 14. Pesi per valore: 15.
- **t ≥ 2 in tutte e tre le versioni: 5** (SmileSlope, ShareIss5Y, GP, Coskewness, Mom12mOffSeason).

**Quanti tengono davvero, per noi: nessuno nuovo.** Dei 5 che reggono in tutte e tre le versioni: SmileSlope chiede le opzioni
dei singoli titoli (non le abbiamo e il demo non le fa); ShareIss5Y è parente della prova 39 (emissione netta, bocciata); GP è la
prova 31 (bocciata, ma da capire: sezione 3); Coskewness è stata smontata dallo scettico (sezione 4); Mom12mOffSeason è la
famiglia del momento (prove 13 e 33, bocciate).

**I primi 15.** Rendimento % al mese nel 2015-2024 dopo la pubblicazione, fra parentesi il t; poi il t con le sole aziende grandi
e il t con i pesi per valore (calcolo nostro, fonte sopra):

| # | Segnale (studio) | % mese (t) | Grandi / Pesi valore | Note |
|---|---|---|---|---|
| 1 | SmileSlope (Yan 2011) | 0,88 (4,2) | 3,2 / 3,9 | opzioni per titolo: non le abbiamo |
| 2 | EarningsStreak (Loh e Warachka 2012) | 0,66 (3,6) | 1,8 / 1,1 | servono le stime degli analisti (IBES): non le abbiamo |
| 3 | dCPVolSpread (An e altri 2014) | 0,69 (3,5) | 2,0 / 2,1 | opzioni per titolo |
| 4 | XFIN, finanziamento esterno (Bradshaw e altri 2006) | 1,67 (3,1) | 1,5 / 1,2 | bilanci SEC; 2020: −35,5 |
| 5 | OScore, rischio di fallimento (Dichev 1998) | 1,89 (3,0) | 0,7 / 0,8 | gamba corta di 44 titoli |
| 6 | ShareIss5Y (Daniel e Titman 2006) | 1,19 (2,9) | 2,0 / 3,3 | parente della prova 39 |
| 7 | OrderBacklogChg, portafoglio ordini (Baik e Ahn 2007) | 1,01 (2,9) | 1,0 / 1,3 | 42 titoli per gamba |
| 8 | RIO_Volatility (Nagel 2005) | 1,08 (2,9) | 2,9 / −1,6 | servono i 13F |
| 9 | VolumeTrend (Haugen e Baker 1996) | 0,48 (2,8) | 2,2 / 1,3 | |
| 10 | EarningsConsistency (Alwathainani 2009) | 0,59 (2,8) | 2,1 / 1,3 | |
| 11 | MomVol (Lee e Swaminathan 2000) | 2,43 (2,7) | 2,0 / 1,9 | gamba di 16 titoli |
| 12 | GP, redditività lorda (Novy-Marx 2013) | 1,10 (2,7) | 3,5 / 2,7 | prova 31 |
| 13 | ShareIss1Y (Pontiff e Woodgate 2008) | 1,25 (2,6) | 1,8 / 1,5 | prova 39 |
| 14 | roaq (Balakrishnan e altri 2010) | 1,54 (2,6) | 0,9 / 1,4 | |
| 15 | ShortInterest (Dechow e altri 2001) | 0,97 (2,5) | 0,7 / 0,6 | prove 24, 32, 60 |

Fuori dai 15 ma solidi sulle aziende liquide e fattibili con i nostri dati: Coskewness (n. 22: t 2,2 / 2,4 / 2,2, solo prezzi),
Mom12mOffSeason (n. 23: 2,2 / 2,3 / 2,1, solo prezzi), Mom6m (1,8 / 2,2 / 2,9), Tax (1,9 / 2,4 / 3,8).

**Già nel registro** (grep in `stock/REGISTRO.md`): fra i primi 30, GP (prova 31), ShareIss1Y (prova 39), ShareIss5Y (simile alla
39), ShortInterest (prove 24, 32, 60), DivSeason (n. 29, prova 55), tutte bocciate. Più in basso: Mom12m (prova 13),
AnnouncementReturn (prove 10 e 34), i giudizi degli analisti (prova 53), MaxRet (prova 70, t 0,6), MomSeasonShort (prova 38,
t 0,4), la bassa volatilità (prova 12), TrendFactor (prova 61), CustomerMomentum (prova 56), STreversal (prove 3, 11, 57).
Nuove per noi e fattibili: Coskewness, Mom12mOffSeason, XFIN, VolumeTrend, EarningsConsistency, roaq, NetEquityFinance, cfp (il
filtro ha messo XFIN e NetEquityFinance con la prova 39, ha scartato le altre e ha scelto solo Coskewness: sezione 5).

**Avvertenze:**

- I portafogli della raccolta comprendono tutte le azioni, anche minuscole, quasi sempre a pesi uguali (184 su 212). Sono
  comprati e venduti **senza costi**: niente commissioni, scarto né prestito dei titoli.
- La raccolta non dice quanto gira il portafoglio. Il «giro mensile» e il «costo di pareggio» nei file sono una **stima nostra
  approssimata** dai valori dei segnali, senza i filtri degli studi.
- Il t è quello semplice, senza correzioni.
- **Il 2015-2024 è dentro il nostro periodo di decisione**: le prove che nascono da questa lista sono scelte su quegli anni, e
  se ne deve tenere conto nell'asticella.

---

## 3. Le idee che restano dopo gli scettici

**Nessuna.** Le 8 idee scelte dal filtro sono state tutte smontate (sezione 4, numeri controllati nell'allegato). Nessuna prova
viene proposta adesso. Restano solo **piste**, cioè cose da capire o da controllare prima di poter scrivere una regola. Le
ordino da quella che vale di più:

**Pista 1. Capire la redditività lorda (prova 31 contro la raccolta).** Nella raccolta, solo aziende sopra il 20° percentile NYSE,
pesi per valore, da luglio 2016 a dicembre 2024 il comprato meno venduto rende **1,16% al mese (t 3,3**, circa 460 titoli per
gamba; calcolo nostro, file `numeri_segnali.md`). La nostra prova 31 (S&P 500, al massimo 50 per lato, pesi uguali, ogni giugno)
ha trovato +2,9% l'anno (t 1,06; `REGISTRO.md` riga 41). La differenza può venire dall'universo (le aziende medie), dai 50 per
lato o dai pesi; ipotesi non misurata: con i pesi per valore il lato comprato è fatto da pochi grandissimi titoli tecnologici.
Costa poco capirlo con i dati che abbiamo. Attenzione: un riesame conta come prova nuova nella famiglia «conti delle aziende»
(I66 ha già prenotato il periodo chiuso di questa famiglia, riga 164).

**Pista 2. La stagionalità delle vendite** (Grullon, Kaba e Núñez-Torres, Journal of Financial Economics 138, 2020,
https://econpapers.repec.org/RePEc:eee:jfinec:v:138:y:2020:i:2:p:572-591). Trovata dallo scettico della stagionalità degli
utili come parente con una prova più recente. **Numeri solo da un riassunto di terzi (CXO Advisory), non controllati alla
fonte**: 0,70% al mese lordo nel 1970-2016, 1,19% nel 2007-2016, più forte nelle grandi, portafoglio che cambia del 100% ogni
trimestre. Prima va letta alla fonte; poi, se regge, regole scritte prima come idea nuova. È nella famiglia «calendario
dell'azienda» (prove 30, 38 e 55 bocciate).

**Pista 3. La coasimmetria, solo in avanti.** L'unica misura onesta secondo lo scettico: regola congelata dal gennaio 2027,
membri dell'S&P 500, finestra di 60 mesi dei prezzi di Alpaca (piena dal 2021), terzili come la raccolta, pesi uguali e per
capitalizzazione affiancati, costi di `METODO.md` sezione 5 e prestito allo 0,3% l'anno. La ucciderebbero: media negativa dopo
24 mesi; correlazione sopra 0,5 con un comprato meno venduto «value» (utili/prezzo) degli stessi titoli; un risultato che vive di
1-2 mesi. Da decidere dalla sessione principale; nel registro va comunque scritta come «scartata, con il motivo».

**Pista 4. Il momento nei giorni prima della fine del mese, solo i perdenti.** Si riapre solo se arriva il pacchetto degli autori
(annunciato), una replica fuori dal loro campione, o se la si vuole provare come pezzo della miscela. In quel caso una variante
sola: decile più basso del momento 12-2 nell'S&P 500 venduto allo scoperto contro lo SPY, da τ−10 a τ−4 (regola completa
nell'allegato).

**Pista 5. I mesi «con notizie» sui settori.** Lo stesso schema di Guo e Wachter sui settori al netto del mercato (tabella 9 di
NBER w35753) ha più scommesse al mese della versione sullo SPY; la famiglia dei settori ha già la prova 33 bocciata. Va valutata
a parte, come idea nuova.

**Pista 6. Contare i riacquisti annunciati prima dei conti.** Solo se l'archivio delle notizie di Alpaca viene scaricato per
un'altra prova: si contano i casi nell'S&P 500 2016-2024 senza guardare i rendimenti; si riapre solo con almeno 300 casi.

**Cosa abbiamo capito.** Gli studi con uno Sharpe lordo intorno a 0,4-0,7 non possono passare il nostro esame su 9 anni nemmeno
con l'effetto intero (t atteso 1-2 contro il 3 richiesto). Le idee che hanno una possibilità sono quelle con molte scommesse
indipendenti e costi bassi, o con uno Sharpe lordo sopra 1 nello studio, e con un campione degli autori che finisce prima del
2016. Questo vale come filtro per le prossime ricerche.

**Da scrivere nel registro** (sezione 2, lo fa la sessione principale): le 8 idee della sezione 4 come «scartate prima del
calcolo, con il motivo».

---

## 4. Le idee che gli scettici hanno smontato

Una riga ciascuna; i numeri controllati e le regole sono nell'allegato in fondo.

| # | Idea (fonte) | Perché no | Quando si riapre |
|---|---|---|---|
| 1 | Il momento tenuto solo nei sei giorni prima della fine del mese, la «corsa ai contanti» (Nathan, Suominen e Tasa 2026) | Prima del 2002 la concentrazione nella finestra non è significativa (t 0,84); dopo, il campione degli autori contiene il nostro 2016-2024 e il periodo chiuso; vive solo con i pesi per capitalizzazione; t atteso con i costi circa 1,15 (stima) | Pacchetto degli autori o replica fuori campione; o come pezzo della miscela, solo i perdenti |
| 2 | La stagionalità degli utili (Chang, Hartzmark, Solomon e Soltes, RFS 2017) | Sharpe lordo circa 0,49: t atteso circa 1,2 su 72 mesi attivi; costi di 30-36 pb per mese attivo contro 17-27 di guadagno atteso, come la prova 55; il lato comprato è in gran parte il premio del comunicato, già bocciato (prova 30) | Replica indipendente sulle grandi dopo il 2014 |
| 3 | La coasimmetria con il mercato (Harvey e Siddique 2000) | Dopo il campione, 1994-2014, zero (0,03% al mese, t 0,18); torna solo nel 2015-2024, proprio gli anni che l'hanno fatta scegliere fra 207; si comporta come una scommessa sul «value» | Solo in avanti, dal gennaio 2027 |
| 4 | Vendere la paura con due segnali e la taglia legata al VIX (Zarattini, Mele e Aziz 2025) | La taglia piccola non cambia né lo Sharpe né la correlazione, che avevano bocciato la prova 52; nel 2016-2024 aggiunge solo nel 2020-2021; il segnale delle 15:45 chiede dati al minuto non gratuiti | Dati gratuiti al minuto di VIX e VIX3M; oppure dopo l'esame della I53 |
| 5 | Mesi «con notizie» e mesi «ripetitivi» sullo SPY (Guo 2025; Guo e Wachter, NBER w35753) | Effetto vero, ma su 9 anni il t arriva a 1,3 solo nel 16% delle finestre storiche (calcolo con i dati di French fino al 2015); 2016-2024 dentro il campione dello studio; settima prova dello «SPY a tempo» | Versione sui settori come idea nuova (pista 5) |
| 6 | Le anomalie si pagano nei giorni dei conti (Engelberg, McLean e Pontiff 2018) | Nelle grandi il guadagno per operazione stimato è 4-5 pb contro circa 20 pb di costi; lo studio stesso smentisce i segnali dei prezzi; data prevista del comunicato giusta solo nel 68% | Replica dopo il 2013 sulle grandi oltre 20 pb dopo i costi, date affidabili oltre il 90%, storico dei titoli prestabili |
| 7 | Riacquisti di azioni annunciati poco prima dei conti (Amini e Singal 2020) | Debole proprio sulle grandi e dopo il 2000; l'unica replica fuori campione sembra pari al mercato; troppo pochi casi; studi contrari (Fu e Huang 2016; Bargeron, Bonaime e Thomas 2017) | Almeno 300 casi nell'S&P 500 2016-2024, contati senza guardare i rendimenti |
| 8 | Lo slancio monetario: SPY a contanti per 15 sedute dopo una sorpresa restrittiva (Neuhierl e Weber) | La parte dopo le sorprese restrittive non è significativa già nello studio (t −0,69); uno studio pubblicato trova il contrario (Ma e Zhang 2023); t atteso circa 1 dopo il calo; famiglia della banca centrale già usata sei volte | Replica dopo il 2015 con t ≥ 2 sulla parte restrittiva; poi solo in avanti |

---

## 5. Già nel registro e scartate nel filtro

### 5a. Già nel registro (21)

| Cosa | Dove |
|---|---|
| La «corsa ai contanti» di fine mese sull'indice (Etula, Rinne, Suominen, Vaittinen, RFS 2020) | `REGISTRO.md` riga 16 (prova 6, bocciata), riga 78 (prova 66, Tesoro a fine mese), riga 189 (I91); meccanismo riusato nell'idea 1 |
| La redditività lorda (Novy-Marx 2013) | Riga 41 (prova 31, bocciata, t 1,06), riga 131 (I33), riga 164 (I66); **da capire**: pista 1 |
| Emissione netta e finanziamento esterno (ShareIss1Y, ShareIss5Y, XFIN, NetEquityFinance, CompEquIss, NetPayoutYield) | Riga 49 (prova 39, t 0,53, bocciata), riga 140 (I42), riga 164 (I66); `IDEE_DA_GITHUB.md` N5. Nella raccolta XFIN ha t 3,1 su tutte le azioni ma 1,5 sulle grandi e 1,2 a pesi per valore |
| Le vendite allo scoperto titolo per titolo (ShortInterest, IO_ShortInterest) | Righe 34 (prova 24), 72 (prova 60, bocciata per il giro), 132 (I34), 170 (I72); prova 32 bocciata; nella raccolta sulle grandi t 0,7 |
| Il mese del dividendo e la stagionalità dello stesso mese o dell'umore (Hartzmark e Solomon; Heston e Sadka; Hirshleifer, Jiang e Meng; Birru) | Riga 67 (prova 55), 167 (I69), 48 (prova 38, t −0,28), 143 (I45) |
| Il momento in giornata e i fondi a leva alla chiusura (Gao e altri; Baltussen e altri 2021; Barbon e altri; Tuzun; Risks 2024) | Righe 10 (prova 1), 55 (prova 45), 58 (prova 47), 106 (I8), 149 (I51), 150 (I52) |
| Le carte di Concretum (aperture, VWAP, zona di rumore, azioni in gioco, «fast alphas», prezzo letto a occhio, ChatGPT, GTAA) | Righe 11 (prova 2), 27 (prova 17), 45 (prova 35), 87 (prova 71), 117 (I19), 179 (I81), 212 (I114), 213 (I115); GTAA è la famiglia delle prove 5 e 26 (righe 15 e 36) |
| Gli indicatori tecnici (MACD, Fibonacci, canali, oscillatori, candele) | Riga 73 (prova 61), 82 (prova 68), 180 (I82) |
| Le coppie di azioni | Riga 169 (I71, «per ora no») |
| Le azioni lotteria, anche con la fiducia sociale per stato (Bradrania e Gao) | Riga 86 (prova 70, t −0,17), riga 211 (I113) |
| Tendenza e rotazione fra classi, paesi, stili e settori (Faber, «A Century of Profitable Industry Trends» e la sua replica, crescita contro difesa) | Righe 15 (prova 5), 36 (prova 26), 43 (prova 33, t 0,07), 133 (I35) |
| I fattori classici del catalogo (valore, dimensione, bassa beta, momento residuo, massimo di 52 settimane, formule Magic e Conservative) | Righe 22 (prova 12), 23 (prova 13), 41 (prova 31), 49 (prova 39), tutte bocciate; Chen e Velikov in `IDEE_DA_GITHUB.md` |
| Le strategie libere del catalogo Quantpedia già provate o in coda (schede 0001, 0003, 0007, 0012-0014, 0020, 0033, 0036, 0041, 0042, 0045, 0046, 0055, 0075, 0080, 0102, 0118, 0125, 0198, 0537 e articoli del blog) | Settori 33, bassa volatilità 12, rimbalzo 3/11/57, momento 13, tendenza 5/26, volatilità 44/52/59/69, deriva dopo i conti 10/34, premio del comunicato 30, cambio del mese 6, 13F I70, scoperto 24/32/60, coppie I71, banca centrale 7/54, scadenza delle opzioni 48, stagionalità 38, emissione netta 39, testi dei bilanci 41, debito a margine I94 (riga 192), correlazione attesa I95 (riga 193), salto del VIX I104 (riga 202), leva con il mercato calmo 15 e I85 (righe 25 e 183) |
| Il rimbalzo giornaliero dell'indice dovuto ai prodotti indice (Baltussen, van Bekkum, Da 2019) | Riga 73 (prova 61: RSI a 2 sedute sullo SPY, l'effetto è sparito) |
| Le previsioni del mercato con i dati macro di FRED (Goyal, Welch, Zafirov 2024) | Riga 207 (I109, scartata dal revisore) |
| L'asta di chiusura che torna indietro (Bogousslavsky e Muravyev 2023) | Riga 190 (I92, scartata dal revisore il 5 dic 2026) |
| Le azioni ad alto beta nei giorni dei dati e della Fed (Savor e Wilson 2014; Wachter e Zhu) | Riga 17 (prova 7), riga 200 (I102) |
| Entrate nell'S&P 500, ordini dei piccoli, flussi dei fondi indice e a leva, costo del prestito (Greenwood e Sammon; Boehmer e altri; Brown, Davies e Ringgenberg; Engelberg, Reed e Ringgenberg) | `IDEE_DA_GITHUB.md` righe 23, 241, 287, 293; `REGISTRO.md` righe 18 (prova 8), 203-205 (I105-I107, scartate), 208 (I110) |
| Vendere opzioni sull'indice (Wysocki 2026) | Righe 71 (prova 59), 160 (I62), 182 (I84); il demo non fa opzioni |
| La ricostituzione del Russell (Micheli e Neuman 2020) | Riga 187 (I89, scartata dal revisore il 4 dic 2026) |
| Il momento dei clienti e delle aziende legate (Pinchuk 2023; Cohen e Frazzini 2008) | Riga 68 (prova 56, t −0,22), riga 161 (I63) |

### 5b. Scartate nel filtro (35)

| Cosa | Perché no |
|---|---|
| Il giorno di paga a metà mese e le vigilie delle feste (Ma e Pratt; Hansen e Lunde) | Giorni speciali già bocciati quattro volte (prove 6, 9, 14, 40); un giorno al mese non batte lo SPY; secondo Quantpedia (terzi) la vigilia sulle grandi sparisce dalla fine degli anni '80 |
| La tendenza sui massimi storici delle azioni (Wilcox e Crittenden; Zarattini, Pagani e Wilcox) | Nelle tabelle degli autori, 2016-ottobre 2024, fa peggio del mercato già prima dei costi; con 100'000 dollari Sharpe 0,06 (tabella 2, https://concretumgroup.com/wp-content/uploads/2026/02/Does-Trend-Following-Still-Work-on-Stocks.pdf) |
| La notte dello SPY con tendenza su e VIX calmo (Vojtko e Hanicová 2021) | Tre anni soli, senza costi, terzo filtro a pagamento; i costi hanno ucciso la prova 4; se si prova la I9, il filtro va scritto prima come sua variante |
| La densità del linguaggio nei bilanci (Hanicová, Kalus e Vojtko 2021) | Dati a pagamento, nessuna replica, Sharpe 0,69 senza commissioni (scheda Quantpedia); testi già bocciati (prove 28, 29, 41) |
| Il momento del mercato nella prima metà del mese (Hong e Yu 2020) | Articolo solo su SSRN: niente regola né numeri |
| Le notti dei titoli che salgono di notte (Lou, Polk, Skouras 2019; Aboody e altri 2018) | La replica indipendente («Night Moves») dice che con 1 pb a operazione non avrebbe guadagnato negli ultimi otto anni; famiglia della prova 4 |
| Il momento fatto con i soli rendimenti di giorno (Barardehi, Bogousslavsky, Muravyev) | Fra le grandi rende meno del momento normale (slide 7: 1,06% contro 1,52% al mese), già bocciato (prova 13) |
| Il tiro alla fune fra notte e giorno (Akbas, Boehmer, Jiang, Koch, JFE 2022) | Nelle grandi +0,43% al mese lordo (riassunto CXO, terzi); con il ricambio mensile resta poco (la prova 60 è morta con +0,52%); repliche estere negative |
| L'inversione di fine giornata fra le azioni dell'S&P 500 (Baltussen, Da e Soebhag; replica arXiv 2611.09286) | La replica trova zero nel 2020-2022 (t −0,05) e niente di significativo nel 2024; 2,5-3,5 pb lordi al giorno contro 7,6 pb di scarto mediano (prova 36) |
| Il modello a salti per uscire dallo SPY (Shu, Yu e Mulvey, arXiv 2402.05272) | Sesta prova dello «SPY dentro o fuori»; 6-10 cambi nel 2016-2024; lo Sharpe migliore viene dalla volatilità più bassa, non dal rendimento |
| La quota del volume fuori borsa (Zhang, arXiv 2611.06607) | L'unico numero è su anni con il periodo chiuso; lo studio a sé non è uscito |
| I concorrenti nascosti nei 10-K (Hoberg e Phillips, JFQA 2018) | Rete da rifare dai testi; la prova 56 non ha trovato niente fra le grandi; nessuna prova dopo il 2012 |
| I dirigenti a orizzonte corto (Akbas, Jiang, Koch, JF 2020) e gli acquisti dei dirigenti nelle micro-aziende (Zhao, arXiv 2602.06198) | Famiglia bocciata quattro volte (prove 18, 19, 27, 36); nelle micro-aziende senza il primo giorno l'alfa non è significativo (t 1,78, l'autore stesso) |
| L'efficienza delle vendite allo scoperto e lo scoperto aggregato (Chen, Da, Huang 2022; Rapach e altri 2016) | Dati FINRA solo dal 2018: prova senza potenza; Goyal, Welch e Zafirov lo trovano debole (t −1,28) |
| Il tono dei bilanci di tutte le aziende per il mercato (Jiang, Lee, Martin, Zhou, JFE 2019) | Famiglia «SPY al 98% o al 49%»; campione corto (2003-2014); assente fra i predittori che reggono di Goyal e altri |
| Il giorno distrugge la notte (Lou, Polk, Skouras 2022) | 36 trimestri nel 2016-2024: prova senza potenza |
| Il rimbalzo intorno ai conti (So e Wang, JFE 2014; Milian) | Quantpedia: prova fuori campione leggermente negativa; rimbalzo bocciato tre volte (prove 3, 11, 57) |
| Il punteggio FSCORE con il rimbalzo del mese (Zhu, Sun e Chen) | Negativo dopo la pubblicazione (Quantpedia); costi stimati dallo studio 1,16% al mese su 1,82% lordo |
| Vendere allo scoperto TQQQ e SQQQ insieme | Niente storico del costo del prestito; dipende dall'ora dell'ordine; dati nel periodo chiuso |
| I tassi di prestito sintetici della CBOE (Padyšák 2021) | Dato a pagamento; l'effetto si rovescia in due giorni (abstract) |
| Le ultime dell'S&P 500 contro le prime fuori («When Big Gets Small», Quantpedia) | Negativa già nello studio (Sharpe 0,3-0,4 in tutte le varianti) |
| Il petrolio prevede la borsa (Driesprong, Jacobsen e Maat 2008) | Morto dopo la pubblicazione (Jiang, Skoulakis e Xue, citati da Quantpedia) |
| I calendari rari (elezioni, chiusure del governo, feste, gennaio, «vendi a maggio») e le finestre dei riacquisti | 2-9 casi per idea nel 2016-2024; per le finestre dei riacquisti Alpha Architect 2019 non trova differenze |
| Le idee in giornata dei blog (pranzo, flusso del mattino, tendenza su 1 minuto, stress di più mercati) | Dati a pagamento, periodi con il periodo chiuso, nessun costo; famiglia in giornata bocciata (prove 1, 2, 17, 22, 47, 68, 71) |
| Idee con dati o mercati che non abbiamo (fondi comuni, ESG, calcio, dispersione con opzioni, put dell'ISE, premio della Fed dalle opzioni, registri EDGAR, social, ribilanciamenti futuri degli ETF, valute, future) | Mancano i dati gratuiti o il mercato non si tratta sul demo |
| La forza della barra (IBS) sui fondi dei paesi esteri (Pandey e Joshi, arXiv 2306.12434) | Lavoro di studenti senza costi; da apertura ad apertura Sharpe da −0,27 a 0,36 (tabella 5); la prova 65 sugli stessi fondi è morta per i costi |
| I segnali Alpha191 e il ritorno alla media «online» (PAMR, OLMAR) | Nessuna strategia con costi; le strategie online non funzionano sui dati recenti |
| Il fattore «Sharpe 13 fuori campione» (Singha, arXiv 2511.12490) | Numeri impossibili per grandi azioni: quasi certamente usa informazioni future |
| Lo squilibrio degli ordini dei piccoli (Boehmer e altri 2021, replica di Ardia e altri) | La replica dice che nel 2016-2021 non prevede più le grandi; servono gli scambi uno per uno |
| Le notizie della notte (Glasserman e altri 2025) | Modello con molte scelte libere adattato ai rendimenti; due scambi al giorno per titolo |
| Il momento dei fattori e l'allocazione con i regimi (Falck, Rej e Thesmar; Shu e Mulvey) | I fattori puri non si negoziano; famiglia del momento bocciata |
| Il beta di notte e di giorno, la stagionalità della mezz'ora, le anomalie alla chiusura (Hendershott, Livdan, Rösch; Heston, Korajczyk, Sadka; Bogousslavsky) | Due giri al giorno o pochi pb a mezz'ora; secondo gli autori la mezz'ora serve a scegliere quando eseguire, non a guadagnare |
| Il modello della bussola dell'inflazione (CSS Analytics 2026) | Risultati che comprendono il periodo chiuso; rotazione dei settori, famiglia della prova 33 |
| Altri segnali della raccolta: Mom12mOffSeason, Mom6m, VolumeTrend, EarningsConsistency, roaq, cfp, OScore, MomVol, OrderBacklogChg | roaq, cfp e OScore sulle grandi o a pesi per valore hanno t 0,6-1,4; VolumeTrend ed EarningsConsistency 1,3 a pesi per valore e senza un perché; i due momenti sono la famiglia delle prove 13 e 33; gambe di 16 e 42 titoli; tutti scelti guardando il 2015-2024 fra 207 |
| Segnali della raccolta con dati non nostri: SmileSlope, dCPVolSpread, dVolCall, EarningsStreak, RIO_Volatility, IO_ShortInterest | Opzioni dei singoli titoli e stime degli analisti non gratuite (e il demo non fa opzioni); 13F con 3-4 titoli per gamba |

---

## 6. Le fonti bloccate o non lette

**SSRN (papers.ssrn.com): mai aperto, per regola.** Rifiuta gli accessi automatici e il blocco non è stato aggirato; evitate anche
le copie su Scribd. Dove c'era, è stata letta la copia degli autori. Restano senza testo intero:

- Nathan, Suominen e Tasa, SSRN 6426026 (letta solo l'appendice degli autori; il pacchetto per rifare il lavoro è «coming soon»);
- Hong e Yu, SSRN 3685595; Ma e Pratt, SSRN 3257064; Amini e Singal, SSRN 2589966 (anche su Springer, a pagamento);
- So e Wang, SSRN 2275982; Zhu, Sun e Chen, SSRN 3097420; Hanicová, Kalus e Vojtko, SSRN 3921091; Padyšák, SSRN 3976307;
  Schwartz e Hanauer, SSRN 5043197;
- Baltussen, Da e Soebhag, «End-of-day reversal» (aprile 2025): numeri presi dal riassunto di arXiv 2611.09286 (terzi);
- Zarattini e Antonacci, «A Century of Profitable Industry Trends»: numeri dal riassunto della replica arXiv 2412.14361 (terzi);
- Neuhierl e Weber, versioni rivedute fino a maggio 2024;
- Guo 2025: che sia su SSRN dal 2019 viene da un riassunto della ricerca web, non verificato.

**A pagamento o riservati:**

- Quantpedia: le oltre 1000 strategie a pagamento e lo Screener completo; le sezioni «Out-of-sample strategy implementation in
  QuantConnect» sono vuote per chi non è abbonato.
- Riviste: ScienceDirect, Wiley, OUP, Cambridge, Springer (usati solo gli abstract); joim.com chiede l'accesso. Non letti i testi
  pubblicati di Chang e altri (RFS 2017), Engelberg e altri (JF 2018), McLean e Pontiff (JF 2016: il 26% e il 58% vengono dal
  riassunto).
- Concretum Group: l'algoritmo «Turnover Control» non è pubblicato (gli autori chiedono di scrivere per averlo).

**Pagine che hanno risposto con un errore:**

- alphaarchitect.com: 403 su tutte le pagine provate (categoria «Overnight Returns Research», articolo su Barardehi e altri,
  https://alphaarchitect.com/manager-sentiment-and-stock-returns/, riassunto di Nathan e altri). Non aperti nemmeno «Payday
  anomaly revisited» e la serie Quantopian-Quantpedia sui riacquisti: numeri solo dai riassunti della ricerca (terzi).
- advisorperspectives.com: 403 («Night Moves»); letta al suo posto la copia di Elm Wealth.
- www.quantstart.com: il nome non si risolve, il dominio non è fra quelli permessi dalla rete della sessione.
- ink.library.smu.edu.sg (copia aperta di Akbas e altri, https://ink.library.smu.edu.sg/lkcsb_research/7712): pagina vuota.
- academicnewsletter.sufe.edu.cn: 502.
- studylib.net (SSRN 2730304, «Overnight-intraday reversal everywhere»): 429.
- https://test2.ivey.uwo.ca/media/3777567/mclean.pdf: 403.
- https://www.lawfin.uni-frankfurt.de/fileadmin/user_upload/ANeuhierl_paper_09252020.pdf: 404.
- https://dspace.mit.edu/bitstreams/fa6d73af-33d7-4ff0-9250-bd9fa532081d/download: restituisce una pagina invece del PDF di So e
  Wang.
- core.ac.uk (PDF di Fu e Huang): 403; letto solo l'abstract su EconPapers.
- La pagina di Harvey con il PDF di Harvey e Siddique: 404; il 3,60% l'anno dello studio viene dalla nota della raccolta (terzi).
- Gli indirizzi EconPapers dati dal filtro per «Dash for Cash» e per Chang e altri: 404; quelli giusti finiscono con un punto
  (letti su IDEAS).
- Rinvii, letti lo stesso dal sito giusto: https://rady.ucsd.edu/faculty/directory/engelberg/pub/portfolios/ANOMALIES_NEWS.pdf
  (letto dal sito dell'autore), https://ivo-welch.info/home/card-eqpredict.html (letto su ivo-welch.org).

**Altro non trovato o non verificato:**

- Lo studio separato sulla quota di volume fuori borsa annunciato in arXiv 2611.06607: non trovato su arXiv.
- La rivista del lavoro di Shu, Yu e Mulvey (arXiv 2402.05272): non verificata.
- Ma e Zhang, «Post-FOMC Drift» (QJF 2023): letta solo la pagina di presentazione, riassunta dallo strumento.
- La replica di «The Volatility Edge» su QuantConnect: letta tramite un riassunto automatico; il suo periodo comprende il
  periodo chiuso, i numeri esistono e non sono usati.
- arXiv: nessun blocco, tutte le richieste hanno risposto 200.

---

## Allegato: i numeri controllati dagli scettici

Ogni scettico è tornato alla fonte il 7 dicembre 2026. Le «stime» sono conti approssimati degli scettici, non misure.

**1. Il momento prima della fine del mese** (Nathan, Suominen e Tasa 2026; appendice
https://danielrnathan.com/assets/pdf/The_Intramonth_Momentum_Cycle_Appendix.pdf; meccanismo: Etula e altri, RFS 2020,
https://ideas.repec.org/a/oup/rfinst/v33y2020i1p75-111..html).

- Regola proposta: momento 12-2 fra i membri dell'S&P 500, decile alto comprato e basso venduto, pesi per capitalizzazione,
  dentro dalla chiusura di τ−10 a quella di τ−4 (τ = ultimo giorno di borsa del mese).
- Tabella IA.4, 1980-2001, punti base al giorno, pesi per capitalizzazione: vincenti meno perdenti 10,24 (t 3,29) nella finestra,
  7,01 (t 2,93) nel resto, differenza 3,23 (t 0,84). A pesi uguali la finestra dà −6,01 (t −2,76). Perdenti contro il mercato:
  −9,65 (t −4,14) nella finestra.
- Tabella IA.26, parte D, 1980-2001: nella finestra il 37% del guadagno del mese, nel 29% dei giorni. Tabella IA.18: il
  passaggio al regolamento a due giorni del 2017 non sposta la finestra in modo distinguibile dal caso (p 0,60).
- La quota del guadagno nei sei giorni citata da Quantpedia (riassunto di terzi) è calcolata sul 1980-2025: esiste, non usata. Le tabelle IA.1,
  IA.19 e la versione sui settori comprendono il periodo chiuso: esistono, non usate.
- Stima: Sharpe lordo 0,70, t atteso su 108 mesi 2,1 lordo, 1,15 con i costi (circa 28 pb al mese); variante dei soli perdenti
  contro lo SPY t netto circa 1,8, 0,96 con i costi doppi.
- Se si riapre, una sola variante: decile più basso venduto allo scoperto (pesi per capitalizzazione) contro lo SPY per lo stesso
  valore, da τ−10 a τ−4; costi delle prove 11-12, prestito 0,3% l'anno, costi doppi; esame della miscela. La ucciderebbe anche
  una finestra non peggiore per i perdenti rispetto ai giorni 5-8 del mese.

**2. La stagionalità degli utili** (Chang, Hartzmark, Solomon e Soltes; PDF NBER 2014
https://img.nber.org/conferences/2014/BEf14/Chang_Hartzmark_Solomon_Soltes.pdf; pubblicazione
https://ideas.repec.org/a/oup/rfinst/v30y2017i1p281-323..html).

- Tabella II, settembre 1972 - ottobre 2013: comprato meno venduto 34,7 pb al mese (t 3,13) a pesi uguali, 55,1 (t 3,14) per
  capitalizzazione. Il quinto basso ha anche lui un alfa di 30,6 e 35,8 pb (è il premio del comunicato).
- Tabella VIII: fra le aziende con utili recenti più alti l'effetto è 28 e 3 pb; tabella IX, dopo un record: −2 e +2.
- Il 65 e 76 pb del riassunto del CFA Institute sono il sottogruppo con utili recenti in calo: nessuna contraddizione.
- Comunicati per mese nel nostro file `prove/dati/P030_comunicati.csv.gz` (2016-2024): marzo 48, giugno 34, settembre 29,
  dicembre 34, contro 234-372 negli altri mesi.
- Il segnale non è nella raccolta Open Source Asset Pricing (`SignalDoc`).
- Stime: Sharpe lordo 0,49; t atteso circa 1,2 su 72 mesi attivi, circa 0,8 con il calo dopo la pubblicazione; costi 30-36 pb
  per mese attivo.

**3. La coasimmetria** (Harvey e Siddique 2000; calcolo nostro sulla raccolta Open Source Asset Pricing, fonte in sezione 2).

- Confermati i numeri del filtro: 1964-1993 0,269% al mese (t 2,19); 1994-2000 −0,095 (t −0,32); 2015-2024 0,542 (t 2,25),
  solo grandi 0,472 (t 2,41).
- Nuovi: 1994-2014 0,03 (t 0,18, 252 mesi); 2016-2020 0,26 (t 0,88); 2016-2024 0,575 (t 2,18), senza i 5 mesi migliori 0,24
  (t 1,05); il 75% della somma del 2016-2024 viene dal 2021-2024.
- Alfa contro cinque fattori più il momento (fattori di Ken French): 1964-1993 0,04 (t 0,32). Nel 2016-2024 correlazione con
  utili/prezzo 0,45, carico sul «value» +0,34 (t 2,5).
- Hou, Xue e Zhang (NBER w23394, tabella 3, pannello F): −0,10 (t −0,85), versione con i rendimenti giornalieri.
- Sharpe deflazionato con 207 segnali: probabilità che non sia fortuna 0,14 o 0,30 (soglia 0,80).
- La finestra di 60 mesi chiede prezzi del 2011-2015 anche dei titoli spariti, che Yahoo non ha.

**4. Vendere la paura con due segnali** (Zarattini, Mele e Aziz 2025; PDF
https://concretumgroup.com/wp-content/uploads/2026/02/The-Volatility-Edge.pdf).

- Tabella 4, rendimenti annui al netto di 5 pb, 2016-2024: 12,1; 15,2; −7,0; 3,5; 42,3; 26,1; 1,8; 22,9; 1,4. Taglie fisse:
  13,8; 24,2; −8,1; 3,9; 17,2; 16,2; −1,5; 21,9; −1,5. La riga del 2025 esiste, non usata.
- Calcolo dello scettico con DTB3 di FRED: Sharpe oltre il tasso 0,69 contro 0,82 dell'S&P 500 della stessa tabella; circa 0,83
  se i contanti rendono il tasso (un pareggio). Senza il 2020 media 9,5%. Correlazione annua con l'S&P 500 0,44.
- Metodo: segnale alle 15:45 con VIX e VIX3M al minuto (IQFeed), esecuzione all'asta di chiusura dello stesso giorno, strumenti
  costruiti sugli indici Bloomberg. Noi abbiamo gratis solo le chiusure della CBOE: si decide un giorno dopo, come la prova 52.
- La tabella 3 e la correlazione dichiarata del 15% sono su un campione che comprende il periodo chiuso: esistono, non usate.
- Commissione di SVXY (1,15% con leva −0,5): circa 2,3% l'anno per unità di esposizione corta contro lo 0,8% dello studio.

**5. Mesi «con notizie» sullo SPY** (Guo e Wachter, NBER w35753,
https://www.nber.org/system/files/working_papers/w35753/w35753.pdf; Guo, RFS 38(6) 2025,
https://ideas.repec.org/a/oup/rfinst/v38y2025i6p1730-1782..html).

- Tabella 2: differenza fra i due effetti −0,548 (t −4,29); rimbalzo −0,277 (t −3,04); continuazione 0,271 (t 3,03). 1926-1973
  −0,686 (t −3,68); 1974-2024 −0,341 (t −3,17).
- «Sharpe intorno a 0,4»: nel campione, 1926-2024, con la posizione proporzionale al segnale (p. 9).
- R² fuori campione 2,75% (tabella 4); la mediana 0,26% è dei 19 predittori con R² positivo fra i 46 di Goyal e altri.
- Calcolo dello scettico con i dati di French fino al dicembre 2015: Sharpe della regola con il segno 0,18 (1947-2015), 0,36
  (1994-2015, t 1,70), 0,45 (2000-2015); sulle finestre di 9 anni del 1947-2015 il t arriva a 1,3 solo nel 16% dei casi
  (mediana 0,61). La versione di Quantpedia arriva a ottobre 2026: esiste, non usata.

**6. Le anomalie nei giorni dei conti** (Engelberg, McLean e Pontiff; PDF https://joeyengelberg.com/papers/anomalies_news.pdf).

- Tabella 3: con Net 10, +3,84 pb al giorno fuori dai conti e +21,64 in più nel giorno del comunicato; con la finestra di 3
  giorni l'interazione scende a 1,115.
- Tabella 5: per le anomalie dei prezzi il lato venduto sale nel giorno dei conti (+0,052, t 2,59); per quelle dei bilanci il lato
  comprato non è distinguibile dal caso (t 1,36).
- Tabella 9: grandi 0,715 contro piccole 3,067, dove «grandi» vuol dire sopra la mediana di tutta la borsa (molto sotto l'S&P
  500). La colonna «solo anomalie dopo il loro campione» è uguale alla tabella 3 fino alla terza cifra: non è una prova
  indipendente credibile.
- Stime: 4-5 pb per operazione nelle grandi contro circa 20 pb di costi nell'S&P 500 e circa 50 nelle piccole.

**7. I riacquisti prima dei conti** (Amini e Singal 2020; abstract
https://ideas.repec.org/a/spr/jecfin/v44y2020i3d10.1007_s12197-019-09499-z.html).

- Abstract: 5,1% di rendimento anomalo in più dopo un riacquisto che dopo un'emissione (finestra −1/+30), 2,2% senza
  aggiustamento. Quantpedia (terzi): 5,78% a evento, 1987-2013, finestra −10/+15, senza le piccole; il «25,2% l'anno» e lo Sharpe
  2,27 sono stime loro.
- CXO Advisory (terzi): 891 riacquisti prima dei conti in tutto il campione, circa 33 l'anno; più deboli nelle grandi e dopo il
  2000.
- Replica Quantopian 2011-2016 (https://quantopian-archive.netlify.app/forum/threads/quantpedia-trading-strategy-series-are-earnings-predictable):
  +1,115%, senza dire se al netto del mercato; lo SPY da solo faceva circa altrettanto in 25 sedute (stima a memoria, non
  verificata); errore nella finestra ammesso dall'autore.
- Fu e Huang (Management Science 2016, abstract): il guadagno lungo dopo i riacquisti sparisce nel 2003-2012. Bargeron, Bonaime e
  Thomas (JFQA 2017, PDF letto): zero fra l'annuncio e la conclusione del riacquisto.
- Raccolta (calcolo nostro), segnale annuale «riacquista sì/no»: 1991-2002 +0,09% al mese (t 0,50); 2003-2014 +0,10 (t 0,71);
  2015-2024 +0,50 (t 2,11), a pesi per valore +0,18 (t 0,92).

**8. Lo slancio monetario** (Neuhierl e Weber, NBER w24748,
https://www.nber.org/system/files/working_papers/w24748/w24748.pdf; versione 2020
https://bfi.uchicago.edu/wp-content/uploads/BFI_WP_202039.pdf).

- Tabella 3: dopo le sorprese restrittive −0,76% dal giorno −15 al +15 (t −0,69), mai significativo; il 4,5% del titolo viene
  dalle sorprese espansive.
- Tabella 7: tenere tutto l'anno contro tenere più lo scoperto per 15 giorni, Sharpe 0,31 contro 0,46 (+48%, non +65%); lo 0,13
  contro 0,52 è una strategia comprata e venduta, non a contanti.
- Versione 2020, dicembre 2015 - marzo 2019: media al giorno 0,05% contro 0,06%.
- 71 comunicati della Fed nel 2016-2024 (`stock/dati/fomc.py`); stima: t atteso 1,8-1,9 con l'effetto intero, circa 1 dopo il
  calo.
