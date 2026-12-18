# Prova 259 (RA): G1 e G11 che si avvicinano ai pesi di ogni giorno solo in parte (il ritmo di adeguamento)

Bozza dello scout, 18 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**. La sessione principale la numera e la committa.

## Da dove viene
* Richiesta del proprietario (18 dicembre): «monetizzare di più» G1, G11, F5 e G1 neutra. Le prove 257 e 258 hanno chiuso le soglie sul guadagno
  del giorno. Questa usa un'informazione che non è il guadagno: **il costo di scambio contro la forza del segnale**.
* I numeri della 257 (riferimenti senza regola): le spese di apertura e chiusura costano **9,6 punti l'anno a G1 e 14,6 a G11**, contro 4,9 di F5.
  G1 e G11 cambiano i pesi ogni giorno; F5 già tiene la banda 20%/40% (prova 24) e costa poco.
* Fonte: Gârleanu e Pedersen, «Dynamic Trading with Predictable Returns and Transaction Costs», Journal of Finance 2013. Il risultato: con costi di
  scambio e un segnale che cambia, il peso giusto non è quello di oggi ma **un passo parziale** dal peso di ieri verso quello obiettivo (una
  frazione fissa della distanza). Una banda sul rango (come F5) taglia le entrate e le uscite, ma non le piccole correzioni di peso di ogni giorno
  sulle monete che restano in lista: è lì che G1 e G11 spendono.
* Perché dovrebbe funzionare dove le soglie sul guadagno non funzionano: non tocca la parte che guadagna (il lato giusto resta aperto tutto il
  giorno); toglie solo scambi piccoli e ripetuti. Rischio vero: il segnale di G11 (funding fresco) invecchia, e il guadagno del funding cala.
  Per questo le frazioni sono due, fisse, e il confronto è contro la stessa strategia nello stesso motore.
* Controllo: `python3 -m research.src.registro --cerca` per «Gârleanu», «parziale», «inerzia»: nessuna prova; «banda» trova solo F5, M7 e K2
  (bande sul rango). La prova 158/174 (leva) e la 257 non la coprono.

## Dati, motore, costi
G1 e G11 al 300% nel motore orario della prova 257 (`research/programma7/duecentocinquantasettesima.py`, importato senza cambiarlo), con i punti 1-15
della sua sezione «Chiuso prima del calcolo»: stop del conto vero con ripartenza giusta, spese a mercato 0,05% o a limite 0,02% come in 257, scarto
0,01% su BTC/ETH/SOL e 0,02% sulle altre, funding con il pro rata dei motori. Giorni dal 4 gennaio 2021 al 29 dicembre 2024. Il motore riceve i
pesi obiettivo di ogni giorno (quelli di G1 e G11 già calcolati dalla 257); se per iniettare pesi diversi serve cambiare il motore, il ricercatore
si ferma e lo scrive, senza improvvisare.

## Le regole (fisse, due frazioni, niente ricerca)
Ogni giorno alle 00:00, per ogni moneta: peso tenuto = peso di ieri + λ × (peso obiettivo di oggi − peso di ieri), con λ = **0,5** (A) o **0,33** (B).
Le monete che escono dall'obiettivo scendono verso zero allo stesso passo; il peso tenuto di ogni lato non supera il 150% del valore del conto
(300% lordo) e i lati restano come nell'obiettivo (somma dei lati tenuta uguale prima dello scambio: se il passo parziale lascia una differenza
fra lato comprato e venduto oltre il 10% dell'esposizione, si scala il lato più grande). Spese solo sulla parte scambiata. Varianti: G1_A, G1_B,
G11_A, G11_B = **4**. Riferimenti: G1 e G11 senza regola (λ = 1) nello stesso motore.

## Quando passa (serie 2021-2024, contro la stessa strategia, stesso motore)
1. guadagno composto più alto **e** Sharpe dei giorni almeno 0,10 sopra (o, se i costi calano ma il lordo cala uguale, non passa);
2. discesa più grande non più profonda; 3. nessun anno negativo; 4. esame in vigore (`research/programma6/asticella.py`, `esame`) con le 4 varianti
nel conto; 5. differenza settimana per settimana contro la base: media positiva, t con le settimane efficaci almeno 2.
Si scrivono: spese in punti l'anno e funding incassato (base contro variante), scambio medio giornaliero, correlazione dei giorni con la base.

## Periodo chiuso e conto delle prove
Solo lo sviluppo (`research/VAULT.md`); se passa e il revisore la approva, il periodo chiuso si apre una volta, con lo stesso codice. Famiglia
nuova «costi di scambio dei pesi», 4 serie. Guadagno atteso se riesce: 3-5 punti l'anno (metà delle spese tolte), probabilità circa 30%.
Consegna: `duecento...py`, `RISULTATI_...md`, `research/trials/<nome>.csv`, a schermo al massimo 20 righe.

## Nota della sessione principale (18 dicembre 2026)
Regole di strategy-scout (giro delle 08:17), committate dalla sessione principale prima di ogni calcolo (bozza: `bozze/regole_ritmo_di_adeguamento_2026-12-18.md`). Solo il periodo di sviluppo (`research/VAULT.md`), giorni fino al 29 dicembre 2024 come la 257.
