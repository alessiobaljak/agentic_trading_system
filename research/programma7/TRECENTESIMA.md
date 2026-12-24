# Prova 300 (FP): il flusso degli ordini a pronti fra le monete, a settimana

Regole di strategy-scout del 24 dicembre 2026 (giro delle 08:17), **scritte prima di ogni calcolo**. Idea 310.

**Da dichiarare**: il verso è quello già visto al contrario sul **perpetuo**: la prova 9 (vendere le monete più comprate a mercato nei 7 giorni) fece -1,17 di Sharpe sul 2021-2026,
e quel verso di continuazione è poi entrato in K1 (prove 12, 28, 55, 63). Quindi il 2021-2024 non è «mai visto» per l'idea «chi compra a mercato ha ragione». Non è mai stato guardato il
flusso **a pronti** (la prova 20 usa solo il volume totale a pronti contro quello del perpetuo).

## 1. Il perché
* **Studio**: Anastasopoulos (tesi, Università di Guelph, «Three Essays on Order Flow and Cryptocurrency Returns», capitolo con le tabelle 2.3 e 2.4; versione di lavoro con Gradojevic,
  convegno EFMA 2025; secondo una ricerca web è uscito sul Journal of Financial Markets 79, 2026, con Liu, Maynard e Tsiakas: rivista **non verificata** sulla pagina della rivista).
  Flusso = logaritmo del volume comprato dagli aggressivi meno quello del venduto, diviso per la sua variabilità recente. 84 monete, febbraio 2020 - giugno 2022, quinti a pesi uguali, a settimana:
  quinto alto meno quinto basso +1,93% a settimana col flusso di 11 valute (t 2,99), **+1,70% (t 2,91) col solo flusso in dollari**; il solo quinto alto +2,8-3,3% a settimana. Senza costi.
* **Chi perde**: il compratore a pronti paga tutto, senza leva: porta capitale nuovo e spesso un'informazione che il prezzo assorbe in più giorni. Chi vende a lui contro tendenza perde.
* **Contro (scritto prima)**: periodo dello studio corto e quasi tutto rialzo; il flusso di una sola borsa è un sostituto; la prova 20 dice che i flussi nelle crypto continuano ma non bastano sempre dopo i costi.
* **Stima**: se riesce circa 30 punti l'anno (300 USDT su 1.000), probabilità 0,12; **atteso circa 35 USDT l'anno**.

## 2. Dati e universo
* Candele giornaliere **a pronti** di Binance contro USDT (`programma6/scarico_spot.py`; colonne `quote_volume` e `taker_buy_quote_volume`), tagliate al 31 dicembre 2024 nel programma della prova
  (controllo che nessuna riga successiva entri nel calcolo). Se i file non ci sono si riscaricano con lo stesso programma (archivio pubblico, gratis). Prezzi, funding e universo: `vault.pannello_sviluppo`.
* Universo di ogni lunedì: le 100 monete di F5 che hanno la coppia a pronti (431 nomi su 564 ce l'hanno) con almeno 25 settimane di flusso; il prefisso dei multipli si toglie come nello scarico.
* Dal 4 gennaio 2021 all'ultima settimana finita entro il 31 dicembre 2024.

## 3. Segnale (noto alla chiusura della domenica)
* f = ln(somma degli acquisti aggressivi in USDT dei 7 giorni) - ln(somma di volume meno acquisti aggressivi, stessi giorni); almeno 6 giorni con volume.
* S = f / deviazione standard degli ultimi 30 valori settimanali di f, quello di oggi compreso (almeno 20). Nessuna media tolta, come nello studio.

## 4. Esecuzione e costi
Lunedì all'apertura (00:00 UTC), sui **perpetui**, pesi uguali dentro il lato, tenuta una settimana. Motore, stop di conto, costi e funding vero come nelle prove 296-297: 0,05% a mercato per lato,
scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre. Sensibilità senza verdetto: scarto 0,10%.

## 5. Varianti (2, nessuna scelta)
* **FP-A**: comprato il quinto con S più alto, venduto il quinto più basso; 300% (150% per lato).
* **FP-B**: solo il quinto più alto, comprato, **100%** del conto, senza vendite (è quella per i rialzi; da sola ci si aspetta che perda nel 2022: si giudica soprattutto come compagna).

## 6. Controlli (scritti prima)
* **Cancello 0** (prima dei rendimenti): almeno 60 monete con il segnale in almeno il 90% delle settimane dal luglio 2021; non è F5 (quota di monete in comune con F5 **sullo stesso lato** al massimo 0,40 e
  correlazione per rango media con il segnale di F5 entro ±0,5); non è la prova 9 con un altro nome (correlazione per rango media con la quota degli acquisti aggressivi del perpetuo dei 7 giorni sotto 0,7);
  non è il rendimento della settimana (correlazione per rango con il rendimento dei 7 giorni sotto 0,6). Se una fallisce: «inconcludente», si scrive quale.
* **Il motivo economico** (decide): la stessa regola di FP-A calcolata col flusso del **perpetuo** (stesse monete, stessa formula) è il controllo, mai scambiato. FP-A deve avere rendimento medio settimanale
  più alto del controllo. Se no, il «compratore a pronti» non aggiunge niente e il verdetto è no.
* **Oltre il rendimento**: si rifà l'ordinamento sul residuo di S dopo la regressione fra monete, settimana per settimana, sul rendimento degli stessi 7 giorni (come il flusso «ortogonale» dello studio):
  il lordo di FP-A deve restare positivo. Decide.
* **A caso**: S mescolato fra le monete dentro ogni settimana, 500 volte (seme 300); il netto di FP-A e l'eccesso di FP-B sul paniere a pesi uguali delle stesse monete devono superare il 95° percentile (ognuno per la sua variante).

## 7. Esame e lettura
1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, ogni anno positivo, t robusto da 3, più i controlli che decidono del punto 6.
2. **Come compagna** (15 dicembre, criteri della prova 224 senza modifiche): 80% base e 20% variante, ribilanciato ogni lunedì, contro la base da sola e la base + 20% Bitcoin, base F5 e F5 con la tendenza;
   rimescolamento delle settimane. I controlli del punto 6 devono passare comunque.

Si riportano: per anno e per lato, monete per lato, giro e spese, funding, correlazione con F5, F5 con la tendenza, K2 e Bitcoin, settimane con il Bitcoin oltre +5% e sotto -5%, senza le 5 settimane migliori, discesa.

## 8. Consegna
`trecentesima.py`, `RISULTATI_TRECENTESIMA.md`, `risultati_trecentesima/`, `research/trials/trecentesima.csv`. A schermo al massimo 20 righe.
Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (sessione principale, 24 dicembre 2026, 09:00 UTC; verifica in `verifica_trecentesima.md`)
Tutte le scelte della verifica sono accettate prima di vedere qualunque rendimento. Le due domande aperte:
1. **«Almeno 60 monete in almeno il 90% delle settimane»** conta le **settimane** con almeno 60 monete: l'universo cambia ogni lunedì, quindi il senso è avere abbastanza monete per fare i quinti. Così il cancello
   passa (tutte le settimane dal luglio 2021). Da dichiarare: la lettura si è chiusa dopo aver visto i due conteggi (con l'altra, moneta per moneta, sarebbero 33 e la prova finirebbe «inconcludente»); nessun rendimento era visto.
2. **Spese a mercato** (0,05% per lato) per le due varianti e per il controllo, come scritto nelle regole; la base F5 resta con le sue spese.

Scritto prima perché conta nella lettura: il segnale somiglia poco a quello di F5 (+0,11 per rango, 32% delle monete sullo stesso lato) e poco al flusso del perpetuo (+0,27), quindi è davvero un dato diverso.
Se il motivo economico o il controllo sul residuo non passano, il verdetto è no per tutta la prova, compagne comprese.
