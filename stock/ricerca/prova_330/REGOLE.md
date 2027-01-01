# Prova 330 (azioni): i movimenti fatti da tanti piccoli scambi tornano indietro
Regole scritte da strategy-scout-azioni il 1° gennaio 2027, prima di ogni rendimento. Solo dati fino al 31 dicembre 2024.

## Perché dovrebbe funzionare, e la fonte
Idea nostra, con un ragionamento economico. Un titolo può salire o scendere molto in una settimana in due modi. Se lo muovono pochi grandi scambi, è probabile che dietro ci sia chi sa qualcosa o un grosso ordine che continua.
Se lo muovono tantissimi scambi piccoli, è la folla che insegue o che scappa: chi le fa da controparte viene pagato quando il prezzo torna indietro. La folla è quella che perde.
Il dato è la **grandezza media di uno scambio** (dollari scambiati divisi per il numero di scambi), che Alpaca dà in ogni barra e che la ricerca non risulta avere mai usato.
Appoggi: Easley e O'Hara (1987), la grandezza dello scambio porta informazione; Barber, Odean e Zhu, «Do Retail Trades Move Markets?» (Review of Financial Studies, 2009), gli scambi piccoli seguono la folla e anticipano il ritorno
indietro nel tempo lungo (nella settimana dopo però vanno nel loro stesso verso: è la ragione per cui l'idea può non reggere). Dal 2016 gli ordini grandi vengono spezzati e «piccolo» non vuol più dire «privato»: per questo si guarda il
cambiamento rispetto al solito di quel titolo e non il valore assoluto.

## Parenti nel registro (solo nomi)
233 (comprare quello che comprano i piccoli investitori, riconosciuti scambio per scambio), 14 e 287 (usano gli scambi per altro). Domanda diversa: la grandezza media dello scambio come filtro per dire quali movimenti di 5 giorni tornano indietro.

## Dati (gratuiti e controllati)
Barre giornaliere di Alpaca **senza rettifiche** (`feed=sip`, campi `n`, `v`, `vw`): richiesta di prova del 1° gennaio 2027 riuscita, anche per un titolo uscito dalla borsa (TWTR, 2016). Simboli da `barre_tutte.parquet` (senza `asof`,
controllando che chiusura e scambi tornino). Circa 400 richieste a pagine da 10.000 barre, in `dati/p330/`. Rendimenti e universo da `barre_tutte.parquet` (con `correggi()`) e `legame_tutte.parquet`.
Casi: per costruzione, ogni giorno circa 33 titoli «folla» fra i saliti e 33 fra gli scesi (500 × 20% × un terzo); non contati sui dati perché il numero di scambi va ancora scaricato.

## Universo
Ogni giorno t le 500 società (fondi esclusi) più scambiate per controvalore mediano di 20 giorni, chiusura non corretta fra 5 e 250 $, con almeno 65 giorni di barre.

## Segnale (noto dopo la chiusura di t)
* Movimento: rendimento corretto degli ultimi 5 giorni meno quello mediano dell'universo. «Saliti» = il quinto più alto, «scesi» = il quinto più basso.
* Grandezza: media dei 5 giorni di (`v` × `vw` / `n`) divisa per la mediana dello stesso valore nei 60 giorni precedenti (da t−64 a t−5). Essendo un controvalore, un frazionamento non la sposta.
* «Folla» = il terzo con la grandezza più bassa dentro i saliti, e dentro gli scesi. «Grossi» = il terzo più alto.

## Entrata, uscita, quote
Ogni giorno si apre un quinto del conto, si entra all'asta d'apertura di t+1 e si esce all'asta di chiusura del quinto giorno di tenuta.
* **V1 (fissata).** Comprati i 4 «scesi dalla folla» con la grandezza più bassa, venduti allo scoperto i 4 «saliti dalla folla» con la grandezza più bassa. Con cinque quinti aperti: 20 posizioni per lato, 100% comprato e 100% venduto.
* **V2.** Metà come la V1 (2 per lato), metà nel verso del movimento sui «grossi» (comprati 2 saliti, venduti 2 scesi, quelli con la grandezza più alta).
* **V3.** Come la V1 sulle società dal 501° al 1500° posto per scambi.
Ogni posizione resta della sua misura d'entrata; il quinto nuovo si calcola sul conto di quel giorno (una volta a settimana almeno le due gambe sono così riportate al 100%).
La vendita allo scoperto si salta se il titolo è sceso del 10% in t (regola SEC 201).

## Spese (`stock/README.md`)
Commissione 0; tassa SEC 20,60 $ per milione venduto; tassa FINRA 0,000166 $ per azione venduta; aste senza scarto, più 0,0043 $ per azione per lato; prestito 3% l'anno sui venduti; dividendi incassati sui comprati e pagati sui venduti.
Accanto, solo come informazione: prestito zero, cinque volte più caro, senza i titoli oggi non facili, scarto 0,05% per lato.

## Conto a mente
V1: 50 settimane piene l'anno × da 0,2% a 0,5% di differenza a settimana fra scesi e saliti della folla (100% per lato) = da 10% a 25% lordo. Spese: circa 1 punto di commissioni e tasse, 3 di prestito. Netto atteso da 6% a 21%.
Batte lo SPY solo nella parte alta. Probabilità di passare stimata: 0,07.
**Anno di borsa in forte calo:** niente borsa sotto (comprato e venduto uguali); nei crolli si comprano i venduti nel panico, che è quando il rimbalzo paga di più, ma possono continuare a scendere.

## Capitale di 10.000 $
40 posizioni da 500 $; col tetto di 250 $ tutte apribili (almeno 2 azioni). Riportare quanto è venduta davvero la gamba.

## La lettura scritta prima (2016-2024), tutte obbligatorie per la V1
1. Più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`ricerca/prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: la grandezza dello scambio scambiata a caso fra i titoli dello stesso giorno (movimento invariato); in 100 giri il criterio del punto 1 passa al massimo 5 volte.
4. Esame intero (`ricerca/giudizio.py`): nessun anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.
Accanto, solo come informazione: la stessa V1 senza il filtro della grandezza, per sapere quanto aggiunge il dato nuovo.

## Nel 2025-2026
Solo dopo PASS del revisore. Stesso codice, V1: più dello SPY degli stessi giorni con discesa non superiore, e guadagno netto positivo.

## Cosa la fa fallire
La folla continua invece di tornare (come nello studio di Barber nella settimana dopo); i movimenti con scambi piccoli sono solo quelli dei titoli cari o dei periodi di ordini spezzati; il guadagno è il solito rimbalzo breve e il filtro
non aggiunge niente; un anno in perdita.
