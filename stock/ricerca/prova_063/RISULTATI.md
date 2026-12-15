# Prova 63: le societa' «zombie» vendute allo scoperto, coperte, tenute un anno. Risultati (15 dicembre 2026)

## Riepilogo
**Nessuna delle 6 varianti passa l'esame. Esito: non promettente.** Tutte e sei perdono: Sharpe netto da -0.46 a -0.29, rendimento annuo composto da -24.8% a -14.5%, discesa piu' grande 88-95%, t robusto da -1.22 a -0.75. Migliore per Sharpe: variante 4 (zombie con cassa operativa negativa + SPY): Sharpe -0.29, -14.9% l'anno, t robusto -0.75, anni non positivi [2016, 2017, 2020, 2021], probabilita' di battere il paniere comprato 0.02, lo SPY 0.00.
Causa: nel 2020 e 2021 le zombie salgono molto (il paniere comprato del 2020 fa +145%: Novavax da 17 a 238 $, Pacific Biosciences, Nabors, FuelCell) e il corto perde il 57-63% nel 2020 e 13-76% nel 2021. Nel 2018 e nel 2022 le zombie scendono (paniere -9% / -22%), ma il corto coperto guadagna solo nel 2018 (+0,8%) e perde nel 2022 (-9,5% per la variante 1): la copertura con lo SPY toglie piu' di quello che il corto incassa. **Limite grande**: solo sopravvissuti (0 titoli usciti dalla borsa entrano: 649 dei 651 usciti con prezzi non hanno CIK nell'elenco della SEC di oggi, quindi niente bilanci); il corto delle zombie fallite, il suo guadagno migliore, manca. Il campione e' distorto contro la strategia: il «no» vale per le zombie sopravvissute, non dice nulla sulle fallite.

## La prova come e' scritta (citata, non riformulata) e scala di tempo
Regole: `stock/ricerca/prova_063/REGOLE.md` (commit 386da2f indicato dal brief; non verificabile da me, la storia di git e' bloccata nell'area). «Zombie = `C_a < 1` in tutti e tre gli anni, eta' almeno 10 anni, capitalizzazione fra 100 milioni di dollari e 10 miliardi, prezzo non aggiustato almeno 2 $, volume medio 60 giorni (prezzo × quantita') almeno 1 milione di dollari. Ordini **all'apertura del primo giorno di borsa dopo la decisione** (corto delle zombie), chiusura all'apertura del primo giorno di borsa dopo il 30 aprile dell'anno dopo. Pesi uguali fra le zombie, massimo 3% del capitale per titolo.» 6 varianti (1 dollari, 2 beta, 3 titoli sani, 4 cassa operativa negativa, 5 due anni, 6 soglia 1,5). Scala di tempo: una rotazione all'anno (1° maggio 2016-2024, 9 rotazioni), serie giornaliera dal 2 maggio 2016 al 31 dicembre 2024 (2.182 giorni); il 2024 e' troncato al 31 dicembre.

## Implementazione (file, commit)
`scarica.py` (EDGAR, data.sec.gov, un CIK alla volta, riprova), `prepara.py` (bilanci → rapporti), `scarica_raw.py` (prezzi non aggiustati), `controllo_dati.py`, `motore63.py`, `prova.py`, `scrivi.py`, `test_prova063_motore.py` (8 test, passano), `VERIFICA.md` (14 punti), `risultati/` (serie giornaliere, per anno, composizione, riepilogo.json, controllo_dati.md). Commit: HEAD aacc517, codice della prova non ancora committato (non richiesto). Seme 63.

## Varianti provate
6 su 6 previste, nessuna fallita, nessuna aggiunta. Registro: `stock/ricerca/prova_063/varianti.csv` (6 righe). Sconto: N = 152 (6 + 146 famiglie contate grezze, da confermare), accanto N = 6 e N = 8.

## Risultati (netto, prestito 5%; dal 2 maggio 2016 al 31 dicembre 2024)

| var | giorni | rendimento annuo composto | discesa max | Sharpe netto | Sharpe lordo | Sharpe con prestito 10% | t robusto | prob. (esame) | prob. con sconto N=152 | batte il paniere | batte lo SPY | anni non positivi |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2182 | -18.1% | -91% | -0.43 | -0.30 | -0.56 | -1.11 | 0.13 | 0.06 | 0.002 | 0.000 | 2016,2017,2019,2020,2021,2022 |
| 2 | 2182 | -14.5% | -89% | -0.32 | -0.18 | -0.45 | -0.81 | 0.21 | 0.10 | 0.006 | 0.001 | 2016,2017,2020,2021,2022 |
| 3 | 2182 | -14.5% | -88% | -0.38 | -0.21 | -0.52 | -0.96 | 0.17 | 0.08 | 0.004 | 0.001 | 2016,2017,2019,2020,2024 |
| 4 | 2182 | -14.9% | -90% | -0.29 | -0.19 | -0.38 | -0.75 | 0.23 | 0.11 | 0.019 | 0.001 | 2016,2017,2020,2021 |
| 5 | 2182 | -24.8% | -95% | -0.35 | -0.25 | -0.45 | -1.22 | 0.11 | 0.03 | 0.000 | 0.000 | 2016,2017,2020,2021,2022 |
| 6 | 2182 | -17.5% | -90% | -0.46 | -0.31 | -0.60 | -1.16 | 0.12 | 0.05 | 0.002 | 0.000 | 2016,2017,2019,2020,2021,2022 |

Confronti: paniere comprato e tenuto (stesse zombie, stessi pesi): Sharpe 0.66 (variante 1), 0.51 (variante 4); SPY tenuto Sharpe 0.86. Probabilita' con sconto alle altre N (variante migliore): N=6 0.16, N=8 (6 + prove 22 e 46 vicine) 0.16.

Rendimento netto per anno solare (somma composta dei giorni; 2016 = 2 maggio-31 dicembre), e nell'ultima riga il paniere della variante 1 e lo SPY:

| anno | v1 | v2 | v3 | v4 | v5 | v6 | paniere v1 | SPY |
|---|---|---|---|---|---|---|---|---|
| 2016 | -6.0% | -3.8% | -2.1% | -9.9% | -6.5% | -5.3% | 8.1% | 10.1% |
| 2017 | -9.2% | -5.4% | -11.3% | -4.8% | -10.1% | -10.9% | 18.1% | 21.7% |
| 2018 | 0.8% | 0.1% | 2.9% | 1.1% | 3.4% | 4.1% | -9.0% | -4.6% |
| 2019 | -5.1% | 1.8% | -12.8% | 2.9% | -1.1% | -3.3% | 33.0% | 31.2% |
| 2020 | -62.5% | -61.7% | -56.9% | -62.1% | -58.2% | -61.4% | 145.4% | 18.3% |
| 2021 | -40.8% | -34.8% | -12.8% | -29.3% | -76.1% | -42.1% | 21.5% | 28.7% |
| 2022 | -9.5% | -15.9% | -2.5% | -5.1% | -11.1% | -10.7% | -21.8% | -18.2% |
| 2023 | 6.0% | 16.5% | 6.7% | 2.6% | 8.9% | 7.0% | 18.8% | 26.2% |
| 2024 | 2.0% | 13.2% | -15.3% | 6.4% | 2.4% | 4.7% | 18.9% | 24.9% |

**2018 e 2022**, lordo di costi e netto (variante 1 e variante migliore):

* variante 1, 2018: lordo 4.9%, netto 0.8%, netto con prestito 10% -3.0%; paniere -9.0%, SPY -4.6%.
* variante 1, 2022: lordo -4.6%, netto -9.5%, netto con prestito 10% -13.9%; paniere -21.8%, SPY -18.2%.
* variante 4, 2018: lordo 2.2%, netto 1.1%, netto con prestito 10% 0.2%; paniere 0.1%, SPY -4.6%.
* variante 4, 2022: lordo -0.0%, netto -5.1%, netto con prestito 10% -9.8%; paniere -29.2%, SPY -18.2%.

Zombie per anno (2016...2024) e costi:

* variante 1: zombie [12, 14, 31, 42, 45, 82, 66, 87, 79]; costi di scambio 0.13 punti base al giorno (0.33% l'anno), prestito al 5% 1.69 punti base al giorno (4.3% l'anno); nei 79 giorni con lo SPY sotto -2% il netto medio e' 0.83% al giorno.
* variante 2: zombie [12, 14, 31, 42, 45, 82, 66, 87, 79]; costi di scambio 0.13 punti base al giorno (0.34% l'anno), prestito al 5% 1.69 punti base al giorno (4.3% l'anno); nei 79 giorni con lo SPY sotto -2% il netto medio e' -0.16% al giorno.
* variante 3: zombie [12, 14, 31, 42, 45, 82, 66, 87, 79]; costi di scambio 0.24 punti base al giorno (0.60% l'anno), prestito al 5% 1.69 punti base al giorno (4.3% l'anno); nei 79 giorni con lo SPY sotto -2% il netto medio e' 0.81% al giorno.
* variante 4: zombie [4, 5, 7, 24, 26, 47, 36, 59, 47]; costi di scambio 0.10 punti base al giorno (0.25% l'anno), prestito al 5% 1.29 punti base al giorno (3.3% l'anno); nei 79 giorni con lo SPY sotto -2% il netto medio e' 0.72% al giorno.
* variante 5: zombie [14, 28, 39, 54, 64, 115, 98, 99, 103]; costi di scambio 0.14 punti base al giorno (0.35% l'anno), prestito al 5% 1.81 punti base al giorno (4.6% l'anno); nei 79 giorni con lo SPY sotto -2% il netto medio e' -0.58% al giorno.
* variante 6: zombie [14, 17, 40, 50, 54, 96, 77, 99, 92]; costi di scambio 0.13 punti base al giorno (0.34% l'anno), prestito al 5% 1.74 punti base al giorno (4.4% l'anno); nei 79 giorni con lo SPY sotto -2% il netto medio e' 0.74% al giorno.

Altri numeri richiesti: titoli usciti dalla borsa che entrano davvero: **0** (651 usciti con prezzi, 2 con CIK, nessuno e' zombie con i filtri; 1.474 usciti senza prezzi). Zombie della variante 1 non vendibili allo scoperto oggi (dato di oggi, non escluse): 3, 3, 2, 6, 3, 11, 7, 8, 10 per anno (`controllo_dati.md`). Anni con meno di 15 zombie (variante 1): 2016 (12) e 2017 (14); variante 4: 2016, 2017 e 2018 (4, 5 e 7 zombie). Correlazione giornaliera con la prova 22 (le 16 varianti sugli accantonamenti, sugli stessi 2.182 giorni): da -0,58 a -0,27 (mediana -0,41) per la variante 1, da -0,57 a -0,29 per la 4. Con la prova 46: non calcolata (non ha una serie giornaliera salvata).

## Variante migliore e sua sensibilita' alle varianti vicine
La migliore per Sharpe e' la 4 (zombie anche con cassa operativa negativa, -0,29), ma e' un «meno peggio»: tutte stanno fra -0,46 e -0,29, tutte con t robusto negativo, e il paniere comprato delle stesse zombie ha Sharpe 0,51-0,70. Le varianti vicine (copertura per beta -0,32, con titoli sani -0,38, due anni -0,35, soglia 1,5 -0,46) non cambiano il segno: il risultato non dipende dalla definizione. Con il prestito al 10% peggiora di 0,1-0,13 punti di Sharpe.

## Anomalie e possibili errori di motore o dati
* **Sopravvivenza (grande)**: gli usciti dalla borsa non hanno CIK nell'elenco SEC di oggi (649 su 651 con prezzi): le zombie fallite non entrano. Il campione favorisce chi e' sopravvissuto e quindi sfavorisce il corto: il risultato negativo e' un limite inferiore.
* Il codice SEC e' quello di oggi: un simbolo riusato da un'altra societa' dopo il 2016 puo' agganciare i bilanci della societa' sbagliata (non misurato).
* Dati EDGAR: solo i campi `InterestExpense` e `OperatingIncomeLoss` (come scritto): le societa' che usano altre voci per gli interessi sono escluse; ~1.100 societa' con bilanci utilizzabili per anno su ~4.000. Prima del 2019 pochissime hanno 10 anni di fatti (il XBRL parte nel 2009): 12 e 14 zombie nel 2016 e 2017.
* Prima corsa dello scarico EDGAR con 4,5 richieste al secondo: 429 dopo circa 2.700 societa', ripresa a 3 al secondo senza perdere dati (nessuna richiesta a www.sec.gov).
* Nessun errore di motore trovato: il paniere del 2020 (+145%) e' reale (verificati i singoli titoli: Novavax 17 → 238 $ sui prezzi aggiustati di Alpaca).

## Varianti non previste che proporrei (non eseguite)
* Fonte alternativa per il CIK dei titoli usciti (per nome, o l'elenco dei depositi di EDGAR per anno): sarebbe un'altra scelta di dati, serve una decisione; senza, il test delle zombie fallite non si puo' fare.
* Il lato lungo delle zombie sane contro le zombie (non il corto): il paniere comprato ha Sharpe 0,5-0,7 ma e' la strategia dei «titoli deboli che rimbalzano», non una zombie.

## Domande aperte
1. N dello sconto: ho usato N = 152 (6 + 146 famiglie contate in modo grezzo da `REGISTRO.md`); la sessione principale deve confermare il numero. Non cambia l'esito (tutte le probabilita' sono sotto 0,12 anche con N = 6).
2. Si vuole una fonte per il CIK dei titoli usciti (non scritta nelle regole)? Senza, 0 usciti entrano.
3. Il commit 386da2f delle regole non e' verificabile da me (storia bloccata).
4. Letture scelte (VERIFICA.md): entrata strettamente dopo il 1° maggio e uscita dal 1° maggio compreso; prestito sul valore venduto; eta' dal primo fatto XBRL; ultimo bilancio al massimo 460 giorni prima; interessi <= 0 esclusi; una sola classe per societa'; sani senza condizione di eta'; beta = 1 se meno di 60 giorni; gamba lunga a leva senza costo; contanti a DTB3 anche nei giorni senza posizioni; prezzi aggiustati per i rendimenti e non aggiustati per capitalizzazione e prezzo minimo; volume in dollari dal file aggiustato.
