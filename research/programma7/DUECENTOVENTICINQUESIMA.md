# Prova 225: le liquidazioni vere di ogni moneta, giorno per giorno (Coinalyze)

Regole di strategy-scout del 15 dicembre 2026 (giro delle 08:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_liquidazioni_vere_giornaliere_2026-12-15.md`). **Aspetta la chiave** del servizio (iscrizione del proprietario).

Regole scritte il 15 dicembre 2026 da strategy-scout, **prima di ogni calcolo e prima di avere la chiave**. Idea 133 (la 112 aveva solo una stima). Da committare e numerare dalla
sessione principale. Nessun risultato guardato. Parte solo quando la chiave gratuita di Coinalyze c'è.

## Perché (chi perde dall'altra parte)
Una liquidazione è una vendita (o un acquisto) **obbligata**: il motore della borsa chiude la posizione a qualunque prezzo. Chi è liquidato perde due volte (la posizione e lo scarto
di prezzo); chi fornisce l'altro lato a prezzo scontato guadagna il ritorno dell'urto, se l'urto è solo spinta di prezzo e non notizia. È la stessa logica di Brunnermeier e Pedersen
(RFS 2009, «Market liquidity and funding liquidity», letto a memoria) e dei lavori sulle vendite forzate: il prezzo si allontana e poi rientra. La prova 112 lo ha provato **con
una stima** (prezzo giù del 5% e posizioni aperte giù del 5% in un'ora): +0,15% a operazione, p 0,33 sull'1 ora. Ora c'è il dato vero, ma **solo a giorni** (vedi limiti): è
una prova diversa (a giorni, fra le monete, con le liquidazioni vere di tutte le borse), non la stessa. Fonti video, solo come idea (non provano nulla): «Most Powerful
Liquidation-Based Crypto Trading Strategy Explained» (youtube.com/watch?v=vxIZnLVfoBk; autore, data e regole non letti: solo il titolo e la descrizione dai risultati di ricerca del
15 dicembre 2026). Contro: le inversioni di un giorno fra monete sono già no (prove 24, 31, 67, 85; G9 e G21); questa prova deve battere quelle con un dato nuovo.

## Il dato (serie che serve, limiti noti)
* Interfaccia pubblica: `https://api.coinalyze.net/v1` (documentazione `https://api.coinalyze.net/v1/doc/`), chiave nel parametro o intestazione `api_key`, **40 chiamate al
  minuto** per chiave (se si supera: errore 429 con `Retry-After`).
* `GET /future-markets` (elenco dei contratti e dei simboli), poi `GET /liquidation-history?symbols=…&interval=daily&from=…&to=…&convert_to_usd=true`: per ogni giorno `t`, `l` =
  liquidazioni di posizioni **long** (dollari), `s` = liquidazioni di posizioni **short** (dollari).
* **Limite che decide tutto**: la documentazione dice che per gli intervalli dal minuto alle 12 ore restano **solo 1.500-2.000 punti**, e i vecchi si cancellano ogni giorno;
  **per il giorno non si cancella niente**. Quindi lo storico del periodo di sviluppo c'è solo **a giorni**. L'ora (la 112) non si può rifare sul passato: se si vuole, va **salvata dal
  giorno in cui arriva la chiave** (un file al giorno, 62-83 giorni di ore restano sempre scaricabili): da dire alla sessione principale.
* Da quando c'è storia: **non verificato** (non ho la chiave). Si scrive nel risultato, moneta per moneta, la prima data con dati. Regola: il periodo comincia al 4 gennaio 2021 o alla
  prima data con almeno 40 monete con la serie, se dopo; se lo sviluppo risulta più corto di 3 anni (dopo il 1° gennaio 2022), la prova è **inconcludente** e si guarda solo in avanti.
* Simbolo per moneta: il contratto **aggregato su tutte le borse** in dollari (suffisso `.A`, se `future-markets` lo elenca); se manca, il contratto di Binance. La scelta si scrive prima del calcolo e **vale per tutte le monete**. Un'osservazione: Binance
  dà come liquidazione solo l'ultimo ordine di ogni secondo, quindi i totali sono una stima per difetto; il segnale è relativo e si confronta fra monete, non in valore assoluto.

## Universo e segnale
* Le 100 monete con più volume in dollari sui perpetui di Binance, riscelte ogni lunedì sulla settimana prima (come le prove recenti; includere anche quelle tolte dopo), con la serie di
  liquidazioni presente per il giorno e per i 30 giorni prima.
* Per la moneta *i* e il giorno *d* (UTC, il giorno è chiuso a mezzanotte): `x(i,d) = (L − S) / V`, con L e S le liquidazioni long e short del giorno e V il volume in dollari del perpetuo
  di Binance di quel giorno (candele a 1 giorno). **Alto = vendite forzate di long**.
* Esecuzione: ordini a limite all'apertura delle 00:00 UTC del giorno *d+1* (costi 0,02% a limite per lato, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre; ordini non eseguiti: come le prove recenti con
  ordine limite per un'ora, poi a mercato 0,05%; funding vero).

## Le 3 varianti fisse (nessun'altra dopo i risultati)
* **A, giornaliera fra le monete**: long il 20% con *x* più alto, short il 20% con *x* più basso (vendite forzate di short), pesi uguali, **un giorno**, ogni giorno. Esposizione ogni lato 100% (come F5 a 200%).
* **B, a tre giorni**: come A ma ogni giorno entra un terzo del capitale, ogni parte tenuta 3 giorni (meno spese).
* **C, solo acquisto su Bitcoin ed Ether**: giorno in cui la somma di L su BTC+ETH divisa per il volume è sopra il **90° percentile dei 90 giorni prima** (solo passato) **e** L > S; si compra 50% BTC + 50% ETH
  all'apertura dopo, 2 giorni, protezione −15%; altrimenti niente. È la sola che guadagna quando il mercato sale per un motivo proprio (chi compra la capitolazione).
Fissi: 20%, 3 giorni, 90°percentile, 90 giorni, 2 giorni. Le 3 varianti contano come **una famiglia** (stesso dato).

## Cancello 0 contro F5 e G1 (prima di ogni rendimento; lezione delle prove 189-196)
Per A e B, ogni giorno: (1) **quota sullo stesso lato**: parte delle monete long di A che sono long anche in F5 (lista in vigore quel giorno), e lo stesso per gli short; a caso circa 20%; (2) **correlazione per rango**
fra *x* e il punteggio di F5 (il funding come nel codice di F5), media dei giorni. **Si ferma** se la quota sullo stesso lato supera 35% su un lato, o se |correlazione media| supera 0,30; se la correlazione è
sotto −0,30 si scrive «è il contrario di F5» (come la 193) e la prova è comunque una prova nuova. Per C: correlazione fra i rendimenti giornalieri di C (anche con zeri) e quelli di G1 sugli stessi giorni, soglia 0,30, ed è
detta apertamente la correlazione col Bitcoin.

## Il periodo
Sviluppo: dalla prima data utile (vedi sopra) al **31 dicembre 2024**. Dal 1° gennaio 2025 **chiuso** (`research/VAULT.md`; dati con `research/src/vault.py`): si apre una volta sola, per una prova
che ha passato esame e revisione, con lo stesso codice. Se Coinalyze non copre lo sviluppo: misura in avanti dal giorno della chiave, giudicata non prima di 365 giorni (ma con 90 giorni si può dire «inconcludente»).

## Condizione «promettente» (scritta ora, tutte devono valere, sullo sviluppo; per variante)
1. Dopo i costi (limite + scarto + funding vero) **rendimento annuo positivo**, **ogni anno positivo**, t robusto da 3, **Sharpe corretto almeno 0,80** con V simmetrica e giorni efficaci
   (`asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`, `research/programma6/ASTICELLA.md` sezione 7); conto delle prove: 1 famiglia nuova.
2. Prima dei costi la media a operazione positiva: **se prima dei costi è sotto 0,05% al giorno (A) o 0,10% a operazione (C), no**, perché i costi dei ritorni a ogni giorno la mangiano (lezione delle 112, 71).
3. **Senza i 10 giorni migliori** il rendimento resta positivo.
4. Per C: **parte nuova a mercato fermo** = rendimento di C meno (giorni in posizione × media giornaliera di Bitcoin e Ether del periodo) positiva con t robusto almeno 2; e almeno **40 eventi** nello sviluppo (sotto: inconcludente).
5. **Regola delle compagne** (15 dicembre, prova 224) come strada alternativa per una variante che perde in qualche anno: accanto a F5 con quote fisse 90/10, 80/20, 70/30, deve battere in Sharpe e non peggiorare la discesa di più di 5 punti la base da sola **e** la base + 20% Bitcoin, in tutte e tre le quote.
6. Il cancello 0 passato. Un'idea che passa è «promettente», non «valida»: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## Cosa si consegna
`RISULTATI_<numero>.md`, il codice `<numero>.py`, le serie in una cartella accanto, ogni variante in `research/trials/` (anche se no); il primo giorno con dati per moneta; la correlazione con il Bitcoin; anno per anno.
Atteso (stima mia, USDT l'anno su 1.000 se riesce / probabilità / atteso): A e B +300 / 0,03 / circa 9 (le inversioni di un giorno sono già no; qui il dato è nuovo); C +150 / 0,04 / circa 6.
