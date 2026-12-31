# Prova 275: ambiguità chiuse prima di ogni rendimento

Ora della scrittura: 2026-12-31 03:33 UTC. Nessun rendimento calcolato, né della strategia né del confronto.

## Brevetti
1. Brevetti di ogni tipo scritto nel file, concessi fino al 31/12/2024; quelli «withdrawn» sono tolti (16.987 dal 2011: un brevetto ritirato non è concesso). Finestra: concessi dopo (fine mese - 60 mesi) e fino al giorno di decisione compreso.
2. Titolare: solo il nome «organizzazione». Con più titolari il brevetto vale per ognuno; per la stessa società conta una volta.
3. Vettore: classi CPC di 3 caratteri di tutte le righe del brevetto (inventive e aggiuntive), una volta per brevetto, sezione Y esclusa.
4. Nomi della SEC: `cik-lookup-data.txt` (un file solo, ha anche i nomi precedenti), per le sole società che hanno una serie di prezzi in `legame_serie.parquet`.
5. Normalizzazione: maiuscole; si toglie `/DE/`; punto e apostrofo cancellati, ogni altro segno diventa uno spazio; si tolgono le parole INC, CORP, CO, LTD, LLC, PLC, HOLDINGS, GROUP, THE, DE ovunque stiano, **e le stesse quattro scritte per esteso** (INCORPORATED, CORPORATION, COMPANY, LIMITED): senza, «International Business Machines Corporation» non sarebbe uguale a «... CORP» e la lista delle regole non farebbe quello che dice. Nient'altro: le altre sigle di stato (/MN/, /NEW/) e HOLDING al singolare restano (lettura alla lettera). Poi uguaglianza esatta.
6. Un nome uguale per più società quotate: il titolare vale per ognuna (i riordini societari lasciano il nome a due numeri SEC). Si conta quanti sono; i casi sbagliati si vedono nel controllo dei 30.

## Universo
7. «Azioni ordinarie americane (niente fondi)»: (a) fuori i fondi e gli strumenti riconosciuti dal nome di Alpaca (espressione della prova 273, con «Invesco Ltd/Mortgage» lasciati) e dall'elenco `prova_272/fondi_esclusi.csv`; (b) fuori le ricevute estere (nome con American Depositary, ADR, ADS); (c) fuori chi al giorno di decisione ha come ultimo rapporto depositato (in `conti/`) un 20-F o 40-F invece di 10-K/10-Q; chi non ha ancora depositato niente si guarda dal primo rapporto che depositerà; chi non ha mai un 10-K/10-Q è fuori. Le società con sede estera che depositano il 10-K (Medtronic, Accenture) restano. Lo stesso filtro vale per le j.
8. Una serie per società e per mese: quella col controvalore mediano più alto (classi di azioni, doppioni di simbolo).
9. Le 1.500: fra le azioni ammesse dal punto 7 con chiusura grezza almeno 5 $, col controvalore mediano (giorni senza barre = zero) dei 63 giorni di borsa fino al giorno di decisione compreso (a gennaio 2016 ce ne sono solo 19: si usano quelli). Poi, fra quelle 1.500, chi ha almeno un brevetto nei 60 mesi ed è legato. Il cancello dei 250 si conta su queste.
10. Rendimento del mese di j: prezzo corretto (con `correggi()`) dall'ultima chiusura del mese prima (almeno nelle ultime 5 sedute di quel mese) alla chiusura del giorno di decisione. Gennaio 2016: dall'apertura del 4 gennaio 2016 (prima non ci sono barre). Serve la barra del giorno di decisione.
11. Segnale: media dei rendimenti delle altre j pesata col coseno; con somma dei pesi zero non c'è segnale. «Quinto» = parte intera di (ammesse con segnale / 5); parità decise dal nome della serie.

## Conto e spese (dove sta ciascuna voce di `stock/README.md`)
12. `conto.py`. Commissione Alpaca 0; 0,0043 $ per azione per lato (`COMM`); tassa SEC 20,60 $ per milione venduto (`SEC`); FINRA 0,000166 $ per azione venduta, al massimo 8,30 (`FINRA`); scarto 0,02% per lato su SPY e sulle 100 azioni col controvalore mediano più alto al giorno di decisione, 0,05% sulle altre (`scarto`); dividendi dentro i prezzi corretti (chi è comprato li incassa, chi è venduto li paga; SPY da Yahoo «Adj Close»); debito 6,75% su 360 giorni sui lunghi oltre il 100%, non ridotto dal ricavato dei corti (accanto, solo informazione, V3 col debito compensato); prestito 3% su 360 giorni sul valore dei corti (accanto V3 con prestito zero); margini e chiusure forzate alla chiusura (corti: sotto 5 $ il più alto fra 2,50 $ a quota e 100% del valore, da 5 $ il più alto fra 5 $ a quota e 30%; lunghi 25%, SPY 30%); nessuna adesione a operazioni volontarie (100 $ mai dovuti: chi ha un'offerta resta fino alla fine della serie o del mese); nessun interesse sui contanti fermi.
13. Difficili da prestare: sul passato non c'è il segno del giorno (la colonna `facile_prestito` è di oggi e usarla guarderebbe avanti). Non si esclude nessun corto; il 3% resta nel criterio, come dice il README. Si riporta quanti corti di V3 sono oggi segnati non facili.
14. Prezzo d'ingresso e uscita: apertura della barra giornaliera del primo giorno di borsa del mese. Chi non ha barra quel giorno non si apre (la quota resta in contanti). Chi sparisce esce all'ultima chiusura con scambi. Ultimo mese: il portafoglio di dicembre 2024 si valuta alla chiusura del 31/12/2024.
15. Frazioni sui lunghi, quote intere sui corti (arrotondate per difetto).

## Aggiunte delle 03:39 UTC, sempre prima di ogni rendimento
* Il codice SIC di `sec_sic.csv` manca al 38% delle ammesse: dove manca si prende quello dei bilanci (`conti/`, ultimo depositato). Tocca solo la versione di informazione senza lo stesso settore.
* «Le 100 più scambiate» per lo scarto: le prime 100 della classifica del punto 9.
* Il filtro 7c toglie anche le società senza alcun 10-K/10-Q in `conti/`.
* Cancello passato: società ammesse per mese da 569 a 676 (`universo_per_anno.csv`), minimo richiesto 250.
* Controllo dei 30 legami (seme 275, `controllo_nomi_275.csv`): 2 sbagliati su 30 («BRC HOLDINGS, LLC» con un gancio da rimorchio legato a BRC Inc., caffè; «COSMOS LLC» con un brevetto per neonati legato a Cosmos Holdings, ingrosso di farmaci). Al massimo 3 ammessi: nessuna correzione.

## Lettura
16. Criterio 1: rendimento annuo composto di V1 più alto di quello dello SPY sugli stessi giorni (da febbraio 2016) e discesa massima non più profonda.
17. Criterio 2: «Sharpe sopra lo SPY» = `probabilita_di_battere_lo_spy` di `esame`; «serie differenza con lo sconto» = `esame` sulla serie (strategia - SPY) con gli Sharpe delle tre serie differenza e `n_versioni=3`. Tutte e due almeno 0,80.
18. Rimescolato: 100 giri, seme 275, ogni mese i segnali si scambiano a caso fra le società ammesse con segnale; si conta quante volte V1 passa il criterio 1.
19. V1 con lo stesso settore tolto: dalle j si tolgono quelle con le prime due cifre SIC (`sec_sic.csv`) uguali a quelle di i; senza SIC non si toglie niente. Paniere: tutte le ammesse a pesi uguali, stesse spese. Sono solo informazione, fuori dallo sconto.
