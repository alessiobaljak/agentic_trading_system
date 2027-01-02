# Prova 362: comprare dopo che la società ha fissato il prezzo di un'offerta di azioni nuove

Scritta il 2 gennaio 2027 da chi cerca le idee, prima di ogni calcolo. Nessun rendimento è stato guardato.

**Da sapere prima di tutto**
* **Dello studio ho letto solo il riassunto** (l'articolo intero non è raggiungibile).
* **Va in fondo alla fila.** Il numero dello studio da solo non basta a battere la borsa (vedi «Conto a mente»).
* **La lettura a mano di 10 casi accettati non è stata fatta**: il controllo delle prove indipendenti ha fermato il comando e non è stato rifatto per altra via. È il primo passo di chi calcola, prima di ogni rendimento (sotto, «Controlli prima del calcolo»).

## Perché dovrebbe funzionare
Quando una società vende azioni nuove tutte insieme, il prezzo viene spinto in basso da chi deve fare posto e da chi vende prima per ricomprare nell'offerta. La spinta non dice nulla sul valore e, finita l'offerta, torna indietro. Chi paga: la società, che incassa meno, e chi ha venduto di fretta.

Fonte: Matthew T. Gustafson, «Price Pressure and Overnight Seasoned Equity Offerings», Journal of Financial and Quantitative Analysis, vol. 53, n. 2, 2018, pagine 837-866.
Dal riassunto: nelle offerte annunciate giorni prima del prezzo c'è un calo del 2,5% che torna indietro in 7 giorni; il ritorno cresce con la grandezza dell'offerta e con il calo di prima; nelle offerte fatte in una notte (75 su 100 nel 2009-2014) il ritorno è «meno positivo», **senza un numero**.

Parenti (domanda diversa): 190 e 226 (vende un grande socio, la società non riceve soldi; qui le azioni sono nuove e vende la società), 220 (obbligazioni convertibili), 312 (vendita in giornata).

## Dati (gratuiti, provati con richieste vere il 2 gennaio 2027)
* Indici della SEC `https://www.sec.gov/Archives/edgar/full-index/AAAA/QTRn/master.idx`, dal quarto trimestre 2015.
* Testo dei depositi `https://www.sec.gov/Archives/<file>.txt`: contiene l'ora di accettazione (ora di New York) e il prospetto.
* Prezzi e società: `stock/ricerca/dati/barre_tutte.parquet` e `legame_tutte.parquet` (`attacca_serie`), con `correggi()` di `rettifiche.py` e i difetti scritti in `stock/README.md`. IWM: barre e aste di Alpaca.
* La SEC risponde 429 se le richieste di tutti insieme sono troppe: il 2 gennaio ha retto circa una richiesta ogni 4 secondi. Per 2016-2024 servono circa 8.000 documenti (ore di scarico).
* Codice già scritto per il conteggio, da riusare: `stock/ricerca/dati/p362/tmp/` (`indice.py`, `filtra.py`, `scarica.py`, `classifica.py`, `sec.py`).

## Universo e casi
Un caso è una **coppia di prospetti della stessa società** (stesso numero SEC):
1. il **secondo** è un modulo 424B5;
2. il **primo** è il più recente modulo 424B5, 424B2 o 424B4 depositato da 1 a 20 giorni di calendario prima; si tiene la coppia solo se questo è 424B5 oppure 424B2;
3. si salta la società con più di 150 moduli 424B2, 424B4 e 424B5 nei 365 giorni prima del primo prospetto (banche che emettono obbligazioni strutturate).

**Prezzo e scambi**, con le sedute prima del giorno di deposito del primo prospetto: chiusura vera dell'ultima seduta di almeno 5 $; mediana dei dollari scambiati nelle ultime 21 sedute (almeno 15 presenti) di almeno 2 milioni; ultima barra non più vecchia di 10 giorni. Con più classi di azioni si prende la più scambiata. Fondi quotati esclusi.

**La copertina** di un prospetto: il testo ripulito del documento principale, minuscolo, dalla prima comparsa (fra il carattere 800 e il 12.000) di «prospectus supplement» oppure «filed pursuant to» oppure «424(b», per 5.000 caratteri; se non c'è, dal carattere 1.500.

**Filtri di parole.** Il caso resta se sono vere TUTTE queste condizioni:
1. il primo prospetto ha «subject to completion» nei primi 9.000 caratteri;
2. il secondo NON ha «subject to completion» nei primi 9.000 caratteri;
3. nei primi 3.500 caratteri della copertina NON c'è, né nel primo né nel secondo, `at[- ]the[- ]market` oppure `sales agreement` oppure `equity distribution agreement` oppure `distribution agency agreement`;
4. nei primi 1.800 della copertina del secondo NON c'è `notes due` oppure `senior notes` oppure `subordinated notes` oppure `debentures` oppure `depositary shares` oppure `% series` oppure `preferred (stock o shares)` seguito entro 40 caratteri senza punti da `liquidation` oppure `mortgage bonds`;
5. nei primi 2.500 della copertina del secondo c'è `shares (of) (our) (class a/b/c) common stock` oppure `... ordinary shares` oppure `... common shares`, oppure `(class a/b/c) common stock offered`, oppure un numero di almeno 5 cifre seguito da `common shares` oppure `ordinary shares` (l'espressione esatta è `AZIONI` in `classifica.py`);
6. nei primi 3.500 della copertina del secondo NON c'è `registered direct` oppure `placement agent` oppure `best efforts` (anche con il trattino) oppure `rights offering` oppure `subscription rights` oppure `exchange offer`;
7. nei primi 2.000 della copertina del secondo NON c'è `accompanying warrants to purchase` oppure `and warrants to purchase` (anche con «series x») oppure `common units` oppure `units, each consisting`;
8. nei primi 40.000 caratteri del secondo c'è `underwrit`;
9. nei primi 3.000 della copertina del secondo c'è un prezzo in dollari con i centesimi.

**Giorno del prezzo (P)**: l'ultima data scritta per esteso in inglese (mese, giorno, anno) nella copertina del secondo che sta fra il giorno prima del deposito del primo e il giorno di accettazione del secondo, senza contare le date precedute entro 60 caratteri da «on or about» (sono le consegne). Se non c'è, il caso si salta.

**Annuncio**: ora di accettazione del primo. **s1**: la prima seduta che scambia dopo l'annuncio (se è alle 16:00 o dopo, la seduta successiva). Si salta il caso con più di 10 sedute fra s1 e P. Due casi della stessa società con la stessa entrata contano uno.

## Segnale, entrata, uscita, quote
* **Segnale noto** quando il secondo prospetto è accettato (e dopo P).
* **Entrata**: asta di chiusura della prima seduta che viene dopo P e in cui il secondo prospetto risulta accettato entro le 15:30. Ordine `cls`.
* **Uscita**: asta di chiusura della **7ª seduta dopo l'entrata**. Nessuno stop. Se il titolo sparisce, l'ultimo prezzo disponibile.
* **Copertura**: all'entrata si vende allo scoperto lo stesso importo di IWM, si ricompra all'uscita.
* **Quote**: 20% del conto per posizione, al massimo 5 aperte; se sono piene il nuovo caso si salta (si scrive quanti). Più casi lo stesso giorno: prima quello con più dollari scambiati. Comprato e venduto insieme restano dentro il 200%; una volta al mese le due gambe tornano al peso. Quote intere.
* **Spese** (`stock/README.md`): aste a scarto 0, 0,0043 $ per azione per lato, tasse sulle vendite, prestito dell'IWM 3% l'anno, cedole pagate da chi è venduto. Accanto, solo come informazione: 0,05% per lato sulle azioni.
* Conto di partenza 10.000 $: 2.000 $ a posizione, prezzo mediano dei casi 26,5 $, quindi in pratica tutte si aprono; il ricercatore scrive quante no e quanto è coperta davvero la gamba dell'IWM.

## Versioni (due)
* **A (fissata)**: tutti i casi.
* **B**: solo i casi in cui la chiusura corretta di P è almeno il 5% sotto la chiusura dell'ultima seduta prima di s1.

Solo come informazione (non è una versione, non decide niente): quanti casi e che rendimento hanno le offerte con almeno una seduta fra s1 e P (il caso dello studio).

## Casi contati (2019, anno intero, con tutti i filtri sopra)
* Coppie candidate 1.168; dopo forma, prezzo e scambi 480.
* **Casi: 152, di 134 società**; per trimestre 40, 43, 32, 37; mediana degli scambi 13 milioni di dollari al giorno; mediana del prezzo 26,5 $.
* **Con almeno una seduta fra s1 e P: solo 9.** Gli altri 143 sono offerte di una notte.
* Sedute fra P e l'entrata: 1 in 11 casi, 2 in 100, 3 in 40, 5 in 1. Si entra tardi: una parte del ritorno può essere già passata.
* Calo di almeno il 5% (versione B): 33.
* Posizioni aperte insieme: media 4, massimo 14, 17 sedute senza nessuna.
* Il filtro di grandezza «5 $ e 2 milioni» e il resto sono contati solo sul 2019; gli altri anni no.
* **Minimo di casi**: in media almeno 100 l'anno nel 2016-2024 e mai meno di 50 in un anno; se no la prova è bocciata.

## Conto a mente
152 casi l'anno per il 20% del conto = circa 30 volte il conto. Per fare il 14,5% l'anno di una borsa media serve, netto, **circa 0,5% per caso in 7 sedute**, copertura compresa (circa 0,6% lordo con prestito e commissioni).
Il numero dello studio (2,5%) vale solo per le offerte di più giorni, 9 casi su 152: da solo dà in media 0,15% per caso, cioè **circa 4-5% l'anno: non arriva**. Arriva solo se anche le offerte di una notte rendono in media circa 0,5% o più, e lo studio non dà il numero. Per questo è in fondo alla fila.

**Coerenza con l'esame**: sotto non c'è borsa comprata (IWM venduto per lo stesso importo), quindi un anno di borsa in forte calo può chiudere in guadagno se il ritorno dopo le offerte c'è anche allora, più gli interessi sui contanti.

## Controlli prima del calcolo (senza rendimenti)
1. Leggere a mano 10 casi accettati presi a caso (seme 7; l'elenco del 2019 è in `stock/ricerca/dati/p362/tmp/dieci.csv`): azioni ordinarie nuove vendute dalla società, banche che comprano, P giusto, serie di prezzi giusta. Se più di 2 su 10 sono sbagliati, si corregge il filtro nella lettura più ovvia e si scrive in `AMBIGUITA.md`, prima di ogni rendimento; se cambia la domanda, ci si ferma.
2. Contare i casi di ogni anno 2016-2024 e confrontarli con il minimo.
3. Contare le offerte in cui vende anche o solo un socio (entrano nei casi se passano i filtri): si scrive quante.

## Lettura scritta prima
Sul 2016-2024, versione A:
* criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa non peggiore;
* le due probabilità di battere lo SPY almeno 0,80 (`stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=2`);
* segnale rimescolato, 1.000 giri: stessi giorni di entrata e stesso numero di casi, società presa a caso fra quelle con lo stesso filtro di prezzo e scambi; il criterio (più dello SPY con discesa non peggiore) deve passare al massimo in 5 giri su 100;
* **esame intero obbligatorio** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (guadagno oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80.

**2025-2026** (solo se passa tutto e il revisore dà PASS), stesso codice: più dello SPY degli stessi giorni con discesa non peggiore, rendimento netto positivo, Sharpe almeno metà di quello di sviluppo, discesa non oltre 1,5 volte.

**Cosa la farebbe fallire**: rendimento medio dei casi coperti sotto 0,5%; meno casi del minimo; un anno in perdita; guadagno fatto da pochi casi (si scrive il risultato senza i 10 migliori).
