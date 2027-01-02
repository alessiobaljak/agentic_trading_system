# Prova 360, BOZZA: i voti del Senato sulle leggi che toccano un settore

**NON È ESEGUIBILE.** Mancano il conteggio dei casi, i dieci abbinamenti letti a mano e il minimo di casi: la scrittura del
programma di conteggio è stata fermata da un blocco il 2 gennaio 2027. Diventa `REGOLE.md` solo dopo il conteggio.

## Fonte e perché
Cohen, Diether e Malloy, «Legislating Stock Prices», Journal of Financial Economics 110, 2013. Letto il metodo e le tabelle 6-8 sulla
copia dell'autore (static1.squarespace.com, file `dimalcoII.pdf`). I senatori che hanno a casa le imprese di un settore sanno se una legge
lo aiuta o lo danneggia; il mercato lo capisce in ritardo. Dati dello studio: 1989-2008. Comprato e venduto: 0,76% al mese grezzo e 0,92%
corretto per i fattori (t 3,01), quasi tutto dal lato venduto. Solo il settore più citato nella legge: 1,01% grezzo e 1,30% corretto (t 2,78).

## Dati (gratuiti, senza chiave, provati con richieste vere)
* Voti nominali: `www.senate.gov/legislative/LIS/roll_call_lists/vote_menu_{congresso}_{sessione}.xml` e `roll_call_votes/` (il sito non ha un `robots.txt`).
* Testi: `www.govinfo.gov/bulkdata/BILLS/` (ammesso dal `robots.txt`).
* Sede, codice di settore e ricavi al giorno del deposito: insiemi trimestrali dei bilanci della SEC (`sub.txt` e `num.txt`).
* Settori: i 49 di French (`Siccodes49.zip`, mba.tuck.dartmouth.edu, ammesso).

## Regole meccaniche fissate prima di ogni conteggio
1. **Voti**: solo leggi e risoluzioni congiunte (S., H.R., S.J.Res., H.J.Res.) approvate, con domanda «On Passage», «On the Joint
   Resolution», «On the Conference Report», «On Overriding the Veto» oppure «On the Motion» con titolo che comincia con «Motion to Concur».
2. **Testo**: fra le versioni della legge con data non dopo il voto, l'ultima; a pari data in questo ordine: es, eas, cps, pcs, rs, rh, eh, eah,
   enr, rfs, rds, is, ih. Senza data si usano solo ih e is.
3. **Abbinamento**: parole intere di `parole.txt` (in questa cartella, scritto prima di contare), senza distinguere maiuscole. Soglia di ogni
   parola: la più alta fra 5 e l'85° percentile dei suoi conteggi nelle leggi votate prima che la contengono (dal 2013; lo studio usa l'85°
   percentile su tutto il campione, che qui guarderebbe il futuro). La legge va al settore se almeno una parola arriva alla soglia.
   Settore dominante: quello con il rapporto conteggio/soglia più alto; a parità, più parole contate, poi numero di settore più basso.
   Esclusi dall'abbinamento i settori 33, 34, 42 e 49 (non hanno parole proprie).
4. **Senatori interessati**: quelli il cui Stato ha il settore fra i primi 3 per somma dei ricavi delle società americane con sede lì
   (10-K depositati nei 455 giorni prima del primo del mese del voto; ogni società conta una volta). Gli altri sono i non interessati.
5. **Segnale**: quota di sì (sì / (sì più no)) degli interessati meno quella dei non interessati. Positiva: comprato; negativa: venduto; zero o
   nessun interessato che vota: niente. Più voti sullo stesso settore nello stesso mese: vale il segno della media.
6. **Quando**: i voti fino alla terzultima seduta del mese entrano in quel mese, gli ultimi due giorni in quello dopo. Si entra all'asta di
   chiusura dell'ultima seduta del mese.
7. **Cosa si compra**: le 5 azioni più scambiate del settore (scambi mediani in dollari di 63 sedute), prezzo almeno 5 $, con
   `barre_tutte.parquet`, `legame_tutte.parquet` e `correggi()`; il codice di settore è quello dell'ultimo 10-K già depositato.
8. **Quote**: per lato 100% del conto, diviso in parti uguali fra i settori, al massimo 50% per settore. Con un lato vuoto o più piccolo la
   differenza si copre con lo SPY, entro il 200% in tutto. Nessuna posizione: contanti con interessi.
9. **Spese**: quelle di `stock/README.md` (scarto, tasse sulle vendite, prestito 3% sul venduto, dividendi, quote intere).

## Versioni (tre)
* **A, fissata**: solo il settore dominante, tenuto un mese.
* B: tutti i settori assegnati, un mese (la tabella 2 dello studio).
* C: solo il settore dominante, tenuto tre mesi (figura 2: la deriva dura circa 60 sedute).

## Conto a mente (da rifare dopo il conteggio)
A: 1,30% al mese x 12 = 15,6%, più circa 2% di interessi, meno circa 3% di prestito e 1,5% di spese = circa 13% l'anno, e solo se ogni mese ha
posizioni. Con il numero grezzo (1,01%) circa 10%. Lo SPY nel 2016-2024 ha reso circa 14,5% (a memoria). **Non ci arriva: in fondo alla fila.**
Coerenza con l'esame: comprato e venduto si compensano e lo SPY serve solo a pareggiare, quindi un anno di borsa in forte calo può chiudere in
guadagno se i settori venduti scendono più di quelli comprati.

## Lettura ed esame
Criterio del proprietario (più dello SPY degli stessi giorni con discesa non peggiore), le due probabilità di battere lo SPY almeno 0,80 contando
solo queste tre versioni, nessun anno 2016-2024 in perdita oltre gli interessi, t robusto da 3, segnale rimescolato (i segni fra i casi dello
stesso anno) che passa al massimo 5 volte su 100. `stock/ricerca/giudizio.py`. Nel 2025-2026: stesso codice, più dello SPY con discesa non
peggiore. La fa fallire: un anno in perdita, la criterio non raggiunto, oppure un risultato che viene da un solo settore.
