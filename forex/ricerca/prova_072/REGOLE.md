# Prova 72: nei giorni in cui le società pagano le cedole più grosse si vende la loro valuta

Area forex. Regole scritte il 2 gennaio 2027, prima di ogni rendimento.

## Perché potrebbe funzionare, e la fonte
* Jingtao Zheng, «Dividend Flows and the Foreign Exchange Rate», Università di Chicago, 2023 ([testo](https://socialsciences.uchicago.edu/sites/default/files/2023-11/JMP_Zheng_1.pdf), anche su SSRN 6415558). Dieci valute fra le più scambiate, gennaio 2001 - giugno 2023. Dopo un giorno di cedole grosse la valuta perde contro il dollaro circa **4,7 punti base in due giorni** e 6,5 in otto. Vendendola quando le cedole degli ultimi 2 giorni stanno nel primo 5% dell'anno: **3,6% l'anno** dopo 1 punto base di spesa (4,4% prima), t 2,66, più forte dopo il 2008.
* Chi paga, ed è obbligato: i fondi che seguono un indice ricevono la cedola in valuta locale il giorno del pagamento e la riportano nella loro valuta, a quella data, qualunque sia il prezzo. La data è nota con settimane di anticipo, ma chi assorbe il flusso vuole essere pagato.
* Dato mai usato nell'area: le cedole delle società.
* Parente: azioni 185 (più borsa nei giorni in cui si pagano più cedole). **Domanda diversa**: lì è il prezzo delle azioni, qui è il cambio.

## Dati
* Stacchi delle cedole e prezzi giornalieri delle società: Yahoo, `https://query1.finance.yahoo.com/v8/finance/chart/<simbolo>?period1=1388534400&period2=1735689599&interval=1d&events=div` (gratis, senza chiave; controllato il 2 gennaio 2027). **Solo fino al 31/12/2024.** Copie già scaricate: `forex/ricerca/dati/p072/tmp/div_<simbolo>.json`.
* Yahoo dà la data di stacco, non quella di pagamento: si ricava con la consuetudine del paese (sotto). Per questo restano fuori Regno Unito, Giappone, Australia, Canada, Norvegia e Stati Uniti, dove il pagamento cade settimane dopo in giorni diversi.
* Prezzi a un minuto, tassi, spese: `ricerca/dati.py`, `spese.py`.
* L'elenco delle società è quello di oggi (chi è sparito manca). Serve a misurare la taglia del flusso, non a scegliere titoli.

## Società (fisse)
* **Franco** (20): NESN.SW NOVN.SW RO.SW UBSG.SW ZURN.SW ABBN.SW CFR.SW SIKA.SW LONN.SW HOLN.SW GIVN.SW SREN.SW SLHN.SW SCMN.SW GEBN.SW PGHN.SW UHR.SW SOON.SW BAER.SW ADEN.SW. RO.SW è Roche (il simbolo ROG.SW alla fonte non risponde).
* **Corona svedese** (25): VOLV-B.ST INVE-B.ST ATCO-A.ST ASSA-B.ST ERIC-B.ST SEB-A.ST SHB-A.ST SWED-A.ST NDA-SE.ST HM-B.ST SAND.ST HEXA-B.ST EVO.ST ESSITY-B.ST TELIA.ST SKF-B.ST ABB.ST AZN.ST ALFA.ST EQT.ST BOL.ST SCA-B.ST SKA-B.ST TEL2-B.ST ELUX-B.ST.
* **Euro** (45): SAP.DE SIE.DE ALV.DE DTE.DE MBG.DE BMW.DE VOW3.DE BAS.DE BAYN.DE MUV2.DE DHL.DE IFX.DE EOAN.DE RWE.DE DBK.DE TTE.PA MC.PA SAN.PA OR.PA AIR.PA SU.PA AI.PA BNP.PA CS.PA DG.PA EL.PA RMS.PA KER.PA SGO.PA BN.PA ORA.PA ENGI.PA GLE.PA VIV.PA SAN.MC BBVA.MC IBE.MC ITX.MC TEF.MC ENEL.MI ENI.MI ISP.MI UCG.MI G.MI.

ABB.ST e AZN.ST restano dentro la Svezia come sono quotate lì.

## Segnale (per ognuna delle tre valute, da sola)
1. Per ogni stacco: resa = cedola divisa per la chiusura del giorno prima (si scartano rese non fra 0 e 25%). Taglia = mediana di chiusura per volume delle 252 sedute prima dello stacco (almeno 60).
2. Giorno di pagamento = stacco più **2** giorni da lunedì a venerdì per franco ed euro, più **4** per la corona.
3. D(t) = somma di resa per taglia pagata il giorno t (calendario da lunedì a venerdì). S(t) = D(t) + D(t−1).
4. Soglia = 95° percentile di S sugli ultimi 252 giorni, t compreso. **Segnale** se S(t) > 0 e S(t) ≥ soglia.

Lo stacco è noto almeno due giorni prima del pagamento: il segnale di t è noto all'alba di t. La storia parte dal 2014.

## Versioni (tre; la fissata è la A)
* **A (fissata)**: percentile 95; si vende la valuta contro il dollaro dalle **16:00 di Londra** di t alle 16:00 di Londra del giorno feriale dopo. Se anche il giorno dopo c'è segnale, la posizione resta aperta (un solo giro).
* **B**: come la A con il percentile 90.
* **C**: come la A, ma si chiude alle 16:00 di Londra del **quinto** giorno feriale dopo l'ultimo segnale (lo studio vede l'effetto continuare).

Posizione: 1,5 volte il conto per valuta, al massimo tre insieme (leva 4,5). Vendere le tre valute è in buona parte comprare dollaro: si scrive quanto della serie viene dal dollaro contro le altre valute (solo descrittivo).

Coppie: franco = comprare USDCHF; corona = comprare USDSEK; euro = vendere EURUSD.

## Prezzo mancante, spese
* Entrata: primo prezzo dalle 16:00 di Londra (ora legale britannica); se manca entro 5 minuti non si entra quel giorno. Uscita: primo prezzo dalle 16:00 di Londra; se manca, il primo dopo, con le notti passate contate.
* Differenza e scarto di `spese.py` (un giro per posizione, all'ora in cui si compra); interessi di ogni notte con `spese.notte`, tripla il mercoledì; commissione già dentro la differenza. Tutto il resto come `forex/README.md`.
* Spesa media di un giro alle 16:00 di Londra, marzo-maggio (contata): EURUSD 1,4 punti base, USDCHF 2,1, USDSEK 3,8.

## Letture in più (non decidono)
La stessa regola (A) su tutte le coppie delle 48 che contengono euro, franco o corona svedese (21 coppie), ognuna da sola a 1 volta il conto: si vende la valuta col segnale contro l'altra; segnale su tutte e due, fermi. Le altre 27 coppie non hanno segnale e si scrive. Una coppia passa da sola solo contando nella probabilità tutte le coppie e le versioni.

## Casi contati (2016-2024, nessun rendimento)
Giorni di segnale al percentile 95: franco 131 (61 periodi), corona 124 (50), euro 146 (57); in ogni anno almeno 10 per valuta. Al percentile 90: 244, 248, 255 giorni. Concentrati in aprile e maggio. Contati con le società e i ritardi scritti qui.

## Controlli sui dati, con la soglia (se uno fallisce ci si ferma prima dei rendimenti)
1. Almeno l'85% dei simboli di ogni valuta scaricati.
2. Giorni di segnale (percentile 95) caduti fra marzo e maggio: franco almeno 60%, corona almeno 55%, euro (aprile e maggio) almeno 50%.
3. Almeno 8 giorni di segnale (percentile 95) in ogni anno e per ogni valuta.
4. Entrate saltate per prezzo mancante: al massimo 8% in ogni anno tranne il 2023, al massimo 35% nel 2023.
5. Controllo a mano di un pagamento per paese: data di stacco, ritardo, segnale, ora di entrata.

## Conto a mente
Circa 19 periodi l'anno in tutto (A). Studio: 4,7 punti base per periodo, meno circa 2,4 di spesa, per 1,5 volte il conto: circa **+0,6% l'anno**; vendere euro, franco e corona contro dollaro nel 2016-2024 ha quasi sempre incassato interesse, circa +0,3% in più. Totale atteso circa **+1% l'anno** se lo studio ha ragione (nella B di più: circa 30 periodi).

Come può chiudere in guadagno ogni anno: solo se il flusso di aprile e maggio spinge nel verso giusto in ogni anno e in tutte e tre le valute abbastanza da coprire il rumore. Il rumore di un anno (circa 45 giorni di posizione a 1,5) è di qualche punto, più grande del guadagno atteso. **Probabilità di passare l'esame stimata: circa 2%.** Rendimento se riesce: 1-3% l'anno, poco legato al resto.

## Esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; nessun anno del 2016-2024 in perdita; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 sulla sola serie della strategia, contando solo le tre versioni (`ricerca/esame.py`). Accanto: mesi in guadagno su 100, guadagno medio per periodo prima e dopo le spese, quota di ogni valuta, i giorni 15 gennaio 2015, 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (se c'era una posizione), perdita peggiore dentro il giorno, differenza doppia.

## 2025-2026 (solo se passa)
Stesso codice e stesse società, cedole scaricate solo dopo l'apertura: guadagno netto positivo, Sharpe almeno la metà di quello 2016-2024, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Movimento medio prima delle spese sotto la spesa di un giro; guadagno tutto da una sola valuta o tutto dal dollaro; un anno in perdita.

## Aggiunta della sessione principale (2 gennaio 2027, 10:36 UTC, prima di ogni rendimento)
Il controllo 4 era fallito nel 2023 (17 entrate mancate su 34) per le ore che mancavano a HistData. Quelle ore ora sono riempite con una seconda fonte indipendente per euro e franco (`forex/ricerca/seconda_fonte.py`: stesso orologio, distanza mediana sotto 0,4 punti base); la corona svedese resta con i suoi buchi. **La soglia non cambia**: il controllo si rifà con i prezzi nuovi e, se fallisce ancora, la prova resta ferma. Segnale, entrate e uscite restano quelle scritte sopra. Le società dell'euro sono le 44 dell'elenco (il numero 45 era un errore di conto).
