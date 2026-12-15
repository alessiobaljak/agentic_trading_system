# Prova 223: F5 neutra al mercato al 300%, con lo stop del conto vero

Regole di strategy-improver del 15 dicembre 2026 (voce 3 di `MIGLIORARE_F5.md`), scritte prima di ogni calcolo nuovo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_f5n_trecento_2026-12-15.md`).

Regole scritte il 15 dicembre 2026 da strategy-improver (voce 3 di `programma7/MIGLIORARE_F5.md`), **prima di ogni calcolo nuovo**.
Da committare e numerare dalla sessione principale. Una variante accanto a F5 al 300%, mai al suo posto (8 novembre).

## Perché
F5 al 300% non passa le regole scritte: 3 stop in 5,75 anni contro un massimo di 2, discesa a fine settimana −40,5% (prova 174). Misura
del 15 dicembre sul solo sviluppo (`research/miglioramenti/misure_f5/voce3_settimane_stop.py`, chiusure settimanali, approssimata): la neutra
×1,5 ha discesa −27,1% contro −38,5%, composto 2.770% contro 3.008%, e non scatta i due stop dello sviluppo (8 feb 2021, 8 gen 2024). Poggia su
due episodi: per questo la prova li guarda anche uno per uno.

## Avvertenza detta apertamente
La prova 86 (F5N, a 200%) **ha già visto il 2025-2026**: la sua idea e i suoi numeri sono stati scritti e calcolati con dati fino al 2026, e la
misura del 15 dicembre ha usato la sua serie. Il periodo chiuso dal 2025 (`research/VAULT.md`) non è quindi vergine per l'idea della neutralità al beta.
L'idea della 86 è nata guardando le settimane peggiori di F5 (riserva già scritta nella 86). Perciò la prova **giudica solo sul periodo di sviluppo
fino al 31 dicembre 2024**; il periodo chiuso si apre solo se passa esame e revisione, con lo stesso codice, e il suo esito sarà letto sapendo questo.

## Cosa si calcola (variante unica, nessun'altra dopo i risultati)
* **N3** = pesi di F5N come nella prova 86 (`programma7/VENTIQUATTRESIMA.md`): beta di ogni moneta sui **90 giorni** prima del lunedì (almeno 45 giorni
  con tutti e due i dati; se manca, 1); lato long × a = 2·βS/(βL+βS), short × b = 2·βL/(βL+βS), **a e b fra 0,5 e 1,5**; se βL+βS ≤ 0, a = b = 1;
  poi tutto **× 1,5** (esposizione lorda 300%, garanzia 60%). Nessun parametro nuovo.
* **Riferimento R** = F5 al 300% della prova 174 (A), sulle **stesse ore e le stesse settimane**, stesso stop.
* **Motore**: quello orario della prova 174 (`programma7/centosettantaquattresima.py`, candele a 1 ora): stop del conto vero dentro la settimana a −35% dal
  massimo con pavimento al 65% del capitale della fase, chiusura a mercato con la commissione e lo scarto per moneta, liquidazione all'1% e al 2,5%,
  garanzia ora per ora. **Spese riscalate davvero**: ordini a limite calcolati sui pesi di N3 (non 1,5 × le spese della 86). Esecuzione a limite come il bot.
* **Ripartenza dopo lo stop**: la regola del proprietario del 12 dicembre (fuori fino alla mezzanotte del primo lunedì con data dopo il giorno dello stop,
  poi pesi di quel lunedì pagando l'apertura dal vuoto); accanto, come sensibilità descrittiva, la regola della 174 (primo lunedì ≥ giorno dello stop + 3).
* **Parità prima di tutto**: la serie di N3 a ×1 deve riprodurre quella della 86 (differenza massima settimanale ≤ 5e-7 sul netto a mercato) e il riferimento R
  quello della 174 (+6.298% con stop); se no, si ferma e si scrive.
* **Periodo**: dal 4 gennaio 2021 al **31 dicembre 2024** (208 settimane). Niente dati dal 1° gennaio 2025.

## Condizione «promettente» (scritta ora; tutte devono valere, sul periodo di sviluppo)
1. **Meno stop di R** (R ne ha 2 nello sviluppo); N3 al massimo 1.
2. **Discesa a fine settimana più piccola** di R, e **caso peggiore dentro la settimana** (chiusure orarie) più piccolo di R.
3. **Rendimento annuo composto con lo stop almeno il 90% di R**.
4. **Ogni anno positivo** (2021, 2022, 2023, 2024, con lo stop).
5. **Nessuna liquidazione** (margine 1% e 2,5%) e nessun lunedì con peso per moneta oltre il 60% (limite attuale, 90% sul conto vero, 60% come criterio della 174).
6. **Esame in vigore** (`research/programma6/ASTICELLA.md` sezione 7, decisione del 27 novembre): probabilità che non sia fortuna ≥ **0,80** con V simmetrica e
   settimane efficaci, e t robusto ≥ 3, calcolati sulle 208 settimane. Si scrive anche il valore di R (nel sviluppo 0,47-0,48 secondo la prova 187): se N3 non
   arriva a 0,80 la condizione 6 non vale e la variante non è promettente, anche se meglio di R.
7. **Senza il maggiore episodio** (la settimana dell'8 febbraio 2021, poi quella del 18 dicembre 2023) le condizioni 1-3 restano a favore di N3 (controllo
   contro l'ipotesi «due soli episodi»).
Se una condizione non vale: **no**, e si scrive quale. Nessuna variante nuova dopo il risultato. Se tutte valgono: «promettente»; la giudica
backtest-auditor, la sessione principale lo chiama. Il periodo chiuso non si apre prima.

## Conto delle prove
Famiglia di F5 (neutra al beta, prove 86 e 88; stessa idea su un'altra esposizione): una prova, una variante. Il conto delle prove sale di una famiglia
nuova nel mazzo solo se la sessione principale la conta così; l'esame usa il mazzo di oggi con lo sconto una volta sola (decisione del 23 novembre).
Registrare ogni numero anche se fallisce, anche le parità non riuscite, in `research/trials/` (nessun troncamento).

## Dopo il calcolo
Rapporto in `research/programma7/RISULTATI_F5N_TRECENTO.md` (scritto dal ricercatore), serie in una cartella accanto. Non tocca il bot né il registro.

## Chiuso prima del calcolo delle varianti (verifica e parità di strategy-researcher, 15 dicembre; scelta della sessione principale)
* **Le parità con le tabelle vecchie** (prova 86 e 174) non reggono a 5e-7 in 17-18 settimane del 2021-2023 (differenza massima 6e-3 a
  settimana), anche per la F5 semplice: il caricatore di oggi tratta in modo diverso i simboli rilanciati (BNX dal 22 febbraio 2023, TLM dal 29
  marzo 2023; sospetto, non verificato). Si va avanti con **l'opzione (a)**: riferimento e variante si rifanno con i caricatori di oggi (la
  neutra a ×1 confrontata con la F5 di oggi, il riferimento con se stesso), e le tabelle vecchie restano come confronto con la tolleranza
  dichiarata. La parità di R si scrive come composto sulle 208 settimane dello sviluppo (28,19 la 174, 28,21 oggi: +0,1%).
* Confermati: la lettura della condizione 7 (punto 8 di `risultati_duecentoventitreesima/VERIFICA.md`) e la ripartenza del lunedì dopo
  (decisione del 12 dicembre) come regola principale per la variante e il riferimento, con quella della 174 come sensibilità.
* Da guardare a parte (backlog): perché il caricatore di oggi e le tabelle della 86 si separano dopo il rilancio di BNX.

## Il periodo chiuso (2025-2026): regole scritte prima dell'apertura (15 dicembre 2026, sessione principale)
Il proprietario, 15 dicembre: «Fai controllare F5 al revisore e provala su 2025 e 2026» (eccezione a `research/VAULT.md` regola 4: l'esame dà
0,67; la revisione, `audits/reports/2026-12-15-PROVA_223_F5N_TRECENTO.md`, dà PASS tecnico dei numeri e conferma il «no» delle condizioni).
Il periodo chiuso **non è cieco per l'idea**: la prova 86 ha già visto F5 neutra al 200% sul 2025-2026. Le risposte alle domande della
revisione:
1. **Partenza**: il conto di N3 e quello di R ripartono da capo il **6 gennaio 2025** con capitale 1 e lo stop a −35% dal massimo (come il conto
   vero che parte a gennaio), non continuano lo stato del 29 dicembre 2024.
2. **Fino a quale settimana**: l'ultima settimana finita con candele orarie e funding vero per tutte le monete in portafoglio.
3. **Cosa si giudica**: la regola 3 di `VAULT.md` per N3 (rendimento netto positivo e Sharpe almeno la metà dello sviluppo, 2,25 → 1,12);
   **in più si riporta N3 contro R sulle stesse settimane** (rendimento, discesa a fine settimana e sulle chiusure orarie, stop): è la domanda
   del conto vero, e la decisione resta del proprietario.
4. Il controllo dello stop al minuto è un controllo della revisione, non del giudizio.
5. La condizione 5 resta letta con il 60% scritto: per le regole la prova resta «no»; il proprietario decide sapendolo.
6. **Il programma**: uno script piccolo e nuovo (`duecentoventitreesima_chiuso.py`) che costruisce il contesto come `prepara()` con
   `vault.pannello_aperto(223)` e `vault.ore_aperte(223, ...)`, parte dal 6 gennaio 2025 e chiama **senza cambiarle** le funzioni della 223,
   della 174 e della 86; scrive solo file `vault_*`; costi come nello sviluppo (limite al tocco) e, accanto, tutto a mercato. Si committa e lo
   rivede backtest-auditor **prima** di eseguirlo; l'apertura si segna con `vault.segna_apertura(223, ...)` solo allora.

**Correzioni prima dell'apertura (revisione del programma, 15 dicembre; scelte della sessione principale):**
* **La fine si decide solo con le date**: dal lunedì 6 gennaio 2025 all'ultima settimana (da lunedì a domenica) finita entro **domenica 29
  novembre 2026**. Dentro il periodo, monete senza candele, tolte dal listino o rilanciate e funding stimato si trattano **come nello
  sviluppo** (le stesse funzioni), e se ne scrivono le quote accanto (settimane e peso toccati). Il punto 2 di sopra è sostituito da questo.
* **Per passare la regola 3 di `VAULT.md`**: rendimento netto positivo, Sharpe almeno **1,126** (metà di 2,2522) e discesa a fine settimana
  non oltre **−39,8%** (1,5 × −26,5%).
* La prova a secco si rifà sulle 208 settimane dello sviluppo con la stessa regola di fine (le date dello sviluppo: fino al 29 dicembre 2024).
