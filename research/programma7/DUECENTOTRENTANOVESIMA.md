# Prova 239 (FG): F5 e G11 insieme, metà e metà

Regole della sessione principale del 17 dicembre 2026, **scritte prima del calcolo della prova** (il confronto descrittivo
`programma7/confronto_g11/CONFRONTO.md`, fatto prima su richiesta del proprietario, ha già mostrato i numeri della miscela 50/50: lo si
dice qui, e per questo valgono la regola delle compagne con il controllo contro il caso, e poi il paper).

## Da dove viene
Il proprietario (17 dicembre 2026): «ci deve essere un modo per usare G11 solo quando serve»; poi «prova F5 e G11 insieme e poi paper».
Prevedere il mese in cui G11 batte F5 non riesce (prove 228 e 229; nel confronto, dopo un mese vinto da G11 il mese dopo lo vince 37 volte
su 100, il caso 39). G11 da sola rende quasi quanto F5 e si muove in parte per conto suo: tenerle sempre insieme prende i mesi buoni di G11
senza doverli indovinare.

## Le serie (fissate prima)
* **F5**: `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz`, colonna `netto` (200%, con la correzione del funding, voce
  P44 del backlog).
* **G11**: `research/programma7/risultati_tredicesima/settimane_G11.csv.gz` (prova 69, 200%).
* **Il riferimento con Bitcoin** (regola delle compagne): 80% F5 + 20% Bitcoin tenuto, ribilanciato ogni lunedì, con lo 0,05% a mercato
  sullo spostamento del ribilancio, come nella prova 224 (rendimenti settimanali di Bitcoin dal pannello di sviluppo; si possono importare
  le funzioni di `duecentoventiquattresima.py`).
* Settimane in comune dal 4 gennaio 2021; **scelta sul 2021-2024** (ultima settimana finita entro il 31 dicembre 2024).

## La miscela
**50% F5 + 50% G11**, ribilanciata ogni lunedì, senza spese aggiuntive (le due parti hanno già le loro; sullo stesso conto le posizioni si
compensano in parte, quindi la scelta è prudente). Sensibilità, non per scegliere: 70/30 e 30/70.

## Quando passa (la regola delle compagne del proprietario, 15 dicembre; tutte, sul 2021-2024)
1. Sharpe della miscela (52 settimane) almeno **0,10 sopra** quello di F5 da sola;
2. discesa più grande non più profonda di quella di F5 da sola;
3. anni negativi non più di quelli di F5 da sola;
4. Sharpe **sopra** quello del riferimento con Bitcoin e discesa non più profonda della sua;
5. **contro il caso**: la stessa miscela con le settimane di G11 mescolate a caso (200 giri, seme 239) dà un guadagno di Sharpe su F5; quello
   vero deve stare sopra il 95° percentile.
Accanto, solo da mostrare: l'esame di `asticella.esame` sulla serie della miscela.

## La conferma (2025-2026)
F5 e G11 sono serie di prove fatte prima della 184: il loro 2025-2026 è già stato visto (dalle loro prove, dalla prova 229 e dal confronto
del 17 dicembre), quindi la conferma lì vale poco e si scrive come tale. Si calcola comunque, dal 6 gennaio 2025 all'ultima settimana delle
serie: la miscela deve avere **composto almeno pari a F5 da sola e discesa non più profonda**. Il riferimento con Bitcoin per il 2025-2026
si ricava dai file già aperti della prova 205 (`risultati_duecentocinquesima/vault_settimane_A.csv.gz` e `vault_F5.csv.gz`: la parte di
Bitcoin è (A − 0,8 × F5 della 205) / 0,2), poi 80% F5 corretta + 20% Bitcoin; si scrive anche il suo Sharpe accanto.
**La conferma vera è il paper** (sotto).

## Il paper (decisione del proprietario: «e poi paper»)
Nel paper del bot F5 e G11 girano già, tutte e due al 300% (F5 dal 14 dicembre, G11 dall'8 dicembre). La miscela si misura **senza toccare
il bot**: ogni giorno, dalle equity del paper F5 e del paper G11 nelle risposte della macchina (`ops/results/*stato*.md`), il rendimento della
metà e metà ribilanciata ogni giorno, dal 15 dicembre 2026 (primo giorno con tutte e due al 300%); script
`research/miglioramenti/misure_f5/f5_g11_paper.py`, uscita `f5_g11_paper.md`. Un conto del paper dedicato alla miscela (codice del bot e
riavvio) si propone solo se il proprietario lo chiede.

## Cosa si consegna
`research/programma7/duecentotrentanovesima.py`, `RISULTATI_DUECENTOTRENTANOVESIMA.md`, `risultati_duecentotrentanovesima/` con le serie
`miscela_50_50.csv.gz` (e 70/30, 30/70; indice in giorni dall'epoca, colonna `netto`, solo fino al 2024; il nome comincia per `miscela_`
perché non entri nel conto delle prove come una strategia nuova), il riferimento con Bitcoin e la tabella dei criteri. A schermo al massimo
20 righe.

## Conto delle prove
È una miscela di due strategie già nel conto: non aggiunge varianti (come la prova 224).
