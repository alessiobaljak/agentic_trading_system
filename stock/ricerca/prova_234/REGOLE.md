# Prova 234: il titolo estero in America contro il prezzo di casa sua (regole scritte il 30 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare
Molte società estere sono quotate due volte: a casa loro e a New York (certificati di deposito americani). La borsa di casa chiude prima di New York (Asia prima che apra, Europa alle 11:30).
Nel pomeriggio americano il prezzo a New York può allontanarsi dal prezzo di casa per motivi che a casa non contano: compravendite legate al mercato americano, fondi che vendono tutto insieme, umore di Wall Street.
Quando riapre la borsa di casa, lo scarto senza notizia tende a rientrare, e a New York lo si vede all'apertura dopo. Chi paga: chi compra o vende a New York senza guardare il prezzo di casa.
Perché non lo fa chiunque: servono i due listini, il cambio e gli orari; le spese mangiano gli scarti piccoli. Il rischio contrario: se lo scarto è una notizia vera uscita dopo la chiusura di casa, non rientra.

Fonti: Gagnon e Karolyi, «Multi-market trading and arbitrage», Journal of Financial Economics 97, 2010, pagine 53-80 (506 titoli: scarti medi piccoli ma variabili, più grandi dove arbitrare costa di più);
«Asynchronous ADRs: overnight vs intraday returns and trading strategies», arxiv.org/abs/1611.03110 (letto solo il riassunto della ricerca: la notte dei titoli esteri dipende dal mercato di casa);
studio del 2020 su 127 titoli, Scientific Annals of Economics and Business 67(4), repositorio-aberto.up.pt/bitstream/10216/131202/2/434412.pdf (chi sale molto di notte tende a rientrare).
Nessuna di queste prova proprio questa regola.

Parenti (solo nomi, dal controllo dei doppioni): la famiglia «notte fra azioni» (6, 13, 171, 176) e la 59 (fondi asiatici di giorno che rientrano di notte). Domanda diversa: il segnale è lo scarto
dal **prezzo di casa**, un dato mai usato, non il comportamento passato del titolo a New York.

## Dati
* Prezzo di casa: chiusura giornaliera Yahoo (`Close` non aggiustata per i dividendi). Gratuito.
* New York: barre al minuto di Alpaca non aggiustate (dal 2016) per il prezzo delle 15:45; aste di chiusura e apertura di Alpaca (vedi `stock/ricerca/scarica_aste.py`, `aste.py`); SPY allo stesso modo.
* Cambio: i fondi di valuta FXY, FXB, FXE, FXF, FXA, barre al minuto di Alpaca (ultima barra fino alle 15:45). Hong Kong: dollaro agganciato, nessun cambio. Corona danese: FXE (agganciata all'euro).
* **Disponibilità non ancora verificata**: il conteggio dei casi è stato fermato dal blocco delle prove indipendenti e non è stato rifatto per altra via. **Primo passo del ricercatore, prima di ogni rendimento**:
  contare per coppia i giorni con tutti i dati. La prova si ferma se le coppie utili (almeno 500 giorni) sono meno di 40 o se in meno di 1.500 giorni di borsa ci sono almeno 30 coppie con i dati.
* Ogni serie passa i controlli di `stock/README.md` (volume zero via, `asof` per i simboli usciti dalla borsa, rettifiche).

## Universo (elenco fisso, non si tocca dopo il calcolo; formato americano:casa)
* Giappone (FXY): TM:7203.T HMC:7267.T SONY:6758.T MUFG:8306.T SMFG:8316.T MFG:8411.T NMR:8604.T TAK:4502.T IX:8591.T
* Gran Bretagna (FXB): BP:BP.L SHEL:SHEL.L HSBC:HSBA.L BCS:BARC.L LYG:LLOY.L NWG:NWG.L VOD:VOD.L GSK:GSK.L AZN:AZN.L DEO:DGE.L UL:ULVR.L BTI:BATS.L RIO:RIO.L BHP:BHP.L NGG:NG.L PUK:PRU.L RELX:REL.L WPP:WPP.L PSO:PSON.L SNN:SN.L BT:BT-A.L IHG:IHG.L
* Area euro (FXE): ASML:ASML.AS SAP:SAP.DE SNY:SAN.PA TTE:TTE.PA ING:INGA.AS PHG:PHIA.AS SAN:SAN.MC BBVA:BBVA.MC TEF:TEF.MC E:ENI.MI STLA:STLAM.MI STM:STMPA.PA NOK:NOKIA.HE DB:DBK.DE BUD:ABI.BR ORAN:ORA.PA RACE:RACE.MI AEG:AGN.AS FMS:FME.DE CRH:CRH.L (CRH: Londra, FXB)
* Svizzera (FXF): NVS:NOVN.SW UBS:UBSG.SW ABB:ABBN.SW ALC:ALC.SW LOGI:LOGN.SW
* Danimarca (FXE): NVO:NOVO-B.CO GMAB:GMAB.CO
* Australia (FXA): WDS:WDS.AX
* Hong Kong (nessun cambio): BABA:9988.HK JD:9618.HK BIDU:9888.HK NTES:9999.HK TCOM:9961.HK BILI:9626.HK LI:2015.HK XPEV:9868.HK NIO:9866.HK YUMC:9987.HK PTR:0857.HK SNP:0386.HK CHL:0941.HK LFC:2628.HK

Limite dichiarato: l'elenco è scritto oggi e gli mancano titoli usciti dalla borsa. Per posizioni di una notte, e in verso opposto, il peso è piccolo ma non nullo.

Ogni giorno entra una coppia solo se: la borsa di casa ha scambiato quel giorno; volume mediano a New York dei 60 giorni prima almeno 5 milioni di dollari; prezzo almeno 5 $; nessuno stacco di dividendo,
scorporo o frazionamento su una delle due quotazioni quel giorno o il successivo. Servono almeno 30 coppie ammesse, se no quella notte non si fa niente.

## Segnale (noto alle 15:45 di New York del giorno t)
1. d = ln(prezzo a New York alle 15:45) − ln(chiusura di casa del giorno t) − ln(cambio alle 15:45).
2. m = ln(SPY alle 15:45 / SPY al momento della chiusura di casa). Per Asia, Australia e Hong Kong: dalla chiusura di New York del giorno prima. Per l'Europa: dall'ora vera della chiusura di casa (fusi e ora legale).
3. Sensibilità b: regressione delle variazioni giornaliere di d su m, ultimi 250 giorni fino a t−1 (almeno 120).
4. Scarto e = (d − b·m) − mediana degli stessi valori dei 60 giorni prima (fino a t−1). La mediana toglie i rapporti fra certificato e azione, penny e fuso: non servono tabelle.
5. Scarti oltre il 20% in valore assoluto: dato sospetto, fuori, e la mediana riparte.

## Entrata, uscita, quote
Ordini «all'asta di chiusura» inviati entro le 15:50 del giorno t; uscita all'asta d'apertura del giorno dopo. Comprati i 10 titoli con e più basso, venduti i 10 con e più alto, solo se |e| almeno 0,5%.
Parti uguali, **azioni intere**, conto 10.000 $; i posti vuoti restano in contanti. Allo scoperto solo i titoli facili da prendere in prestito oggi su Alpaca (lettura dell'elenco, se possibile; se no si scrive).

## Versioni (tre; fissata la V1)
* **V1 (fissata)**: SPY intero sempre tenuto, più di notte 50% del conto comprato e 50% venduto sui titoli esteri.
* V2: senza SPY, 100% comprato e 100% venduto di notte.
* V3: senza vendite allo scoperto. Di giorno SPY intero; dalla chiusura all'apertura lo SPY lascia il posto ai 10 titoli più «a buon mercato» (le notti senza candidati resta lo SPY).

## Spese (`stock/README.md`)
Commissione 0; tasse SEC e FINRA sulle vendite; aste senza scarto ma **0,0043 $ per azione per lato**; prestito 3% l'anno sui venduti; 6,75% l'anno sui comprati oltre il 100% (una notte, o più nei fine settimana);
controllo del margine dei corti; dividendi a chi spetta. Accanto, solo per informazione: V1 con scarto 0,05% per lato (se le aste non riempissero) e con entrata alle 15:58 a mercato.

## Lettura scritta prima (tutto sul 2016-2024, per la V1)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni, con discesa massima non peggiore.
2. Probabilità di battere lo SPY almeno 0,80, i due numeri di `stock/README.md` (Sharpe sopra lo SPY; serie differenza con lo sconto), con `stock/ricerca/prova_001/esame.py`: `contanti=`, `sharpe_versioni=` e `n_versioni=3` (solo queste tre).
3. Segnale rimescolato: gli scarti e scambiati a caso fra i titoli ammessi dello stesso giorno, 100 giri; il criterio passa al massimo in 5.
4. **Esame intero, obbligatorio** (`stock/ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.
Si riportano anche V2 e V3 allo stesso modo, il guadagno per area geografica, le due metà del periodo e la quota di posizioni corte non apribili.

## Periodo chiuso 2025-2026
Solo con lettura ed esame superati e PASS del revisore. Stesso codice: la V1 deve rendere più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
Scarto che è quasi tutto notizia (non rientra di notte); guadagno lordo per notte sotto le spese per azione (titoli a prezzo basso); guadagno solo nei primi anni o solo sui titoli di Hong Kong;
prezzo delle 15:45 troppo lontano dall'asta di chiusura; titoli da vendere non prestabili.

## Si consegna
`AMBIGUITA.md`, codice, `varianti.csv`, serie giornaliere delle tre versioni, `RISULTATI.md` con ogni condizione e il suo numero.

## Stima (giudizio mio, non un calcolo)
Se riesce: 5-12 punti l'anno sopra lo SPY per la V1. Probabilità di passare tutto: circa 1 su 7. Perché non di più: gli scarti medi sono piccoli e le notizie dopo la chiusura di casa li rendono in parte veri.
