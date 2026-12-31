# Prova 275: le società vicine per tecnologia (brevetti) arrivano prima, le altre seguono

Scritta dallo scout il 31 dicembre 2026, prima di ogni rendimento. Nessun risultato di altre prove visto.

## Perché dovrebbe funzionare
Lee, Sun, Wang e Zhang, «Technological links and predictable returns», Journal of Financial Economics 132 (2019), 76-96
(https://ideas.repec.org/a/eee/jfinec/v132y2019i3p76-96.html): il rendimento del mese delle società che brevettano nelle stesse classi prevede il
mese dopo della società, anche quando non sono dello stesso settore di borsa. Chi compra tardi: investitori e analisti che seguono il settore
ufficiale e non leggono le classi dei brevetti. Lo studio riporta, fra il decimo più alto e il più basso, circa 1,17% al mese a pesi uguali e 0,69% a
pesi di valore. È pubblicato dal 2019: ci si aspetta meno, e la parte comprata (l'unica nella versione fissata) è circa metà.
Stima dello scout: se riesce, 2-5 punti l'anno sopra lo SPY; probabilità di passare tutta la lettura circa 8%.
Parenti (solo nomi): 187, 214, 246, 269, 270, 274. Domanda diversa: il legame è la sovrapposizione delle classi dei brevetti.

## Dati e disponibilità
* Brevetti dell'ufficio americano (PatentsView), copia pubblica su Zenodo, record 15783125, CC BY 4.0, senza registrazione, fino al 31/12/2024
  (https://zenodo.org/records/15783125). Controllato il 31/12/2026: il file risponde. File: `g_patent.tsv.zip` (223 MB, data di concessione),
  `g_cpc_current.tsv.zip` (485 MB, classi), `g_assignee_disambiguated.tsv.zip` (347 MB, titolare). Si scaricano in `ricerca/dati/p275/` (al massimo
  1.200 MB), si riducono a una tabella (titolare, data, classe) dal 2011 e i file grezzi si cancellano.
* Prezzi: barre giornaliere Alpaca dal 2016 già in casa o scaricate, con `correggi()`; universo dei simboli da `simboli_noti()`; società della serie
  con `legame.attacca()`; volume zero buttato; FB/META contate una volta. SPY da `dati/SPY.csv` (rendimento totale).
* Legame titolare-società: nome del titolare «organizzazione» contro i nomi delle società depositati alla SEC (anche i nomi precedenti). Si
  normalizzano (maiuscole, senza punteggiatura e senza INC, CORP, CO, LTD, LLC, PLC, HOLDINGS, GROUP, THE, DE, /DE/) e si accetta **solo
  l'uguaglianza esatta**, niente somiglianze a occhio e niente correzioni a mano dopo aver visto rendimenti. Le controllate con nome diverso restano
  fuori: si dice quante società hanno brevetti per anno. **Cancello**: se in qualche anno del 2016-2024 le società legate fra le ammesse sono meno di
  250, la prova si ferma prima dei rendimenti.
* Limiti dichiarati: le classi sono quelle di oggi (file «current», riclassificazioni successive) e il titolare è quello ripulito nel 2024.

## Universo
Ultimo giorno di borsa di ogni mese: azioni ordinarie americane (niente fondi), chiusura grezza almeno 5 $, fra le 1.500 con il controvalore
mediano più alto nei 63 giorni precedenti, con almeno un brevetto concesso nei 60 mesi prima e legate come sopra.

## Segnale (noto alla chiusura dell'ultimo giorno del mese)
* Per la società i: vettore delle quote dei suoi brevetti concessi negli ultimi 60 mesi (fino a quel giorno) sulle classi CPC di 3 caratteri
  (tutte le classi scritte sul brevetto, ognuna contata una volta per brevetto; esclusa la sezione Y).
* Vicinanza i-j: coseno fra i due vettori.
* Segnale di i: media dei rendimenti totali del mese appena finito delle altre società j (j diversa da i), pesata con la vicinanza. Le j sono tutte
  quelle legate con prezzo almeno 5 $, anche fuori dalle 1.500.

## Entrata, uscita, quote, spese
Entrata e uscita all'apertura del primo giorno di borsa del mese dopo; si tiene un mese; conto di 10.000 $, frazioni ammesse sui lunghi.
Spese di `stock/README.md`: commissione 0, tasse SEC e FINRA sulle vendite, 0,0043 $ per azione per lato, scarto 0,02% per lato su SPY e le 100 più
scambiate e 0,05% sulle altre, dividendi, debito 6,75% sui lunghi oltre il 100%, prestito 3% sui corti (le difficili da prestare si escludono dai
corti), margini e chiusure forzate. Un titolo che sparisce esce all'ultimo prezzo con scambi.

## Versioni (tre)
* **V1, fissata**: comprato il quinto col segnale più alto, a pesi uguali, 100% del conto.
* V2: come V1 ma solo i primi 50.
* V3: SPY 100% più comprato il quinto alto (50%) e venduto il quinto basso (50%). Si dice quanti corti non si aprono con 10.000 $ (solo quote intere).

## Lettura scritta prima (tutta, sulla V1, 2016-2024; primo ingresso febbraio 2016)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con discesa massima non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (Sharpe sopra lo SPY; serie differenza con lo sconto): `prova_001/esame.py` con `contanti=`,
   `sharpe_versioni=`, `n_versioni=3`.
3. Segnale rimescolato: 100 giri (ogni mese i segnali si scambiano a caso fra le società ammesse); il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto almeno 3, probabilità almeno 0,80.

Accanto, solo come informazione: rendimento contro il paniere a pesi uguali di tutte le ammesse; V1 con le società dello stesso codice SIC a due
cifre tolte dalla media.

## Periodo chiuso (si apre solo dopo lettura, esame e PASS del revisore)
Stesso codice. Scelta fatta ora: i vettori dei brevetti restano **fermi al 31/12/2024** per tutto il 2025-2026 (nessuna registrazione).
Passa se rende più dello SPY con discesa non peggiore, Sharpe almeno metà di quello 2016-2024 e discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Effetto sparito dopo la pubblicazione; effetto solo nelle piccole o solo nel lato venduto; troppi titolari non legati; il guadagno è solo l'aver
comprato tecnologia (si vede dal confronto col paniere e dal rimescolato, che va letto accanto); spese del ricambio mensile.

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
Prezzi e società si prendono da `ricerca/serie_complete.py` (`barre()` e `attacca_serie()`), scritto oggi, al posto di `simboli_noti()` e `legame.attacca()`: stesso scopo, più
società coperte. Nient'altro cambia.
