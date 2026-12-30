# Idea 347 (regole pronte, senza numero di prova) — ordini in attesa intorno all'ora in cui Binance riduce i limiti di leva di una moneta (idea 347)

Regole scritte il 30 dicembre 2026 da strategy-scout, su richiesta del proprietario del 29 dicembre, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il
giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non guarda i risultati di altre.

**Decisione della sessione principale, 30 dicembre 2026: non si calcola ora.** Le regole stesse chiedono almeno 10 ingressi riempiti in ogni anno per giudicare; gli annunci validi del 2021 sono al massimo 6 e le coppie moneta-annuncio
22, 23 e 16 nel 2022, 2023 e 2024, con un ordine che si riempie circa una volta su venti in un'ora normale: qualunque risultato resterebbe senza verdetto. È un conteggio di casi, non una stima del guadagno. Si riapre se Binance pubblica
abbastanza eventi o se il proprietario la vuole vedere comunque. I nomi dei file qui sotto (316) valgono solo se prende un numero.

## Perché
Quando Binance abbassa i limiti di leva e dice che le posizioni già aperte sono toccate, chi è oltre il nuovo limite deve ridurre o aggiungere garanzia entro un'ora annunciata,
altrimenti rischia la liquidazione. Sono ordini con fretta, a ora nota, di segno non noto. Noi aspettiamo lontano dal prezzo e torniamo indietro quando la spinta finisce.

## Parenti (solo nomi) e domanda diversa
Prova 103, prova 312; idee 73, 95, 330, 331, 349. Domanda nuova: **non** si prende una direzione dall'annuncio; si mettono ordini limite intorno all'ora di entrata in vigore.

## Dati: gli annunci
* Fonte: interfaccia pubblica degli annunci di Binance.
  Elenco: `https://www.binance.com/bapi/composite/v1/public/cms/article/list/query?type=1&catalogId=49` (e 48), pagine da 50.
  Testo: `https://www.binance.com/bapi/composite/v1/public/cms/article/detail/query?articleCode=<codice>`. Raggiungibile il 30 dicembre 2026.
* **Quando era pubblico**: il campo `releaseDate` dell'elenco. **Ora di entrata in vigore**: scritta nel testo («... on 2024-07-18 at 06:30 (UTC)»).
* Il testo scaricato è quello di oggi: eventuali correzioni fatte dopo non si vedono. Si dichiara.
* Il codice della prova salva gli annunci e la tabella degli eventi in `research/data/p316`, solo quelli con `releaseDate` fino al 31 dicembre 2024.

## Evento valido (tutte le condizioni)
1. Annuncio sui limiti di leva e margine di perpetui in USDT (titolo con «leverage» o «margin tier», esclusi lanci e nuove quotazioni; solo USDⓈ-M).
2. Ora di entrata in vigore `E` nel testo, e `releaseDate` almeno **60 minuti prima** di `E`.
3. Il testo dice che le posizioni già aperte **sono toccate**; fuori «will not be affected» e gli annunci senza nessuna delle due frasi.
4. Per la moneta, la tabella prima/dopo mostra una **riduzione**: per almeno una leva `L`, il valore massimo di posizione consentito a leva `L` o più è diventato più basso
   (comprende il taglio della leva massima). Solo aumenti: fuori.
5. La moneta ha candele nel pannello quel giorno. Più annunci per la stessa moneta e la stessa `E`: un evento solo, vale il primo pubblicato.
6. `BUSD` fuori (solo USDT). «Gradually starting from E»: si usa `E`.

Prima di calcolare, il ricercatore confronta a mano 20 annunci sparsi (almeno 4 per anno) con la tabella estratta dal codice; se ne sbaglia più di 1 ci si ferma.

## Universo, periodo, prezzi
Sviluppo 1° gennaio 2021 - 31 dicembre 2024, tutte le monete con un evento valido (anche tolte dopo dal listino). Candele da 1 minuto dai file giornalieri pubblici di
`data.binance.vision`, solo i giorni degli eventi; niente dal 2025. `s` = deviazione standard dei rendimenti logaritmici giornalieri di chiusura dei 30 giorni prima del giorno
di `E`, divisa per radice di 24 (un'ora normale); servono 30 giorni, altrimenti evento saltato e contato.

## Ordini e varianti (tre, fisse)
Distanza `d = 2 × s` (un'ora normale la supera circa una volta su venti: serve una spinta fuori dal comune). `P0` = chiusura del minuto che finisce quando l'ordine diventa attivo.
Due ordini limite insieme, compra a `P0×(1−d)` e vende allo scoperto a `P0×(1+d)`; **quando uno si riempie, l'altro si cancella**.

* **A (al momento del cambio)**: attivi da E−5 minuti a E+60. Le liquidazioni di chi non ha ridotto.
* **B (chi riduce prima)**: attivi dal più tardo fra E−180 minuti e la pubblicazione più 5 minuti, fino a E−5. Il testo consiglia di ridurre prima.
* **C (solo il lato affollato)**: come A, ma un ordine solo: compra se l'ultimo tasso di funding pagato prima di E−5 è positivo (sono in tanti al rialzo), vende allo scoperto
  se è negativo; zero: nessun ordine. Il tasso da `research.programma6.seconda._regolamenti(base, api=False)`.

## Uscita
* Obiettivo con ordine limite al prezzo `P0`, contato al livello (mai a un'apertura più favorevole), riempito solo se il prezzo passa oltre.
* Stop a mercato a distanza `d` oltre il prezzo d'entrata, con scarto; se il minuto apre oltre lo stop, al prezzo d'apertura.
* A mercato dopo **240 minuti** dall'entrata (un eccesso da vendite forzate si assorbe in ore, non in giorni).
* Entrata riempita solo se il prezzo passa oltre il livello, al livello. Nel minuto d'entrata vale lo stop, non l'obiettivo; poi, stop e obiettivo nello stesso minuto: stop.
  Se nello stesso minuto si passano tutti e due i livelli d'entrata, si contano tutti e due gli ingressi chiusi allo stop (caso peggiore).

## Dimensione e costi (conto da 1.000 USDT)
Ogni moneta vale il **20% del capitale del momento** (200 USDT all'inizio); per la stessa `E` al massimo 5 monete, quelle con il volume mediano più alto dei 30 giorni prima.
Ordine limite 0,02% senza scarto; a mercato 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre. Funding vero per i regolamenti attraversati.

## Controlli scritti prima
1. **Un minuto di ritardo** in tutte le nostre azioni (piazzamento, cancellazione dell'altro lato, obiettivo, stop, uscita a tempo). Se l'altro lato viene passato prima della
   cancellazione, si conta anche quello.
2. Riempimento severo: oltre il livello di almeno 0,05%.
3. Riferimento: stesse monete, distanze e durate alla stessa ora di 7 giorni **prima** (non è una variante).
4. Divisione per volume mediano sopra e sotto 10 milioni di USDT (solo descrittiva).

## Casi contati (solo conteggi, contatore provvisorio dello scout)
| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| annunci sui limiti | 20 | 29 | 35 | 50 |
| con ora nel testo | 19 | 28 | 34 | 50 |
| pubblicati almeno 1 ora prima, posizioni aperte toccate (senza i contratti in moneta) | 6 | 22 | 24 | 6 |
| coppie moneta-annuncio con riduzione, USDT | non contate | 22 | 23 | 16 |
| di cui con volume mediano di 10 milioni o più | non contate | 15 | 15 | 6 |

* Il contatore non legge il formato delle tabelle del 2021: il 2021 lo conta il ricercatore (gli annunci validi sono al massimo 6, con almeno le monete citate).
* Negli annunci validi l'anticipo è di 1 ora al minimo, circa 3 ore in mediana, 5 giorni al massimo; l'ora più frequente di entrata in vigore è le 06 UTC.
* Molti annunci del 2024 sono pubblicati **dopo** il cambio e dicono che le posizioni aperte non sono toccate: non sono eventi.
* Gli eventi si concentrano in pochi istanti (12 nel 2022, 16 nel 2023, 5 nel 2024): non sono indipendenti.

## Esame e giudicabilità
Serie giornaliera netta del conto, `controlla_serie`, settimane dal 4 gennaio 2021 al 29 dicembre 2024; `asticella.esame(...)["in_vigore"]`: netto positivo, ogni anno positivo,
t robusto da 3, probabilità da 0,80 sulla sola serie. **Scritto prima**: una variante con meno di 10 ingressi riempiti in un anno si riporta ma non si giudica (non è «passata»).

## Il periodo chiuso (scritto ora)
Solo dopo esame superato e PASS del revisore, stesso codice, una variante (il t più alto, scritta prima di aprire): netto positivo nel 2025 e nel 2026, Sharpe annuo dei due
insieme almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentosedicesima.py`, `RISULTATI_TRECENTOSEDICESIMA.md` (eventi per anno e, per variante e anno: ordini, riempiti, netto, lordo, spese, funding, uscite per tipo, peggiori
perdite, discesa, controlli), le tre varianti in `research/trials/`.

## Cosa non si guarda
Risultati di altre prove, registro (tranne i nomi), diario, leve, misure; niente dal 2025. Soglie e finestre non si ritoccano dopo aver visto i numeri.

## Chiuso prima del calcolo
(da compilare dopo la verifica di strategy-researcher)
