# Prova 203 — SG: il giorno della settimana che la moneta ripete (ogni giorno)

Regole di strategy-scout del 12 dicembre 2026 (pomeriggio), scritte prima di ogni calcolo; numerate e committate dalla sessione principale lo stesso giorno.

Regole di strategy-scout, 12 dicembre 2026 (notte), **scritte prima di ogni calcolo**; la sessione principale le numera e le committa. La esegue strategy-researcher (prima in verifica); giudizio di backtest-auditor. Non tocca il registro.

## Il perché
* **Studi**: Long, Zaremba e altri, «Seasonality in the cross-section of cryptocurrency returns», Finance Research Letters 35, 2020 (151 monete, 2016-2019: il rendimento medio dello stesso giorno della settimana prevede il rendimento di quel giorno; il portafoglio
  long-short a quinti rende circa 0,31% al giorno a pesi uguali e non è spiegato da momento, dimensione, beta, volatilità propria, liquidità; letto solo il riassunto); Keloharju, Linnainmaa e Nyberg, «Return Seasonalities», Journal of Finance 71, 2016
  (lo stesso mese/giorno dell'anno prima prevede: nelle azioni circa 13% l'anno); Heston e Sadka, JFE 2008.
* **Ragionamento (chi perde dall'altra parte)**: ogni moneta ha un suo ritmo settimanale di chi la tratta (paghe, scadenze delle gare, aperture dei mercati dei suoi acquirenti, giorni degli sblocchi); il flusso si ripete e chi vende nel momento sbagliato paga.
  Nelle azioni il segnale vale per il ritmo dei fondi; qui sarebbe il ritmo dei piccoli acquirenti.
* **Cosa è già stato provato (controllato)**: idea 25 (registro, riga 363): «non si fa per ora» perché il giro è giornaliero (come M3, prova 16: spese 23,8% l'anno, bocciata) e i dati dello studio sono 2016-2019: **mai calcolata**.
  Principio del proprietario del 7 dicembre: nessuna idea si scarta prima del calcolo. SP (188) divide F5 in 7 parti per giorno, non usa il giorno come segnale. `--cerca stagional`, `giorno della settimana`: 25 e 187 (Bitcoin ed Ether per ora).
* **Rischio detto**: le spese. M3 ha pagato 23,8 punti l'anno con un giro di 342 volte; qui il giro è peggiore perché il segnale di ogni giorno è un'altra lista. Un'ora è già dentro ogni esame: serve lordo sopra circa 0,09% al giorno di spese sull'esposizione tenuta.
  Lo studio vale per 151 monete anche illiquide (l'inversione giornaliera di Zaremba sta nelle illiquide, registro 24): sulle nostre 100 il lordo è probabilmente la metà.
* **Stima onesta (1.000 USDT l'anno)**: se riesce +25 punti l'anno dopo spese (+250 USDT); probabilità **0,03**; **atteso circa 8 USDT dopo le spese di due ordini**.

## Periodo di sviluppo e periodo chiuso (regola del proprietario dell'11 dicembre)
Sviluppo: dal primo giorno con 26 settimane di storia (circa luglio 2021) al 31 dicembre 2024. Dal 1° gennaio 2025 periodo chiuso (`research/VAULT.md`): nessun uso. Per passare lì: netto positivo e Sharpe almeno la metà, stesso codice.

## Dati (già nel repository)
`vault.pannello_sviluppo()` (apertura e chiusura giornaliere, funding vero, volume in dollari), universo di 100 monete del giorno `seconda.universo(pan, 100)` (lo stesso di F5), motore giornaliero `seconda.portafoglio` (pesi per giorno, spese sulla variazione dei pesi, funding).

## Il segnale (fissato)
Ogni giorno d alle 00:00 UTC, con i soli dati fino al giorno d−1:
* rendimento giornaliero r = chiusura/apertura − 1 dei **26 giorni con lo stesso giorno della settimana** di d (d−7, d−14, …, d−182); la moneta entra se ne ha almeno 20 validi.
* **A**: segnale = media dei 26 r (grezzo). **B**: segnale = media dei 26 (r meno la media di r delle monete dell'universo in quel giorno) (tolto l'effetto del mercato di quel giorno).
* **Long il 20% più alto, short il 20% più basso** (il segno viene dallo studio: sopra la media dello stesso giorno, sale). Entrata nel 20%, uscita oltre il 40% (come F5), pesi come F5 (inverso della volatilità a 30 giorni, ogni lato 100%, esposizione 200%).
* **Esecuzione**: dall'apertura del giorno d all'apertura di d+1 (si ricalcola ogni giorno); ordini a mercato a costo pieno nel conto di base (0,05% più scarto: costo di `seconda.costi_moneta`, **conservativo**); in più, come informazione, il conto con ordini limite 0,02% come la 56.
  Funding vero del giorno. Il verdetto è sul conto a mercato; se solo il conto a limite passa, si scrive «non passa a mercato» e va al revisore con questo.

## Le 2 varianti (fisse)
A e B come sopra. Non si provano altre finestre (13, 52 settimane), altri quinti, il segno opposto, il giorno del mese.

## Cancello 0 (descrittivo, prima di ogni giudizio, senza guardare i rendimenti)
1. Monete per giorno con il segnale (almeno 40 su 100, altrimenti il giorno salta e si conta).
2. **Giro**: mediana del giro giornaliero (somma delle variazioni dei pesi): **si ferma** se la spese stimate con il solo giro e la commissione a mercato (giro medio × 0,07%) superano 40 punti l'anno: la prova 16 con 23,8 punti è già costata troppo, e qui serve un lordo implausibile.
   Se si ferma, si scrive che il giro uccide l'idea senza guardare i rendimenti.
3. **Contro F5 e G1**: quota di monete sullo stesso lato (a caso circa 25%) e correlazione per rango del segnale con quello di F5, sui giorni di decisione di F5 (lunedì) e su tutti i giorni; **si ferma** se la quota sullo stesso lato è sopra 40% o il rango sopra +0,5 in valore assoluto. Il rango sotto −0,3 si scrive come «contrario di F5».
4. Correlazione per rango del segnale A con il rendimento del giorno prima (inversione a un giorno, idea 24) e con il momento a 7 giorni: sopra 0,5 si scrive.

## Esame
`asticella.esame` (in vigore: Sharpe corretto da 0,80 con le famiglie, ogni anno positivo, t da 3, t robusto, settimane efficaci, V simmetrica senza le bocciate) sulle serie settimanali nette (somma dei giorni della settimana) di A e B.
In più: giro e spese per anno, il conto con ordini limite (informazione), il conto senza la settimana migliore e senza il 2021, correlazione con F5, G1 e M3, beta verso il Bitcoin, e il netto per giorno della settimana (7 numeri, solo descrittivi: non si sceglie nessun giorno).
**Promettente solo se** supera l'esame **a mercato**, la correlazione con F5 è sotto 0,3 e regge senza la settimana migliore.

## Conto delle prove
Famiglia nuova («stesso giorno della settimana»), 2 varianti: conto +2, N +1 (la sessione principale conferma con `asticella.py`).

## Cosa si consegna
`research/programma7/duecentotreesima.py`, `RISULTATI_DUECENTOTREESIMA.md`, `risultati_duecentotreesima/` (settimane_A, settimane_B; colonna `netto`), varianti in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`203: SG: il giorno della settimana che la moneta ripete, ogni giorno (idea 25; Long-Zaremba e altri, FRL 2020; Keloharju-Linnainmaa-Nyberg 2016): A media dei 26 rendimenti dello stesso giorno, B tolta la media del mercato; quinti, pesi di F5, entrata a 20% e uscita a 40%; sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025.`
