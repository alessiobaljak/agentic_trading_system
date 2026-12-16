# Prova 231 (GX): il funding di Gate.io contro quello di Binance, al contrario, fra le monete (conferma su una piattaforma nuova della prova 135/137)

Regole di strategy-scout del 16 dicembre 2026 (giro delle 08:17), **scritte prima di ogni calcolo**, committate dalla sessione principale (bozza: `bozze/regole_funding_gate_contro_binance_2026-12-16.md`); nessun dato di Gate.io è stato letto da chi scrive.
La esegue strategy-researcher (prima in modalità verifica); giudizio di backtest-auditor se promettente.

## Il perché
* **Un fatto nostro, mai confermato fuori campione**: nella prova 135 (HL) lo scarto fra il funding di Hyperliquid e quello di Binance, usato nel verso «giusto» (short dove Hyperliquid paga di più), ha fatto
  Sharpe −2,38, negativo in ogni anno 2023-2026, t −4,35; cioè **al contrario** sarebbe stato positivo ogni anno, con correlazione con G1 −0,06 (non è G1 travestito). Al contrario sulle prime 100 monete: Sharpe 1,90 con i costi
  (`REGISTRO.md` righe 135 e 137). Ma il verso nasce da quei dati, e sulle monete 101-200 (prova 137) ha dato solo 0,72, quanto G1 sulle stesse monete: **«non confermata»**; resta aperta la misura in avanti (P30 di `docs/backlog.md`).
* **Cosa serve per distinguere un fatto da una coincidenza**: un'altra piattaforma, che con Hyperliquid non condivide dati né clienti. **Gate.io**: perpetui USDT con il funding applicato di ogni contratto, già scaricabile gratis dal bucket
  pubblico (`research/programma6/scarico_gate.py`, mesi dal gennaio 2023; usato finora solo per eventi: prove 27 e 64, mai per il funding di tutte le monete a confronto con Binance). Registro controllato (`--cerca Gate`, `Bybit`, `OKX`,
  `cross-exchange`): nessuna prova ha usato il funding di Gate o di Bybit come segnale fra monete; l'unica con due piattaforme (163) è l'arbitraggio vero a due gambe (netto −9% e +1,8%), cosa diversa.
* **La storia economica (ipotesi, non fatto)**: dove su un'altra piattaforma i long pagano più che su Binance, lì c'è più domanda di acquisto a leva di quanta ne assorba l'offerta; se quella domanda è informata (scopre il prezzo prima: lo
  stesso meccanismo per cui il perpetuo guida il pronti, Hasbrouck 1995 per la quota di informazione di un mercato), il prezzo su Binance la segue; l'arbitraggio fra piattaforme (comprare dove costa meno) fa salire il prezzo su Binance.
  **Chi perde**: chi su Binance è venduto in monete dove un'altra piattaforma è affollata di compratori. Non è una spiegazione provata; nei dubbi.
* **I dubbi scritti prima**:
  * Gate.io ha molte monete piccole e manipolate: la prova 64 ha trovato che le salite enormi lì si sgonfiano; il confronto qui è fra funding e solo per monete anche su Binance, ma il segnale potrebbe misurare il disordine di Gate e non la domanda.
  * Gate ha cambiato l'intervallo del funding in blocco in due giorni (prova 27): il funding si **somma per giorno** (come `ventisettesima.funding_giorni`), così gli intervalli diversi (8, 4, 1 ore) non pesano.
  * Lo sviluppo è corto (dal gennaio 2023: circa 100 settimane): pochi anni interi (2023 incompleto, 2024). Per questo l'esame vale solo come «promettente»; la conferma vera sono il periodo chiuso e l'avanti.
  * Il verso «al contrario» è l'ipotesi scritta qui sotto, **fissata prima**; il verso diretto è solo un controllo descrittivo (non una variante).
* **Stima onesta su 1.000 USDT**: se riesce come la regola al contrario sulle prime 100 di Hyperliquid (+30-50% l'anno con spese 6%) a 200% di esposizione: +300 USDT; probabilità **0,07** (sulle 101-200 non ha retto; piattaforma
  più disordinata); **atteso circa 20 USDT l'anno**, il più alto fra le idee di oggi. Se riesce e resta slegata da G1 e F5, vale come compagna (regola del 15 dicembre) più che come sostituta.

## Dati
* Binance: pannello del repo (`research/programma6/seconda.pannello`, funding per giorno di tenuta con la convenzione del pannello, `seconda.funding_giorni`; prezzi e volume giornalieri), solo fino al 31 dicembre 2024 (`research/src/vault.py`, `pannello_sviluppo`).
* **Gate.io**: `funding_applies` (colonne: secondi, tasso per regolamento) e `candlesticks_1d` dei contratti `XYZ_USDT`, mesi **202301-202412 soltanto** per questa prova (i mesi dopo il 2024 non si scaricano né si leggono: periodo chiuso). Il copione
  `research/programma6/scarico_gate.py` scarica 2023-01 → 2026-09 (cambiare l'estremo con `mesi(a="202412")`; riprende da dove si è fermato). **Nella macchina di questo giro (sandbox) c'è solo ottobre-novembre 2026: la sessione principale deve
  controllare se `research/data/gate/` completo esiste sulla macchina vera; se no, riscaricare i 24 mesi** (gratis, nessuna chiave; i file sono piccoli: circa 2.100 file al mese per tipo).
* Lettura: `ventisettesima._leggi(cartella, nome)` e `ventisettesima.funding_giorni(righe)` (tenuta = (secondi/60 − 1) // 1440, come il pannello); elenco dei contratti con `ventisettesima.contratti()`; solo i veri perpetui di monete
  con `tipi_gate.moneta(nome, tipi)` (il tipo di contratto: `tipi_gate.carica()`).
* **Abbinamento Gate → Binance** (fissato qui): `XYZ_USDT` → `XYZUSDT` se esiste nel pannello; altrimenti `1000XYZUSDT`; altrimenti `1000000XYZUSDT`; se due nomi possibili esistono, vale il primo; nessun altro abbinamento. Si scrive quante monete
  si abbinano per mese e il primo mese con almeno 40 monete.
* **Controllo di unità prima del calcolo** (una riga nel risultato): mediana del valore assoluto del tasso di Gate per regolamento su BTC, ETH, SOL nel 2024 fra 0,00001 e 0,001 (frazione per regolamento come Binance); se no, si ferma e si scrive.
* **Scarico** (sessione principale, 16 dicembre): i 24 mesi 202301-202412 di `funding_applies` e `candlesticks_1d` scaricati in questa
  macchina con `scarico_gate.py` e l'estremo `mesi(a="202412")`; nessun mese dopo il 2024.
* **F5 e G1 di confronto**: calcolate con i loro motori sugli stessi giorni; per un file pronto di F5 vale solo
  `programma6/risultati_controllo_parita/settimane_F5.csv.gz`, mai `programma6/risultati_ventiquattresima/settimane_F5.csv.gz` (senza la
  correzione del funding del 23 ottobre, voce P44 del backlog).
* Costi: ordini a limite 0,02% con le regole recenti (un'ora, poi a mercato 0,05%), scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero di Binance; si opera **solo su Binance**.

## Il segnale (fisso)
Per ogni moneta *i* e giorno di decisione *d* (00:00 UTC, come G1):
`x(i,d) = somma su N giorni (N prima di d) del funding giornaliero di Gate − somma degli stessi N giorni del funding di Binance`, arrotondata a 12 decimali; **solo monete con il funding di Gate in tutti gli N giorni** e con la serie di
prezzo di Binance. N = 7 (A, B) o 28 (C).
**Ipotesi decisa qui: long il quinto con *x* più alto (Gate paga di più di Binance), short il quinto con *x* più basso.**

## Le 3 varianti (fisse, nessun'altra dopo i risultati)
* **A: ogni giorno, come G1**: universo di G1 del giorno (≥ 20 monete con il segnale, se meno si salta il giorno e si scrive), quinti, banda 20/40, pesi inverso della volatilità a 30 giorni, esposizione ogni lato come G1 a 200% (m = 1), motore `cinquantaduesima.conto`
  come la 135 (`settantatreesima.py`).
* **B: ogni lunedì, come F5**: stesso segnale a 7 giorni, motore e universo di F5 (100 monete, `ventiquattresima`, banda 20/40, pesi inverso σ30, ordini a limite), 200%, **solo le monete con il segnale** (almeno 20 per il lunedì, altrimenti si salta e si scrive).
* **C: ogni lunedì, scarto a 28 giorni**: come B ma N = 28 (meno rumore e meno spese).
Fissi: quinti, banda 20/40, 20 monete, N = 7 e 28. Le tre varianti sono **una famiglia nuova** (conto delle prove +3).
**Periodo di sviluppo**: dalla prima data in cui almeno 40 monete hanno 28 giorni di funding di Gate (probabile febbraio 2023) fino alle settimane/giorni finiti entro il **31 dicembre 2024**. Dal 1° gennaio 2025: periodo chiuso (`research/VAULT.md`),
si apre una volta sola per una prova che ha passato esame e revisione.

## Cancello 0 contro F5 e G1 (prima di ogni rendimento)
Ogni giorno (A) o lunedì (B, C), con le liste di quel giorno:
1. **quota sullo stesso lato** (long di GX che sono long in G1 o in F5; short idem; a caso circa 20-25%): **si ferma** e si scrive se sopra 35% su un lato;
2. **correlazione per rango** fra *x* (verso della regola) e il punteggio di F5 (−funding a 7 giorni di Binance), media dei giorni: **si ferma** se sopra +0,30; se sotto −0,30 si scrive «è il contrario di F5» (come la 193) e si continua.
   (Attenzione: *x* contiene −funding di Binance per costruzione: ci si aspetta una correlazione positiva, sulla 135 la correlazione fra scarto e funding di Binance era −0,18, quindi circa +0,2 con il punteggio di F5; se sale sopra 0,30 la regola è F5 con un altro nome.)
3. correlazione per rango con il rendimento a 7 giorni e a 28 giorni (sopra 0,6: «è già provato», si ferma) e con ln(volume dollari a 30 giorni) (sopra 0,6: «è la dimensione», si ferma).

## Cosa si misura e come si giudica
Per A, B, C, per **F5** e per **G1** sugli stessi giorni/settimane: composto l'anno, Sharpe a 52 settimane, discesa, ogni anno 2023-2024, spese e funding, giro, monete per lato, correlazione con F5 e con G1 (giornaliera e settimanale), correlazione con il Bitcoin.
Esame in vigore: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` (Sharpe corretto da 0,80, V simmetrica e giorni/settimane efficaci, `research/programma6/ASTICELLA.md` sezione 7), famiglia nuova (+3).
**Controlli** (scritti ora, nessuno è una variante):
* **a caso**: 200 giri con *x* mescolato dentro lo stesso giorno (semi 231+i); la variante deve stare sopra il 95° percentile;
* **verso diretto** (short dove Gate paga di più): solo descrittivo; se anche il diretto è positivo, il segnale è rumore o dimensione e si scrive;
* **lato per lato**: quota del guadagno dal lato long e dal lato short; **per piattaforma**: mediana dei giorni con segnale; **senza le 5 monete** che pesano di più nel guadagno;
* le monete di Gate con volume in dollari più basso (terzo basso del volume di Gate) tolte: il guadagno resta?
**«Promettente»** (tutte, per almeno una variante, sullo sviluppo):
1. dopo i costi il rendimento annuo positivo, **ogni anno positivo (2023 dalla data di partenza, 2024)**, t robusto da 3, Sharpe corretto da 0,80 (esame in vigore);
2. Sharpe sopra quello di **G1 (per A) o F5 (per B, C) sugli stessi giorni** di almeno 0,10;
3. correlazione con F5 (B, C) o G1 (A) sotto 0,5 e cancello 0 passato;
4. Sharpe sopra il 95° percentile del caso; il verso diretto non migliore;
5. **regola delle compagne** (15 dicembre, prova 224) come strada alternativa se perde un anno: accanto a F5 con quote fisse 90/10, 80/20, 70/30 deve battere in Sharpe e non peggiorare la discesa di più di 5 punti la base da sola **e** la base + 20% Bitcoin, in tutte e tre le quote.
Un'idea che passa è «promettente», non «valida»: la giudica backtest-auditor; il periodo chiuso non si apre prima.

## Cosa si consegna
`research/programma7/<nome>.py` e `RISULTATI_<nome>.md`, le serie di A, B, C, F5 e G1 sugli stessi giorni (colonna `netto`, solo sviluppo, `vault.controlla_serie` prima di salvare), le varianti in `research/trials/`, il numero di monete abbinate
per mese, il controllo di unità. A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Conto delle prove
Famiglia nuova «il funding di un'altra piattaforma contro Binance» (seguito di 135 e 137), 3 varianti: +3. Probabilità 0,07; atteso circa 20 USDT l'anno su 1.000.
**Se promettente**: si estende la stessa regola a Bybit (funding pubblico gratis, `v5/market/funding/history`, dal 2020 per la maggior parte dei perpetui; possibile blocco per paese) e a Bitget, come prova nuova con le stesse tre varianti, e si prova la media delle piattaforme.
