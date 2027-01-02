# Prova 356 — Vendere allo scoperto chi apre un programma per vendere azioni nuove a poco a poco in borsa, coperto con l'IWM

Scritta il 1° gennaio 2027 da strategy-scout-azioni, prima di ogni rendimento. Nessun prezzo successivo a un evento è stato guardato. **In fondo alla fila**: il conto a mente non arriva allo SPY senza un effetto grande.

## Perché dovrebbe funzionare
Con un programma di vendita «al prezzo di mercato» (in inglese «at-the-market») la società incarica una banca di vendere azioni nuove in borsa, un po' alla volta, per mesi. Chi vende conosce la società meglio di chi compra, sceglie lui quando vendere e vende
soprattutto quando il prezzo è alto. Dall'altra parte c'è chi compra senza sapere che sta comprando proprio dalla società. È un'offerta lunga, annunciata una volta sola e poi poco visibile.
Fonti:
* Loughran e Ritter, «The New Issues Puzzle», Journal of Finance, 1995: dopo le emissioni di azioni il titolo rende meno per anni. È lo studio di base; non riguarda questi programmi.
* Billett, Floros e Garfinkel, «At-the-Market Offerings», Journal of Financial and Quantitative Analysis, 2019 (https://www.biz.uiowa.edu/faculty/jgarfinkel/pubs/ATM.pdf): descrive chi usa i programmi. **Non** misura il rendimento dopo l'apertura: quella parte è idea nostra.

Parenti nel registro (solo il nome, la domanda è diversa): 257, 285, 308, 312, 324. Qui l'evento è l'apertura del programma e la domanda è che cosa succede nei mesi dopo.

## Dati e disponibilità (controllati il 1° gennaio 2027)
* Indici trimestrali della SEC (`https://www.sec.gov/Archives/edgar/full-index/AAAA/QTRn/form.idx`), righe `424B5`, e il testo di ogni deposito (`/Archives/...txt`). Gratuiti, il `robots.txt` di www.sec.gov non li vieta. La ricerca a testo intero della SEC (`efts.sec.gov`) **non si usa** (il suo `robots.txt` risponde 403).
* Settore: dall'intestazione del deposito («STANDARD INDUSTRIAL CLASSIFICATION»). `dati/sec_sic.csv` **non basta** (nel 2019 mancava a 60 programmi su 67).
* Prezzi: `dati/barre_tutte.parquet` con `dati/legame_tutte.parquet` (`attacca_serie()` di `serie_complete.py`), `o_a` e `c_a` passati a `correggi()` di `rettifiche.py`. IWM: `dati/yahoo_IWM.csv`. SPY: `dati/SPY.csv`.
* Quantità di scarico: circa 1.200 depositi per anno dopo i filtri di prezzo e settore contati prima della lettura, quindi circa 11.000 in nove anni (7-9 ore a una richiesta ogni 2-3 secondi). Si legge solo l'inizio di ogni file (400.000 caratteri).

## Universo
Azioni ordinarie americane con, alla seduta prima del deposito: prezzo non corretto almeno 5 $; media dei dollari scambiati nelle 20 sedute almeno 2 milioni. Fuori: settori 6000-6999 (banche, finanza, immobiliare quotato) e 4900-4999 (servizi pubblici), che emettono
azioni di continuo per mestiere; fondi; titoli di prova della borsa. Fuori le azioni che oggi Alpaca non fa vendere allo scoperto solo nella riga di informazione (il conto che decide le tiene, con il prestito al 3%).

## Segnale
Un deposito `424B5` è un «programma» se:
1. nei primi 25.000 caratteri di testo (tolti i marcatori) ci sono sia `at[- ]the[- ]market` sia `(sales|distribution) agreement`;
2. nei primi 8.000 c'è `common stock` o `common shares`, e nei primi 6.000 non c'è `liquidation preference` (titoli privilegiati).

È un programma **nuovo** se la stessa società non ha un altro deposito che soddisfa 1 e 2 nei 365 giorni prima (si guardano tutti i suoi 424B5, anche quelli che non passano i filtri di prezzo). Per il 2016 si leggono anche i depositi del 2015.
L'ora in cui è noto è quella di accettazione della SEC (quasi sempre dopo la chiusura).

### Correzione del segnale (2 gennaio 2027, della sessione, prima di ogni rendimento)
Il primo controllo a mano ha dato 15 casi giusti su 20 (ne servono 17): la lettura severa è quella giusta. Il filtro prendeva offerte con sottoscrittori che citano soltanto un programma, e accordi vecchi rimessi in un prospetto nuovo. Nessun
rendimento è stato guardato. Al segnale si aggiungono tre condizioni, tutte sui primi 8.000 caratteri di testo (gli stessi già scaricati; spazi ripetuti contati come uno; maiuscole indifferenti):
3. ci sono sia `at[- ]the[- ]market` sia `(sales|distribution) agreement` (il programma è detto in copertina, non solo citato più avanti);
4. non c'è né `underwriting discount` né `public offering price` (le due voci della tabella di un'offerta con sottoscrittori);
5. se dopo `(sales|distribution) agreement`, entro 250 caratteri e prima di un punto, c'è `dated` (o `dated as of`) con una data, quella data non è più vecchia di 90 giorni rispetto al deposito. Senza data il caso resta.
La condizione «nessun altro programma nei 365 giorni prima» resta com'era, con la definizione di programma delle condizioni 1 e 2. Il codice è `conta_filtro_corretto.py`.
Conteggio rifatto: **388 casi** (2016-2024: 18, 22, 16, 28, 86, 81, 44, 46, 47); i minimi restano 200 in tutto e 15 ogni anno. Serve un **nuovo controllo a mano su 20 casi mai letti** (seme 3562, senza i 20 già letti né i 10 del conteggio): almeno 17 giusti, lettura severa.
Se non ci sono, la prova si chiude come non misurabile e il filtro non si tocca più. Il conto a mente scende: il ricavato delle vendite allo scoperto non rende interessi, quindi circa 3% l'anno invece di 5%.

## Entrata, uscita, quote, spese
* Entrata: vendita allo scoperto alla chiusura (asta) della **seconda seduta dopo il giorno del deposito**, così il calo dell'annuncio è già passato. Se il titolo è sceso del 10% o più quel giorno o il giorno prima (regola SEC 201) il caso si salta.
* Insieme si compra IWM per lo stesso importo.
* Peso: 5% del conto per azione (più 5% di IWM), al massimo **19** posizioni (95% venduto e 95% comprato). A conto pieno i casi nuovi si saltano; a parità di giorno passa prima chi scambia più dollari. Allo scoperto solo quote intere (conto di partenza 10.000 $: 500 $ a posizione).
* Una volta al mese le due gambe tornano al peso scritto; fra un riporto e l'altro, sopra il 200% non si apre altro.
* Uscita: alla chiusura dopo le sedute della versione. Se il titolo esce dalla borsa o viene comprato, si chiude all'ultimo prezzo disponibile.
* Spese (`stock/README.md`): 0,05% per lato sul titolo e 0,02% sull'IWM (più prudente dello zero delle aste), tasse SEC e FINRA sulle vendite, prestito 3% l'anno sul valore vero, dividendi pagati sui venduti, debito e margine secondo la scheda.
  I contanti rendono l'interesse come in `prova_001/esame.py`.

## Versioni (tre, tutte in `varianti.csv`)
* **A (fissata)**: tenuta 126 sedute, coperta con IWM, senza SPY sotto.
* B: tenuta 63 sedute.
* C: SPY al 100% più la A a metà peso (2,5% per azione, gambe fino al 47,5% l'una).

## Casi contati (anno 2019 intero, tutti i filtri; 10 letti a mano)
* 1.364 depositi 424B5 di società con serie di prezzi, almeno 5 $ e 2 milioni al giorno (586 società); 67 programmi nuovi di azioni o privilegiati; tolti 33 di finanza, immobiliare e servizi pubblici e i privilegiati: **33 casi**, per trimestre 11, 6, 8, 8.
* 22 dei 33 sono farmaceutiche o ricerca medica. Prezzo mediano 13,1 $, scambi mediani 9,2 milioni al giorno.
* Posizioni aperte insieme nella seconda metà del 2019: con 126 sedute mediana 16, massimo 22; con 63 sedute mediana 8, massimo 11.
* 10 casi letti a mano (prima dei due filtri sui privilegiati e sul settore): 8 programmi nuovi veri di azioni ordinarie; 1 privilegiato (RILY: ora lo ferma il filtro 2); 1 immobiliare con un accordo del 2017 rimesso in un prospetto nuovo (INN: lo ferma il settore).
* Non contati: i programmi scritti solo dentro un `424B3` o dentro il modulo S-3 (restano fuori per regola).
* Minimo per andare avanti: almeno **200 casi** in 2016-2024 e almeno 15 in ogni anno. Con meno ci si ferma e lo si scrive.
* Controllo prima dei rendimenti: 20 casi a caso letti a mano, almeno 17 devono essere programmi nuovi di azioni ordinarie.

## Conto a mente
33 vendite l'anno × 5% del conto × calo rispetto all'IWM in sei mesi. Con 3,5% (metà del 7% l'anno degli studi sulle emissioni): 5,8%, meno il prestito (circa 2,4%) e le spese (0,2%), più l'interesse sui contanti (circa 2%): **circa 5% l'anno**, meno della borsa in un anno medio.
Per arrivare allo SPY serve un calo di circa l'8% in sei mesi: possibile sulle piccole farmaceutiche, non dimostrato.

## Anni di borsa in discesa
La A non tiene la borsa: vende società che devono finanziarsi e compra l'IWM. Quando la borsa scende forte quei titoli di solito scendono di più, quindi può guadagnare. Il rischio vero è l'opposto: rialzi violenti di farmaceutiche e titoli di moda (2020-2021).

## Lettura scritta prima
Sul 2016-2024, versione A:
1. rende più dello SPY degli stessi giorni con una discesa non peggiore;
2. le due probabilità di battere lo SPY sono almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=` e `n_versioni=3`, solo queste versioni);
3. esame intero (`giudizio.py`): nessun anno in perdita oltre gli interessi sui contanti, t robusto almeno 3, probabilità almeno 0,80;
4. segnale rimescolato: per ogni caso si prende a caso un'altra società dell'universo, stessi filtri e stessa data; il criterio del punto 1 passa al massimo 5 volte su 100.

Accanto, solo come informazione: prestito zero, prestito cinque volte più caro, senza i titoli oggi non facili da prestare, e soli farmaci contro il resto.

## 2025-2026
Si apre solo se passa tutto e il revisore dà PASS, con lo stesso codice. Per passare: la A rende più dello SPY degli stessi giorni con una discesa non peggiore, con guadagno netto positivo.

## Cosa la farebbe fallire
Calo dopo l'apertura troppo piccolo per prestito e spese; rialzi violenti di pochi titoli; prezzo già sceso fra il deposito e l'entrata; meno di 200 casi; il controllo a mano che non torna.

## Nota per chi calcola
Gli script del conteggio sono in `stock/ricerca/dati/p356/tmp/` (`indice.py`, `testi.py`, `settore.py`): servono solo a contare, non calcolano rendimenti. Il settore va letto dall'intestazione del deposito, non da `sec_sic.csv`.
