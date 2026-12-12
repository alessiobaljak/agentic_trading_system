# Prova 20: la fabbrica a eventi (regole scritte prima del calcolo, 12 dicembre 2026)

## Perché
Il proprietario, 12 dicembre 2026: «non sto cercando strategie da 7% annuo [...] le strategie ed idee provate devono essere centinaia, migliaia se
serve». Le prove a eventi fatte una per una (2, 3, 5, 7, 11, 15, 17) non hanno passato; qui una griglia **fissata prima di ogni calcolo**, con i dati
che abbiamo o che si ricavano dai prezzi e dai volumi giornalieri, in 10 famiglie di eventi, anche in pari con lo SPY. Ogni cella è una variante
registrata. Protezioni: la griglia intera è scritta qui e in `griglia.py` (il programma che la genera) e non si allarga dopo aver visto i
risultati; famiglie contate; sconto per il numero di varianti; le vincitrici passano da backtest-auditor e dal periodo chiuso, una volta sola ciascuna.

Cercato nel registro: la prova 3 (deriva dopo la reazione agli utili, volume come data, **fallita**: Sharpe da −0,38 a 0,09) e la 5 (settimana degli
utili) esistono. La famiglia 1 qui sotto è diversa: non cerca gli utili ma **qualunque giorno di notizia** (volume e salto notturno insieme) e prova
anche il verso opposto; se i suoi eventi coincidono in gran parte con quelli della prova 3, il rapporto lo scrive (conteggio dei giorni in comune). La prova 17 (prima della
Fed, ore prima dell'annuncio, minuti) non si ripete: qui si usano finestre di giorni, dalla chiusura alla chiusura. La prova 2 (giro del mese su SPY)
non si ripete: la famiglia «ultimo giorno del trimestre» è un'altra finestra e un altro calendario.

## Le fonti (quelle marcate [verificata] le ho trovate con la ricerca; le altre sono da memoria: il ricercatore le ricontrolla)
* Giorno di notizia: Chan 2003, «Stock price reaction to news and no-news», *Journal of Finance* (dopo una notizia il prezzo continua, senza notizia rientra);
  Savor 2012, «Stock returns after major price shocks: the impact of information», *Journal of Financial Economics* (continua se il salto ha una notizia vera, rientra se no).
  Qui la notizia si legge dal volume e dal salto della notte (idea nostra).
* Salto grande: Berkman, Koch, Tuttle e Zhang 2012, *Journal of Financial and Quantitative Analysis* (il prezzo d'apertura gonfiato dal flusso dei piccoli compratori rientra durante il giorno).
* Frazionamenti: Lamoureux e Poon 1987, «The market reaction to stock splits», *Journal of Finance*; Ikenberry, Rankine e Stice 1996, «What do stock splits really signal?», *JFQA*;
  Desai e Jain 1997, «Long-run common stock returns following stock splits and reverse splits», *Journal of Business*. Effetto studiato su dati vecchi; la prova dice se c'è ancora.
* Entrata e uscita dall'universo: Harris e Gurel 1986; Chen, Noronha e Singal 2004, *Journal of Finance* (entrata nell'indice S&P 500); Patel e Welch 2017 (effetto sceso molto).
  Qui **non** è l'indice (l'elenco dei cambi non c'è: prova 9 senza dato): è l'entrata e l'uscita dalle 500 e dalle 100 azioni più scambiate in dollari del mese (idea nostra: chi entra
  attira attenzione e flussi).
* Scadenza delle opzioni: Stoll e Whaley 1987, «Program trading and expiration-day effects», *Financial Analysts Journal*; Ni, Pearson e Poteshman 2005, «Stock price clustering on option expiration dates»,
  *Journal of Financial Economics*; Stivers e Sun 2013, «Returns and option activity over the option-expiration week for S&P 100 stocks», *Journal of Banking & Finance*.
* Quattro streghe e fine trimestre: rinnovo dei contratti sull'indice e riequilibrio degli indici il terzo venerdì di marzo, giugno, settembre e dicembre (calendario pubblico); discussioni di trader.
* Vigilia di festa: Ariel 1990, «High stock returns before holidays», *Journal of Finance*; Lakonishok e Smidt 1988, «Are seasonal anomalies real?», *Review of Financial Studies*. Effetto più forte nei titoli piccoli: da qui IWM contro SPY.
* Riunione della Fed: Lucca e Moench 2015, «The pre-FOMC announcement drift», *Journal of Finance*; la prova 17 ha già provato le ore prima: qui finestre di giorni attorno (idea nostra: il calendario è già nel file `prova_017/riunioni_fed_2016_2024.csv`).
* Vetrina di fine periodo (window dressing): Lakonishok, Shleifer, Thaler e Vishny 1991, «Window dressing by pension fund managers», *American Economic Review P&P*; Musto 1997, «Portfolio disclosures and year-end price shifts», *Journal of Finance*.

## Dati (quanto pesa scaricarli)
* **Già in casa**: `giornalieri_universo(500)` (barre giornaliere aggiustate «all» delle azioni entrate almeno una volta nell'universo delle 500 più scambiate, 2016-2024, con le uscite dalla borsa);
  `universo_mensile(500)` (appartenenza per mese e classifica per dollari); SPY, QQQ, IWM: `barre_alpaca(simbolo, "1Day", "2016-01-01", "2024-12-31")` (poche richieste); le riunioni della Fed: `prova_017/riunioni_fed_2016_2024.csv`
  (79 righe: 71 programmate, 8 non programmate; **si usano solo le 71 programmate**).
* **Da scaricare, leggero**: le stesse barre giornaliere (stessi simboli) con l'aggiustamento «raw» e con quello «split», per riconoscere i frazionamenti (circa 2 milioni di righe ciascuna, 200-300 richieste
  per serie, qualche minuto, gratuito). Un frazionamento è il giorno D in cui il rapporto raw/split cambia di un fattore vicino (entro l'1%) a uno di {3/2, 2, 3, 4, 5, 6, 7, 8, 10, 15, 20, 25} (frazionamenti diretti; gli inversi si ignorano:
  su 500 azioni sopra i 5 $ sono pochi) e il titolo è nell'universo del mese di D. Se l'endpoint delle «azioni societarie» di Alpaca funziona gratis lo si usa come controllo, non come fonte [da verificare].
* **Dai prezzi**, senza scaricare niente: il calendario delle feste di borsa (giorni feriali senza barra dello SPY), i terzi venerdì, gli ultimi giorni del trimestre e del mese.
* Nessun dato di notizie, utili, interesse aperto sulle opzioni, elenco degli indici (quindi niente «pinning» ai prezzi di esercizio e niente ricostruzione del Russell: 9 occasioni in tutto, non misurabile).

## Come si legge (uguale per tutte le varianti)
* Giorni di borsa = date delle barre di SPY 2016-2024. Tutte le entrate e le uscite sono **alla chiusura di un giorno di borsa** (barre giornaliere aggiustate), come nelle prove 18, 2 e 17. Limite dichiarato: i prezzi d'asta non sono misurabili (revisione prova 13);
  il controllo (a) dell'esame (costi doppi) copre in parte questo. Mai una posizione che usa nel segnale una cosa dopo la sua entrata.
* **Periodo**: dal primo giorno con i dati necessari (SPY: 4 gennaio 2016; azioni con 63 giorni di storia per i volumi e 126 per il beta) al 31 dicembre 2024.
* n(D) = apertura(D)/chiusura(D−1) − 1 (notte); g(D) = chiusura(D)/apertura(D) − 1 (giorno); r(D) = chiusura(D)/chiusura(D−1) − 1; V = volume × prezzo medio. Ammessa: azione nell'universo del mese di D con almeno 63 giorni di prezzi prima di D.
* **Una posizione per titolo alla volta**: un evento dello stesso titolo mentre la sua posizione è aperta (o per le finestre su fondi, una finestra che si sovrappone a un'altra) non si apre: non si raddoppia.
* **Peso**: ogni evento su un titolo vale **1/20 del capitale**; se le posizioni aperte insieme superano 20, tutte si riducono in proporzione (lordo massimo 1; senza leva). Nelle finestre sui fondi la posizione è tutto il capitale
  (lungo 1 su SPY, QQQ o IWM; «IWM−SPY» = 0,5 lungo IWM e 0,5 corto SPY, corto = il contrario). Capitale 1, rendimento giornaliero aritmetico; i giorni fuori mercato valgono 0.
* **Copertura «spy»** (dove scritta): per ogni titolo, β = pendenza della regressione di r del titolo su r dello SPY sui 252 giorni prima dell'entrata (almeno 126 validi; limitata fra 0 e 3), e una posizione opposta sullo SPY di valore β × valore del titolo, tenuta con lui. «Pura» = senza copertura.
* **Costi**: per lato sul valore cambiato 0,02% su SPY, QQQ, IWM e sulle azioni fra le 100 più scambiate del mese di entrata (stessa classifica della prova 18), 0,05% sulle altre (anche le uscite dall'universo); tassa SEC 0,00206% sul venduto;
  prestito 3% l'anno sui corti (anche sugli ETF: prudente), per i giorni di calendario. Titolo che esce dalla borsa durante la tenuta: ultima chiusura, uscita con i costi del giorno. Commissione Alpaca 0; dividendi: già dentro i prezzi aggiustati.

## Le famiglie e le varianti (tutte e sole queste)
Nelle famiglie 1-4 l'evento è di un titolo; E = giorno dell'evento; «H» = giorni di tenuta. Entrata sempre alla chiusura del giorno scritto, uscita alla chiusura di quel giorno + H.
1. **Giorno di notizia** [48]. Evento al giorno D: V(D) / media di V su D−63...D−1 ≥ ρ **e** |n(D)| ≥ σ × deviazione standard di n su D−63...D−1. Segno s = segno di r(D) (zero: niente). **Entrata alla chiusura di D+1** (il giorno dopo: il segnale usa la chiusura di D, quindi non si entra su quel prezzo);
   verso «con» = s, «contro» = −s. ρ ∈ {3, 5}, σ ∈ {2, 4}, verso ∈ {con, contro}, H ∈ {1, 5, 20}, copertura ∈ {pura, spy}. 2×2×2×3×2 = 48.
2. **Salto grande** [72]. Evento al giorno D: |n(D)| ≥ soglia; s = segno di n(D); condizione ∈ {nessuna; «conferma» = g(D) ha il segno di s; «riempie» = g(D) ha il segno opposto e |g(D)| ≥ metà di |n(D)|}. Entrata alla chiusura di D+1;
   verso «con» = s, «contro» = −s. soglia ∈ {5%, 10%}, H ∈ {1, 5, 20}, copertura ∈ {pura, spy}. 2×3×2×3×2 = 72.
3. **Frazionamento** [36]. D = giorno del frazionamento diretto (vedi Dati). Entrata alla chiusura del giorno D+a, a ∈ {−5, −1, 0} (la data è nota prima: si compra o si vende prima/il giorno del cambio), uscita dopo H ∈ {5, 21, 63}; segno ∈ {lungo, corto}; copertura ∈ {pura, spy}. 3×3×2×2 = 36.
   Si registra il numero degli eventi; sotto 30 eventi la variante è «non misurabile» (conta in N lo stesso).
4. **Entrata e uscita dall'universo** [48]. Giorno E = primo giorno di borsa del mese M. Tipo ∈ {ingresso_500: nell'universo di M e in nessuno dei 6 mesi prima; uscita_500: nei 3 mesi prima di M e non in M; ingresso_100: fra le prime 100 per dollari in M e non nei 3 mesi prima;
   uscita_100: fra le prime 100 nei 3 mesi prima e non in M}. Entrata alla chiusura di E (l'appartenenza di M si conosce dai dati del mese prima), uscita dopo H ∈ {5, 21, 63}; segno ∈ {lungo, corto}; copertura ∈ {pura, spy}. 4×2×3×2 = 48.
5. **Calendari di giorni sui fondi** (5 famiglie, ognuna con la stessa griglia di finestre) [5 × 64 = 320]. Strumento ∈ {SPY, QQQ, IWM, IWM−SPY}; segno ∈ {lungo, corto}; finestra (a, b) = entrata alla chiusura del giorno E+a, uscita alla chiusura di E+b, ∈ {(−5,0), (−2,0), (−1,0), (−1,+1), (0,+1), (0,+5), (+1,+5), (−5,+5)} (giorni di borsa);
   8 finestre × 4 strumenti × 2 segni = 64 per calendario. Calendari (E = il giorno scritto; se non è giorno di borsa, il giorno di borsa prima):
   5a. **scadenza mensile delle opzioni**: il terzo venerdì di ogni mese (108 eventi); 5b. **scadenza trimestrale (le quattro streghe)**: il terzo venerdì di marzo, giugno, settembre e dicembre (36);
   5c. **ultimo giorno del trimestre**: ultimo giorno di borsa di marzo, giugno, settembre e dicembre (36); 5d. **vigilia di festa**: l'ultimo giorno di borsa prima di ogni festa di borsa (giorno feriale senza barra dello SPY, cercato nei dati, circa 9-10 all'anno; il giorno dopo la festa è E+1);
   5e. **riunione della Fed**: il giorno dell'annuncio delle 71 riunioni programmate (il rendimento del giorno E contiene l'annuncio delle 14:00; le finestre che partono da E+a con a ≥ 0 sono dopo l'annuncio). Sotto 30 eventi la variante è «non misurabile».
6. **Vetrina di fine periodo** [32]. E = ultimo giorno di borsa del trimestre oppure del mese; classifica delle azioni ammesse per rendimento sugli ultimi `orizzonte` giorni **fino alla chiusura del giorno prima dell'entrata** (così mai la chiusura dell'entrata); lunghe il 10% migliore e corte il 10% peggiore se «con»,
   al contrario se «contro»; peso 0,5 per lato, in pari. Finestra (a, b) ∈ {(−3,0), (−3,+1), (−1,+1), (0,+5)}, orizzonte ∈ {63, 21}, calendario ∈ {ultimo giorno del trimestre, ultimo giorno del mese}, verso ∈ {con, contro}. 2×4×2×2 = 32.

## Il conto esatto delle varianti
**556 varianti** in **10 famiglie** (generate da `griglia.py`; lanciandolo dà lo stesso conto; un conto diverso = errore, si ferma tutto):
giorno di notizia 48; salto grande 72; frazionamento 36; entrata e uscita dall'universo 48; scadenza mensile delle opzioni 64; scadenza trimestrale 64; ultimo giorno del trimestre 64; vigilia di festa 64; riunione della Fed 64; vetrina di fine periodo 32.
Somma: 48+72+36+48+64×5+32 = **556**. Il segno (lungo/corto, con/contro) è un parametro contato: guardare dopo se «il corto va meglio» è una scelta e conta.

## L'esame (per ogni variante)
`ricerca/prova_001/esame.py` non modificato (serie giornaliera netta contro lo SPY tenuto sugli stessi giorni; probabilità di battere lo SPY almeno 0,80), più:
* **conto delle prove**: probabilità che non sia fortuna con lo sconto (come `prova_018/conto.py`), **N = 556**, V = dispersione degli Sharpe di tutte le varianti eseguite (nessuna esclusa), giorni efficaci dell'esame; accanto, non ufficiale, N = 10 famiglie e il conto a famiglie per correlazione.
* **Candidata** = passa `esame.py`, **con** lo sconto probabilità ≥ 0,80, ogni anno solare positivo (anche il parziale; un anno senza eventi vale zero e **non è positivo**), t robusto (20 ritardi) ≥ 3, beta fra −0,3 e +0,3, Sharpe sopra lo SPY, **almeno 30 eventi** (le famiglie 1, 2, 4: almeno 100),
  e tre controlli (non cambiano N): (a) **costi doppi**: rendimento netto ancora positivo; (b) **togliendo i 5 eventi migliori** (o per i calendari i 5 giorni migliori) il rendimento resta positivo; (c) **entrata un giorno dopo** (e uscita un giorno dopo): rendimento netto ancora positivo.
* Accanto, per capire: rendimento per evento in punti base contro costo per evento; percentuale di eventi positivi; giorni in mercato; Sharpe sui soli giorni in mercato (non decide); eventi in comune con la prova 3 (famiglie 1 e 2); lo stesso ripetuto sul periodo comune 2018-2024.

## Cosa si consegna
`RISULTATI.md` (tabella delle 556 varianti ordinate per Sharpe netto con eventi, rendimento per evento, Sharpe, t robusto, probabilità con e senza sconto, anni non positivi, beta, esito dei tre controlli; distribuzione degli Sharpe; le prime 10), `varianti.csv` (anche le fallite e le «non misurabili»),
`VERIFICA.md` (ambiguità chiuse, scritto prima del calcolo), codice e serie in `risultati/`, e **`griglia.py` non modificato**. Alla sessione principale al massimo 20 righe. Le candidate vanno a backtest-auditor, poi il periodo chiuso, una volta sola ciascuna.

## Cosa serve nel periodo chiuso (scritto prima)
Resta chiuso (`stock/VAULT.md`). Si apre per la variante che passa esame e revisione, con lo stesso codice, 1° gennaio 2025 - oggi: rendimento netto positivo; Sharpe almeno la metà di quello di sviluppo; discesa più grande non oltre 1,5 volte; Sharpe sopra lo SPY **oppure**, per una variante che sta in mercato meno della metà dei giorni,
rendimento in eccesso per unità di rischio positivo sui suoi soli giorni in mercato (scritto qui prima); beta fra −0,3 e +0,3; **almeno 10 eventi** (le famiglie 1, 2, 4: almeno 30). Dati da scaricare allora: barre giornaliere 2025-oggi degli stessi simboli (raw e split per i frazionamenti; poche richieste); le date delle riunioni della Fed 2025-2026 dal calendario pubblicato dalla Fed (mai dai prezzi);
l'appartenenza all'universo mese per mese con `universo_mensile` esteso (il suo input mensile oltre il 2024 si scarica solo allora).

## Limiti dichiarati
Entrate e uscite alla chiusura (prezzo non misurabile come asta); gli eventi dei fondi sono pochi (36-108) e rendono poco: un Sharpe alto con poche decine di eventi è fragile e i controlli (b) e (a) servono a questo; un conto di prove grande (556) alza l'asticella per tutte;
niente dati su notizie, utili, interesse aperto: i «giorni di notizia» sono ricostruiti dal volume (rumorosi); frazionamenti inversi e Russell non provati; i dati sporchi della prova 18 (salti sopra +100%) restano: il rapporto scrive anche la sensibilità che li azzera.
