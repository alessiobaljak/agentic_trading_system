# Le soglie per passare ai soldi veri

**Stato: APPROVATE dal proprietario il 2 gennaio 2027** («Sì, approvo», dashboard, 06:31 UTC; richiesta del 1° gennaio: «Fai tutte e 5»). Resta aperta la scelta della leva (sezione 1). Il conto vero resta spento finché non lo dice lui.
Il metro è il suo: in guadagno **ogni mese quando si può, ogni anno sempre**.
Il confronto del lunedì non ha mai dato un sì o un no perché nessuna soglia era approvata. Le soglie vecchie sono del 9 novembre, scritte per il 200% (`gate2/THRESHOLDS.md`, `allocazione/REGOLE.md`).
**Quelle segnate «cambiata» le ho riscritte dopo aver visto i numeri: va saputo.**

## 1. La domanda che decide tutto: 200% o 300%
Da 1.000 USDT, dal 4 gennaio 2021 al 13 dicembre 2026, con lo stop del conto a −35% guardato ogni minuto. Passato già visto, non una promessa.

| | Mesi in guadagno su 72 | Anni in guadagno | Caduta più grande | Stop scattati | 1.000 USDT diventano |
|---|---|---|---|---|---|
| F5 al 200% | 50 | 6 su 6 | −29% | mai | 29.000 |
| F5 al 300% | 50 | 6 su 6 | −45% | 3 | 102.000 |
| F5 con tendenza e tetto, 200% | 55 | 6 su 6 | −27% | mai | 283.000 |
| F5 con tendenza e tetto, 300% | 54 | 6 su 6 | **−53%** | 5 | 1.727.000 |
| G1 al 200% | 49 | 6 su 6 | −31% | mai | 20.000 |
| G1 al 300% | 49 | 6 su 6 | −46% | 1 | 73.000 |

* **Più leva non dà più mesi né più anni in guadagno.** Dà più soldi quando va bene e cadute molto più grandi quando va male.
* **Lo stop al 300% costa**: quasi sempre vende vicino al fondo. A F5 con la tendenza toglie metà del guadagno; a F5 un quinto. Al 200% non è mai scattato.
* **−35% non è la perdita massima**: quando scatta il conto ha in mano da 3 a 6 volte il suo valore, e ogni 1% di prezzo peggiore nella vendita costa 3-6 punti in più.
* **Dentro la settimana la leva cresce da sola**, perché le posizioni restano ferme mentre il conto scende. Ora peggiore, 14 febbraio 2021: F5 al 300% arriva a posizioni per 7,2 volte il conto (4,2 volte al 200%; G1 3,9 e 2,6). Da lì, senza lo stop, basta un altro 11% contro su tutte le posizioni per la chiusura forzata (21% al 200%). Al 300% sono 53 le ore oltre le 5 volte, al 200% nessuna (`audits/repro/lordo_soglie_2027-01-01.txt`, misurato dopo la revisione della 357).
* **Un primo mese normale può essere in perdita**: F5 circa 1 volta su 3 (il peggiore −20% al 200%, −29% al 300%); con la tendenza circa 1 su 4 (−17% e −24%).
* **Se in futuro F5 rendesse la metà**, chiuderebbe un anno in perdita circa 1 volta su 3, con qualunque leva. Per questo servono strategie diverse insieme, non più leva.
* **Una moneta sola**: F5 è arrivata al 66% del conto su una moneta; con il tetto, mai oltre il 50%.

**Consiglio: 200% per i primi tre mesi.** Con la soglia vecchia sulla caduta (−32%) al 300% non passa nessuna delle tre. Lui ha già detto 300% tre volte (7, 12 e 15 dicembre): se lo conferma, resta 300%, sapendo questi numeri.

## 2. Le soglie

| Cosa si guarda | Soglia di prima | Proposta | Oggi |
|---|---|---|---|
| Esame sul passato | ogni anno in guadagno, voto da 3, probabilità da 0,80 | uguale (già approvata) | passano F5 e F5 con la tendenza; G1 sul 2021-2024 ha voto 2,7: **no** |
| Caduta più grande sul passato | −32% | uguale; oltre, solo con il suo sì scritto | al 200% passano tutte, al 300% nessuna |
| Stop sul passato | al massimo 2 | uguale | al 200% zero; al 300% F5 3, con la tendenza 5 |
| Giorni in avanti | 28 | 28 giorni interi, **cambiata**: solo sui conti paper a prezzi veri, partiti il 28 dicembre alle 08:08, e **alla leva scelta** | al 300%: dal 29 dicembre al **26 gennaio**. Al 200% serve un conto paper nuovo: dal 4 gennaio al **1° febbraio** |
| Paper contro ricerca, in 28 giorni (conto composto, spese e funding compresi, stessa leva) | entro 1 punto | fra −1 e +2 punti al 200%, fra −1,5 e +2 al 300%. **Cambiata**: più larga verso l'alto, ma un paper molto migliore della ricerca è anch'esso un errore da capire | si misura alla fine dei 28 giorni |
| Paper contro ricerca, giorno per giorno | entro 0,5 punti 8 giorni su 10, mai oltre 1,5 | **cambiata**: non decide più, dice solo quale giorno guardare. Anche una copia perfetta la mancherebbe per caso tre volte su quattro | G1: 10 giorni su 15 |
| Demo contro paper e contro ricerca | entro 1 punto | **tolta**: sul demo mancano monete che sul Binance vero ci sono. Il demo serve solo per gli ordini (sua decisione del 31 dicembre) | 30-43% del conto mancante |
| Ordini (stesso codice per tutte le strategie, misurati sui due demo insieme, su quattro lunedì) | 9 su 10 al prezzo voluto; spese entro 1,25 volte; posizioni entro il 10% | almeno 9 ordini su 10, contati per numero, eseguiti a limite; commissioni al massimo lo 0,025% del valore scambiato (1,25 volte lo 0,02% della ricerca), contando gli ordini a mercato allo 0,05% del conto vero; posizioni entro il 10%, gli ordini sotto il minimo a parte | 95 su 100: bene. Commissioni 0,023% sul demo, **0,026%** con la tariffa vera: appena sopra |
| Monete che il conto non può comprare | 3% | 3%, **cambiata**: letta sui conti paper a prezzi veri, che usano il listino vero di Binance, non più sul demo | dal 28 dicembre **nessuna** manca e nessun ordine è rifiutato, per F5, per F5 con la tendenza e il tetto e per G1: bene |
| Funding incassato | non peggio di 0,05 punti al giorno | uguale, sul paper | G1: 0,01, bene |
| Regole e codice | uguali alla ricerca, altrimenti il confronto non vale | uguale | si ricontrolla ogni lunedì |

**Tre risposte, non due.** *Sì*: tutte rispettate. *Non ancora*: manca un dato, oppure una soglia non è rispettata; si cerca la causa, si corregge e si guardano altri 28 giorni. *No*: la stessa soglia non rispettata in due periodi di fila senza una causa dimostrata. Lo dice gate2-reconciler con i numeri; i soldi veri li decide sempre e solo il proprietario.

## 3. Il giorno dell'accensione deve essere vero che

| | Cosa | Chi |
|---|---|---|
| 1 | Strategia e leva scelte, e già scritte nel codice | lui sceglie, la sessione scrive |
| 2 | L'ultimo confronto del lunedì dice «sì» per quella strategia, a quella leva | gate2-reconciler |
| 3 | Revisione della strategia e del codice su quella versione, nessun problema alto aperto | i due revisori |
| 4 | Le regole di spegnimento qui sotto sono nel codice e provate | sessione e revisore |
| 5 | Lo stop si guarda almeno ogni 2 minuti, anche se Binance risponde piano (oggi un giro può durare 5-8 minuti, in casi rari di più) | sessione, con una settimana di registro |
| 6 | Conto dei future: una posizione per moneta, margine solo in USDT, niente commissioni in BNB, nessuna posizione, almeno 500 USDT | lui, la sessione controlla senza ordini |
| 7 | La chiave vera non può prelevare e vale solo dalla macchina; GitHub può solo leggere | lui |
| 8 | Avviso sul telefono se la macchina si spegne, e «Chiudi tutto» provato quella settimana | lui |
| 9 | Un ordine piccolo di prova con la chiave vera, comprato e rivenduto, prima di comprare tutto | sessione, con il suo ok |
| 10 | Si sa che cosa fa il bot se Binance rifiuta una parte degli ordini e un lato resta vuoto: la prima volta avvisa e non resta sbilanciato oltre un'ora | sessione e revisore |
| 11 | Entro domenica sera: riavvio, «Approva questa versione», «accendi il conto vero». Nessuna modifica al codice fino a lunedì mattina | lui e la sessione |

## 4. Quando il conto vero si ferma (paper e demo restano accesi)
* **Vende tutto da solo** (già nel codice): a −35% dal massimo, o sotto il 65% dei soldi messi. Sopra il 65% riparte il lunedì dopo, come deciso il 12 dicembre; sotto, resta fermo finché non parla lui.
* **Vende tutto e aspetta il suo sì** (da scrivere): il primo stop al 200%, perché in sei anni non è mai scattato; il secondo stop in 12 mesi al 300%; 12 mesi chiusi in perdita.
* **Avvisa subito**: −15% in 28 giorni; tre mesi di fila in perdita; posizioni sbagliate per oltre il 10% del conto per due giorni (la sessione corregge; se non riesce in giornata, gli propone di chiudere tutto).
* **Se Binance blocca ordini o prelievi**: appena si può si vende tutto e si ritira. Finché è ferma non possiamo fare niente: sul conto solo soldi che può perdere.

Detto onestamente: sul passato queste regole avrebbero fermato per niente F5 a maggio 2024 (poi +208% in un anno), G1 a gennaio 2024 e F5 con la tendenza al 300% a settembre 2021. È il prezzo di un freno.

## 5. Da quando si può
* **Con il 300%**: primo confronto che può dire sì o no il **26 gennaio**. **Con il 200%**: il **1° febbraio**, se la leva è scelta entro domenica 3 gennaio (la sessione accende un conto paper al 200% accanto agli altri, con revisione e riavvio; ogni settimana persa sposta la data di una settimana).
* **Servono ancora**: le regole di spegnimento nel codice, e le cose della lista che tocca a lui (`docs/da_fare_proprietario.md`, circa mezz'ora).
* Quindi, se tutto va bene, **da febbraio**. In 28 giorni F5 decide solo quattro volte: il «sì» dice che la macchina fa quello che deve, non che la strategia guadagnerà.

---
**Fonti.** Conti della sezione 1: rifatti due volte da zero il 1° gennaio, con i pesi, i prezzi al minuto, il funding e le spese del repository (`audits/repro/soglie_2027-01-01.txt`); con i dati corretti la sera del 1° gennaio (`docs/backlog.md` P82) F5 al 300% finisce a +3,6%, F5 con la tendenza e il tetto a −1,1%, G1 a −4,0%, con gli stessi anni in guadagno, le stesse cadute e gli stessi giorni di stop; la prima stesura aveva mescolato due versioni dei dati e dava −38% invece di −53% a F5 con la tendenza. Misure in avanti: `gate2/reports/` del 14, 21 e 28 dicembre, `ops/results/0919-1gen-stato-dopo-riavvio.md`; ordini, monete mancanti e valore di ogni giorno dei conti a prezzi veri: `docs/state.md`, aggiornato a ogni giro. Giri lenti: `docs/backlog.md` P62 e P74. Una moneta sola: `audits/reports/2026-12-08-F5_300_CONTO_VERO.md`.
