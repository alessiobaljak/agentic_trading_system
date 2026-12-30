# Prova 321 — la rottura dell'area di rumore in giornata su Bitcoin ed Ether (idea 341)

Regole scritte il 30 dicembre 2026 da strategy-scout, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio lo dà backtest-auditor. Strategia
indipendente: chi la calcola non guarda i risultati di altre.

## Fonte e perché
* Zarattini, Aziz e Barbon, «Beat the Market: An Effective Intraday Momentum Strategy for S&P500 ETF (SPY)», Swiss Finance Institute 24-97, 2024 (rivisto nel 2025),
  https://www.alexandria.unisg.ch/entities/publication/71ef0a23-34e3-4b37-a8d7-d98285579662 . Le formule qui sotto sono scritte dalla conoscenza dello studio e dai riassunti
  letti in rete (banda a 14 giorni, controlli ogni mezz'ora, uscita con banda e prezzo medio dei volumi, piatti a fine giornata): **il testo originale non è stato ricontrollato
  riga per riga** (il blocco delle prove indipendenti ha fermato la ricerca nel testo). La verifica prima del calcolo lo confronti, se può. Controllo della sessione principale, stesso giorno: il riassunto di CXO Advisory
  (https://www.cxoadvisory.com/?p=45565) conferma banda dall'apertura con il movimento medio alla stessa ora dei 14 giorni prima, correzione del salto, uscita al più stretto fra banda e prezzo medio dei volumi.
* Sulle monete non è stato trovato uno studio serio dello stesso metodo: c'è una prova di un sito indipendente (ripbacktest.com) sul Bitcoin con le regole delle azioni, di cui
  qui non si usa nessun numero.
* **Chi paga**: dentro la banda del movimento normale per quell'ora il prezzo è rumore; fuori, c'è uno squilibrio di ordini più grande del solito (liquidazioni, chi insegue, chi
  deve coprirsi) che tende a continuare fino a fine giornata. Paga chi vende allo scoperto o compra contro la spinta, e chi è chiuso per forza.
* **Contro**: le monete tornano spesso indietro in giornata e i costi a mercato pesano molto su una strategia che entra circa due volte al giorno per moneta.

## Parenti (solo nomi) e domanda diversa
Prove 310, 34, 37, 54, 184; idee 340, 180; azioni 89. Domanda nuova: **il movimento oltre il normale per quell'ora del giorno, su un mercato aperto 24 ore, continua?**

## Che cosa è «inizio giornata»
* **A e B: le 00:00 UTC.** È l'ora in cui chiude la candela giornaliera che tutti guardano, si azzerano il prezzo medio dei volumi sui grafici, i limiti giornalieri di molti
  operatori e c'è un regolamento del funding: il riferimento più condiviso di un mercato senza campanella.
* **C: le 09:30 di New York**, solo dal lunedì al venerdì: è la copia fedele dello studio, nelle ore in cui entrano fondi quotati e grandi operatori americani.

## Dati e periodo
* Sviluppo fino al **31 dicembre 2024**; settimane di esame dal 4 gennaio 2021 al 29 dicembre 2024. Nessun file dal 2025.
* **Da scaricare** (sessione principale, in `research/data/p321`): candele a 30 minuti dei perpetui,
  `https://data.binance.vision/data/futures/um/monthly/klines/<SIMBOLO>/30m/<SIMBOLO>-30m-<AAAA-MM>.zip` per `BTCUSDT` e `ETHUSDT`, da 2020-12 a 2024-12: **98 file**.
* Funding: `research.programma6.seconda._regolamenti(simbolo, api=False)`, tagliato al 2024.
* Il pannello giornaliero non si usa: i buchi di P72 non toccano questa prova. Se nei file a 30 minuti manca una candela: a quel controllo non si decide (la posizione resta), si
  esegue alla prima candela disponibile; se manca l'apertura della giornata, quella giornata è saltata. Una giornata con candele mancanti non entra nelle medie dei 14. Si contano.

## La banda (tutte e tre)
* `O` = apertura della prima candela della giornata. A ogni controllo all'ora `h` (fine di una candela da 30 minuti): `P(h)` = chiusura di quella candela.
* `m(g,h) = |P(h) / O - 1|`. `s(h)` = media di `m(g,h)` alla stessa ora sui **14** giorni di prima (in C: i 14 giorni di borsa di prima), giorno di oggi escluso.
* Alto `U(h) = max(O, P_prec) × (1 + s(h))`, basso `L(h) = min(O, P_prec) × (1 - s(h))`. `P_prec` = in A e B la chiusura della candela prima delle 00:00; in C il prezzo alle 16:00
  di New York del giorno di borsa prima (correzione del salto, come nello studio).
* `V(h)` = prezzo medio pesato per i volumi dall'inizio giornata a `h` (volume in USDT / volume in moneta delle candele).
* Moltiplicatore della banda 1, 14 giorni e controlli ogni 30 minuti: i valori dello studio, non si cercano.

## Le tre varianti (fisse)
| | A | B | C |
|---|---|---|---|
| Giornata | 00:00 UTC, tutti i giorni | come A | 09:30-16:00 New York, lunedì-venerdì |
| Controlli | ogni 30 minuti dalle 00:30 alle 23:00 | come A | alle 10:00, 10:30, ... 15:30 |
| Lungo se | `P > U` | `P > max(U, V)` | come B |
| Corto se | `P < L` | `P < min(L, V)` | come B |
| Altrimenti | piatti | piatti | piatti |
| Uscita di fine giornata | chiusura della candela delle 23:30 | come A | apertura delle 16:00 |
| Perché | la regola chiesta: si esce quando si rientra | l'uscita più stretta dello studio | la copia dello studio |

A ogni controllo la posizione voluta è quella della tabella: se cambia si scambia alla **prima apertura dopo il segnale** (l'apertura della candela che comincia a `h`), anche da
lungo a corto. Si può rientrare nella stessa giornata. L'ora di New York segue l'ora legale (`America/New_York`); le feste di borsa contano come giorni normali.

## Dimensione (conto da 1.000 USDT)
* Ogni moneta vale `capitale × 0,5 × min(2; 2% / σ)`, con `σ` = deviazione standard dei rendimenti giornalieri (chiusura a mezzanotte UTC) dei 14 giorni prima: è il bersaglio di
  movimento del 2% dello studio, diviso fra le due monete. Il tetto è 2 e non 4 per non superare in tutto due volte il capitale.
* La quantità si fissa all'entrata e non si ritocca fino all'uscita. Minimi di Binance (BTC 100, ETH 20 USDT): un ordine sotto il minimo non si manda e si conta. Garanzia
  incrociata.
* **Stop di emergenza** (ordine di protezione a mercato, sempre presente in Binance) a `3 × σ` contro dal prezzo d'entrata: non è dello studio, serve se il prezzo salta fra due
  controlli. Se la candela apre già oltre, si esce all'apertura. Dopo uno stop quella moneta resta ferma fino al giorno dopo.

## Costi
Ogni entrata e uscita a mercato: 0,05% più scarto 0,01% (BTC ed ETH), cioè 0,12% andata e ritorno. Niente ordini limite: la rottura non aspetta. Funding vero per le posizioni aperte
da prima dell'istante del regolamento (in A e B quelli delle 08:00 e 16:00; alle 00:00 si è piatti; un'entrata eseguita nello stesso istante non lo paga).

## Controlli scritti prima
1. **Una barra di ritardo**: ogni ordine deciso da un controllo si esegue all'apertura della candela dopo (30 minuti più tardi); l'uscita di fine giornata di A e B resta
   dov'è, in C va alle 16:30. Per tutte e tre.
2. **Riferimento «banda piatta»**: stesse regole, ma `s(h)` sostituita dalla media di `s(h)` su tutte le ore di controllo di quella giornata (stessa larghezza media, senza il
   disegno per ora). Dice se il guadagno viene dal confronto con la stessa ora, che è il motivo dichiarato. Non è una variante e non entra nell'esame. Se guadagna almeno quanto la
   variante, si scrive che il motivo dichiarato non regge e si chiede al proprietario prima di andare avanti.
3. Risultato diviso fra lungo e corto, per moneta, e correlazione giornaliera con il tenere BTC ed ETH.
4. Lordo senza costi accanto al netto, numero di scambi e costi per anno.
5. Cancello sui dati: candele mancanti e giornate saltate riportate; oltre il 2% delle giornate di un anno ci si ferma.

## Il giorno in cui crolla tutto il mercato
La regola va corta alla rottura verso il basso: in un crollo a senso unico guadagna. Perde nel rimbalzo improvviso o nel salto fra due controlli: con l'esposizione massima (2 volte il
capitale) un movimento contrario del 10% costa il 20% del conto. Lo stop di emergenza limita la perdita a circa `3 × σ × esposizione`: con la dimensione scritta e il tetto non
raggiunto è il 3% del capitale per moneta (3 × 2% × 0,5), 6% con le due monete insieme, di più se il prezzo salta oltre lo stop. In un crollo `σ` sale e la posizione si
rimpicciolisce dal giorno dopo. Si riportano i 5 giorni peggiori e il 19 maggio 2021, 9 novembre 2022, 5 agosto 2024.

## Casi contati (controlli a ore piene con le candele a 1 ora, variante A; nessun rendimento)
| anno | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|
| BTC: giorni con almeno un segnale / entrate | 325 / 697 | 304 / 655 | 306 / 656 | 321 / 721 |
| ETH: giorni con almeno un segnale / entrate | 331 / 699 | 310 / 668 | 322 / 663 | 327 / 729 |
| C: giornate di borsa (lunedì-venerdì) per moneta | 261 | 260 | 260 | 262 |

Con i controlli ogni 30 minuti le entrate saranno di più. Costo indicativo, solo aritmetica: circa 700 entrate l'anno per moneta, su circa un terzo del capitale, allo 0,12% fanno
almeno il 25-30% del capitale l'anno per moneta: il lordo deve essere molto grande.

## Esame
Serie netta del conto (le due monete insieme), `controlla_serie` prima di salvare. Verdetto `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]`
(`research/programma6/asticella.py`): netto positivo, ogni anno positivo, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie della strategia. Si riportano
tutte e tre. I numeri che leggono serie di altre prove non si guardano.

## Il periodo chiuso (scritto ora)
Si apre solo dopo esame superato e PASS del revisore, con lo stesso codice. Variante: quella passata (se più di una, il t più alto nello sviluppo, scritta prima di aprire).
Passa con netto positivo nel 2025, netto positivo nel 2026 e Sharpe annuo dei due insieme almeno 0,5. Solo allora il paper.

## Cosa si consegna
`trecentoventunesima.py`, `RISULTATI_TRECENTOVENTUNESIMA.md` (per variante e per anno: netto, lordo, spese, funding, entrate, durata media, quota vinte, vincita e perdita medie,
uscite per tipo, perdite peggiori, discesa più grande, conto ai prezzi peggiori, i controlli), le tre varianti in `research/trials/`.

## Cosa non si guarda
Risultati di altre prove, registro (tranne i nomi), diario, leve, misure in avanti; niente dal 2025. Orari, giorni, moltiplicatore e bersaglio non si ritoccano dopo aver visto i numeri.

## Dati scaricati
Dalla sessione principale con `trecentoventesima_scarico.py 321` (elenco e impronte in `trecentoventesima_scarico.json`, voce `321`): `research/data/p321/BTCUSDT-30m.csv` ed `ETHUSDT-30m.csv`, 143.232 candele fino al 31 dicembre 2024, stesse colonne. Il ricercatore non scarica niente.

## Chiuso prima del calcolo
Verifica di strategy-researcher del 30 dicembre 2026, senza rendimenti; scelte adottate dalla sessione principale prima del calcolo. Dove precisano il testo sopra, valgono queste. Dati: 71.616 candele per moneta, nessuna mancante, nessuna giornata saltata.

1. **Banda**: `P(h)` = chiusura della candela che finisce a `h`; `V(h)` = somma del volume in USDT / somma del volume in moneta dalla prima candela della giornata fino a quella compresa; `O` = prima apertura; disuguaglianze strette. Si esegue all'apertura della candela che inizia a `h`.
2. **Controlli**: A e B 46 al giorno (00:30-23:00; alle 23:30 non si decide, si esce a quella chiusura). C 12 al giorno (10:00-15:30), ora legale di New York, feste e mezze giornate normali; `P_prec` = chiusura delle 15:30 del giorno di borsa prima (il lunedì, il venerdì).
3. **14 giorni**: le ultime 14 giornate complete precedenti. Candela a volume zero = presente.
4. `σ`: rendimenti semplici fra chiusure a mezzanotte UTC, deviazione campionaria su 14, fino alla mezzanotte che precede la giornata (in C quella dello stesso giorno).
5. **Stop di emergenza**: prezzo d'entrata con lo scarto × (1 ∓ 3σ), raggiunto basta, anche nella candela d'entrata; al livello, o all'apertura se già oltre, con i costi. Ordine nella candela: stop se l'apertura è oltre; uscita, inversione o entrata all'apertura; stop sui massimi e minimi; uscita di fine giornata. Dopo uno stop quella moneta è ferma fino alla giornata dopo.
6. **Capitale**: conto a mercato all'istante, dopo le uscite e prima dei costi delle entrate, uguale per le due monete se entrano insieme. Il minimo di Binance blocca solo le entrate. **Passo di quantità**: il conto delle regole non arrotonda; accanto, come controllo, lo stesso conto con la quantità arrotondata per difetto a 0,001 BTC e 0,001 ETH
   (il passo di Binance), perché con 1.000 USDT su Bitcoin pesa.
7. **Funding**: valore all'apertura della candela del regolamento (istante arrotondato al minuto). Chi esce o inverte in quell'istante paga sulla posizione vecchia, chi entra no. In C conta solo quello delle 16:00 UTC.
8. **Ritardo**: entrate, uscite e inversioni 30 minuti dopo, stop non ritardato; in C l'ordine delle 15:30 va alle 16:00 e l'uscita finale alle 16:30.
9. **Banda piatta**: media delle `s(h)` dei 46 (o 12) controlli della stessa giornata, tutte da giornate precedenti. «Guadagna almeno quanto» = netto annuo 2021-2024.
10. **Settimane**: ordini dal 4 gennaio 2021 al 29 dicembre 2024, conto unico composto da 1.000 USDT, 208 settimane.
11. **Lordo**: stesse operazioni e quantità senza commissioni, scarto e funding. **Prezzi peggiori**: conto valutato al minimo (lungo) o massimo (corto) di ogni candela. Correlazione giornaliera con metà BTC e metà ETH e con ciascuno.
12. **Cancello a 30 minuti** (segnali senza stop né ritardo, giornate con segnale / entrate nel 2021 | 2022 | 2023 | 2024, deve coincidere): A BTC 344/975 | 318/918 | 328/943 | 336/1035; A ETH 339/974 | 327/932 | 333/937 | 336/1022; B BTC 344/1027 | 317/985 | 328/1034 | 336/1117; B ETH 339/1029 | 327/1018 | 333/1021 | 336/1090;
    C BTC 150/209 | 143/205 | 143/194 | 158/235; C ETH 151/219 | 126/191 | 148/216 | 153/234.
