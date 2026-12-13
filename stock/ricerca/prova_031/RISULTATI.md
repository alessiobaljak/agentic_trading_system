# Prova 31: l'universo per valore di borsa — risultati (13 dicembre 2026)

### Riepilogo
Calcolate tutte le 117 varianti (111 + 6), 0 fallite, **0 candidate**. Esito secondo l'esame scritto prima: **non promettente**. Lo Sharpe netto
più alto è 0,23 (giorno K21, tenuta 5, rendimento 1,8% l'anno, t robusto 0,77); 17 varianti su 117 hanno Sharpe positivo, nessuna ha tutti gli anni positivi.
Rispetto all'universo vecchio: mediana della differenza -0,09, migliorano 47 su 117. Non giudico la credibilità.

### La prova come è scritta e scala di tempo
`REGOLE.md` (inclusa la sezione «Correzione prima del calcolo dei rendimenti», commit cc4bb10) e `griglia.py`; letture in `VERIFICA.md`.
Giorni di borsa, entrata alla chiusura, tenute 1, 5, 21 giorni, 10% comprato e 10% venduto; parte B come la prova 29. Periodo di sviluppo 2016-2024 (periodo chiuso mai toccato).

### Implementazione (file, commit)
Cartella `stock/ricerca/prova_031/`: `universo.py`, `scarica_azioni.py` (fatti con tutte le classi, data.sec.gov, 2 richieste al secondo, nessun 403/429, 1.292 CIK in `dati/p31_sec/`),
`costruisci_universo.py`, `controllo_dati.py`, `pannello31.py`, `prova.py`, `rapporto.py`, `test_universo.py` (10 test, passano: tra cui frazionamento futuro che non cambia il valore,
AAPL reale, filtro di valore, filtro del rapporto con e senza frazionamento, ripiego sul secondo concetto). Codice non ancora committato (ultimo commit del repo come riferimento nel registro).
Seme 18 (fabbrica) e 29 (combinazione).

### Varianti provate
117 (111 della fabbrica: 37 segnali x 3 tenute; 6 della combinazione). Registro: `stock/ricerca/prova_031/varianti.csv` (117 righe). Nessuna variante fuori griglia.

### Controllo dei dati (completo in `risultati/controllo_dati.md`)
* Fatti scartati dal filtro del rapporto (oltre 5 volte dalla mediana degli ultimi 3, senza frazionamento): **2.412**; scartati per valore oltre 3.500 miliardi: 27 mesi-simbolo.
  Dopo il filtro: valore massimo 3.482 miliardi; salti oltre 15 volte mese su mese: 9 (5 dentro la classifica).
* Titoli senza azioni ancora: fra i titoli quotati e sopra 5 $, in media 170 al mese senza fatto (2017-2024) e 76 senza CIK; 211 simboli con CIK non hanno mai un valore di borsa.
  GOOGL, GOOG e META ora ci sono (somma delle classi). Prime 20 plausibili al 2016-02, 2020-01 e 2024-01.
* Mesi: 2016-01 senza universo, 2016-02 con 43 titoli, da marzo 2016 500 ogni mese (mesi sotto 400: 2 su 108).
* Senza CIK: 172 simboli del bacino; quota degli scambi in dollari 7,5% (2016), 6,7% (2018), 2,8% (2020), 0,5% (2022), 0,1% (2024); le regole dicevano circa 6,9%.
* Limite del bacino: delle 500 per valore, in media il 27% (da 21% a 47% nel 2016) non è fra le 500 per scambi del vecchio universo.
* Confronto con RSP (media a pesi uguali, rendimento composto; correlazione giornaliera con RSP, nuovo contro vecchio): 2016 11,3% contro 10,9% (RSP 11,9%; 0,99 contro 0,99); 2017 23,3% / 21,9% (RSP 18,5%; 0,98 / 0,96);
  2018 -6,1% / -7,9% (RSP -7,8%); 2019 30,8% / 28,8% (RSP 28,9%); 2020 19,9% / 29,7% (RSP 12,6%; 0,98 / 0,97); 2021 24,7% / 14,2% (RSP 29,4%; 0,95 / 0,79); 2022 -15,6% / -19,2% (RSP -11,6%);
  2023 18,0% / 22,5% (RSP 13,7%); 2024 17,3% / 17,1% (RSP 12,8%; 0,98 / 0,94). Il nuovo universo segue RSP meglio del vecchio (correlazione 0,95-0,99 ogni anno); il dato è sano.

### Risultati
Tabella completa delle 117 ordinate per Sharpe netto: `risultati/tabella_117.md` (e `.csv`); statistiche: `risultati/statistiche.md`.
* Sharpe: min -3,27, mediana -0,33, max 0,23. Costo medio 1,87 punti base al giorno (da 0,59 a 8,48). t robusto massimo 0,77. Probabilità con sconto (N = 234 e N = 117): massima 0,000.
* Nessuna variante con tutti gli anni positivi.
* Prime 10 (Sharpe | rendimento annuo | discesa | t robusto | anni non positivi | beta | costo bp/giorno | diff. con vecchio):
  1. giorno K21 tenuta 5: 0,23 | 1,8% | -23% | 0,77 | 3 | 0,15 | 1,46 | +0,17
  2. rimbalzo K3 tenuta 21: 0,19 | 0,7% | -11% | 0,61 | 4 | 0,06 | 0,70 | +0,32
  3. rimbalzo K3 tenuta 5: 0,17 | 1,1% | -29% | 0,46 | 7 | 0,11 | 2,11 | +0,12
  4. notte meno giorno K21 tenuta 5: 0,16 | 1,0% | -15% | 0,60 | 5 | 0,10 | 1,42 | +0,19
  5. tendenza K252 S21 tenuta 21: 0,16 | 1,2% | -20% | 0,51 | 3 | 0,01 | 0,75 | -0,15
  6. rimbalzo K5 tenuta 21: 0,15 | 0,7% | -13% | 0,51 | 4 | 0,07 | 0,77 | +0,23
  7. tendenza K252 S21 tenuta 5: 0,15 | 1,1% | -23% | 0,49 | 3 | -0,01 | 0,90 | -0,23
  8. tendenza K252 S21 tenuta 1: 0,11 | 0,6% | -26% | 0,37 | 3 | -0,02 | 1,25 | -0,16
  9. giorno K5 tenuta 21: 0,08 | 0,3% | -12% | 0,27 | 4 | 0,07 | 0,78 | +0,27
  10. giorno K21 tenuta 1: 0,08 | 0,2% | -28% | 0,25 | 5 | 0,18 | 2,54 | +0,26
* Confronto con l'universo vecchio (solo per capire): mediana delle differenze -0,09 (media -0,08); migliorano 47 su 117 (fabbrica 43 su 111, combinazione 4 su 6).
  Per famiglia (migliorano/n, mediana della differenza): 1: 15/15 (+0,14); 2: 0/12 (-0,16); 3: 23/36 (+0,09); 4: 2/6; 5: 0/6; 6: 0/6; 7: 0/6 (-0,73); 8: 1/6; 9: 0/6; 10: 0/6; 11: 2/3; 12: 0/3; 13 combinazione: 4/6 (+0,13).
  Le combinazioni restano tutte negative (miglior Sharpe -0,51); partono il 4 giugno 2018 (1.656 giorni), non da febbraio 2018 come scritto «circa» nelle regole.

### Variante migliore e sua sensibilità alle varianti vicine
Giorno K21 tenuta 5 (Sharpe 0,23). Vicine: stesso segnale tenuta 1 0,08 e tenuta 21 -0,14; stesso segnale K5 tenuta 5 0,03, K63 tenuta 5 -0,11, K252 tenuta 5 -0,33. Cade subito appena ci si sposta: un picco isolato, non un altopiano. Il valore è comunque lontano da ogni soglia.

### Anomalie e possibili errori di motore o dati
1. Errori di scala EDGAR (risolti dalla correzione scritta): senza filtro 12 simboli erano sopra 3.500 miliardi. Con il filtro restano 9 salti oltre 15 volte da un mese all'altro (5 dentro la classifica): possibili errori di scala più piccoli o fatti veri (emissioni, fusioni) non distinguibili.
2. Il filtro del rapporto confronta con la mediana dei soli fatti validi precedenti: un salto vero e permanente oltre 5 volte (fusione, scissione) viene scartato per sempre e il titolo esce dopo 400 giorni (fatto vecchio). 2.412 fatti scartati (KDP, CNX, FCEL, BLIN, SLS, ALT, GRMN... fra i più colpiti): in parte errori veri, in parte probabilmente salti veri. Non misurato.
3. Fatti prima del 4 gennaio 2016 senza il fattore di frazionamento: validi ma esclusi dal confronto del rapporto (scelta mia, non scritta).
4. Titoli con CIK e senza fatto delle azioni: circa 170 al mese (ADR, fondi chiusi, società con altri moduli): fuori.
5. Il verso di S nelle regole originali era all'incontrario (già corretto dalla sessione principale).
6. Avvisi di divisione per zero nel codice della prova 29 (`1/sd`) in giorni con deviazione zero: stessi della prova originale, non toccati.

### Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: su un universo di società grandi i segnali della fabbrica restano deboli. Una lettura da fare fuori da questa prova: dove sta il rendimento di segnali come «giorno K21» (costo, fascia di capitalizzazione).

### Domande aperte
* Il filtro del rapporto scarta per sempre i salti veri di azioni (fusioni, emissioni grandi): va bene o si vuole un ripristino dopo N fatti coerenti? (Non cambia l'esito: lo Sharpe massimo è 0,23.)
* Il confronto «vecchio» usa i risultati già salvati delle prove 18 e 29; confermo che serve solo per capire.
* Le 211 società con CIK che non hanno mai un valore di borsa: si recuperano (altri concetti, altre fonti) o si accetta il limite?

### Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (17 punti), più: (a) fatti (b) e (c): per ogni deposito il periodo con la data di riferimento più recente (e per (c) l'inizio più recente, cioè il trimestre); (b) ripiego e (c) per giorno d solo se (a) non ha un fatto valido entro 400 giorni; (c) fatti senza fattore di frazionamento (prima del 2016) non entrano nel confronto del rapporto; (d) il filtro del valore usa il prezzo e il fattore del giorno d e si applica ogni mese (in un mese si scarta, nel successivo si può riusare); (e) parità nei ranghi: ordine alfabetico; (f) esame: candidata solo con N = 234 (V delle 234), t robusto, ogni anno positivo, beta, battere lo SPY; (g) senza seconda lettura dei costi (file di prova 30 assente).
