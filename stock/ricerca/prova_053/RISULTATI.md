# Prova 53: la liquidità netta della Fed per decidere lo SPY (14 dicembre 2026)

## Riepilogo
**Nessuna variante è promettente secondo l'esame scritto prima.** 8 varianti provate, 0 fallite, tutte registrate. La migliore (variante 3, quattro settimane,
comprato o fuori) fa Sharpe netto 0,79 contro 0,84 dello SPY, t robusto 2,52 (sotto 3), nessun anno negativo, probabilità con sconto N=8 0,91, ma batte lo SPY con
probabilità 0,44 e con Sharpe più basso: non passa. Non è un giudizio di credibilità (lo dà il revisore): con 0 su 8 non c'è nulla da mandare al revisore né da aprire sul periodo chiuso.

## La prova come è scritta (citata) e scala di tempo
Regole: `REGOLE.md` (commit 879d1dc dato dal brief; il log di git è bloccato dal controllo dell'area, non verificato da me). Letture: `VERIFICA.md` (scritto prima di ogni rendimento).
«Liquidità netta `L(t) = WALCL − WTREGEN − 1000 × RRPONTSYD` del mercoledì t»; «Dati noti il giovedì sera: decisione il giovedì dopo la pubblicazione, ordine
all'asta di chiusura del venerdì (un giorno di ritardo), posizione tenuta fino all'asta di chiusura del venerdì dopo»; costi «1,5 punti base per lato per variazione di p,
tassa SEC sulle vendite, prestito 0, mai leva sopra 1»; «si negozia e si giudica dal 4 gennaio 2016 al 31 dicembre 2024».
Scala di tempo: settimane (52 decisioni l'anno, 470 ordini), conto sui giorni di borsa (252 l'anno, 2.264 giorni dal 04/01/2016 al 31/12/2024). Nessun seme (nessun caso casuale).

## Implementazione (file, commit)
`stock/ricerca/prova_053/`: `scarica.py` (FRED, dati in `stock/ricerca/dati/p53_fred_*.csv`, solo fino al 31/12/2024), `prova.py`, `test_prova053_calendario.py` (7 test passati),
`VERIFICA.md`, `risultati/` (`varianti.csv`, `varianti.json`, `rendimenti_giornalieri.csv`, `pesi_per_ordine.csv`, `calendario_ordini.csv`). Codice non committato (come da brief);
il registro riporta il commit corrente e `879d1dc` per le regole. Lancio: `python3 -m stock.ricerca.prova_053.prova`.
Giorno di pubblicazione: il segnale del mercoledì t vale solo dall'asta di chiusura del primo giorno di borsa dopo il giovedì di pubblicazione (venerdì, o lunedì se
venerdì chiuso o se il giovedì è festa e la pubblicazione scivola al venerdì); mai dal mercoledì né dal giovedì stesso (16:30 è dopo le 16:00). Testato.

## Varianti provate
8 (tutte e sole quelle scritte), 0 fallite, nessuna nuova. Registro: `stock/ricerca/prova_053/risultati/varianti.csv` (8 righe + intestazione).
Esame: `prova_001/esame.py` (t robusto, giorni efficaci); sconto `prova_018/conto.py` con N = 8 e V = dispersione degli Sharpe delle 8 varianti senza quelle con |t|>3
(`v_simmetrica`, come prova 49); Sharpe di confronto dello sconto 0,35. La probabilità senza sconto di `esame.py` è accanto in `varianti.json`, non ufficiale.

## Risultati (2016-01-04 → 2024-12-31, netto di costi; SPY: Sharpe 0,84, +14,4% annuo composto, discesa -34%)
| var | regola | Sharpe | annuo comp. | discesa | t robusto | p sconto N=8 | p batte SPY | Sharpe > SPY | anni non positivi | beta | cambi | costo/anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | D13>0, o fuori | 0,74 | 9,1% | -34% | 2,36 | 0,88 | 0,37 | no | 2022 | 0,53 | 51 | 0,14% |
| 2 | D13>0, o corto | 0,23 | 2,5% | -40% | 0,73 | 0,35 | 0,02 | no | 2016, 2019, 2024 | 0,07 | 51 | 0,28% |
| 3 | D4>0, o fuori | 0,79 | 10,3% | -34% | 2,52 | 0,91 | 0,44 | no | nessuno | 0,57 | 112 | 0,25% |
| 4 | D4>0, o corto | 0,35 | 4,8% | -39% | 1,10 | 0,51 | 0,06 | no | 2019, 2020, 2024 | 0,16 | 112 | 0,49% |
| 5 | zD13/2 continuo | 0,22 | 1,8% | -30% | 0,74 | 0,33 | 0,02 | no | 2016, 2019, 2024 | 0,11 | 448 | 0,12% |
| 6 | solo bilancio | 0,43 | 4,9% | -34% | 1,35 | 0,59 | 0,10 | no | 2016, 2022 | 0,57 | 21 | 0,09% |
| 7 | riserve | 0,59 | 7,0% | -34% | 1,88 | 0,77 | 0,22 | no | 2022 | 0,50 | 43 | 0,12% |
| 8 | TGA z4>1 fuori | 0,77 | 11,9% | -34% | 2,55 | 0,91 | 0,40 | no | 2018, 2022 | 0,84 | 41 | 0,14% |

Tutte le 8 hanno tratti fuori o corto, quindi la condizione «oppure Sharpe sopra lo SPY» era applicabile: nessuna la soddisfa. Esito: 0 su 8 (la probabilità di battere lo SPY resta sotto 0,45 in tutte).
Accanto (non giudicato): composto 2018 / 2020 / 2022 (SPY -4,6 / +18,3 / -18,2%): V1 +5,6 / +10,8 / -7,4; V3 +1,3 / -0,1 / +13,2; V4 +4,1 / -15,8 / +47,7; V6 0,0 / +20,3 / -21,6;
V7 +2,1 / +8,0 / -4,4; V8 -13,2 / +0,9 / -6,5. Annuo composto senza i giorni 2020 e 2022 (SPY +19,5%): V1 11,5%, V3 11,4%, V8 16,5%, V2 2,9%, V4 3,0%: senza le due fasi il vantaggio
rispetto allo SPY non compare (resta sotto), e con loro il guadagno viene dalla minor discesa del 2022, non da altro. Correlazione con le prove 36 / 40 (IEF) / 40 (oro) / 49 var.1:
V1 0,51 / 0,46 / 0,52 / -0,18; V3 0,54 / 0,49 / 0,55 / -0,17; V8 0,76 / 0,72 / 0,75 / -0,15 (le alte vengono soprattutto dall'esposizione allo SPY, beta 0,5-0,8). Tutto per variante: `risultati/varianti.json`.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe: V3 (0,79), poi V8 (0,77) e V1 (0,74). Nessuna supera lo SPY. Vicine: V3 → V1 (13 settimane invece di 4) 0,74; V3 → V4 (con corto) 0,35; V1 → V2 (con corto) 0,23;
V1 → V6 (solo bilancio) 0,43; V1 → V7 (riserve) 0,59. Il corto distrugge il risultato (2016, 2019, 2024 negativi); togliere TGA e RRP (V6) quasi dimezza lo Sharpe; il continuo (V5) è peggiore del
tutto-o-niente. Le varianti «comprato o fuori» sono vicine fra loro (0,74-0,79); con il corto il segno è instabile (il 2022 va molto bene in V4 e male in V2).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato. FRED serve il valore di oggi, non la prima pubblicazione (limite dichiarato nelle regole, non verificabile gratis con ALFRED).
* 12 settimane hanno la pubblicazione slittata (giovedì festa): la data vera della Fed non è nota, lettura mia (venerdì, ordine il lunedì).
* 25 uscite fuori dall'ordine nuovo (venerdì chiuso o pubblicazione slittata): la posizione resta a zero per un giorno e si pagano uscita e rientro; effetto sui costi trascurabile.
* RRP vuoto: ultimo valore noto; prima del 4/12/2009 vale 0 (le finestre z da 156 settimane finiscono comunque tutte prima del 2016: nessun peso mancante nel periodo).

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: tutte e 8 stanno sotto lo SPY e il corto peggiora, il risultato non indica una forma vicina da provare.

## Domande aperte
* Il giorno vero di pubblicazione dei 12 giovedì festivi è lettura mia (venerdì, ordine il lunedì); cambierebbe al più una settimana l'anno, non l'esito.
* L'uscita «venerdì festa: ultimo giorno aperto prima» l'ho applicata alla lettera, con rientro all'ordine successivo (un giorno fuori in 25 casi): ambigua con l'ordine del lunedì dopo.
* Per le varianti fuori/corto il confronto con lo SPY è «probabilità ≥ 0,80 oppure Sharpe più alto» (come scritto); con la regola dell'11 dicembre (probabilità ≥ 0,80 sempre) l'esito resterebbe lo stesso (massimo 0,44).

## Letture della regola che ho dovuto scegliere
Giorno di pubblicazione e ordine (VERIFICA.md 1); uscita alla lettera (2); RRP vuoto → ultimo precedente, altrimenti 0 (3); `D = 0` nel ramo «altrimenti», finestra z di 156 settimane con t compreso (4);
contante a rendimento 0, peso derivato e tassa SEC come la prova 49 (5); primo ordine con giorno ≥ 04/01/2016 (6); V dello sconto come la prova 49 (7); «oppure» del confronto con lo SPY applicato a tutte e 8 (8);
anni positivi sulla media annua dei giorni (7); `varianti.csv` in `risultati/` come chiede il brief.
