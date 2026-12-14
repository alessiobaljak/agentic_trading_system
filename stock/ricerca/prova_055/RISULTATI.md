# Prova 55: l'ampiezza del mercato (quante azioni salgono) per decidere lo SPY (14 dicembre 2026)

## Riepilogo
**Nessuna variante è promettente secondo l'esame scritto prima.** 8 varianti provate, 0 fallite, tutte in `risultati/varianti.csv`. La migliore è la variante 1
(comprato se più della metà delle azioni è sopra la media dei 200 giorni, altrimenti fuori): Sharpe netto 0,96 contro 0,82 dello SPY, +11,5% l'anno contro +14,4%,
discesa -19% contro -34%, ma t robusto 2,91 (sotto 3), il 2022 negativo e probabilità di battere lo SPY 0,66 (sotto 0,80; supera lo SPY solo per «Sharpe più alto»,
perché sta fuori dal mercato circa un quarto dei giorni). Probabilità con sconto N=8: 0,93. Non è un giudizio di credibilità (lo dà il revisore); con 0 su 8 non c'è nulla
da mandare al revisore né da aprire sul periodo chiuso.

## La prova come è scritta (citata) e scala di tempo
Regole: `REGOLE.md` (commit d18befc dato dal brief; il log di git è bloccato dal controllo dell'area, non verificato da me). Letture: `VERIFICA.md` (scritto prima di ogni rendimento).
«L'ampiezza di un giorno t si calcola solo sulle azioni dell'universo di quel mese con almeno 252 giorni di storia»; «ordine all'asta di chiusura di t+1 (un giorno di
ritardo); posizione p tenuta dalla chiusura di t+1 a quella di t+2, ricalcolata ogni giorno. Costi: 0,01% per lato sulla variazione di p, più tassa SEC sulle vendite,
prestito 0 (SPY); mai leva sopra 1». Esame: Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto N=8, ogni anno solare positivo, batte lo SPY con probabilità
almeno 0,80 oppure guadagno per unità di rischio sopra lo SPY.
Scala di tempo: giorni di borsa (252 l'anno), 1.949 giorni dal 04/04/2017 al 31/12/2024 (le misure esistono dal 30/12/2016; la variante 5 chiede 63 giorni in più). Nessun seme.

## Implementazione (file, commit)
`stock/ricerca/prova_055/`: `prova.py`, `test_prova055_ampiezza.py` (5 test passati: azioni con meno di 252 barre escluse, universo del mese e non di oggi, ritardo di un giorno,
nessuno sguardo avanti, durata e rinnovo della tenuta), `VERIFICA.md`, `risultati/` (`varianti.csv`, `varianti.json`, `ampiezza.csv`, `rendimenti_giornalieri.csv`,
`posizioni_per_giorno.csv`). Codice non committato (come da brief); il registro riporta il commit corrente e `d18befc` per le regole. Lancio: `python3 -m stock.ricerca.prova_055.prova`.
Dati: solo `giornalieri_universo(500)`, `universo_mensile(500)` e `SPY.csv` dai caricatori ufficiali, fino al 31/12/2024.
Controllo sul dato (nessun rendimento): quota sopra la media dei 200 giorni il 31/12/2018 = 0,243 e il 31/03/2020 = 0,152 (B50 0,155 e 0,070): sono i due fondi del mercato, il dato ha senso.

## Varianti provate (numero totale, elenco, percorso del registro)
8 (tutte e sole quelle scritte), 0 fallite, nessuna nuova. Registro: `stock/ricerca/prova_055/risultati/varianti.csv` (8 righe + intestazione).
1 B200>0,5 o fuori; 2 B200>0,5 o corto; 3 B50>0,5 o fuori; 4 NHL>0 o fuori; 5 ampiezza stretta; 6 spinta di Zweig; 7 capitolazione; 8 posizione a rango.

## Risultati (2017-04-04 → 2024-12-31, netto; SPY: Sharpe 0,82, +14,4% annuo composto, discesa -34%)
| var | Sharpe | annuo comp. | discesa | t robusto | p sconto N=8 | p batte SPY | Sharpe > SPY | anni non positivi | beta | cambi | giorni in posizione | costo/anno |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 0,96 | 11,5% | -19% | 2,91 | 0,93 | 0,66 | sì | 2022 | 0,43 | 48 | 1.571 | 0,07% |
| 2 | 0,43 | 6,6% | -35% | 1,38 | 0,48 | 0,11 | no | 2022, 2023 | -0,14 | 48 | 1.948 | 0,15% |
| 3 | 0,63 | 6,6% | -22% | 1,76 | 0,69 | 0,30 | no | 2018, 2022 | 0,37 | 141 | 1.373 | 0,20% |
| 4 | 0,87 | 10,8% | -27% | 2,48 | 0,88 | 0,56 | sì | 2018, 2022 | 0,47 | 217 | 1.581 | 0,31% |
| 5 | 0,74 | 12,7% | -34% | 2,30 | 0,81 | 0,41 | no | 2018, 2022 | 0,97 | 72 | 1.762 | 0,10% |
| 6 | 0,60 | 5,6% | -24% | 1,74 | 0,67 | 0,27 | no | 2022 | 0,28 | 16 | 673 | 0,02% |
| 7 | 0,03 | -0,3% | -32% | 0,08 | 0,11 | 0,01 | no | 2020 | 0,32 | 12 | 68 | 0,02% |
| 8 | 0,28 | 3,1% | -28% | 0,97 | 0,28 | 0,03 | no | 2018, 2022, 2023 | -0,11 | 1.334 | 1.948 | 0,17% |

Nessuna variante passa l'esame scritto prima: 0 su 8. Le sole due che stanno sopra lo SPY per Sharpe (1 e 4) hanno la probabilità di batterlo a 0,66 e 0,56, sotto 0,80; con la regola
dell'11 dicembre (probabilità sempre almeno 0,80) l'esito sarebbe lo stesso. Sharpe di confronto dello sconto N=8: 0,45.
Eventi (varianti 6 e 7): variante 6 = 8 eventi indipendenti (21 giorni di segnale in tutto), variante 7 = 5 eventi (38 giorni con B50<0,10): **sotto 10, non giudicabili** secondo le regole;
il risultato è comunque scarso (Sharpe 0,60 e 0,03).
Accanto (non giudicato), composto 2018 / 2020 / 2022 (SPY -4,6 / +18,3 / -18,2%): V1 +1,3 / +17,6 / -17,1; V2 +6,3 / +7,5 / -20,3; V3 -1,5 / +18,9 / -14,1; V4 -2,2 / +30,7 / -25,3;
V5 -4,6 / +18,3 / -18,2; V6 +1,8 / +6,3 / -15,5; V7 +7,5 / -12,2 / +0,1; V8 -2,2 / -3,1 / -18,5. Il 2022 non è protetto da nessuna variante (tranne la 7, quasi mai in mercato):
la quota di azioni sopra la media dei 200 giorni è rimasta sopra 0,5 troppo a lungo. Il corto (V2) peggiora, come nella prova 53.
Correlazione giornaliera con le prove 36 (massimo fra le serie) / 49 (var. 1) / 53 (var. 3): V1 0,77 / 0,10 / 0,45; V4 0,75 / 0,20 / 0,49; V2 0,21 / 0,29 / -0,17 (le alte vengono dall'esposizione allo SPY).
Sharpe lordo (senza costi): V1 0,96, V4 0,89: i costi pesano poco. Tutto per variante: `risultati/varianti.json`.

## Variante migliore e sua sensibilità alle varianti vicine
Migliore per Sharpe: V1 (0,96), poi V4 (0,87), V5 (0,74). Vicine: V1 → V3 (media 50 invece di 200) 0,63; V1 → V4 (nuovi massimi meno nuovi minimi) 0,87; V1 → V2 (con corto) 0,43; V1 → V8 (continua)
0,28. Il risultato non è stabile: cambiare la misura di ampiezza o la forma (continua, corto) lo abbassa molto; la V1 usa l'unica soglia assoluta di 0,5 sulla media dei 200 giorni, che le regole dichiarano
fragile per l'universo. Il t robusto della V1 (2,91) è sotto 3 e il 2022 resta negativo.

## Effetto sopravvivenza (misura richiesta)
* **Azioni che mancano nei primi anni.** Il dato di Alpaca comincia il 04/01/2016: nel 2016 il 91% delle azioni dell'universo del mese ha meno di 252 barre e l'ampiezza non esiste prima del
  30/12/2016. Dal 2017 mancano meno del 5% l'anno per storia corta: 1,7% nel 2017, 2,1% nel 2018, 2,6% nel 2019, 2,4% nel 2020, 4,8% nel 2021, 1,6% nel 2022, 0,4% nel 2023, 0,9% nel 2024.
  Azioni dell'universo senza nessuna barra nel mese: al più 0,3%. Azioni contate in media ogni giorno: 491 (2017), 489 (2018), 485 (2019), 486 (2020), 475 (2021), 492 (2022), 498 (2023), 495 (2024) su circa 500.
* **Azioni uscite dal listino.** Fra le azioni dell'universo di ogni mese, quelle che poi smettono di essere negoziate prima di dicembre 2024: 8,9% nel 2016, 9,5% nel 2017, 8,8% nel 2018, 7,3% nel 2019,
  4,8% nel 2020, 3,0% nel 2021, 0,9% nel 2022, 0% dal 2023: il dato contiene anche società uscite (l'elenco di Alpaca ha anche i titoli non più attivi).
* **Segno di mancanze vere.** Simboli con barre mensili nell'elenco: 4.252 nel 2016, 4.573 (2017), 4.947 (2018), 5.196 (2019), 5.545 (2020), 6.088 (2021), 5.877 (2022), 5.871 (2023), 6.343 (2024): la crescita
  (+49% in otto anni) è in parte reale (quotazioni nuove), in parte probabile assenza di società morte presto (non verificabile qui). Direzione dell'errore: nei primi anni mancano società fallite o uscite,
  che avrebbero abbassato la quota sopra la media; l'ampiezza 2017-2019 è quindi un po' più alta del vero. Non posso quantificarla: non c'è un elenco di controllo e il sito della Sec non va usato (brief).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato. Il dato comincia il 04/01/2016: il periodo giudicato è 04/04/2017 → 31/12/2024, non «2016-2024» (lettura 1 di VERIFICA.md).
* Il 2017 è un anno parziale (da aprile) nel conto «ogni anno positivo».
* Le soglie assolute (0,5) risentono dell'effetto sopravvivenza: dichiarato nelle regole.

## Varianti non previste che proporrei (non eseguite)
Nessuna con un perché forte: la V1 ha t 2,91 e un solo anno negativo, ma le varianti vicine (V3, V8) la ridimensionano e il 2022 non si copre in nessuna forma. Una soglia diversa da 0,5 sarebbe una ricerca
sui parametri sullo stesso periodo: non la propongo.

## Domande aperte
* L'inizio effettivo (aprile 2017) invece di «2016-2024»: lettura obbligata dal dato (252 barre); la sessione principale conferma che il 2017 parziale conta come anno?
* Il confronto con lo SPY («probabilità ≥ 0,80 oppure Sharpe sopra») e la regola dell'11 dicembre (sempre 0,80) qui danno lo stesso esito; da chiarire quale vale per le varianti fuori mercato.
* Un elenco delle società uscite prima del 2016 (non disponibile gratis senza il sito della Sec) permetterebbe di misurare davvero l'effetto sopravvivenza.

## Letture della regola che ho dovuto scegliere
Periodo dal 04/04/2017 (inizio comune: 252 barre + 63 giorni) (1); storia di 252 barre dell'azione stessa per tutte le quote (2); universo del mese di t (3); definizioni strette e S su Adj Close (4); variante 5 con B200(t-63) = 63 giorni
di borsa prima (5); variante 6: segnale se A10>0,615 e minimo di A10 sugli 11 giorni <0,40, tenuta di 63 giorni da t compreso, eventi separati da 63 giorni (6); variante 7: tenuta di 5 giorni da t compreso, eventi separati da 21 giorni (7);
costo sulla differenza fra peso nuovo e peso derivato, tassa SEC 0,00206% come la prova 53 (8); V dello sconto dalle 8 varianti senza |t|>3 (9); «oppure» del confronto con lo SPY applicato come alla prova 53 (10).
