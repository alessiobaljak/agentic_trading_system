# Prova 252: comprare dopo il richiamo di un'obbligazione convertibile che obbliga a convertire (regole scritte prima, 30 dicembre 2026)

## Perché
Quando la società richiama una convertibile con l'azione ben sopra il prezzo di conversione, i possessori convertono: arrivano azioni nuove tutte insieme, chi non le vuole le vende subito e il prezzo scende per un
motivo di quantità, non di notizie; nel periodo di conversione recupera. Chi paga: chi ha fretta di vendere. Fonti: Mazzeo e Moore, «Liquidity costs and stock price response to convertible security calls», Journal of
Business 1992; Bechmann, «Price pressure versus signaling», studio sui richiami (research-api.cbs.dk/ws/files/59045036/7165.pdf); Fields e Moore 1995 (diritti di acquisto richiamati). Studi vecchi: molte convertibili di
oggi si regolano in contanti più azioni, e l'effetto può essere più debole.

Doppioni (solo nomi): parente 220 (fissazione del prezzo di una convertibile nuova). Domanda diversa: la **fine** della convertibile (richiamo), non l'emissione. «richiam», «conversion», «warrant»: nessuna prova.

## Dati (gratuiti)
* Eventi: ricerca a testo pieno della SEC (`efts.sec.gov`), moduli 8-K, frasi «notice of redemption» + «convertible» + «conversion rate», e «provisional redemption» + «convertible». Prova del 30 dicembre 2026: 150-330
  depositi l'anno alla prima frase (2016-2024; qualche richiesta fallita, da ripetere con attesa). I richiami veri sono **meno** dei depositi.
* Testo del deposito: prezzo di conversione (1.000 / tasso di conversione), data di rimborso, prezzo di rimborso.
* Società e prezzi: `legame.attacca()`; barre Alpaca passate da `correggi()`, senza le barre a volume zero; dividendi e SPY come in `stock/README.md`.

## Evento valido
1. La società (non il possessore) dà avviso di rimborso di una convertibile quotata o privata, con data di rimborso fra 10 e 90 giorni di calendario.
2. **Conversione forzata**: chiusura del giorno prima del deposito almeno 1,15 volte il prezzo di conversione. Se il prezzo di conversione non si ricava, l'evento si scarta e si conta.
3. Azioni ordinarie americane, chiusura almeno 5 $, scambio medio di 20 giorni almeno 2 milioni di $.
4. Un solo evento per società ogni 90 giorni (il primo).
Lo stesso programma legge tutti i testi; prima di ogni rendimento si controllano a mano 40 depositi presi a caso: se oltre 4 sono classificati male, si corregge il lettore e si ricontrolla su altri 40.

## Entrata, uscita, quote
* L'ora del segnale è quella di accettazione del deposito SEC. **Entrata all'asta di apertura della seconda seduta dopo il deposito.**
* Uscita all'asta di chiusura: V1 (**fissata**) nella seduta della data di rimborso, al massimo 40 sedute; V2 dopo 20 sedute.
* Conto 10.000 $. Fondo: tutto in SPY. Ogni evento aperto toglie il 10% del conto allo SPY e lo mette nell'azione, al massimo 5 eventi insieme (50%); con più di 5 si tengono i primi arrivati. Niente debito, niente corti.
* V1 e V2 si riportano anche «coperte» (stessi soldi, confronto azione meno SPY negli stessi giorni): solo informazione.
* Spese di `stock/README.md`: scarto 0,02% sulle 100 più scambiate (e su SPY), 0,05% sulle altre, 0 nelle aste più 0,0043 $ per azione per lato; tassa SEC e FINRA sulle vendite.

## Versioni
Due: V1 (fissata) e V2. `n_versioni=2`.

## Lettura scritta prima (tutte, sul 2016-2024, per V1)
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=2`).
3. Segnale rimescolato, 100 giri: a ogni evento vero si sostituisce, nella stessa data, un'azione a caso con le condizioni del punto 3 e un salto dei 6 mesi prima nello stesso quinto; il criterio del punto 1 passa al
   massimo in 5 giri. Accanto, informazione: quanti giri battono il guadagno di V1.
4. Esame intero (`giudizio.py`): al massimo un anno del 2016-2024 in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

Nota onesta scritta prima: con il conto quasi sempre in SPY, gli anni in cui lo SPY perde pesano sull'esame; la probabilità di passarlo tutto è bassa. Si calcola lo stesso.

## 2025-2026 (solo se 1-4 passano e il revisore scrive PASS)
Stesso codice: V1 rende più dello SPY degli stessi giorni con discesa non superiore. Si apre una volta.

## Cosa la fa fallire
Meno di 60 eventi validi (si calcola lo stesso ma si scrive «troppo pochi per giudicare»); guadagno che viene tutto da un anno (2020-2021) o da 5 eventi; effetto sparito dopo il 2020.

## Si consegna
`eventi.csv` (società, data e ora, prezzo di conversione, rapporto, data di rimborso, scarti per motivo), `varianti.csv`, `AMBIGUITA.md`, `RISULTATI.md`.
