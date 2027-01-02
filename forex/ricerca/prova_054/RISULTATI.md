# Prova 054: il venerdì pomeriggio contro il movimento della settimana, 48 coppie

Calcolata il 2 gennaio 2027 sul 2016-2024 (il 2015 solo storia). Il 2025-2026 non è stato aperto né letto.

## Riepilogo
**Versione fissata A, tutte le 48 coppie: esame intero: no.**

| Condizione | Soglia | A |
|---|---|---|
| Guadagno netto | positivo | -4,50% l'anno, 10.000 $ diventano 6.612 $: **no** |
| Anni in perdita | nessuno | 2017, 2018, 2019, 2020, 2022, 2023, 2024: **no** |
| t robusto | da 3 | -1,69: **no** |
| Probabilità che non sia fortuna | da 0,80 | 0,02: **no** |

Prima delle spese ogni operazione guadagna in media 0,73 punti base (centesimi di punto percentuale); le spese e gli interessi ne tolgono 4,28; dopo restano -3,55. L'ipotesi scritta nelle regole era di 10 punti base lordi. Nessuna delle tre versioni, su nessuno dei tre gruppi, passa; nessuna coppia da sola passa.

## La prova come è scritta
Regole in `forex/ricerca/prova_054/REGOLE.md` (salvate nel commit `02b5e3d0`). Venerdì alle 15:00 di New York si misura il movimento dalla chiusura del venerdì prima, diviso per quello tipico di una settimana. Sopra la soglia si vende la coppia, sotto si compra. Si entra a mercato e si esce il lunedì alle 9:00 (versione C: il martedì alle 16:00). Letture scelte in `forex/ricerca/prova_054/AMBIGUITA.md`, chiuse prima di ogni rendimento.

## Implementazione
File in `/home/user/agentic_trading_system/forex/ricerca/prova_054/`, non salvati in git (il salvataggio spetta alla sessione principale):
`motore.py`, `calcolo.py`, `controllo_mano.py`, `controllo_mano.md`, `varianti.csv`, `serie_A.csv`, `serie_B.csv`, `serie_C.csv`, `serie_coppie_A.csv.gz`, `per_coppia.csv`, `operazioni_A.csv.gz`, `operazioni_B.csv.gz`, `operazioni_C.csv.gz`, `riassunto.json`, `settimane_saltate.csv`. Seme 54.

### Controllo a mano (fatto prima del calcolo intero)
Tre operazioni scelte a caso e rifatte dai minuti senza i conti del motore: segnale, ora, prezzi, spese, interessi (dalla tabella dei tassi) e cambio in dollari. Tutte uguali al motore. Ripetuto dopo la correzione dei nomi dei campi: uguale.

| Caso | Coppia | Venerdì | Lato | z | Entrata (New York) | Uscita (New York) | Differenza (punti base) | Scarto per ordine | Notti | Interessi (punti base) | Netto senza interessi (punti base) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| acquisto | EURUSD | 2019-03-08 | compra | -1,13 | ven 15:01 | lun 11/03 09:00 | 1,03 | 0,20 | 1 | -0,979 | -5,96 |
| vendita | USDTRY | 2017-09-29 | vende | +1,62 | ven 15:01 | lun 02/10 09:00 | 2,58 | 1,00 | 1 | +0,799 | -46,92 |
| fra i due cambi d'ora | GBPJPY | 2020-03-13 | compra | -1,99 | ven 15:01 | lun 16/03 09:00 | 3,35 | 0,20 | 1 | -0,111 | -286,57 |

La notte è in tutti e tre i casi. Protezioni non ce ne sono.

## Versioni provate
Tre, quelle dichiarate: A (soglia 1, uscita lunedì), B (soglia 2, uscita lunedì), C (soglia 1, uscita martedì). Registro in `forex/ricerca/prova_054/varianti.csv`. Due lanci si sono interrotti per due errori nei nomi dei campi del mio programma, prima di produrre un rendimento: le loro sei righe «errore» restano nel registro. Il terzo lancio ha scritto nove righe (tre versioni per tre gruppi).

## Risultati

### Per versione e gruppo
| Gruppo, versione | Operazioni | Rendimento l'anno | Discesa più grande | Sharpe | t robusto | Probabilità | Mesi in guadagno su 100 | Lordo per operazione (pb) | Netto per operazione (pb) | Conto finale | Esame |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 48, **A** | 6.290 | -4,50% | -41,6% | -0,58 | -1,69 | 0,02 | 38,9 | 0,73 | -3,55 | 6.612 $ | no |
| 48, B | 1.139 | -1,85% | -20,4% | -0,33 | -1,00 | 0,07 | 48,1 | -3,26 | -7,48 | 8.454 $ | no |
| 48, C | 6.290 | -4,95% | -42,7% | -0,41 | -1,16 | 0,07 | 42,6 | 2,46 | -2,84 | 6.336 $ | no |
| 28, A | 3.820 | +0,14% | -17,7% | 0,05 | 0,16 | 0,44 | 50,9 | 2,93 | 0,07 | 10.122 $ | no |
| 28, B | 695 | -0,89% | -13,7% | -0,19 | -0,55 | 0,17 | 50,0 | -1,42 | -4,24 | 9.231 $ | no |
| 28, C | 3.820 | -1,04% | -21,1% | -0,07 | -0,21 | 0,30 | 48,1 | 2,73 | -0,56 | 9.105 $ | no |
| 20, A | 2.470 | -6,22% | -46,9% | -1,12 | -3,36 | 0,00 | 31,5 | -2,67 | -9,15 | 5.615 $ | no |
| 20, B | 444 | -1,57% | -13,9% | -0,53 | -1,59 | 0,03 | 29,6 | -6,15 | -12,55 | 8.674 $ | no |
| 20, C | 2.470 | -4,57% | -39,4% | -0,55 | -1,64 | 0,04 | 38,0 | 2,05 | -6,38 | 6.568 $ | no |

pb = punti base. Lordo e netto sono medie semplici sulle operazioni. Pesate con le quote: A 48 coppie lordo 1,25 e netto -3,02; B -1,61 e -5,80; C 2,16 e -3,12.

### Per anno (rendimento composto, in percento)
| Gruppo, versione | 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|---|
| 48, A | 1,3 | -4,5 | -15,0 | -3,2 | -7,3 | 3,2 | -6,8 | -1,6 | -5,4 |
| 48, B | -4,6 | -0,7 | -3,7 | -1,5 | -5,9 | 7,6 | -2,2 | 0,6 | -5,6 |
| 48, C | -9,3 | -1,2 | -17,7 | 5,0 | 17,0 | 4,2 | -23,8 | 1,8 | -13,5 |
| 28, A | 4,5 | -1,8 | -4,9 | -0,0 | -3,2 | 4,2 | 6,2 | 1,2 | -4,2 |
| 28, B | -4,0 | 0,3 | -0,1 | -0,8 | -4,6 | 3,1 | 2,6 | 1,5 | -5,6 |
| 28, C | -11,5 | 3,4 | -5,1 | 1,8 | 16,5 | 4,8 | -12,5 | 5,9 | -9,0 |
| 20, A | -4,7 | -4,0 | -12,5 | -5,1 | -12,4 | 2,7 | -11,8 | -3,2 | -3,7 |
| 20, B | -0,7 | -1,0 | -3,6 | -1,0 | -4,0 | 4,6 | -5,3 | -0,9 | -2,0 |
| 20, C | -2,3 | -6,2 | -13,0 | 2,2 | 2,5 | 5,4 | -16,0 | -2,8 | -8,5 |

Operazioni per anno, A: 756, 732, 723, 780, 785, 695, 747, 316 (2023), 756. B: 132, 106, 104, 112, 234, 118, 164, 50, 119.

### Spese, interessi e parti del movimento (48 coppie, per operazione, in punti base)
| | A | B | C |
|---|---|---|---|
| Differenza fra acquisto e vendita (con commissione) | 3,18 | 3,25 | 3,99 |
| Scarto sui due ordini | 0,89 | 0,92 | 0,89 |
| Interessi pagati | -0,40 | -0,29 | -0,81 |
| Interessi incassati | 0,19 | 0,24 | 0,38 |
| Venerdì sera (entrata - chiusura), senza spese | 0,60 | 1,10 | 0,60 |
| Salto del fine settimana | 0,61 | -2,40 | 0,61 |
| Dalla riapertura all'uscita | -0,50 | -2,06 | 1,21 |

A in percento del conto l'anno: lordo +1,80; differenza -4,56; scarto -1,29; interessi pagati -0,59 e incassati +0,27; netto (somma semplice) -4,36. Volume circa 144 volte il conto l'anno. Acquisti 3.048 su 6.290. Venerdì con operazioni 438, al massimo 39 operazioni in un venerdì. Ordini con la spesa per 3 per notizie: 6.

### Conti accanto
| | A | B | C |
|---|---|---|---|
| Differenza doppia: rendimento l'anno (48) | -8,76% (Sharpe -1,17) | -2,80% (-0,51) | -10,23% (-0,93) |
| Lira turca, 20 punti in più (48) | -4,57% (-0,58) | -1,86% (-0,33) | -5,10% (-0,42) |
| 7 ottobre 2016 | -0,26% | -0,14% | -0,26% |
| 3 gennaio 2019 (giovedì) | 0 | 0 | 0 |
| 5 agosto 2024 | -6,56% | -7,68% | -3,01% |
| Perdita peggiore dentro il giorno | -7,3% (5/8/2024) | -9,0% | -7,3% |
| Leva massima (all'apertura) | 4,0 | 4,0 | 4,0 |
| Esposizione netta massima su una valuta (dollaro) | 3,8 volte | 2,8 volte | 3,8 volte |

Con la differenza doppia anche il gruppo delle 28 va in perdita (A -2,16% l'anno). La lira non cambia nessun esito. Il 15 gennaio 2015 non è calcolato (le regole usano il 2015 solo come storia).

Esposizione netta massima per valuta, A: dollaro 3,78, euro 3,0, yen 2,25, australiano, canadese e franco 1,75.

### Per valuta (48 coppie, dollari sull'intero periodo, A / B / C)
Ogni operazione conta in tutte e due le sue valute, quindi le somme non si sommano fra loro. Totale: -3.388 / -1.546 / -3.664.

Dollaro americano -2116 / -687 / -1998; euro -930 / -149 / -1480; fiorino -748 / -267 / -459; rand -578 / -197 / -158; zloty -538 / -243 / -691; yen -531 / -605 / -191; peso -484 / -116 / -442; corona ceca -475 / -195 / -700; lira turca -229 / 31 / -489; Singapore -208 / -74 / -109; corona danese -125 / -17 / -250; canadese -122 / -99 / -194; corona svedese -106 / 85 / -12; Hong Kong -76 / -30 / -64; corona norvegese -64 / -76 / 386; sterlina 17 / -236 / -555; franco 114 / -376 / -569; australiano 168 / 13 / 451; neozelandese 255 / 146 / 194.

Il dollaro americano compare nel 62% della perdita di A.

### Per coppia nel conto delle 48 (dollari sull'intero periodo, A / B / C)
AUDCAD 40/6/144; AUDCHF 27/-10/-61; AUDJPY -18/-86/-25; AUDNZD 4/-45/-64; AUDUSD 117/90/245; CADCHF -57/-82/-108; CADJPY 4/26/158; CHFJPY 19/-64/73; EURAUD 2/56/97; EURCAD -35/-30/-82; EURCHF 31/11/-168; EURCZK -253/-103/-322; EURDKK -53/-9/-61; EURGBP 99/-74/-35; EURHUF -391/-147/-227; EURJPY -13/-24/-128; EURNOK 31/-54/191; EURNZD -8/79/-44; EURPLN -235/-88/-342; EURSEK 18/53/114; EURTRY -110/179/-369; EURUSD -13/1/-104; GBPAUD -4/2/115; GBPCAD -120/-64/-189; GBPCHF 26/-115/-256; GBPJPY -59/-66/-135; GBPNZD 57/79/224; GBPUSD 19/2/-280; NZDCAD 80/4/-23; NZDCHF 77/-7/41; NZDJPY 74/-88/159; NZDUSD -28/124/-99; SGDJPY -114/-44/-79; USDCAD -35/40/-95; USDCHF -8/-110/-91; USDCZK -221/-92/-378; USDDKK -72/-9/-188; USDHKD -76/-30/-64; USDHUF -357/-120/-233; USDJPY -34/-103/51; USDMXN -484/-116/-442; USDNOK -95/-22/195; USDPLN -302/-156/-348; USDSEK -124/32/-126; USDSGD -94/-30/-30; USDTRY -120/-147/-120; USDZAR -188/-41/110; ZARJPY -390/-156/-268.

### Ogni coppia da sola (1 volta il conto)
Chiudono in guadagno: 15 su 48 (A), 18 (B), 15 (C). Passano l'esame: nessuna. In A nessuna ha meno di 2 anni in perdita. Tutti i numeri in `forex/ricerca/prova_054/per_coppia.csv`.

| A | Coppia, rendimento l'anno (Sharpe, anni in perdita su 9) |
|---|---|
| Prime cinque | AUDUSD +1,01% (0,52; 2), GBPNZD +0,65% (0,32; 5), NZDCAD +0,48% (0,30; 4), GBPAUD +0,42% (0,17; 3), EURGBP +0,32% (0,18; 2) |
| Ultime cinque | EURCZK -1,87% (-1,12; 9), USDHUF -2,39% (-0,88; 8), EURHUF -2,63% (-1,39; 8), ZARJPY -3,13% (-0,63; 7), USDMXN -3,49% (-0,97; 9) |

## Sensibilità alle versioni vicine
* Soglia 2 invece di 1: meno operazioni, perdita più piccola in totale, ma ogni operazione va peggio (lordo -3,26 contro 0,73): un movimento più grande non si è girato di più.
* Uscita il martedì: il lordo sale a 2,46, ma le spese restano più alte (3,99 di differenza, più gli interessi) e il netto resta negativo.
* Le tre versioni concordano: perdono sulle 48 coppie.

## Settimane saltate per prezzi mancanti (coppie-venerdì, 48 coppie)
Contate in ordine: la prima causa trovata.

| Anno | Coppie-venerdì | Manca il prezzo del venerdì prima delle 15:00 | Manca quello della settimana prima | Storia insufficiente | Manca l'entrata |
|---|---|---|---|---|---|
| 2016 | 2.496 | 3 | 0 | 0 | 34 |
| 2017 | 2.496 | 12 | 9 | 0 | 15 |
| 2018 | 2.496 | 1 | 0 | 0 | 18 |
| 2019 | 2.496 | 9 | 4 | 0 | 6 |
| 2020 | 2.448 | 8 | 1 | 0 | 15 |
| 2021 | 2.496 | 18 | 11 | 4 | 41 |
| 2022 | 2.496 | 2 | 2 | 5 | 17 |
| 2023 | 2.448 | 529 | 192 | 465 | 110 |
| 2024 | 2.496 | 46 | 3 | 0 | 15 |

## Anomalie e possibili errori
* **2023**: circa metà delle coppie-venerdì saltate (1.296 su 2.448). Il giudizio su quell'anno poggia su 316 operazioni invece di circa 750.
* Uscite più tardi del previsto (una notte in più o oltre): 34 in A, 2 in B, 104 in C (la C esce alle 16:00, dove nel 2023 i prezzi possono mancare). Una sola in A è andata oltre il venerdì dopo (settimana senza prezzi del febbraio 2017).
* Estremi di A: EURTRY e USDTRY +10,8% e +10,4% (entrata del 19 marzo 2021), -5,1% e -5,0% (10 agosto 2018). Non confrontati con una seconda fonte.
* Identità controllata sulle operazioni di A: lordo - differenza - scarto + interessi = netto, errore massimo 2 su 100 milioni (arrotondamento).
* Nessun errore trovato negli strumenti comuni. Il blocco sulle prove indipendenti non ha fermato nessun comando.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Fatti per la scheda
* Nel 2023, su 2.448 coppie-venerdì (48 coppie), l'ultimo prezzo prima delle 15:00 di New York del venerdì è più vecchio di 30 minuti in 529 casi; negli altri anni 2016-2024 al massimo in 46.
* Nel 2023 i prezzi delle 16:00 di New York (ultimo entro 30 minuti) mancano tanto che in 465 coppie-venerdì ci sono meno di 40 variazioni giornaliere sugli ultimi 60 giorni.

## Che cosa non è verificato
* Il revisore non ha ancora guardato la prova.
* I conti rifatti a mano sono tre; quote, conto giornaliero, perdita dentro il giorno ed esposizioni non hanno un secondo calcolo indipendente.
* La perdita dentro il giorno usa le chiusure dei minuti, non i minimi e i massimi.
* La spesa dei venerdì pomeriggio viene dalla tabella comune (un mese a campione per anno), non dagli scambi veri di quei venerdì.
* Il 2025-2026 non è stato guardato.

## Letture delle regole che ho dovuto scegliere
Sono le 18 di `forex/ricerca/prova_054/AMBIGUITA.md`. Le più pesanti: la finestra di 30 minuti applicata anche al prezzo della settimana prima e ai prezzi della storia; la C esce il secondo giorno di calendario (mercoledì dopo un lunedì di festa); il numero di operazioni che fissa la quota è quello dentro il gruppo calcolato.
