# Risultati della prova 240: tutte le combinazioni fra tutte le strategie provate

## Riepilogo
* **Non promettente.** La correzione per tutte le prove fatte dà una probabilità che il vantaggio sulla F5 sia caso di **0,512** (serve sotto 0,05).
* Strategie in biblioteca: **296** (295 delle serie nuove con almeno 150 settimane, meno le 2 bocciate dal revisore, più F5 con il funding corretto). Combinazioni calcolate: **4.409.661** (130.140 coppie con 3 quote, 4.285.520 terne, 1 combinazione grande).
* Le migliori coppie e terne hanno Sharpe 4,2-4,5 contro 2,03 della F5, ma sono fatte di strategie con rendimento minuscolo (composto 12-45% in quattro anni contro 911% della F5): lo Sharpe alto viene dalla volatilità quasi nulla, non da un guadagno. Le quattro più frequenti: funding coperto su Bitcoin ed Ether (211 A, 161 A, 159), riunioni della Fed (96 G22, 46 operazioni in tutto), strategie piatte a zero nello sviluppo (75 G16, 78 G19, 81 P9C).
* La combinazione grande (10 strategie, F5 + 9): Sharpe 4,03, discesa -3,1%, ma composto 219% contro 911% della F5 e solo F5 gira nel paper.
* Il calcolo è corso in 1.579 secondi (la maggior parte nell'esame in vigore, 21 chiamate); i 500 giri costano 0,2 secondi l'uno.

## La prova come è scritta (citata, non riformulata) e scala di tempo
Regole: `research/programma7/DUECENTOQUARANTESIMA.md` (commit 89b8a2c). Citazioni: «Tutte le serie settimanali di `research.programma6.asticella.serie_nuove()` con almeno 150 settimane fra il 4 gennaio 2021 e il 31 dicembre 2024, **tranne** quelle di `asticella.BOCCIATE_DAL_REVISORE`»; «Coppie: tutte, con le quote 50/50, 70/30 e 30/70»; «Terne: tutte, a quote uguali»; «La combinazione grande: partendo da F5, si aggiunge ogni volta la strategia che alza di più lo Sharpe della media a quote uguali; ci si ferma quando nessuna lo alza di almeno 0,02, o a 10 strategie»; «500 giri, seme 240 ... La migliore passa solo se la probabilità che il suo vantaggio su F5 venga dal caso è sotto 0,05». Scala di tempo: settimanale (lunedì-domenica), 208 settimane dal 4 gennaio 2021 al 23 dicembre 2024 (ultima settimana finita entro il 31 dicembre 2024). Il periodo chiuso non è stato aperto.

## Implementazione (file, commit)
`research/programma7/duecentoquarantesima.py` (funzioni di 224 e 205 importate senza cambiarle). Tutto si calcola da media e covarianza delle serie (quote fisse, ribilanciate ogni lunedì, senza spese): lo Sharpe di ogni coppia e terna è controllato con `asticella.sharpe` sulle 50 migliori di ogni tipo (differenza sotto 1e-8). Commit del codice di base al momento del calcolo: cf98ea1 (il file nuovo non è committato, come richiesto). Seme 240.

## Varianti provate (numero totale, elenco, percorso del registro)
12 righe in `research/trials/duecentoquarantesima.csv`: coppie con quota 50, 70, 30 (3), terne, grande, correzione sullo Sharpe (la ufficiale), correzione sulle medie settimanali (accanto), correzione senza le 6 serie di APT (accanto), scelta 2021-2022 per coppia, terna, grande (3).

## Risultati
Riferimenti sul 2021-2024: F5 Sharpe 2,03, discesa -26,9%, composto 911%, anni negativi 0; F5 + 20% Bitcoin Sharpe 2,19, discesa -16,6%; F5 e G11 metà e metà Sharpe 2,16, discesa -26,4%, composto 947%.

**Prime coppie** (classifica completa di 50 in `classifica_coppie.csv`): 1) 211 A + 96 G22 (30/70) Sharpe 4,48, composto 13,7%, discesa -0,14%; 2-3) la stessa coppia con 50/50 e 70/30; 4) 159 A + 211 A (30/70) 4,27, composto 41,9%; 5) 161 A + 96 G22 4,26. Miglior Sharpe per quota: 30/70 4,48; 50/50 4,40; 70/30 4,31. Nessuna delle prime 50 coppie contiene F5 (verificato sul file).
**Prime terne** (`classifica_terne.csv`): 211 A + 75 G16 + 96 G22 Sharpe 4,40 (le tre terne con 75 G16, 78 G19 o 81 P9C sono identiche: queste tre strategie valgono zero in tutto lo sviluppo); 161 A + 211 A + 96 G22 4,24, composto 27,5%; 211 A + 96 G22 + 98 G23 4,22.
Composto più alto fra le prime 50: coppie 44,5% (161 A + 211 A), terne 40,9%.
**Combinazione grande** (`combinazione_grande.csv`, passi in `combinazione_grande_passi.csv`): F5, 84 G20, 206 A, 110 SS, 123 RRB, 83 P9D, 211 A, 128 BP, 90 N3V, 161 A (si ferma a 10, il tetto; l'ultimo passo alzava ancora lo Sharpe di 0,08). Sharpe 4,03, composto 219%, discesa -3,1%, anni negativi 0, correlazione con F5 0,63.

**Correzione (White, 500 giri, blocchi medi 4 settimane, seme 240)**: Sharpe osservato più alto sulla F5: coppie +2,44, terne +2,44, grande +2,00. Probabilità che sia caso: **0,512** (ufficiale, massimo su coppie, terne e grande rifatta). Per tipo (informativo): coppie 0,446, terne 0,360, grande 0,018 (la grande, presa da sola, avrebbe passato; ma la prova conta tutte le combinazioni insieme). Senza le 6 serie di APT (290 strategie): 0,504. Con la differenza delle medie settimanali al posto dello Sharpe: 0,368.

**La scelta sul 2021-2022 guardata sul 2023-2024** (`scelta_2021_2022_su_2023_2024.csv`; F5 2023-24: Sharpe 1,73, composto 143%, discesa -26,9%; F5 e G11: Sharpe 1,52, composto 104%):
| tipo | scelta sul 2021-22 | Sharpe 21-22 | Sharpe 23-24 | composto 23-24 | discesa 23-24 |
| coppia | 211 A + 96 G22 (30/70) | 4,22 | 7,13 | 5,0% | -0,06% |
| terna | 110 SS + 69 G11 + 84 G20 | 4,41 | 1,34 | 57,2% | -20,9% |
| grande | F5 + 84 G20 + 110 SS + 189 B + 69 G11 + 181 A + 128 BP + 211 A + 218 C + 97 CC | 5,67 | 1,31 | 20,5% | -9,7% |
La coppia ha Sharpe più alto di F5 e di F5 e G11, ma rende il 5% in due anni (vs 143%). Terna e grande restano sotto sia a F5 sia a F5 e G11 sullo Sharpe.

**Regola delle compagne** (prime 10 coppie, prime 10 terne, grande; `compagne_e_fattibilita_prime10.csv`): **tutte e 21 la passano** (Sharpe oltre +0,10, discesa non peggiore, anni negativi non di più, meglio di F5 + 20% Bitcoin con discesa non peggiore). La regola guarda lo Sharpe e la discesa, non il rendimento: le prime 20 passano perché rendono poco con pochissimo rischio.
**Esame in vigore** (solo da mostrare, `risultati.json`, voce `esami`): tutte e 21 «PROMETTENTE» (probabilità 1,00, t 4,6-6,8, ogni anno positivo). Non tiene conto della scelta fra 4,4 milioni di combinazioni: per questo conta la correzione.
**Conferma 2025-2026 (debole)** solo per le combinazioni di sole prove prima della 184: sono 3 delle 21 (coppia 161 A + 96 G22, terna 161 A + 75 G16 + 96 G22, terna 161 A + 78 G19 + 96 G22): composto +0,8%, -40% e -41% contro F5 85% e F5 e G11 116%: nessuna batte F5 (le altre 18 hanno prove dalla 184: chiuse).

**Si può fare davvero?** Strategie in paper: G1 (57, anche demo), G1 neutra (88 G1N), G11 (69), F5 (24); eventi esistono nel paper ma come portafoglio a parte. Nessuna coppia o terna delle prime 10 ha una strategia in paper o in demo diversa da quelle: 211 A, 161 A, 159 sono funding coperto con spot (richiedono un conto spot e un conto a margine che il bot non ha); 96 G22 sono 46 riunioni della Fed in quattro anni (una sola operazione per riunione); 75 G16, 78 G19, 81 P9C valgono zero nello sviluppo (i dati di G16 e simili partono dal 2025); 146 AT usa un elenco di attacchi informatici (DefiLlama) e 123 RRB opzioni stimate dalla volatilità implicita di Deribit (approssimazione). La combinazione grande ha 10 strategie, 1 in paper (F5): le altre 9 (opzioni vendute stimate, vendita monete nuove, eventi) non girano nel bot. **In nessun caso la combinazione si fa oggi con le strategie già accese.** Non ho verificato strategia per strategia se i dati in avanti si aggiornano: va fatto per le sole combinazioni che passassero.

## Variante migliore e sua sensibilità alle varianti vicine
La migliore in assoluto per Sharpe è 211 A + 96 G22 (30/70), 4,48. Le quote vicine (50/50: 4,40; 70/30: 4,31) restano alte: la combinazione non dipende dalla quota. Ma la classifica è piena di quasi copie (211 A con qualunque strategia piatta o quasi: 4,2-4,4), il che dice che a spingere lo Sharpe è 211 A (funding coperto, volatilità bassissima) da sola. Nessuna è sopra la correzione.

## Anomalie e possibili errori di motore o dati
* Sei serie di APT (`149 APTUSDT_*`) hanno 208 righe ma solo 115 settimane con un valore (le altre sono mancanti, valgono 0): contate per righe entrano nella biblioteca, per valori no (sotto 150). Nessuna compare nelle classifiche; la correzione senza di loro dà 0,504.
* Tre serie (75 G16, 78 G19, 81 P9C) sono costanti a zero in tutto il 2021-2024 (dati solo dal 2025): contano come strategie, e le terne con loro sono copie di una coppia. Non hanno Sharpe, non sono errori.
* Le coppie e le terne di strategie a incasso quasi fisso (211 A, 161 A, 159) fanno lo Sharpe alto con un rendimento minuscolo: non è un errore ma una proprietà dello Sharpe; l'asticella le conosce (`INCASSO_FISSO` contiene 157, 159, 161).
* Il tempo dell'esame in vigore (21 chiamate, circa 1 minuto ciascuna) domina il calcolo.
Nessun errore di motore o dati trovato.

## Varianti non previste che proporrei (non eseguite)
* Classificare le combinazioni per rendimento composto o per Sharpe con un tetto di volatilità minima (oggi lo Sharpe premia le serie quasi ferme), per rispondere alla domanda del proprietario su cosa conviene affiancare a F5.
* Provare le coppie «F5 con X» a quote che tengano F5 al 60-80% (la combinazione da paper è questa, non le coppie senza F5).
* Una correzione solo sulla famiglia «F5 con una compagna» (poche centinaia di combinazioni invece di 4,4 milioni): è un'altra prova, con regole scritte prima.

## Domande aperte
* Statistica della correzione: le regole dicono «sulla differenza settimanale fra ogni combinazione e F5 da sola» ma non dicono se la statistica è la differenza di Sharpe, la differenza delle medie o lo Sharpe della differenza. Ho scelto la differenza di Sharpe (la stessa della classifica e della combinazione grande rifatta in ogni giro; ricentrata come in White 2000); accanto ho scritto quella sulle medie (p 0,368). Entrambe sono molto sopra 0,05, quindi il verdetto non cambia.
* Sei serie di APT con 115 settimane vere e 93 mancanti: «almeno 150 settimane» per righe le include, per valori no. Scelto per righe (la lettura letterale: le settimane mancanti valgono 0); senza di loro p 0,504.
* L'ordine dei nomi per la quota 70/30: ordine alfabetico delle stringhe; non cambia i numeri perché le due versioni 70/30 e 30/70 si calcolano entrambe.
* La biblioteca è letteralmente `serie_nuove()` (prove dalla 49 in poi, più F5 corretta): le prove 1-48 (`le_prove`, per esempio le vecchie miscele F5+M7) non ci sono. Se il proprietario intende «tutte» anche quelle, va allargata e rifatta (il calcolo costa pochi minuti).
* La scelta del 2021-2022 usa la stessa biblioteca; le strategie piatte nel 2021-2022 diluiscono e non sono mai scelte.
* Quale lettura del «periodo 2025-2026» per il confronto F5 e G11 nella conferma debole: ho usato F5 e G11 50/50 sulle stesse settimane.
