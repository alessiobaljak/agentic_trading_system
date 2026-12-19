# Risultati della prova 273: un agente che decide da solo quando uscire da ogni moneta di G1

Eseguita il 19 dicembre 2026 da strategy-researcher. Periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024), seme 273.

## Riepilogo
- Esito secondo l'esame scritto prima: **non promettente** per tutte e tre le serie in avanti (A, B1, B2).
- A: le soglie che si adattano alla moneta non hanno mai battuto «nessuna uscita» sugli anni prima: in tutti e tre gli anni la coppia scelta è «nessuna presa, nessuno stop». La serie in avanti di A è quindi uguale a G1 com'è (stesso composto, Sharpe, discesa).
- B: il modello non prevede il resto della giornata di una moneta (correlazione per rango +0,002, -0,012, +0,026 nel 2022, 2023, 2024; t sui giorni 2,0, 0,3, 1,7; i quinti non sono in ordine). Chiude in media 39 monete al giorno su 56 tenute (B1) e 32 (B2): le spese mangiano tutto.
- Controlli passati: senza uscite il motore ridà `base_G1.csv.gz` della 257 byte per byte; il controllo contro lo sguardo nel futuro regge (40 prove, differenza massima 0).

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOSETTANTATREESIMA.md` (commit 1cb8466, 19 dicembre 2026). Citazioni: «G1 al 300% nel motore orario della prova 257 [...] giorni dal 4 gennaio 2021 al 29 dicembre 2024, candele a 1 ora di ogni moneta. Una moneta chiusa resta ferma fino alle 00:00 e poi torna ai pesi di G1 con le spese di apertura; la chiusura è a mercato con lo scarto di METODO»; A: «σ = deviazione standard dei rendimenti giornalieri della moneta nei 30 giorni prima. Presa di guadagno a a × σ a favore e stop a b × σ contro dal prezzo delle 00:00, con a e b fra nessuno, 0,5, 1, 1,5, 2, 3»; B: «alberi a gradiente (HistGradientBoostingRegressor, profondità 4, 300 alberi, passo 0,05, seme 273), allenato sulle ore dei giorni degli anni prima e provato sull'anno dopo (2022, 2023, 2024)», chiude alla prima ora con previsto sotto −c, c = 0,11% (B1) o il doppio (B2). Passa se: Sharpe almeno 0,10 sopra e composto più alto, discesa non più profonda, nessun anno negativo, esame in vigore.
Scala di tempo: giornaliera con candele a 1 ora (decisione ogni ora, ore 0-22, moneta per moneta).

## Implementazione (file, commit)
- Codice: `research/programma7/duecentosettantatreesima.py` (non ancora committato; le righe del registro riportano il commit 1cb8466 delle regole, perché il codice è un file nuovo non committato).
- Motore della 257 importato senza cambiarlo (`contesto`, `periodi_G`, `lun_ok`, `SOGLIA_STOP`); le candele orarie e la contabilità delle uscite per moneta (spese di chiusura, funding, riapertura con spese di apertura il giorno dopo) sono copiate dalla 272 (`simula4`), non importate, perché la 272 gira in parallelo.
- Risultati: `research/programma7/risultati_duecentosettantatreesima/` (`giorni_avanti_A.csv.gz`, `giorni_avanti_B1.csv.gz`, `giorni_avanti_B2.csv.gz`, `giorni_avanti_senza_regola.csv.gz`, `mappa_composto_36.csv`, `mappa_discesa_36.csv`, `tabella_previsione_B.json`, `esame.json`, `controlli.json`, `risultati.json`).

## Varianti provate (numero totale, elenco, percorso del registro)
47 righe (45 di varianti, scelte e misure, più 2 di controllo) nel registro `research/trials/duecentosettantatreesima.csv` (48 righe con l'intestazione): 36 coppie di A sul 2021-2024 (`A_coppia_a<i>_b<j>`), 3 scelte (`A_scelta_2022/2023/2024`), 3 misure della previsione di B (`B_previsione_<anno>`), 3 serie in avanti (`G1_in_avanti_A`, `_B1`, `_B2`), 2 controlli (`controllo_base`, `controllo_futuro`). Le varianti vere in avanti sono tre: A, B1, B2. Nessuna variante fallita.

## Risultati
In avanti 2022-2024 (1089 giorni), contro G1 com'è nello stesso motore (composto +2,92, Sharpe 1,46, discesa oraria -45,9%, anni +50,3% / +6,9% / +144,0%, un solo stop del conto):

| Serie | Composto | Sharpe | Discesa oraria | 2022 / 2023 / 2024 | Esame in vigore | Monete chiuse al giorno | Costo medio al giorno |
|---|---|---|---|---|---|---|---|
| A | +2,92 | 1,46 | -45,9% | +50,3% / +6,9% / +144,0% | non promettente (t robusto 1,90; probabilità 0,36) | 0 | 0,027 punti |
| B1 | -0,18 | 0,18 | -83,6% | -47,7% / -44,7% / +184,6% | non promettente (t 0,23; probabilità 0,02) | 39,1 (su 55,5 tenute) | 0,236 punti |
| B2 | +0,25 | 0,43 | -79,1% | -44,9% / -32,9% / +237,4% | non promettente (t 0,63; probabilità 0,04) | 31,7 | 0,191 punti |

Punti dell'esame (p1 Sharpe e composto, p2 discesa, p3 anni, p4 esame): A 0110 (p2 vero perché uguale), B1 0000, B2 0000. Stop del conto vero in avanti: A 1, B1 7, B2 8.
Scelte di A anno per anno (a, b in unità di σ): 2022 nessuna/nessuno, 2023 nessuna/nessuno, 2024 nessuna/nessuno. Mappa sul 2021-2024 intero: la sola cella che batte «nessuna uscita» con discesa più bassa è a=3σ senza stop (composto +51,4 contro +16,1, discesa -34,4% contro -45,9%); sugli anni prima di ogni anno non era scelta (lisciato sulle vicine peggiore), e la prova non cambia regola dopo aver visto il risultato.
Previsione di B (correlazione per rango sull'anno; media dei giorni; t sui giorni; quinti, vero medio in % dal quinto con previsto più basso al più alto):
- 2022: +0,0021; +0,037; t 1,97; 0,126 / 0,080 / 0,058 / 0,007 / -0,008
- 2023: -0,0120; +0,004; t 0,26; 0,022 / 0,076 / 0,027 / -0,016 / -0,080
- 2024: +0,0259; +0,024; t 1,72; -0,140 / 0,064 / 0,008 / 0,044 / 0,291
Nel 2022 e 2023 i quinti vanno al rovescio (il quinto previsto più basso rende di più); solo nel 2024 sono in ordine. Le righe con previsto sotto -c1 sono il 48% nel 2022, 38% nel 2023, 30% nel 2024, e il vero medio di quelle righe è +0,09%, +0,04%, -0,07% (contro +0,05%, +0,006%, +0,05% di tutte): il modello non separa le monete che peggiorano.

## Variante migliore e sua sensibilità alle varianti vicine
Nessuna variante migliora G1 com'è. A coincide con G1; B1 e B2 lo peggiorano molto. B2 (soglia doppia) perde meno di B1 ma il segno è lo stesso, quindi la soglia non cambia la conclusione. Sensibilità di A: nel 2021-2024 le celle vicine alla scelta cambiano molto (da -99,8% a +51,4%), la mappa è molto irregolare (`mappa_composto_36.csv`).

## Anomalie e possibili errori di motore o dati
- Nessun errore di motore trovato; il controllo di base è byte per byte.
- Il volume orario non esiste nei caricatori ufficiali (`ore_di` e `quarta.ore` tengono solo apertura, massimo, minimo, chiusura): vedi lettura 3.
- Le candele orarie mancano per alcune monete-giorno (le righe «senza candele» si escludono dall'allenamento e non si chiudono mai); non contate nei risultati.
- B1 e B2 fanno scattare più stop del conto vero (7 e 8 contro 1) a causa delle spese cumulate; non è un errore ma va detto.

## Varianti non previste che proporrei (non eseguite)
- A con presa di guadagno a 3σ e nessuno stop (cella migliore sul 2021-2024 intero, ma non scelta dalla regola in nessun anno): da guardare solo come idea nuova con regole scritte prima, perché è stata vista sui dati.
- B con un'uscita solo se il previsto è sotto una soglia molto più bassa (per esempio il decimo percentile) e un modello di classificazione («questa moneta perde più di 3σ?») invece della regressione.
- B con il volume orario vero, se un caricatore ufficiale lo mettesse a disposizione.

## Domande aperte
1. Il volume orario non è disponibile dai caricatori ufficiali: si accetta la sostituzione scelta (lettura 3) o si vuole un caricatore ufficiale del volume a 1 ora?
2. Il codice non è committato: lo committa la sessione principale prima di mandare la prova al revisore?

## Letture delle regole che ho dovuto scegliere
1. **Sigma di A e di B**: `ottava.sigma_30` sul pannello giornaliero (la stessa che usa G1 per i pesi): deviazione standard dei 30 rendimenti giornalieri prima del giorno, almeno 20 validi.
2. **Presa e stop di A**: livelli dal prezzo di apertura delle 00:00, toccati col massimo o il minimo dell'ora (ore 0-22), a prezzo esatto del livello (come la 272); se presa e stop cadono nella stessa ora vince lo stop. Costi come la 272: presa a limite 0,02%, stop a mercato con costo di mercato più 0,05% di scarto in più.
3. **Volume (B)**: il volume orario non c'è; ho usato il volume giornaliero di ieri diviso per la media dei 30 giorni prima di ieri (stesso valore per tutte le ore del giorno), dal pannello (`quote_volume`). Va ricordato come sostituzione.
4. **Funding (B)**: il pannello ha il funding sommato per giorno, non per regolamento: «ultimo regolamento» = funding di ieri diviso 3, con il segno nel verso della posizione (positivo = paga); «ore al prossimo» = 8 meno il resto di (h+1) diviso 8 (regolamenti alle 00, 08, 16).
5. **Massimo e minimo fino a h**: massimo e minimo toccati (alti e bassi orari, nel verso della posizione) fino alla chiusura dell'ora h compresa; «distanza dal massimo» = massimo meno guadagno alla chiusura.
6. **Volatilità di oggi fino a h**: radice della somma dei quadrati dei rendimenti logaritmici orari delle chiusure da 00:00 a h, divisa per σ. Rendimenti dell'ultima ora e di 3 ore: se prima delle 00:00 si usa il prezzo di apertura delle 00:00.
7. **Guadagno del conto dalle 00:00**: calcolato sui pesi di G1 senza uscite e senza spese (cioè sul conto «com'è»), anche quando alcune monete sono già state chiuse dall'agente.
8. **Bitcoin**: chiusure orarie di BTCUSDT divise per l'apertura delle 00:00, con riempimento in avanti delle ore mancanti.
9. **Obiettivo di B**: dalla chiusura dell'ora h alla chiusura dell'ora 23 (= 00:00), nel verso della posizione, senza funding.
10. **c**: fisso a 0,11% (B1) e 0,22% (B2) del valore della moneta, uguale per ogni moneta (non per moneta).
11. **Allenamento**: tutte le monete-giorno degli anni prima, anche i giorni in cui il conto di G1 era fuori per lo stop; escluse le monete-giorno senza candele orarie (e mai chiuse in avanti). 2021 non ha uscite perché il primo anno provato è il 2022.
12. **Uscita di B**: alla chiusura dell'ora h al prezzo di chiusura, a mercato con costo di mercato, senza scarto extra di stop.
13. **Quinti, correlazione e t**: correlazione per rango su tutte le righe dell'anno; «t sui giorni» = media delle correlazioni giornaliere (per rango, su tutte le righe del giorno) diviso errore standard sui giorni; quinti sulla previsione di tutto l'anno.
14. **Scelta di A**: come la 272 (composto sui giorni prima lisciato sulle 8 celle vicine in una griglia 6×6; vale solo se la discesa non è più profonda di «nessuna uscita»; a parità la coppia più larga).
15. **Esame**: `ast.esame` con le quattro varianti A-D della 257 più le tre serie della 273; il confronto «con e senza regola» usa lo stesso motore.
16. **Controllo contro lo sguardo nel futuro**: 40 prove casuali: (1) ore dopo h di candele, massimi, minimi e Bitcoin alterate a caso, le informazioni delle ore ≤ h devono restare identiche; (2) sigma, volume di ieri e funding di ieri ricalcolati con il pannello alterato dal giorno stesso in poi, devono restare identici.
