# Prova 188 (SP) — F5 al 300% divisa in sette parti, una per giorno della settimana

Regole scritte il 12 dicembre 2026 dalla sessione principale, **prima di ogni calcolo nuovo** (leva 6 di `docs/leve_di_profitto.md`, la
proposta di profitto del giro delle 08:17; dal 12 dicembre prima le strategie). La esegue strategy-researcher (prima in modalità
verifica); se promettente, backtest-auditor.

## Il perché
* F5 decide tutto il lunedì e tiene le quantità ferme per sette giorni: il risultato dipende dal giorno scelto, e un lunedì sfortunato
  pesa su tutto il conto. I fondi che ribilanciano spesso dividono il capitale in parti sfalsate (un settimo ogni giorno), così ogni
  decisione pesa un settimo e il conto non dipende dal giorno (letteratura sul «timing luck» dei ribilanciamenti, per esempio Hoffstein,
  Faber e Braun, «Rebalance Timing Luck», 2020).
* Il rendimento medio non dovrebbe cambiare (stessa strategia); serve se toglie stop o discesa al 300%. Dubbio dichiarato: la prova 187 ha
  mostrato che gli stop vengono da tutto il paniere che si muove per giorni, e le parti sfalsate tengono monete simili. Probabilità detta
  onestamente: 0,10 (`docs/leve_di_profitto.md`, leva 6).
* Contro: sul conto piccolo ogni parte vale un settimo, quindi molti ordini scendono sotto il minimo di Binance. Per questo la variante B
  conta i minimi.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
* **Sviluppo: dal lunedì 4 gennaio 2021 ai giorni con settimana finita entro il 31 dicembre 2024.** Dal 1° gennaio 2025: **periodo
  chiuso** (`research/VAULT.md`, `research/src/vault.py`): nessun uso, nemmeno guardare. Lo apre una sola volta la sessione principale se
  la prova è promettente e passa la revisione; per passare lì valgono le stesse condizioni di «promettente», stesso codice, nessuna
  ritaratura.

## Base: F5 al 300% con lo stop del conto, come la prova 187 (riferimento, ricalcolato nello stesso giro)
Motore, dati, universo, segnale (funding a 7 giorni), pesi (inverso della volatilità a 30 giorni, entrata nel 20%, uscita sotto il 40%)
moltiplicati per 1,5, spese a limite, funding vero, conto ora per ora, liquidazione (1% e 2,5%), stop a −35% dal massimo e pavimento al 65%:
tutto come il riferimento della prova 187 (`CENTOTTANTASETTESIMA.md`, `centottantasettesima.py`, che usa il motore della 174), con la
**ripartenza del proprietario** (fuori fino alla mezzanotte del primo lunedì con data dopo il giorno dello stop). Costi confermati: 0,05% a
mercato, 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre. Dati: nessuno nuovo.

## Le 2 varianti (fisse)
* **A — sette parti**: il conto si divide in sette parti uguali al primo giorno. La parte del lunedì decide il lunedì alle 00:00 UTC, quella
  del martedì il martedì, e così via: ognuna con il segnale e i pesi calcolati con i dati disponibili a quell'ora (funding dei 7 giorni
  prima, volatilità dei 30 giorni prima, universo di quel giorno, come F5 il lunedì) e quantità ferme per sette giorni. Ogni parte usa
  come capitale il **suo** valore al momento della sua decisione (il 300% di quel valore). Le posizioni del conto sono la somma delle parti;
  la garanzia, la liquidazione e lo stop si guardano sul conto intero, ora per ora. Ogni giorno paga le spese solo della parte che cambia.
  Dopo uno stop tutte le parti escono; dal primo lunedì dopo lo stop ogni parte rientra nel suo giorno (lunedì, martedì, ...), ognuna con
  un settimo del conto di quel lunedì.
* **B — sette parti con i minimi di Binance su 1.000 USDT**: come A, ma su un conto che parte da 1.000 USDT, e ogni variazione di una
  parte sotto il minimo di Binance per quella moneta (lo stesso conto dei minimi della prova 174 a 1.000 USDT, o del conto ridotto della
  prova 148 se la 174 non lo ha) non si fa: la parte tiene la quantità vecchia. Il riferimento B è F5 al 300% intera sullo stesso conto
  da 1.000 USDT con gli stessi minimi.

## Cosa si misura e come si giudica
Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7, `asticella.esame`) sulle serie settimanali nette di A e di B (settimane
dal lunedì al lunedì, come le altre prove). **Avviso scritto prima**: sullo sviluppo il riferimento stesso fa 0,48 all'esame (prova 187),
quindi l'esame qui si legge **contro il riferimento**, non contro la soglia 0,80.
**In più**, contro il riferimento sugli stessi giorni: rendimento composto l'anno; discesa più grande a fine settimana e dentro la
settimana (caso peggiore); quante volte scatta lo stop e quando; liquidazioni all'1% e al 2,5%; garanzia massima e ore oltre il 100%;
spese e funding l'anno; per B anche le variazioni saltate per i minimi (quante e quanto peso); la stima del rischio di stop entro 52
settimane partendo da ogni lunedì dello sviluppo (come la 187); la differenza settimana per settimana (t robusto).
**Condizione per dirla promettente**: zero liquidazioni all'1% e al 2,5%; lo stop scatta meno volte del riferimento **oppure** la discesa
peggiore dentro la settimana è più corta di almeno 3 punti; il rendimento composto l'anno è almeno il 95% di quello del riferimento; la
probabilità dell'esame non è più bassa di quella del riferimento. B si giudica contro il riferimento B.

## Conto delle prove
Famiglia di F5 al 300% (la famiglia della 174), 2 varianti, nessuna famiglia nuova: conto +2, N invariato (la sessione principale
conferma).

## Cosa si consegna
`research/programma7/centottantottesima.py`, `RISULTATI_CENTOTTANTOTTESIMA.md` (tabella riferimento, A, riferimento B, B; gli stop uno
per uno; per B le variazioni saltate), `risultati_centottantottesima/` con `settimane_A.csv.gz` e `settimane_B.csv.gz` (colonna `netto`,
indice in giorni come le altre prove); ogni variante in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31
dicembre 2024 letto né stampato (`research/src/vault.py`).

## Riga del registro proposta
`188: SP: F5 al 300% divisa in sette parti, una per giorno della settimana (leva 6 della lista delle leve di profitto, 12 dicembre): A sette
parti, B sette parti con i minimi di Binance su 1.000 USDT; ripartenza il lunedì dopo lo stop; sviluppo fino al 31 dicembre 2024, periodo
chiuso dal 2025; promettente solo con meno stop o meno discesa, quasi lo stesso guadagno e zero liquidazioni.`
