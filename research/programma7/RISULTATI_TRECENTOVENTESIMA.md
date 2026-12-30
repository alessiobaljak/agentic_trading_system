# Prova 320 — risultati (la febbre dei compratori turchi)

Calcolo del 30 dicembre 2026, solo periodo di sviluppo (fino al 31 dicembre 2024). Conto da 1.000 USDT.

### Riepilogo
**NON PROMETTENTE**, tutte e tre le varianti. A e C perdono circa il 31%; B guadagna il 10,6% composto ma perde nel 2023 e nel 2024, con t robusto 0,56 e probabilità 0,72. Il periodo chiuso non va aperto. Il rifacimento con i giorni riempiti (punto 5) non scatta: t robusto sotto 2,5 e 2022 positivo in tutte.

| variante | netto composto | discesa | prezzi peggiori | Sharpe (52 sett.) | t robusto | probabilità | costo medio annuo (spese) | esame |
|---|---|---|---|---|---|---|---|---|
| A | -31,2% | -39,7% | -49,4% | -0,40 | -0,81 | 0,20 | +3,8% | non promettente |
| B | +10,6% | -31,6% | -41,0% | 0,24 | 0,56 | 0,72 | +9,4% | non promettente |
| C | -31,8% | -36,7% | -46,1% | -0,49 | -1,00 | 0,13 | +2,5% | non promettente |

Gli anni dell'esame sono medie settimanali per 52, con le settimane ferme iniziali tolte: A: 2021 -30,9%, 2022 +24,0%, 2023 -5,0%, 2024 -31,3%; B: 2021 +41,3%, 2022 +10,2%, 2023 -7,1%, 2024 -13,9%; C: 2021 -48,7%, 2022 +10,3%, 2023 +4,5%, 2024 -19,1%.

### La prova come è scritta (citata, non riformulata) e scala di tempo
Scala: candele di un giorno; A e C decidono il lunedì, B ogni giorno. Regole intere in `TRECENTOVENTESIMA.md` (commit 1115f50, punti chiusi compresi).

> **Segnale**
> * Per ogni giorno `g`: `q(g)` = volume in lire della coppia `BTRY` / volume in USDT della coppia `BUSDT` a pronti.
> * `x = ln( media di q sugli ultimi W giorni chiusi / mediana di q sui 30 giorni che precedono la finestra )`.
> * Il cambio lira-dollaro è uguale per tutte le monete dello stesso giorno: ordinando le monete si annulla, quindi non si converte.
> * Le monete ammesse si ordinano per `x`; `n` = monete ammesse diviso 5, arrotondato per difetto. Le `n` più alte = con la febbre; le `n` più basse = senza.
>   Si usano quinti perché con 20-190 monete è il taglio che lascia almeno 4 monete per lato.

> **Le tre varianti (fisse)**
> | | A | B | C |
> |---|---|---|---|
> | Finestra `W` | 7 giorni | 1 giorno | 7 giorni |
> | Decisione | lunedì alle 00:00 UTC | ogni giorno alle 00:00 UTC | lunedì alle 00:00 UTC |
> | Tenuta | una settimana | 3 giorni, a tre fette di un terzo | una settimana |
> | Venduto | le `n` con la febbre | come A | come A |
> | Comprato | le `n` senza febbre | come A | **tutte le altre** ammesse |
> | Perché | la febbre di una settimana, pochi scambi | se la spinta rientra in pochi giorni | dice se il guadagno sta nel vendere la febbre |

> **Esecuzione, dimensione (conto da 1.000 USDT)**
> * Si opera sui perpetui all'**apertura** del giorno della decisione (la candela precedente è chiusa). Ordini a mercato.
> * Ogni lato vale il **50% del capitale** (lordo totale 100%, senza leva oltre uno). Peso per moneta: 50% diviso `max(numero di monete del lato, 5)`, quindi mai più del 10% su una
>   moneta. In B ogni fetta vale un terzo. Si scambia solo la differenza dal peso tenuto quando la moneta esce o entra; chi resta si riporta al peso alla decisione, e lo scambio si
>   paga. Minimi di Binance: BTC 100, ETH 20, le altre 5 USDT; un ordine sotto il minimo non si manda (la posizione resta com'è) e si conta.
> * Moneta tolta dal listino in posizione: chiusa all'ultima chiusura disponibile.

> **Costi**
> A mercato 0,05% più scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre, a ogni scambio. Funding vero del pannello, pagato o incassato secondo il lato; si riportano i giorni con
> funding stimato.

> **Chiuso prima del calcolo**
> Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Le 471 impronte dei dati tornano.
> 
> 1. **Variante C, lato comprato**: nel 2024 in 33 lunedì su 52 le comprate sono più di 100, cioè meno di 5 USDT l'una. In C il minimo di Binance **non** si applica al lato comprato (gli ordini sotto il minimo si contano): altrimenti C diventerebbe solo venduta e misurerebbe un'altra cosa. Se C passasse, non va avanti finché questo non è risolto.
> 2. **Lati uguali**: con 20-24 monete ammesse A e B hanno il 40% per lato (4 monete al 10%); in C il lato comprato vale quanto il venduto.
> 3. **Abbinamento**: stessa sigla, anche con 1000 davanti o nella colonna `_prima_del_`; LUNA a pronti → `LUNAUSDT` fino al 30 maggio 2022, poi `LUNA2USDT`; LUNC → `1000LUNCUSDT`; NEIRO → `NEIROUSDT`; BTTC → `1000BTTCUSDT`. USTC ammessa (non è più stabile).
> 4. **Candela valida** = volume sopra zero. Il segnale usa solo giorni fino a `d-1`; la candela di `d` serve solo a sapere se si può scambiare. Mediana del rapporto sui soli giorni validi (almeno 28). Parità in ordine alfabetico.
> 5. **28 giorni su 30** alla lettera: il buco di febbraio 2022 porta le monete da 39 a 26 per cinque lunedì; si riporta. Se una variante passa l'esame, o lo manca con il t robusto fra 2,5 e 3 o con il solo 2022 negativo, si rifà con i giorni riempiti prima di qualunque verdetto o revisione (backlog P72).
> 6. **B**: un solo conto, peso voluto = somma delle ultime tre fette, ricalcolato ogni giorno sul capitale; si scambia la differenza netta; fetta vuota con meno di 20 monete; il 4 gennaio 2021 si parte con una fetta.
> 7. **Capitale** = valore all'apertura prima degli scambi; prima riduzioni, poi aperture. Chiusure intere sempre eseguite; parziali e aperture sotto il minimo saltate e contate. Bitcoin (minimo 100) con più di 5 monete per lato non si apre quasi mai: si conta.
> 8. **Ultima uscita** all'apertura del 30 dicembre 2024 (31 con un giorno di ritardo). Serie settimanale = valore del conto da lunedì a lunedì, 208 settimane. Ritardo: stessa lista, aperture del giorno dopo o la prima disponibile.
> 9. **Funding** del giorno `g` sul valore all'apertura di `g`. Moneta sparita: chiusa all'ultima chiusura valida, con i costi.
> 10. **Riferimenti**: stesso universo, ritardo zero; «solo prezzo» = chiusura di `d-1` su chiusura di `d-1-W`, si vendono le più salite. Cancello sul motivo: rendimento netto totale 2021-2024 del riferimento pari o sopra quello della variante.
> 11. **Operazione** = moneta da quando entra in un lato a quando ne esce. «Senza la moneta migliore» = tolto il suo contributo. **Prezzi peggiori** = comprate al minimo e vendute al massimo del giorno, solo valutazione.
> 12. **Cancello sui conteggi veri**, da ridare esatti prima di ogni rendimento. A e C, lunedì attivi / monete minimo, mediana, massimo / coppie moneta-settimana: 2021 30 / 7, 20, 30 / 723; 2022 52 / 26, 51, 58 / 2.428; 2023 52 / 41, 65, 108 / 3.519; 2024 52 / 93, 131, 188 / 6.860. B, giorni attivi e coppie moneta-giorno: 217 e 5.266; 365 e 17.237; 365 e 25.269; 364 e 48.930. (La tabella più sopra contava i file mensili, non i giorni veri.)

### Implementazione (file, commit)
`research/programma7/trecentoventesima.py` (non ancora committato; calcolo sopra il commit 1115f50). Nessun caso: non serve un seme. Uscite in `research/programma7/risultati_trecentoventesima/`: `settimane_<variante>.csv.gz`, `operazioni_<variante>.csv.gz`, `controlli_serie.csv.gz`, `riepilogo.json`.
Cancello del punto 12: tutti i conteggi ridati esatti. Controlli contabili: per ogni settimana netto = lordo - spese - funding; la somma delle operazioni è uguale al risultato finale del conto. `tests/test_vault.py`: 4 superati.

### Varianti provate (numero totale, elenco, percorso del registro)
Tre (A, B, C), in `research/trials/trecentoventesima.csv`. Il registro ha 4 righe: la prima è il giro di A interrotto dal mio controllo contabile (il movimento di prezzo finiva nella settimana dopo), prima di leggere o salvare risultati; corretto il codice, parametri invariati. Nessuna variante in più.

### Risultati (per variante: operazioni o giorni, rendimento, discesa più grande, Sharpe su 365 giorni o 52 settimane, costo medio)
208 settimane per variante. Netto, lordo, spese e funding sono somme dei rendimenti settimanali (netto = lordo - spese - funding); accanto il composto. Funding positivo = pagato. Le operazioni stanno nell'anno di entrata.

**Variante A**

| anno | netto | composto | lordo | spese | funding | entrate | durata (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -17,8% | -18,9% | -15,0% | +1,9% | +0,9% | 135 | 13,8 | 50,4% | 16,05 USDT (+1,7%) | -19,26 USDT (-2,1%) |
| 2022 | +24,0% | +25,1% | +30,9% | +4,2% | +2,6% | 530 | 12,2 | 51,3% | 7,19 USDT (+0,8%) | -6,72 USDT (-0,7%) |
| 2023 | -5,0% | -5,8% | -0,1% | +4,6% | +0,3% | 837 | 11,5 | 47,7% | 4,44 USDT (+0,4%) | -4,24 USDT (-0,4%) |
| 2024 | -31,3% | -28,1% | -25,5% | +4,5% | +1,3% | 1613 | 11,5 | 50,2% | 2,28 USDT (+0,3%) | -2,61 USDT (-0,3%) |
| tutto | -30,1% | -31,2% | -9,7% | +15,3% | +5,1% | 3115 | 11,7 | 49,7% | 4,30 USDT (+0,5%) | -4,46 USDT (-0,5%) |

Uscite per anno: 2021: quinto 135; 2022: quinto 511, universo 17, tolta dal listino 2; 2023: quinto 811, universo 25, tolta dal listino 1; 2024: quinto 1469, fine 74, universo 66, tolta dal listino 4; tutto: quinto 2926, universo 108, fine 74, tolta dal listino 7.
Perdite peggiori per anno (moneta, lato, entrata, USDT): 2021: 1000SHIBUSDT venduto 2021-09-27 -209,83, SOLUSDT venduto 2021-07-26 -207,96, XRPUSDT venduto 2021-08-09 -56,96; 2022: DOGEUSDT venduto 2022-10-24 -45,33, ALICEUSDT venduto 2022-03-14 -32,05, ICPUSDT comprato 2022-04-25 -30,18; 2023: GALAUSDT venduto 2023-01-09 -39,31, SOLUSDT venduto 2023-01-09 -38,38, STORJUSDT venduto 2023-09-04 -36,43; 2024: WLDUSDT venduto 2024-02-05 -48,12, AGIXUSDT venduto 2024-02-12 -27,00, ENSUSDT venduto 2024-01-01 -26,68; tutto: 1000SHIBUSDT venduto 2021-09-27 -209,83, SOLUSDT venduto 2021-07-26 -207,96, XRPUSDT venduto 2021-08-09 -56,96.
Lato comprato e venduto (USDT, sull'intero periodo): comprato: prezzo 247,4, spese 71,6, funding 106,8; venduto: prezzo -372,3, spese 69,2, funding -60,2.
Le 5 monete che pesano di più (somma dei contributi settimanali): 1000SHIBUSDT -15,0%, AVAXUSDT +13,5%, RVNUSDT +12,7%, XRPUSDT -12,5%, SOLUSDT -12,0%. Senza la migliore (AVAXUSDT): somma -43,6%, composto -39,8%.
Cinque settimane peggiori: 2021-10-04 -18,2%, 2024-11-18 -9,3%, 2021-09-06 -8,6%, 2024-02-12 -6,9%, 2022-01-24 -5,8%.
Giorni di crollo (da apertura ad apertura; il 19 maggio 2021 il conto era fermo): 2021-05-19 +0,0%, 2022-05-09 +3,9%, 2022-05-10 +1,8%, 2022-05-11 +3,1%, 2022-05-12 -2,1%, 2022-05-13 +0,8%, 2022-11-08 +0,5%, 2022-11-09 +1,2%, 2024-08-05 -1,0%.
Settimane a zero 22; esposizione lorda media 87%. Ordini mandati 6403; saltati sotto il minimo 1572 (di cui Bitcoin 61); in C comprate eseguite sotto il minimo 0; rimandati per candela mancante 22; chiuse perché tolte dal listino 7; posizioni toccate da un buco 7; giorni-posizione con funding stimato 173 su 36486.

**Variante B**

| anno | netto | composto | lordo | spese | funding | entrate | durata (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | +25,4% | +27,2% | +31,3% | +5,5% | +0,3% | 579 | 5,7 | 51,1% | 6,53 USDT (+0,6%) | -5,85 USDT (-0,5%) |
| 2022 | +10,2% | +8,4% | +24,6% | +10,5% | +3,9% | 2029 | 5,3 | 50,9% | 3,48 USDT (+0,3%) | -3,48 USDT (-0,3%) |
| 2023 | -7,1% | -7,3% | +5,5% | +11,2% | +1,4% | 3421 | 4,8 | 50,5% | 1,62 USDT (+0,1%) | -1,72 USDT (-0,1%) |
| 2024 | -13,9% | -13,5% | -1,9% | +10,5% | +1,5% | 6043 | 5,1 | 50,5% | 1,05 USDT (+0,1%) | -1,13 USDT (-0,1%) |
| tutto | +14,6% | +10,6% | +59,4% | +37,7% | +7,1% | 12072 | 5,1 | 50,6% | 1,89 USDT (+0,2%) | -1,91 USDT (-0,2%) |

Uscite per anno: 2021: quinto 579; 2022: quinto 1989, universo 39, tolta dal listino 1; 2023: quinto 3366, universo 53, tolta dal listino 2; 2024: quinto 5828, universo 137, fine 73, tolta dal listino 5; tutto: quinto 11762, universo 229, fine 73, tolta dal listino 8.
Perdite peggiori per anno (moneta, lato, entrata, USDT): 2021: SOLUSDT venduto 2021-08-17 -114,17, SOLUSDT venduto 2021-07-17 -59,50, TLMUSDT_prima_del_2023-03-29 venduto 2021-09-19 -51,07; 2022: BELUSDT venduto 2022-05-26 -126,49, DOGEUSDT venduto 2022-10-18 -47,37, AXSUSDT venduto 2022-03-23 -32,76; 2023: GALAUSDT venduto 2023-01-08 -53,59, SXPUSDT venduto 2023-03-29 -47,51, GRTUSDT venduto 2023-02-04 -37,94; 2024: XLMUSDT venduto 2024-11-14 -33,85, XRPUSDT venduto 2024-11-13 -17,09, HBARUSDT venduto 2024-11-14 -16,90; tutto: BELUSDT venduto 2022-05-26 -126,49, SOLUSDT venduto 2021-08-17 -114,17, SOLUSDT venduto 2021-07-17 -59,50.
Lato comprato e venduto (USDT, sull'intero periodo): comprato: prezzo 534,2, spese 240,2, funding 143,7; venduto: prezzo 140,1, spese 233,6, funding -48,8.
Le 5 monete che pesano di più (somma dei contributi settimanali): DOTUSDT +17,1%, SOLUSDT -14,3%, MATICUSDT -9,4%, LUNAUSDT +9,0%, GRTUSDT -7,8%. Senza la migliore (DOTUSDT): somma -2,5%, composto -6,8%.
Cinque settimane peggiori: 2021-10-25 -7,8%, 2022-05-23 -7,4%, 2024-04-01 -4,4%, 2023-03-27 -3,9%, 2022-04-04 -3,5%.
Giorni di crollo (da apertura ad apertura; il 19 maggio 2021 il conto era fermo): 2021-05-19 +0,0%, 2022-05-09 +2,4%, 2022-05-10 +1,8%, 2022-05-11 +6,0%, 2022-05-12 +2,1%, 2022-05-13 +2,0%, 2022-11-08 -0,0%, 2022-11-09 +1,0%, 2024-08-05 -1,0%.
Settimane a zero 20; esposizione lorda media 79%. Ordini mandati 42955; saltati sotto il minimo 29750 (di cui Bitcoin 646); in C comprate eseguite sotto il minimo 0; rimandati per candela mancante 178; chiuse perché tolte dal listino 8; posizioni toccate da un buco 23; giorni-posizione con funding stimato 259 su 61374.

**Variante C**

| anno | netto | composto | lordo | spese | funding | entrate | durata (giorni) | quota vinte | vincita media | perdita media |
|---|---|---|---|---|---|---|---|---|---|---|
| 2021 | -28,1% | -27,0% | -26,0% | +1,3% | +0,9% | 143 | 49,8 | 49,0% | 10,30 USDT (+1,2%) | -14,44 USDT (-1,6%) |
| 2022 | +10,3% | +9,7% | +15,9% | +2,8% | +2,8% | 549 | 31,5 | 48,3% | 5,01 USDT (+0,6%) | -3,72 USDT (-0,5%) |
| 2023 | +4,5% | +4,2% | +8,4% | +3,0% | +0,9% | 899 | 29,1 | 49,7% | 2,42 USDT (+0,3%) | -2,60 USDT (-0,3%) |
| 2024 | -19,1% | -18,3% | -15,0% | +3,1% | +1,0% | 1699 | 26,0 | 50,1% | 1,52 USDT (+0,2%) | -1,72 USDT (-0,2%) |
| tutto | -32,4% | -31,8% | -16,7% | +10,1% | +5,5% | 3290 | 28,8 | 49,6% | 2,71 USDT (+0,3%) | -2,86 USDT (-0,4%) |

Uscite per anno: 2021: quinto 139, universo 2, tolta dal listino 1, fine 1; 2022: quinto 511, universo 36, tolta dal listino 2; 2023: quinto 823, universo 74, tolta dal listino 2; 2024: quinto 1371, fine 186, universo 134, tolta dal listino 8; tutto: quinto 2844, universo 246, fine 187, tolta dal listino 13.
Perdite peggiori per anno (moneta, lato, entrata, USDT): 2021: 1000SHIBUSDT venduto 2021-09-27 -206,43, SOLUSDT venduto 2021-07-26 -197,75, XRPUSDT venduto 2021-08-09 -55,84; 2022: DOGEUSDT venduto 2022-10-24 -37,71, ALICEUSDT venduto 2022-03-14 -26,75, SANDUSDT venduto 2022-01-24 -24,54; 2023: GALAUSDT venduto 2023-01-09 -31,46, SOLUSDT venduto 2023-01-09 -30,43, STORJUSDT venduto 2023-09-04 -29,71; 2024: WLDUSDT venduto 2024-02-05 -43,20, AGIXUSDT venduto 2024-02-12 -24,28, XLMUSDT venduto 2024-11-18 -23,99; tutto: 1000SHIBUSDT venduto 2021-09-27 -206,43, SOLUSDT venduto 2021-07-26 -197,75, XRPUSDT venduto 2021-08-09 -55,84.
Lato comprato e venduto (USDT, sull'intero periodo): comprato: prezzo 210,5, spese 21,0, funding 103,5; venduto: prezzo -402,9, spese 60,7, funding -59,8.
Le 5 monete che pesano di più (somma dei contributi settimanali): SOLUSDT -16,3%, 1000SHIBUSDT -12,8%, AVAXUSDT +12,8%, GRTUSDT -12,1%, XRPUSDT -11,4%. Senza la migliore (AVAXUSDT): somma -45,1%, composto -40,0%.
Cinque settimane peggiori: 2021-10-04 -21,1%, 2024-11-18 -7,7%, 2021-09-06 -5,6%, 2024-02-12 -5,1%, 2021-08-09 -4,9%.
Giorni di crollo (da apertura ad apertura; il 19 maggio 2021 il conto era fermo): 2021-05-19 +0,0%, 2022-05-09 +3,3%, 2022-05-10 +2,0%, 2022-05-11 +1,8%, 2022-05-12 -2,3%, 2022-05-13 +0,6%, 2022-11-08 +0,2%, 2022-11-09 +1,1%, 2024-08-05 -1,3%.
Settimane a zero 22; esposizione lorda media 88%. Ordini mandati 13157; saltati sotto il minimo 819 (di cui Bitcoin 30); in C comprate eseguite sotto il minimo 9183; rimandati per candela mancante 29; chiuse perché tolte dal listino 13; posizioni toccate da un buco 14; giorni-posizione con funding stimato 373 su 94780.

Aperture saltate del tutto per il minimo: A 68, B 1502 (conteggio dei tentativi), C 0.

**Controlli scritti prima** (netto composto, stessa struttura)

| variante | la variante | un giorno di ritardo | febbre in dollari | solo prezzo | cancello sul motivo |
|---|---|---|---|---|---|
| A | -31,2% | -31,5% | -16,7% | -27,6% | non superato |
| B | +10,6% | -13,5% | -38,7% | -33,8% | superato |
| C | -31,8% | -32,6% | -23,4% | -17,9% | non superato |

- A, ritardo: discesa -42,5%, Sharpe -0,42; netto per anno 2021 -20,5%, 2022 +30,1%, 2023 -14,3%, 2024 -26,4%.
- A, dollari: discesa -40,0%, Sharpe -0,11; netto per anno 2021 -24,9%, 2022 +9,4%, 2023 +11,0%, 2024 -4,8%.
- A, prezzo: discesa -40,1%, Sharpe -0,25; netto per anno 2021 -27,1%, 2022 +6,6%, 2023 +15,2%, 2024 -16,7%.
- B, ritardo: discesa -40,7%, Sharpe -0,18; netto per anno 2021 +20,8%, 2022 +0,8%, 2023 -12,2%, 2024 -19,7%.
- B, dollari: discesa -43,6%, Sharpe -0,53; netto per anno 2021 -37,5%, 2022 +8,5%, 2023 -2,5%, 2024 -9,6%.
- B, prezzo: discesa -46,3%, Sharpe -0,72; netto per anno 2021 -8,7%, 2022 -14,9%, 2023 -19,4%, 2024 +5,3%.
- C, ritardo: discesa -38,5%, Sharpe -0,55; netto per anno 2021 -26,9%, 2022 +15,6%, 2023 -5,9%, 2024 -17,2%.
- C, dollari: discesa -42,4%, Sharpe -0,25; netto per anno 2021 -35,4%, 2022 +0,8%, 2023 +13,0%, 2024 +2,6%.
- C, prezzo: discesa -33,3%, Sharpe -0,19; netto per anno 2021 -24,9%, 2022 +6,5%, 2023 +21,2%, 2024 -16,2%.

Correlazione di rango media fra il segnale in lire e il rendimento del perpetuo: A e C 0,06, B 0,10. Il segnale non è il solito rialzo.

### Variante migliore e sua sensibilità alle varianti vicine
B (+10,6% composto, discesa -31,6%), non promettente. Con un giorno di ritardo passa a -13,5%; senza la moneta migliore (DOT) a -6,8%; il guadagno è del 2021 e 2022 e viene soprattutto dal lato comprato. A e C (finestra di 7 giorni) perdono entrambe circa il 31%: il risultato di B non regge nelle varianti vicine. B supera i due riferimenti (cancello sul motivo), ma l'esame no. Le spese sono la voce più pesante di B (-37,7 punti contro un lordo di +59,4).

### Anomalie e possibili errori di motore o dati
- Nessun errore del pannello o del caricatore trovato.
- Febbraio 2022: per il 28 su 30 le monete scendono da 39 a 26 per cinque lunedì (punto 5).
- Due vendite del 2021 (1000SHIB e SOL, circa -200 USDT l'una in A e C) pesano molto: con poche monete il peso è il 10% l'una e la moneta raddoppia. La settimana del 4 ottobre 2021 fa -18% in A e -21% in C.
- Coppia a pronti e perpetuo lontani oltre il 10% solo in singoli giorni (per esempio BEL il 28 maggio 2022): non toccano il segnale, che usa solo i volumi a pronti.
- In B la maggior parte degli ordini di aggiustamento resta sotto i 5 USDT e non si manda: il conto reale segue i pesi solo in parte.

### Varianti non previste che proporrei (non eseguite)
Nessuna. In particolare il verso non si inverte dopo aver visto i numeri.

### Domande aperte
Nessuna che blocchi l'esito.

### Letture delle regole che ho dovuto scegliere (oltre ai 12 punti chiusi)
1. Riferimento in dollari: la mediana usa i giorni con volume in dollari sopra zero.
2. Il movimento di prezzo sta nel giorno in cui avviene; quello attraverso un buco nel giorno prima della candela che ricompare.
3. «Netto» per anno = somma dei rendimenti settimanali; il composto è accanto.
4. Un cambio di lato chiude un'operazione e ne apre una; le spese dell'ordine si dividono in proporzione al valore.
5. «Le 5 monete che pesano di più» = per contributo in valore assoluto.
6. Prezzi peggiori: minimo o massimo del giorno rispetto all'apertura dopo gli scambi, contro il massimo precedente del conto alle aperture. Discesa: sul conto alle aperture di ogni giorno.
7. Un ordine senza candela resta in attesa e si fa alla prima apertura, con il peso dell'ultima decisione e il capitale di quel momento.
8. Tipi di uscita: «quinto» (ancora ammessa), «universo» (non più ammessa), «fermo», «tolta dal listino», «fine».

