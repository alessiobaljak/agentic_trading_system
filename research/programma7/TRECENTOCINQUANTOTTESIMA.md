# Prova 358 — le monete sorelle dopo un annuncio di quotazione (idea 355)

Scritta il 1° gennaio 2027 da strategy-scout, prima di ogni calcolo di rendimento. Vale `METODO_PROVE.md`; qui solo quello che cambia.

## Fonte e perché
Idea nostra. Quando Binance annuncia che quoterà una moneta nuova, per qualche ora quella moneta non si può comprare su Binance. Chi ha fretta di prendere quel tipo di moneta compra le simili già quotate (le «sorelle») e le paga di più.
Dall'altra parte perde il compratore in ritardo, che compra la sorella quando noi la vendiamo. Il segnale è pubblico e ha un'ora precisa.
Gli studi trovati misurano l'effetto sulla moneta quotata, non sulle simili: il contagio alle sorelle è un'ipotesi nostra, da provare.

## Parenti (solo nomi) e domanda diversa
Prova 43, prova 105, prova 113, prova 115, prova 267, prove 330, 331 e 332, idea 371, idea 84. Domanda nuova: si muovono le monete **della stessa categoria** di una moneta **annunciata e non ancora comprabile**, fra l'annuncio e l'apertura degli scambi?

## Dati e disponibilità
* Annunci: `lettori.testi_annunci()` (ora di pubblicazione, titolo, testo). Non sono tutti: scelti per parole del titolo. È il testo di oggi. Noti all'ora di pubblicazione.
* Universo e volumi: `lettori.giornaliere()`. Funding: `lettori.funding()`.
* Prezzi al minuto: `lettori.minuti(colonna, mese)`; dove il mese o il giorno non ci sono, i file giornalieri pubblici `data.binance.vision/data/futures/um/daily/klines/<SIMBOLO>/1m/` (indirizzo dichiarato raggiungibile nel metodo, parte 3). La disponibilità per queste monete è **da controllare in verifica**. Niente dal 2025.
* Anni 2018-2020: la prova si dichiara senza (servono i minuti).

## Universo
Le 100 monete come da metodo, calcolate fino al giorno prima dell'annuncio (d−1, giorno UTC). Bitcoin è escluso dalle sorelle (serve da copertura).

## Segnale
### Annuncio valido
1. Sezione `quotazioni`, titolo che rispetta: `^Binance Will List|^Introducing .* on Binance (?:Launchpool|HODLer|Megadrop)|on Binance Launchpool`.
2. Sigle della moneta: quelle fra parentesi nel titolo, `\(([A-Z0-9]{2,12})\)`. Titolo senza sigle: saltato e contato.
3. **Moneta nuova**: la sigla non compare in nessun annuncio precedente di questo tipo e non ha un perpetuo con scambi il giorno prima (anche con `1000` o `1000000` davanti). Serve almeno una moneta nuova. Un annuncio con più monete nuove è **un evento solo**.

### Categoria
Si legge il testo da «What is» in poi (se la frase non c'è, tutto il testo) e si contano le occorrenze di ogni gruppo di parole. Senza distinzione fra maiuscole e minuscole, tranne l'intelligenza artificiale. Elenco fisso, in ordine:

| ordine | categoria | espressione |
|---|---|---|
| 1 | scherzo (meme) | `\bmeme` |
| 2 | gioco | `\bgam(?:e\|es\|ing)\b\|metaverse\|play[- ]to[- ]earn` |
| 3 | intelligenza artificiale | `\bAI\b\|artificial intelligence` (rispettando le maiuscole) |
| 4 | tifosi | `fan token` |
| 5 | finanza sulla catena | `\bDeFi\b\|decentrali[sz]ed (?:finance\|exchange)\|\bDEX\b\|lending\|yield\|liquid (?:re)?staking\|derivatives` |
| 6 | reti | `layer[- ]?(?:1\|2\|one\|two)\b\|blockchain (?:network\|platform)\|rollup\|scaling solution` |

Vince la categoria con più occorrenze; a parità, l'ordine della tabella; zero occorrenze: nessuna categoria. (Nella tabella `\|` sta per la barra verticale dell'espressione.)
L'elenco è stato scritto il 1° gennaio 2027 sapendo quali temi sono andati di moda nel 2021-2024: si dichiara. Non si cambia dopo.

### Sorelle
La categoria di una moneta già quotata è quella del **suo primo annuncio** di questo tipo, pubblicato prima dell'evento (anche prima del 2021). Moneta senza annuncio o senza categoria: non è mai una sorella. Il nome della colonna si abbina togliendo `USDT`, `1000`, `1000000`, `1M` e la coda `_prima_del_…`.
Sorelle dell'evento: le monete dell'universo con la stessa categoria dell'annuncio, senza le monete nominate nell'annuncio.

## Ordini: entrata, uscita, tipo di ordine, spese
* **Entrata**: acquisto a mercato di ogni sorella scelta, all'apertura del primo minuto che comincia almeno 5 minuti dopo l'ora di pubblicazione. Minuto mancante o senza scambi: quella sorella si salta e si conta.
* **Ora di apertura della moneta nuova**: la prima data e ora entro 250 caratteri dopo «open trading», «opens trading», «open spot trading» o «will list» nel testo, nella forma `(20\d\d[-/]\d\d[-/]\d\d)\s*(?:at\s+)?(\d\d?):(\d\d)\s*(AM|PM)?`, in UTC. Con più monete vale la prima. Se manca, conta il limite delle 24 ore. Se l'apertura non è dopo il minuto d'entrata, l'evento si salta e si conta.
* **Uscita**: a mercato, secondo la versione. Niente stop e niente obiettivo.
* Spese e funding come da metodo.

## Quote, posti, copertura
* Ogni sorella vale il 10% del conto del momento; al massimo 5 per evento, quindi al massimo il 50% comprato.
* Copertura: perpetuo di Bitcoin venduto per la somma delle sorelle comprate, aperto e ridotto negli stessi minuti; passo e residuo come da metodo. Totale al massimo 100% all'apertura.
* Una sorella già in posizione non si ricompra. Più eventi insieme: in ordine di pubblicazione, finché ci sono posti sotto il 50%.

## Versioni (tre, fisse)
* **A (principale)**: le 5 sorelle con il volume mediano (30 giorni) più alto; uscita all'apertura del minuto in cui aprono gli scambi della moneta nuova, al massimo 24 ore dopo l'entrata. È dove va chi ha fretta, fino a quando può comprare l'originale.
* **B**: stesse sorelle di A; uscita 24 ore dopo l'entrata, qualunque sia l'ora di apertura. L'attenzione può durare oltre l'apertura.
* **C**: le 5 sorelle con il volume mediano più basso fra quelle dell'universo; uscita come A. Le stesse richieste spostano di più una moneta sottile.

## Casi contati (solo conteggi, 2021-2024)
I casi sono le **operazioni** (sorelle comprate). Accanto si scrive sempre **quanti annunci distinti** le fanno: le sorelle di uno stesso annuncio non sono prove indipendenti.

| | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| annunci di quotazione (Will List e presentazioni), senza i filtri sopra | 80 | 19 | 18 | 29 |
| di cui con una sola categoria riconoscibile (elenco quasi uguale a quello sopra) | 40 | 9 | 8 | 13 |
| annunci che fanno almeno un'operazione, per versione | da contare in verifica | | | |
| operazioni, per versione | da contare in verifica | | | |

Un anno con meno di 30 operazioni si scrive «pochi casi» accanto al verdetto e la prova si fa lo stesso.

## Esame
Come da metodo.

## Controlli scritti prima (informano, non bloccano)
1. **Monete a caso**: stessi eventi, minuti e quote, ma monete pescate fra quelle dell'universo che non sono sorelle, in pari numero; 200 estrazioni, seme 358. È il controllo che dice se la somiglianza conta.
2. Ritardo di un minuto su entrate e uscite (metodo, punto 46).
3. Senza copertura in Bitcoin.
4. Risultato per categoria e per evento (un evento = somma delle sue sorelle), con i cinque eventi migliori tolti.
5. Quanto si è già mosso fra la pubblicazione e l'entrata (solo descrittivo, non è una versione).
6. Dieci annunci per anno riletti a mano: categoria e ora di apertura estratte correttamente. Più di uno sbagliato su dieci: si scrive accanto al verdetto.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo (parte 1, punto 12), con lo stesso codice e lo stesso elenco di parole.

## Che cosa la farebbe fallire
Le sorelle non salgono più delle monete a caso; la salita avviene tutta nei primi 5 minuti; il movimento è più piccolo delle spese (circa 0,26% fra andata e ritorno di moneta e copertura, più il funding); il risultato viene da pochi annunci.

## Adottata dalla sessione principale (1° gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Testi mancanti scaricati**: 143 annunci in più (Launchpool, Launchpad, Megadrop, HODLer); ora `testi_annunci()` ne ha 2.935 e quelli che rispettano l'espressione del titolo sono 50, 94, 22, 29, 50 dal 2020 al 2024. I conteggi delle operazioni si rifanno prima dei rendimenti.
2. **Spazi speciali** (`&nbsp;`) convertiti in spazi normali prima di ogni ricerca.
3. **Minuto senza scambi**: se i quattro prezzi si muovono ha scambi; se sono tutti uguali si legge il volume nel file giornaliero di Binance.
4. **Posti**: si scelgono le 5; chi è già in posizione si salta senza sostituta. «50%» vuol dire al massimo 5 posizioni aperte, anche se il loro valore poi sale.
5. **C**: le 5 sorelle dell'universo con il volume più basso. Si scrive quante operazioni ha in comune con A: se sono più di quattro su cinque le due versioni valgono come una.
6. **Apertura non dopo il minuto d'entrata**: l'evento si salta in tutte le versioni, anche in B.
7. **Sigle**: «annuncio precedente» e «monete nominate» sono le sigle fra parentesi nel titolo; `1M` vale come `1000` anche nel controllo della moneta nuova; un annuncio con più monete dà a tutte la stessa categoria.
8. **Monete a caso**: dall'universo senza sorelle, monete nominate e Bitcoin; chi non ha il minuto si ripesca; stessi minuti d'entrata e uscita della versione.
9. **Scarico autorizzato**: solo i minuti che mancano (sorelle, monete a caso, i due minuti fermi), circa 11 megabyte, mai dal 2025.
