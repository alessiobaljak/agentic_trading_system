# Prova 337 — le monete adolescenti: vendere chi è quotato da sei mesi a due anni, comprare le veterane (idea 386)

Regole scritte da strategy-scout il 30 dicembre 2026 (giro delle 20:17), **prima di ogni calcolo di rendimento**. Scritte senza vedere risultati di altre prove.

## La fonte e il perché
Ritter, «The Long-Run Performance of Initial Public Offerings», Journal of Finance 1991: i titoli appena quotati rendono meno di quelli maturi per anni, non per settimane. Sulle crypto: GSR, «Beyond Low Float, High FDV»
(gsr.io/insights/beyond-low-float-high-fdv-what-better-token-launches-look-like, oltre 2.300 quotazioni, compresi i gettoni tolti): a un anno la moneta nuova ha di solito perso molto, di più quando circolava poco all'inizio.
Chi paga: chi compra il nome nuovo, mentre squadra e primi finanziatori ricevono per mesi i gettoni bloccati e li vendono. Parenti (solo nomi): prove 18, 30, 59, 74, 91, 131.
La domanda diversa: la finestra **dal settimo mese alla fine del secondo anno** (dopo la febbre della quotazione), contro le monete con più di due anni, ogni settimana.

## I dati
* `research.programma7.pannello_pieno.sviluppo()` (perpetui, funding), solo fino al 31 dicembre 2024.
* **Da scaricare** (lo fa la sessione principale): il primo giorno a pronti di ogni moneta del pannello su Binance, coppie in USDT, BUSD e BTC (archivio data.binance.vision, primo file giornaliero di ogni
  coppia), in `research/programma7/eta_monete_binance.csv` (moneta, primo giorno). Serve perché il pannello parte dal 2020 e il contratto spesso nasce anni dopo la moneta.
* Secondo controllo 2019-2020: coppie a pronti in Bitcoin (`trecentotrentaduesima.py`).

## Universo ed età
Ogni lunedì le 100 monete con il volume mediano in dollari più alto dei 30 giorni prima, con almeno 90 giorni di prezzi, senza stablecoin, contratti che non sono monete, Bitcoin.
**Età** = giorni dal primo prezzo su Binance, il più vecchio fra pronti e contratto (i contratti «1000...» contano con la moneta sotto; una moneta rilanciata con un gettone nuovo riparte da zero).
* **Adolescenti**: età da 181 a 730 giorni. **Veterane**: oltre 730 giorni. Meno di 181: fuori.

## Le varianti (tre, fisse, tutte riportate)
* **A** (la principale): vendute tutte le adolescenti, comprate tutte le veterane, metà capitale per lato, parti uguali dentro il lato, peso massimo 10% per moneta.
* **B**: come A, con i due lati scalati perché abbiano lo stesso beta verso il Bitcoin (90 giorni prima), lordo sempre 1.
* **C**: vendute le adolescenti, comprato il Bitcoin per lo stesso valore (lo studio misura contro il mercato; niente veterane).

## Conto, esecuzione, costi
* Entrate e uscite all'apertura del lunedì (00:00 UTC), a mercato; si scambia solo la differenza, con banda: una posizione si ritocca se si è scostata di oltre un quarto dal peso voluto.
* Conto da 1.000 USDT, lordo 1. Minimi veri di Binance, quantità in giù; sotto il minimo si salta e si conta.
* Commissione 0,05%, scarto 0,01% su Bitcoin, Ether e SOL e 0,02% sulle altre, funding vero.
* Moneta tolta dal listino: chiusa all'ultimo prezzo disponibile. Se un lato ha meno di 10 monete, quella settimana si sta in contanti.

## Periodo
Dal 4 gennaio 2021 al 31 dicembre 2024. Il 2025-2026 resta chiuso.

## Casi (conteggio dello scout, incompleto)
Con l'età presa dal solo pannello dei contratti: adolescenti (mediana dei lunedì) 68 nel 2022, 27 nel 2023, 37 nel 2024. Il 2021 non si può contare senza la tabella delle date a pronti.
Prima dei rendimenti strategy-researcher conta per anno adolescenti e veterane con la tabella e scrive le settimane in contanti.

## Controlli scritti prima (non sono varianti)
1. **Età a caso**: la A con gli adolescenti sostituiti ogni lunedì da altrettante monete estratte dall'universo (100 estrazioni, seme 337). Si riporta dove cade la A fra le 100.
2. **Una settimana di ritardo** nel segnale.
3. Le dieci settimane peggiori; cosa fa il lato venduto quando le monete piccole salgono tutte e quando scende tutto il mercato; la moneta venduta peggiore in una settimana; discesa massima.
4. Quanto del netto viene dal funding.
5. **Luglio 2019 - dicembre 2020** a pronti (prima non esistono veterane su Binance): varianti A e C con le coppie in Bitcoin, funding zero, somma e composto.

## L'esame
`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` di `research/programma6/asticella.py`: netto positivo, ogni anno positivo, t robusto da 3, probabilità da 0,80 sulla sola serie.
**Come compagna**, anche: 80% base e 20% variante ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `trecentocinquesima.py`, basi lette come in `trecentodiciottesima.py`.
Verso il periodo chiuso solo se il controllo 2019-2020 (composto) è positivo.

## Cosa si consegna
Codice `trecentotrentasettesima.py`, `RISULTATI_TRECENTOTRENTASETTESIMA.md` (le tre varianti anno per anno come da `METODO_PROVE.md` punto 4, i cinque controlli), righe in `research/trials/`.

## Il periodo chiuso (criterio scritto prima)
Solo dopo esame e revisione: stesso codice sul 2025-2026 una volta sola; passa con netto composto positivo, Sharpe almeno la metà di quello dello sviluppo e discesa non oltre 1,5 volte. Solo allora il paper.

## Aggiunto dalla sessione principale prima di ogni calcolo
* **Capitale** composto, 1.000 USDT all'inizio di ognuno dei due periodi (sviluppo e anni vecchi). «Positivo» negli anni vecchi e nel periodo chiuso vuol dire conto composto.
* **I tre gruppi di settimane** della compagna: F5 sotto −5%, da −5% a sotto 0, da 0 in su, con la serie settimanale della base F5. Se nel primo gruppo la strategia non guadagna in media, come compagna è un no; da sola resta l'esame in vigore.
* Verso il periodo chiuso va **una variante sola**: quella che passa con il guadagno di Sharpe più alto (o lo Sharpe più alto, se passa solo da sola), dopo il PASS del revisore. Come compagna, nel 2025-2026 la miscela deve anche battere in Sharpe la base da sola e la base con il 20% di Bitcoin.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Età** = lunedì di entrata meno il primo giorno fra pronti e contratto su Binance (le altre borse non contano); «1000...» come la moneta sotto; le coppie a pronti «1000SATS» e simili usano la data del contratto.
2. **Gettoni nuovi**: LUNA2 dal 31 maggio 2022; LUNA e 1000LUNC tengono la data vecchia. BNX, TLM e gli altri `_prima_del_` sono la stessa moneta: età non azzerata.
3. **Cambi di nome dello stesso progetto**, età vecchia: BCH dal 17 agosto 2017, AAVE da LEND (12 dicembre 2017), EGLD da ERD (4 luglio 2019), BSV da BCHSV (16 novembre 2018), POL da MATIC, RENDER da RNDR, KAIA da KLAY, G da GAL, VIC da TOMO, COMBO da COCOS, BTTC da BTT.
4. **Universo**: dati fino alla candela di domenica, almeno 90 giorni di prezzi del contratto; fuori Bitcoin, stabili, `non_monete` ed ETHBTC; le 100 per volume, o tutte se meno. Moneta tolta: ultima chiusura.
5. **Tetto del 10%**: non scatta mai; non vale per il Bitcoin al 50% della C. **Banda**: scarto oltre un quarto del peso voluto; entrate e uscite sempre.
6. **Minimi** dal file dei filtri; per le monete tolte che nel file non ci sono, 5 USDT e nessun passo. Sotto il minimo si salta e si conta; le chiusure si eseguono sempre; lo squilibrio fra i lati che ne nasce si riporta.
7. **Beta** (B): media del lato dei beta a 90 rendimenti giornalieri; meno di 60 rendimenti = 1; lato venduto = beta comprato / somma dei due; se il beta di un lato è zero o meno, metà e metà.
8. **Settimane**: 208, lunedì dal 4 gennaio 2021 al 23 dicembre 2024, ultima uscita il 30 dicembre; serie = guadagno diviso il conto di inizio settimana. **Ritardo**: la lista del lunedì prima.
9. **Controllo a caso**: ogni lunedì si rimescolano le etichette di età fra le monete dell'universo, stessi numeri, seme 337, 100 volte.
10. **Anni vecchi**: 78 lunedì dal 1° luglio 2019 al 21 dicembre 2020; la A in contanti 11 settimane, attiva dal 16 settembre 2019.
11. **Casi**, mediana (minimo) di adolescenti / veterane: 2021 45 (11) / 43 (31); 2022 45 (25) / 53 (46); 2023 20 (15) / 76 (73); 2024 22 (15) / 64 (53); nessuna settimana in contanti.
