# Prova 24: gli acquisti dei dirigenti con i soldi propri (Form 4) (regole scritte prima del calcolo, 12 dicembre 2026)

## Idea e fonte
Quando un dirigente compra azioni della propria società sul mercato, con soldi suoi, sa più di chi vende. Studi: Seyhun 1986 *JFE*; Lakonishok e Lee 2001 *RFS*
(gli acquisti dei dirigenti anticipano i rendimenti, soprattutto nelle società piccole); Jeng, Metrick e Zeckhauser 2003 *REStat* (circa 6% l'anno in più);
Cohen, Malloy e Pomorski 2012 *JF* «Decoding inside information» (gli acquisti non di routine, «opportunistici», rendono circa 0,8% al mese in più in lungo-corto);
Ravina e Sapienza 2010 *RFS*. Chi perde: gli azionisti che vendono ai dirigenti senza sapere. Le vendite dei dirigenti dicono poco (spesso per diversificare o
per pagare le tasse), per questo il lato corto è prima di tutto SPY. Mai usati nel registro (cercato: «dirigenti», «insider», «Form 4», «Lakonishok», «Cohen»: nessuno).
Stima nostra, non misura: 6-10% l'anno se regge, probabilità 0,12 (gli studi sono su dati vecchi e su azioni piccole; nelle 500 più scambiate gli acquisti sono rari).
Guadagna anche quando la borsa scende (lato corto SPY o vendite).

## Dati e peso
**Insider Transactions Data Sets** della SEC: `https://www.sec.gov/files/structureddata/data/insider-transactions-data-sets/AAAAqN_form345.zip`, un file per trimestre dal
2006; dentro `SUBMISSION.tsv` (data di deposito `FILING_DATE`, `ISSUERCIK`, `ISSUERTRADINGSYMBOL`), `REPORTINGOWNER.tsv` (`RPTOWNERCIK`, `RPTOWNER_RELATIONSHIP`,
`RPTOWNER_TITLE`), `NONDERIV_TRANS.tsv` (`TRANS_CODE`, `TRANS_DATE`, `TRANS_SHARES`, `TRANS_PRICEPERSHARE`, `TRANS_ACQUIRED_DISP_CD`). Servono i trimestri
**2013Q1-2024Q4** (48 file; i tre anni prima del 2016 servono per decidere cosa è «di routine»). Peso **da verificare, stimato 0,3-0,6 GB compressi**; si tengono solo le righe
con codice P (acquisto a mercato) e S (vendita a mercato), circa 30 MB. **Stato dell'accesso: non verificato.** Il 12 dicembre dall'indirizzo condiviso della sessione `www.sec.gov` risponde 403
(limite di frequenza della SEC), mentre `data.sec.gov` risponde; il file va scaricato quando l'indirizzo non è bloccato, intestazione generica `ricerca-azioni/1.0`, al massimo 2 richieste al secondo (48 file bastano). Se al
momento del calcolo il blocco c'è ancora, la prova resta «senza dato: accesso bloccato» (non si ripiega sui singoli documenti XML: sarebbero decine di migliaia di richieste).
Abbinamento al prezzo: per CIK (elenco `p22_sec/simboli_cik.json`, 1.292 società) e, dove manca, per simbolo; la quota abbinata si scrive.
Universi: **500** (le più scambiate del mese prima, come la 18) e **2000** (le prime 500 più le 1.500 della prova 21, `prova_021/universo.py`, prezzi in
`dati/p21_giornalieri_nuove.csv.gz`; nelle società piccole l'effetto è più forte). Capitalizzazione, dove serve: la regola (b) della prova 23.
**Regola d'oro**: si usa SOLO `FILING_DATE` (mai `TRANS_DATE`); il segnale entra alla chiusura del primo giorno di borsa dopo `FILING_DATE`, si guadagna dal giorno ancora dopo.

## Segnali (con le soglie fissate ora)
Si contano solo operazioni con codice P (acquisto a mercato) di dirigenti e amministratori (`RPTOWNER_RELATIONSHIP` con Officer, Director o simile), non di chi possiede più del 10% senza
altra carica; vendite con codice S. Valore = azioni × prezzo; senza prezzo l'operazione non conta.
* **GRUPPO**: almeno 2 persone diverse con acquisti P nei 30 giorni di calendario fino al deposito, valore totale almeno 100.000 dollari. Evento attivo per H giorni di borsa dall'entrata.
* **CAPO**: acquisto P di chi ha nel titolo «CEO», «Chief Executive», «CFO» o «Chief Financial», almeno 50.000 dollari.
* **OPPORTUNISTICO** (Cohen e altri 2012): acquisto P di almeno 50.000 dollari di una persona che negli ultimi 3 anni **non** ha comprato nello stesso mese di calendario in ognuno dei 3 anni prima (non è di routine) e
  che ha almeno 3 anni di storia nei dati; i dati del 2013-2015 servono a questo.
* **NETTI**: (acquisti P − vendite S) degli ultimi 90 giorni di calendario / capitalizzazione; classifica fra i titoli con almeno una operazione in quei 90 giorni (minimo 50 titoli, sotto non si opera).
* **Vendite di gruppo** (solo per il lato corto «vendite»): almeno 3 persone diverse con vendite S nei 30 giorni, valore totale almeno 1.000.000 dollari, e nessun acquisto P nei 90 giorni.

## Come si opera
Eventi (GRUPPO, CAPO, OPPORTUNISTICO): comprati a pesi uguali i titoli con evento attivo; lato corto o **SPY** per lo stesso valore, o le azioni con **vendite di gruppo** attive a pesi uguali
(se sono meno di 10 quel giorno si passa a SPY e si conta quanti giorni). Meno di 10 titoli lunghi in un giorno: gamba lunga e gamba corta ferme (rendimento zero), si contano i giorni.
Classifica NETTI: come la prova 18 (quota 10% o 20% per lato, «pari» o «spy», portafogli sovrapposti). Entrata e uscita all'asta di chiusura. **Costi**: commissione 0,02% (100 più scambiate) o 0,05%, scarto
come la 18 per l'universo 500; per i titoli dalla 501ª in poi scarto e prestito come la prova 21 (`prova_021/REGOLE.md`, costi per fascia; azioni non prestabili: non si vendono, il lato corto va su SPY).
Tassa SEC 0,00206% sulle vendite.

## Varianti (contate da `griglia.py`, `python3 -I stock/ricerca/prova_024/griglia.py`)
**40 varianti in 4 famiglie**: acquisti di gruppo 8, acquisti del capo 8, acquisti opportunistici 8 (ognuna: tenuta 21/63 × lato corto SPY/vendite × universo 500/2000), acquisti netti in classifica 16
(tenuta 21/63 × quota 10/20% × in pari/SPY × universo 500/2000). Tutte in `varianti.csv`, anche le fallite. Per ogni variante si scrive il numero di eventi: **sotto 60 eventi in tutto** la variante si
registra come «pochi eventi» e non può essere candidata.

## L'esame (come la prova 18)
`prova_001/esame.py` e `prova_018/conto.py`: **N = 40**, famiglie con `gruppi` (taglio 0,5), V simmetrica e settimane efficaci; candidata solo se probabilità con sconto almeno 0,80, ogni anno 2016-2024 positivo, t robusto almeno 3,
beta fra −0,3 e +0,3 (nelle varianti con lato SPY si scrive anche il beta), batte lo SPY con probabilità 0,80. Accanto, non ufficiale: Sharpe senza costi, costo al giorno, correlazione con le candidate delle prove 18, 21, 22 e 23.
Le candidate vanno a backtest-auditor, poi il periodo chiuso una volta sola.

## Periodo chiuso
Calcolo e giudizio al 31 dicembre 2024; dal 2025 solo per la prova che ha passato esame e revisione. Servono: i trimestri 2025Q1-oggi degli Insider Transactions Data Sets, i prezzi Alpaca 2025-oggi dell'universo (500
e, se la variante vincente è la 2000, anche le 1.500 piccole), SPY. Condizioni scritte ora: rendimento netto positivo, Sharpe almeno metà dello sviluppo, discesa più grande non oltre 1,5 volte, batte lo SPY.

## Limiti dichiarati prima
Un Form 4 non dice il motivo dell'acquisto; i codici P e S sono quelli del modulo; le vendite programmate (piani 10b5-1) hanno l'indicatore solo dal 2023, non si usa; i moduli corretti dopo (4/A) valgono dalla loro data di deposito; solo società con CIK.
