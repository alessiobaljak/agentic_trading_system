# Prova 357: vendere allo scoperto chi passa dal mercato fuori borsa a una borsa vera

Scritta il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento è stato guardato: i dati sono serviti solo a contare i casi.
**Posto nella fila: in fondo.** I casi sono pochi (69 in nove anni) e il conto a mente non arriva allo SPY.

## Perché dovrebbe funzionare, e la fonte
* Dharan e Ikenberry, «The Long-Run Negative Drift of Post-Listing Stock Returns», Journal of Finance 50(5), 1995, pagine 1547-1574
  (riassunto: ideas.repec.org/a/bla/jfinan/v50y1995i5p1547-74.html). Dopo il passaggio all'American o al New York Stock Exchange i rendimenti sono
  in genere poveri; succede nelle società piccole, non nelle grandi; chi dirige chiede la quotazione quando le cose vanno bene, prima di un calo.
* Perché: la società sceglie il momento; al passaggio spesso emette azioni nuove; chi aveva comprato aspettando l'annuncio del passaggio vende
  quando la notizia è uscita; chi compra dopo compra un titolo reso visibile proprio al suo massimo.
* Contro, scritto per onestà: lo studio è sul 1962-1990; Kadlec e McConnell (1994, citati nella rassegna di McConnell sui cambi di borsa) non
  trovano cali dopo il passaggio al New York Stock Exchange negli anni ottanta. Non abbiamo trovato uno studio recente sui passaggi dal
  mercato fuori borsa, né video con regole precise (due ricerche su youtube.com il 2 gennaio 2027).
* Dato mai usato nella ricerca: il modulo 8-A12B della SEC (la domanda di registrazione per quotarsi in una borsa).
* Doppioni: cercati per radici (quotaz, listino, fuori borsa, trasferiment, matricol, sbarc) e per autori (Dharan, Ikenberry, McConnell,
  Sanger, Edelman). Parenti: azioni 7, 114, 292, 354 (quotazioni nuove). Domanda diversa: qui la società scambiava già da anni fuori borsa.

## Dati (gratuiti, provati il 2 gennaio 2027)
1. Indici trimestrali della SEC dal 2014: `https://www.sec.gov/Archives/edgar/full-index/AAAA/QTRn/master.gz` (il `robots.txt` non li vieta).
2. Simbolo di borsa: dati dei moduli 3, 4 e 5, `https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/AAAAqN_form345.zip`, tabella `SUBMISSION.tsv`.
3. L'ultimo bilancio annuale (10-K o 10-KT) depositato prima del modulo 8-A12B: solo il documento principale.
4. Barre giornaliere di Alpaca (`feed=sip`), chieste per il caso con `asof` = fine del mese del modulo più 45 giorni: grezze per i filtri e le quote,
   corrette per i rendimenti (`o_a`, `c_a` passati da `correggi()` di `ricerca/rettifiche.py`; i raggruppamenti sono frequenti: ogni salto oltre
   il 60% in un giorno si controlla contro l'elenco delle operazioni societarie). **Non si usa `barre_tutte.parquet` per scegliere i casi**:
   tiene solo chi ha avuto almeno due mesi di scambi, cioè guarda nel futuro.
5. IWM (copertura) e SPY (confronto): barre corrette; SPY con i dividendi di `ricerca/dati/SPY.csv`.

## I casi (il conteggio è fatto: script e file in `stock/ricerca/dati/p357/tmp/`)
Un caso è una società che, in quest'ordine, ha:
1. un modulo 8-A12B fra il 1/1/2016 e il 31/12/2024 (più moduli entro 90 giorni contano uno);
2. un 10-K o 10-Q depositato almeno 365 giorni prima di quel modulo;
3. un simbolo nei moduli 3, 4, 5 fra 30 giorni prima e 270 dopo (il più frequente; se non ce n'è, dai 540 giorni prima). Serve solo a riconoscere
   il titolo: dal vivo il simbolo è nell'avviso della borsa;
4. nessuna barra di Alpaca dal 2016 fino a 5 giorni prima del modulo, e la prima barra (giorno 1) fra 5 giorni prima e 45 dopo, non prima del 1/2/2016;
5. nel nome nessuna società veicolo (ACQUISITION, BLANK CHECK) e mai un modulo N-2 o N-54A (fondi e società di investimento);
6. alla chiusura del giorno 5: prezzo grezzo da 3 $ e mediana degli scambi dei giorni 1-5 da 1 milione di dollari;
7. nell'ultimo 10-K prima del modulo, una di queste scritte (senza badare alle maiuscole): OTCQB, OTCQX, OTC Pink, OTC Bulletin, pink sheets,
   oppure «quoted», «traded» o «trades» + «on the» o «in the» + «OTC» o «over».

Conteggio: 2.238 società con modulo e bilanci vecchi; 2.090 con un simbolo; 1.680 erano già in borsa; 346 quotazioni nuove; 120 con prezzo e
scambi; **69 casi**. Per anno del primo giorno: 2016: 4, 2017: 6, 2018: 7, 2019: 2, 2020: 8, 2021: 31, 2022: 8, 2023: 2, 2024: 1.
Con 2 milioni al giorno sarebbero 44; con prezzo da 5 $ 50.
**Minimo di casi** (aggiunto dalla sessione il 2 gennaio 2027, prima di ogni calcolo): 60 in tutto il 2016-2024 rifacendo il conteggio; sotto, la prova è non
misurabile e non si calcola nessun rendimento.

**Dieci casi letti** (frase del bilancio prima del modulo): ROAN (2018, OTCQB), FLUX (2020, OTCQB), LEXX (2021, OTCQX), WKSP (2021, OTCQB),
BTCY (2021, OTCQB), BTCS (2021, OTCQB), SMLR (2021, fuori borsa dopo essere uscito dal Nasdaq: è un ritorno, resta un caso), NTRB (2021, OTCQB),
NUTX (2022, OTC Pink), MCVT (2022, OTCQB). Dieci su dieci erano fuori borsa.

## Operazioni
* Segnale noto: alla chiusura del giorno 5 (modulo e bilancio sono già pubblici).
* Entrata: vendita allo scoperto all'asta d'apertura del giorno 6. Regola SEC 201: se la chiusura del giorno 5 è sotto del 10% o più quella del
  giorno 4, o l'apertura del giorno 6 è sotto del 10% o più la chiusura del giorno 5, il caso si salta.
* Uscita: ricompra all'asta di chiusura della 126ª seduta dopo l'entrata.
* Se il titolo smette di scambiare prima: ricompra all'ultima chiusura disponibile (fusione o uscita dalla borsa; per chi è venduto è prudente).
* Quote: ogni titolo 8% del conto, quote intere, al massimo 12 titoli insieme; se ci sono più casi che posti, prima quelli con più scambi nei
  giorni 1-5. Conto di partenza 10.000 $: chi costa più di 800 $ a quota si salta e si conta.
* Copertura: IWM comprato per lo stesso valore delle vendite. Il primo giorno di ogni mese tutte e due le gambe tornano al peso (8% per titolo,
  IWM pari alla somma). Venduto al massimo 96% e comprato 96%: dentro il 200%.
* Contanti fermi: interesse come in `ricerca/giudizio.py`.
* Spese (`stock/README.md`): asta senza scarto; 0,05% per lato nei ribilanciamenti dei titoli e 0,02% di IWM; prestito 3% l'anno sul valore vero;
  tasse di vendita; dividendi pagati sui venduti e incassati su IWM; margine e chiusure forzate controllati ogni giorno (sotto 5 $ conta il 100%).
* Accanto, solo come informazione: prestito zero, prestito 15%, e senza i titoli che oggi Alpaca non fa vendere allo scoperto.

## Versioni (3)
* **A, fissata**: come sopra, 126 sedute.
* B: 63 sedute.
* C: 252 sedute.

## Il conto a mente
Circa 7,7 casi l'anno x 8% del conto x 15 punti sotto l'IWM in sei mesi (ipotesi: lo studio vecchio trova meno) = circa 9 punti l'anno, meno
circa mezzo punto di prestito, più l'interesse sui contanti: **circa 11% in un anno medio, sotto lo SPY del 2016-2024**. Non ci arriva.

## Coerenza con l'esame
Senza borsa sotto (venduto il titolo, comprato IWM per la stessa somma): un anno in cui la borsa scende forte può chiudere in guadagno se le
società appena passate scendono più delle piccole. Ma in 2019, 2023 e 2024 i casi sono uno o due: l'anno dipende da un titolo solo.

## La lettura scritta prima
1. Criterio del proprietario: rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80, con `ricerca/prova_001/esame.py` (`contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Esame intero (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.
4. Segnale rimescolato, 1.000 giri: stesse date di entrata e uscita, al posto di ogni titolo uno a caso fra quelli di `barre_tutte.parquet` con prezzo
   da 3 $ e scambi nella stessa fascia (1-3, 3-10, oltre 10 milioni) nei 5 giorni prima, senza fondi e senza i titoli di prova della borsa.
   Il criterio 1 passa al massimo in 5 giri su 100.
Nessun modello stimato.

## Cosa serve nel 2025-2026 (solo se passa tutto e il revisore dice PASS)
Stesso codice: rende più dello SPY degli stessi giorni con discesa non peggiore, e la parte venduta meno l'IWM è in guadagno.

## Cosa la farebbe fallire
Pochi casi (t sotto 3 probabile), un anno deciso da un solo titolo, un balzo che chiude la posizione, prestito molto caro o titoli non
prestabili, il calo descritto nello studio non più presente.
