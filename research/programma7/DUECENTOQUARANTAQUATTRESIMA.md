# Prova 244 (HN)

# Prova (numero da dare) — HN: le monete nuove di Hyperliquid senza perpetuo su Binance, short contro il Bitcoin (la regola N3 della prova 30 su una piattaforma nuova)

Bozza di strategy-scout del 17 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**: nessun rendimento di queste monete è stato guardato, nessun
grafico, nessun conteggio degli eventi (la lettura di `research/data` è vietata allo scout). La esegue strategy-researcher (prima in modalità verifica); giudizio di
backtest-auditor se promettente. Idea nuova della coda (da numerare dalla sessione principale). **Non è F5** (evento, nessun segnale per rango): il cancello 0 è in sezione 7.

## 1. Il perché
* **N3 è l'unica strategia a eventi VALIDA del registro** (prova 30, Gate.io: +7,59% a evento su 449 monete, p 0,0001, positiva in ogni anno 2023-2026) ed è nel paper, ma ha poca
  materia prima: le monete nuove di Binance sono 2-3 al mese (letto l'11 novembre 2026). Serve una **seconda sorgente di monete nuove, tradabile, con storia dal 2023**.
* **Chi perde dall'altra parte, e perché**: sulle monete appena arrivate su una piattaforma di perpetui compra la folla attirata dalla novità (e chi ha avuto la moneta gratis la
  vende nelle settimane dopo): la moneta sale subito e poi, in media, scende. Fonti: Four Pillars (rapporto 2025, riportato da BitcoinWorld, **non verificato**: monete appena
  quotate su Upbit e Bithumb a −69% in media dalla quotazione); tesi Erasmus su 390 quotazioni incrociate su 11 borse nel 2020-2021 (rialzo prima della quotazione, negativo dal giorno 1;
  **letto solo il riassunto**); prove nostre 18 (monete nuove di Binance: la mediana scende, ma poche esplodono e lo short senza uscita perde), 30 (con l'uscita a +30% vince) e 140
  (a Hyperliquid arrivano monete già in corsa: +27% sul Bitcoin nella settimana prima).
* **Dato nuovo, mai usato**: le monete di Hyperliquid **senza** perpetuo di Binance. La 140 prende solo quelle che su Binance c'erano già (64 eventi) e la 135/137/172 usano il funding; nessuna
  prova ha guardato le monete nate su Hyperliquid (`--cerca Hyperliquid`: prove 135, 137, 140, 163, 172, 175; nessuna sulle monete nuove di Hyperliquid).
* **Fatto trovato oggi (17 dicembre 2026)**: l'interfaccia pubblica `meta` di Hyperliquid elenca anche i contratti **tolti** (`isDelisted`: 56 su 235) e le loro candele giornaliere
  restano (controllato su MATIC, RNDR, FTM, MKR: storia piena fino al giorno della chiusura). Quindi il difetto della 78 («le monete tolte mancano», sopravvivenza) qui non c'è.
* **I dubbi scritti prima**: (1) eventi pochi (cancello 0); (2) Hyperliquid quota anche monete vecchie su altre borse: lì l'effetto «moneta nuova» non c'è (si riporta la divisione,
  sezione 6); (3) le candele orarie di Hyperliquid arrivano solo alle ultime 5.000 ore: l'uscita a +30% si guarda sul massimo del giorno; (4) lo short su monete sottili ha scarti veri
  più alti di 0,10%: si riporta una versione con 0,25% di scarto; (5) N3 su Gate.io e questa prova possono contare le stesse monete (sezione 7).
* **Stima onesta su 1.000 USDT**: se riesce, +3-4% a evento dopo i costi, 35-50 eventi l'anno, 5% del conto per gamba (come N3 nel paper) = +60-90 USDT l'anno; probabilità 0,25
  (conferma su una piattaforma nuova di una regola già valida, ma con la 106 che non confermò la 105); **atteso circa 20 USDT l'anno**. Non è una strategia da punti percentuali al giorno.

## 2. Dati (fissi)
* **Elenco dei contratti**: `POST https://api.hyperliquid.xyz/info` con `{"type":"meta"}`: tutti i nomi di `universe`, compresi quelli con `isDelisted` vero. Se nel repo c'è già
  l'elenco scaricato per le prove 135/140, si usa quello solo se contiene anche i tolti; altrimenti si scarica di nuovo.
* **Candele giornaliere**: `{"type":"candleSnapshot","req":{"coin":<nome>,"interval":"1d","startTime":1672531200000,"endTime":1735689600000}}` (dal 1° gennaio 2023 al 31 dicembre 2024
  incluso; **nessuna richiesta oltre il 31 dicembre 2024**, `research/src/vault.py`, `controlla_serie`). Prima candela di una moneta = suo giorno 0.
* **Funding**: `{"type":"fundingHistory","coin":<nome>,"startTime":...,"endTime":...}` (orario; si ripete la richiesta a pezzi finché si copre la tenuta), per ogni moneta dell'evento e per BTC.
* **Binance, per sapere se la moneta c'è già**: il pannello di sviluppo (`research/src/vault.py`, `pannello_sviluppo`): una moneta «esiste su Binance» se ha una riga di prezzo o di
  funding a una data ≤ il giorno di ingresso. Abbinamento dei nomi: `XYZ` → `XYZUSDT`; `kXYZ` → `1000XYZUSDT`; `XYZ` → `1000XYZUSDT` se il primo non c'è (come la 73).
* **Per la divisione descrittiva**: le candele giornaliere di Gate.io già in casa (prova 27, `research/programma6`), solo fino al 31 dicembre 2024.

## 3. Gli eventi (fissi)
* Ogni contratto di `meta` con la prima candela giornaliera fra il **12 giugno 2023** (un mese dopo i primi dati, per non prendere le monete che c'erano già, come la 78) e il
  **30 novembre 2024** (così che 30 giorni di tenuta stiano dentro il 31 dicembre 2024).
* **Esclusi**: monete che su Binance «esistono» all'ingresso (sezione 2); contratti che non sono monete o sono monete stabili (`seconda.ESCLUSI` più USDC, USDT, FDUSD, USDE, DAI, PYUSD);
  contratti con meno di 20 candele in tutto; contratti la cui prima candela è il 1° gennaio 2023 (già presenti).
* Ogni esclusione si conta e si scrive nel rapporto.

## 4. Le due varianti (fisse, nessuna ricerca)
Per ogni evento: **short della moneta e long di BTC (perpetuo di Hyperliquid) per lo stesso valore**, 5% del conto per gamba, massimo 20 eventi aperti insieme (gli altri si saltano e si contano);
entrata all'apertura del giorno d'ingresso, uscita come sotto.
* **A (la N3 di sempre)**: ingresso all'apertura del giorno **7** (giorno 0 = giorno della prima candela). Uscita di protezione: il primo giorno, dal giorno d'ingresso in poi, il cui
  massimo è ≥ **+30%** sul prezzo d'ingresso: uscita a +30% **più 1%** di scarto (il prezzo salta), il Bitcoin alla chiusura di quel giorno; altrimenti uscita all'apertura del giorno **30 dopo
  l'ingresso**.
* **B (più presto)**: ingresso all'apertura del giorno **2**; stessa uscita di protezione; uscita finale all'apertura del giorno **30 dopo l'ingresso** (la 18 su Binance diceva che chi vende presto
  prende la mediana in discesa ma anche le esplosioni: qui c'è l'uscita).
* **Costi (fissati da prima)**: moneta 0,05% a mercato + **0,10%** di scarto all'entrata e all'uscita (come N3: moneta nuova); Bitcoin 0,05% + 0,01%; **funding vero di Hyperliquid** per le ore
  di tenuta, con il segno, su tutte e due le gambe (chi è short incassa il funding positivo). Costo di esecuzione a ordini limite: non si usa.
* **Versione severa (solo riportata, non giudica)**: scarto della moneta 0,25%.
* Per la **tenuta finale** al 31 dicembre 2024: le posizioni ancora aperte si chiudono alla chiusura del 31 dicembre 2024 e si contano come tali (non entrano nel giudizio se la tenuta è meno di 20 giorni; si contano).

## 5. Periodo
Sviluppo: eventi con prima candela dal 12 giugno 2023 al 30 novembre 2024, prezzi e funding **fino al 31 dicembre 2024**. Dal 1° gennaio 2025 **periodo chiuso** (`research/VAULT.md`): nessun uso.
Per aprirlo: prova promettente + revisione, una volta sola, stesso codice; condizione per passare lì: media a evento positiva e almeno la metà di quella dello sviluppo.

## 6. L'esame (scritto prima)
Per ogni variante, per evento (come le prove a eventi `trentesima.esame`, ricampionamento per settimana d'ingresso, 10.000 ricampionamenti, seme 2026): media a evento dopo i costi, intervallo, p a una
coda, mediana, quota vinti, quante volte scatta l'uscita, per anno (2023, 2024), nelle due metà per data, senza i 5 migliori, senza l'uscita (solo capire).
* **Controllo**: la stessa operazione (stesso giorno d'età, stesse monete) in 20 date a caso per moneta fra 60 e 365 giorni dopo l'evento, nei limiti del 31 dicembre 2024 (seme 2026); differenza e p.
* **Promettente se, per una variante, tutte** (due varianti: p ≤ 0,005 ciascuna): almeno **40 eventi** eseguiti; media a evento ≥ **+2,0%** dopo i costi con intervallo sopra zero e p ≤ 0,005; mediana positiva;
  2023 e 2024 positivi (anno con meno di 8 eventi: riportato e non giudicato); senza i 5 migliori ancora positiva; **differenza dal controllo ≥ +1,5% (p ≤ 0,05)**; ancora positiva con lo scarto severo 0,25%.
* **Se media negativa con p ≤ 0,02**: si scrive e basta; il verso opposto sarebbe una prova nuova (lezione della prova 11).
* **Descrittivo, non giudica**: divisione per moneta «già su Gate.io da più di 30 giorni prima dell'evento» contro «non su Gate.io o da meno di 30 giorni»; divisione per tipo di moneta (per nome: meme
  contro altre, a mano e dichiarata); la moneta contro il Bitcoin nei 7 giorni prima dell'evento; correlazione dei rendimenti per settimana con F5 e con la serie N3 della prova 30.
* **Famiglia**: nuova famiglia di prove a eventi «monete nuove su un'altra piattaforma» (parente di 30 e 140); conto +2 (due varianti), N sale di 1 se la sessione principale la tratta come una famiglia sola.

## 7. Cancello 0 (prima di ogni rendimento)
1. **Quanti eventi**: contare gli eventi che restano dopo le esclusioni, nello sviluppo. **Sotto 40: «inconcludente», si ferma, il conto sale di 1, nessun giudizio.**
2. **Contro F5 (stesso lato, non qualunque lato)**: F5 opera solo monete con perpetuo su Binance, quindi per costruzione nessun evento dovrebbe stare nelle sue liste. Si misura lo stesso: la quota degli eventi la cui
   moneta, nella settimana dell'ingresso, sta **sullo stesso lato (venduto)** nella lista di F5 del lunedì (a caso circa 25%); soglia: se sopra **40%**, la prova è «F5 con un altro nome» e si ferma.
   Correlazione per rango: non si può (nessun segnale per rango): al suo posto la correlazione dei rendimenti **per settimana** di HN (le sole settimane con eventi aperti) con F5 sulle stesse
   settimane: soglia **0,50** in valore assoluto; sopra, si ferma e si scrive; un valore molto **negativo** (sotto −0,30) si dice (è il contrario di F5).
3. **Contro N3 (prova 30)**: quota degli eventi la cui moneta compare fra gli eventi della 30 con data entro ±30 giorni; si riporta (non ferma): se sopra il 50% è la stessa informazione su un'altra
   borsa e la sessione principale la conta come una variante di 30, non come una famiglia nuova.
4. Il conteggio degli eventi e le quote si scrivono nel rapporto **prima** di calcolare un rendimento (il codice stampa i conti e si ferma; i rendimenti si calcolano in un secondo passo).

## 8. Confronto con F5 (se supera l'esame)
Come la regola delle compagne del 15 dicembre (prova 224): sulle settimane in comune, F5 da sola contro F5 + HN con quote fisse (HN 10% del conto, F5 il resto al 300%): rendimento, discesa, Sharpe; e F5 + 20% Bitcoin
come seconda base. Solo dopo il passaggio dell'esame e la revisione; niente ricerca di quote.

## 9. Cosa si consegna
`research/programma7/<nome>.py` (nome dato dalla sessione principale), `RISULTATI_<nome>.md`, `risultati_<nome>/` (eventi con moneta, giorno di prima candela, prezzo d'ingresso, uscita, rendimento delle due gambe, funding, costi,
motivo di uscita; esclusioni con il motivo), riga in `research/trials/`. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 scaricato né stampato.

## 10. Riga del registro proposta
`HN: le monete nuove di Hyperliquid senza perpetuo su Binance (la regola N3 della prova 30 su una piattaforma nuova; contratti tolti compresi, 12 giugno 2023 - 30 novembre 2024, sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025): short la moneta e long il Bitcoin, A al giorno 7, B al giorno 2, uscita a +30% o dopo 30 giorni; controllo in date a caso; inconcludente se sotto 40 eventi.`

## Nota della sessione principale (17 dicembre 2026)
Regole di strategy-scout del giro delle 08:17, committate dalla sessione principale prima di ogni calcolo (bozza:
`bozze/regole_n3_hyperliquid_2026-12-17.md`). Solo il periodo di sviluppo (`research/VAULT.md`). Se la prova riuscisse, operare su
Hyperliquid sarebbe una piattaforma nuova: la decide il proprietario.
