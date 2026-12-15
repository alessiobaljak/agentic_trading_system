# Prova 62: verifica delle regole (15 dicembre 2026, PRIMA di calcolare i rendimenti)

Letti: `REGOLE.md`, `prova_001/esame.py`, `prova_018/conto.py`, `vault.py`, `dati_comuni.py` (solo l'elenco mensile), le prove 51 (scarico FINRA) e 57 (modello del codice e dei test).
Il commit delle regole (096bedc, dato dal brief) non l'ho potuto controllare io: il log di git è bloccato dal controllo dell'area (come nella 57). Prima di questo file ho scaricato i dati
(169 file FINRA, DFF e DTB3) e guardato solo il calendario dello SPY (date), mai un rendimento, mai il segnale.

## Dati scaricati (nessun rendimento calcolato)
169 date, tutte con risposta 200: 29/12/2017 più 2 al mese da gennaio 2018 a dicembre 2024. Le date candidate sono il 15 (se sabato o domenica, il venerdì prima) e l'ultimo giorno
lavorativo del mese (lunedì-venerdì). Se la data cade in una festa il file non c'è (403) e si prova il giorno lavorativo prima: capitato 7 volte (12/1/2018, 29/3/2018, 12/2/2021, 28/5/2021,
14/4/2022, 12/1/2024, 28/3/2024: tutte feste o Venerdì Santo). Nessuna data manca. Il campo `settlementDate` dentro ogni file coincide con la data del file. Ogni file ha 447-472 dei 500 simboli
dell'elenco. File con virgolette dentro i nomi: letti senza virgolette (`quoting=3`), si usano solo tre colonne.
Tassi FRED: DFF (giornaliero, 2.922 righe, nessun vuoto), DTB3 (2.086 righe, 86 vuoti nei giorni festivi: si riporta avanti l'ultimo valore noto).

## Le letture che ho scelto
1. **Elenco dei titoli.** Le regole dicono «un solo elenco, quello di fine 2018» ma il file `giornalieri_universo_500.csv.gz` contiene 1.472 simboli, entrati almeno una volta nell'universo
   2016-2024 (usarli tutti sarebbe uno sguardo nel futuro). Uso i **500 titoli dell'universo del mese di gennaio 2019** (`universo_mensile(500)`, scelti con i dati di dicembre 2018 e noti a fine 2018),
   tenuti fissi per tutti gli anni (difetto della sopravvivenza dichiarato).
2. **S_k.** Somma su tutti i simboli dell'elenco presenti nel file della data `k` (anche con volume medio zero) della posizione corta, diviso la somma dei volumi medi giornalieri. `x_k = ln S_k`.
3. **Media dei 24 prima.** `z_k = x_k − media(x delle 24 date di liquidazione prima di k)`, richiesti tutti e 24. Il file più vecchio è del 29/12/2017: il primo `z` possibile è quello del
   31/12/2018 (23 date del 2018 prima di lui + il 29/12/2017). Il 15/12/2018 (14/12) non ha 24 date prima: niente quota. (Le regole dicono «12 mesi di riempimento»: coincide.)
4. **Pubblicazione.** Il file di liquidazione `d` si usa dall'ordine all'**apertura** del 9° giorno di borsa dopo `d` (cioè «il giorno successivo all'ottavo giorno di borsa dopo»), contando i giorni
   di `dati/SPY.csv`. Esempio: `d` = 31/12/2018, primo ordine il 14/1/2019. Il file del 31/12/2024 non si usa mai (sarebbe pubblico a gennaio 2025: periodo chiuso); l'ultima quota è del 13/12/2024 dal 27/12/2024.
5. **Inizio della serie.** Dal primo giorno con una quota, il **14/1/2019**: prima non c'è nessuna decisione (nessuna quota di riempimento inventata), la serie e lo SPY di confronto partono lo stesso giorno.
   Il 2019 è quindi un anno parziale (circa 11,5 mesi). Le regole dicono «gennaio 2019 - dicembre 2024»: coerente.
6. **Quota e giorno di cambio.** Il giorno `t` in cui la quota passa da `q_vecchia` a `q_nuova` (ordine all'apertura): la parte dalla chiusura di ieri all'apertura di oggi è a `q_vecchia`, la parte
   dall'apertura alla chiusura a `q_nuova`. Rendimento SPY aggiustato (`Adj Close`; apertura aggiustata = `Open × AdjClose/Close`, come le prove 54-57). Giorni senza cambio: `q × rendimento del giorno`
   (la quota è riportata a quella voluta ogni giorno, senza costo: l'unico costo scritto è sulla quota scambiata `|ΔE|` alle date di cambio).
7. **Interessi.** Per ogni giorno di borsa, sui giorni di calendario dalla chiusura precedente (`n`), con la quota tenuta alla chiusura precedente `q_vecchia`: contanti `max(1−q,0)` a `DTB3`;
   prestito `max(q−1,0)` a `DFF + 1,0%`; tassi annui divisi per 360, tasso dell'ultimo giorno noto alla chiusura precedente. Il prestito si paga solo sopra 1 (test).
8. **Costi.** `|ΔE| × 0,0001 + max(−ΔE, 0) × 0,0000206` nel giorno del cambio (0,01% per lato sulla quota scambiata, tassa SEC sulle vendite = riduzione della quota). Costo del prestito = quello sopra, già scritto.
9. **Varianti.** Quota in funzione di `z` esattamente come scritto; `z = 0` esatto ricade in «z ≤ 0». Una sola serie per variante, nessun altro livello.
10. **Esame.** `prova_001/esame.py` sulla serie netta giornaliera (252 giorni, ritardi 20); confronto con lo SPY sugli stessi giorni (probabilità di battere ≥ 0,80, regola «oppure Sharpe più alto»
    scritta nelle regole; riporto anche `passa_esame_e_confronto` dell'esame che chiede entrambi). Lo Sharpe è sui rendimenti netti **in eccesso di nulla** (come le prove 54-59: nessun tasso privo di rischio
    sottratto: i contanti rendono DTB3 dentro la serie). Anni: ogni anno solare con media netta annua > 0 (2019 parziale).
11. **Sconto N.** Le regole scrivono «N = 4 + eventuale famiglia delle 51 e 46, da contare con `asticella`». Lettura: la 51 e la 46 sono **due famiglie vicine** (una ciascuna) → **N = 4 + 2 = 6** come
    numero principale. Accanto, senza giudicare, le alternative: N = 4 + 14 (varianti della 51) = 18 e N = 4 + 603 (tutte le righe della 46) = 621. V = dispersione degli Sharpe netti delle 4 varianti
    (`conto.v_simmetrica` sui gruppi per correlazione; se i gruppi sono meno di 2 si usano i 4 Sharpe, come nella 57). Le serie della 51 e della 46 hanno periodi diversi: non entrano in V.
12. **Famiglia nuova** («posizione corta totale»): le varianti sono tutte a leva sullo SPY e molto correlate tra loro e con lo SPY: lo scrivo nel rapporto.
13. **Accanto all'esame**: numero di cambi di quota, quota media, rendimenti 2020 e 2022 (annuo e composto) di variante e SPY, rendimento medio nei giorni con SPY sotto −2% (variante contro SPY),
    correlazione del segnale con il VIX (`p56_yahoo_VIX.csv`: `z` attivo oggi contro il VIX di chiusura del giorno prima; quota attiva contro il VIX della chiusura prima).
14. **Periodo chiuso.** Tutte le serie passano da `vault.taglia` e `controlla_serie`; nessun dato dal 2025. Nessun seme (nessun caso casuale). Record in `risultati/varianti.csv` e
    `research`-style: `registra` è della 57 riscritta qui (non esiste `research/src/prove.py` per le azioni).

Nessuna ambiguità resta aperta che cambi un rendimento; le letture 1 (elenco), 3-5 (inizio e ritardo), 6-7 (interessi) e 11 (N) sono quelle su cui un altro lettore potrebbe scegliere diversamente, e le
dichiaro anche nel rapporto.
