# Prova 122: La notte fra azioni con ordini normali al posto delle aste (regole scritte prima del calcolo, 21 dicembre 2026)

**Dichiarazione: il segnale è GIÀ STATO VISTO** (prove 6, 12, 13, 117: finestra W = 252 giorni, 50 lunghe e 50 corte). Il **periodo chiuso della 13 è
già stato aperto** (`prova_013/CHIUSO_2025_2026.md`): il 2025-2026 della 122 **non è una prova pulita**, si riporta solo come informazione. Famiglia
«notte fra azioni» (6, 12, 13): il conteggio delle famiglie non sale. Domanda: il guadagno della notte resta se si eseguono ordini normali (a mercato o
a limite) un minuto prima della chiusura e un minuto dopo l'apertura, invece delle aste «cls» e «opg» che sul demo scadono (`stock/STATO.md`, 14/12)?

## Cosa resta uguale alla 13 (vietato cambiarlo)
Universo (`dati_comuni.universo_mensile(500)`), segnale (W = 252), 50 lunghe e 50 corte, pesi, parità, prestito dei corti 3%, tassa SEC sulle vendite,
dividendi, correzione dell'universo. **Cambiano solo il prezzo di entrata e quello di uscita.** Le posizioni di ogni notte si ricavano dal segnale della
13 (dai dati giornalieri, `prova_013/prova.py`), senza guardare i prezzi al minuto.

## Dati (si scaricano dopo la firma di queste regole, gratuito)
Barre al minuto Alpaca, `adjustment="raw"`, solo per i titoli **tenuti** quella notte (circa 100 al giorno, tutti i giorni di borsa 2016-2024, circa
225 mila coppie titolo-giorno), finestre 09:30-09:32 e 15:57-16:00 (stesso caricatore di `prova_013/scarica.py`; la 13 ha già scaricato solo un giorno su
10 e tutta l'universo: qui si scarica diverso, per le posizioni). Il rendimento di una notte = ln(prezzo d'uscita / prezzo d'entrata) corretto per
dividendi e frazionamenti con i fattori delle barre giornaliere (come la 13). Controllo scritto: quota di casi con almeno una barra con scambi nella
finestra, per gruppo (le 100 più scambiate per mediana a 60 giorni del valore scambiato / le altre 400). **Caso senza barra utile = regola «nessun
prezzo»**: la posizione di quella notte si salta (contanti), si scrive la quota per gruppo; se è oltre il 10% in un gruppo il risultato si dichiara non
affidabile per quel gruppo.

## Prezzi e scarti (scelti ora)
* **Entrata (chiusura)**: due scelte di minuto. **M1** = chiusura della barra delle 15:58 (ordine inviato alle 15:58:59). **M2** = prezzo tipico
  (massimo + minimo + chiusura)/3 pesato col volume delle barre 15:58 e 15:59.
* **Uscita (apertura)**: **M1** = apertura della barra delle 09:31. **M2** = prezzo tipico pesato come sopra delle barre 09:30 e 09:31.
  Una variante usa M1 o M2 per **tutti e due** i lati (nessuna mescolanza).
* **Scarto per lato**, due modi:
  * **Misurato (S_m)**: metà dello scarto percentuale della barra scelta, (massimo − minimo)/chiusura/2, per lato e per titolo, **tolta** la mediana dei
    giorni del mese precedente per quel titolo solo se serve a non scendere sotto 0,00% (mai uno scarto negativo). Scritto: mediana per gruppo e per anno.
    Non misura l'impatto del nostro ordine: limite scritto, come nella parte A della 13.
  * **Prudente (S_p)**: fisso, valori di `stock/README.md` («ipotesi delle prove»): 0,02% per lato sulle 100 più scambiate e 0,05% sulle altre 400, **più**
    0,02% in più perché sono i minuti dell'apertura e della chiusura = 0,04% e 0,07%. Scritto prima, non cambia.
* Il riferimento «con le aste» (variante 5) usa i prezzi d'asta come la 13 (apertura e chiusura giornaliere) e i suoi costi misurati (C_posizioni).

## Le varianti (sei, tutte e sole queste)
| # | Prezzi | Scarto |
|---|---|---|
| 1 | M1 | misurato S_m |
| 2 | M2 | misurato S_m |
| 3 | M1 | prudente S_p |
| 4 | M2 | prudente S_p |
| 5 | **riferimento**: la 13 con le aste rifatta (deve riprodurre `prova_013/varianti.csv` variante 1; differenza di Sharpe oltre 0,02 = errore) | costi della 13 |
| 6 | **controllo**: notti spostate di un giorno (posizioni del giorno t, prezzi della notte t+1, M1) | S_m |

La misura dei costi (S_m, S_p, quote di barre utili) si scrive **per prima** in `risultati/costi_minuto.csv`, **prima** di calcolare qualunque rendimento
di strategia (parte A separata dalla parte B come nella 13). Prezzi e scarti non si cambiano dopo averli visti. La variante 6 deve perdere il guadagno: se
non lo perde, il guadagno non viene dalla notte e va detto.

## L'esame (come la 13, più il criterio del proprietario)
* Rendimenti giornalieri netti, giorni di borsa 2016-2024 (l'esame solo qui). Probabilità che non sia fortuna sui giorni efficaci (ritardi di 20, controllo
  a 65) almeno **0,80**; ogni anno solare positivo; t robusto almeno 3; Sharpe sopra lo SPY (probabilità 0,80) e beta verso lo SPY fra −0,3 e +0,3.
  Niente sconto per le prove (11 dicembre, azioni). Si scrivono rendimento annuo, Sharpe, discesa più grande, beta, alfa e t, i 5 anni peggiori, gli ultimi
  5 anni, il risultato senza costi.
* **Criterio del proprietario (21 dicembre)**: rendimento annuo **sul conto** sopra lo SPY tenuto a leva 1 e a leva 2 negli stessi giorni (a leva 2 in pari
  con le prove 117-119: debito fino a lordo 2 senza interesse; accanto, solo informazione, con 6,75%), prestito dei titoli corti al 3% come la 13, con la
  discesa più grande accanto: deve fare di più dello SPY senza una discesa maggiore dello SPY allo stesso livello di leva. Il criterio non sostituisce
  l'esame: una variante che lo soddisfa ma non passa l'esame resta «non passa» e si dice.
* Passa una variante solo se soddisfa l'esame **e** il criterio **e** l'eseguibilità (sotto). Ogni variante si registra, anche fallita. Le varianti 5 e 6
  sono controlli: non passano e non fanno passare.
* **Cosa non prova**: l'impatto reale dell'ordine, le mancate esecuzioni, il ritardo di rete e la liquidità del demo; una barra al minuto dice cosa si è
  scambiato, non cosa avremmo ottenuto. Dopo resta la misura sul demo con ordini veri. Il 2025-2026 non è un test pulito (vedi sopra).

## Sezione «eseguibile su Alpaca» (scritta prima)
Conto di partenza 40.000 $, leva 2 (lordo 80.000 $: 40.000 $ per lato). Per ogni notte e per ogni posizione:
* **Quota intera**: numero **intero** di azioni = parte intera di (peso della 13 × lordo / prezzo d'entrata). Se è 0 (prezzo sopra la somma assegnata) la
  posizione è «non eseguibile a quote intere». Lunghe e corte contate a parte (le corte non si frazionano su Alpaca; le lunghe sì, ma si conta il caso più
  duro per tutte e due).
* **Regola per le non eseguibili (scritta ora)**: **si saltano**; il capitale non usato resta in contanti e non si ridistribuisce. Si calcola la serie con le
  sole posizioni eseguibili, con i prezzi e gli scarti della variante 1, e i pezzi interi (residuo in contanti per l'arrotondamento). L'alternativa
  «ridistribuire sulle altre» non si prova.
* Si scrivono: per anno, media e 5° percentile del numero di posizioni su 100 a quote intere (lunghe e corte), quota di notti con meno di 80, rendimento
  annuo, discesa e Sharpe della serie ridotta contro la completa, e la % del lordo lasciata in contanti.
* **Eseguibilità passa** se in media almeno 90 posizioni su 100 sono a quote intere e la serie ridotta tiene almeno il 90% del rendimento annuo della
  completa.

## Consegna
`RISULTATI.md` (al massimo 20 righe), `varianti.csv`, `prova.py` (parte A, parte B e sezione eseguibile separate), `risultati/costi_minuto.csv`, serie
giornaliere, `VERIFICA.md` con le ambiguità chiuse **prima** del calcolo; il 2025-2026 solo come informazione, scritto «non pulito». I controlli delle
varianti 5 e 6 vanno scritti prima del verdetto.

## Chiarimenti del 21 dicembre, prima di ogni calcolo (domande della verifica in `AMBIGUITA.md`)
1. **Scarto misurato S_m**: vale la lettura (a), la più prudente: metà dell'ampiezza della barra di quel giorno, (massimo − minimo) / chiusura della barra / 2, senza sottrazioni; la frase sulla «mediana del mese precedente» è tolta. La lettura (b) (meno la mediana del mese prima, minimo zero) si riporta accanto solo come informazione, non entra nell'esame.
2. **M2**: per lo scarto misurato si usa l'ampiezza unita delle due barre, (massimo − minimo delle due) / chiusura dell'ultima / 2.
3. **Dati**: si scaricano anche le barre giornaliere grezze dei titoli e dei giorni tenuti (per dividendi e frazionamenti) e i titoli delle notti vicine che servono alla variante 6. Tutto gratuito, nella cartella della prova.
4. Le altre scelte scritte in `AMBIGUITA.md` (rendimento semplice, esame sulla serie del conto, barre con volume maggiore di zero, mezze giornate saltate, 800 $ per posizione a quote intere) valgono come scritte.
