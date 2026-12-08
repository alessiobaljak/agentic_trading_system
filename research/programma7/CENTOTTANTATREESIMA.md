# Prova 183 (SF) — lo stop del conto di F5 al 300% guardato a fine settimana

Regole scritte l'8 dicembre 2026 dalla sessione principale, **prima di ogni calcolo nuovo** (leva 2 di `docs/leve_di_profitto.md`, la
proposta di profitto del giro delle 08:17). La esegue strategy-researcher (prima in modalità verifica); se promettente, backtest-auditor.
Lo stop è un limite di sicurezza: anche con un esito buono lo cambia solo il proprietario.

## Il perché
* Al 300% lo stop del conto vero (−35% dal massimo, guardato **dentro la settimana**, ora per ora) è scattato 3 volte sul passato (8
  febbraio 2021, 8 gennaio 2024, 3 agosto 2026), ogni volta su un minimo dentro la settimana seguito da un rimbalzo
  (`RISULTATI_CENTOSETTANTAQUATTRESIMA.md`, tabella; sensibilità della ripartenza alla riga 40).
* Un conto fatto sulle sole settimane (`docs/leve_di_profitto.md`, sezione 4, script in fondo) dice: dal 2022 +79,5% l'anno con lo stop di
  oggi, +88,0% con lo stesso stop guardato solo a fine settimana. Quel conto non vede le ore dentro la settimana (liquidazione, garanzia):
  questa prova lo rifà con le candele a 1 ora, come la 174.
* Dubbio dichiarato: il guadagno viene da pochi episodi; senza lo stop dentro la settimana un crollo veloce non si ferma. Per questo c'è
  la variante B con uno stop d'emergenza più profondo. Probabilità detta onestamente: circa 25%.

## Base: tutto come la prova 174, variante A (F5 al 300%)
Stessi dati, stesso universo, stessi pesi di F5 moltiplicati per 1,5, stesse spese a limite, stesso funding, stesso conto ora per ora
dentro la settimana, stessa liquidazione (1% e 2,5% come sensibilità), stesso pavimento al 65% del capitale della fase, stessa regola
di ripartenza («fuori fino alla mezzanotte del primo lunedì con data ≥ giorno dello stop + 3», poi riparte con i pesi di quel lunedì,
pagando l'apertura) — `research/programma7/CENTOSETTANTAQUATTRESIMA.md` e il suo codice `centosettantaquattresima.py`, usati come sono.
Il **riferimento** è F5 al 300% con lo stop di oggi (la A della 174), ricalcolato con lo stesso codice nello stesso giro.

## Le 2 varianti (fisse)
* **A — solo a fine settimana**: lo stop (−35% dal massimo e pavimento al 65%) si guarda **solo alla chiusura della settimana**
  (domenica 24:00 UTC, prima del ribilanciamento del lunedì), sul valore del conto a quell'ora. Dentro la settimana nessuno stop: si
  guarda solo la liquidazione, ora per ora.
* **B — fine settimana più emergenza**: come A, più uno **stop d'emergenza dentro la settimana a −50% dal massimo**, guardato ora per ora
  come quello di oggi (stessa ripartenza).
Il massimo del conto è quello di tutte le ore (come oggi), anche se lo stop si guarda a fine settimana.

## Cosa si misura e come si giudica
Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7, `asticella.esame`) sulla serie settimanale netta di A e di B.
**In più**, contro il riferimento, sugli stessi giorni:
* rendimento composto l'anno su tutto il periodo e dal 3 gennaio 2022; discesa più grande a fine settimana e dentro la settimana (chiusure
  orarie e caso peggiore, come la 174); quante volte scatta lo stop e quando; liquidazioni all'1% e al 2,5%; garanzia massima e ore oltre
  il 100%;
* la differenza con il riferimento settimana per settimana (t robusto) e **quanta parte del guadagno viene dal solo episodio più grande**
  (il conto rifatto togliendo la settimana dello stop che pesa di più);
* **condizione per dirla promettente**: rende più del riferimento in composto, **zero liquidazioni** all'1% e al 2,5%, e il guadagno non
  sparisce togliendo l'episodio più grande.

## Periodo e conto
Lo stesso della 174 (300 settimane dal 4 gennaio 2021). Le due varianti sono varianti di F5 al 300% (la famiglia della 174): **2 varianti,
nessuna famiglia nuova: 348 → 350**.

## Cosa si consegna
`research/programma7/centottantatreesima.py`, `RISULTATI_CENTOTTANTATREESIMA.md` (tabella riferimento, A, B; gli episodi uno per uno),
`risultati_centottantatreesima/` con `settimane_A.csv.gz` e `settimane_B.csv.gz` (colonna `netto`, indice in giorni come le altre prove);
ogni variante in `research/trials/`. A schermo al massimo 20 righe.

## Riga del registro proposta
`183: SF: lo stop del conto di F5 al 300% guardato a fine settimana (leva 2 della lista delle leve di profitto, 8 dicembre): A solo a fine
settimana, B a fine settimana più un'emergenza a −50% dentro la settimana; candele a 1 ora come la 174, liquidazione all'1% e al 2,5%;
promettente solo con più guadagno, zero liquidazioni e un guadagno che resta senza l'episodio più grande.`
