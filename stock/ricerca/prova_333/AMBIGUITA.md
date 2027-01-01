# Prova 333: letture scelte e passi fatti

Ore in tempo universale. Nessun rendimento è stato calcolato.

## Chiuse prima di conoscere l'esito del primo passo (1° gennaio 2027, fra le 08:30 e le 08:50, scritte nel codice)
1. «Entro 5 giorni» = giorni di calendario (le regole scrivono «sedute» quando intendono sedute). In `campione.py`, colonna `errore_giorni`.
2. La percentuale del 70% si conta sulle coppie con tutte e due le date lette. Accanto, per informazione, sulle sole assemblee annuali e su tutti i 300.
3. «L'85%» si conta sui 300 moduli estratti.
4. I 300 moduli: estratti con seme 333 fra i `DEF 14A` 2016-2024 di società che alla seduta del deposito hanno una serie nell'universo (`campione.py`).
5. Modulo dell'anno prima: stesso numero di società, depositato da 270 a 460 giorni prima (il più vicino a 364). Nel campione non c'è mai più di un candidato.
6. Universo: nomi di fondi, ricevute estere, privilegiate e quote di società in accomandita esclusi; fondi anche per moduli N-CSR e codice di settore; estere per ultimo bilancio annuale 20-F o 40-F (`dati.py`).
7. Data di registrazione: letta dal primo documento del modulo con la regola di `estrai.py` (frasi «record date», «of record», «close of business on»).

## Scritte nel codice ma mai usate (la prova si è fermata prima)
* Difficoltà e mancate consegne (`dati.difficolta`, `dati.legame_cusip`): mai eseguite, quindi non verificate.
* Aste di chiusura, quote, spese, interessi, margine, segnale rimescolato, metà di controllo: nessun programma scritto. I costi di `stock/README.md` non sono quindi in nessun conto, perché non c'è un conto.

## Esito del primo passo (09:06) e lettura delle date sbagliate (09:07-09:16)
Data letta 297 su 300 (99%). Entro 5 giorni 185 coppie su 270 (68,5%), sotto il 70%.
Controllate a mano nel testo le 85 coppie oltre i 5 giorni (data letta e parole intorno): nessun errore di lettura trovato; sono spostamenti veri della data. La regola di lettura non è stata cambiata dopo aver visto l'esito.
