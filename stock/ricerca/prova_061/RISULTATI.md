# Prova 61: risultati (15 dicembre 2026; periodo giudicato 2016-2024, 2.264 giorni; nessun dato dal 2025)

### Riepilogo
Nessuna delle 5 varianti passa l'esame scritto prima (insieme SPY + gamba contro SPY da solo). La migliore, **V2 (tendenza a 126 giorni, lunghe e corte, rischio 4%)**: Sharpe 0,91 contro 0,84 dello SPY, 16,5% l'anno contro 14,4%, discesa -23,8% contro -33,7%, t robusto 3,31, probabilità con sconto N=21 0,99;
ma **batte lo SPY con probabilità 0,60** (soglia 0,80) e l'insieme ha **2018 e 2022 negativi** (sono anche gli anni negativi dello SPY). Il vantaggio sta tutto nel 2020-2024 (Sharpe 0,88 contro 0,75); nel 2016-2019 è sotto (1,00 contro 1,11). La gamba da sola vale +1,9% l'anno netto (Sharpe 0,22), **4,9% lordo, 3,0% di costi**:
quasi tutti i costi sono il prestito sul lungo a DFF+1% (2,6% l'anno), non gli scambi. Le due varianti a 252 giorni (V1, V5) stanno sotto lo SPY (Sharpe 0,64) e perdono il 2016 (-8,6% e -9,6% contro +12,0%).
**Esito: non promettente.** La credibilità non è valutata qui.

### La prova come è scritta (citata) e scala di tempo
«Si tiene lo SPY al 100% **e in più** una gamba piccola che segue la tendenza di 12 mesi di quattro classi diverse dalle azioni: lunga se la classe sale, **corta se scende**.» Classi: TLT, GLD, DBC, UUP. `p_i = s_i · min(0,5; r/σ_i)`, `r` = 4% (variante 5: 8%), ordine all'apertura del giorno dopo l'ultima chiusura del mese;
cambio solo se il segno cambia o `|Δp_i| ≥ 0,10`; costi 0,05% per lato, lungo a DFF+1,0%, corto 0,3% l'anno senza interesse sul ricavato; mai somma dei valori assoluti sopra 1,5. Esame: `prova_001/esame.py` sull'insieme contro lo SPY, sconto N = 21.
Scala di tempo: mensile (segnale e ordine), conto su giorni di borsa, 252 l'anno. Regole: `stock/ricerca/prova_061/REGOLE.md` (commit 096bedc dal brief; il log di git è bloccato per l'area, non l'ho verificato io).

### Implementazione (file, commit)
`stock/ricerca/prova_061/`: `scarica.py` (Yahoo con agente «Mozilla/5.0»; FRED DFF e DTB3), `prova.py`, `VERIFICA.md` (scritto prima di ogni rendimento), `test_prova061_motore.py` (8 test, tutti passati: finestra senza il futuro, ordine alla seduta dopo la decisione,
prestito del corto senza interesse sul ricavato, DFF+1% sul lungo, somma mai sopra 1,5 per r=4% e 8%, soglia di cambio, solo lunghe senza corti, SPY non scambiato). Dati controllati: `risultati/controllo_dati.md`. Non committato (richiesta del brief); commit di partenza scritto nel registro.
Dati: `stock/ricerca/dati/p61_yahoo_*.csv`, `p61_fred_*.csv`.

### Varianti provate
5 su 5 previste, nessuna fallita, nessuna aggiunta. Registro: `stock/ricerca/prova_061/risultati/varianti.csv` (5 righe, sola aggiunta). Dettaglio: `risultati/varianti.json`, `rendimenti_giornalieri.csv` (insieme, gamba netta e lorda, SPY), `ordini_di_fine_mese.csv`.
N dello sconto = 21 (5 + 16 della famiglia B della prova 28); accanto non ufficiali N = 29 e N = 107: la probabilità con sconto resta 0,86-0,99 in tutte le varianti, quindi **lo sconto non decide**: decide il confronto con lo SPY.

### Risultati (2016-2024; insieme = SPY + gamba)
| Variante | Sharpe (SPY 0,84) | Annuo composto (SPY 14,4%) | Discesa (SPY -33,7%) | t robusto | Prob. con sconto N=21 | Prob. di battere lo SPY | Anni non positivi | Gamba netta / lorda annua | Costo gamba annuo |
|---|---|---|---|---|---|---|---|---|---|
| V1 252, lunghe e corte, r 4% | 0,64 | 10,7% | -27,4% | 2,35 | 0,92 | 0,23 | 2016, 2018, 2022 | -3,2% / -0,4% | 2,8% |
| **V2 126, lunghe e corte, r 4%** | **0,91** | **16,5%** | **-23,8%** | **3,31** | **0,99** | **0,60** | 2018, 2022 | +1,9% / +4,9% | 3,0% |
| V3 media 21-63-252 | 0,89 | 15,4% | -23,4% | 3,31 | 0,99 | 0,57 | 2018, 2022 | +0,8% / +3,1% | 2,3% |
| V4 252, solo lunghe | 0,85 | 15,1% | -30,5% | 2,96 | 0,98 | 0,51 | 2018, 2022 | +0,8% / +3,4% | 2,6% |
| V5 252, r 8% | 0,64 | 11,1% | -27,3% | 2,34 | 0,92 | 0,24 | 2016, 2018, 2022 | -2,6% / +0,3% | 3,0% |

Rotazione (somma dei cambi di quota l'anno): V1 4,1; V2 4,8; V3 8,6; V4 2,3; V5 4,4. Somma dei valori assoluti: massimo 1,50 (V1, V2, V3, V5), media 1,3-1,5 (V3 0,9, V4 0,8). Costi della V2: scambi 0,24%, lungo 2,61%, corto 0,15% l'anno.
Anno per anno, insieme V2 contro SPY (composto): 2016 +16,5 / +12,0; 2017 +13,6 / +21,7; **2018 -9,9 / -4,6**; 2019 +45,7 / +31,2; 2020 +44,2 / +18,3; 2021 +35,2 / +28,7; **2022 -7,8 / -18,2**; 2023 +5,2 / +26,2; 2024 +19,8 / +24,9. Batte lo SPY in 5 anni su 9 (2016, 2019, 2020, 2021, 2022).
Gamba V2 da sola, netto annuo per anno: 2016 +4,2; 2017 -6,5; 2018 -5,1; 2019 +10,4; 2020 +19,1; 2021 +5,5; 2022 +11,6; 2023 -18,3; 2024 -3,8. Per classe, lordo annuo medio: DBC +2,4%, UUP +1,3%, TLT +0,8%, GLD +0,5%. Composta nel 2018 -5,3%, 2020 +20,5%, 2022 +11,5%.
Giorni con lo SPY sotto -2% (82): la gamba V2 fa in media +25 punti base al giorno (V1 +22, V4 +9). Correlazione gamba-SPY: da -0,07 (V4) a -0,19 (V3). Colonna 2008-2015 (senza giudizio; V2 dal 4/9/2007, le altre dal 3/3/2008): V2 insieme 11,5% l'anno contro 6,2% dello SPY (stesso periodo), V1 9,3% contro 7,8%, V3 6,9% contro 7,8%, V4 8,4%, V5 9,5%.
Lettura «oppure» delle regole: V2, V3 e V4 hanno lo Sharpe sopra lo SPY (di 0,01-0,07, dentro il rumore) ma restano bocciate dagli anni 2018 e 2022 dell'esame.

### Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe: V2. Non è robusta: la stessa idea a 252 giorni (V1) scende a 0,64, la media dei tre orizzonti (V3) a 0,89 con lo stesso t, il solo lungo (V4) a 0,85; il risultato dipende dall'orizzonte guardato (il 2016, -20% della gamba V1, pesa molto) e la scelta della migliore è fatta a posteriori.
Il valore dei corti non è chiaro: V1 con corti perde 3,2% netto contro +0,8% della V4 solo lunga, ma V2 con corti guadagna 1,9%. Raddoppiare la gamba (V5) non migliora nulla. Il guadagno dei corti nei crolli è reale (+22-25 punti base nei giorni con lo SPY sotto -2%), ma la gamba rende poco negli anni buoni e costa 2,3-3,0% l'anno.

### Anomalie e possibili errori di motore o dati
* UUP: aperture del novembre 2007 fuori posto (13/11/2007, +9,1% sul salto notturno): prima del primo segnale, non entra nei conti.
* DFF ha 6.575 righe dal 2007 (le regole 6.576); DTB3 non usato. Nessun salto falso sui dividendi di TLT e DBC.
* Il prestito sul lungo a DFF+1% su **tutto il lungo** pesa 2,4-2,6% l'anno (tassi al 5% nel 2023-24): così è scritto, ma è la voce più grande dei costi.
* Difetto mio, dichiarato: `VERIFICA.md` diceva partenza comune; nel codice la V2 parte dal 4/9/2007 (finestra di 126 giorni). Non rieseguito (il registro è in sola aggiunta); cambia la colonna 2008-2015 e, di poco, lo stato di partenza del 2016.
* Nessun errore di motore trovato.

### Varianti non previste che proporrei (non eseguite)
1. Prestito sul lungo solo sulla quota netta (lungo meno corto), o a costo zero se la gamba è finanziata da liquidità già in conto: misura quanto del risultato è costo di leva e quanto segnale.
2. Nessun ritocco dell'orizzonte (126, 189...): sarebbe adattamento ai dati.

### Letture delle regole che ho scelto (dettaglio in `VERIFICA.md`)
1. Segnale con righe fino alla chiusura del fine mese compreso, ordine all'apertura del giorno dopo; rendimento giornaliero `p_prima*(AdjOpen/AdjClose_prec -1)+p_dopo*(AdjClose/AdjOpen-1)`.
2. Soglia di cambio per classe sul segno dell'obiettivo (0 conta come segno), tetto 1,5 applicato all'obiettivo e alla posizione risultante.
3. Partenza da zero al primo fine mese con segnali; serie continua dal 2007-2008, giudizio dal 4/1/2016.
4. Prestito e DFF per giorni di calendario fra le chiusure, `/365`, sulla posizione tenuta dalla chiusura precedente; nessuna tassa sulle vendite; Sharpe senza sottrarre il tasso privo di rischio.
5. N = 21 ufficiale; V = dispersione degli Sharpe dell'insieme delle varianti senza quelle con |t| sopra 3 (come prove 57-59).
6. Esame letto nel modo più severo (tutto `esame.py`, più probabilità di battere lo SPY 0,80 e Sharpe più alto), con la lettura «oppure» accanto.

### Domande aperte
1. «Ogni anno solare positivo» sull'insieme che contiene lo SPY al 100%: 2018 e 2022 sono negativi per lo SPY stesso, quindi l'esame è impossibile da passare se la gamba non basta a compensarli. Va letto sull'insieme (come ho fatto) o sulla differenza dallo SPY (regola delle compagne)? Con la seconda V2 batte lo SPY in 5 anni su 9 e perde nel 2018.
2. Le regole dicono che le miscele G della prova 28 sono «senza tendenza»: due (`faber_5_classi_media_126/210`) hanno tendenza su obbligazioni e oro, altre quattro il rendimento a 252 giorni: N = 21 ufficiale, 29 accanto. Non cambia l'esito.
3. Il prestito su tutto il lungo è voluto (prudenza) anche con la gamba sopra uno SPY già finanziato dal capitale? Solo una variante dichiarata può cambiarlo.
