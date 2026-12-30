# Prova 325: la rottura nelle monete affollate (risultati)

Calcolata il 30 dicembre 2026, solo 2021-2024. Non promettente: nessuna variante passa, né da sola né come compagna.

### Riepilogo

* Da sole perdono tutte: A -78.6%, B -32.6%, C -100.0% (conto azzerato il 2023-12-05).
* Il motivo dichiarato non regge: le stesse regole sulle 20 monete con il funding più basso fanno +144.1%. Il funding pagato (A: 781 USDT) vale più di tutto il lordo (147 USDT).
* Nelle 21 settimane in cui F5 perde più del 5% la media è positiva in A (+7.48%) e B (+4.84%), negativa in C; nelle altre settimane A, B e C perdono in media.
* Come compagna: nessuna passa con nessuna base. A e B mancano due criteri (guadagno di Sharpe di almeno 0,10; meglio della base + 20% Bitcoin), quindi non si rifà con le ore complete.

### La prova come è scritta (citata, non riformulata) e scala di tempo

Scala: decisione alle 00:00, esecuzione su candele a 1 ora.

>
> Scritta il 30 dicembre 2026 da strategy-scout, prima di ogni calcolo. Strategia cercata come compagna di F5 (richiesta del proprietario del 30 dicembre).
>
> ## Perché
> Le monete con il funding alto sono quelle dove si paga di più per stare comprati, e dove chi incassa il funding sta venduto allo scoperto. Se il prezzo supera il massimo dei giorni prima, chi è venduto deve ricomprare (stop, margine): la ricompra spinge ancora. Si entra solo a rottura avvenuta, quindi senza rotture non si spende niente. Perde dall'altra parte chi è costretto a ricomprare.
> Fonti: circostanze di mercato passate dall'incarico (salita larga, esplosioni di poche monete spesso affollate di compratori); Fracassi e Kogan, «Pure Momentum in Cryptocurrency Markets» (chi opera in perpetui insegue il movimento); regole di rottura e uscita da Faith, «Way of the Turtle» (2007) e uscita «a lampadario» di Le Beau.
> Parenti (solo nomi): 34, 37, 184, 185, 294, 312, 319 e le prove 306, 310. Domanda diversa: la rottura **solo** fra le monete con il funding più alto del momento, come copertura dei rialzi.
>
> ## Dati e universo
> * Giornalieri: `research/src/vault.py`, `pannello_sviluppo()`; orari: `ore_sviluppo(simbolo)`. Calcolo dal 1° gennaio 2021 al 31 dicembre 2024 (il 2020 serve solo per le finestre). Il 2025-2026 resta chiuso.
> * Universo del giorno d: fuori `non_monete` e BTCUSDT; almeno 60 chiusure giornaliere fino a d−1; le 100 con la media di `quote_volume` più alta nei giorni d−30..d−1.
> * Affollate del giorno d: le 20 monete dell'universo con la somma del funding dei giorni d−7..d−1 più alta, solo se la somma è positiva.
>
> ## Segnale ed esecuzione
> * Alle 00:00 UTC del giorno d, per ogni affollata non già in portafoglio e non uscita negli ultimi 7 giorni: ordine d'acquisto a scatto al livello = massimo più alto dei giorni d−n..d−1. Vale solo il giorno d.
> * Scatta nella prima candela di un'ora in cui il massimo **supera** il livello; prezzo = il più alto fra il livello e l'apertura di quell'ora, a mercato (0,05% e scarto).
> * Stop: M − 2 × A, dove A è la media delle escursioni vere giornaliere dei 14 giorni fino a d−1 (fissa per tutta la posizione) e M è il più alto fra il prezzo d'entrata e le chiusure giornaliere dopo l'entrata; si aggiorna alle 00:00. Scatta a mercato se il minimo di un'ora tocca lo stop; se l'ora apre sotto, al prezzo d'apertura. Se nella candela d'entrata il minimo è sotto lo stop, si esce allo stop (caso peggiore). Lo stop cambia solo alle 00:00.
> * Uscita a tempo: apertura delle 00:00 del giorno d+7.
> * Misura: ogni posizione il 10% del valore del conto alle 00:00 del giorno d; al massimo 10 posizioni. Nella stessa ora entra prima chi ha il funding più alto. Piene le 10, gli altri ordini si annullano.
> * Perché questi numeri: 7 giorni è la settimana di F5; 20 giorni è il livello classico delle «tartarughe»; 2 escursioni medie è il loro stop; 20 affollate su 100 è il quinto più alto.
>
> ## Varianti (tre, tutte riportate)
> * **A**: livello a 7 giorni.
> * **B**: livello a 20 giorni.
> * **C**: come A, e per ogni posizione una vendita di BTCUSDT di pari valore, aperta e chiusa nelle stesse ore (scarto 0,01%, funding di BTC).
>
> ## Costi, conto, casi limite
> * 0,05% a mercato; scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre; funding vero per le posizioni aperte all'ora del funding (si riporta quanta parte è `funding_stimato`).
> * Conto 1.000 USDT. Ordine sotto il minimo di Binance (se non è disponibile il minimo per moneta: 100 USDT su BTC, 20 su ETH, 5 sulle altre): si salta e si conta. In C, se la vendita di BTC è sotto il minimo, si arrotonda al minimo e si riporta quante volte.
> * Tutti insieme: al massimo 100% del conto comprato (più 100% di BTC venduto in C). Crollo del mercato: stop eseguiti al prezzo d'apertura dell'ora se c'è un salto; si riportano la settimana peggiore e la perdita con il 2% di scarto sugli stop.
> * Candele mancanti (26-28 febbraio e 1-2 aprile 2022, backlog P72): niente entrate su quella moneta-giorno; le posizioni aperte si valutano all'ultimo prezzo ed escono al primo disponibile. Moneta che finisce: uscita all'ultima chiusura.
>
> ## Controlli scritti prima
> 1. **Ritardo di un'ora**: entrata all'apertura dell'ora dopo lo scatto. Se il netto diventa negativo, il guadagno non è eseguibile.
> 2. **Il motivo**: stesse regole A sulle 20 monete dell'universo con la somma di funding più **bassa**. Se rendono quanto o più delle affollate, il motivo dichiarato non regge (è solo rottura).
> 3. **Contro F5**: rendimento medio settimanale della strategia nelle settimane in cui F5 perde più del 5%, in quelle in cui perde di meno e nelle altre; correlazione settimanale con F5. Se nelle settimane brutte la media non è positiva, il motivo non regge, qualunque sia il totale.
> 4. **Casi**: prima di ogni rendimento, contare entrate e settimane con entrate per anno e variante e scriverle in fondo a questo file (la conta di chi ha scritto le regole non è stata fatta: il blocco delle letture ha fermato lo script). Sotto 30 entrate in un anno si scrive «materia prima scarsa».
>
> ## Esame
> * **Come compagna** (15 dicembre): 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`, con i suoi criteri senza modifiche. Serie settimanali da lunedì a lunedì, con `controlla_serie`.
> * **Da sola**: `asticella.esame(...)["candidate"][nome]["in_vigore"]`, riportato anche se non passa.
> * **Periodo chiuso** (solo se passa esame e revisione, stesso codice): la stessa funzione `compagna` con gli stessi criteri sul solo 2025-2026, e media della strategia positiva nelle settimane in cui F5 perde più del 5%. Poi, e solo poi, il paper.
>
> ## Si consegna
> Per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie, uscite per tipo, perdite peggiori, conto ai prezzi peggiori, i controlli 1-4, l'esame da sola e come compagna.
>
> ## Aggiunto dalla sessione principale prima di ogni calcolo
> * **Il periodo chiuso** si legge così: miscela 80/20 con netto positivo, Sharpe sopra la base da sola e sopra la base + 20% Bitcoin, discesa non peggiore della base, e strategia da sola in guadagno in media nelle settimane in cui F5 perde più del 5%. Se passano più varianti o basi, quella con il guadagno di Sharpe più alto nello sviluppo.
> * **I tre gruppi**: F5 sotto −5%, fra −5% e 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Senza guadagno medio nel primo gruppo è un no.
>
> ## Chiuso prima del calcolo
> Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.
>
> 1. **Ore mancanti**: 133 coppie moneta-giorno fra le affollate su 28.944 (117 nel 2024) hanno la candela giornaliera ma non le ore. Non si scarica adesso, perché altre prove leggono gli stessi file: un'ora assente non fa scattare niente e si conta. Se una variante passa, o manca un solo criterio con una base, si rifà con le ore complete e con i giorni riempiti
>    del 2022 prima della revisione (backlog P60 e P72).
> 2. **Universo**: `non_monete` tolte per nome; 60 chiusure finite; volume medio sui giorni presenti; parità per nome; rilanciate come monete distinte; serve la candela del giorno d; meno di 20 con funding positivo = meno affollate. Riferimento: le 20 somme più basse di qualunque segno.
> 3. **Livello e A** sui giorni presenti della finestra. Niente entrate se manca la giornaliera del giorno d.
> 4. **Stop**: nella candela d'entrata, minimo sotto lo stop (stretto); dopo, minimo o apertura pari o sotto. M usa la chiusura del giorno d dalle 00:00 di d+1.
> 5. **Attesa**: uscita nel giorno e, rientro da e+7.
> 6. **Ordine nell'ora**: uscite a tempo, stop aggiornati, ordini; un posto liberato da uno stop vale dall'ora dopo. Con 10 posti pieni si annullano tutti gli ordini rimasti del giorno.
> 7. **Capitale**: valore alle 00:00, posizioni aperte comprese. Minimi fissi 100 / 20 / 5 USDT.
> 8. **C**: Bitcoin alla chiusura dell'ora d'entrata e di stop, all'apertura delle 00:00 nell'uscita a tempo; sotto 100 USDT si arrotonda a 100.
> 9. **Funding**: regolamenti dopo l'ora d'entrata fino all'uscita compresa, sul prezzo dell'ora; nei giorni stimati, la stima del pannello.
> 10. **Buchi e fine**: uscita al primo prezzo disponibile; moneta finita: ultima chiusura; il 31 dicembre 2024 si chiude tutto.
> 11. **Ritardo**: apertura dell'ora dopo, stessi posti, A, capitale e data d'uscita. Lo scarto del 2% si aggiunge a quello normale, solo sugli stop.
> 12. **Serie**: conto dal 1° gennaio 2021, 208 settimane dalle 00:00 del lunedì. Gruppi con la base F5: sotto −5%, da −5% a sotto 0, da 0 in su. «Passa come compagna» = con almeno una base. Riferimento «quanto o più» = netto composto 2021-2024.
> 13. **Cancello** (entrate 2021 / 2022 / 2023 / 2024): A e C 380 / 306 / 400 / 370; B 264 / 152 / 251 / 236; riferimento 422 / 322 / 377 / 364. Nessun anno sotto 30.
>

### Implementazione (file, commit)

* `research/programma7/trecentoventicinquesima.py` (non ancora committato; la colonna commit del registro è quella del momento del calcolo). Regole committate in 4eed8fb. Nessun caso a sorte proprio; il confronto col caso di `compagna` usa il seme 305.
* File in `research/programma7/risultati_trecentoventicinquesima/`: `misure.json`, `settimane_A/B/C.csv.gz`, `giorni_A/B/C.csv.gz`, `operazioni_A/B/C.csv.gz`.
* Controlli: `tests/test_vault.py` passa (4 su 4) e `vault.controlla_serie` passa su tutti i file salvati (il test guarda la cartella solo quando la prova è nel registro condiviso). Nelle operazioni: mai più di 10 posizioni, rientro dopo almeno 7 giorni, durata al massimo 168 ore.

### Varianti provate (numero totale, elenco, percorso del registro)

Tre: A (massimo di 7 giorni), B (20 giorni), C (A con vendita di Bitcoin). Registro `research/trials/trecentoventicinquesima.csv`, tre righe. I file sono stati rifatti una seconda volta con `--senza-registro` (stesse varianti, stessi numeri di rendimento) per aggiungere la discesa ai prezzi peggiori per anno. Il riferimento, il ritardo di un'ora e lo scarto del 2% sono i controlli scritti, non varianti.

**Cancello.** Entrate 2021/22/23/24:

| | Scritto nelle regole | Calcolo |
|---|---|---|
| A | 380/306/400/370 | 374/316/390/375 |
| B | 264/152/251/236 | 262/155/246/236 |
| C | 380/306/400/370 | 374/316/357/0 |
| riferimento | 422/322/377/364 | 426/322/376/364 |

La differenza è un errore del mio conteggio di verifica: a parità di funding ordinava per volume invece che per nome, come scritto al punto 2. Rimettendo la parità per volume, A, B e riferimento ridanno esattamente i numeri scritti. Il calcolo segue la regola scritta (parità per nome). C ha i segnali di A; le entrate in meno vengono dal conto azzerato. Nessun anno sotto 30 nei segnali.

### Risultati (per variante: operazioni o giorni, rendimento, discesa più grande, Sharpe su 365 giorni o 52 settimane, costo medio)

| Variante | Anno | Netto del conto | Entrate | Lordo USDT | Spese USDT | Funding pagato USDT | Netto USDT | Netto medio sul valore | Durata giorni | Vinte | Vincita media | Perdita media | Uscite a tempo / stop / altre | Perdita peggiore sul valore | Ai prezzi peggiori |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A | 2021 | +43.0% | 374 | +1195 | 79 | +686 | +430 | +1.63% | 5.57 | 44% | +20.0% | -12.6% | 229 / 145 / 0 | -32.9% | -54.1% |
| A | 2022 | -65.6% | 316 | -886 | 35 | +15 | -936 | -3.08% | 5.40 | 37% | +9.1% | -10.3% | 176 / 140 / 0 | -24.2% | -77.2% |
| A | 2023 | +1.2% | 390 | +77 | 24 | +36 | +17 | +0.35% | 5.27 | 42% | +12.3% | -8.2% | 226 / 164 / 0 | -31.8% | -85.8% |
| A | 2024 | -57.1% | 375 | -239 | 14 | +44 | -298 | -1.86% | 5.39 | 39% | +13.7% | -11.9% | 220 / 152 / 3 | -39.3% | -90.8% |
| B | 2021 | +115.2% | 262 | +1766 | 67 | +536 | +1164 | +3.65% | 4.79 | 43% | +26.2% | -13.2% | 118 / 144 / 0 | -31.7% | -38.8% |
| B | 2022 | -33.6% | 155 | -675 | 38 | +21 | -735 | -2.52% | 4.95 | 34% | +11.3% | -9.7% | 71 / 84 / 0 | -25.0% | -44.4% |
| B | 2023 | -4.4% | 246 | +60 | 46 | +46 | -32 | +0.13% | 4.67 | 41% | +13.5% | -9.1% | 98 / 148 / 0 | -26.1% | -58.9% |
| B | 2024 | -50.6% | 236 | -579 | 32 | +111 | -722 | -2.60% | 4.84 | 37% | +15.5% | -13.2% | 100 / 136 / 0 | -28.5% | -74.0% |
| C | 2021 | +25.5% | 374 | +645 | 117 | +273 | +255 | +0.86% | 5.57 | 41% | +16.7% | -10.4% | 229 / 145 / 0 | -50.0% | -57.2% |
| C | 2022 | -49.0% | 316 | -555 | 75 | -13 | -617 | -2.02% | 5.40 | 32% | +8.8% | -7.2% | 176 / 140 / 0 | -22.9% | -59.5% |
| C | 2023 | -100.0% | 357 | -604 | 61 | -22 | -642 | -7.31% | 5.20 | 35% | +10.0% | -16.7% | 201 / 148 / 8 | -126.8% | -100.0% |
| C | 2024 | +0.0% | 0 (conto a zero) | - | - | - | - | - | - | - | - | - | - | - | - |

| Misura sui quattro anni | A | B | C | Riferimento (funding basso) |
|---|---|---|---|---|
| Netto composto | -78.6% | -32.6% | -100.0% | +144.1% |
| Netto 2021 | +43.0% | +115.2% | +25.5% | +153.3% |
| Netto 2022 | -65.6% | -33.6% | -49.0% | -36.4% |
| Netto 2023 | +1.2% | -4.4% | -100.0% | +55.7% |
| Netto 2024 | -57.1% | -50.6% | +0.0% | -2.7% |
| Operazioni | 1455 | 899 | 1047 | 1488 |
| Lordo / spese / funding pagato / netto (USDT) | +147 / 153 / +781 / -786 | +572 / 184 / +714 / -326 | -514 / 252 / +238 / -1004 | +1835 / 503 / -109 / +1441 |
| Netto medio per operazione sul valore | -0.63% | -0.02% | -2.79% | +1.19% |
| Sharpe su 52 settimane | -0.49 | -0.11 | -1.16 | 0.59 |
| Discesa più grande (giorni) | -90.5% | -73.7% | -100.0% | -67.3% |
| Discesa ai prezzi peggiori | -90.8% | -74.0% | -100.0% | -68.6% |
| Settimana peggiore | -21.2% (2024-04-01) | -16.8% (2024-03-04) | -100.0% (2023-12-04) | -19.9% (2021-05-10) |

«Funding pagato» positivo = costo. «Ai prezzi peggiori» per anno = la discesa più bassa toccata in quell'anno rispetto al massimo di tutta la storia fino a lì (compri al minimo dell'ora, Bitcoin al massimo). Il funding stimato è zero. Uscite «altre»: fine periodo (A) e conto azzerato (C).

Cinque perdite peggiori (moneta, giorno d'entrata, sul valore, USDT):

* A: MEMEUSDT 2024-03-14 -39.3% -14; RUNEUSDT 2021-02-09 -32.9% -49; SFPUSDT 2021-12-11 -32.5% -43; BIGTIMEUSDT 2023-12-26 -31.8% -17; BANDUSDT 2021-01-16 -31.7% -36
* B: BANDUSDT 2021-01-16 -31.7% -36; YFIUSDT 2021-01-18 -31.5% -35; ZRXUSDT 2021-01-17 -28.6% -32; BIGTIMEUSDT 2024-03-09 -28.5% -35; SUSHIUSDT 2021-05-19 -28.2% -51
* C: BLZUSDT 2023-12-02 -126.8% -13; IMXUSDT 2023-12-03 -121.7% -11; RENUSDT 2023-12-02 -117.8% -12; EGLDUSDT 2023-12-03 -114.1% -10; 1000SHIBUSDT 2023-12-03 -113.7% -10

**Controllo 1, ritardo di un'ora e scarto del 2% sugli stop**

| Variante | Netto | Con ritardo di un'ora | Con 2% in più sugli stop | Settimana peggiore con il 2% |
|---|---|---|---|---|
| A | -78.6% | -84.2% | -93.3% | -22.1% |
| B | -32.6% | -53.7% | -75.2% | -18.2% |
| C | -100.0% | -100.0% | -100.0% | -100.0% |

Il netto è già negativo senza ritardo.

**Controllo 2, il motivo.** Riferimento (funding più basso, regole di A): netto composto +144.1%, 1488 operazioni, media +1.19% sul valore, contro -78.6% e -0.63% di A. Rende più delle affollate: il motivo dichiarato non regge.

**Controllo 3, contro F5** (media settimanale; fra parentesi settimane positive)

| Gruppo | Settimane | Media di F5 | A | B | C |
|---|---|---|---|---|---|
| F5 sotto -5% | 21 | -9.22% | +7.48% (62%) | +4.84% (57%) | -2.29% (33%) |
| F5 fra -5% e 0 | 57 | -2.05% | -0.51% (39%) | -0.21% (39%) | -0.66% (37%) |
| F5 da 0 in su | 130 | +5.34% | -1.83% (35%) | -0.84% (28%) | -1.77% (24%) |

Nelle settimane con F5 sotto il 5%, per anno (settimane, media): A: 2021 6 +14.18%, 2022 5 +0.58%, 2023 3 +11.74%, 2024 7 +4.85%; B: 2021 6 +9.92%, 2022 5 +1.35%, 2023 3 +2.45%, 2024 7 +4.01%; C: 2021 6 +7.80%, 2022 5 +1.00%, 2023 3 -33.33%, 2024 7 +0.00%.
Correlazione settimanale con F5: A -0.31, B -0.23, C -0.01.

**Controllo 4, casi.** Vedi il cancello sopra: mai sotto 30.

**Esame come compagna** (80% base, 20% variante). Criteri: (a) Sharpe +0,10; (b) discesa non peggiore; (c) non più anni negativi; (d) meglio di base + 20% Bitcoin; (e) oltre il 95° del caso.

| Variante | Base | a | b | c | d | e | Sharpe base / con Bitcoin / miscela | Discesa base / con Bitcoin / miscela | Guadagno di Sharpe (soglia del caso) | Correlazione |
|---|---|---|---|---|---|---|---|---|---|---|
| A | F5 | no | sì | sì | no | sì | 2.04 / 2.20 / 1.99 | -40.5% / -26.1% / -32.2% | -0.050 (-0.177) | -0.31 |
| A | F5T | no | sì | sì | no | sì | 2.19 / 2.32 / 2.14 | -33.7% / -21.8% / -23.6% | -0.050 (-0.129) | -0.24 |
| A | G1 | no | sì | sì | no | sì | 1.79 / 1.93 / 1.68 | -43.8% / -28.3% / -36.9% | -0.117 (-0.172) | -0.22 |
| B | F5 | no | sì | sì | no | sì | 2.04 / 2.20 / 2.07 | -40.5% / -26.1% / -31.0% | +0.027 (-0.035) | -0.23 |
| B | F5T | no | sì | sì | no | sì | 2.19 / 2.32 / 2.19 | -33.7% / -21.8% / -22.3% | +0.004 (-0.020) | -0.15 |
| B | G1 | no | sì | sì | no | sì | 1.79 / 1.93 / 1.79 | -43.8% / -28.3% / -35.3% | -0.008 (-0.032) | -0.17 |
| C | F5 | no | no | no | no | no | 2.04 / 2.20 / 1.53 | -40.5% / -26.1% / -51.4% | -0.512 (-0.464) | -0.01 |
| C | F5T | no | sì | sì | no | no | 2.19 / 2.32 / 1.81 | -33.7% / -21.8% / -33.3% | -0.374 (-0.331) | -0.05 |
| C | G1 | no | no | no | no | no | 1.79 / 1.93 / 1.26 | -43.8% / -28.3% / -59.8% | -0.531 (-0.481) | +0.02 |

Il criterio (e) passa per A anche con un guadagno di Sharpe negativo: le settimane rimescolate di una serie in perdita fanno ancora peggio. Da solo non dice che la compagna aiuta. Il guadagno anno per anno di base, miscela 80/20 e 70/30 è in `misure.json`.

**Esame da sola**

| Variante | Esito | t robusto | Probabilità che non sia fortuna | Somma dei rendimenti settimanali 2021 / 22 / 23 / 24 |
|---|---|---|---|---|
| A | NON PROMETTENTE: netto non positivo; anni non positivi 2022,2024; t robusto -0.98 sotto 3; probabilita' che non sia fortuna 0.17 sotto 0,80 | -0.98 | 0.17 | +38.7% / -95.8% / +13.3% / -65.6% |
| B | NON PROMETTENTE: netto non positivo; anni non positivi 2022,2024; t robusto -0.24 sotto 3; probabilita' che non sia fortuna 0.41 sotto 0,80 | -0.24 | 0.41 | +74.4% / -39.1% / +2.6% / -58.0% |
| C | NON PROMETTENTE: netto non positivo; anni non positivi 2022,2023,2024; t robusto -2.12 sotto 3; probabilita' che non sia fortuna 0.00 sotto 0,80 | -2.12 | 0.00 | +22.4% / -62.3% / -276.1% / +0.0% |

L'esame è stato calcolato passando solo le tre serie di questa prova: nessuna serie di altre prove è stata letta per i numeri non ufficiali.

### Variante migliore e sua sensibilità alle varianti vicine

B, la meno cattiva: -32.6% contro -78.6% di A. Allungare il livello da 7 a 20 giorni riduce le entrate e la perdita, ma B perde comunque nel 2022, 2023 e 2024 e quasi tutto il suo guadagno è del 2021. C è la peggiore.

### Anomalie e possibili errori di motore o dati

* **Variante C: le regole si contraddicono quando il conto scende.** La vendita di Bitcoin si arrotonda a 100 USDT anche se la moneta vale meno (conto sotto 1.000): è successo 646 volte e supera il tetto «al massimo 100% di Bitcoin venduto». Il conto arriva a zero il 2023-12-05. Le regole non dicono cosa fare a conto zero: ho chiuso tutto e tenuto il conto a zero. Non c'è un margine di mantenimento: su Binance la liquidazione sarebbe arrivata prima. Una prima esecuzione di controllo, senza questo arresto, lasciava il conto sotto zero; non è salvata né registrata. «Perdita sul valore» oltre il 100% in C dipende dallo stesso arrotondamento (sul valore della moneta, non di Bitcoin).
* Ore mancanti: 133 coppie moneta-giorno fra le affollate (117 nel 2024) con la giornaliera ma senza ore, contate in verifica; lì nessuna entrata. Nessuna operazione è uscita per moneta finita o in ritardo per un buco. BADGERUSDT e STRAXUSDT non hanno ore affatto. Non si rifà: nessuna variante passa o manca un solo criterio.
* Il funding pagato è molto alto rispetto al lordo (A 2021: 686 USDT su 1.195). Non è un errore visto: le monete scelte sono quelle col funding più alto.

### Varianti non previste che proporrei (non eseguite)

Nessuna su questa idea. Il riferimento con il funding basso non è una strategia provata: se interessa va scritto come prova nuova, senza partire da questo numero.

### Domande aperte

1. Per le prossime regole con copertura: quando la moneta vale meno del minimo di Bitcoin, si salta l'ordine o si arrotonda?
2. Il file delle regole riporta al punto 13 i conteggi sbagliati del mio conteggio: vanno corretti con una nota (io non tocco le regole).

### Letture delle regole che ho dovuto scegliere (oltre ai punti 1-13)

* Funding: archivio più interfaccia di Binance (come il pannello); nei giorni stimati la stima al posto dei regolamenti, pagata a fine giorno.
* Il valore alle 00:00 si legge dopo le uscite a tempo, alle aperture dell'ora; dimensiona gli ordini e segna settimane e anni.
* Le spese d'uscita si calcolano sul valore all'uscita; la spesa d'entrata pesa sul conto dall'apertura.
* Un posto scattato a 10 pieni nella stessa ora: entrano i primi per funding, gli altri si annullano.
* Con il ritardo, il posto si occupa all'ora dello scatto e il controllo dello stop vale dalla candela d'entrata ritardata.
* Vendita di Bitcoin: stesse commissioni e scarto 0,01%; funding dopo la chiusura dell'ora d'entrata fino all'uscita compresa.
* Conto a zero: tutto chiuso all'ultima chiusura dell'ora, conto fermo a zero, rendimenti successivi zero.
* Per anno nelle tabelle: netto del conto per anno solare; le misure delle operazioni per anno del giorno dell'ordine. Il netto del conto comprende il 1-3 gennaio 2021 e il 30-31 dicembre 2024, fuori dalle 208 settimane.
