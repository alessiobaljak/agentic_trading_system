# Prova 59: l'eccesso dei fondi dei paesi asiatici di giorno, che la notte rientra (risultati, 14 dicembre 2026)

## Riepilogo
**Esito secondo l'esame scritto prima: non promettente. Nessuna delle 4 varianti passa.** Tutte hanno il netto negativo (Sharpe netto da -2,88 a -0,11), nessuna batte lo SPY (probabilita' 0,00; SPY Sharpe 0,86),
quasi tutti gli anni sono negativi. Il segno c'e' ma e' piccolo: **al lordo** la variante 1 (rientro continuo) fa Sharpe +0,52 e il suo contrario (variante 4) -0,52, cioe' di notte il fondo rientra davvero un po';
ma i costi (4,4 punti base al giorno, circa 11% l'anno, due scambi al giorno) mangiano tutto: la variante 1 passa da +0,52 a -1,85. Come scritto nell'avvertenza delle regole, serve un rientro lordo sopra circa 0,07% al giorno sul rischio impiegato: qui il lordo e' circa 0,02% al giorno.
Variante migliore (solo per l'ordine): la 2, Sharpe netto -0,11, t robusto -0,36: non e' una candidata, e' la meno peggio. Non scrivo «strategia valida»: la credibilita' non e' stata nemmeno in discussione.

## La prova come e' scritta (citata, non riformulata) e scala di tempo
«Per il fondo `i` e il giorno `t`: `s_i(t) = Close_i(t)/Open_i(t) − 1` (seduta americana), `m(t) = Close_SPY(t)/Open_SPY(t) − 1`. `β_i(t)` = pendenza dei minimi quadrati di `s_i` su `m` sulle **60 sedute prima di t** (t escluso);
`e_i(t) = s_i(t) − β_i(t)·m(t)`; `z_i(t) = e_i(t)/deviazione standard dei residui delle 60 sedute`. Ordine alla **chiusura di t** (asta), uscita all'**apertura di t+1** (asta); posizione sul fondo `p_i` e copertura sullo SPY `−Σ β_i p_i`.
Costi: **0,05% per lato** sui fondi, 0,01% per lato sullo SPY più tassa SEC sulle vendite; prestito 0,3% l'anno sul venduto; mai somma dei pesi lordi sopra 1; si parte dopo 60 sedute.»
Varianti: 1 `p_i = −clip(z_i,−2,+2)/12`; 2 come la 1 solo con `|m(t)| ≥ 1%`; 3 un solo fondo, quello con `|z|` massimo, se `|z| ≥ 2`, `p = −sign(z)·0,5`; 4 il contrario della 1.
Scala di tempo: giorni di borsa, una notte per volta (dall'asta di chiusura di t all'asta di apertura di t+1); conto sui giorni, 252 l'anno. Periodo: primo segnale 1 aprile 2016 (61esima seduta), ultimo giorno di uscita 31 dicembre 2024, 2.203 giorni.
Dati: Yahoo 6 fondi (EWJ, EWY, EWT, EWH, EWA, EWS) e `dati/SPY.csv`, nessun dato dal 2025. Letture mie dichiarate: `VERIFICA.md` (scritta prima di ogni rendimento).

## Implementazione (file, commit)
`/home/user/agentic_trading_system/stock/ricerca/prova_059/`: `scarica.py`, `prova.py`, `test_prova059_orari.py` (6 test passati: beta e deviazione senza il giorno t, 61esima seduta, uscita all'Open di t+1,
pesi lordi mai sopra 1, copertura SPY di segno opposto a Σβp, variante 3), `VERIFICA.md`, `RISULTATI.md`, `risultati/` (`varianti.csv`, `varianti.json`, `rendimenti_giornalieri.csv`, `controllo_dati.md`).
Regole al commit 98897e3 (dato dal brief; il log di git e' bloccato dal controllo dell'area, non verificato da me). Codice della prova non ancora committato (lo fa la sessione principale). Nessun seme (nessun caso).

## Varianti provate (numero totale, elenco, percorso del registro)
4 (tutte e sole quelle previste, una esecuzione ciascuna, nessuna fallita): V1 rientro continuo, V2 solo grandi mosse, V3 un solo fondo estremo, V4 contrario di V1.
Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_059/risultati/varianti.csv` (intestazione + 4 righe, in sola aggiunta).
Sconto: **N = 93** (4 + 89 varianti della prova 28 che usano fondi per paese, conto in `VERIFICA.md` punto 1); V = dispersione degli Sharpe delle 4 varianti senza quelle con |t| sopra 3 (restano V2 e V3).

## Risultati (4 varianti; esame: `prova_001/esame.py`, sconto di `prova_018/conto.py`)
| Variante | Giorni (con posizione) | Annuo composto | Discesa max | Sharpe lordo | Sharpe netto | t robusto | Anni negativi | Prob. con sconto N=93 | Prob. senza sconto | Prob. di battere lo SPY | Costo medio |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 rientro continuo | 2.203 (2.203) | -8,3% | -54% | +0,52 | -1,85 | -4,95 | 8 su 9 (tutti tranne il 2020) | 0,00 | 0,00 | 0,00 | 4,4 punti base/giorno (11% l'anno) |
| 2 solo grandi mosse (|m|>=1%) | 2.203 (355) | -0,4% | -10% | +0,49 | -0,11 | -0,36 | 7 su 9 (positivi 2018, 2020) | 0,006 | 0,36 | 0,00 | 0,8 (2,0% l'anno) |
| 3 un solo fondo, |z|>=2 | 2.203 (525) | -2,3% | -23% | +0,28 | -0,46 | -1,37 | 6 su 9 (positivi 2020, 2021, 2024) | 0,001 | 0,09 | 0,00 | 1,4 (3,5% l'anno) |
| 4 contrario della 1 | 2.203 (2.203) | -12,6% | -70% | -0,52 | -2,88 | -7,61 | 9 su 9 | 0,00 | 0,00 | 0,00 | 4,4 (11% l'anno) |
SPY sugli stessi giorni: Sharpe 0,86. Sconti non ufficiali: con N = 106 (tutta la griglia della 28) e N = 85 (senza le miscele G) le probabilita' restano sotto 0,01 (V2 0,005-0,006).

Accanto, senza giudicare (dettagli in `risultati/varianti.json`):
* **Beta sullo SPY**: 0,03, 0,04, 0,02, -0,03 (circa 0, come atteso per costruzione).
* **Lordo annuo per anno, in %** (V1): 2016 +7,1; 2017 -3,0; 2018 +5,8; 2019 -1,9; 2020 +14,3; 2021 +8,0; 2022 -1,9; 2023 -3,7; 2024 -2,0 (netto: -4,1; -13,5; -6,0; -12,2; +3,5; -3,0; -13,0; -14,8; -13,2). Il lordo e' positivo in 5 anni su 9 e cala dopo il 2021.
* **2016-2019 contro 2020-2024** (Sharpe netto): V1 -3,15 / -1,44; V2 -0,26 / -0,09; V3 -1,24 / -0,22; V4 -4,32 / -2,50.
* **Giorni in cui lo SPY perde piu' del 2%** (79 giorni di uscita): rendimento medio netto V1 +2,5 punti base, V2 -2,6, V3 +9,5, V4 -12,9. Poco, e V2 (fatta per le grandi mosse) e' negativa.
* **Risultato per fondo** (lordo annuo, copertura esclusa, V1): EWJ 0,22%, EWY 0,16%, EWT 0,10%, EWH 0,35%, EWA 0,88%, EWS 0,41% (somma 2,1% l'anno prima dei costi); l'eccesso rientra di piu' in Australia. V3: EWT +0,96%, EWY -0,44%.
* **Correlazione con la notte dello SPY** (la serie della prova 1, ricalcolata): V1 0,12, V2 0,21, V3 0,03, V4 -0,12.

## Variante migliore e sua sensibilita' alle varianti vicine
Nessuna variante e' promettente. La meno peggio, la 2 (Sharpe netto -0,11), e' la piu' vicina a zero perche' scambia poco (355 notti): non perche' il segnale funzioni (lordo 0,49, simile alla 1). La 1 e la 4 sono specchio:
lordo +0,52 e -0,52, quindi il segno del rientro e' stabile e il proseguimento non c'e'; il costo di 4,4 punti base al giorno e' piu' di dieci volte il lordo medio. Limitare agli scambi forti (2 e 3) riduce il costo ma non lo porta sotto il lordo.
Nessuna sensibilita' ai parametri da dire: le soglie sono quelle scritte (non ritoccate).

## Anomalie e possibili errori di motore o dati
* Nessun errore di dati o di motore trovato. Calendario dei 6 fondi uguale a quello dello SPY, nessuna apertura vuota (`controllo_dati.md`).
* **Dividendi grandi**: EWT ha stacchi del 15,4% (12 dicembre 2022) e dell'11,2% (2023): veri dividendi (la prova usa il salto corretto, il dividendo e' di chi tiene alla chiusura; chi e' corto lo paga). EWY, EWA e gli altri fondi hanno stacchi di 1-4% ogni giugno e dicembre. Cosi' la serie a corto e a lungo e' coerente; i dividendi del fondo comunque non sono guadagno della strategia (lungo e corto sono di segno opposto).
* Notti con salti fra -15% e +14% (marzo 2020): veri.
* **Limite dichiarato**: il segnale usa il `Close(t)` finale, che nella realta' si conosce solo alla chiusura (serve ordine all'asta con segnale letto pochi minuti prima). Il prestito dei fondi per paese (0,3% l'anno) e' quello delle regole: per i fondi asiatici meno liquidi il costo vero puo' essere piu' alto; il risultato negativo non dipende da questo.
* Il lordo di V1 include la copertura SPY, il lordo per fondo no (la tabella per fondo somma a circa 2,1% l'anno contro il lordo totale di circa 3%).

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perche' forte: il lordo (circa 0,02% al giorno) e' di un ordine di grandezza sotto i costi di due scambi al giorno (0,10% sui soli fondi), quindi nessuna soglia diversa cambia l'esito. Una prova sul serio avrebbe bisogno di ordini limite e costi sotto 0,02% per lato (non disponibili sul passato) oppure di un dato di apertura delle borse asiatiche (prezzi di apertura di Tokyo, Seul, ecc. nel giorno dopo, non nel dato Yahoo dei fondi): da scrivere come idea nuova e non come variante di questa.

## Domande aperte
1. La lettura «mai somma dei pesi lordi sopra 1» come limite sui soli fondi (copertura SPY in piu') e' mia (`VERIFICA.md` 5): cambia poco, ma e' una scelta.
2. N = 93 conta come «varianti della prova 28 sui fondi per paese» le 89 che usano almeno un fondo per paese, comprese le 8 miscele con obbligazioni e oro che contengono il cesto paesi: la sessione principale puo' preferire un altro conto (con N = 85 o 106 l'esito non cambia).
3. Il confronto con lo SPY: letto come probabilita' >= 0,80 (piu' severo); anche con «Sharpe sopra lo SPY» l'esito non cambia (tutti gli Sharpe netti sono sotto 0,86).
