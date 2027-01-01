# Prova 344: la regola sul VIX con la quantità decisa dalla variabilità (regole scritte prima del calcolo, 1° gennaio 2027)

Miglioramento della prova 34 (la regola sul VIX, sul demo). Scritta da chi migliora le strategie (strategy-improver). La variante entra **accanto** all'originale, mai al suo posto.
Nessun rendimento della variante è stato calcolato. **Detto onestamente**: chi scrive ha visto gli anni e i risultati dell'originale (è un miglioramento, non può essere altrimenti). La scelta qui sotto viene dagli studi, non da quegli anni.

## Che cosa cambia e perché
L'originale tiene lo SPY con tutta la cassa quando il premio è positivo, altrimenti niente. **Cambia solo quanto**: più quota quando lo SPY si muove poco, meno quando si muove molto.
Perché: chi compra assicurazione paga un premio, e chi tiene lo SPY è pagato per quel rischio (Bollerslev, Tauchen e Zhou 2009). Chi investe dovrebbe tenere una quota proporzionale al guadagno atteso diviso il rischio al quadrato (Merton 1980, da ricontrollare).
La variabilità alta dura per settimane ma non porta un guadagno atteso più alto in proporzione: a variabilità alta conviene tenere meno, a variabilità bassa di più (Moreira e Muir 2017, «Volatility-Managed Portfolios», Journal of Finance).
Dubbio noto: Cederburg, O'Doherty, Wang e Yan 2020 trovano che fuori dal campione la dose per variabilità spesso non migliora (Journal of Financial Economics, da ricontrollare).

## Parenti (controllati solo per nome)
34 (originale), 36, 40, 41, 42 (premio della varianza: cambiano segnale o rifugio), 60 (SPY sempre dentro, quota dalla variabilità), 118 e 119 (leva sulle serie; la 119 ha provato la 34 a leva **fissa**), 121 (stop e fondi a leva sulla 34).
Domanda diversa: la quota che cambia con la variabilità **dentro** i giorni in cui il segnale della 34 è acceso.

## Dati (tutti in casa, nessuna richiesta)
`ricerca/dati/SPY.csv` (`Adj Close` per rendimenti e variabilità, `Close` per contare le quote), `ricerca/dati/p34_yahoo_VIX.csv`, contanti di `ricerca/contanti.py`. Solo fino al 31/12/2024.

## Segnale (noto alla chiusura di t)
* r = rendimenti giornalieri semplici dello SPY. V(t) = (deviazione standard, n−1, degli ultimi 10 r fino a t compreso × √252 × 100)². PV(t) = VIX(t)² − V(t). Identico all'originale.
* M(t) = mediana di V sui 252 giorni di borsa da t−252 a t−1 (la «variabilità normale» dell'ultimo anno, solo passato).
* Quota q(t) = 0 se PV(t) ≤ 0; altrimenti il minore fra il tetto C e M(t) / V(t). Se V(t) = 0, q = C. Nessun numero stimato sui risultati.

## Entrata, uscita, quote
* Ordine all'asta di chiusura di t+1 (come l'originale); la posizione guadagna dalla chiusura di t+1 a quella di t+2.
* Si manda un ordine solo se la quota passa da zero a positiva o viceversa, oppure se q(t) dista almeno 0,10 dalla quota oggi in mano (valore SPY diviso valore del conto alla chiusura di t).
* Conto 10.000 $, quote intere: numero = parte intera di q(t) × conto(t) / `Close`(t). Nessuna vendita allo scoperto. Si riporta la quota davvero investita (media e massima) e quante volte il tetto è toccato.
* Quota massima 1,5: sotto il 200% di Alpaca. Margine dei fondi 30%: si controlla ogni giorno come in `stock/README.md`.

## Spese (`stock/README.md`), uguali per variante e originale
Asta senza scarto; 0,0043 $ per azione per lato; tassa SEC 20,60 $ per milione venduto; tassa FINRA 0,000166 $ per azione venduta; debito 6,75% l'anno su 360 giorni di calendario sulla parte oltre il 100% del conto;
dividendi dentro `Adj Close`; i soldi non investiti rendono i buoni del Tesoro a 3 mesi. Accanto, solo come informazione: 0,02% di scarto per lato, e soldi fermi a zero.

## Versioni (3, tutte in `varianti.csv`)
1. **V1, fissata**: tetto C = 1,5.
2. V2: tetto C = 2,0 (se dopo un calo la quota supera il 200% all'apertura di un ordine, si riporta al 200%).
3. V3: tetto C = 1,0 (senza debito: solo riduce).
Nessun altro numero si cambia (10 giorni, 252, 0,10 restano). Periodo 4 gennaio 2016 – 31 dicembre 2024 (i giorni prima servono solo a M e V). Accanto, solo come informazione: 2008-2015 con le stesse regole.

## Gli originali di confronto (stesso programma, stesse spese)
* **O**: la regola della 34 com'è (quota 1 quando PV > 0, nessun ritocco finché resta dentro).
* **Ok**: la regola della 34 con quota fissa k al posto di 1, dove k = (quota media in mano di V1 su tutti i giorni) / (quota media di O su tutti i giorni). Serve a separare l'effetto della dose da quello di avere più o meno borsa.

## Lettura scritta prima (per V1, tutte insieme)
1. Rende più dello SPY degli stessi giorni (composto l'anno) con discesa peggiore non superiore.
2. Due probabilità contro lo SPY almeno 0,80: Sharpe oltre i contanti sopra quello dello SPY (`prova_001/esame.py`), e serie differenza V1 − SPY con lo sconto per 3 versioni (`stock/README.md`).
3. **Meglio dell'originale**: (a) rende più di O; (b) Sharpe oltre i contanti più alto di O; (c) rende più di Ok con discesa peggiore non superiore a quella di Ok; (d) non ha più anni in perdita di O.
4. Segnale rimescolato: tutta la serie q spostata in cerchio di almeno 63 giorni, 1.000 giri, seme 344; il punto 1 passa al massimo in 50 giri.
5. Dose rimescolata: i giorni accesi restano, le sole quote dei giorni accesi si spostano in cerchio fra loro, 1.000 giri, seme 344; lo Sharpe vero di V1 supera almeno 950 giri. Se fallisce, la dose non aggiunge niente.

## Esame intero, obbligatorio
`prova_001/esame.py` con `confronto=` SPY, `contanti=`, `sharpe_versioni=` (le tre), `n_versioni=3`, giudizio di `ricerca/giudizio.py`: **nessun anno del 2016-2024 in perdita** oltre gli interessi, t robusto da 3, probabilità da 0,80.
Accanto: anni contati col guadagno composto, t e probabilità con i giorni efficaci mai sopra i veri, mesi in guadagno su cento (V1, O, SPY; mesi con almeno 10 sedute).

## Coerenza con l'esame e conto a mente
* Anno di borsa in forte calo: V1 è fuori quando il premio è negativo e tiene poco quando la variabilità è alta; il resto è in contanti. Può chiudere in guadagno solo se i tratti calmi coprono le perdite: non è garantito.
* Per rendere più dello SPY: l'originale è già circa 16% l'anno contro 13,8% (2016-2026, `paper/CONFRONTO_SPY.md`). M(t)/V(t) vale 1 in una giornata di variabilità normale, di più nei tratti calmi (che sono i più frequenti): quota media attesa non sotto quella dell'originale.
  Lo studio riporta circa 5 punti l'anno in più a pari rischio sul mercato intero (a memoria, da ricontrollare); qui atteso **+1/+4 punti l'anno** sull'originale, **stima non misurata**. Spese: pochi centesimi per ordine; il debito pesa al massimo 3,4% l'anno sui soli giorni oltre il 100%.

## 2025-2026
Si apre una volta, solo se passano lettura, esame e revisore. Passa se V1 rende più dello SPY con discesa non peggiore **e** più di Ok (k fissato sul 2016-2024).
**Non è un periodo pulito**: il 2025-2026 dell'originale è già stato aperto (`prova_034/CHIUSO_2025_2026.md`). Lo si scrive nel registro.

## Cosa la farebbe fallire
Un crollo improvviso che parte da una variabilità molto bassa (quota al tetto proprio lì); il debito al 6,75%; la dose per variabilità che fuori dal campione non regge; la finestra di 10 giorni, che nell'originale è un punto molto favorevole (`revisioni/2026-12-13-prova034.md`).
Se passa il punto 1 ma non il 3 o il 5, è solo l'originale con più leva: non entra.
