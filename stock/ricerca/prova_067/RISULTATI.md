# Prova 67: i cambi dell'S&P 500 dopo l'annuncio (lungo chi entra, corto chi esce), risultati

### Riepilogo
**Nessuna delle 6 varianti passa l'esame: non è promettente.** 6 varianti provate, 6 righe in `risultati/varianti.csv`.
* Migliore per Sharpe: V2 (2,38) e V6 (2,37); migliore per l'esame: **V6, coppia con l'ordine un giorno dopo**: Sharpe 2,37, 2,7% l'anno, t robusto 6,84, probabilità con sconto N=9 1,00, probabilità di battere il confronto 0,88. Cade per **un anno negativo (2021: -0,71%)**.
* **I numeri alti sono quasi tutti interessi sui contanti.** Il capitale sta per oltre il 90% in contanti a tasso DTB3 (5% nel 2023-2024). Senza gli interessi lo Sharpe è 0,18-0,50 (V3, V2, V4, V6) e -0,76 e -0,69 (V1 e V5, solo entrate); il t robusto senza interessi è al massimo 1,63 (V2).
* Guadagno lordo per evento: 0,05-0,09% del capitale (V2, V3, V6) contro un costo di 0,014%. La V4 (tenere 5 giorni oltre l'entrata) ha 0,29% per evento, ma contiene un errore dei dati (EVHC, sotto).
* Le entrate comprate (V1, V5) perdono già prima dei costi (-0,035% e -0,068% per evento): l'effetto di entrata è sparito, come dice lo studio citato nelle regole.
* Le uscite vendute allo scoperto guadagnano (V2: +0,086% lordo per evento, 66 eventi), ma **non battono la copertura con lo SPY lungo tenuta da sola** (probabilità 0,51).

### La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `/home/user/agentic_trading_system/stock/ricerca/prova_067/REGOLE.md` (commit 960114b, dato dal brief; il log di git è bloccato per questa sessione, `git ls-files` e `git status` dicono che il file è nel repository e pulito).
«ordine all'apertura del primo giorno di borsa dopo `A`; uscita (vendita del lungo, riacquisto del corto) alla chiusura del giorno di borsa prima di `E`» (variante 4: «all'apertura del quinto giorno di borsa dopo `E`»). Posizioni: «5% del capitale per posizione (per gamba), al massimo 20 gambe insieme».
Scala di tempo: eventi di 2-11 giorni di borsa fra annuncio e entrata in vigore, conto giornaliero su 252 giorni, dal 4 gennaio 2016 al 31 dicembre 2024 (periodo di sviluppo; nessun dato dopo).
Le 17 letture scelte sono in `VERIFICA.md`, scritte prima di ogni rendimento.

### Implementazione (file, commit)
`scarica.py` (pagina Wikipedia salvata con l'ora), `tabella.py` (tabella e data dell'annuncio), `eventi.py` (date, giorni di borsa, simboli riusati), `prova.py` (conto, varianti, esame, registro), `test_prova067_regole.py` (13 test, tutti passano), `VERIFICA.md`, `risultati/` (`varianti.csv`, `varianti.json`, `eventi.csv`, `controllo_dati.md`, `rendimenti_giornalieri.csv`).
Il codice non è committato (lo fa la sessione principale); il commit di partenza è scritto in ogni riga del registro. Nessun seme (nessun caso casuale). Registro condiviso non toccato.

### Varianti provate
6, tutte e sole quelle delle regole: V1 entrate lunghe coperte con lo SPY; V2 uscite corte coperte con lo SPY lungo; V3 coppia; V4 coppia con uscita al quinto giorno dopo E; V5 entrate solo da «Market capitalization»; V6 coppia con un giorno di ritardo. Nessuna fallita.
Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_067/risultati/varianti.csv`. Sconto N=9 (accanto N=6 e N=71, in `varianti.json`).

### Risultati (2016-2024, netto di costi e prestito 1%, interessi DTB3 sui contanti)
Variante | eventi | Sharpe | annuo | discesa max | t robusto | prob. N=9 (N=6 / N=71) | prob. battere il confronto | 2018 | 2020 | 2021 | 2022 | anni negativi | esito
--- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | ---
V1 entrate+SPY | 153 | 1,04 | 1,15% | -3,8% | 2,61 | 0,60 (0,72 / 0,14) | 0,38 | -0,48% | -0,18% | -0,81% | +2,06% | 2016, 2017, 2018, 2020, 2021 | no
V2 uscite+SPY | 66 | 2,38 | 2,73% | -1,6% | 7,05 | 1,00 (1,00 / 0,99) | 0,51 (copertura SPY lunga; 1,00 contro le uscite tenute lunghe) | +2,93% | +1,98% | +0,63% | +2,24% | 2016 | no
V3 coppia | 57 | 1,84 | 2,40% | -2,1% | 5,79 | 1,00 (1,00 / 0,87) | 0,62 | +1,76% | +1,59% | -0,96% | +2,25% | 2016, 2021 | no
V4 coppia dopo 5 | 57 | 0,99 | 4,05% | -2,4% | 2,94 | 0,64 (0,88 / 0,00) | 0,93 | +1,51% | +3,29% | -0,66% | +2,83% | 2021 | no
V5 entrate migrazioni | 60 | 1,73 | 1,56% | -2,7% | 3,97 | 0,95 (0,97 / 0,69) | 0,71 | +0,74% | +0,28% | -2,41% | +1,87% | 2016, 2017, 2021 | no
V6 coppia ritardo | 57 | 2,37 | 2,69% | -1,7% | 6,84 | 1,00 (1,00 / 0,99) | 0,88 | +2,13% | +2,55% | -0,71% | +1,71% | 2021 | no

* Rendimenti per anno = composti dell'anno; «annuo» = media giornaliera per 252.
* **Costo medio per evento** (quota del capitale, 5% per gamba): 0,014-0,015%. Guadagno lordo medio per evento diviso costo medio: V1 -2,6; V2 5,6; V3 3,4; V4 20,2 (con EVHC); V5 -4,7; V6 6,3. Prestito: meno di 0,002% per evento. Lordità massima (lungo + corto su capitale) 0,40-0,54; massimo di gambe insieme 4-8 (il limite di 20 non si raggiunge mai).
* Giorni da `A` a `E` (eventi tenuti): 2: 7, 3: 45, 4: 36, 5: 33, 6: 34, 7: 4, 9: 2, 10: 11, 11: 18.
* **Senza gli interessi sui contanti (accanto, senza giudicare):** Sharpe V1 -0,76; V2 0,50; V3 0,18; V4 0,46; V5 -0,69; V6 0,46; t robusto da -2,25 a 1,63; anni non positivi: V1 sei, V2 solo il 2016, V3 quattro, V4 tre, V5 sette, V6 quattro.
* **Costi più alti (accanto):** scarto 0,10% sui titoli dei cambi, Sharpe V1 0,91, V2 2,33, V3 1,76, V4 0,96, V5 1,65, V6 2,28; prestito 5%: V2 2,36, V3 1,82, V4 0,97, V6 2,35.
* **Perché non passano:** tutte hanno almeno un anno non positivo; V1 e V5 perdono già prima dei costi; V2 non batte la copertura SPY (0,51); V3 non batte il confronto (0,62); V4 ha t robusto 2,94 e sconto 0,64.
* **Eventi:** 206 righe con entrata in vigore nel periodo; 190 con data e giorni validi; 8 senza data (2016: 2, 2017: 2, 2020: 1, 2022: 1, 2023: 2); 8 con E-A fuori da 1-15 o uguale a 1. Gambe valide: 154 entrate, 66 uscite, 57 coppie complete (2016: 1, 2017: 8, 2018: 6, 2019: 5, 2020: 8, 2021: 9, 2022: 5, 2023: 6, 2024: 9). 26 eventi con almeno una gamba scartata per simbolo riusato o storia insufficiente (spin-off appena nati compresi). Con la lettura letterale dei siti di S&P (senza spindices.com) si sarebbero persi 29 eventi (2016: 2, 2019: 15, 2020: 12).

### Variante migliore e sua sensibilità alle varianti vicine
V6 è la migliore per l'esame (un solo anno negativo). Confronto con le vicine: V6 (ritardo di un giorno) contro V3 (stesso giorno): Sharpe 2,37 contro 1,84, lordo per evento 0,088% contro 0,048%: il guadagno non sta nel primo giorno dopo l'annuncio. V4 (cinque giorni oltre E): 0,29% lordo per evento, ma per l'errore EVHC; senza quell'evento (diagnostica non registrata, non è una variante) Sharpe 1,67, t robusto 5,20, 2021 ancora negativo. Scarto 0,10% e prestito 5% cambiano lo Sharpe di meno di 0,1 (V6 2,28 e 2,35). Senza interessi, V6 ha Sharpe 0,46 e t 1,56. Con 57-66 eventi in 9 anni (1 nel 2016), un anno negativo dipende da pochi eventi (2021: 9 coppie).

### Anomalie e possibili errori di motore o dati
1. **EVHC (2 dicembre 2016)**: la serie Alpaca unisce due società con lo stesso simbolo (22,6 → 70,6 dollari, +210% in un giorno) e sfugge alla regola dei simboli riusati. Colpisce solo la V4 (+10,4% nel 2016, con un evento). Non corretto, non aggirato: i numeri della V4 sono quelli con l'errore.
2. **Interessi sui contanti**: gonfiano Sharpe, t e anni positivi (la serie include gli interessi come nelle prove precedenti, con il capitale per oltre il 90% fermo). Non è un errore del motore ma l'esame come scritto non lo distingue.
3. **Elenco dei nomi di Alpaca di oggi** senza molte società comprate o uscite dopo il 2024 (HOLX, FL, SIVB, TWTR...): per quelle manca il nome da confrontare (lettura 6 di `VERIFICA.md`); resta la continuità dei prezzi.
4. **Dati Alpaca dal 2016**: il beta del 2016 usa meno di 252 giorni (neutro 1,0 sotto 60 rendimenti); la finestra dei 120 giorni per gli eventi di inizio 2016 è troncata.
5. **Tabella volontaria di Wikipedia**: date possibilmente sbagliate di un giorno; 8 eventi con data d'annuncio dopo E o oltre 15 giorni di borsa prima, esclusi.
6. Il commit delle regole non è verificabile da qui (log di git bloccato dal controllo dell'area).

### Varianti non previste che proporrei (non eseguite)
* La coppia (V3/V6) misurata in eccesso sui contanti, per un esame pulito dagli interessi: il guadagno vero è circa 0,05-0,09% per evento sul capitale.
* V6 con ritardo di due o tre giorni (il guadagno sembra arrivare dopo il primo giorno).
* La V4 senza i titoli che cambiano società sotto lo stesso simbolo, con una regola scritta prima (salto oltre 2 volte più nome cambiato).

### Domande aperte
1. **Interessi sui contanti nell'esame**: la serie di tutte le prove ha dentro gli interessi DTB3; con il capitale al 90-95% fermo, t e anni positivi dipendono dal tasso del 2023-2024. Si vuole l'esame sulla serie in eccesso sui contanti per le prove di eventi?
2. **spindices.com come comunicato di S&P** (lettura 3 di `VERIFICA.md`): letto come S&P; la lettura letterale perde 29 eventi (15 nel 2019, 12 nel 2020).
3. **Simboli assenti dall'elenco di oggi** (lettura 6): tenuti con continuità e salto; la lettura più dura li scarta (17 entrate, 18 uscite).
4. **EVHC e fusioni con lo stesso simbolo**: serve una regola meccanica in più, scritta prima di rifare la V4? Non eseguita: non è una variante prevista.
5. **«Ogni anno positivo» con un solo evento nel 2016** (V2, V3, V4, V6): l'anno si decide su un evento.
6. Il limite di 20 gambe non si raggiunge mai (massimo 8): nessun effetto.

### Letture delle regole che ho dovuto scegliere
Sono le 17 di `VERIFICA.md` (righe della tabella, data dell'annuncio, spindices.com, giorni di borsa e n = 1, motivo «moved» come parola intera, simboli riusati e nomi assenti, continuità a 120 giorni di borsa, conteggio delle gambe senza lo SPY, beta con meno di 60 rendimenti = 1,0, dimensione e contanti, costi e scarto 0,10%, uscite troncate, variante 6 con n = 2, due confronti per la 2, N = 9, interessi sui contanti, niente data dall'indirizzo del PDF).
