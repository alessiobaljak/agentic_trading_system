# Prova 31: l'universo per valore di borsa (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché
`stock/METODO_REVISIONE.md`, «Controllo dei dati»: il nostro universo (le 500 più scambiate in dollari) è pieno di titoli speculativi e la sua
media a pesi uguali si scosta dal fondo a pesi uguali dell'S&P 500 (RSP) in modo forte (2020: +30,6% contro +12,7%; 2021: +14,2% contro
+29,4%). Gli studi dei segnali (Jegadeesh e Titman 1993; Fama e French 1992 e 2008 «Dissecting anomalies»; Hou, Xue e Zhang 2020 «Replicating
anomalies», RFS) usano le società per **valore di borsa**, e Hou, Xue e Zhang mostrano che la maggior parte delle «anomalie» sparisce se
si tolgono le micro-società: i segnali potrebbero comportarsi diversamente su un universo di società grandi e stabili. Le 111 varianti
della prova 18 e le 6 della 29 sono tutte negative sull'universo per scambi; non sappiamo se il difetto è dei segnali o dell'universo.
**Dichiarato**: i segnali sono già stati visti (prove 4, 6, 18, 21, 22, 29): qui cambia solo l'universo, quindi lo sconto conta anche le
prove vecchie (vedi esame). Il giudice vero è il periodo chiuso.

## L'universo (ricalcolato ogni mese, solo con dati noti)
Per ogni mese M, al **primo giorno di borsa d**, le 500 società con il **valore di borsa** più alto:
* **Valore di borsa(d)** = azioni in circolazione × prezzo di chiusura **non aggiustato** (`dati/p20_raw_universo.csv.gz`, colonna Close) del
  giorno di borsa prima di d. Mai prezzi aggiustati per frazionamenti futuri (errore della prova 22, trovato dalla 23).
* **Azioni in circolazione** = ultimo valore `EntityCommonStockSharesOutstanding` dei fatti EDGAR (`dati/p22_sec/fatti_*.json.gz`) con
  **data di deposito strettamente prima di d**. Il fatto vale solo se depositato nei 400 giorni prima di d; più vecchio: la società non è
  ammessa quel mese (si conta).
* **Correzione per i frazionamenti fra deposito e d** (solo passato): le azioni del fatto sono nell'unità del giorno di deposito f. Fattore
  S = a(f) / a(d), con a(t) = Close con frazionamenti aggiustati (`dati/p20_split_universo.csv.gz`) / Close non aggiustato (stesso file raw)
  nel giorno t (ultimo giorno di borsa con dato prima di t). a(f)/a(d) contiene solo i frazionamenti avvenuti fra f e d; quelli futuri si
  elidono. Azioni usate = azioni del fatto × S. Se a(f) o a(d) mancano: società non ammessa quel mese (si conta).
* Fuori i fondi (stesso elenco di `dati_comuni.universo_mensile`), prezzo non aggiustato almeno 5 $ come nelle prove 18-29.
* Società **senza CIK** (la mappa `p22_sec/simboli_cik.json`, 1.300 simboli sui 1.472 del bacino): non si possono mettere in classifica per valore
  e **restano fuori**. Si **contano** e si dichiarano: per anno, quante società del bacino non hanno CIK e quale quota degli scambi in dollari
  hanno (circa 6,9% secondo la sessione: da verificare). Nessun riempimento a mano o con altre fonti.
* **Il bacino** è il file dei 1.472 simboli già scaricati (entrati almeno una volta nelle prime 500 per scambi): una società grande ma poco
  scambiata che non è mai entrata non c'è. **Limite dichiarato**; misura: per ogni mese quante delle 500 più grandi per valore del bacino
  hanno rango di scambi sopra 500 (se sono troppe, il limite è serio e va scritto).
* Titoli con più classi di azioni (GOOG/GOOGL, BRK): il dato di copertina può contare una classe sola o tutte. Si usa il dato così com'è
  e si **dichiara** (controllo non per rendimenti: le 20 più grandi alle date 2016-01, 2020-01 e 2024-01 si guardano e si scrive quali
  mancano o sono sbagliate; nessun ritocco dei segnali dopo).
* Controllo dei dati prima di qualunque rendimento (scritto qui): (1) elenco delle prime 20 alle tre date; (2) conto delle esclusioni per
  motivo; (3) correlazione della media a pesi uguali dell'universo nuovo con RSP e con quella dell'universo vecchio, per anno. Servono solo a
  vedere se il dato è sano; **non cambiano le regole**; se l'universo è palesemente rotto (per esempio meno di 400 società ammesse in un
  mese su 20% dei mesi) si dichiara e la prova si ferma, senza rifarla in altro modo nello stesso giro.

## Segnali e operatività (gli stessi, senza cambiamenti)
* **Parte A, la fabbrica**: i 37 segnali della prova 18 (`prova_018/segnali.py`, `tutti()`), le tenute 1, 5, 21 giorni, le stesse regole
  (10% comprato e 10% venduto, in pari, pesi uguali, entrata alla chiusura di t, uscita a t+H, portafogli sovrapposti, costi, tassa SEC,
  prestito 3%, minimo 50 titoli, almeno 63 giorni di storia): **111 varianti**. Il pannello usa gli stessi prezzi aggiustati della prova 18
  per i rendimenti; cambia solo la colonna «ammessi». La riga «top 100 per scambi» dei costi diventa **«prime 100 per valore di borsa»**.
* **Parte B, la combinazione**: lo stesso codice della prova 29 (`prova_029/combinazione.py` e `prova.py`), senza cambiamenti, 3 modelli × 2
  controlli dei cambi = **6 varianti**, settore SIC come nella 29 (`dati/sec_sic.csv`). Il primo mese con modello resta circa febbraio 2018.
* **Costi**: quelli della prova 18 (0,02% / 0,05%, tassa SEC, prestito 3%) per l'esame principale, per poter confrontare con le prove vecchie.
  Accanto, se `prova_030/risultati/costi_per_fascia.csv` esiste prima del calcolo, **una seconda lettura** con i costi misurati per fascia
  (nessun'altra scelta): l'esame principale resta quello con i costi della 18.
* **Nessun'altra variante**: niente soglie diverse, niente altre quote. Totale della prova: **117 varianti** (111 + 6), registrate tutte, anche
  quelle che falliscono (`griglia.py`).

## Cosa si confronta (per capire, non per scegliere)
Per ognuna delle 117 varianti, lo stesso numero della prova 18 o 29 sull'universo vecchio: differenza di Sharpe netto (nuovo − vecchio),
mediana delle 117 differenze, quante migliorano. Più il conto per famiglia. Una variante non si sceglie per il confronto.

## L'esame
`ricerca/prova_001/esame.py` (battere lo SPY con probabilità almeno 0,80) più lo sconto per le prove, **N = 111 + 6 + 117 = 234** varianti in
13 famiglie (12 della fabbrica + la combinazione: le 117 nuove contano per intero anche se i segnali sono quelli vecchi, perché sono prove
ripetute sugli stessi segnali), con la dispersione V delle 234 (metodo della prova 18). Come la 18, una variante è **candidata** solo se:
passa lo sconto con N = 234, ogni anno positivo, t robusto almeno 3, beta fra −0,3 e +0,3, batte lo SPY con probabilità 0,80. In più si
scrive il numero con N = 117 (solo per informazione). Le candidate vanno a backtest-auditor, poi al periodo chiuso, una volta sola ciascuna.

## Il periodo chiuso
Regola di base di `stock/VAULT.md`, con lo stesso codice: universo ricalcolato ogni mese anche nel 2025-2026 solo con dati noti (fatti
EDGAR depositati prima del giorno, prezzi non aggiustati di Alpaca, che andranno **scaricati** per le società ammesse: non sono in casa).
Il 2025-2026 non si guarda per nessuna variante che non sia già candidata.

## Cosa si consegna
`griglia.py` (le 117 varianti), `universo.py` (valore di borsa mensile, con conti delle esclusioni), `prova.py`, `RISULTATI.md`: controllo dei
dati (prime 20, esclusioni, senza CIK per anno, correlazioni con RSP), tabella delle 117 ordinate per Sharpe netto (Sharpe, rendimento, t
robusto, anni negativi, beta, costo al giorno, differenza con l'universo vecchio), candidate (se ce ne sono), distribuzione degli Sharpe.

## Correzione prima del calcolo dei rendimenti (sessione principale, 13 dicembre 2026)
Dalla verifica (`VERIFICA.md`, `risultati/controllo_dati.md`): i fatti EDGAR delle azioni in circolazione hanno errori di scala e mancano
per circa 240 titoli al mese (società con più classi, come GOOGL e META). Nessun rendimento è stato calcolato. Si fissa ora:
1. **Fattore dei frazionamenti**: S = a(d)/a(f) (il verso scritto prima era sbagliato; confermato dal controllo su AAPL).
2. **Azioni in circolazione**, nell'ordine: (a) somma su tutte le classi di `dei:EntityCommonStockSharesOutstanding` dello stesso
   deposito; (b) se manca, `us-gaap:CommonStockSharesOutstanding`; (c) se manca, `us-gaap:WeightedAverageNumberOfSharesOutstandingBasic`.
   Sempre l'ultimo deposito strettamente prima del giorno, non più vecchio di 400 giorni.
3. **Filtro di plausibilità**, fissato ora e uguale per tutti: un fatto si scarta (e si usa il precedente valido) se il valore di borsa
   che ne viene supera 3.500 miliardi di dollari, oppure se le azioni differiscono di più di 5 volte (in su o in giù) dalla mediana degli
   ultimi 3 fatti validi della stessa società e nessun frazionamento di Alpaca fra le due date lo spiega. I fatti scartati si contano e si
   elencano.
4. I mesi 2016-01 e 2016-02 restano senza universo (dichiarato). Tutto il resto delle regole resta com'è.
