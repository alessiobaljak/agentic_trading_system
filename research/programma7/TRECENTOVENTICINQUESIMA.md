# Prova 325 (idea 359): la rottura nelle monete affollate

Scritta il 30 dicembre 2026 da strategy-scout, prima di ogni calcolo. Strategia cercata come compagna di F5 (richiesta del proprietario del 30 dicembre).

## Perché
Le monete con il funding alto sono quelle dove si paga di più per stare comprati, e dove chi incassa il funding sta venduto allo scoperto. Se il prezzo supera il massimo dei giorni prima, chi è venduto deve ricomprare (stop, margine): la ricompra spinge ancora. Si entra solo a rottura avvenuta, quindi senza rotture non si spende niente. Perde dall'altra parte chi è costretto a ricomprare.
Fonti: circostanze di mercato passate dall'incarico (salita larga, esplosioni di poche monete spesso affollate di compratori); Fracassi e Kogan, «Pure Momentum in Cryptocurrency Markets» (chi opera in perpetui insegue il movimento); regole di rottura e uscita da Faith, «Way of the Turtle» (2007) e uscita «a lampadario» di Le Beau.
Parenti (solo nomi): 34, 37, 184, 185, 294, 312, 319 e le prove 306, 310. Domanda diversa: la rottura **solo** fra le monete con il funding più alto del momento, come copertura dei rialzi.

## Dati e universo
* Giornalieri: `research/src/vault.py`, `pannello_sviluppo()`; orari: `ore_sviluppo(simbolo)`. Calcolo dal 1° gennaio 2021 al 31 dicembre 2024 (il 2020 serve solo per le finestre). Il 2025-2026 resta chiuso.
* Universo del giorno d: fuori `non_monete` e BTCUSDT; almeno 60 chiusure giornaliere fino a d−1; le 100 con la media di `quote_volume` più alta nei giorni d−30..d−1.
* Affollate del giorno d: le 20 monete dell'universo con la somma del funding dei giorni d−7..d−1 più alta, solo se la somma è positiva.

## Segnale ed esecuzione
* Alle 00:00 UTC del giorno d, per ogni affollata non già in portafoglio e non uscita negli ultimi 7 giorni: ordine d'acquisto a scatto al livello = massimo più alto dei giorni d−n..d−1. Vale solo il giorno d.
* Scatta nella prima candela di un'ora in cui il massimo **supera** il livello; prezzo = il più alto fra il livello e l'apertura di quell'ora, a mercato (0,05% e scarto).
* Stop: M − 2 × A, dove A è la media delle escursioni vere giornaliere dei 14 giorni fino a d−1 (fissa per tutta la posizione) e M è il più alto fra il prezzo d'entrata e le chiusure giornaliere dopo l'entrata; si aggiorna alle 00:00. Scatta a mercato se il minimo di un'ora tocca lo stop; se l'ora apre sotto, al prezzo d'apertura. Se nella candela d'entrata il minimo è sotto lo stop, si esce allo stop (caso peggiore). Lo stop cambia solo alle 00:00.
* Uscita a tempo: apertura delle 00:00 del giorno d+7.
* Misura: ogni posizione il 10% del valore del conto alle 00:00 del giorno d; al massimo 10 posizioni. Nella stessa ora entra prima chi ha il funding più alto. Piene le 10, gli altri ordini si annullano.
* Perché questi numeri: 7 giorni è la settimana di F5; 20 giorni è il livello classico delle «tartarughe»; 2 escursioni medie è il loro stop; 20 affollate su 100 è il quinto più alto.

## Varianti (tre, tutte riportate)
* **A**: livello a 7 giorni.
* **B**: livello a 20 giorni.
* **C**: come A, e per ogni posizione una vendita di BTCUSDT di pari valore, aperta e chiusa nelle stesse ore (scarto 0,01%, funding di BTC).

## Costi, conto, casi limite
* 0,05% a mercato; scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre; funding vero per le posizioni aperte all'ora del funding (si riporta quanta parte è `funding_stimato`).
* Conto 1.000 USDT. Ordine sotto il minimo di Binance (se non è disponibile il minimo per moneta: 100 USDT su BTC, 20 su ETH, 5 sulle altre): si salta e si conta. In C, se la vendita di BTC è sotto il minimo, si arrotonda al minimo e si riporta quante volte.
* Tutti insieme: al massimo 100% del conto comprato (più 100% di BTC venduto in C). Crollo del mercato: stop eseguiti al prezzo d'apertura dell'ora se c'è un salto; si riportano la settimana peggiore e la perdita con il 2% di scarto sugli stop.
* Candele mancanti (26-28 febbraio e 1-2 aprile 2022, backlog P72): niente entrate su quella moneta-giorno; le posizioni aperte si valutano all'ultimo prezzo ed escono al primo disponibile. Moneta che finisce: uscita all'ultima chiusura.

## Controlli scritti prima
1. **Ritardo di un'ora**: entrata all'apertura dell'ora dopo lo scatto. Se il netto diventa negativo, il guadagno non è eseguibile.
2. **Il motivo**: stesse regole A sulle 20 monete dell'universo con la somma di funding più **bassa**. Se rendono quanto o più delle affollate, il motivo dichiarato non regge (è solo rottura).
3. **Contro F5**: rendimento medio settimanale della strategia nelle settimane in cui F5 perde più del 5%, in quelle in cui perde di meno e nelle altre; correlazione settimanale con F5. Se nelle settimane brutte la media non è positiva, il motivo non regge, qualunque sia il totale.
4. **Casi**: prima di ogni rendimento, contare entrate e settimane con entrate per anno e variante e scriverle in fondo a questo file (la conta di chi ha scritto le regole non è stata fatta: il blocco delle letture ha fermato lo script). Sotto 30 entrate in un anno si scrive «materia prima scarsa».

## Esame
* **Come compagna** (15 dicembre): 80% base e 20% strategia ogni lunedì, basi F5, F5 con la tendenza e G1, funzione `compagna` di `research/programma7/trecentocinquesima.py`, basi lette come in `research/programma7/trecentodiciottesima.py`, con i suoi criteri senza modifiche. Serie settimanali da lunedì a lunedì, con `controlla_serie`.
* **Da sola**: `asticella.esame(...)["candidate"][nome]["in_vigore"]`, riportato anche se non passa.
* **Periodo chiuso** (solo se passa esame e revisione, stesso codice): la stessa funzione `compagna` con gli stessi criteri sul solo 2025-2026, e media della strategia positiva nelle settimane in cui F5 perde più del 5%. Poi, e solo poi, il paper.

## Si consegna
Per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie, uscite per tipo, perdite peggiori, conto ai prezzi peggiori, i controlli 1-4, l'esame da sola e come compagna.

## Aggiunto dalla sessione principale prima di ogni calcolo
* **Il periodo chiuso** si legge così: miscela 80/20 con netto positivo, Sharpe sopra la base da sola e sopra la base + 20% Bitcoin, discesa non peggiore della base, e strategia da sola in guadagno in media nelle settimane in cui F5 perde più del 5%. Se passano più varianti o basi, quella con il guadagno di Sharpe più alto nello sviluppo.
* **I tre gruppi**: F5 sotto −5%, fra −5% e 0, da 0 in su, con la serie settimanale della base F5 usata dalla funzione della compagna. Senza guadagno medio nel primo gruppo è un no.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste.

1. **Ore mancanti**: 133 coppie moneta-giorno fra le affollate su 28.944 (117 nel 2024) hanno la candela giornaliera ma non le ore. Non si scarica adesso, perché altre prove leggono gli stessi file: un'ora assente non fa scattare niente e si conta. Se una variante passa, o manca un solo criterio con una base, si rifà con le ore complete e con i giorni riempiti
   del 2022 prima della revisione (backlog P60 e P72).
2. **Universo**: `non_monete` tolte per nome; 60 chiusure finite; volume medio sui giorni presenti; parità per nome; rilanciate come monete distinte; serve la candela del giorno d; meno di 20 con funding positivo = meno affollate. Riferimento: le 20 somme più basse di qualunque segno.
3. **Livello e A** sui giorni presenti della finestra. Niente entrate se manca la giornaliera del giorno d.
4. **Stop**: nella candela d'entrata, minimo sotto lo stop (stretto); dopo, minimo o apertura pari o sotto. M usa la chiusura del giorno d dalle 00:00 di d+1.
5. **Attesa**: uscita nel giorno e, rientro da e+7.
6. **Ordine nell'ora**: uscite a tempo, stop aggiornati, ordini; un posto liberato da uno stop vale dall'ora dopo. Con 10 posti pieni si annullano tutti gli ordini rimasti del giorno.
7. **Capitale**: valore alle 00:00, posizioni aperte comprese. Minimi fissi 100 / 20 / 5 USDT.
8. **C**: Bitcoin alla chiusura dell'ora d'entrata e di stop, all'apertura delle 00:00 nell'uscita a tempo; sotto 100 USDT si arrotonda a 100.
9. **Funding**: regolamenti dopo l'ora d'entrata fino all'uscita compresa, sul prezzo dell'ora; nei giorni stimati, la stima del pannello.
10. **Buchi e fine**: uscita al primo prezzo disponibile; moneta finita: ultima chiusura; il 31 dicembre 2024 si chiude tutto.
11. **Ritardo**: apertura dell'ora dopo, stessi posti, A, capitale e data d'uscita. Lo scarto del 2% si aggiunge a quello normale, solo sugli stop.
12. **Serie**: conto dal 1° gennaio 2021, 208 settimane dalle 00:00 del lunedì. Gruppi con la base F5: sotto −5%, da −5% a sotto 0, da 0 in su. «Passa come compagna» = con almeno una base. Riferimento «quanto o più» = netto composto 2021-2024.
13. **Cancello** (entrate 2021 / 2022 / 2023 / 2024): A e C 380 / 306 / 400 / 370; B 264 / 152 / 251 / 236; riferimento 422 / 322 / 377 / 364. Nessun anno sotto 30.

**Nota dopo il calcolo (30 dicembre)**: i conteggi del punto 13 erano stati fatti con la parità di funding risolta per volume; la regola dice per nome, e il calcolo segue la regola (per esempio A nel 2021: 374 invece di 380). Lo scarto è solo questo, spiegato nel rapporto.
