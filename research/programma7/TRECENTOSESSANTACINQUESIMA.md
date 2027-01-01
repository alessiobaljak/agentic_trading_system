# Prova 365 — le monete piccole comprate con Bitcoin: la quota del volume nelle coppie in Bitcoin (idea 372)

Scritta il 1° gennaio 2027 (strategy-scout), prima di ogni calcolo. Si scrive solo quello che cambia rispetto a `METODO_PROVE.md`.

## Fonte e perché
Chi compra una moneta piccola pagando in Bitcoin ha già Bitcoin: è del mestiere e ci sta da tempo, diverso da chi arriva con dollari. Se per una moneta la parte di volume fatta nella coppia in Bitcoin cresce, quel pubblico sta entrando. Chi paga: chi gli vende guardando solo la coppia in dollari. È un'idea nostra, senza studio trovato; il dato (il volume delle coppie in Bitcoin dal 2021) non è mai stato usato nella ricerca. Il verso (si compra dove la quota cresce) è fissato qui.

## Parenti (solo nomi) e domanda diversa
Prova 332 (coppie in Bitcoin, 2018-2020, per i prezzi), 346 (ordini sulle coppie), 101 e 20 (volume a pronti contro perpetuo). Qui si guarda **con quale moneta si paga**.

## Dati e disponibilità
* Candele giornaliere delle coppie a pronti in Bitcoin: `https://data-api.binance.vision/api/v3/klines?symbol={SIGLA}BTC&interval=1d` (al massimo 1.000 giorni a richiesta, 2 richieste per moneta). Prova fatta il 1° gennaio 2027: 294 sigle hanno dati. Dal 1° luglio 2020 al 31 dicembre 2024, mai oltre.
* Volume in dollari = volume in Bitcoin (ottavo campo) × chiusura di BTCUSDT dello stesso giorno.
* Abbinamento come al punto 27 del metodo.
* Perpetuo: `lettori.giornaliere()`.
* La candela del giorno d è nota alle 00:00 di d+1. Coppia tolta dal listino: niente volume, la moneta esce dal segnale.

## Universo
Le monete dal 31° al 100° posto della classifica del metodo a ogni decisione (le «piccole»), senza Bitcoin.

## Segnale
Ogni lunedì, con i giorni fino alla domenica.
* q breve = somma di 7 giorni del volume della coppia in Bitcoin in dollari, diviso (la stessa somma + la somma di 7 giorni del volume del perpetuo).
* q di prima = lo stesso sui 60 giorni precedenti ai 7.
* Segnale = ln(q breve) − ln(q di prima).
Servono tutti i 67 giorni con volume sopra zero sui due mercati. Con meno di 25 monete con il segnale si resta in contanti.

## Ordini: entrata, uscita, tipo di ordine, spese
Il lunedì all'apertura, a mercato, sui perpetui; spese e funding come da metodo. Si scambia la sola differenza.

## Quote, posti, copertura
Quinto più alto e quinto più basso (per difetto), pesi uguali; 50% del conto per lato.

## Versioni (fisse)
* **A (principale)**: comprato il quinto più alto, venduto il quinto più basso, finestre 7 e 60.
* **B**: comprato solo il quinto più alto (50%), venduto il Bitcoin per lo stesso valore, finestre 7 e 60.
* **C**: come A con finestre 28 e 90.

## Casi contati (solo conteggi, 2021-2024)
Monete con il segnale, mediana per anno: A e B 63, 65, 62, 53 (tutte le settimane con almeno 25); C 56, 63, 59, 49 (48 su 52 nel 2021, poi tutte). Più di 900 monete-settimana in posizione l'anno: nessun anno con pochi casi.

## Esame
Come da metodo. 2018-2020: non si fanno (serve il volume del perpetuo).

## Controlli scritti prima (informano, non bloccano)
Controllo a caso (200 estrazioni, seme 365); i due lati separati; senza i cinque giorni migliori; il ritardo di un'ora.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo (punto 12).

## Che cosa la farebbe fallire
Coppie in Bitcoin troppo sottili, dove un solo operatore sposta la quota; la quota che cresce solo perché il prezzo in dollari è fermo e lavorano gli arbitraggisti; un anno in perdita.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Volume in dollari**: volume in Bitcoin × chiusura del **perpetuo** BTCUSDT.
2. **Classifica e universo**: con i giorni fino alla domenica compresa.
3. **Abbinamento**: giorni comuni = volume sopra zero su tutti e due i mercati; vale la mediana dei rapporti nei primi 7; colonne rilanciate ciascuna da sé; nessun filtro dopo.
4. **Quinti**: un quinto, per difetto, delle monete con il segnale; segnale a 12 decimali; a parità prima il volume mediano di 30 giorni più alto, poi il nome.
5. **Copertura di B**: Bitcoin venduto per il valore delle monete davvero comprate, in giù a 0,001, minimo 50 USDT, ritoccato ogni lunedì sulla sola differenza; nessuna copertura in contanti.
6. **Lati separati**: ogni lato da solo con il suo 50%, senza altra copertura; per B le monete comprate da sole e il Bitcoin venduto da solo.
7. **Controllo a caso**: fra le monete con il segnale di quella versione, stesso numero per lato, 200 estrazioni, seme 365; in B si estraggono solo le comprate e la copertura segue.
8. **Periodo chiuso**: solo a prova aperta, lo stesso programma estende lo scarico alle date nuove.
9. **Conteggi corretti**: C nel 2021 ha 51 settimane su 52 con almeno 25 monete; monete-settimana in posizione: A 1.194, 1.322, 1.242, 1.056; B 597, 661, 621, 528; C 1.050, 1.272, 1.182, 972.
