# Prova 191 bis: la salita prima della decisione dell'agenzia dei farmaci, senza il nome del farmaco. Risultati

## Riepilogo
**NON ESEGUITA: ferma ai controlli. La famiglia si chiude** (regole: «se uno fallisce ci si ferma, e la famiglia si chiude: niente terzo tentativo»).
Fallisce il controllo sui **rinvii: 21 giusti su 25 (84%, serve 90%)**. Gli altri controlli passano. **Nessun rendimento è stato calcolato** (né qui né nella 191):
niente tabella delle versioni, SPY, operazioni, rimescolati né condizioni 1-5. Il periodo chiuso non si apre.
Sull'idea (la salita prima della decisione) i dati non dicono niente: non è stata provata né in un senso né nell'altro.

## La prova come è scritta
Regole: `REGOLE_BIS.md` sopra `REGOLE.md` e `AMBIGUITA.md`; punti nuovi in `AMBIGUITA_BIS.md` (13, scritti prima dei controlli). Decisione = società + data annunciata;
rinvio solo se (a) annunciato prima della data vecchia, (b) 75-110 giorni dopo, (c) parola di rinvio entro 400 caratteri, (d) nessun documento successivo cita ancora la vecchia.
Sviluppo 2017-2024; scala: eventi, conto giornaliero.

## Controlli (letti da me, cioè da chi ha scritto il programma)

| Controllo | Esito | Soglia | Passa |
|---|---|---|---|
| 1. 50 decisioni a caso (seme 1911): società, data, vera data di decisione | 47 su 50 (94%) | 47 | sì, al limite |
| 2a. Rinvii uniti, 25 a caso su 65 | **21 su 25 (84%)** | 90% | **no** |
| 2b. 25 coppie tenute separate (distanti meno di 200 giorni, 563 possibili) | 23 su 25 (92%) | 90% | sì |
| 3. Copertura con prezzo | 705 su 730 (96,6%) | 85% | sì |
| 3. Almeno 40 decisioni nell'universo ogni anno 2017-2024 | minimo 46 | 40 | sì |
| 3. Nessuna entrata prima dell'accettazione, niente dal 2025 | 721 entrate controllate | tutte | sì |

Righe e motivi: `risultati_bis/campione50_giudizi.csv`, `campione_rinvii_giudizi.csv`, `campione_coppie_giudizi.csv`.

* **Errori del controllo 1** (3): la parola «PDUFA» in contratti o clausole di finanziamento dà una data che non è una decisione (Agile, Acer, Cooper).
* **Errori dei rinvii** (4): due farmaci diversi della stessa società presi per un rinvio (Merck, Neos, Valeant, Bristol), con la seconda data a circa tre mesi dalla prima e una parola come
  «extended-release», «extended wear», «extend durability» vicina. La condizione (c), applicata alla lettera, non distingue questi usi.
* **Errori delle coppie** (2): due rinvii veri non uniti perché di uno e due mesi, fuori dai 75-110 giorni (Eagle, Bivigam).

Per anno (`risultati_bis/controllo3_per_anno.csv`):

| Anno | Decisioni | Senza simbolo | Con prezzo | Nell'universo | di cui sotto 20 milioni | Di società poi uscite |
|---|---|---|---|---|---|---|
| 2017 | 66 | 2 | 61 | 53 | 14 | 25 |
| 2018 | 91 | 2 | 88 | 66 | 22 | 33 |
| 2019 | 76 | 0 | 75 | 46 | 12 | 28 |
| 2020 | 104 | 1 | 99 | 70 | 23 | 33 |
| 2021 | 106 | 0 | 105 | 79 | 23 | 21 |
| 2022 | 86 | 0 | 84 | 61 | 19 | 16 |
| 2023 | 102 | 0 | 99 | 73 | 25 | 14 |
| 2024 | 99 | 1 | 94 | 68 | 31 | 4 |

## Implementazione (nessun commit)
`bis_eventi.py` (decisioni, rinvii, campioni), `bis_dati.py` (simboli, prezzi grezzi), `bis_controlli.py` (giudizi, conteggi, registro), `test_prova191_bis.py`
(9 prove superate con quelle della 191). La ricerca delle date è quella della 191, senza ritocchi; nessun documento nuovo scaricato dalla SEC, nessun prezzo nuovo da Alpaca.
850 decisioni (2015-2025), 79 con data cambiata, 65 rinvii uniti, 813 con simbolo. Dati in `stock/ricerca/dati/p191/` (41 MB). Semi 1911.
Non scritti, perché ci si è fermati: conto, lettura degli 8-K per gli esiti usciti prima, rimescolati, barre con dividendi.

## Versioni provate
Nessuna calcolata. In `varianti.csv` le quattro della 191 e le quattro della 191 bis, tutte «non calcolata».

## Risultati, versione migliore, SPY, operazioni, rimescolati, condizioni della V0, misure accanto
Non calcolati.

## Anomalie e problemi aperti
1. **Condizione (d), lettura che ho scelto**: un documento successivo annulla il rinvio solo se cita la vecchia data e non la nuova. Con la lettura alla lettera (basta che citi la vecchia) sarebbero annullati 3 rinvii su 65,
   fra cui uno dei 4 errori del campione (Neos). Sullo stesso campione, anche contando quello come giusto, si arriverebbe a 22 su 25 (88%), sempre sotto il 90%. Non ho riestratto un campione con l'altra lettura.
2. **Controllo 1 al limite** (47 su 50) e giudicato da chi ha scritto il programma: una seconda lettura indipendente potrebbe contare diversamente anche uno solo dei casi.
3. **Documenti già visti**: per la 191 ho ricostruito i campioni dai semi (81 decisioni tolte, comprese le 50 già giudicate).
4. **Senza il nome del farmaco** due decisioni di farmaci diversi entro 5 giorni diventano una sola per costruzione; non è fra i controlli e non l'ho misurato.

## Cose non previste che proporrei
Nessuna: le regole chiudono la famiglia.

## Domande aperte
Nessuna domanda sulle regole. Resta alla sessione principale registrare la chiusura della famiglia.

## Letture delle regole che ho dovuto scegliere
`AMBIGUITA_BIS.md`, punti 1-13; la più pesante è la 2 (condizione (d)), vedi problema 1.
