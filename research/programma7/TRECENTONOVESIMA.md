# Prova 309 — i compagni di notizia: dopo la scossa di una moneta, le monete citate con lei si muovono al contrario (idea 337)

Regole scritte da strategy-scout il 29 dicembre 2026 (giro delle 08:17), rilette e adottate dalla sessione principale **prima di ogni calcolo di rendimento della strategia**. È la prima scritta con la regola di pietra: lo scout non ha visto risultati di altre prove.
La esegue strategy-researcher; il giudizio su ciò che passa lo dà backtest-auditor. Chi calcola non apre risultati di altre prove.

## La fonte e il perché
Schwenkler e Zheng, «News-driven peer co-movement in crypto markets», Journal of Corporate Finance 93, 2025 (SSRN 3572471): quando una
moneta ha una scossa grande e sua, le monete citate con lei nelle notizie hanno rendimenti anomali di segno opposto, soprattutto le
piccole, con un recupero che dura settimane. Chi paga: chi legge la notizia e sposta soldi tra monete che considera rivali, più di
quanto serva. Domanda nuova rispetto alle parenti (prova 138, 145, 181, 143): conta **chi è citato insieme a chi**, non quanto si
parla di una moneta, né la somiglianza delle descrizioni, né il settore.

Dello studio ho letto solo i riassunti (il testo intero non era raggiungibile): **soglie, finestre e tenuta qui sotto sono mie**, fisse.

## I dati
* Prezzi, volumi e funding: `research.src.vault.pannello_sviluppo` (fino al 31 dicembre 2024).
* Notizie: l'archivio CoinDesk Data 2019-2025 già usato dalla prova 138, con lo stesso abbinamento articolo-moneta. Si leggono solo
  gli articoli pubblicati entro il 31 dicembre 2024 (`controlla_serie` sulle serie finali). Va scritto nel risultato se le etichette
  delle monete sono quelle della pubblicazione o sono state aggiunte dopo.

## Universo
Ogni giorno le 100 monete con il volume mediano in dollari più alto dei 30 giorni prima, con almeno 90 giorni di prezzi, senza
stablecoin e contratti che non sono monete. Bitcoin ed Ether non sono mai «compagne» (servono da copertura).

## Il segnale
1. **Scossa**: rendimento logaritmico del giorno meno la mediana dell'universo; in valore assoluto almeno 2,5 volte la sua deviazione
   standard dei 90 giorni prima **e** almeno 0,10. La moneta scossa sta nell'universo.
2. **Compagna**: moneta dell'universo citata insieme alla scossa in almeno 2 articoli nei 90 giorni **prima** del giorno della scossa
   (quel giorno escluso). Si saltano gli articoli che citano più di 5 monete (riassunti del mercato). Una compagna che ha avuto una
   scossa sua nello stesso giorno è esclusa.
3. Ogni lunedì si guardano le scosse dal lunedì al domenica precedenti. Punteggio di una compagna = numero di scosse in giù delle sue
   collegate meno numero di scosse in su. Positivo: comprata. Negativo: venduta. Zero: fuori.

## Le varianti (tre, fisse, tutte riportate)
* **A** (la principale, neutra): comprate e vendute, metà capitale per lato, pesi uguali dentro il lato.
* **B**: solo il lato comprato (dopo i crolli delle collegate), pesi uguali a tutto il capitale meno la metà, con vendita di Bitcoin
  per lo stesso valore.
* **C**: solo il lato venduto (dopo le impennate delle collegate), metà capitale, con acquisto di Bitcoin per lo stesso valore.

B e C servono a sapere quale dei due lati regge: la moneta di copertura è la stessa e il capitale lordo è 1 in tutte e tre.

## Esecuzione e costi
* Entrata all'apertura del lunedì (ore 00:00 UTC) dopo la settimana del segnale.
* Ogni gruppo settimanale si tiene 4 settimane; il portafoglio è la media dei 4 gruppi aperti (ogni gruppo un quarto).
* Un lato senza monete in un gruppo resta in contanti, insieme alla sua metà di copertura. Peso massimo per moneta: 10% del capitale.
* Leva 1 (lordo al massimo 1). Commissione 0,05% a mercato per lato; scarto 0,01% su BTC, ETH e SOL, 0,02% sulle altre; funding vero.
* Moneta tolta dal listino: si chiude all'ultimo prezzo disponibile.

## Periodo
Dal 4 gennaio 2021 al 31 dicembre 2024. Il 2025-2026 resta chiuso: si apre solo dopo esame e revisione superati, stesso codice.

## Controlli prima dei rendimenti (solo conteggi)
* Scosse per anno e segno (conteggio di controllo dello scout, sui soli prezzi: in su 946 / 447 / 500 / 621; in giù 57 / 99 / 57 / 73
  nel 2021 / 2022 / 2023 / 2024).
* Per ogni anno: settimane con almeno 5 compagne comprate e 5 vendute; numero medio di compagne per scossa. **Non contato dallo
  scout.** Pochi casi si scrivono e la prova si calcola lo stesso; si ferma solo se l'archivio non permette l'abbinamento.

**Tolto dalla sessione principale prima del calcolo** (regola di pietra, `research/VAULT.md`): il confronto con F5. Questa prova si giudica da sola; se passa, la somiglianza con le strategie in corso la guarda il revisore, dopo.

## L'esame
`research/programma6/asticella.py`, verdetto `esame(nuove, candidate)["candidate"][nome]["in_vigore"]`: netto positivo, ogni anno
positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie. La regola di prima si scrive accanto, non ufficiale.

## Cosa si consegna
Codice `trecentonovesima.py`, risultati `RISULTATI_TRECENTONOVESIMA.md` (le tre varianti, anno per anno, netto, t, probabilità,
ricambio, costi, funding e i conteggi), righe in `research/trials/` per tutte e tre.

## Il periodo chiuso (criterio scritto prima)
Solo se una variante passa l'esame e la revisione sul 2021-2024: stesso codice sul 2025-2026, una volta sola. Passa con netto positivo, Sharpe almeno la metà di quello dello sviluppo e discesa non oltre 1,5 volte. Solo allora il paper.

## Chiuso prima del calcolo (29 dicembre 2026; verifica in `verifica_trecentonovesima.md`, nessun rendimento guardato)
Le scelte proposte dalla verifica sono accettate. Le domande:
* **A, un lato vuoto in un gruppo**: l'intero gruppo va in contanti, così A resta neutra.
* **Cancello**: almeno 26 settimane l'anno con 5 monete sul lato richiesto. Dai conteggi A (0 / 1 / 1 / 9) e B (0 / 4 / 4 / 9) **non sono giudicabili**: si calcolano e si riportano, senza verdetto. Si giudica solo **C** (52 / 50 / 41 / 52).
* **Buchi del pannello** (26-28 febbraio e 1-2 aprile 2022, backlog P60 e P65): si calcola con il pannello com'è; in quei giorni non nascono scosse; si dichiara.
* **«Più di 5 monete»**: alla lettera (l'archivio taglia l'elenco a 5 voci, quindi quasi non scarta nulla); si dichiara.
* Il 34% dell'universo non è mai citato: l'abbinamento è possibile lo stesso; si dichiara.
* **Riserva sulle etichette**: l'archivio è stato riscritto fra dicembre 2024 e febbraio 2025, quindi non si può dimostrare che le etichette delle monete siano quelle di allora. Se C passa, il revisore lo controlla prima di ogni altro passo.
* Ultimo ingresso il 23 dicembre 2024; primi gruppi a un quarto; quattro gruppi compensati, costi sul netto; tetto del 10% senza ridistribuire, Bitcoin esente.
