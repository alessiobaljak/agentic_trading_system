# Prova 362 — la quota del volume su Coinbase che cresce, fra le monete, a settimana (idea 405)

Scritta il 1° gennaio 2027 (strategy-scout), prima di ogni calcolo. Si scrive solo quello che cambia rispetto a `METODO_PROVE.md`.

## Fonte e perché
Il denaro americano al dettaglio entra dalle crypto quasi solo dalle borse regolate, prima fra tutte Coinbase. Se per una moneta la parte di volume fatta su Coinbase, rispetto a Binance, cresce, sta arrivando un compratore diverso, che arriva a ondate e lentamente. Chi paga: chi su Binance vende a quel compratore guardando solo i volumi di Binance. Chi è costretto: il residente americano, che su Binance non può operare.
Sfondo: Makarov e Schoar, «Trading and arbitrage in cryptocurrency markets», Journal of Financial Economics 135, 2020 (i mercati delle borse sono separati per paese), https://personal.lse.ac.uk/makarov1/index_files/CryptocurrencyMarkets.pdf. La quota di Coinbase come segnale è un'idea nostra: nessuno studio trovato.

## Parenti (solo nomi) e domanda diversa
Prove 72 e 87 (il premio di prezzo di Coinbase, sul Bitcoin e fra le monete), 105 (l'arrivo su Coinbase), 101 (volume del perpetuo contro volume a pronti su Binance), 114 (premio coreano). Qui si guarda **dove si fa il volume**, non a che prezzo né quando la moneta viene quotata.

## Dati e disponibilità
* Candele giornaliere di Coinbase, pubbliche e senza chiave: `https://api.exchange.coinbase.com/products/{SIGLA}-USD/candles?granularity=86400&start=…&end=…` (al massimo 300 giorni a richiesta, circa 6 richieste per moneta). Elenco: `/products`, coppie in USD. Prova fatta il 1° gennaio 2027: 183 sigle hanno dati fra ottobre 2020 e dicembre 2024, circa 1.100 richieste, pochi minuti. Si scaricano dal 1° luglio 2020 al 31 dicembre 2024, mai oltre.
* Il volume di Coinbase è in monete: in dollari = volume × chiusura del giorno.
* Abbinamento come al punto 27 del metodo: sigla senza `1000`, `1000000`, `1M`; si accetta se nei primi 7 giorni comuni il rapporto fra le chiusure (corretto per il multiplo) sta fra 0,9 e 1,1. Per le due monete rilanciate ogni colonna ha solo i suoi giorni.
* Binance: `lettori.giornaliere()` (volume in USDT del perpetuo, prezzi, funding).
* La candela del giorno d è nota alle 00:00 di d+1.
* Difetto da dire nel risultato: l'elenco dei prodotti di Coinbase è quello di oggi; una coppia tolta e cancellata dall'elenco non si vede.

## Universo
Come da metodo (le 100 più scambiate a ogni decisione). Entrano nel segnale solo le monete che hanno i dati di Coinbase.

## Segnale
Ogni lunedì, con i giorni fino alla domenica.
* q breve = somma di 7 giorni del volume di Coinbase in dollari, diviso (la stessa somma + la somma di 7 giorni del volume del perpetuo di Binance).
* q di prima = lo stesso sui 60 giorni precedenti ai 7.
* Segnale = ln(q breve) − ln(q di prima).
Servono tutti i 67 giorni con volume sopra zero su tutte e due le borse. Con meno di 25 monete con il segnale si resta in contanti.
Numeri: 7 giorni è il passo della decisione; 60 giorni è il «normale» di due mesi.

## Ordini: entrata, uscita, tipo di ordine, spese
Il lunedì all'apertura, a mercato, spese e funding come da metodo. Si tiene fino al lunedì dopo; si scambia la sola differenza.

## Quote, posti, copertura
Quinto più alto e quinto più basso (per difetto), pesi uguali. A: 50% del conto comprato e 50% venduto.

## Versioni (fisse)
* **A (principale)**: comprato il quinto con il segnale più alto, venduto il quinto più basso, finestre 7 e 60.
* **B**: comprato solo il quinto più alto (50%), venduto per lo stesso valore il Bitcoin (copertura, punto 28 del metodo), finestre 7 e 60.
* **C**: come A con finestre 28 e 90.

## Casi contati (solo conteggi, 2021-2024)
Monete con il segnale, mediana per anno: A e B 38, 56, 65, 53 (settimane con almeno 25: 46 su 52, 52, 52, 52); C 28, 53, 62, 52 (38, 52, 52, 52). Conteggio fatto senza il controllo del rapporto dei prezzi: può scendere. Monete-settimana in posizione per A, per anno: circa 650, 1.150, 1.300, 1.100: nessun anno con pochi casi.

## Esame
Come da metodo. 2018-2020: non si fanno (serve il volume del perpetuo).

## Controlli scritti prima (informano, non bloccano)
Il controllo a caso (200 estrazioni, seme 362: stesse monete ammesse, stesso numero per lato, scelte a caso); il risultato dei due lati separati; senza i cinque giorni migliori; il ritardo di un'ora.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo (punto 12).

## Che cosa la farebbe fallire
Volume di Coinbase che segue il prezzo già salito; Binance che cambia il proprio volume (commissioni azzerate su alcune coppie) più di quanto cambi Coinbase; un anno in perdita.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Abbinamento**: vale la mediana del rapporto nei primi 7 giorni comuni (volume sopra zero su tutte e due le borse), colonna per colonna; nessun controllo dopo.
2. **Universo delle 100**: con i giorni fino alla domenica compresa (decisione settimanale).
3. **B con il Bitcoin fra le comprate**: una posizione sola sul Bitcoin, quota comprata meno la copertura di tutte le monete comprate; spese e minimi sulla differenza netta, passo 0,001.
4. Una moneta in posizione che il lunedì non ha più il segnale si chiude.
5. **Controllo a caso in B**: si estrae solo il lato comprato, la copertura resta. I «due lati» di B sono le monete comprate e il Bitcoin venduto.
6. **IOTX**: il suo prezzo su Coinbase si stacca da Binance per 528 giorni (fino a 2,9 volte). Resta, come dice la regola; si aggiunge un controllo che informa: le tre versioni senza IOTX.
7. Conteggi rifatti con i dati veri: 183 sigle con dati, 178 colonne; monete con il segnale e settimane come nelle regole.
