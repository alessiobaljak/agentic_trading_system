# Risultati della prova 275: la tendenza di ogni moneta per confermare gli acquisti e le vendite di G1

Eseguita il 19 dicembre 2026 (modalità calcolo), solo periodo di sviluppo (4 gennaio 2021 - 29 dicembre 2024, 1.456 giorni). Il verdetto di credibilità non è mio.

## Riepilogo
* La variante scelta sul 2021 è **T1_s** (media dei 20 giorni, modo «sempre»): 2021 a +497,7% contro +336,1% di G1. In parità entro 0,1 punti: nessun'altra.
* Esito secondo l'esame scritto prima: **non promettente**. Dei 5 punti passano 1, 2, 4 e 5; **non passa il punto 3** (la somma delle perdite dei giorni in perdita del 2022-2024 è -809 punti contro -647 di G1: più grande, non più piccola).
* Il controllo della base è riuscito: G1 senza filtro ridà `base_G1.csv.gz` della 257 con differenza finale 0,00 (massima giornaliera 2e-16), finale ×17,096, un solo stop (2024-01-16, ora 3).
* 12 varianti provate e registrate, nessuna in errore. Il periodo chiuso non è stato aperto.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOSETTANTACINQUESIMA.md` (con «Chiuso prima del calcolo», 14 proposte accettate) e `verifica_duecentosettantacinquesima.md`, commit 7a0b59c; criteri di scelta e di prova della 274. In breve: G1 al 300% con stop del conto vero, motore orario della 257 senza regole di uscita; 4 tendenze (T1 media 20 giorni, T2 sette giorni, T3 media 50 giorni, T4 candela di ieri) per 3 modi (e solo le entrate, s sempre, m a metà) = 12 varianti; lato con meno di 5 monete: il filtro non si applica. Scelta sul solo 2021 (rendimento composto più alto, a parità entro 0,1 punti chi toglie meno monete); prova sul 2022-2024 contro G1 senza filtro con 5 punti. Scala di tempo: giornaliera con candele a 1 ora (decisione a mezzanotte UTC, conto seguito ora per ora).

## Implementazione (file, commit)
* `research/programma7/duecentosettantacinquesima.py`: copia dal motore della 257 di `contesto` (con in più Ud, sig, idx), `rapporti_giorno`, `periodi_G`, `simula` (con regola=None), `metriche`; parte nuova: `tendenze`, `pesi_e` (stato con il filtro, regola dei 5), `pesi_sm` (stato di G1 puro, filtro solo sui pesi del giorno), conteggi, scelta, misure, esame. `pesi_e` senza filtro ridà esattamente i pesi di G1 (controllo con `assert`). Il file della 257 non è toccato.
* Commit registrato nelle righe: HEAD al momento della corsa; il file della prova e i risultati non sono ancora committati (li committa la sessione principale).
* Corsa: 313 secondi, seme 0 (nessun caso), `regola=None, stop=True, restart="giusto"`.
* File: `risultati_duecentosettantacinquesima/` con `giorni_<tendenza>_<modo>.csv.gz` (12), `base_G1_275.csv.gz`, `scelta_2021.json`, `tabella_varianti.json`, `esame.json`, `controlli.json`.

## Varianti provate (numero totale, elenco, percorso del registro)
12: T1_e, T1_s, T1_m, T2_e, T2_s, T2_m, T3_e, T3_s, T3_m, T4_e, T4_s, T4_m. Nessuna fallita. Registro: `research/trials/duecentosettantacinquesima.csv` (15 righe: 12 varianti, `G1_senza_filtro` come riferimento, `controllo_base_G1_contro_257`).

## Risultati (per variante: operazioni o giorni, rendimento, discesa più grande, Sharpe su 365 giorni, costo medio)
Tutte su 1.456 giorni. Rendimenti composti; «perdite 22-24» = somma dei rendimenti dei giorni in perdita del 2022-2024, in punti percentuali (G1: 514 giorni in perdita); costo annuo in punti percentuali di conto.

| variante | 2021 | 2022 | 2023 | 2024 | 2021-24 | 2022-24 | Sharpe 21-24 | Sharpe 22-24 | perdite 22-24 | discesa oraria | costo annuo | stop |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| G1 senza filtro | +336.1% | +50.3% | +6.9% | +144.0% | +1609.6% | +292.0% | 1.86 | 1.46 | -647 | -45.9% | 9.6 | 1 |
| T1_e | +253.3% | +41.7% | +15.5% | +149.9% | +1345.0% | +309.0% | 1.57 | 1.33 | -759 | -43.9% | 9.6 | 1 |
| T1_s | +497.7% | +90.3% | +61.8% | +242.2% | +6196.8% | +953.5% | 2.24 | 1.91 | -809 | -36.2% | 24.2 | 1 |
| T1_m | +382.4% | +58.8% | +18.3% | +175.6% | +2398.7% | +417.9% | 2.06 | 1.67 | -652 | -42.3% | 12.8 | 1 |
| T2_e | +250.7% | +60.9% | -0.6% | +190.2% | +1528.1% | +364.3% | 1.66 | 1.49 | -712 | -46.2% | 9.8 | 1 |
| T2_s | +379.2% | +297.5% | -20.4% | +313.4% | +6164.5% | +1207.2% | 1.69 | 1.41 | -814 | -42.6% | 30.5 | 3 |
| T2_m | +385.8% | +83.6% | -0.5% | +184.0% | +2421.1% | +419.0% | 2.00 | 1.60 | -658 | -44.6% | 14.5 | 1 |
| T3_e | +306.1% | +56.0% | +2.4% | +183.3% | +1738.0% | +352.6% | 1.57 | 1.27 | -812 | -42.2% | 9.7 | 3 |
| T3_s | +480.6% | -20.0% | +98.4% | +168.4% | +2375.0% | +326.3% | 1.75 | 1.22 | -933 | -59.8% | 20.3 | 3 |
| T3_m | +393.6% | +33.5% | +13.9% | +153.6% | +1803.0% | +285.6% | 1.89 | 1.41 | -682 | -42.4% | 11.7 | 1 |
| T4_e | +259.4% | +53.3% | -3.2% | +222.8% | +1620.9% | +378.9% | 1.80 | 1.57 | -669 | -43.0% | 9.6 | 1 |
| T4_s | +185.5% | -22.8% | -46.1% | -8.5% | +8.7% | -61.9% | 0.30 | -0.48 | -946 | -88.1% | 41.6 | 7 |
| T4_m | +304.2% | +29.7% | -11.4% | +113.7% | +892.7% | +145.6% | 1.52 | 1.00 | -688 | -46.1% | 17.4 | 1 |

Monete tolte (media su tutti i 1.456 giorni, per lato; chi non c'è conta 0), monete dimezzate (solo m), giorni-lato in cui la regola dei 5 ha spento il filtro (dove il filtro avrebbe agito), e differenza settimana per settimana contro G1 (208 settimane, 2022-2024 dalle settimane che iniziano dal 3 gennaio 2022; t con le settimane efficaci):

| variante | tolte comprati | tolte venduti | dimezzate comprati | dimezzate venduti | giorni-lato spenti dalla regola dei 5 (comprati/venduti) | tolte 2021 (somma lati) | differenza settimanale 2021-24 (media, t) | 2022-24 (media, t) |
|---|---|---|---|---|---|---|---|---|
| T1_e | 5.47 | 5.64 | 0.00 | 0.00 | 1/8 | 9.17 | -0.01 punti, t -0.04 | +0.08 punti, t 0.32 |
| T1_s | 7.02 | 5.98 | 0.00 | 0.00 | 386/368 | 8.35 | +0.73 punti, t 2.55 | +0.74 punti, t 2.28 |
| T1_m | 0.00 | 0.00 | 7.02 | 5.98 | 386/368 | 4.17 | +0.19 punti, t 2.60 | +0.19 punti, t 2.53 |
| T2_e | 4.11 | 5.00 | 0.00 | 0.00 | 1/5 | 6.94 | +0.04 punti, t 0.22 | +0.14 punti, t 0.80 |
| T2_s | 6.80 | 6.10 | 0.00 | 0.00 | 375/423 | 8.49 | +0.89 punti, t 1.67 | +1.11 punti, t 1.65 |
| T2_m | 0.00 | 0.00 | 6.80 | 6.10 | 375/423 | 4.25 | +0.21 punti, t 2.10 | +0.21 punti, t 1.81 |
| T3_e | 6.80 | 6.34 | 0.00 | 0.00 | 1/16 | 10.52 | +0.18 punti, t 0.63 | +0.20 punti, t 0.68 |
| T3_s | 7.73 | 5.17 | 0.00 | 0.00 | 333/388 | 7.76 | +0.34 punti, t 0.80 | +0.24 punti, t 0.46 |
| T3_m | 0.00 | 0.00 | 7.73 | 5.17 | 333/388 | 3.88 | +0.06 punti, t 0.73 | +0.01 punti, t 0.08 |
| T4_e | 1.61 | 2.41 | 0.00 | 0.00 | 1/1 | 2.96 | +0.03 punti, t 0.21 | +0.15 punti, t 0.97 |
| T4_s | 6.75 | 6.31 | 0.00 | 0.00 | 385/435 | 9.30 | -1.28 punti, t -4.53 | -1.49 punti, t -4.96 |
| T4_m | 0.00 | 0.00 | 6.75 | 6.31 | 385/435 | 4.65 | -0.27 punti, t -3.49 | -0.31 punti, t -4.11 |

Quanto pesano le monete contro la tendenza nelle perdite di G1 (giorni con rendimento negativo di G1 senza filtro: 682 sul 2021-2024, 514 sul 2022-2024; pesi di G1 senza il 300%, solo il prezzo, in punti percentuali; i lati comprati hanno segno positivo anche nei giorni in perdita, i venduti negativo). Dipende solo dalla tendenza, non dal modo:

| tendenza e lato | periodo | somma contro la tendenza | somma di tutto il lato | rapporto |
|---|---|---|---|---|
| T1 comprati | 2021-2024 | +111.3 | +390.9 | 0.28 |
| T1 comprati | 2022-2024 | +142.4 | +299.4 | 0.48 |
| T1 venduti | 2021-2024 | -621.7 | -1062.9 | 0.58 |
| T1 venduti | 2022-2024 | -372.3 | -749.0 | 0.50 |
| T2 comprati | 2021-2024 | +128.1 | +390.9 | 0.33 |
| T2 comprati | 2022-2024 | +151.7 | +299.4 | 0.51 |
| T2 venduti | 2021-2024 | -611.5 | -1062.9 | 0.58 |
| T2 venduti | 2022-2024 | -373.9 | -749.0 | 0.50 |
| T3 comprati | 2021-2024 | +109.8 | +390.9 | 0.28 |
| T3 comprati | 2022-2024 | +141.4 | +299.4 | 0.47 |
| T3 venduti | 2021-2024 | -626.2 | -1062.9 | 0.59 |
| T3 venduti | 2022-2024 | -366.9 | -749.0 | 0.49 |
| T4 comprati | 2021-2024 | +317.0 | +390.9 | 0.81 |
| T4 comprati | 2022-2024 | +220.2 | +299.4 | 0.74 |
| T4 venduti | 2021-2024 | -430.6 | -1062.9 | 0.41 |
| T4 venduti | 2022-2024 | -296.5 | -749.0 | 0.40 |

Lettura semplice: nelle perdite di G1 sul 2022-2024 le monete vendute contro la tendenza (T1, T2, T3) pesano circa metà della perdita del lato venduto (0,49-0,50); con T4 (candela di ieri) pesano 0,40 sul venduto ma 0,74 sul comprato.

### I 5 punti per la variante scelta (T1_s), uno per uno
1. **Passa.** Rendimento composto 2022-2024 +953,5% contro +292,0% di G1; più alto in tutti e 3 gli anni (2022 +90,3% contro +50,3%; 2023 +61,8% contro +6,9%; 2024 +242,2% contro +144,0%).
2. **Passa.** Sharpe dei giorni 2022-2024: 1,91 contro 1,46.
3. **NON passa.** Somma delle perdite dei giorni in perdita 2022-2024: -809 punti contro -647 di G1 (più grande); i giorni in perdita sono 505 contro 514 di G1, ma ognuno perde di più.
4. **Passa.** Discesa più grande con chiusure orarie 2021-2024: -36,2% contro -45,9% di G1 (più bassa, non più profonda).
5. **Passa.** Esame in vigore sul 2021-2024 con le 12 varianti nel conto: PROMETTENTE, probabilità 0,860, t robusto 3,83, 169 settimane efficaci, ogni anno solare positivo (+497,7%, +90,3%, +61,8%, +242,2%). Il numero N delle famiglie non è tornato nell'uscita di `esame` (la funzione non lo restituisce nelle chiavi lette: `in_vigore`, `non_ufficiali`, `candidate`).

Esito: **non promettente** (serve passare tutti e 5).

Numeri di T1_s contro G1 sul 2021-2024: rendimento +6.196,8% contro +1.609,6%; Sharpe 2,24 contro 1,86; discesa oraria -36,2% contro -45,9%; costo annuo 24,2 contro 9,6 punti (il costo più che raddoppia: il filtro fa girare molto di più le posizioni); 1 stop (come G1); monete tolte in media 7,02 comprate e 5,98 vendute al giorno; regola dei 5 attiva in 386 giorni sul lato comprato e 368 sul venduto.

## Variante migliore e sua sensibilità alle varianti vicine
La scelta sul 2021 (T1_s) è anche la migliore sul 2022-2024 fra le «s» della stessa tendenza, ma non la più alta in assoluto (T2_s fa +1.207%, con 2023 a -20,4%). Sul 2022-2024 contro G1 (+292,0%) vincono 9 varianti su 12 (T1_e, T1_s, T1_m, T2_e, T2_s, T2_m, T3_e, T3_s, T4_e); perdono T3_m (+285,6%), T4_m (+145,6%) e T4_s (-61,9%). Vicini di T1_s: stessa tendenza, altro modo: T1_m +417,9% e T1_e +309,0% (contro +953,5%): il guadagno cambia di molto da un modo all'altro. Stesso modo «s», altra tendenza: T2_s +1.207% ma 2023 a -20,4%; T3_s +326,3% con 2022 a -20,0% e discesa -59,8%; T4_s distrugge il conto (+8,7% sul 2021-2024, discesa -88,1%). Il risultato dipende molto dalla tendenza e dal modo scelti. Per nessuna delle 12 la somma delle perdite del 2022-2024 è più piccola di quella di G1 (-647; la migliore è T1_m con -652): il punto 3 fallisce per tutte. Differenze settimanali contro G1 con t sopra 2: T1_s (2,55 sul 2021-2024, 2,28 sul 2022-2024), T1_m (2,60 e 2,53), T2_m (2,10 sul 2021-2024, 1,81 sul 2022-2024); T4_s e T4_m sono peggiori di G1 in modo significativo (t -4,5 e -3,5).

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o di dati. Il controllo della base è esatto (differenza massima 2e-16). Il controllo dei dati del periodo (`buchi_archivio`) è terminato senza errori; ha riscritto solo l'ora di aggiornamento in `research/programma6/buchi_archivio.json`, che ho rimesso com'era.
* Nel modo s la regola dei 5 spegne il filtro in 333-435 giorni-lato su 1.456 (circa un quarto dei giorni): in molti giorni di mercato in discesa quasi tutte le monete comprate hanno la tendenza giù. Il filtro dunque è spento proprio nei giorni in cui servirebbe di più sul lato comprato.
* Il costo annuo sale molto nei modi s (20-42 punti contro 9,6): le monete tolte e rimesse pagano le spese ogni giorno.
* T2_s ha 3 stop e un 2022 a +297,5%; T3_e e T3_s hanno 3 stop; T4_s ne ha 7.
* Il numero N delle famiglie dell'esame non è tornato nell'uscita.

## Varianti non previste che proporrei (non eseguite)
* Un modo «s» che sposta il peso tolto sul lato opposto invece di ridistribuirlo (il costo sale perché il filtro cambia l'insieme ogni giorno).
* Una banda di isteresi sulla tendenza (entra con la tendenza su, esce solo con il segno opposto per 2 giorni) per abbassare il costo del modo s.

## Domande aperte
* Il punto 3 («la somma delle perdite dei giorni in perdita è più piccola») è fallito per tutte le 12 varianti anche quando il rendimento e lo Sharpe migliorano molto: dato che la somma delle perdite cresce quando il conto cresce con più rischio/ricambio, è il criterio giusto per un conto che compone al 300%? Le regole non cambiano: l'esito resta non promettente.

## Letture delle regole che ho dovuto scegliere
1. Il punto 3 con somme negative: «più piccola» = meno negativa (valore della somma più vicino a zero), come nella 274.
2. «Spento dalla regola dei 5» (conteggio): giorno-lato in cui c'erano monete contro la tendenza (modi s e m) o il filtro avrebbe cambiato le entrate (modo e) e il lato è tornato com'è in G1. In m e s si conta quando le monete d'accordo sono meno di 5.
3. «Tolte» nel modo m: monete con peso 0 nella variante e peso ≠ 0 in G1 (di fatto 0); le dimezzate a parte. Nel modo e: monete in G1 il giorno stesso e fuori dallo stato della variante.
4. Le settimane del 2022-2024 per la differenza contro G1: quelle che iniziano da lunedì 3 gennaio 2022 in poi.
5. «Anno» del punto 5: anni solari della serie giornaliera della variante scelta (2021 dal 4 gennaio, 2024 fino al 29 dicembre).
6. Il controllo degli stop «negli stessi giorni»: `base_G1.csv.gz` non dichiara gli stop; ho confrontato l'intera serie del capitale giorno per giorno (differenza massima 2e-16) e ho scritto lo stop trovato (giorno 19738, ora 3).
7. Per la scelta sul 2021 tutte e 12 le corse si fanno sull'intera corsa continua 2021-2024 (lo stato dello stop passa da un anno all'altro, punto 9 della verifica); il programma scrive e stampa la scelta (`scelta_2021.json`) calcolata solo dai giorni del 2021 prima di calcolare le misure del 2022-2024, ma le serie del 2022-2024 esistono già in memoria in quel momento.
