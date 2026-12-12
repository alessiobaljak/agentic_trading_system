# Prova 27: allarmi e richieste nei documenti depositati alla SEC (regole scritte prima del calcolo, 12 dicembre 2026)

## Idea e fonte
Alcuni documenti dicono che qualcosa è andato storto o sta per cambiare, e il prezzo li assorbe piano: bilanci vecchi non più affidabili (8-K voce 4.02), cambio del revisore (4.01), avviso di ritardo del bilancio (moduli NT 10-K e NT 10-Q),
avviso di non conformità alla quotazione (3.01), debito che diventa subito dovuto (2.04), svalutazioni (2.06), azioni vendute fuori dalle regole ordinarie (3.02), ristrutturazioni (2.05); sul lato opposto, chi compra oltre il 5% di una società con l'intento di
influire (modulo SC 13D, investitori attivisti). Studi: Palmrose, Richardson e Scholz 2004 *JAE* (le rettifiche dei bilanci: −9% attorno all'annuncio e deriva negativa); Alford, Jones e Zmijewski 1994 *JAE* (i depositi in ritardo
anticipano rendimenti negativi); Brav, Jiang, Partnoy e Thomas 2008 *JF* (hedge fund attivisti: circa +7% attorno al 13D, senza ritorno nell'anno). Chi perde: chi non legge i
documenti alla data in cui escono. Mai provato nel registro (cercato: «8-K», «voce 4.02», «NT 10», «13D», «attivisti», «Palmrose»: nessuno; la prova 22 usa solo la voce 2.02).
Stima nostra, non misura: 4-8% l'anno se regge, probabilità 0,08 (pochi eventi per anno fra le 500 più grandi: la potenza statistica è il rischio vero; il lato attivisti è il più forte e il più raro). Guadagna anche nei ribassi.

## Dati e peso
* **8-K con voci**: già in casa, `dati/p22_sec/sub_*.json.gz` (1.292 società; campi voce, data di deposito, ora).
* **Moduli NT 10-K, NT 10-Q e SC 13D**: stessi `data.sec.gov/submissions/CIK##########.json` (risposta 200 oggi), campi `form`, `filingDate` e `acceptanceDateTime` per tutti i moduli (si riscarica: circa 3.500 chiamate, 2 al secondo, circa 30 minuti, circa 60 MB tenuti
  dei moduli NT, SC 13D e SC 13D/A; l'iniziale conta, le modifiche /A no). Gli SC 13D sono nella lista della società **bersaglio** (la società di cui si comprano le azioni): da **verificare con Apple e 5 società a caso** prima di contare
  su questo; se la lista della società non li riporta, la famiglia attivisti resta «senza dato». Dal dicembre 2024 il modulo si chiama «SCHEDULE 13D» ma il periodo di sviluppo finisce prima.
* Prezzi, universo e SPY: come la 18 (500 più scambiate). Le società uscite dalla borsa senza CIK (6,9% delle righe) restano fuori.
**Regola d'oro**: l'evento entra alla chiusura del primo giorno di borsa dopo la data di deposito (`filingDate`), si guadagna dal giorno ancora dopo (prudente: non si sa quanti documenti sono accettati prima dell'apertura).

## Segnali (definiti ora)
Per ognuno una colonna di eventi con data di entrata; se un altro evento della stessa società arriva prima della fine della tenuta, la tenuta non si allunga né si ripete (uno solo ogni H giorni per titolo).
VOCE_4_02, VOCE_4_01, NT_10K, NT_10Q, VOCE_3_01, VOCE_2_04, VOCE_2_06, VOCE_3_02, VOCE_2_05, SC_13D come nell'elenco di `griglia.py`; GRUPPO_CONTABILE = uno qualunque di 4.02, 4.01, NT 10-K, NT 10-Q; GRUPPO_CASSA = uno qualunque di 3.01, 2.04, 2.06, 3.02.
Una voce 8-K presente in un documento con più voci conta per ognuna.

## Come si opera
Lato **corto** (allarmi): le azioni con evento attivo vendute a pesi uguali, **SPY comprato** per lo stesso valore; lato **lungo** (SC 13D): le azioni comprate, SPY venduto. Tenuta H = 5, 21 o 63 giorni di borsa dall'entrata. Meno di 5 titoli attivi in un giorno:
posizione ferma a zero (si contano i giorni). Azioni non prestabili: vendute lo stesso nel calcolo con prestito 3% e 30% a costo maggiorato (prestito 10%) come la prova 21; si scrive la differenza. Costi: commissione 0,02% sulle 100 più scambiate,
0,05% sulle altre, 0,01% su SPY, tassa SEC 0,00206% sulle vendite. Entrata e uscita all'asta di chiusura.

## Varianti (contate da `griglia.py`, `python3 -I stock/ricerca/prova_027/griglia.py`)
**36 varianti in 4 famiglie**: allarme contabile 15, allarme di cassa 15, ristrutturazione 3, investitori attivisti 3 (12 eventi × 3 tenute). Ogni variante scrive il numero di eventi: **sotto 60 eventi in tutto** (2016-2024) «pochi eventi», registrata e non candidabile
(cosa probabile per 4.02, NT 10-K e 3.01 nelle 500 più grandi: si dice in cima ai risultati quante varianti restano giudicabili; i gruppi servono proprio a questo).

## L'esame (come la prova 18)
`prova_001/esame.py` e `prova_018/conto.py`: **N = 36**, famiglie con `gruppi` (taglio 0,5), V simmetrica e settimane efficaci; candidata solo se probabilità con sconto almeno 0,80, ogni anno 2016-2024 positivo (un anno senza eventi = zero e conta come non positivo: si scrive),
t robusto almeno 3, beta fra −0,3 e +0,3, batte lo SPY con probabilità 0,80. Accanto, non ufficiale: Sharpe senza costi, correlazione con le candidate delle altre prove. Candidate a backtest-auditor, poi il periodo chiuso una volta sola.

## Periodo chiuso
Calcolo al 31 dicembre 2024. Dal 2025: gli stessi `submissions` senza il taglio per 2025-oggi (si cercano anche i moduli nuovi «SCHEDULE 13D»), prezzi Alpaca e SPY 2025-oggi, stesso codice. Condizioni scritte ora: rendimento netto positivo, Sharpe almeno metà dello sviluppo, discesa più grande non oltre 1,5 volte, batte lo SPY.

## Limiti dichiarati prima
Poche società con questi eventi fra le 500 più scambiate; un SC 13D può essere di una società madre o di un acquirente strategico, non solo di un attivista (non lo distinguo: nessun filtro sul nome di chi lo deposita); le voci 8-K sono dichiarate dalla società; un evento già prezzato nella seduta dell'invio non si recupera con l'entrata del giorno dopo.
