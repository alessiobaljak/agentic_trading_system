# Prova 277: letture scelte prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 04:00 UTC, prima di calcolare qualunque rendimento (nessun prezzo guardato se non per sapere se una serie esiste).

## Dato
1. **Classifiche**: pagine di Fortune `https://fortune.com/ranking/best-companies/<anno>/` (2015-2024, 100 nomi per anno). Controllo con le pagine di Great Place to Work `https://www.greatplacetowork.com/best-workplaces/100-best/<anno>` (2016-2024): stessi membri, cambiano solo le grafie.
2. **Nomi rifatti dopo**: le due pagine scrivono in alcuni casi il nome di oggi (Bread Financial, TP, MSD, X, Elevance, Quicken Loans come Rocket Companies). I membri sono quelli dell'anno; il nome di oggi non cambia la società. Non verificato con un comunicato del giorno.
3. **Data di annuncio**: la data di pubblicazione scritta nei dati della pagina di Fortune di quell'anno (`publishDate`). Una seconda fonte per le date non è stata letta.
4. **Quinto giorno di borsa dopo l'annuncio**: si contano i giorni di borsa successivi al giorno dell'annuncio; il quinto è il giorno d'entrata, all'apertura.

## Universo
5. **«Quotate negli Stati Uniti»**: in una borsa (NYSE, Nasdaq, NYSE American). Azioni scambiate solo fuori borsa restano fuori (DHL, Teleperformance, Experian, Roche, Allianz, Publicis).
6. **Controllate**: contano se il nome in classifica contiene il nome della capogruppo (SAP America = SAP; Encompass Health dal 2018 = EHC; MSD è il nome di Merck fuori dagli Stati Uniti, e Great Place to Work scrive Merck; Novo Nordisk). Non contano Genentech, Kimpton, Protiviti, Oliver Wyman, Riot Games, Zappos, CoverMyMeds, TEKsystems, Red Hat dal 2020.
7. **Più classi di azioni**: una serie sola (GOOGL, CMCSA, Z).
8. **Società senza barre il giorno d'entrata** (uscita fra annuncio e acquisto): non si compra; quote uguali fra le altre.

## Calcolo
9. **Periodo**: dal 4 gennaio 2016 al 31 dicembre 2024, in contanti fino alla prima entrata; SPY negli stessi giorni (prezzo con i dividendi, `SPY.csv`, senza spese). Accanto, solo come informazione, lo stesso confronto dal giorno della prima entrata.
10. **Cambio annuale**: si torna a quote uguali; si scambia solo la differenza (chi resta non viene venduto e ricomprato). Fra un cambio e l'altro nessun ribilanciamento.
11. **Uscita dalla borsa**: venduta all'ultima chiusura, con le stesse spese; contanti fino al cambio dopo.
12. **Prezzi**: `o_a`, `c_a` di `barre_complete.parquet` passati da `correggi()`; contengono i dividendi (reinvestiti nello stesso titolo). Prezzo grezzo per contare le azioni: `o_a * c_r / c_a`. Barre a volume zero buttate.
13. **«100 azioni più scambiate»**: prime 100 per scambi medi in dollari nei 63 giorni di borsa prima dello scambio (quanti ce ne sono, a inizio 2016), fra le serie di società di `barre_complete` (fondi esclusi).
14. **Panieri a caso**: serie con barre il giorno dell'annuncio e il giorno d'entrata, con una società nel legame (`attacca_serie`) o fra quelle in classifica, fondi esclusi per nome; decili degli scambi medi dei 63 giorni fino all'annuncio; per ogni titolo di V1 uno dello stesso decile, senza ripetizioni. 1.000 giri, seme 277.
15. **Condizione 3**: il testo dice sia «il criterio 1 passa al massimo in 5 giri su 100» sia «V1 sta nel 5% migliore». Si riportano tutti e due i numeri; la condizione passa solo se passano tutti e due (lettura prudente).
16. **Discesa massima e rendimento del criterio 1**: conto netto giorno per giorno alla chiusura, con gli interessi sui contanti (non «oltre»).
17. **Due probabilità**: (a) `probabilita_di_battere_lo_spy` dell'esame; (b) probabilità sulla serie V1 meno SPY con lo sconto per 2 versioni (stessa funzione dell'esame, Sharpe delle differenze di V1 e V2).

## Dove sta ogni costo di `stock/README.md` (in `prova.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `spese()`, `SEC` |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ | `spese()`, `FINRA` |
| 0,000003 $ per azione (registro degli scambi) | non aggiunto: si tiene il valore FINRA vecchio, come scrive il README |
| Scarto 0,02% / 0,05% per lato (anche in asta, come dicono le regole) | `spese()` |
| Aste 0,0043 $ per azione per lato | `spese()`, `ASTA` |
| Dividendi | dentro i prezzi corretti |
| Contanti | `contanti_giornalieri()` sul contante di ogni giorno |
| Allo scoperto, prestito, margine corti, debito 6,75% | non si applicano (solo comprati, nessun debito) |
| Adesione volontaria 100 $ | non applicata: nessuna adesione (chi esce si vende all'ultimo prezzo) |

## Controllo dei legami
19. (04:03 UTC, ancora prima di ogni rendimento) **V2**: «presente anche l'anno prima» si guarda per società, non per grafia: Quicken Loans (fino al 2020) e Rocket Companies (dal 2021) sono la stessa; vale la presenza in classifica anche se l'anno prima la società non era ancora quotata (Dropbox 2019).
20. (04:03 UTC) **Controllo dei prezzi**: nei titoli in portafoglio nessun giorno ha la mossa corretta diversa dalla grezza (scorpori sbagliati). Un solo giorno sospetto: JWN il 26/3/2018 (chiusura 64,13 $ contro 46,36 il giorno prima e 47,37 il giorno dopo), presente anche nel file per titolo di Alpaca (massimo 64,24, prezzo medio 55,63). La seconda fonte (Yahoo) ha rifiutato la richiesta. **Non corretto**; nessuno scambio della prova cade in quei giorni e la mossa torna indietro il giorno dopo.
18. I 20 legami a caso sono presi fra quelli con un titolo (quelli che entrano nel conto). In più, tutti i nomi esclusi sono cercati nell'elenco dei simboli della SEC già scaricato.
