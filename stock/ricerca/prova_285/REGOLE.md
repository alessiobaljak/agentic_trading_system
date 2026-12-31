# Prova 285: vendere le società arrivate in borsa con una società veicolo, dopo la fusione
Scritta il 31 dicembre 2026 prima di ogni calcolo. Contati solo i casi (`conta_casi.py`, `eventi_506.csv`), nessun rendimento. Solo dati fino al 31/12/2024.

## Perché dovrebbe funzionare
La società veicolo vende azioni a 10 $, ma dopo commissioni, quote gratuite del promotore, diritti e rimborsi a ogni azione resta molta meno cassa: la fusione parte
con un valore diluito che il prezzo sconta solo dopo, e intanto promotore e finanziatori possono vendere. Perde chi tiene l'azione dopo la fusione (spesso piccoli investitori).
Fonte: Klausner, Ohlrogge e Ruan, «A Sober Look at SPACs», Yale Journal on Regulation (2022): nelle fusioni 2019-giugno 2020 cassa netta per azione media 4,10 $,
mediana 5,70 $. https://law.stanford.edu/publications/a-sober-look-at-spacs-3 . Lo studio e il crollo del 2021-2022 sono noti: non è una scoperta, è una prova di un meccanismo.

## Parenti (solo nomi)
azioni 131 (società veicolo comprate sotto il deposito, prima della fusione), 7 (quotazioni nuove vendute), 138 (scadenza del blocco), 257 (chi ha poca cassa).
Domanda diversa: la diluizione dopo la fusione, con l'evento preso dal modulo della SEC.

## Dati (gratuiti)
* Eventi: 8-K con la voce 5.06 (la società smette di essere un guscio), ricerca a testo intero della SEC (dal 2001). Provato il 31/12/2026: società per anno 2016-2024
  69, 76, 68, 50, 71, 178, 96, 102, 60 (comprende fusioni inverse che non sono società veicolo).
* Si tiene solo chi nel testo di quel modulo o dei suoi allegati scrive «trust account» (noto al deposito).
* Prezzi: barre di Alpaca (senza chiavi nuove: quelle dell'ambiente già usate dalla ricerca, mai stampate), anche dei titoli usciti dalla borsa (`asof`), simbolo preso
  dal modulo o da quelli successivi di quei giorni; si buttano le barre a volume zero; `correggi()` per gli scorpori; frazionamenti e raggruppamenti dall'elenco vero.
  Nel file comune `barre_complete` i casi con prezzo da 5 $ e 1 milione di scambi sono pochi prima del 2020 (3, 6, 2, 7, poi 26, 101, 26, 3, 7): vanno scaricati
  **tutti** i simboli degli eventi e si scrive quanti non si trovano. Se più di 1 evento su 4 con la parola «trust account» resta senza prezzi, fermarsi.

## Universo e segnale
Ogni evento del punto sopra. Noto al deposito. Alla chiusura della quarta seduta dopo il deposito: prezzo vero da 5 $ e mediana dei dollari scambiati nelle 5 sedute
dal deposito da 1 milione. Chi non li ha è scartato per sempre.

## Operazioni
* Base: 100% SPY sempre.
* Vendita allo scoperto all'asta d'apertura della **quinta seduta** dopo il deposito (depositi dopo le 16: si conta dalla seduta dopo). Tenuta 252 sedute, poi ricomprata
  in chiusura; se esce dalla borsa prima, all'ultimo prezzo vero (offerta in contanti: il prezzo dell'offerta).
* Ogni titolo il 3% del conto, al massimo 40% in tutto; a posto pieno i nuovi si saltano (in ordine di data; nello stesso giorno i più scambiati). Se un titolo supera
  il 6% del conto alla chiusura, si riporta al 3% il giorno dopo. Quote intere. Margine di `stock/README.md`, chiusura forzata compresa.
* Copertura: comprato IWM per lo stesso valore dei corti, ribilanciato l'ultima seduta del mese e a ogni entrata o uscita.

## Spese
Quelle di `stock/README.md` (aste con 0,0043 $ per azione per lato; 0,05% fuori asta, 0,02% su IWM e SPY; tasse; 6,75% sui lunghi oltre il 100%; dividendi).
Prestito: 3% l'anno nel conto comune, **e il criterio deve passare anche con il 20% l'anno**, perché questi titoli spesso sono difficili da prestare.
Accanto, fuori dal criterio: 0% e 50%. Sul passato non si sa quali fossero prestabili: prima di un eventuale paper si conta sui casi di oggi la quota prestabile.

## Versioni (tre, tutte riportate)
* **V1, quella che decide**: come sopra.
* V2: tenuta 126 sedute.
* V3: tetto totale 20% e 2% per titolo.

## Lettura, scritta prima
Periodo 2016-2024 (negli anni con pochi casi resta quasi solo SPY: è voluto). Tutte insieme:
1. V1 rende più dello SPY (totale) degli stessi giorni con discesa massima non peggiore, con prestito 3% **e** 20%;
2. le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`);
3. segnale rimescolato, 100 giri: stessi giorni di entrata e uscita e stessi pesi, ma titoli a caso fra quelli non usciti da un guscio, con prezzo da 5 $ e scambi fra
   1 e 50 milioni alla chiusura della vigilia: il criterio 1 passa al massimo in 5 giri su 100;
4. esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi (contato anche composto), t robusto da 3, probabilità da 0,80.

## 2025-2026 (solo dopo esame e PASS del revisore)
Stesso codice: più dello SPY con discesa non peggiore, parte aggiunta positiva, anche con prestito al 20%.

## Cosa la farebbe fallire
Le corse al rialzo di titoli molto venduti (2020-2021); prestito introvabile o carissimo; il guadagno tutto nel 2021-2022; 2018 e 2022 dello SPY non compensati
(al massimo un anno in perdita); poche fusioni dal 2023.

## Stima (non misurata)
Se regge: 2-6 punti l'anno sopra lo SPY, quasi tutti nel 2021-2024, e guadagna anche con la borsa in discesa. Probabilità di passare tutto: circa 0,10-0,15.
