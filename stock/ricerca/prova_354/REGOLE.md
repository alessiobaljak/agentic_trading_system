# Prova 354 — Vendere le matricole rimaste sotto il prezzo di collocamento, quando le banche smettono di sostenerle

Scritta il 1° gennaio 2027, prima di ogni rendimento. Priorità: **in fondo alla fila** (vedi «Conto a mente»).

## Perché dovrebbe funzionare
Nei primi giorni di una quotazione le banche del collocamento possono comprare in borsa, al prezzo di collocamento o sotto, per non far scendere il titolo (in inglese «price stabilization»). È un compratore che paga più del dovuto e che dura poco: quando si ritira, il prezzo scende. Dall'altra parte perde chi ha comprato a quel prezzo sostenuto.

**Fonte**: Kathleen Weiss Hanley, A. Arun Kumar, Paul J. Seguin, «Price stabilization in the market for new issues», Journal of Financial Economics 34 (1993), 177-197 (https://business.lehigh.edu/sites/default/files/2019-08/6%20hanley_kumar_seguin_jfe_1993.pdf). 1.523 quotazioni sul Nasdaq, 1982-1987. Fra la 10ª e la 20ª seduta: -1,50% (t -2,35) per chi alla 10ª era oltre il 3% sotto il collocamento, -3,05% (t -4,02) per chi era fra il 3% sotto e il collocamento; nessun calo per chi era sopra.
Limiti: dati vecchi, solo Nasdaq, prezzi a metà fra denaro e lettera; gli stessi autori scrivono che nei primi giorni vendere allo scoperto era poco praticabile.

**Parenti**: 7 (quotazioni nuove vendute allo scoperto), 114 (fine del silenzio), 138 (scadenza del blocco). Domanda diversa: conta solo se il titolo è rimasto sotto il prezzo di collocamento nel momento in cui il sostegno finisce.

## Dati e disponibilità (gratuiti, provati il 1° gennaio 2027)
* **Debutti e prezzo di collocamento**: prospetti 424B4 della SEC. Indice `Archives/edgar/full-index/ANNO/QTRn/form.idx`, testo del deposito; `robots.txt` di sec.gov permette questi indirizzi.
* **Prezzi**: `ricerca/dati/barre_tutte.parquet`. La serie si prende dal simbolo scritto in copertina del prospetto («under the symbol …»); chi non è nel file (il file chiede due mesi sopra 0,5 milioni al giorno, quindi esclude chi è sparito subito) si scarica da Alpaca con `asof`. Quanti ne mancano si scrive.
* Strumento di conteggio: `ricerca/dati/p354/tmp/conta.py`.

## Universo
Quotazioni iniziali 2016-2024 con tutte queste condizioni:
1. prima 424B4 della società nell'anno con «initial public offering» in copertina;
2. la serie di prezzi comincia fra 4 giorni prima e 7 giorni dopo il deposito;
3. niente società veicolo («blank check»), fondi chiusi o società di investimento («closed-end», «business development company»);
4. prezzo di collocamento delle **azioni ordinarie o certificati esteri** almeno 8 $. Se la copertina offre anche un altro titolo (unità, privilegiate) vale il prezzo delle azioni ordinarie; se la chiusura del primo giorno diviso il prezzo letto è sotto 0,4 o sopra 5, il prezzo si rilegge a mano;
5. mediana degli scambi delle sedute 1-10 almeno 2 milioni di dollari.

## Segnale e ora in cui è noto
Alla chiusura della **10ª seduta** (la prima di borsa è la 1ª): chiusura grezza della 10ª seduta minore o uguale al prezzo di collocamento.

## Entrata, uscita, quote
* Vendita allo scoperto all'asta d'apertura dell'11ª seduta; ricompra all'asta di chiusura della 20ª.
* Quota: 18% del conto per titolo, al massimo 5 posizioni insieme (90%). Se arrivano più segnali di quanti posti liberi, entrano i più scambiati.
* Copertura: comprato IWM per la stessa somma, alle stesse aste. Contanti restanti agli interessi.
* Comprato più venduto mai oltre il 200%: se alla chiusura lo supera, all'asta d'apertura dopo si riducono tutte e due le gambe.
* Regola SEC 201: se il titolo è sceso del 10% il giorno prima o nella 10ª seduta, la vendita si salta.
* Con 10.000 $ ogni posizione vale circa 1.800 $: quote intere, si scrive quanto è venduta davvero la gamba.
* Il titolo senza prezzo alla 20ª seduta si ricompra all'ultimo prezzo vero (barre a volume zero tolte).

## Spese
Come `stock/README.md`: aste senza scarto, tassa SEC e FINRA sulle vendite, 0,0043 $ per azione per lato, prestito 3% l'anno sul valore vero, dividendi a carico di chi è venduto. Accanto, solo come informazione: prestito zero, prestito 15%, la stessa versione senza i titoli che oggi Alpaca non presta facilmente, e la stessa con entrata a mercato all'apertura (0,05% per lato). Se una di queste cambia l'esito si scrive in cima.

## Versioni (tre)
* **A (fissata)**: come sopra.
* **B**: solo chiusura della 10ª seduta fra 0,90 e 1,00 volte il collocamento.
* **C**: segnale alla chiusura della 20ª seduta (i 30 giorni dell'opzione delle banche), vendita alla 21ª, ricompra alla 30ª.

## Conteggio dei casi (2019 intero, senza rendimenti della regola)
412 prospetti 424B4, 348 società; 149 con serie che debutta al deposito; 135 con prezzo letto, non veicoli e non fondi; 124 da 8 $ in su; 86 con scambi da 2 milioni; **21 con la 10ª chiusura non sopra il collocamento** (16 fra 0,80 e 1,00; 3 fra 0,97 e 1,00). Dopo la correzione di CHNG i casi sono 20.
**10 letti a mano** (copertina del prospetto): NFE 14,00, DTIL 16,00, MEC 17,00, GOTU 10,50, DOYU 11,50, SNDL 13,00, SDC 23,00, VIR 20,00, SPT 17,00 giusti; **CHNG sbagliato** (letti 50 $, il prezzo delle unità; le azioni ordinarie erano a 13 $), da qui la condizione 4.
Negli anni con poche quotazioni (2016, 2022, 2023) i casi saranno meno.
**Minimo**: 100 casi sul 2016-2024 per la versione fissata; sotto, la prova si dice non giudicabile. Si riporta il numero per anno.

## Conto a mente
20 operazioni l'anno × circa 2,9% netto (il 3,05% dello studio meno le spese; il gruppo più sotto dà solo 1,5%) × 18% del conto = circa **10% l'anno**, più circa 2% di interessi. Arriva allo SPY di un anno medio solo se l'effetto è ancora quello del 1982-1987; con la metà no. Probabilità di passare l'esame intero: bassa, circa 1 su 20 (giudizio mio: studio vecchio, pochi casi l'anno, titoli difficili da prestare). Per questo va in fondo alla fila.

**Anno di borsa in forte calo**: la versione fissata non ha borsa sotto (venduto e IWM si compensano); guadagna se le matricole deboli scendono più delle piccole società.

## Lettura, scritta prima
Passa la versione A solo se **tutte**:
1. rende più dello SPY degli stessi giorni con una discesa non peggiore;
2. le due probabilità di battere lo SPY sono almeno 0,80 (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` e `n_versioni=3`);
3. segnale rimescolato (ogni anno lo stesso numero di vendite estratto fra tutti i debutti che passano l'universo, 1.000 giri): il criterio del punto 1 passa al massimo 5 volte su 100;
4. esame intero di `ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto almeno 3, probabilità almeno 0,80.
Si riporta anche il guadagno della gamba venduta contro IWM per i titoli sopra il collocamento (informazione: lo studio si aspetta niente).

## Nel 2025-2026 (solo se passa e il revisore dà PASS)
Stesso codice, versione A: più dello SPY degli stessi giorni con discesa non peggiore, e almeno 20 casi.

## Cosa la farebbe fallire
Calo dopo la 10ª seduta sparito o più piccolo delle spese; pochi casi; rimbalzi violenti sui titoli con poche azioni in circolazione; titoli non prestabili nella realtà.
