# Verifica della prova 309 (nessun rendimento calcolato né guardato, solo conteggi), 29 dicembre 2026

Regole: `TRECENTONOVESIMA.md`, commit eb06e8c (29 dicembre 2026 08:25 UTC): committate. Nessuna riga in `research/trials/` (nessuna variante eseguita). Nessun commit.

## Esito
Non ancora eseguibile senza interpretazioni: servono le risposte sotto (la 1 e la 2 cambiano il risultato). L'abbinamento articolo-moneta è possibile, quindi per le regole la prova non si ferma per l'archivio.

## L'archivio
* Non è in questo ambiente. Si scarica da Hugging Face, `maryamfakhari/crypto-news-coindesk-2020-2025`, revisione d7bbdb7360291a81328d121080102f86258139b9, file `coindesk-crypto-news-2020-2025.csv` (240 MB), impronta sha256 d17b24d672c6e343ce43e267c2ab5c37438edbb88004d8548e626ba28bd2339c. Il codice della 138 lo cerca in `research/data/notizie_coindesk/coindesk.csv`. L'ho scaricato solo nella cartella temporanea.
* 229.172 articoli (lo stesso numero scritto nelle regole della 138), dal 29 ottobre 2019 al 1 febbraio 2025. Fino al 31 dicembre 2024, con l'ora di pubblicazione (tutti): 2019 1.637; 2020 10.677; 2021 14.001; 2022 26.050; 2023 47.770; 2024 124.469. Gli articoli del 2025 vanno scartati al caricamento.
* L'ora è scritta senza fuso; la distribuzione per ora del giorno (minimo alle 5, massimo alle 16) è coerente con l'UTC, lo stesso fuso dei prezzi.
* **Etichette delle monete: non si può dire che siano quelle di allora.** Tutte le righe hanno `last_update` fra dicembre 2024 e febbraio 2025 (ritardo mediano da 180 a 1.900 giorni). La sigla ZK compare su 192 articoli precedenti al giugno 2024, quando il gettone non esisteva; ARKM su 26 e ARB su 324 articoli precedenti al gettone (qui il nome esisteva già come società o rete). Va scritto nel risultato: etichette dello scaricamento, probabilmente messe con un dizionario successivo. Anche l'archivio può essere stato riempito dopo (non verificabile).
* Nomi ambigui: ZK (spesso «zero knowledge»; solo il 36% dei testi nomina il gettone), MEME (la parola generica; 32%), SAFE (52%), AR (58%). ARKM, OP, OM, PEOPLE, ROSE dall'85% al 93%. La quota è un controllo grezzo su parole chiave (il corpo ha in mediana 330 caratteri).
* **Abbinamento della 138**: 127 sigle su monete con prezzi nel periodo (il numero della 138). Restano fuori per nome diverso: BEAM (contratto BEAMX), RON (RONIN), KASPA (KAS), BITTENSOR (TAO); RENDER, LUNA2 e POL non compaiono mai. **162 delle 285 monete passate dall'universo nel 2021-2024 non sono mai citate (in media il 34% dell'universo di un giorno)**: per esempio EOS, KSM, ZIL, ONE, GMT, STORJ.
* **Il filtro «più di 5 monete» non fa quasi nulla**: l'elenco delle categorie sembra tagliato a 5 voci (58.386 articoli a 5, solo 353 a 6). Con più di 5 monete ci sono 4 articoli su 224.604 (0,002%). Con 5 monete esatte 1.587 (0,7%), con 4 8.114 (3,6%). Articoli con almeno 2 monete abbinate: 66% nel 2021, 54% nel 2022, 36% nel 2023 e 2024.
* Titoli doppi: 1.798; toglierli cambia i conteggi di quasi niente.

## Conteggi (con le scelte proposte sotto; 208 settimane di entrata, dal 4 gennaio 2021 al 23 dicembre 2024)
Scosse (sui soli prezzi):

| anno | in su | in su (scout) | in giù | in giù (scout) |
|---|---|---|---|---|
| 2021 | 946 | 946 | 57 | 57 |
| 2022 | 471 | 447 | 100 | 99 |
| 2023 | 500 | 500 | 57 | 57 |
| 2024 | 621 | 621 | 73 | 73 |

2021, 2023 e 2024 identici. Il 2022 differisce (giorni mancanti, vedi Anomalie; portando avanti l'ultima chiusura si ottiene 469 e 99). Bitcoin ha 8 scosse, Ether 12.

Compagne per scossa (media; mediana; quota di scosse senza compagne):

| anno | in su | in giù |
|---|---|---|
| 2021 | 1,2; 0; 79% | 0,4; 0; 88% |
| 2022 | 1,3; 0; 70% | 0,7; 0; 84% |
| 2023 | 1,9; 0; 67% | 0,3; 0; 91% |
| 2024 (fino al 22 dicembre) | 4,2; 1; 44% | 2,8; 0; 63% |

Gruppi settimanali (un gruppo per lunedì):

| anno | gruppi | almeno 5 comprate e 5 vendute | almeno 5 comprate | almeno 5 vendute | almeno 1 comprata | almeno 1 venduta | mediana comprate; vendute |
|---|---|---|---|---|---|---|---|
| 2021 | 52 | 0 | 0 | 38 | 1 | 46 | 0; 9 |
| 2022 | 52 | 1 | 1 | 31 | 2 | 46 | 0; 5 |
| 2023 | 52 | 0 | 1 | 26 | 2 | 38 | 0; 4,5 |
| 2024 | 52 | 3 | 3 | 47 | 10 | 51 | 0; 14 |

Portafoglio dei 4 gruppi (lato vuoto = solo quel lato in contanti):

| variante | anno | settimane investite | settimane con almeno 5 monete sul lato richiesto (A: tutti e due) | settimane col tetto del 10% attivo | lordo medio |
|---|---|---|---|---|---|
| A | 2021 / 2022 / 2023 / 2024 | 52 / 52 / 52 / 52 | 0 / 1 / 1 / 9 | 16 / 27 / 16 / 12 | 0,43 / 0,43 / 0,35 / 0,54 |
| B | 2021 / 2022 / 2023 / 2024 | 4 / 8 / 8 / 27 | 0 / 4 / 4 / 9 | 4 / 4 / 0 / 12 | 0,02 / 0,03 / 0,04 / 0,18 |
| C | 2021 / 2022 / 2023 / 2024 | 52 / 52 / 51 / 52 | 52 / 50 / 41 / 52 | 12 / 27 / 16 / 0 | 0,84 / 0,85 / 0,68 / 0,98 |

Se invece in A un gruppo con un lato vuoto resta tutto in contanti: gruppi con entrambi i lati 1 / 2 / 0 / 10 e settimane investite 4 / 8 / 0 / 27.

Le scosse in su sono circa dieci volte quelle in giù, quindi quasi tutte le compagne risultano vendute. La variante A, letta «lato per lato», è di fatto una vendita allo scoperto senza copertura e non è neutra.

Sensibilità dei conteggi (settimane con almeno 5 e 5, per anno): universo preso al lunedì invece che il giorno della scossa: identico. Titoli doppi tolti: identico. Scartando gli articoli con più di 4 monete: 0 / 1 / 0 / 2. Con 3 articoli invece di 2 (solo per capire, non è una variante): 0 / 1 / 0 / 2.

## Scelte proposte (da confermare prima del calcolo)
1. **Dati**: `vault.pannello_sviluppo`; articoli con ora di pubblicazione < 1 gennaio 2025; `controlla_serie` sulle serie finali.
2. **Universo** del giorno g: mediana del volume in dollari dei giorni da g-30 a g-1, almeno 90 chiusure fino a g-1, prezzo in g-1 e g, prime 100. Stabili e non monete come le toglie già il pannello (USTC dal 2023 resta: non è più una stabile).
3. **Scossa**: r = logaritmo di chiusura su chiusura del giorno prima (se manca, nessun rendimento); scarto = r meno la mediana dell'universo di g; soglia 2,5 volte la deviazione dello **scarto** (non del rendimento grezzo: con quello i conteggi sono circa la metà di quelli delle regole) sui 90 giorni prima, almeno 60 valori; e |scarto| almeno 0,10. Bitcoin ed Ether possono essere scosse e generare compagne.
4. **Compagne**: articoli dei giorni da g-90 a g-1; il limite di 5 conta le monete abbinate (compresi Bitcoin ed Ether), alla lettera; almeno 2 articoli; compagna nell'universo di g; esclusa se ha una scossa in g. Punteggio: ogni scossa conta una volta (una moneta scossa due volte nella settimana conta due).
5. **Abbinamento**: quello della 138 (sigla nelle categorie, `annunci.perpetuo`), con i soli nomi che hanno prezzi nel periodo di sviluppo, e la sigla assegnata alla colonna che ha il prezzo quel giorno (`seconda.simbolo_base`), così la parte «prima del rilancio» non si perde. Nessuna aggiunta a mano per i cambi di nome.
6. **Settimana**: scosse da lunedì a domenica, entrata all'apertura (00:00 UTC) del lunedì dopo. Primo gruppo il 4 gennaio 2021 (scosse dal 28 dicembre 2020), ultimo il 23 dicembre 2024: **208 settimane** per l'esame. Il 30-31 dicembre 2024 resta fuori (settimana incompleta).
7. **Gruppi**: ognuno vale un quarto, anche nelle prime tre settimane (investimento che sale, niente gruppi seminati nel 2020). Ogni lunedì il peso di una moneta è la somma dei quattro gruppi: versi opposti si compensano e i costi si pagano solo sul netto scambiato (`terza.conto`, con i pesi che derivano col prezzo). Sono in media 0,6 monete a settimana.
8. **Lato vuoto**: vedi domanda 1; propongo A = un gruppo con un lato vuoto resta tutto in contanti; B e C = lato vuoto e sua copertura in Bitcoin in contanti.
9. **Tetto del 10%** sul peso netto del portafoglio; l'eccesso resta in contanti, senza ridistribuire; il Bitcoin di copertura non ha tetto e vale quanto il lato monete **dopo** il tetto. B = fino a 0,5 comprato e 0,5 di Bitcoin venduto; C il contrario. In A il tetto non riequilibra i due lati.
10. **Costi**: `seconda.costi_moneta` (0,06% su BTC, ETH, SOL; 0,07% sulle altre, commissione più scarto). Funding del pannello, anche sul Bitcoin di copertura (1.000 celle su 269.410 nel 2021-2024 sono stimate). Moneta tolta: chiusura all'ultimo prezzo.
11. **Archivio**: scaricarlo, nel passo del calcolo, nel percorso della 138, controllando l'impronta.

## Cancello proposto prima dei rendimenti
Una variante è «giudicabile» solo se in **ogni** anno ha almeno **26 settimane su 52** con almeno 5 monete sul lato richiesto (A: su tutti e due). Con i conteggi sopra: A no (0, 1, 1, 9), B no (0, 4, 4, 9), C sì (52, 50, 41, 52). Le regole dicono però «pochi casi si scrivono e la prova si calcola lo stesso»: propongo di calcolare e riportare tutte e tre, e di non dichiarare promettente una variante sotto il cancello. È una regola in più: la deve adottare e committare la sessione principale (vedi domanda 5).

## Anomalie e possibili errori nei dati (non corretti)
* **Pannello giornaliero con buchi nel 2022**: 48 monete (fra cui FIL, FLM, FLOW, FTM, GRT, GTC) mancano il 26, 27 e 28 febbraio 2022; 49 monete mancano l'1 e il 2 aprile 2022. Il backlog P65 segnala gli stessi giorni per le candele orarie, qui sono quelle giornaliere. Effetti: nessuna scossa in quei giorni per quelle monete; il lunedì 28 febbraio non hanno apertura (non si possono comprare né vendere); `seconda.rendimenti` dà rendimento zero nei giorni mancanti e perde il movimento a cavallo del buco.
* `buchi_archivio` controlla solo dal 1 settembre 2026, quindi non vede questi buchi. Eseguendolo ha riscritto l'ora in `programma6/buchi_archivio.json`; l'ho riportato com'era con `git checkout` (albero pulito a parte questo file).
* I punti P60 e P65 del backlog riguardano le candele orarie, che questa prova non usa.
* `METODO.md` (sezioni 2 e 4), che mi è stato chiesto di leggere, contiene risultati di prove vecchie: contro la regola di pietra per chi calcola. Non li ho usati.

## Domande aperte
1. In A, quando in un gruppo un lato è vuoto: resta vuoto solo quel lato (e A diventa una vendita quasi sempre senza copertura, investita tutte le settimane) oppure l'intero gruppo va in contanti (A resta neutra ma è investita solo 4, 8, 0 e 27 settimane)? «Resta in contanti, insieme alla sua metà di copertura» permette tutte e due le letture. Propongo la seconda.
2. I buchi del pannello di febbraio e aprile 2022: si calcola lo stesso con il pannello com'è (dichiarandolo), oppure la sessione principale corregge prima il caricatore?
3. Il limite «più di 5 monete» non scarta quasi nulla perché l'elenco è tagliato a 5 voci: si lascia alla lettera (proposta) o va cambiato nelle regole?
4. Il 34% dell'universo non è mai citato con questo archivio: va bene come «abbinamento possibile»? (Propongo di sì, scrivendolo nel risultato.)
5. Si adotta il cancello delle 26 settimane, sapendo che A e B resterebbero non giudicabili, o si tiene solo la regola scritta (calcolare e riportare, senza cancello)?

## Tempo previsto
Con le risposte: codice, scaricamento, calcolo delle tre varianti e rapporto in circa 15-20 minuti del mio tempo.
