# Prova 358. Vendere allo scoperto quando i fondi di capitale di rischio consegnano le azioni ai loro soci

Scritte il 2 gennaio 2027, prima di ogni rendimento. Priorità: **in fondo alla fila** (il conto a mente, sotto, non arriva allo SPY).

## Perché dovrebbe funzionare
Un fondo che ha finanziato una società prima della quotazione a un certo punto non vende: consegna le azioni ai suoi soci (fondi pensione, università, fondazioni). Molti non le vogliono e le vendono, senza guardare il prezzo; il gestore
del fondo sceglie il momento, di solito dopo una salita, e sa più del mercato. Chi paga: i soci che vendono tutti insieme e chi tiene il titolo. La vendita allo scoperto del fondo non si vede prima: si vede il modulo 4, di norma due giorni dopo.

Fonti:
* P. Gompers e J. Lerner, «Venture Capital Distributions: Short-Run and Long-Run Reactions», Journal of Finance 53, 1998 (731 consegne, 1983-1993): scarto dal mercato -2,0% nei giorni 0-3, quasi fermo fino al giorno 20, poi altra discesa fino al giorno 100.
* M. Gahng, «Cash or Stock? Agency Frictions in Venture Capital Distributions», bozza del 27 gennaio 2026 (3.970 consegne, 2012-2023, dati privati): circa -3% il primo giorno, **poi il prezzo si assesta**; l'alfa dei 12 mesi dopo è appena negativa e non distinguibile da zero.

Detto chiaro: lo studio più recente dice che il grosso della discesa è il primo giorno, prima che noi possiamo entrare. La prova chiede se resta qualcosa dopo il deposito del modulo.

Parenti (solo i nomi, domanda diversa): 138 (scadenza del blocco dopo la quotazione), 190 e 226 (un grande socio vende un blocco), 324 (azioni che diventano vendibili, avviso EFFECT), 24 e 128 (acquisti dei dirigenti, moduli 4). Qui l'evento è la consegna in natura ai soci di un fondo, codice J del modulo 4, non usata da nessuna prova trovata.

## Dati
* «Insider Transactions Data Sets» della SEC (moduli 3, 4, 5), un archivio a trimestre, 8-15 MB, libero: `https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/AAAAqN_form345.zip`. Provato il 2 gennaio 2027 con 16 trimestri (2016, 2019, 2021, 2023); il `robots.txt` non lo vieta.
  Tabelle: SUBMISSION, REPORTINGOWNER, NONDERIV_TRANS, FOOTNOTES. Servono i trimestri 2016q1-2024q4.
* Prezzi: `stock/ricerca/dati/barre_tutte.parquet` e `legame_tutte.parquet` (società per numero SEC e giorno, mai dal simbolo); `o_a` e `c_a` passano da `correggi()` di `rettifiche.py`. IWM e SPY con i dividendi. Il ricercatore controlla se i prezzi corretti comprendono i dividendi: il venduto li paga.
* Il codice del conteggio è in `stock/ricerca/dati/p358/tmp/conta2.py` (con `scarica.py`): dà i casi elencati qui sotto.

## Segnale (noto la sera del giorno di deposito F)
Dai moduli di tipo 4 con righe di codice J (azioni non derivate):
1. almeno una nota del modulo contiene «distribut», «partners» o «members», e uno fra «pro rata», «pro-rata», «no consideration», «without consideration», «without payment», «in-kind», «in kind»; nessuna di quelle note contiene «charit», «donat», «family», «estate planning», «trust for»;
2. almeno un dichiarante è un ente (nome con LP, LLC, Fund, Partners, Capital, Venture, Invest, Holdings, Associates, Equity, Ltd, Limited, Management, GP, Co, Inc); almeno una riga J è in uscita;
3. F meno il giorno dell'operazione fra 0 e 10 giorni;
4. righe uguali (società, giorno, quote, verso) in moduli diversi contano una volta; quote consegnate = uscite J meno entrate J della società con lo stesso giorno di deposito, e devono essere positive;
5. un caso per società ogni 7 giorni di calendario (vale il primo);
6. serie con almeno 40 sedute con scambi prima di F (ultime 60), l'ultima non più vecchia di 10 giorni; con più classi, la più scambiata;
7. chiusura grezza del giorno prima di F almeno 5 $; mediana dei dollari scambiati (60 sedute) almeno 2 milioni;
8. **rapporto** = quote consegnate / mediana delle azioni scambiate al giorno (`dollari / c_r`) almeno 1.

## Entrata, uscita, quote, spese
* Entrata: vendita allo scoperto all'apertura della prima seduta dopo F. Si salta se la chiusura dell'ultima seduta era giù del 10% o più sulla precedente (regola SEC 201).
* Uscita: alla chiusura della seduta fissata dalla versione (la prima seduta conta 1). Società comprata o uscita dalla borsa: ultimo prezzo disponibile.
* Una sola posizione per società: le consegne successive si ignorano finché è aperta. Posti pieni: il caso si salta; nello stesso giorno prima il rapporto più alto. Nessun arresto in perdita.
* Copertura: IWM comprato per lo stesso valore dei venduti, riportato al valore a fine di ogni settimana; la prima seduta di ogni mese ogni venduto torna al peso scritto e IWM alla somma.
* Quote intere sui venduti (10.000 $). Nel conteggio nessun caso ha prezzo sopra 500 $ e uno solo sopra 250 $.
* Spese di `stock/README.md`: 0,02% per lato su IWM, SPY e le 100 azioni più scambiate, 0,05% sulle altre; prestito 3% all'anno sul valore vero (accanto, solo informazione: 0% e 15%, e senza i titoli oggi non facili da prestare); dividendi pagati sui venduti; tasse SEC e FINRA sulle vendite; interessi sui contanti come da metodo; il ricavato dei venduti non riduce il debito.

## Versioni (tre; fissata la A)
| | Tenuta | Posti | Borsa sotto |
|---|---|---|---|
| **A (fissata)** | 63 sedute | 20 da 5% | nessuna: venduti più IWM |
| B | 20 sedute | 10 da 10% | nessuna: venduti più IWM |
| C | 63 sedute | 20 da 2,5% | SPY 100% più la coppia (al massimo 50% venduto e 50% IWM: 200% in tutto) |

## Casi contati (non stimati), con tutti i filtri
| Anno | Casi | Società | Aperture in A | Posti medi occupati in A (su 20) |
|---|---|---|---|---|
| 2016 (la serie dei prezzi parte nel 2016: da marzo) | 54 | 36 | 43 | 11 |
| 2019 | 64 | 44 | 52 | 13 |
| 2021 | 144 | 92 | 72 | 18 |
| 2023 | 57 | 30 | 46 | 12 |

La B apre 51-94 posizioni l'anno con 4-8 posti occupati su 10. Venti casi letti a mano (dieci con soglia 0,5 e filtri prima dell'esclusione di «charit/family», dieci con i filtri finali): 19 sono consegne ai soci; uno era destinata a beneficenza (ora escluso da «charit»).
Fra i casi possono restare consegne di fondi di acquisizione o di società familiari in forma di società a responsabilità limitata: stesso meccanismo, si lasciano.

**Minimo di casi**: almeno 350 aperture della A nel 2016-2024 e almeno 25 in ogni anno dal 2017. Sotto, l'esito è «casi insufficienti», non «passa».

## Conto a mente e coerenza con l'esame
* A: circa 55 aperture l'anno, 13 posti occupati su 20 (65% del conto venduto). Se dopo l'entrata resta l'1% per caso (Gahng): 0,65 x 4 giri x 1% = 2,6% l'anno; se resta il 3% (Gompers e Lerner): 7,8%. Meno prestito (0,65 x 3% = 2%) e scarti (0,4%): **fra 0 e 5% l'anno, più gli interessi**. Non arriva allo SPY in un anno medio.
  Probabilità mia che passi l'esame intero: circa 3 su 100. Quello che vale: guadagna, se guadagna, senza dipendere dalla borsa che sale (utile eventualmente al conto insieme).
* Anno di borsa in forte discesa: la A non ha borsa sotto; le società quotate da poco di solito scendono più delle altre piccole, quindi può chiudere in guadagno. La C no: resta fra le altre versioni.

## Lettura, scritta prima
La A passa solo se, sul 2016-2024, tutte insieme:
1. rende più dello SPY degli stessi giorni con una discesa non peggiore;
2. le due probabilità di battere lo SPY sono almeno 0,80 (`stock/README.md`; `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` e `n_versioni=` delle sole tre versioni di questa prova);
3. **esame intero** con `stock/ricerca/giudizio.py`: nessun anno del 2016-2024 in perdita (guadagno oltre gli interessi sui contanti), t robusto almeno 3, probabilità almeno 0,80;
4. **segnale rimescolato**: 200 giri; ogni caso è sostituito, allo stesso giorno F, da una società a caso che passa i filtri 6 e 7, quotata da non più di 5 anni (prima barra; nel 2016-2020 la prima barra del 2016 non conta come quotazione: si usa la data del primo 424B4 o, se manca, la società resta fuori dal sorteggio) e non venduta in quel momento; stessa tenuta e stessi posti. Il criterio del punto 1 passa al massimo in 5 giri su 100. In più si riporta di quanto la A batte la mediana dei giri: se non la batte, l'effetto è solo quello delle società quotate da poco.

Si riporta accanto, senza che decida: lo scarto da IWM per caso nelle sedute 1-5, 6-20, 21-63 dopo l'entrata, e i mesi in guadagno su cento.

## Secondo periodo (2025-2026)
Si apre solo se passa tutto e il revisore dà PASS: una volta, stesso codice, versione A. Passa se rende più dello SPY degli stessi giorni con una discesa non superiore, con netto positivo.

## Cosa la farebbe fallire
Un anno in perdita (in particolare il 2020 e il 2021, quando le quotazioni nuove sono salite molto e le perdite sui venduti non hanno tetto); la discesa tutta consumata il primo giorno; il prestito più caro del 3% sulle società appena consegnate; pochi casi negli anni senza quotazioni.
