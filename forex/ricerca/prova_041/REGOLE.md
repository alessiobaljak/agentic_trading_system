# Prova 041: i tre schermi di Elder (tendenza del giorno, ritorno su candele da 1 a 4 ore)

Scritta il 1° gennaio 2027, giro delle 17:40 UTC, prima di ogni calcolo di guadagno. Fatti solo conteggi dei casi sul 2016-2024 (script in `forex/ricerca/dati/p041/tmp/conta.py`). Nessun risultato di altre prove visto.

## La domanda
Quando la tendenza del giorno è in salita e sulle candele più corte il prezzo è tornato giù, comprare appena riparte (e il contrario per vendere) guadagna dopo le spese?

## Perché dovrebbe funzionare, e chi paga
Dentro una tendenza di più giorni (tassi, coperture delle imprese, fondi che entrano a pezzi) chi vende durante il ritorno, per paura o per incassare, cede la valuta a chi la tiene nel verso della tendenza: è lui che paga. L'ordine a stop sopra l'ultima candela entra solo se il ritorno è finito.

## Fonte
Alexander Elder, «Trading for a Living», 1993, «Triple Screen Trading System». Il libro non è stato letto qui. Riassunti letti: `mql5.com/en/blogs/post/728417`, `dailyforex.com/forex-articles/2020/09/elder-triple-screen-system/151378`, `the7circles.uk/?p=23059`. Video di riferimento (solo titoli, YouTube, serie in sei parti «Alexander Elder's Triple Screen Trading Strategy», autore e data non verificati: `youtube.com/watch?v=yWLMltYowMo`).

La regola dell'autore: **primo schermo**, la tendenza sul periodo più lungo (pendenza dell'istogramma del MACD), e si opera solo in quel verso; **secondo**, sul periodo medio un oscillatore dà il ritorno (fra quelli proposti lo stocastico; l'indice di forza vuole i volumi, che le valute non hanno); **terzo**, ordine a stop uno scatto oltre il massimo dell'ultima barra, abbassato a ogni barra finché non entra; protezione uno scatto sotto il minimo del giorno dell'entrata o del giorno prima; spostarla presto al prezzo d'entrata; incassare quando l'oscillatore arriva all'altro estremo.

**Scelte nostre**: l'autore usa settimana e giorno con un rapporto di circa 5; qui tendenza sul giorno e ritorno su 4, 2 o 1 ora (richiesta del proprietario); stocastico 5 e 3 con soglie 30 e 70 (ricordo del libro, non verificato: altre fonti dicono 20 e 80); «il giorno prima» diventa le due candele prima; uscita se la tendenza del giorno gira; quote.

**Parenti** (nomi, senza numeri): forex 16 (primo ritorno dentro una tendenza forte, Raschke e Connors: lì la domanda è il **primo** ritorno dopo una forza misurata; qui la tendenza viene da un periodo diverso, il giorno, e vale ogni ritorno); crypto 39 (tendenza del giorno e ritorno a 4 ore su un altro mercato; le valute hanno chi è costretto a scambiare e spese e interessi diversi).

## Dati
Prezzi a un minuto HistData con `ricerca/dati.py` (prezzo di vendita). Sviluppo 2016-2024; il 2015 solo per dare storia agli indicatori (`dati.minuti(coppia, range(2015, 2025))`). Spese: `ricerca/spese.py`. Banche centrali: `ricerca/banche_centrali.csv`. Tutto già presente, gratuito.

## Gruppo di coppie (deciso prima)
* **Giudicato**: le 28 coppie fra le otto valute più scambiate (`coppie.PRINCIPALI + coppie.INCROCI`).
* **Accanto**: tutte le 48, e ogni coppia da sola (posizione 1 volta il conto). Una coppia da sola passa solo se supera l'esame con `sharpe_versioni` = gli Sharpe di tutte le 48 coppie per tutte le versioni. I cambi legati (`coppie.LEGATE`) restano nel calcolo e si segnalano.

## La regola, passo per passo
**Primo schermo (il giorno)**: giornate 17:00-17:00 di New York, lunedì-venerdì, valide con almeno 60 minuti. Chiusure giornaliere; MACD = media esponenziale 12 meno 26 (`ewm(span=n, adjust=False)`); istogramma = MACD meno la sua media esponenziale 9. Durante la giornata di oggi la tendenza è **su** se l'istogramma di ieri è maggiore di quello dell'altro ieri, **giù** se minore, nessuna se uguale.

**Le candele**: da 4, 2 o 1 ora (secondo la versione), che cominciano dalle 17:00 di New York; valgono se ogni ora ha almeno 15 minuti presenti. Si conoscono solo alla fine.

**Secondo schermo**: `grezzo = 100 × (chiusura − minimo di 5 candele) / (massimo di 5 − minimo di 5)`; `K` = media semplice delle ultime 3 di `grezzo` (se massimo = minimo, nessun valore). Alla chiusura di una candela: tendenza su e `K < 30` apre l'attesa di **acquisto**; tendenza giù e `K > 70` apre l'attesa di **vendita**.

**Terzo schermo (acquisto; la vendita è lo specchio)**:
1. Livello = massimo (prezzo di vendita) della candela che ha aperto l'attesa, `× (1 + scarto)` («uno scatto sopra»).
2. Dopo ogni candela chiusa senza entrata: livello = il minore fra il livello e `massimo di quella candela × (1 + scarto)`.
3. L'attesa si annulla alla chiusura di una candela se la tendenza non è più su o se `K > 70`.
4. **Entrata**: primo minuto, dalla candela dopo, con massimo ≥ livello. Prezzo pagato `max(livello, apertura del minuto) × (1 + differenza) × (1 + scarto)`. Nessuna entrata fra le 16:55 e le 18:00 di New York, per acquisti e vendite.
5. **Protezione**: S = il minimo fra i minimi delle due candele chiuse prima di quella d'entrata e il minimo della candela d'entrata fino al minuto prima, `× (1 − scarto)`, in prezzo di vendita. Toccata se il minimo di un minuto (compreso quello dell'entrata) è ≤ S; si vende a `min(S, apertura) × (1 − scarto)` (nel minuto dell'entrata a `S × (1 − scarto)`).
6. **Pareggio**: R = prezzo d'entrata − S. Quando il massimo di un minuto dopo l'entrata raggiunge entrata + R, dal minuto dopo la protezione passa al prezzo d'entrata.
7. **Incasso**: alla chiusura di una candela con `K ≥ 70` si vende al primo prezzo dopo.
8. **Tendenza girata**: se alle 17:00 la tendenza di domani non è più su, si vende al primo prezzo dalle 18:00 di New York (dal venerdì: la domenica).

**Vendita**: livello = minimo `× (1 − scarto)`, che può solo salire; incasso `livello o apertura se peggiore, × (1 − scarto)`; protezione in prezzo d'acquisto `S = massimo (delle tre candele come sopra) × (1 + scarto) × (1 + differenza dell'entrata)`, toccata se `massimo del minuto × (1 + differenza) ≥ S`, si paga `max(S, apertura × (1 + differenza)) × (1 + scarto)`; pareggio a entrata − R in prezzo d'acquisto; incasso con `K ≤ 30`; ogni chiusura a mercato paga `prezzo × (1 + differenza) × (1 + scarto)`.

La differenza si paga una volta per giro (dentro il prezzo di chi compra). Una posizione per coppia alla volta; una nuova attesa si apre solo da una candela chiusa dopo l'uscita. Nessun limite di durata; il 31 dicembre 2024 si chiude tutto. Protezione e altro nello stesso minuto: vale la protezione. Interessi di ogni notte con `spese.notte` (tripla come in tabella).

**Notizie**: entro 5 minuti da 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020) o 9:30 (prima) e 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; e dalle decisioni in `banche_centrali.csv`, differenza e scarto **per 3** per l'esecuzione che cade lì.

**Prezzo mancante**: se la candela non è valida non dà segnale e non sposta il livello; una uscita senza prezzo si fa al primo dopo, contando le notti. Si scrive quanti casi.

## Versioni (tre, la A è quella fissata): cambia solo la candela del secondo e terzo schermo
**A (fissata) 4 ore**; B 2 ore; C 1 ora. Le ore 4 sono le più vicine al rapporto di 5 dell'autore.

## Quote e leva
**0,25 volte il conto** per posizione (valore del conto alle 17:00 del giorno prima). Somma al massimo **5 volte il conto**; per ogni valuta esposizione netta al massimo **1,5 volte**. Un'entrata che supererebbe un limite si salta e l'attesa si annulla (ordine di arrivo; a parità, ordine alfabetico). Si scrivono i massimi per valuta e le entrate saltate. Partenza 10.000 $.

## Casi contati (2016-2024; senza protezioni né prezzi d'uscita, quindi approssimati)
| Candela, gruppo | Operazioni l'anno | Anno minimo e massimo | Spesa mediana e media di un giro (senza il per 3) | Durata mediana | Distanza mediana della protezione |
|---|---|---|---|---|---|
| 4 ore, 28 | 1.685 | 1.361-1.798 | 0,030% e 0,042% | 4 candele | 0,25% |
| 4 ore, 48 | 2.675 | 2.157-2.874 | 0,038% e 0,061% | 4 | 0,24% |
| 2 ore, 28 | 4.080 | 3.135-4.316 | 0,029% e 0,036% | 5 | 0,17% |
| 1 ora, 28 | 7.777 | 6.935-7.996 | 0,030% e 0,034% | 7 | 0,12% |

Posizioni aperte in media sulle 28: circa 6 (4 ore), 9 (2 ore), 11 (1 ora).

## Il conto a mente
**L'autore non dà un guadagno medio: quello qui sotto è un'ipotesi nostra, non un dato.** Ipotesi per A: 0,08% lordo a operazione (un terzo della distanza della protezione). Netto 0,08 − 0,042 spesa − 0,003 interessi = 0,035%; × 0,25 × 1.685 = **circa 15% l'anno**. Se il lordo è zero: circa −19% l'anno. Serve almeno 0,045% lordo per pareggiare. B con 0,05% lordo: circa 13%; C con 0,035% lordo: circa zero.

**Come può chiudere in guadagno ogni anno**: tante operazioni nei due versi su 28 coppie, perdite tagliate vicino, senza dipendere dal fatto che il dollaro salga o scenda in quell'anno.

Probabilità di passare: bassa, 5 su 100 (regola famosa e pubblica; le tendenze delle valute sono deboli in molti anni).

## L'esame (2016-2024)
Con `ricerca/esame.py` sulla serie giornaliera netta del gruppo delle 28, posizioni aperte valutate ogni giorno alle 17:00: guadagno netto positivo, **nessun anno in perdita**, t robusto almeno 3, probabilità almeno 0,80, `sharpe_versioni` = gli Sharpe di A, B e C. Si giudica A; B e C contano nella probabilità e passano solo con lo stesso esame.

Accanto, senza decidere: mesi in guadagno su 100; perdita peggiore dentro il giorno; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (e 15 gennaio 2015 calcolato a parte, fuori dall'esame, con le differenze di gennaio 2016); quota di guadagno di ogni valuta; risultato con differenza doppia; acquisti e vendite separati; parte degli interessi; sulle 48, il conto con 20 punti in più di interesse per chi è venduto in lire (se cambia l'esito, in cima).

Controllo a mano prima del calcolo intero: un acquisto, una vendita, una protezione, una notte di interessi (una coppia con il dollaro davanti e una con il dollaro dietro).

## Cosa deve succedere nel 2025-2026 (una volta sola, stesso codice)
Guadagno netto positivo sul periodo, 2025 e 2026 (fino al 30 ottobre) ciascuno non in perdita, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; lordo sotto la spesa; guadagno quasi tutto da una valuta, da un anno o da un solo verso (si segnala); guadagno che sparisce con la differenza doppia (si segnala in cima); esecuzioni impossibili nei controlli a mano.
