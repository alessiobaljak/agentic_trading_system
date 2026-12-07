# Prova 179 — G1 e F5 corrette sulle loro perdite (strategia nuova accanto alle originali)

Regole scritte il 7 dicembre 2026 da strategy-improver, **prima di ogni calcolo**: nessun risultato di questa prova è stato calcolato. Richiesta del proprietario (7 dicembre 2026): «per G1 e F5 analizzare dall'inizio
ad oggi [...] tutti i giorni in cui abbia perso ed analizzare in dettaglio il motivo [...] e a quel punto capire come aggiustare il modello per ridurre quelle perdite (creando così una nuova strategia)».
Il numero 179 segue la 178 (ultima riga del riepilogo del registro, 7 dicembre). La misura di partenza è `research/programma7/misure_g1/PERDITE_G1_F5.md` (numeri in `perdite_numeri.json`).
La esegue strategy-researcher (prima in modalità verifica: le ambiguità si chiudono e si ricommittano prima del calcolo), il giudizio lo dà backtest-auditor.
**Non spegne e non sostituisce niente**: G1 sul demo, G1, G1 neutra, G11, F5 ed eventi nel paper e il conto vero (spento) restano come sono. Se passa, vive come strategia **nuova ACCANTO alle originali**
(nomi di lavoro «G1 corretta» e «F5 corretta»); il paper lo decide la sessione principale; togliere o sostituire una strategia lo decide solo il proprietario.

## Come non scegliere le correzioni guardando le perdite su cui si giudicano
* **Periodo di scelta: dal 4 gennaio 2021 al 31 dicembre 2023.** Le famiglie di perdita, le soglie e le correzioni qui sotto sono state ricavate **solo** da queste perdite
  (G1: 1.092 giorni, 522 in perdita; F5: 156 settimane, 62 in perdita; tabelle `perdite_famiglie_fino2023.json` e `perdite_moneta_ex_ante_2021_2023.json`).
* **Periodo di prova: dal 1° gennaio 2024 al 29 novembre 2026** (G1 1.064 giorni; F5 152 settimane, dal lunedì 1° gennaio 2024 a quello del 23 novembre 2026): mai usato per scegliere niente.
* **Onestà sui limiti** (scritto prima): (1) la misura completa delle perdite 2024-oggi esiste (le tabelle per famiglia 2024-oggi sono nel rapporto) ma è stata calcolata **dopo** aver fissato correzioni e soglie qui sotto, e le soglie non sono state
  toccate; (2) le prove 152, 155, 156, 173, 178 hanno già mostrato per intero risultati su G1 anche dopo il 2023 (non su queste correzioni); (3) le correzioni cercano di ridurre le perdite di un periodo di cui sappiamo che
  la strategia in sé ha già superato l'esame: l'esame sotto misura quindi **la differenza con l'originale**, non solo il livello.
* **Nessun vault per data** (decisione del 7 novembre): il periodo di prova non è un vault, è la parte in avanti rispetto alla scelta.

## Cosa dice la misura del 2021-2023 (numeri in `perdite_numeri.json`, `perdite_famiglie_fino2023.json`)
| famiglia di perdita (regole scritte nel codice prima dei numeri) | peso G1 | peso F5 |
|---|---|---|
| B rimbalzo del mercato (media delle 100 monete su), lato venduto più forte del comprato | 65% | 61% |
| D calo del mercato, lato comprato che cala più del venduto | 27% | 29% |
| A rialzo forte di UNA moneta venduta (da sola ≥ metà del danno del lato venduto) | 8% | 10% |
| funding che si gira / spese / altro | circa 0% | circa 0% |
Guardando la moneta venduta peggiore in sé (non esclusivo, si sovrappone a B e D): i periodi con una moneta venduta oltre **+20% in un giorno (G1)** o **+50% in una settimana (F5)** pesano il **35%** (G1) e il **43%** (F5)
delle perdite del 2021-2023, con netto medio −0,70 (G1) e −0,87 (F5) contro +0,26 e +1,54 negli altri periodi. Il netto è quasi senza legame col mercato (beta −0,06 G1, −0,04 F5): le perdite sono il **paniere venduto
(funding alto, monete affollate) che sale più del comprato nei rialzi** e il comprato che cala più del venduto nei cali. Nessun segnale noto a mezzanotte ha previsto il segno (correlazioni del netto con giorno prima,
perdita di ieri, funding di ieri, rendimento a 7 giorni della moneta o sua agitazione: per G1 tutte sotto 0,07 in valore assoluto e senza ordine nei quinti per moneta; per F5, su sole 156 settimane, fino a 0,21-0,26 con il netto e l'agitazione delle settimane prima: segnale debole, non usato).

## Già provato (non si ripete; controllato su `python3 -m research.src.registro --riepilogo` e `grep` sul registro il 7 dicembre)
* **Tetto al peso della moneta venduta**: prova 152 (`NOVANTESIMA.md`, tetto 20% del lato; V1 Sharpe 1,95 contro 1,98 di G1, probabilità sotto 0,80): no. Qui **non si ripete** (sarebbe la stessa famiglia della 61 e 152; il tetto al 20% non scatta mai nel 2021-2023: peso massimo medio 6,7%).
* **Uscita dal lato venduto dopo +20% in un giorno, per 3 o 7 giorni, a giorno chiuso**: prova 156 (`NOVANTAQUATTRESIMA.md`): no (t 0,32 e 0,60, 2 anni su 5). **Diversa** da questa: la 156 decideva a giorno chiuso e teneva la moneta fuori per giorni;
  qui l'uscita avviene **dentro il giorno o la settimana**, solo per quella moneta, e **la moneta rientra alla decisione dopo** con i pesi normali. Lo dico prima perché la 156 pesa contro: nella 156 le monete tolte dopo la fiammata non continuavano a salire, cioè il guadagno possibile qui è il solo tratto fra +15% e il massimo del giorno.
* **Neutralità al beta del mercato**: prove 86 (F5N) e 88 (G1N): per moneta, beta stimato sui 90 giorni sulla media dell'universo, lati scalati per somma dei beta zero; già in paper (G1 neutra). La variante A qui sotto è **un'altra cosa** (copertura fra i due panieri veri, non beta per moneta) ma dello stesso tipo: va confrontata anche con G1N/F5N (controllo, non esame).
* **Freni su volatilità o paura** (prove 42, 155, 173), **interruttore sulle perdite del conto** (93, 94), **clima del mercato** (92), **leva dinamica** (178): tutti no o non utili; **la volatilità non è un segnale di questa prova**.
* **Non provato**: copertura fra i due panieri con il rapporto stimato sui rendimenti dei panieri stessi; uscita dentro il periodo su una moneta venduta (per soglia sul prezzo).

## Le correzioni (al massimo una per famiglia che pesa davvero; soglie fissate ora, nessuna scelta dopo i numeri)

### Correzione 1 — la copertura fra i due panieri (famiglie B e D, 92% delle perdite di G1 e 90% di F5 nel 2021-2023)
* **Perché**: B e D sono i periodi in cui il mercato si muove forte e i due panieri non si compensano. Il rapporto che rende minima la varianza della differenza fra i due panieri è la regressione di uno sull'altro.
  Il beta per moneta sulla media delle 100 monete (prove 86 e 88) copre il mercato, non la differenza fra **questi due** panieri (le monete con funding alto sono le più agitate: nel rapporto, correlazione fra beta e agitazione 0,52, `programma6/PERDITE_F5.md`).
* **Regola**: a ogni decisione D (G1: mezzanotte di ogni giorno; F5: ogni lunedì), `rL` e `rS` sono i rendimenti giornalieri (`sc.rendimenti`, apertura su apertura, quelli del motore) dei **90 giorni precedenti D** (D escluso: l'ultimo è quello che finisce
  all'apertura di D) di due panieri con i pesi **di D, fissi** (lato comprato e lato venduto, ciascuno con somma 1; moneta senza storia nel giorno = rendimento 0, come il motore). `h = cov(rL, rS) / var(rS)`; `s = min(max(h, 0,8), 1,25)`.
  Pesi finali: lato comprato `2/(1+s)`, lato venduto `2·s/(1+s)` (somma lorda sempre 200%, la stessa dell'originale: cambia solo come si divide). Servono almeno 60 giorni validi; altrimenti `s = 1` (come l'originale).
* **Numero**: 90 giorni è il numero delle prove 86 e 88 (non scelto per questa prova); i limiti 0,8 e 1,25 sono simmetrici nel logaritmo e scritti ora.

### Correzione 2 — l'uscita dentro il periodo della moneta venduta che corre (famiglia A e, in generale, la moneta venduta che supera la soglia: 35% delle perdite di G1, 43% di F5 nel 2021-2023)
* **Perché**: il danno del lato venduto è illimitato verso l'alto e nel 2021-2023 le giornate di G1 con una moneta venduta sopra +20% hanno netto medio −0,70 contro +0,26 (F5, +50% a settimana: −0,87 contro +1,54);
  una moneta venduta che sale molto in poche ore non si sa se continuerà, ma **il peso è già deciso e la perdita su quella moneta è senza tetto**. È l'unica correzione che agisce **prima** della chiusura del periodo, non dopo (la 156 e la 152 no).
* **Regola**: per ogni moneta **venduta** con peso non nullo, se in un'ora il **massimo** supera di **+15% (G1)** o **+40% (F5)** il **prezzo di apertura del periodo** (apertura delle 00:00 del giorno di G1 o del lunedì di F5), la moneta si chiude **a mercato** a quel prezzo
  (+15% o +40% esatti; se l'apertura dell'ora è già sopra, al prezzo di apertura dell'ora) e resta fuori fino alla decisione dopo; il lato comprato non cambia; il peso resta in contanti. Commissione a mercato 0,05% più scarto, sul valore a quel prezzo (nessun ordine limite per l'uscita);
  funding della moneta solo per le ore tenute (ore intere dall'apertura a quella dell'uscita, proporzionato). Alla decisione dopo, l'entrata è sul peso pieno (spese su tutto il peso, come da zero).
* **Numeri**: +15% (G1) e +40% (F5) sono scelti sotto le soglie di misura (+20% e +50%, `PERDITE_G1_F5.md` sezione 3b) così che l'uscita scatti **prima** del danno misurato; sono i due numeri di questa regola, non ce ne sono altri e non si cambiano dopo i risultati.
  In F5 la soglia è 40% perché a una settimana il movimento tipico è circa √7 volte quello di un giorno (15% × √7 ≈ 40%).
* **Il lato comprato non ha un'uscita analoga** (famiglia D è il mercato che scende, dove il lato venduto guadagna: uscire dal comprato romperebbe la copertura); lo scrivo come scelta, non come dimenticanza. Il crollo di una moneta comprata sola (il 5,6% e il 7% delle perdite) non pesa abbastanza.

## Varianti (fissate, 3; nessun'altra dopo i risultati)
* **A**: solo correzione 1 (copertura). **B**: solo correzione 2 (uscita dentro il periodo). **C**: tutte e due (la copertura decide i pesi a D, poi le uscite si applicano a quei pesi).
Ciascuna per **G1** (giornaliera) e per **F5** (settimanale): **6 serie, 6 prove**. Riferimenti, ricalcolati con **lo stesso motore e gli stessi giorni**: G1 originale e F5 originale (200%, senza stop del conto, a limite come l'esame).
In più, **controllo descrittivo che non conta come prova**: G1 neutra e F5 neutra (prove 88 e 86) sugli stessi giorni, per vedere se la variante A aggiunge qualcosa alla neutralità già in paper.

## Il motore (fissato qui)
* **Periodo** dei calcoli: dal 4 gennaio 2021 al 29 novembre 2026 compreso (G1: 2.156 giorni; F5: 308 settimane, dal lunedì 4 gennaio 2021 al 23 novembre 2026), le stesse serie e lo stesso pannello di `capitale_finale.py` (`AGGIUNTA_CAPITALE_FINALE.md`). Le serie delle variante sono calcolate **su tutto il periodo**; il giudizio si fa sul **periodo di prova** (sotto) e l'esame in vigore sull'insieme.
* **Dati**: pannello dei motori `research/programma7/prima.py` e `centosettantaquattresima.py` (`contesto()`), 100 monete per periodo, funding vero dove c'è (come le prove 158 e 174), candele a 1 ora (`es.ore_di`) per le uscite. Nessun dato nuovo.
* **Costi in vigore** (CLAUDE.md, 7 novembre): commissioni 0,05% a mercato e 0,02% a limite; scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre. Le entrate e i ribilanci a limite come nelle 158 e 174 (`cs.spese_a_limite`); le uscite della correzione 2 a mercato, con scarto. Ogni cambio di peso (anche quello dovuto alla copertura) paga le spese. Spese e funding **ricalcolati sulla matrice vera** (`te.conto`), mai per differenza.
* **Parità prima di tutto**: con `s = 1` e senza uscite il codice deve riprodurre G1 e F5 originali di `risultati_capitale_finale/giorni_G1_G1.csv.gz` e `settimane_F5_F5_senza_stop.csv.gz` entro 1e-12 per periodo. Se non coincide, ci si ferma e lo si scrive.
* **Esecuzione**: i pesi e le uscite sono quelli che il bot saprebbe fare: nessuna informazione del periodo dopo D (la copertura usa solo giorni prima di D; le uscite solo prezzi passati dentro il periodo, con il massimo dell'ora che le fa scattare).
* **Sharpe, t e probabilità** sulle settimane dell'equity composta (rendimento della settimana = equity del lunedì dopo / equity del lunedì − 1; per G1 si compongono i giorni); la settimana appartiene all'anno del suo lunedì.
* `research/data/` solo con gli script; a schermo al massimo 20 righe; nessuna modifica al bot.

## L'esame
**1. L'esame in vigore** (`research/programma6/asticella.py`, funzione `esame`, `ASTICELLA.md` sezione 7, decisione del 27 novembre): netto positivo, **ogni anno positivo** (2021-2026), **t robusto da 3** (Newey e West, 4 ritardi) e **probabilità che non sia fortuna almeno 0,80**
(V simmetrica, settimane efficaci), sulle serie dell'**intero periodo** (nomi nuovi «179 G1 A», «179 G1 B», «179 G1 C», «179 F5 A», «179 F5 B», «179 F5 C»; il conto delle prove conta le **6 serie**; gli originali e le neutre non contano). Chiamata come nella 178:
`ast.esame({...6 serie...}, {...misure...})`. Si scrivono accanto, non ufficiali, la regola fino al 27 novembre e il controllo con 13 ritardi. **Nota scritta prima**: le varianti hanno correlazione quasi 1 con l'originale (stessi pesi, stesse monete), quindi stanno nella stessa famiglia del mazzo
di G1 e di F5: lo Sharpe sarà vicino a quello dell'originale (G1 1,98; F5 1,87-1,93) e per superare la soglia deve **migliorare la qualità**, non il livello.

**2. Il confronto con l'originale sul periodo di prova (1° gennaio 2024 - 29 novembre 2026)**, scritto prima e non cambiato. Una variante passa se, per la sua strategia (G1 o F5), **tutte** queste sono vere sulle serie di prova:
* a. **Sharpe annualizzato** maggiore di quello dell'originale di almeno **0,10**;
* b. **discesa massima** (equity composta, fine periodo) **non peggiore** di quella dell'originale;
* c. **t robusto** (Newey e West, 4 ritardi) della **differenza** settimanale variante − originale almeno **2,0**;
* d. **rendimento annuo composto** non inferiore a quello dell'originale di più di **3 punti** (la correzione non compra la sicurezza vendendo il profitto);
* e. meglio dell'originale (netto composto dell'anno) in **almeno 2 anni su 3** fra 2024, 2025 e 2026 (parziale).
Se una manca: «non migliora l'originale», anche con l'esame in vigore superato. Se l'esame in vigore non passa ma il confronto sì: «utile solo come riduzione di rischio, da far giudicare».

**3. Perdite, descrittivo** (è la domanda del proprietario, ma non decide): per originale e variante, sul periodo di prova e su tutto: periodi in perdita, somma delle perdite (punti), perdita media, 20 peggiori, le **famiglie** con lo stesso codice di `misure_g1/perdite_famiglie.py`
(le soglie non si toccano), quante uscite della correzione 2 sono scattate, quante hanno risparmiato (la moneta chiude più in alto a fine periodo) e quante hanno rinunciato a un ritorno (la moneta tornava sotto l'apertura), il guadagno netto delle uscite in punti; il valore medio di `s` e la quota di tempo ai due estremi 0,8 e 1,25.
Per C anche quanto della differenza viene da A e quanto da B (somma e sovrapposizione).

**4. Il controllo contro il caso** (descrittivo): per la correzione 2, **200 prove** (seme 179) con le **stesse uscite per numero e per periodo** ma su una moneta **comprata** o venduta a caso (soglia e costi uguali), per vedere se l'uscita sul venduto dice qualcosa in più di una regola qualsiasi;
per la correzione 1, **200 coperture** con `s` rimescolato fra i periodi (stesso ordine di grandezza): se la variante A sta sotto il 75° percentile dei casuali non dice niente più della sola leva media: lo si scrive. Il giudizio vero lo dà backtest-auditor.

## Cosa si consegna
Rapporto `research/programma7/RISULTATI_CENTOSETTANTANOVESIMA.md`; serie in `research/programma7/risultati_centosettantanovesima/` (`periodi_*.csv.gz` per le sei varianti, i due originali e le due neutre; `esame.json`; `parita.json`; `PER_IL_PROPRIETARIO.md`,
al massimo 30 righe, senza sigle); script `research/programma7/centosettantanovesima.py` (struttura di `capitale_finale.py` e `centosettantaquattresima.py`); registro delle varianti `research/trials/centosettantanovesima.csv` via
`research.src.prove.registra` (parità, riferimenti, 6 varianti; **non si tronca, anche se fallite**), seme 179. Non si tocca `research/REGISTRO.md`. **Nessuna parte in avanti ora**: se l'esame e backtest-auditor passano, il paper
(accanto, mai al posto) lo decide la sessione principale; i soldi veri e il demo il proprietario.

## Testo della riga del registro
| 179 | **G1 e F5 corrette sulle loro perdite** (richiesta del proprietario del 7 dicembre: «analizzare [...] tutti i giorni in cui abbia perso [...] e capire come aggiustare il modello»; regole di strategy-improver in `programma7/CENTOSETTANTANOVESIMA.md`, misura in `programma7/misure_g1/PERDITE_G1_F5.md`): correzioni scelte **solo** sulle perdite 2021-2023 e provate su 2024-novembre 2026; **A** copertura fra i due panieri (rapporto fra i rendimenti dei panieri sui 90 giorni prima, lati 2/(1+s) e 2s/(1+s), s fra 0,8 e 1,25), **B** uscita dentro il periodo della moneta venduta che sale oltre +15% al giorno (G1) o +40% a settimana (F5) dall'apertura, **C** tutte e due; ognuna per G1 e per F5; esame in vigore + confronto con l'originale sul periodo di prova (Sharpe +0,10, discesa non peggiore, t della differenza 2,0, annuo non oltre 3 punti sotto, 2 anni su 3); entra accanto alle originali | 6 | da fare | da fare |
