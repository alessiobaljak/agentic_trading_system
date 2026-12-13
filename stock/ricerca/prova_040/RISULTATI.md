# Prova 40: premio della varianza con obbligazioni e oro quando lo SPY è fuori — risultati (13 dicembre 2026)

Tabelle complete: `RISULTATI_AUTO.md`; serie: `risultati/serie_nette.csv.gz`, `risultati/risultati.json`; registro: `varianti.csv` (4 righe); letture: `VERIFICA.md`.

## Riepilogo
**Esito secondo l'esame scritto prima: nessuna delle 4 varianti è promettente.** Tutte e quattro mancano solo (X3 anche altro) la condizione «ogni anno positivo»: il 2022 è negativo in tutte (IEF −12,5%, TLT −9,2%, oro −15,8%, miscela −14,1%), perché nel 2022 azioni e obbligazioni sono scese insieme. Migliore: **X2 (TLT)**: Sharpe 1,01, t robusto 4,60, probabilità con sconto N=32 0,97, probabilità di battere lo SPY 0,97, discesa −27,1% (SPY −51,9%), un solo anno negativo (2022). Rispetto alla 36 sola (Sharpe 0,78, discesa −29,7%, anni negativi 2008, 2018, 2022) si guadagna in tutto, ma l'esame non è passato. Non è un giudizio di credibilità.

## La prova come è scritta (citata, non riformulata) e scala di tempo
«Peso SPY w(t) = V1 della prova 36 (media dei 17 voti, R da 5 a 21), stessi tempi: deciso con la chiusura di t, vale dal rendimento di t+2. Il resto, 1 − w(t), va in un fondo X secondo la variante. Costi: 0,02% per lato sul valore cambiato in ogni fondo, tassa SEC sulle vendite. Nessuna leva, nessun corto.» Varianti: X = IEF; TLT; GLD; metà IEF e metà GLD. Esame: probabilità di battere lo SPY ≥ 0,80, sconto N = 32, ogni anno 2008-2024 positivo, t robusto ≥ 3, discesa massima minore di quella dello SPY. Scala: giorni di borsa, segnale a chiusura t, ordine a chiusura t+1, rendimento da t+2. Periodo 2 gennaio 2008 – 31 dicembre 2024 (17 anni, 4.279 giorni); periodo chiuso non toccato.

## Implementazione (file, commit)
`prova.py` (importa senza modifiche `prova_036/prova.py`: voti, peso V1, ritardo, misure; `prova_001/esame.py`; `prova_018/conto.py`; `vault.py`), `scarica.py` (solo ^IRX, `dati/p40_yahoo_IRX.csv`, 4.425 righe 2007-06-01 – 2024-12-31, nessun buco), `test_prova040_motore.py` (4 test passati). Commit al calcolo: quello della testa del repository con il codice della prova non ancora committato (come da richiesta: non committato). La V1 della 36 ricalcolata con lo stesso codice dà Sharpe 0,7812, identico al suo `risultati.json` (controllo bloccante nel codice).
Nota di esecuzione: il primo lancio ha applicato per errore alla sola cassa ^IRX (conto accanto, non variante) il costo a due lati; corretto (un lato, come la 36) e rilanciato. Le 4 varianti sono uguali nei due lanci, non registrate due volte (rilancio con registro in sola lettura): `varianti.csv` ha 4 righe.

## Varianti provate (numero totale, elenco, percorso del registro)
4 su 4 previste, nessuna fallita: X1_IEF, X2_TLT, X3_GLD, X4_meta_IEF_meta_GLD. Registro: `/home/user/agentic_trading_system/stock/ricerca/prova_040/varianti.csv`.

## Risultati (netti di costi)
SPY comprato e tenuto: Sharpe 0,60, annuo composto 10,6%, discesa −51,9%. Sconto: V = 24 Sharpe (18 della 34, 2 della 36, 4 di questa), dispersione 0,276, Sharpe di confronto 0,58 (N=32).

| variante | Sharpe | annuo comp. | discesa max | t robusto | p sconto N=32 | p batte SPY | anni non positivi | beta | corr con la 36 | Sharpe senza costi | costo bp/giorno | cambi/anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| X1 IEF | 0,88 | 12,8% | −26,8% | 4,08 | 0,92 | 0,90 | 2022 | 0,60 | 0,98 | 0,92 | 0,23 | 78,4 |
| X2 TLT | **1,01** | 15,8% | −27,1% | 4,60 | 0,97 | 0,97 | 2022 | 0,54 | 0,91 | 1,04 | 0,23 | 78,4 |
| X3 GLD | 0,73 | 11,3% | −37,4% | 3,47 | 0,76 | 0,72 | 2008, 2018, 2022 (composto anche 2011) | 0,64 | 0,90 | 0,77 | 0,23 | 78,4 |
| X4 IEF+GLD | 0,82 | 12,2% | −29,4% | 3,89 | 0,87 | 0,85 | 2008, 2022 (composto anche 2018) | 0,62 | 0,96 | 0,86 | 0,23 | 78,4 |

Anni chiave (composto netto): 2008 / 2018 / 2022: X1 +3,0 / +0,3 / −12,5; X2 +16,6 / +2,3 / −9,2; X3 −19,2 / −1,8 / −15,8; X4 −8,2 / −0,8 / −14,1; la 36 sola −8,1 / −1,1 / −10,3.
Giorni in cui X guadagna mentre lo SPY perde (su 4.279): X1 1.196 (contributo +88 punti percentuali sommati), X2 1.198 (+208), X3 971 (+138), X4 1.021 (+95).

## Confronto con la 36 sola e conti accanto (non ufficiali)
| serie | Sharpe | annuo comp. | discesa max | t robusto | anni non positivi |
|---|---|---|---|---|---|
| 36 sola (cassa a zero) | 0,78 | 11,1% | −29,7% | 3,66 | 2008, 2018, 2022 |
| 36 con cassa pagata ^IRX | 0,79 | 11,3% | −29,5% | 3,72 | 2008, 2022 |
| IEF da solo | 0,41 | 2,7% | −23,9% | 1,76 | 5 anni |
| TLT da solo | 0,24 | 2,6% | −48,4% | 1,07 | 7 anni |
| GLD da solo | 0,45 | 6,5% | −45,6% | 1,99 | 5 anni |

Separazione dell'interesse: la cassa a ^IRX (tasso medio 1,14% l'anno, cassa il 15% del tempo) porta solo +0,01 di Sharpe e +0,2 punti di rendimento; il salto della X2 (+0,23 di Sharpe, +4,7 punti) non viene dagli interessi di cassa ma dal rialzo dei titoli di Stato nei giorni in cui lo SPY è fuori o scende (il 2008 con TLT +16,6% invece di −8,1%). Cautela: IEF e TLT da soli hanno Sharpe bassi (0,41 e 0,24) in questo periodo, quindi il merito è del tempo (si tengono quando lo SPY è fuori), e la correlazione con la 36 è alta (0,91-0,98): le varianti sono la stessa strategia con la cassa riempita, non una strategia nuova.
Senza sconto e con V dei soli 4 Sharpe (instabile) la probabilità è 1,00 per X1, X2 e X4; con N=20 e V a 24: X1 0,95, X2 0,99, X3 0,83, X4 0,92. L'esito dell'esame (non promettente) non cambia con nessuna delle letture dello sconto, perché manca il 2022 in tutte.

## Variante migliore e sua sensibilità alle varianti vicine
X2 (TLT) per Sharpe, t e probabilità. Vicine: IEF (X1, durata minore) Sharpe 0,88, stesso unico anno negativo, ma nel 2022 perde di più (−12,5% contro −9,2% di TLT); non ho analizzato il perché (il solo TLT da solo ha perso −31% nel 2022, quindi il peso della cassa in quei mesi conta). Con l'oro (X3) il risultato peggiora molto (2008 −19,2%): l'oro è sceso con le azioni nel 2008, non è stato un rifugio in quella fase. La miscela (X4) cade fra X1 e X3. L'ordine dei risultati è stabile (TLT > IEF > miscela > oro) e tutte le varianti con titoli di Stato battono la 36 per Sharpe e discesa.

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato nei dati: ^IRX senza buchi, IEF, TLT, GLD con dato su ogni giorno dello SPY del periodo.
* I cambi all'anno sono 78,4 (il peso continuo cambia quasi ogni giorno): come nella 36; il costo è 0,23 punti base al giorno (Sharpe senza costi −0,03/−0,04 rispetto al netto): conta poco.
* Il conto del 2022 sta sul margine di una sola condizione: la media annua del 2022 di X2 è negativa (−9,2% composto).
* La probabilità con V dei soli 4 Sharpe vale 1,00 per costruzione (dispersione minuscola): non è un numero da usare, scritta solo accanto.
* Le correlazioni con la 36 (0,90-0,98) mostrano che il beta (0,54-0,64) è quasi quello della 36: la strategia guadagna ancora di più quando la borsa sale.

## Varianti non previste che proporrei (non eseguite)
Nessuna da eseguire a caso: vista la regola «ogni anno positivo» e il 2022, un'idea sarebbe il fondo X scelto in base al segno del rendimento a 12 mesi (obbligazioni solo se salgono, altrimenti contanti), che è un'altra regola (momento delle obbligazioni, Antonacci 2014) con la sua prova; la proposta va alla sessione principale, non è stata calcolata.

## Domande aperte
1. L'esame scritto richiede «ogni anno positivo» con la media annua > 0 (come `esame.py`): X2 e X1 falliscono solo per il 2022 (composto −9,2% e −12,5%). La regola resta così per scelta del proprietario: confermare che non si cambia (non l'ho modificata).
2. Le prove 41 e 42 contano in N=32 ma i loro Sharpe non entrano nella dispersione V (non disponibili durante il mio calcolo): ho usato V a 24 numeri (letto in VERIFICA.md, punto 4). Se la sessione principale vuole V con i 12 Sharpe, ricalcolare con `risultati/serie_nette.csv.gz`; l'esito non cambia (manca il 2022).
3. Non ho potuto verificare con `git log` che REGOLE.md fosse committato (blocco dell'area sulla storia di git): fatto fede sul commit ced95b7 del brief, `git status` pulito per quel file.
4. La cartella `prova_040/` contiene file non miei (`SPY.csv`, `alpaca_*.csv.gz`, pesanti, già presenti quando sono arrivato): non toccati; da controllare se vanno altrove.
