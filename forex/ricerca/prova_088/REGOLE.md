# Prova 88: la differenza dei tassi pesata con i legami fra le valute, con il margine dell'intermediario dentro il conto

Scritta il 2 gennaio 2027, prima di ogni calcolo di rendimento. Chi scrive non ha visto risultati di altre strategie.

## 1. La domanda
Chi tiene le valute che pagano più interesse e vende quelle che ne pagano meno prende anche molto rischio che nessuno gli paga (per esempio «tutte le valute europee insieme»). Se le posizioni si pesano con i legami fra le valute, quel rischio si toglie e resta la parte pagata. **Dopo le spese vere, e soprattutto dopo il margine che l'intermediario prende ogni notte, quanto resta nel 2016-2024?**

**Al posto di quale idea.** In questa cartella doveva andare «regole tecniche scelte di nuovo ogni mese» (Neely e Weller 2013). Il testo intero dello studio dice che la parte buona viene da valute che qui non si possono scambiare: con i soli paesi ricchi, nel 2000-2012, il rapporto fra guadagno e rischio dopo le spese va da −0,31 a +0,09 (tabella 5), contro 0,54-0,81 con dodici valute emergenti (tabella 4). Le emergenti che portano il guadagno sono peso cileno, real, rublo, sol, siclo e dollaro di Taiwan, che la nostra fonte non ha; fra quelle che abbiamo, le stesse regole danno in media −0,25 sul peso messicano, −0,29 sul fiorino, −0,10 sulla lira, +0,03 sullo zloty, +0,05 sul rand, +0,27 sulla corona ceca (tabella 2).

## 2. Chi paga e perché dovrebbe continuare
* Chi ha debiti o vendite in una valuta ad alto interesse paga per liberarsi del rischio di cambio; i fondi tengono le valute a blocchi (Europa, paesi delle materie prime, emergenti) e non tolgono il rischio in comune. Chi lo toglie viene pagato lo stesso e rischia meno.
* A differenza delle azioni, qui il guadagno atteso si conosce quasi senza stimarlo: è la differenza dei tassi. Per questo il conto con i legami funziona, mentre sulle azioni di solito no.

**Fonti**
* Chernov, Dahlquist e Lochstoer, «Pricing currency risks», Journal of Finance 78, 2023, 693-730 ([testo](https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2021/Papers/Dahlquist_CDL.pdf)): nove valute ricche, 1985-2020, pesi fatti ogni mese con i soli dati passati: rapporto fra guadagno e rischio 1,08 prima delle spese.
* Chernov, Dahlquist e Lochstoer, «An anatomy of currency strategies: the role of emerging markets», 2024 ([testo](https://memento.epfl.ch/public/upload/files/Chernovpaper.pdf)): con dodici emergenti a cambio libero, fino a giugno 2023: 1,34 prima delle spese; 1,20, 1,16 e 0,97 pagando il 25, il 50 e il 100 per cento della differenza dichiarata. La sola differenza dei tassi passa da 0,71 a 0,99 quando si pesa con i legami.
* Ackermann, Pohl e Schmedders, «Optimal and naive diversification in currency markets», Management Science 63, 2017: 0,91 nel 1990-2015 contro 0,15 a pesi uguali (numeri letti nel riassunto, non nel testo intero).
* Maurer, Tô e Tran, «Pricing implications of covariances and spreads in currency markets», Review of Asset Pricing Studies 12, 2022 (solo riassunto).

**Quello che le fonti dicono contro.** Nella seconda metà degli anni i guadagni sono molto più bassi che nella prima, e con le sole valute ricche quasi spariscono: le emergenti servono. Filippou, Rapach, Taylor e Zhou 2021 ([testo](https://www.wu.ac.at/fileadmin/wu/d/ri/isk/VSFX_2021/Papers/Rapach_SmartCarry_07-02-2021.pdf)) trovano che, con le sole valute ricche, il conto pesato con i legami e con i soli tassi (la nostra versione B senza emergenti) perde molto a fine 2008 e poi resta piatto; aggiungendo una previsione del cambio migliora: è il motivo per cui la versione fissata è la A. Nessuno degli studi conta il margine notturno di un intermediario per piccoli conti: qui sta dentro la scelta dei pesi.

**Parenti per nome**: forex 4 e 43 (la differenza dei tassi fra quindici valute con il freno sulla paura), 27 (tre stili insieme ogni mese), 37, 77, 83. Nessuna usa i legami fra le valute per decidere i pesi: è questa la domanda nuova.

## 3. Le valute e le coppie, decise prima
* **Tredici valute contro dollaro**, quelle dello studio che la nostra fonte ha: euro, sterlina, yen, franco, dollaro australiano, neozelandese e canadese, corona svedese e norvegese, dollaro di Singapore, zloty, peso messicano, rand.
* Si scambiano le **39 coppie** di `coppie.TUTTE` in cui tutte e due le valute stanno fra le tredici o sono il dollaro. Gli incroci servono: una posizione «australiano contro yen» paga un margine solo, due posizioni contro dollaro ne pagano due.
* Fuori dal gruppo: corona ceca, fiorino e lira (versione C) e le tre legate (corona danese due volte, dollaro di Hong Kong), solo nella lettura «ogni coppia da sola».

## 4. I dati
| Dato | Da dove | Note |
|---|---|---|
| Cambi per i segnali, dal 4 gennaio 1999 | Banca centrale europea, `https://www.ecb.europa.eu/stats/eurofxref/eurofxref-hist.zip`, un prezzo al giorno alle 14:15 di Francoforte, contro euro | controllato il 2 gennaio 2027: le tredici valute ci sono tutte, 255-259 giorni l'anno; il peso dal 2 gennaio 2008, la lira dal 3 gennaio 2005. Il file contiene il 2025-2026: **si taglia al 31 dicembre 2024 appena letto** |
| Cambi mensili dal 1976 al 1998, solo per insegnare i due pesi del punto 5 | FRED, `https://fred.stlouisfed.org/graph/fredgraph.csv?id=SERIE&cosd=1971-01-01&coed=1998-12-31`: DEXJPUS, DEXSZUS, DEXUSUK, DEXCAUS, DEXUSAL, DEXUSNZ, DEXSDUS, DEXNOUS, DEXSIUS, DEXSFUS, DEXMXUS | rispondono con `curl` (da un programma Python la fonte ha chiuso la connessione); l'euro non c'è prima del 1999 e non si ricostruisce. Rand solo da aprile 1995 (prima c'erano due cambi), peso messicano solo da gennaio 1996. Attenzione al verso: alcune serie sono «dollari per unità», altre il contrario |
| Prezzi al consumo | Banca dei regolamenti internazionali, `https://data.bis.org/static/bulk/WS_LONG_CPI_csv_flat.zip` (risponde, 0,9 MB) | indice mensile (unità 628) completo dal 1970 al dicembre 2024 per tutte, zloty dal 1989, area euro (codice XM) dal 1990. Valori di oggi, non quelli pubblicati allora. Si usa sempre il mese **t−2**; per Australia e Nuova Zelanda l'ultimo trimestre finito almeno due mesi prima |
| Tassi | `spese.tassi()` (già spostati di un giorno) | dal 28 dicembre 2015: basta, perché i tassi non servono a insegnare niente prima |
| Prezzi a cui si scambia | `dati.minuti`, 2016-2024 | prezzo di vendita |

Fra dicembre 1998 e gennaio 1999 cambia la fonte: quel mese non si usa. Le variazioni si calcolano sempre dentro la stessa fonte.

## 5. Il segnale, una volta al mese
Giorno di decisione: l'**ultimo giorno del mese con un cambio della Banca centrale europea**. Tutto quello che segue usa solo dati fino a quel giorno (cambio delle 14:15 di Francoforte, pubblicato verso le 16:00). Per ogni valuta *v*, `S` = dollari per una unità.

**Guadagno atteso in un anno**, somma di tre pezzi:
1. **interesse**: tasso di *v* meno tasso americano, in frazione (peso fisso 1, come negli studi: il cambio si suppone fermo);
2. **quanto è a buon mercato**: cambio reale `Q = S × prezzi di v / prezzi americani`; `z` = (media di `Q` fra 54 e 66 mesi prima) diviso `Q` di oggi, meno la media di `z` fra le valute presenti in quel mese;
3. **tendenza**: `S` di oggi diviso `S` di dodici mesi prima, meno 1.

I pesi dei pezzi 2 e 3 si imparano ogni mese: regressione senza termine fisso, su tutte le valute e tutti i mesi passati insieme (dal primo mese in cui `z` esiste), della variazione del cambio nel mese dopo su `z` e tendenza. L'ultima variazione usata finisce il giorno della decisione. Guadagno atteso = interesse + 12 × (peso di z × z + peso della tendenza × tendenza).

**Legami e rischio**
* Movimento atteso di ogni valuta: somma dei quadrati dei movimenti giornalieri di ogni mese, dal 1999; un modello unico «mese dopo = livello della valuta + coefficiente × mese prima» stimato su tutte le valute con i mesi passati; la previsione per il mese dopo, per 12, è il rischio al quadrato. Mai sotto un quarto della media degli ultimi cinque anni della valuta.
* Legami: correlazione dei movimenti giornalieri degli ultimi 1.250 giorni, ognuno diviso per il movimento previsto per quel mese. Poi 90% misurata e 10% «nessun legame» (l'unica aggiunta nostra, per non dividere per numeri quasi nulli).

**Le posizioni**: `x` = valore di ogni coppia in frazione del conto (positivo = comprata). `A` traduce le coppie in valute (+1 la prima valuta, −1 la seconda; il dollaro non conta). `x` è il massimo di

`guadagno atteso · A x − Σ margine × |x| − Σ costo × |x − x di prima| − (3/2) × x' A' Σ A x`

* margine: 0,0075 l'anno; 0,02 se nella coppia c'è zloty, peso o rand (sono i margini di `spese.py`);
* costo: due volte 0,00015 (28 principali e incroci), 0,00025 (corone), 0,0004 (le altre);
* il 3 è quanto si teme il rischio, fissato adesso; così quando le differenze dei tassi sono piccole le posizioni si rimpiccioliscono da sole invece di pagare margine per niente.

Si risolve una coppia alla volta, a giro, finché nessuna si muove più di 0,00001 (ogni passo ha la soluzione esatta: si provano i punti zero, `x` di prima e i quattro punti fermi, e si tiene il migliore).

**Limiti, in quest'ordine**
1. Nessuna valuta emergente (Singapore escluso) oltre 0,75 volte il conto, nessun'altra oltre 1,5, dollaro escluso ma scritto: se una supera, il suo rischio stimato si alza del 20% e si risolve di nuovo, finché rientra.
2. Rischio atteso del conto al massimo 18% l'anno: oltre, tutto si riduce in proporzione.
3. Somma dei valori di tutte le posizioni al massimo **5 volte il conto**: oltre, tutto si riduce in proporzione.

## 6. L'ordine
* Si scambia il **primo giorno di scambio dopo** il giorno di decisione, alle **16:35 di Francoforte** (di norma le 10:35 di New York, le 15:35 di Londra): lontano dal cambio di Londra delle 16:00 e dalle ore con la spesa per 3. Entrata al primo prezzo di quel minuto.
* Si scambia solo la differenza con la posizione di prima; differenze sotto 0,02 volte il conto si lasciano stare.
* Prezzo mancante: si aspetta fino alle 17:35 di Francoforte; se non c'è, per quella coppia si tiene la posizione vecchia e si riprova il giorno dopo alla stessa ora (al massimo tre giorni, contati nei risultati).
* Fra una decisione e l'altra niente protezioni e niente ritocchi.
* Prima decisione: l'ultimo cambio di dicembre 2015, primo scambio il primo giorno di scambio del 2016. Ultima decisione: novembre 2024; il 31 dicembre 2024 si chiude tutto per contare le spese d'uscita.

## 7. Le spese, tutte accese
`spese.differenza` all'ora in cui si compra (una intera per ogni andata e ritorno), `spese.scarto` per ogni ordine, `spese.notte` per ogni coppia e ogni notte (mercoledì per 3, giovedì per dollaro-canadese), moltiplicate per la posizione vera. Commissione già dentro. Se alle 16:35 cade entro 5 minuti da una riunione di `banche_centrali.csv`, differenza e scarto per 3. Conto valutato ogni giorno alle 17:00 di New York, guadagno convertito al cambio del momento, guadagni e perdite restano nel conto.

## 8. Le tre versioni
| | Cosa cambia |
|---|---|
| **A, fissata** | tutto come sopra |
| B | solo l'interesse (pezzi 2 e 3 a zero): è la prova che il guadagno viene dai tassi e dai legami, non dai due segnali |
| C | come A, con anche corona ceca, fiorino e lira (45 coppie, margine 2%, 2% e 4%; lira al massimo 0,25 volte il conto). Accanto, lo stesso conto con 20 punti in più d'interesse pagato da chi è venduto in lire |

Si giudica la A. Nella probabilità contano tutte e tre.

**Letture accanto, che non decidono**: ogni coppia delle 48 da sola, a 1 volta il conto: comprata se il guadagno atteso della coppia (prima valuta meno seconda) supera il suo margine, venduta se è sotto meno il margine, altrimenti ferma. Una passa solo contando tutte e 48.

## 9. Il conto a mente
Misurato solo sulle dimensioni e sugli interessi noti prima, **senza guardare nessun rendimento** (versione B, 2016-2024): valore delle posizioni 2,6 volte il conto in media, da 0,7 nel 2021 a 4,3 nel 2019, mai sopra 5; circa 9 coppie aperte; rischio atteso 12,4% l'anno; cambio di posizioni 0,56 volte il conto al mese. Il rischio lì è stimato in modo più semplice (i movimenti recenti pesano di più).
* Scambi: al massimo 110 ordini l'anno, 6,7 volte il conto, a 0,01-0,04% per lato: **0,1-0,2 punti l'anno**.
* Interessi: 9,3 punti l'anno incassati, **3,0 pagati di margine**: 6,3 netti se i cambi stessero fermi.
* Con i rapporti degli studi dopo le spese (da 0,97 a 1,16) per il 13% di rischio fanno 12,6-15; meno 3 di margine e 0,2 di scambi: **9-12 punti l'anno**. Se il rapporto è quello più basso della seconda metà degli anni (stima nostra, 0,6-0,7), 5-6.
* **Come può chiudere in guadagno ogni anno**: dove i tassi sono vicini (2016, 2020, 2021) il conto si rimpicciolisce e perde poco; dove sono lontani (2018-2019, 2022-2024) incassa fra 6 e 12 punti netti d'interesse prima dei cambi. Con un rapporto fra guadagno e rischio di 0,8 i nove anni tutti in guadagno capitano circa 12 volte su 100.

## 10. L'esame (2016-2024)
`esame.esame` sulla serie giornaliera di tutto il conto: guadagno dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80, contando solo le versioni di questa prova. Accanto, senza decidere: mesi in guadagno su 100; giorni peggiori e perdita peggiore dentro il giorno; 9 novembre 2016, 3 gennaio 2019, 5 agosto 2024; 15 gennaio 2015 e 7 ottobre 2016 come sarebbero andati con le posizioni del momento (per il 2015 basta il movimento dei prezzi, i tassi non ci sono); quota del guadagno per valuta, con e senza il peso; guadagno diviso in interessi, cambi, margine e differenza; lo stesso conto con la differenza doppia e con il margine dimezzato.

## 11. Il 2025-2026
Stesso codice, niente ritocchi, dalla prima decisione di dicembre 2024 al 30 ottobre 2026. Passa se: guadagno netto positivo; rapporto fra guadagno e rischio almeno la metà di quello del 2016-2024; discesa non oltre 1,5 volte. I prezzi al consumo del 2025-2026 si prendono solo allora.

## 12. Cosa la farebbe fallire
* Le chiusure di massa: novembre 2016, marzo 2020, giugno e agosto 2024 (peso contro yen). Il tetto per valuta le limita, non le toglie.
* Il margine: se quasi tutto l'interesse va all'intermediario, la prova lo dice e si scrive quanto servirebbe.
* Una valuta sola che fa tutto il guadagno: si scrive, perché allora è una scommessa e non un metodo.
* I due pesi imparati che cambiano segno spesso: si salva la loro storia.

## 13. Controlli prima di ogni rendimento
1. Le date: ogni decisione usa il cambio dell'ultimo giorno del mese e prezzi al consumo di almeno due mesi prima; si rifanno tre decisioni a caso con i dati tagliati al giorno: posizioni identiche.
2. Il conto che cerca il massimo: cinque mesi a caso rifatti con un programma generale; differenza del valore massimo sotto 0,000001.
3. Le dimensioni della versione B confrontate con il punto 9 (valore medio vicino a 2,6). Se è il doppio o la metà, ci si ferma.
4. Il segno: chi è venduto in dollaro-peso incassa l'interesse, chi è comprato lo paga; lo stesso su una coppia con il dollaro dietro.
5. Guadagni attesi a caso (200 volte): prima delle spese zero in media, dopo le spese in perdita.
6. Tre operazioni a mano (ora, prezzi, spese, notte), con almeno un acquisto, una vendita e una notte tripla.
7. Quante entrate slittate per prezzo mancante, per anno (il 2023 a parte).
