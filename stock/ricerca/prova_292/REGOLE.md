# Prova 292: le matricole grandi che i fondi indice devono comprare al quinto giorno (regole scritte prima, 31 dicembre 2026)

## Perché dovrebbe funzionare
Dal 2017 l'indice CRSP (seguito dai fondi indice di Vanguard) fa entrare una società appena quotata, se abbastanza grande e con abbastanza azioni libere, **dopo la chiusura del quinto giorno di borsa**. I fondi devono comprare a
quella data, qualunque sia il prezzo, e le azioni in circolazione sono poche. Chi compra prima e vende a loro nella chiusura del quinto giorno incassa la spinta. Dall'altra parte: il fondo indice, costretto.
Fonti: Chris Murray e Marco Sammon, «Primary Capital Market Transactions and Index Funds», Review of Asset Pricing Studies 16(2), 2026 (https://academic.oup.com/raps/article/16/2/163/8416725; bozza https://papers.ssrn.com/sol3/papers.cfm?abstract_id=4929872):
le matricole con ingresso rapido fanno meglio delle altre fino al giorno d'ingresso, poi restituiscono (letto il riassunto, non il testo intero: la misura va da 5 a 15 punti secondo la versione, e usa dati che il nostro periodo in parte contiene).
Criteri dell'indice (riassunti trovati in rete, la guida del 2018 non è stata letta per intero): capitalizzazione totale almeno pari alla soglia delle piccole CRSP, azioni libere almeno 10%, aggiunta dopo la chiusura del quinto giorno.

## Parenti (solo il nome) e domanda diversa
Prove 7 (quotazioni nuove vendute allo scoperto), 114 (fine del silenzio dopo la quotazione), 253 (chi entra nel Russell a giugno). Qui la domanda è un'altra: la spinta degli acquisti obbligati fra il primo e il quinto giorno.

## Dati e disponibilità (gratuiti; controllati il 31/12/2026 senza calcolare rendimenti)
- Prezzi giornalieri: `stock/ricerca/dati/barre_complete.parquet` (colonne col, simbolo, data, o_a, c_a, c_r, dollari); società con `attacca_serie()` di `stock/ricerca/serie_complete.py`; `o_a` e `c_a` passano da `correggi()` di `ricerca/rettifiche.py`.
  Serie nuove per anno (2016-2024): 266, 278, 320, 310, 439, 614, 202, 158, 148; con almeno 50 milioni $ scambiati il primo giorno: 82, 100, 131, 88, 170, 291, 46, 39, 53. Contengono anche cambi di simbolo e scorpori.
- Che sia una quotazione vera: prospetto finale 424B4 della stessa società nell'indice trimestrale della SEC (https://www.sec.gov/Archives/edgar/full-index/AAAA/QTRn/form.idx, raggiungibile: nel 2° trimestre 2019 sono 135 moduli 424B4).
- Azioni in circolazione dopo il collocamento: dal prospetto 424B4 stesso (frase «outstanding after this offering», somma delle classi); solo se non si legge, dal primo frontespizio di `dati/azioni_frontespizio.parquet` depositato entro 120 giorni (si dice quante volte).
- SPY da `dati/SPY.csv` (rendimento totale), IWM da Alpaca. SEC al massimo 1 richiesta ogni 2 secondi.

## Universo
Una quotazione vale se: la serie di prezzi comincia fra il 4/1/2016 e il 20/12/2024; la stessa società ha un 424B4 datato da 3 giorni prima a 2 giorni dopo il primo giorno di scambi; prima non ha mai depositato un 10-K o un 10-Q (così cadono
i collocamenti successivi); non è una società veicolo (nome con «Acquisition» o codice 6770), un fondo, un trust, né una ricevuta estera (chi deposita 20-F, F-1 o 40-F); azioni ordinarie; prezzo di chiusura del primo giorno almeno 5 $;
**capitalizzazione totale alla chiusura del primo giorno almeno 1 miliardo $** (approssimazione dichiarata della soglia CRSP: non si sposta dopo aver visto i risultati); scambi del primo giorno almeno 20 milioni $. Le società uscite dalla borsa restano.

## Segnale, entrata, uscita
- Segnale noto la sera del primo giorno di borsa (giorno 1): prezzo, azioni dal prospetto, scambi.
- **V1 (fissata)**: comprate all'apertura del giorno 2, vendute nell'asta di chiusura del giorno 5; vendita allo scoperto di IWM per lo stesso importo, stessi momenti.
- **V2**: come V1 ma comprate alla chiusura del giorno 2.
- **V3**: come V1 senza IWM.
- Il 2016 è prima della regola CRSP: la strategia applica la stessa regola meccanica anche lì; l'anno conta nell'esame come gli altri e si riporta a parte.
- Se il titolo è sospeso nel giorno 5, si vende alla prima chiusura successiva. Barre a volume zero buttate.

## Quote (conto di 10.000 $)
- V1, V2: ogni posizione 15% del conto, ma al massimo il 75% in tutto (se le posizioni insieme sono più di 5, 75%/n, contando quelle già aperte: le aperte non si toccano, le nuove prendono lo spazio rimasto diviso fra loro). Così anche con margine al 100% sulle matricole più il 30% sul corto il conto basta.
- V3: 20% per posizione, al massimo 100% in tutto. Il resto in contanti con gli interessi (`ricerca/contanti.py`).
- Azioni intere per le matricole (spesso non frazionabili nei primi giorni) e per IWM: si conta quante posizioni non si aprono con 10.000 $.

## Spese (`stock/README.md`)
Entrata all'apertura della matricola: 0,20% (più prudente dello 0,05% comune, perché il secondo giorno è agitato); aste di chiusura: 0 di scarto più 0,0043 $ per azione per lato; entrata V2 in asta di chiusura, stessa cosa. IWM 0,02% per lato quando fuori asta, prestito 3% l'anno e dividendi pagati; tassa SEC e FINRA sulle vendite. Nessun debito oltre il 100% di lunghi.

## Lettura scritta prima (su 2016-2024)
1. Criterio del proprietario: la versione fissata rende più dello SPY degli stessi giorni (totale, con dividendi) con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80: Sharpe sopra quello dello SPY, e serie differenza con lo sconto per le 3 versioni di questa prova.
3. Segnale rimescolato: 100 giri in cui l'etichetta «grande» è data a caso fra tutte le quotazioni vere dello stesso anno (stesso numero); il criterio 1 passa al massimo 5 volte su 100. Si riporta anche, solo come informazione, la media per evento delle grandi contro le piccole.
4. **Esame intero, obbligatorio**: `prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`, giudicato con `ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto almeno 3, probabilità almeno 0,80. Accanto: t e probabilità con i giorni efficaci mai sopra i veri, e gli anni col guadagno composto.

## Secondo periodo (2025-2026, solo se passa tutto e dopo il PASS del revisore)
Stesso codice. Passa se la versione fissata rende più dello SPY degli stessi giorni con discesa non superiore e il guadagno medio per evento, al netto delle spese e di IWM, è positivo. Nota: nel 2026 i criteri di ingresso di CRSP sono cambiati e altri indici hanno aggiunto ingressi rapidi; la regola di qui non cambia.

## Cosa la fa fallire
La spinta è già anticipata al primo giorno; il caso di ogni singola matricola (variazioni di 10-20% in tre giorni) copre l'effetto; 2022-2023 con poche quotazioni; 2016 senza regola; la soglia di 1 miliardo è lontana da quella vera dell'indice.
Probabilità di passare stimata: bassa (circa 0,10). Guadagno se riesce: alto (decine di eventi l'anno, qualche punto l'uno: può stare sopra lo SPY di molti punti).

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
Il segnale si decide la sera del giorno 1, quindi conta solo quello che era depositato entro quella sera. Le azioni in circolazione si leggono dal 424B4 se depositato entro il giorno 1; se è arrivato dopo, dall'ultimo S-1 o S-1/A depositato
prima (stessa frase). Il frontespizio dei 120 giorni dopo non si usa. Se il numero non si trova, l'evento resta fuori e si conta. Il 424B4 fino a 2 giorni dopo serve solo a riconoscere che è una quotazione vera. Nient'altro cambia.
