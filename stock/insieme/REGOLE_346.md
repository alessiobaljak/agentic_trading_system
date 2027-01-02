# Prova 346: un conto solo con le quattro strategie accese, la notte intera e la borsa nel resto

Scritta il 1° gennaio 2027, prima di calcolare qualunque versione. Dati: **solo fino al 31/12/2024**.
Obiettivi: chiudere in guadagno ogni anno sempre e ogni mese quando si può; rendere più dello SPY degli stessi giorni con una discesa non peggiore.

## 0. Cosa ho già visto (da leggere prima di credere al risultato)
* `paper/CONFRONTO_SPY.md`: per tutte le strategie, 2016 - dicembre 2026, anni in perdita, mesi in guadagno, guadagno l'anno e discesa. So quindi che gli anni deboli sono il 2018 (regola sul VIX, notte con il modello) e il 2022 (feste a leva 2, conto insieme), e che la notte è quella che scende meno.
* `RISULTATI_224.md` intero, compresa l'apertura del 2025-2026 (conto A, parti uguali, SPY, regola sul VIX anno per anno); `STATO.md` sulla prova 176 (anche il 2025-2026: 25,9% l'anno, e il peso del 2020-2021).
* La misura di oggi (`misura/346_*.csv`): somiglianze fra le quattro, media di ognuna nei mesi in cui un'altra perde, soldi usati, titoli della notte che non si comprano. **Nessun rendimento di conti che le mettono insieme.**
* Quindi: **non è una scelta alla cieca**. Che la notte, non somigliante alle altre, aiuti nei mesi e negli anni cattivi lo so già. Le quote vengono da limiti di conto (sezione 3), ma chi le scrive conosce i risultati.
* Versioni di conti insieme già provate su queste strategie e questi anni: 29. Con questa prova **32**. L'esame conta le 3 di questa prova (`README.md`); la migliore di 32 può essere fortuna.
* Il conto della 224, uno dei quattro pezzi, non aveva passato la sua lettura (7 condizioni su 8) e contiene la 56, bocciata dal revisore. Entra com'è nel paper.

## 1. Le quattro strategie e la misura
Come sono accese oggi, nessun ritocco:
* **conto224**: la versione A della 224 con le sue undici regole, il suo moltiplicatore e il suo tetto di 1,9;
* **vix**: la regola sul VIX (prova 34), SPY senza leva;
* **feste**: la 20 **a leva 2**, com'è sul secondo demo;
* **notte**: la 176 V2, 25 comprati e 25 venduti allo scoperto, dalla chiusura all'apertura, lorda 100% (come nel paper).

Dal 2018 al 2024 (da sole):

| somiglianza dei giorni | conto224 | vix | feste | notte | SPY |
|---|---|---|---|---|---|
| conto224 | 1 | 0,83 | 0,63 | 0,02 | 0,92 |
| vix | 0,83 | 1 | 0,44 | 0,02 | 0,74 |
| feste | 0,63 | 0,44 | 1 | 0,00 | 0,47 |
| notte | 0,02 | 0,02 | 0,00 | 1 | -0,02 |

Le prime tre sono in gran parte **la stessa scommessa sulla borsa**; la notte è un'altra. La regola sul VIX e la 20 sono anche dentro conto224: sommarle di nuovo vuol dire dare loro più peso.

| soldi usati (volte il conto) | media | massimo | giorni con posizione |
|---|---|---|---|
| conto224 (notte; di giorno quasi uguale) | 1,20 | 1,90 | 100% |
| vix | 0,82 | 1,00 | 82% |
| feste | 0,65 | 2,00 | 32% |

La notte usa 1,00 di notte e 0 di giorno. Le quattro a pieno carico insieme arrivano a 5,9 volte: **non si possono sommare intere**.

**La notte a quote intere** (in asta non ci sono frazioni), conto di 10.000 $, quota della notte 1 / 0,75 / 0,5 / 0,25: posizioni vendute non apribili 6% / 11% / 19% / 42%, comprate 5% / 8% / 14% / 29%; parte della gamba venduta davvero investita 82% / 77% / 67% / 47%.
**Sotto la quota intera la notte non si compra come scritta.**

## 2. Perché dovrebbe funzionare
* Due scommesse quasi indipendenti (borsa e notte fra azioni) sommate rendono più di ciascuna a parità di discesa e hanno meno mesi negativi, **se** restano indipendenti nei momenti cattivi.
* La notte è compra-e-vendi quasi alla pari: occupa il potere d'acquisto di notte ma non aggiunge quasi niente alla direzione della borsa.
* Sullo stesso conto le posizioni sui fondi si sommano prima delle spese.
* Perché potrebbe non funzionare: circa il 60% del guadagno della notte viene dal 2020-2021; per farle posto la borsa va tagliata e può non battere più lo SPY nei rialzi.

## 3. Le versioni (tre, nessun'altra)
| Versione | Notte | Borsa | Tetto della borsa |
|---|---|---|---|
| **A (fissata): la notte intera, la borsa nel resto** | 1 | conto224, vix, feste: **un terzo** ciascuna | **0,9**, sempre |
| B: senza contare due volte | 1 | conto224 da solo, quota 1 | 0,9, sempre |
| C: comprabile oggi con 10.000 $ veri | 0 | conto224, vix, feste: un terzo ciascuna | 1,9 |

Le regole delle quote, e il perché di ognuna:
* **la notte prende il suo posto intero** perché più piccola non si compra (sezione 1);
* **alla borsa resta il resto**: 1,9 (il tetto della 224, sotto il 200% di Alpaca) meno 1,0 = 0,9;
* **lo stesso tetto di giorno**, anche se di giorno la notte è chiusa: così non si vende ogni sera e si ricompra ogni mattina la stessa borsa, e non si pagano spese solo per questo;
* **parti uguali fra le tre di borsa**: nessuna stima di pesi da dati passati;
* B perché vix e feste sono già dentro conto224; C perché con soldi veri oggi la notte non si può comprare (sezione 5).

In A la borsa, prima del tetto, è la somma `conto224/3 + vix/3 + feste/3` fondo per fondo (le posizioni di conto224 con il suo moltiplicatore e il suo tetto; le feste già a leva 2); se la somma dei valori assoluti supera il tetto, si riducono tutte in proporzione. Il tetto scatta su circa un giorno su tre (conto sui valori non uniti, quindi per eccesso).
A pieno carico A e B sono a **1,9**, C al massimo a 1,63: nessuna supera il 200%. Nessuno stop, nessuna accensione o spegnimento dal passato, nessun moltiplicatore in più.

## 4. Motore, dati, periodo, spese
* **Periodo giudicato**: 2/1/2018 - 31/12/2024 (la notte non esiste prima), uguale per versioni e confronti. 7 anni.
* Borsa: motore e posizioni della 224 (`calcolo_224.py`, `posizioni.py`), ordini alla chiusura e all'apertura, sommati per fondo.
* Notte: **titolo per titolo, a quote intere**, con il metodo di `prova_176/conto_finale.py` sulla tavola completa 2018-2024 (`pulita`), fetta = 10.000 $ x quota / 50 (sempre sul capitale di partenza), più la commissione di 0,0043 $ per azione per lato, la tassa SEC e il prestito del 3%. Debito e interessi si contano sul **comprato davvero** dopo l'arrotondamento.
* Spese dei fondi come nella 224 (0,02% SPY e QQQ, 0,05% gli altri, tasse, prestito 3%). Debito 6,75% su 360 giorni sul comprato oltre il 100% di notte; il ricavato dei corti non lo riduce. Contanti al tasso dei buoni del Tesoro. Margine minimo controllato ogni giorno; conto mai sotto zero.
* **Parità, prima di tutto**: conto224, vix e feste (leva 1) rifatte da sole ridanno le serie salvate (correlazione almeno 0,998, scarto annuo entro 0,5 punti); la notte senza commissione ridà `conto_finale.csv` (10.000 $, leva 1, +0) e, con commissione, somiglia a `serie_176.csv` almeno 0,998. Se no ci si ferma e si scrive in `AMBIGUITA_346.md`.
* Si riporta: titoli della notte non apribili, gambe davvero investite, esposizione media e massima di notte e di giorno, quante volte scatta il tetto, debito e spese in punti l'anno, scambi risparmiati unendo.

## 5. Limiti veri del capitale (da dire accanto a ogni numero)
* **Con 10.000 $ veri A e B oggi non si possono eseguire**: le aste di Alpaca chiedono un conto da 30.000 $ e costano 0,4 centesimi per azione (misura 193, da ricontrollare). A e B valgono a tavolino (come la notte oggi nel paper); C vale anche a 10.000 $.
* Ordini dei fondi a frazioni: non si possono mettere in asta, vanno alle 15:50 e alle 9:35 (revisione della 224).
* Sul conto demo le aste non esistono: la notte lì perde (`demo_notte/README.md`). Nessun demo per questa prova.

## 6. Confronti (stessi giorni, stesso motore, stesse spese)
1. **SPY** comprato e tenuto.
2. **Ognuna da sola**, come è accesa (conto224, vix, feste a leva 2, notte intera). **La migliore da sola** = quella con il guadagno l'anno più alto sul periodo.
3. **Parti uguali**: un quarto ciascuna, in un conto solo, nessun tetto (arriva al massimo a 1,48). Due numeri: **vera** (notte a quote intere con fetta di 50 $, molti titoli saltano) e **teorica** (notte a frazioni, che non si può comprare).
4. **La migliore da sola alla stessa discesa** della versione: moltiplicatore fisso (esposizione al massimo 2, con il debito).

## 7. La lettura (scritta prima)
**A passa solo se sono vere tutte:**
1. rende più dello SPY (l'anno, composto) con discesa massima non peggiore;
2. contro la migliore da sola: rende di più con discesa non peggiore, oppure almeno quanto lei con discesa più piccola di almeno 5 punti;
3. contro le parti uguali, **vera e teorica**: guadagno l'anno più alto, guadagno rispetto alle oscillazioni oltre i contanti più alto, discesa non peggiore;
4. guadagno l'anno più alto della migliore portata alla stessa discesa;
5. due probabilità di battere lo SPY almeno 0,80 (come nella 224: `prova_001/esame.py` con `contanti=`, 3 versioni; e la serie differenza dallo SPY con lo sconto);
6. **esame intero** (`ricerca/giudizio.py`): **nessun anno in perdita** oltre gli interessi, t robusto da 3, probabilità da 0,80, netto positivo;
7. controlli, con 1, 2 e 6 (la parte degli anni) ancora veri in ognuno, applicati anche ai confronti: (a) ogni ordine dei fondi una seduta più tardi (la notte non si può ritardare); (b) spese doppie (scarto e tasse dei fondi doppi; notte con commissione doppia e 0,01% di scarto per lato); (c) tolte a tutti le 60 sedute consecutive in cui A ha guadagnato di più rispetto alle parti uguali vere;
8. il caso: 200 giri (seme 346) in cui i segnali di vix e feste dentro A scorrono in tondo, ognuno di un numero a caso di sedute (almeno 63), con conto224 e notte fermi: il guadagno rispetto alle oscillazioni di A è almeno al 95° percentile.

**Accanto, per ogni versione, strategia da sola, parti uguali e SPY**: anno per anno; **mesi in guadagno su cento** (mesi con almeno 10 sedute, composto) e il mese peggiore; A senza ciascuna delle quattro.
**B e C** si riportano con le condizioni 1-7 e **non prendono il posto di A**. Se A non batte le parti uguali lo si scrive chiaro; le parti uguali vere si possono proporre solo se passano 1, 5 e 6 (con 4 versioni contate). Se A non batte la migliore da sola, per A non c'è niente da aggiungere a quella.

## 8. Il 2025-2026
Si apre solo se A passa tutta la sezione 7 e backtest-auditor scrive PASS: una volta sola, solo A, stesso codice, dal 2/1/2025 all'ultimo mese intero disponibile.
**Deve succedere tutto**: più dello SPY con discesa non peggiore; più delle parti uguali vere; **2025 e 2026 tutti e due in guadagno** oltre gli interessi; guadagno rispetto alle oscillazioni almeno la metà di quello del 2018-2024. Mesi in guadagno su cento e confronto con la migliore da sola scelta sul 2018-2024 si riportano senza farne condizione.
**Non è un periodo pulito**: le quattro l'hanno già visto da sole (e chi scrive ne ha visto i numeri). Un esito buono non conferma niente; la conferma vera è in avanti, nel paper.

## 9. Cosa la fa fallire e cosa resta fuori
Una sola condizione falsa. Nessuna quota o tetto si ritocca dopo i risultati. Le più a rischio, dette prima: la 2 (la notte da sola scende poco) e la 6 (un solo anno sotto gli interessi basta).
Nessuna strategia si spegne o cambia; se un giorno A entrasse nel paper, entrerebbe accanto. Consegna: `calcolo_346.py`, `AMBIGUITA_346.md` (prima di ogni rendimento), `RISULTATI_346.md`, `varianti_346.csv`, serie in `risultati_346/`.

## 10. Un conto a mente (A, 10.000 $)
Una sera in cui conto224 ha SPY per 12.000 $, la regola sul VIX è dentro (10.000 $) e le feste sono in finestra (20.000 $): un terzo di ciascuna fa 14.000 $, oltre il tetto di 9.000 $: **si tengono 9.000 $ di fondi**.
La notte mette 25 titoli da 200 $ comprati e 25 venduti; con le quote intere circa 4.300 $ e 4.100 $.
Comprato 13.300 $, venduto 4.100 $: insieme 17.400 $ = 174% (sotto 200). Debito: 3.300 $ x 6,75% / 360 = **0,62 $ per quella notte**. All'apertura la notte si chiude e restano i 9.000 $ di fondi.
Una sera senza vix e senza feste: 4.000 $ di fondi, 8.300 $ comprati in tutto, niente debito, 1.700 $ rendono gli interessi.

## Nota della sessione (1° gennaio 2027, 14:20 UTC, nessuna versione né confronto insieme calcolati)
* **La parità della notte era scritta male, non il codice.** La seconda metà (sezione 4) confrontava due notti diverse: quella di questa prova (prezzi corretti, sole quote intere) e `serie_176.csv` (tavola com'era, frazioni, 0,01% di scarto per lato). Si corregge così: la parità si fa **a parità di tutto**, cioè a frazioni,
  senza filtro, sulla tavola com'è, con commissione e 0,01% per lato, contro `serie_176.csv`: somiglianza almeno 0,998 e scarto annuo entro 0,5 punti. Misurato prima di questa nota: 0,99994 e 0,18 punti (`risultati_346/diagnosi_parita.csv`), quindi torna.
* **Le versioni non cambiano**: prezzi corretti, quote intere, commissione, come nella sezione 4. I titoli troppo cari per la fetta sono sostituiti dai successivi in classifica (il metodo della sezione 4 vale sulla frase «non apribili» della sezione 1): si riporta quante volte succede.
* **Già visto adesso**, oltre alla sezione 0: la notte da sola in questo conto fa 22,0% l'anno nel 2018-2024, e 16,7% con 0,01% di scarto per lato in più. È molto sensibile alle spese: accanto a ogni numero di A e B si riporta anche quello con 0,01% per lato in più sulla notte. Non è una condizione nuova (il controllo 7b è già più severo), ma se
  A passa solo senza quel centesimo lo si scrive in cima.

## Nota della sessione (2 gennaio 2027, 16:08 UTC): la base nuova del proprietario, prima della revisione e prima di aprire il 2025-2026
Il proprietario, 2 gennaio 2027, in chat: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso di porta in paper demo [...] questa è la base di partenza» (`stock/VAULT.md`). Per questa prova vuol dire: nella condizione 6 bocciano gli anni **dal 2021** (il 2018, −1,1%, si scrive accanto); le condizioni 2 (contro la migliore da sola) e 7 (controlli) erano aggiunte da noi e da oggi informano, non fermano (`REGOLE_COMUNI.md` sezione 4, «nessun esame in più»). Così la versione A, com'è, va al revisore. Nessun numero e nessuna regola di A cambiano. **Il 2025-2026 resta quello della sezione 8, parola per parola**: si apre una volta sola, solo A, solo con il PASS. La decisione di rileggere è presa conoscendo i risultati del 2018-2024: va detto accanto a ogni numero.

## Seconda nota della sessione (2 gennaio 2027, dopo la revisione e prima di aprire il 2025-2026)
Il revisore ha scritto PASS sui numeri (`../revisioni/2027-01-02-prova-346.md`) e ha segnato che la nota qui sopra e la sezione 8 si contraddicono su **quando** si apre. Chiarito qui, prima di ogni numero del 2025-2026:
* **Quando**: si apre perché A rispetta la base del proprietario (nessun anno in perdita dal 2021, più dello SPY, discesa non peggiore), passa l'esame intero e ha il PASS; le condizioni 2 e 7 della sezione 7, non passate, informano (`REGOLE_COMUNI.md` sezione 4). Parole del proprietario: «se dal 2021 ad oggi zero anni in rosso di porta in paper demo» (2 gennaio 2027) e «se una strategia passa 2021 2024 apri in auto non chiudere» (30 dicembre 2026).
* **Che cosa deve succedere**: l'elenco della sezione 8 com'era: più dello SPY con discesa non peggiore; più delle parti uguali vere; 2025 e 2026 tutti e due in guadagno oltre gli interessi; guadagno rispetto alle oscillazioni almeno la metà di quello del 2018-2024.
* **Periodo**: dal 2/1/2025 al 30/11/2026 (ultimo mese intero dei dati in casa); accanto fino all'11/12/2026.
* **Accanto, obbligatoria**: la riga con 0,01% in più per lato sulla notte, con i suoi anni.
* Con 10.000 $ veri non si esegue (le aste chiedono 30.000 $): se passa, è solo paper.
