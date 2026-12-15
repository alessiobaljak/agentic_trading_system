# Prova 224 (CP): le compagne di F5 e di G1, con la regola del proprietario del 15 dicembre 2026

Regole della sessione principale del 15 dicembre 2026, **scritte prima di ogni calcolo della prova** (la rassegna descrittiva
`compagne_f5/RASSEGNA.md` ha guardato solo le miscele 80/20 con F5 sul 2021-2024: per questo qui la scelta si fa con criteri fissati prima e
con dei controlli contro il caso, e la conferma su un periodo diverso).

## La regola del proprietario (15 dicembre 2026)
«Una strategia che non è profittevole tutti gli anni non è da buttare se per gli anni che perde abbiamo un'altra strategia che vince»;
approvata la regola proposta: una compagna non deve guadagnare tutti gli anni da sola; passa se la miscela con quote fisse scritte prima fa
meglio della strategia base da sola e della base con una quota di Bitcoin, e regge su un periodo diverso. «Prima di qualsiasi decisione
fammi vedere i risultati»: questa prova non promuove niente da sola; i risultati vanno al proprietario.

## Le basi
* **F5**: `research/programma6/risultati_ventiquattresima/settimane_F5.csv.gz`, colonna `netto` (F5 al 200%).
* **G1**: la serie «57 G1» di `research.programma6.asticella.serie_nuove()` (G1 al 200%), portata a settimane (da lunedì a domenica,
  rendimenti composti) se è giornaliera.
* **Il riferimento con Bitcoin** per ciascuna base: 80% base + 20% Bitcoin tenuto, ribilanciato ogni lunedì (per F5 è la prova 205 A,
  `risultati_duecentocinquesima/settimane_A.csv.gz`; per G1 si calcola allo stesso modo con i rendimenti settimanali di Bitcoin del pannello
  della ricerca, con lo 0,05% a mercato sullo spostamento del ribilancio).

## Le candidate (fissate prima)
Tutte le serie settimanali o giornaliere di `asticella.serie_nuove()` con almeno 150 settimane nel 2021-2024, portate a settimane come sopra,
**tranne** quelle con correlazione settimanale sopra 0,5 con la base sul 2021-2024 (sono varianti della base) e le serie della base stessa.
Le settimane mancanti di una candidata valgono 0 (contanti). Il periodo di scelta è **dal 4 gennaio 2021 all'ultima settimana finita entro il
31 dicembre 2024**.

## La miscela
**80% base + 20% candidata**, ribilanciata ogni lunedì senza costo aggiuntivo (le due parti hanno già i loro costi); 70/30 solo come
sensibilità, non per scegliere.

## Quando una compagna passa la scelta (tutte, sul 2021-2024)
1. Sharpe della miscela (52 settimane) almeno **0,10 sopra** quello della base sola;
2. discesa più grande della miscela non più profonda di quella della base sola;
3. anni negativi della miscela non più di quelli della base sola;
4. Sharpe della miscela **sopra** quello del riferimento con Bitcoin e discesa non più profonda della sua;
5. **contro il caso**: la stessa miscela con le settimane della candidata mescolate a caso (200 giri, seme 224) dà un guadagno di Sharpe sulla
   base; quello vero deve stare sopra il 95° percentile (il vantaggio deve venire da quando la compagna guadagna, non solo dalla sua media).

## La conferma su un periodo diverso (2025 e 2026)
* Per le candidate delle prove **prima della 184** le serie arrivano già al 2026 (quegli anni sono stati visti dalle loro prove, ma non da
  questa scelta): sulle settimane dal 6 gennaio 2025 all'ultima disponibile la miscela deve avere **rendimento composto almeno pari alla
  base sola e discesa non più profonda**, e fare meglio del riferimento con Bitcoin nello Sharpe.
* Per le candidate delle prove **dalla 184** il 2025-2026 è chiuso (`research/VAULT.md`): qui non si apre. Si scrivono come «passano la
  scelta, conferma da fare»; l'apertura una volta sola, con lo stesso codice, la decide la sessione principale **dopo** aver mostrato i
  risultati al proprietario e dopo la revisione di backtest-auditor.

## Le miscele nuove (fissate prima)
* **Portafoglio delle compagne**, per ciascuna base: 70% base + 30% diviso in parti uguali fra le compagne che passano la scelta e la
  conferma (se sono zero, non si calcola).
* **Lo scambio secondo il periodo** (la domanda del proprietario: «sceglie quale è meglio usare in quale periodo»): ogni inizio trimestre le
  quote fra la base e le compagne che passano si fissano proporzionali allo Sharpe delle 26 settimane prima (sotto zero vale zero; se sono
  tutti zero, 100% base), poi ferme per il trimestre. Passa solo se batte il portafoglio a quote fisse sia nella scelta sia nella conferma.

## Cosa si consegna
`research/programma7/duecentoventiquattresima.py`, `RISULTATI_DUECENTOVENTIQUATTRESIMA.md`, `risultati_duecentoventiquattresima/`
(tabella di tutte le candidate per base con i numeri dei cinque criteri e della conferma; le serie settimanali delle miscele che passano,
indice in giorni dall'epoca, colonna `netto`, file con il nome `miscela_...` per non entrare nel conto delle prove come varianti nuove).
A schermo al massimo 20 righe. Per le prove dalla 184 nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Conto delle prove
È una scelta fra serie già nel conto: non aggiunge varianti al conto (le miscele non sono strategie nuove finché il proprietario non
decide). Il controllo contro il caso (criterio 5) e la conferma sul 2025-2026 sostituiscono lo sconto per il numero delle candidate.

## Il periodo chiuso per 207 A accanto a G1 (regole scritte prima dell'apertura, 15 dicembre 2026, sessione principale)
Il proprietario, 15 dicembre: «Fai lo stesso per G1 monete forti» (cioè come per la 223: revisione, poi la prova sul 2025-2026). 207 A (le
monete forti nei rialzi, solo acquisto, `DUECENTOSETTESIMA.md`) è l'unica compagna che passa la scelta accanto a G1 (80% G1 + 20% 207 A:
Sharpe 1,99 contro 1,84, discesa −15,4% contro −28,8%); è una prova dalla 184, quindi il suo 2025-2026 è chiuso. Regole:
1. **Revisione prima**: backtest-auditor rivede la 207 (variante A) e la scelta della 224 per G1.
2. **Il programma**: uno script nuovo (`duecentoventiquattresima_chiuso.py`) che rifà 207 A sul periodo chiuso con il codice della 207 senza
   cambiarlo, aprendo con `vault.pannello_aperto(207)`, e la mette accanto a G1 («57 G1», che arriva già al 2026) con la miscela 80/20 della
   224; scrive solo file `vault_*`; lo rivede backtest-auditor prima di eseguirlo; l'apertura si segna con `vault.segna_apertura(207, ...)`
   solo allora.
3. **Le date**: dal lunedì 6 gennaio 2025 all'ultima settimana finita entro domenica 29 novembre 2026, decise solo dalle date; buchi e
   funding stimato come nello sviluppo, con le quote scritte accanto.
4. **Cosa si giudica** (la conferma della 224, scritta prima): sulle stesse settimane la miscela deve avere rendimento composto almeno pari a
   G1 da sola, discesa non più profonda di G1 da sola, e Sharpe sopra G1 + 20% Bitcoin. Si riporta anche 207 A da sola. La decisione resta del
   proprietario.

**Risposte alla revisione di 207 A accanto a G1, prima del programma (15 dicembre 2026, sessione principale;
`audits/reports/2026-12-15-PROVA_207A_COMPAGNA_G1.md`: PASS tecnico dei numeri; il vantaggio viene in gran parte dall'interruttore su Bitcoin):**
1. **Fine**: l'ultima settimana della serie «57 G1», cioè quella del **28 settembre 2026** (91 settimane dal 6 gennaio 2025); il punto 3 di
   sopra è corretto così (G1 non va riempita con zeri).
2. **Cosa decide**: il criterio della 224 contro G1 (punto 4 di sopra); si riportano accanto, solo come informazione, la regola della 207
   (207 A da sola: rendimento netto positivo e Sharpe almeno la metà dello sviluppo) e la miscela con F5.
3. **Buchi** come nello sviluppo (anche un giorno che manca a molte monete), con le quote scritte accanto (lunedì e monete toccate).
4. **G1** è la stessa della scelta: «57 G1» con la settimana come somma dei giorni.
5. Per le compagne vale la regola del proprietario del 15 dicembre al posto dell'esame; l'apertura della 207 è per sua decisione («Fai lo
   stesso per G1 monete forti»), una sola per tutta la 207.
6. **Accanto, senza che decidano**: G1 + 20% Bitcoin con lo stesso interruttore (sopra la media delle 100 chiusure) e G1 + 20% di tutte le
   monete ammesse con l'interruttore, sulle stesse settimane: dicono se il risultato viene dalle monete forti o dall'interruttore.
