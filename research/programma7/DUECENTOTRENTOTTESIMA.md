# Prova 238 (FD): quanto deve durare una posizione di F5? Decisione ogni due o ogni quattro lunedì invece che ogni lunedì

Bozza dello scout del 16 dicembre 2026 (giro delle 20:17), **scritta prima di ogni calcolo**; nessun rendimento guardato. La esegue strategy-researcher (prima in modalità verifica); giudizio di
backtest-auditor se promettente. **Variante di F5: entra accanto, mai al suo posto.** 

## Il perché
* **Le spese di F5 al 300% sono 5,1 punti l'anno contro un funding incassato di 36,6** (`MIGLIORARE_F5.md`, prova 174), e il paper paga ordini a limite più cari di quelli assunti in un lunedì
  (A19 di gate2). La sola leva sulle spese che non cambia le monete è **tenere le posizioni più a lungo**: la banda 20/40 (prova 24) ha già portato il giro da 2,12 a 1,35 e le spese da 7,7 a 4,9
  punti; **la durata non è mai stata variata**. Registro (`--cerca` mensile, due settimane, quattordici, orizzonte, 28 giorni, durata): nessuna prova fa decidere F5 meno di una volta alla settimana;
  la 188 la divide in sette giorni (stessa durata, giorni diversi: −25/−29 punti), la 57 la porta a ogni giorno (G1: stesso Sharpe, spese più alte).
* **Cosa insegna comunque**: se F5 a 14 o 28 giorni tiene quasi tutto il guadagno, il segnale **dura** (il funding che paga la folla è lento) e le spese si possono dimezzare; se perde molto, il
  segnale è **veloce** e il lunedì conta (coerente con le −25 punti della 188, che dicono che il giorno di partenza pesa). In entrambi i casi **si capisce la vita del guadagno di F5**, cosa che serve
  anche per decidere se aggiungere un secondo battito a metà settimana.
* **Fonti**: Novy-Marx e Velikov, «A taxonomy of anomalies and their trading costs», Review of Financial Studies 2016 (la durata della posizione e la banda sono le leve che salvano le anomalie con
  molto giro); Schmeling, Schrimpf e Todorov, BIS WP 1087, 2023 (la folla con leva in crypto si scarica in settimane, non in giorni: **non verificato** il numero preciso, letto solo nel riassunto).
* **Dubbi scritti prima**: (1) probabilità bassa: la stessa G1 ogni giorno rende quanto F5 ogni lunedì, quindi il segnale fresco non pesa tanto quanto le spese, e a 14 giorni il funding della
  prima settimana è già vecchio; (2) il guadagno possibile è solo le spese risparmiate (circa 2-3 punti l'anno al 300%); (3) le sole 208 settimane danno pochi cicli: si usano le due fasi.
* **Stima onesta su 1.000 USDT**: spese −2,5 punti al 300% (+25 USDT) se il segnale perde meno di quel guadagno: probabilità **0,10**; **atteso circa 3 USDT l'anno**. Il valore principale è la misura.

## Dati
Pannello di sviluppo (`vault.pannello_sviluppo()`), come F5; nessun dato nuovo; solo fino al **31 dicembre 2024**. Nessun file `vault_`.

## Base: F5 com'è
Motore e universo come nella 186, 206, 212 (`duecentododicesima.prepara()`): `W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`, 100 monete, entrata nel 20%, uscita sotto
il 40%, inverso della volatilità a 30 giorni, ogni lato 100%, ordini a limite, funding vero, costi confermati (0,05% mercato, 0,02% limite, scarto 0,01% su BTC, ETH, SOL e 0,02% le altre).
F5 di confronto: **solo** dal suo motore, controllata con `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz` (voce P44 del backlog: non il file vecchio).

## Le 3 varianti (fisse)
Un **lunedì di decisione** è un lunedì in cui si guarda il segnale e si calcolano i pesi come F5 (stessa banda e stesso stato della banda, aggiornato **solo** nei lunedì di decisione). Negli altri
lunedì il portafoglio **tiene gli stessi pesi** (nessuna decisione, nessun cambio di monete: si riportano ai pesi della decisione solo per la deriva, come fa F5 per le monete che tiene; la deriva si paga).
* **A, ogni 2 lunedì, segnale a 7 giorni** (tenuta 14 giorni, segnale come F5).
* **B, ogni 2 lunedì, segnale a 14 giorni** (somma del funding delle 14 giornate piene prima, come `se.funding_7` con 14 giornate; stessa finestra della tenuta).
* **C, ogni 4 lunedì, segnale a 28 giorni** (tenuta 28 giorni).
**Fasi**: A e B hanno 2 fasi (decisioni nei lunedì pari o dispari dal primo lunedì), C ne ha 4. Ogni variante vale la **media dei rendimenti netti delle sue fasi, a pesi uguali** (capitale diviso in
parti uguali fra le fasi: è come tenere ogni giorno di decisione una parte); si riportano anche le fasi da sole (per vedere la fortuna della fase). Nessuna fase si sceglie.
Famiglia di F5, 3 varianti: conto delle prove +3.

## Periodo
Dal lunedì 4 gennaio 2021 all'ultimo lunedì la cui settimana finisce entro il **31 dicembre 2024**; per B e C le settimane prima di avere la finestra intera non fanno decidere (si parte quando
ci sono 28 giorni di funding). Dal 1° gennaio 2025: **periodo chiuso** (`research/VAULT.md`).

## Cancello 0 contro F5
La regola è F5 con tenuta più lunga per costruzione: le monete di una decisione sono quelle di F5 in quel lunedì (quota sullo stesso lato per costruzione alta nei lunedì di decisione). Il cancello
guarda quindi che **cambi davvero qualcosa**: (1) giro medio per settimana della variante diviso quello di F5: **si ferma e si scrive «tenuta uguale» se sopra 0,9** per tutte; (2) nei lunedì **senza**
decisione, quota delle monete sullo stesso lato di F5 e correlazione per rango del segnale tenuto con quello di F5 di quel lunedì (descrittivo: dice quanto invecchia il segnale; si riportano a 7, 14,
21 giorni dalla decisione); (3) correlazione dei rendimenti settimanali con F5 (si ferma se sopra 0,99).

## Cosa si misura e come si giudica
Per F5 ricalcolata, A, B, C e le loro fasi: composto l'anno, Sharpe a 52 settimane, volatilità, discesa a fine settimana, ogni anno 2021-2024, spese e funding l'anno, giro, differenza con F5 settimana
per settimana (media e t robusto), esame in vigore `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con F5 da sola accanto. Descrittivo: **rendimento lordo (prima delle spese)
per settimana dalla decisione** (1ª, 2ª, 3ª, 4ª settimana di tenuta) sulle monete tenute: dice a quale settimana il guadagno si spegne (misura, non regola).
**«Promettente»** (tutte, per almeno una variante): (1) Sharpe **non sotto** quello di F5 sulle stesse settimane e rendimento netto composto non sotto quello di F5; (2) spese l'anno **più basse di
almeno 1,5 punti** di quelle di F5 al 200% (al 300% sono ×1,5); (3) discesa a fine settimana non più profonda di quella di F5 di oltre 2 punti; (4) differenza con F5 non negativa in almeno 3 anni su 4;
(5) **tutte e due le fasi** (A, B) o **tutte e quattro** (C) con Sharpe sopra il 90% di quello di F5 (non è fortuna di una fase); (6) esame in vigore come F5 da sola o regola delle compagne del 15 dicembre.
Se nessuna variante regge ma il lordo per settimana di tenuta mostra che il guadagno si spegne dopo la 1ª settimana, si scrive «segnale veloce: il lunedì conta» e la voce si chiude.

## Cosa si consegna
`research/programma7/<nome>.py` e `RISULTATI_<nome>.md`; le serie di F5, A, B, C (e delle fasi) sugli stessi lunedì (colonna `netto`, solo sviluppo, `vault.controlla_serie`); le 3 varianti in
`research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024.

## Riga del registro proposta
`FD: F5 con la durata più lunga (Novy-Marx e Velikov 2016): decisione ogni 2 lunedì con segnale a 7 giorni (A) o 14 (B), ogni 4 lunedì con segnale a 28 (C), a fasi uguali; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`

## Nota della sessione principale (16 dicembre 2026)
Regole di strategy-scout del giro delle 20:17, committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_f5_durata_2026-12-16.md`).
F5 di confronto: dal suo motore sugli stessi lunedì, o `programma6/risultati_controllo_parita/settimane_F5.csv.gz`; mai
`programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (voce P44 del backlog). Solo il periodo di sviluppo (`research/VAULT.md`).
