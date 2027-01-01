# Prova 040: la finta rottura del massimo o del minimo di ieri (in giornata)

Scritta il 1° gennaio 2027, giro delle 17:40 UTC, prima di ogni calcolo di guadagno. Fatti solo conteggi dei casi sul 2016-2024 (script in `forex/ricerca/dati/p040/tmp/conta.py`). Nessun risultato di altre prove visto.

## La domanda
Il prezzo supera il massimo (o il minimo) di ieri, non va avanti e torna indietro. Entrando contro la rottura, sul ritorno, e chiudendo in giornata si guadagna dopo le spese?

## Perché dovrebbe funzionare, e chi paga
Appena oltre il massimo e il minimo di ieri si ammassano le protezioni e gli ordini di chi entra sulla rottura. Quando il prezzo li tocca e non trova altri compratori (o venditori), chi è entrato sulla rottura si trova dalla parte sbagliata e chiude di corsa: è lui che paga. Chi ha avuto la protezione eseguita ha venduto nel punto peggiore.

## Fonte
Laurence Connors, Linda Bradford Raschke, «Street Smarts: High Probability Short-Term Trading Strategies», 1995/1996, capitolo «80-20's» (dagli studi di Steve Moore e da George Taylor). Il libro non è stato letto qui. Regola ricostruita dal ricordo e da riassunti: Technical Analysis of Stocks & Commodities, `technical.traders.com/tradersonline/display.asp?art=2527` (visto solo l'estratto della ricerca), e `therighttrader.com/learn/trading-strategies/eighty-twenty-setup` (letta; un suo riassunto ha il verso degli acquisti diverso: qui vale quello del primo, che coincide col ricordo del libro). Video cercati («turtle soup», YouTube): nessuno con regole precise sul massimo di ieri.

La regola degli autori per comprare: ieri il mercato ha aperto nel 20% alto della sua giornata e ha chiuso nel 20% basso; oggi va almeno 5-15 scatti sotto il minimo di ieri; ordine di acquisto a stop sul minimo di ieri; protezione vicino al minimo di oggi; si alza la protezione per tenere il guadagno; solo in giornata. Per vendere, al contrario.

**Scelte nostre** (gli autori non dicono il numero o parlano di contratti a termine americani): i 5-15 scatti diventano 0,10 volte l'ampiezza media di 20 giorni; la giornata è 17:00-17:00 di New York; finestra degli ordini; ora di uscita; quote; nella versione A non si alza la protezione.

**Parenti** (nomi, senza numeri): forex 9 (finta rottura all'apertura di Londra: altro livello e altra ora), forex 17 (candela di rifiuto sul massimo o minimo della settimana prima: altro livello e segnale di figura), forex 14 (entra **nel verso** della rottura di ieri dopo una giornata stretta: domanda opposta).

## Dati
Prezzi a un minuto HistData con `ricerca/dati.py` (prezzo di vendita). Sviluppo 2016-2024; il 2015 si carica solo per dare storia all'ampiezza media (`dati.minuti(coppia, range(2015, 2025))`). Spese: `ricerca/spese.py`. Banche centrali: `ricerca/banche_centrali.csv`. Tutto già presente, gratuito.

## Gruppo di coppie (deciso prima)
* **Giudicato**: le 28 coppie fra le otto valute più scambiate (`coppie.PRINCIPALI + coppie.INCROCI`). Motivo: spesa più bassa rispetto alla giornata.
* **Accanto**: tutte le 48, e ogni coppia da sola (posizione 1 volta il conto). Una coppia da sola passa solo se supera l'esame con `sharpe_versioni` = gli Sharpe di tutte le 48 coppie per tutte le versioni. I cambi legati (`coppie.LEGATE`) restano nel calcolo e si segnalano.

## La regola, passo per passo
**La giornata**: dalle 17:00 di New York alle 17:00 del giorno dopo (porta la data in cui finisce), lunedì-venerdì, come `dati.giorni` (valida con almeno 60 minuti; la domenica sera è del lunedì). «Ieri» è l'ultima giornata valida prima di oggi per quella coppia. O = primo prezzo, H = massimo, L = minimo, C = ultimo prezzo di ieri. `A20` = media di (massimo − minimo) delle 20 giornate valide prima di oggi. `p = 0,10 × A20`. Se H = L non c'è segnale.

**Condizione di ieri** (versioni A e C):
* per comprare oggi: `(O − L)/(H − L) ≥ 0,80` e `(C − L)/(H − L) ≤ 0,20`;
* per vendere oggi: `(O − L)/(H − L) ≤ 0,20` e `(C − L)/(H − L) ≥ 0,80`.

**Oggi, acquisto** (la vendita è lo specchio con H, massimo e segni girati):
1. **Rottura**: in un minuto qualsiasi dalle 17:00 il prezzo di vendita scende fino a `L − p` o sotto.
2. **Ordine**: a stop sul livello L del grafico (prezzo di vendita). Vale solo nei minuti **dalle 8:00 di Londra alle 12:00 di New York** (escluse), ognuna con la sua ora legale. È attivo in un minuto se la rottura è già avvenuta in un minuto precedente e la chiusura del minuto precedente è sotto L. Se alle 8:00 di Londra il prezzo è già tornato sopra L, si aspetta che torni sotto.
3. **Entrata**: nel primo minuto attivo con massimo ≥ L. Prezzo pagato: `max(L, apertura del minuto) × (1 + differenza) × (1 + scarto)`. Il livello e la rottura non usano la tabella delle differenze; il prezzo pagato sì.
4. **Protezione**: S = il minimo del prezzo di vendita di oggi, dalle 17:00 fino al minuto **prima** dell'entrata. Toccata se il minimo di un minuto (compreso quello dell'entrata) è ≤ S; si vende a `min(S, apertura) × (1 − scarto)`, nel minuto dell'entrata a `S × (1 − scarto)`.
5. **Uscita a tempo**: al primo prezzo dalle **15:55 di New York**, a mercato. Niente obiettivo.

**Vendita**: rottura se il prezzo di vendita sale fino a `H + p`; ordine a stop su H, attivo se la chiusura del minuto prima è sopra H; entrata al primo minuto con minimo ≤ H, incassando `min(H, apertura) × (1 − scarto)`. Protezione in prezzo d'acquisto `S = massimo di oggi prima dell'entrata × (1 + differenza dell'entrata)`, toccata se `massimo del minuto × (1 + differenza) ≥ S`; si paga `max(S, apertura × (1 + differenza)) × (1 + scarto)`. Uscita a tempo: si paga `apertura × (1 + differenza) × (1 + scarto)`.

La differenza si paga una volta per giro (dentro il prezzo di chi compra). **Una sola operazione per coppia per giorno**, la prima in ordine di tempo; se protezione e altro cadono nello stesso minuto vale la protezione.

**Notizie**: entro 5 minuti da 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020) o 9:30 (prima) e 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; e dalle decisioni in `banche_centrali.csv`, differenza e scarto **per 3** per l'esecuzione che cade lì.

**Prezzo mancante**: niente prezzo nella finestra, niente entrata; se manca quello dell'uscita si esce al primo dopo, contando la notte (`spese.notte`) se passano le 17:00. Si scrive quanti casi. Gli interessi normalmente non ci sono.

## Versioni (tre, la A è quella fissata)
| | Condizione di ieri | Protezione | Quota per operazione |
|---|---|---|---|
| **A (fissata)** | sì (80-20 degli autori) | ferma | 0,5 volte il conto |
| B | **nessuna**: ogni giorno, tutti e due i lati (ordine del proprietario: trading di ogni giorno) | ferma | 0,25 |
| C | sì | dopo che il prezzo è andato a favore quanto la distanza iniziale (entrata − protezione), dal minuto dopo la protezione passa al prezzo d'entrata (la nostra forma di «si alza la protezione») | 0,5 |

## Quote e leva
Quota sul valore del conto alle 17:00 del giorno prima. Somma delle posizioni aperte al massimo **5 volte il conto**. Per ogni valuta l'esposizione netta (comprata meno venduta, contando tutte e due le gambe) al massimo **1,5 volte il conto**. Un'entrata che supererebbe un limite si salta (ordine di arrivo; a parità, ordine alfabetico). Si scrivono i massimi raggiunti per valuta e quante entrate saltate. Partenza 10.000 $.

## Casi contati (2016-2024, senza guardare guadagni; conteggio approssimato sul prezzo di vendita, i due lati separati)
| Versione, gruppo | Operazioni l'anno | Anno minimo e massimo | Spesa mediana di un giro (con scarto, senza il per 3) | Distanza mediana della protezione |
|---|---|---|---|---|
| A, 28 | 577 | 487-629 | 0,027% | 0,17% |
| A, 48 | 937 | 769-1.021 | 0,034% | 0,18% |
| B, 28 | 3.629 | 3.302-3.780 | 0,027% | 0,16% |
| B, 48 | 6.156 | 5.560-6.489 | 0,034% | 0,16% |

Giorni con almeno un'operazione in A sulle 28: mediana 2, 95 casi su 100 fino a 8, massimo 16.

## Il conto a mente
**La fonte non dà un guadagno medio per le valute: quello qui sotto è un'ipotesi nostra, non un dato.** Ipotesi per A: 0,06% lordo a operazione (un terzo della distanza della protezione). Netto 0,06 − 0,028 = 0,032%; × quota 0,5 × 577 = **circa 9% l'anno**. Se il lordo è zero: circa −8% l'anno. Serve almeno 0,03% lordo solo per pareggiare. B, con 0,04% lordo: 3.629 × 0,25 × 0,013% = circa 12%, prima dei limiti.

**Come può chiudere in guadagno ogni anno**: centinaia di operazioni brevi su 28 coppie, senza interessi e senza restare la notte, con la perdita di ognuna limitata dalla protezione.

Probabilità di passare: bassa, 5 su 100 (idea pubblica e nota da trent'anni, spese pari a un sesto della protezione).

## L'esame (2016-2024)
Con `ricerca/esame.py` sulla serie giornaliera netta del gruppo delle 28: guadagno netto positivo, **nessun anno in perdita**, t robusto almeno 3, probabilità almeno 0,80, `sharpe_versioni` = gli Sharpe di A, B e C. Si giudica A; B e C contano nella probabilità e passano solo con lo stesso esame.

Accanto, senza decidere: mesi in guadagno su 100; perdita peggiore dentro il giorno; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (e 15 gennaio 2015 calcolato a parte, fuori dall'esame, con le differenze di gennaio 2016); quota di guadagno di ogni valuta; risultato con differenza doppia; compere e vendite separate; il conto con 20 punti in più di interesse sulla lira se ci sono notti.

Controllo a mano prima del calcolo intero: un acquisto, una vendita, una protezione, e una notte se ce n'è.

## Cosa deve succedere nel 2025-2026 (una volta sola, stesso codice)
Guadagno netto positivo sul periodo, 2025 e 2026 (fino al 30 ottobre) ciascuno non in perdita, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; lordo sotto la spesa; guadagno che sparisce con la differenza doppia si segnala in cima; guadagno che viene quasi tutto da una valuta o da pochi giorni (si segnala); esecuzioni impossibili nei controlli a mano.
