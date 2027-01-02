# Azioni americane: la scheda del mercato

**È la scheda dei fatti** (il proprietario, 1° gennaio 2027): qui sta solo quello che sarebbe vero anche se non avessimo mai provato nessuna strategia. Mai esiti, strategie nominate o «questo tipo di idea perde»: quelli stanno in `STATO.md`, nel registro e nelle revisioni.
Ogni riga ha la data; una più vecchia di sei mesi si ricontrolla. Chi calcola propone al massimo tre righe a fine prova, la sessione le scrive.

Area «stock», sessione «trading stock», ripartita da zero l'11 dicembre 2026. Regole: `REGOLE_COMUNI.md` (valgono tutte), `AREE.md`
(qui si scrive solo in `stock/`, `dashboard/app/components/stock/`, `ops/aree/stock/`). Niente del lavoro di prima dell'11 dicembre.

**La regola di pietra** (il proprietario, 29 dicembre 2026; testo intero in `REGOLE_COMUNI.md`, sezione 4): **OGNI STRATEGIA È INDIPENDENTE**. Per le azioni: una strategia nuova si scrive e si prova senza vedere né
gli anni né i risultati delle altre; vede prima il **2016-2024**; solo se passa vede il **2025-2026**, con lo stesso codice e il criterio scritto prima; solo se passa anche quello va nel **paper**. L'ordine non si
salta. Gli incarichi agli agenti sono fissi: `INCARICHI.md`.

## I file dell'area
| File | Cosa tiene |
|---|---|
| `STATO.md` | il progetto in corso e i prossimi passi |
| `da_fare_proprietario.md` | la lista corta di cosa serve dal proprietario, con cosa sblocca |
| `leve_di_profitto.md` | le idee in ordine di guadagno atteso, ognuna con il numero e la fonte |
| `REGISTRO.md` | tutte le prove, numerate da 1; non si tronca mai |
| `VAULT.md` | la data del periodo chiuso e la regola di pietra |
| `INCARICHI.md` | gli incarichi fissi per scout, ricercatore e revisore, senza risultati di altre prove |
| `ricerca/` | le regole e il codice delle prove |
| `demo2/` | il secondo conto demo: il codice degli ordini, lo stato e il giornale |
| `paper/` | le strategie seguite a tavolino, solo calcoli |
| `revisioni/` | i rapporti dei revisori, le trappole note, il codice che rifà i conti |
| `backlog.md` | difetti e cose da fare, lista unica |
| `servizio/` | il servizio che gira sulla macchina Hetzner con il conto demo Alpaca, e i passi per installarlo |

## Il conto: Alpaca, solo demo (paper)
* Indirizzo del conto demo: `https://paper-api.alpaca.markets`. Il servizio rifiuta ogni altro indirizzo (il conto vero è
  `api.alpaca.markets`: vietato finché il proprietario non chiede i soldi veri).
* **Due conti demo**, tutti e due sulla macchina, con le chiavi in file di root: mai chiavi nel repository. Cosa ci gira è scritto in `STATO.md`, non qui.

## Gli orari (ora di New York; in Italia di solito +6 ore)
| Fascia | Ora di New York | Fonte |
|---|---|---|
| Notte | 20:00 – 04:00 | Alpaca, «24/5 Trading» (docs.alpaca.markets/docs/245-trading) |
| Prima dell'apertura | 04:00 – 09:30 | idem |
| Seduta normale | 09:30 – 16:00 | borse NYSE e Nasdaq |
| Dopo la chiusura | 16:00 – 20:00 | idem |

* Da domenica 20:00 a venerdì 20:00. Di notte **solo ordini limite** (validi DAY o GTC). Leva fino a 2 volte fuori seduta, fino a 4 in
  seduta per i conti da trader giornaliero (fonte: la pagina di Alpaca sopra).
* Dal **6 dicembre 2026** cinque borse (fra cui Nasdaq e NYSE Arca) aprono 23 ore su 5 (Alpaca, «NMS Exchanges 23/5 Overnight»).
* Le aste d'apertura (09:30) e di chiusura (16:00) si raggiungono con gli ordini «opg» e «cls» di Alpaca: il prezzo d'asta non ha scarto
  denaro-lettera. [Probabile: da verificare sul conto demo con i primi ordini.]
* Le feste di borsa le chiede il servizio ad Alpaca (calendario), non si scrivono a mano.

## I costi veri (per le prove)
| Voce | Valore | Fonte |
|---|---|---|
| Commissione Alpaca su azioni ed ETF americani | 0 | listino di Alpaca rivisto l'11 dicembre 2026, letto il 30 dicembre 2026 (si paga solo con l'instradamento «Elite» e per gli ordini «non al dettaglio») |
| Tassa SEC sulle vendite | 20,60 $ per milione venduto, dal 4 aprile 2026 | SEC, «Fee Rate Advisory 2026-2» |
| Tassa FINRA sulle vendite | circa 0,000166 $ per azione, al massimo 8,30 $ per ordine | FINRA, valore 2025; il listino di Alpaca dell'11 dicembre 2026 la segna a 0 $ per azione, più 0,000003 $ per azione comprata o venduta (registro degli scambi): le prove tengono il valore vecchio, più prudente |
| Scarto e slittamento, **ipotesi delle prove** | 0,02% per lato su SPY, QQQ, IWM e le 100 azioni più scambiate; 0,05% sulle altre; 0,10% fuori seduta; 0 nelle aste | stima prudente della sessione, da confermare con il demo |
| **Scarto misurato, dal 2 gennaio 2027 per le prove nuove** (al posto dell'ipotesi sopra, dove c'è la misura) | per lato: **SPY e QQQ 0,005%, IEF 0,0054%, SSO 0,0142%, QLD 0,0199%, BIL 0,0109%, BOXX 0,005% la sera e 0,0285% la mattina, IWM 0,0052%, TLT 0,0054%, TQQQ 0,0228%**, per ordini a mercato alle 9:35 e alle 15:50 (`ricerca/prova_375/RISULTATI.md`). Azioni fra le 500 più scambiate (`ricerca/prova_030/RISULTATI.md`): dalle 15:30 alla chiusura **0,02%** le prime 100 e **0,025%** le altre 400; alle 10:00 0,03% (prime 25), 0,04% (26-100), 0,06% (101-250), 0,07% (251-500). Per tutto il resto (altri fondi, azioni oltre le prime 500, primi cinque minuti di borsa) vale l'ipotesi della riga sopra. Il conto con l'ipotesi prudente si riporta accanto | quotazioni di tutte le borse, 114 giorni 2016-2024; idea del proprietario: «ridurre i costi dei trade» |
| Vendere allo scoperto | prestito: 3% all'anno sulle azioni facili, le difficili si scartano; accanto, solo come informazione, la stessa versione con prestito zero | prudente: nel listino di Alpaca dell'11 dicembre 2026 le azioni facili da prestare sono **gratis**; le difficili pagano una quota per azione all'ordine e un tasso al giorno contato a lotti interi di 100 azioni. Il 3% sul valore vero resta nel criterio perché sul passato non si sa quali azioni erano facili; niente lotti nel conto che decide (31/12/2026: su posizioni di poche centinaia di dollari non hanno senso, e nella realtà quei titoli non si vendono). Chi passa riporta anche il conto senza i titoli oggi non facili |
| Dividendi | chi è comprato li incassa, chi è venduto li paga | regola di borsa |
| Adesione a un'operazione volontaria (offerte di riacquisto, scambi di azioni, offerte di diritti; dal 30 dicembre 2026) | **100 $ per ogni adesione**, cioè l'1% di un conto da 10.000 $ | listino di Alpaca rivisto l'11 dicembre 2026 («Voluntary Corporate Actions Processing: $100 per unique election») |
| Debito per comprare oltre il 100% (dal 20 dicembre 2026, per le prove nuove) | 6,75% l'anno, contato su 360 giorni | **verificato il 30 dicembre 2026** sul listino di Alpaca («Brokerage Fee Schedule», rivisto l'11 dicembre 2026: «Default Margin Lending Interest Rate 6.75%»; segue il tasso della Fed); prima le prove usavano il 3% fisso, meno dei buoni del Tesoro nel 2023-2026 |
| Margine dei corti (dal 19 dicembre 2026, per le prove nuove) | il conto non va mai sotto zero; ogni giorno si controlla il margine minimo (corti sotto 5 $: il più alto fra 2,50 $ a quota e il 100% del valore; da 5 $ in su: il più alto fra 5 $ a quota e il 30%; lunghi: 25%, **30% sui fondi quotati**, pagina di Alpaca); sotto il minimo, chiusura forzata alla chiusura del giorno | regole di Alpaca [da ricontrollare su Alpaca] |
| Tetto dell'esposizione di notte (dal 31 dicembre 2026, per le regole nuove) | comprati più venduti allo scoperto al massimo il 200% del conto quando si apre (è il limite di Alpaca per chi tiene la notte). Una versione che a pieno carico lo supera **non si scrive**: non si può fare | regola del conto (Reg T, `regt_buying_power`) |
| Debito con una gamba corta (dal 22 dicembre 2026, per le prove nuove) | il ricavato dei corti NON riduce il debito: il 6,75% si paga sui lunghi oltre il 100% del conto; accanto, solo come informazione (fuori dall'esame e dal criterio), la stessa variante con il debito compensato dal ricavato | **verificato il 30 dicembre 2026** sul «Margin Disclosure Statement» di Alpaca: il saldo su cui si pagano gli interessi è il debito «increased by the value of securities held short», cioè il ricavato dei corti non lo riduce |
| Corti sulle società (prove a eventi) | si escludono i fondi quotati (a leva, inversi, chiusi), scritto nelle regole prima del calcolo; si tiene il segno di prestabilità del giorno, quando c'è | fra gli eventi di prezzo forti un quarto sono fondi, e su Alpaca solo circa 1 di quei titoli su 10 è prestabile (contato nel dicembre 2026) |

## La probabilità di battere il confronto (dal 25 dicembre 2026, per le prove nuove)
«Probabilità di battere lo SPY (o la versione base), con lo sconto, almeno 0,80» vuol dire **due numeri, tutti e due almeno 0,80**: lo Sharpe della strategia sopra quello del
confronto, e la serie differenza con lo sconto per le versioni provate; le regole nuove la scrivono per esteso. **Dal 29 dicembre 2026** le versioni contate sono solo quelle della prova stessa, mai quelle di altre
prove (`REGOLE_COMUNI.md`, sezione 4).

## La base di partenza (il proprietario, 30 dicembre 2026)
**Ogni strategia, di oggi e di domani, parte da 10.000 $**: prova, paper, demo e dashboard (`stock/test_base_10mila.py`). La percentuale non cambia con la base; cambiano le quote intere: allo scoperto Alpaca
non ammette frazioni, quindi una prova con tante posizioni corte dice quante non si potrebbero aprire con 10.000 $.
**Comprato e venduto restano dentro il 200% per tutta la tenuta (1° gennaio 2027)**: se si comprano titoli e si vende la stessa somma, quando salgono crescono tutte e due le gambe e il conto no, e dopo qualche mese si supera il limite. Almeno una volta al mese si riportano **tutte e due** le gambe al peso scritto nelle regole, non solo la copertura; se nelle regole manca, lo si scrive in `AMBIGUITA.md` prima dei rendimenti.
**Vendere allo scoperto dopo un calo forte (regola SEC 201)**: quando un titolo scende del 10% sulla chiusura del giorno prima, per il resto di quella seduta e per quella dopo si può vendere allo scoperto solo sopra il miglior prezzo di chi compra: un ordine a mercato può non essere eseguito. Le regole che vendono in quei momenti dicono come se ne tiene conto (di norma: la vendita si salta). Prima di scrivere una prova che vende un fondo solo, si guarda se oggi Alpaca lo segna vendibile allo scoperto.
**Quanti corti ci stanno (31 dicembre 2026, contato sugli ordini, senza guardare guadagni)**: allo scoperto solo quote intere, quindi con circa 50 titoli per gamba (200 $ l'uno) il 40% delle posizioni non si apre e l'arrotondamento lascia la gamba venduta a metà di quella scritta. Le
regole nuove con una gamba venduta usano al massimo 20-25 titoli, o un fondo come copertura, oppure dicono come si riempie la gamba (per esempio saltando i titoli che costano più della quota); il ricercatore riporta sempre quanto è venduta davvero la gamba.

## I dati
* **Alpaca, piano gratuito**: barre storiche delle azioni americane dal 2016 (tutte le borse, escluso l'ultimo quarto d'ora) e in tempo
  reale solo IEX (fonte: «About Market Data API», docs.alpaca.markets). Dal 12 dicembre 2026 la ricerca li legge con le chiavi di un
  **secondo conto demo** (dal 21 dicembre anche per gli ordini di `demo2/`), salvate dal proprietario nei segreti dell'ambiente cloud (mai nel repository). Provato il
  12 dicembre: barre giornaliere e al minuto dal 2016, anche di società uscite dalla borsa (TWTR, FRC).
* Per le prove giornaliere si possono usare anche i prezzi giornalieri pubblici (Yahoo, dal 1993 per SPY); per le prove nuove valgono
  solo i giorni fino al 31 dicembre 2024 (`VAULT.md`).
* Ogni serie si controlla prima di entrare in una prova (buchi, fusi, feste, frazionamenti, dividendi, società sparite).
* **Dal 25 dicembre 2026, per le prove nuove con azioni singole**: le barre corrette di Alpaca passano da `correggi()` di `ricerca/rettifiche.py`
  (122 giorni fra il 2016 e il 2026, elenco completato il 1° gennaio 2027: Alpaca corregge uno scorporo nel verso sbagliato, o sbaglia di un giorno la data di un frazionamento, e inventa un crollo o un balzo).
* **Dal 26 dicembre 2026, per le prove nuove con bilanci, moduli o eventi di società**: la società di una serie di prezzi si prende da `ricerca/legame.py` (`attacca()`), mai
  dal simbolo; i numeri dei bilanci al loro giorno sono in `ricerca/dati/conti/` (`ricerca/scarica_conti.py`); altre 43 voci (anticipi dei clienti, spesa di ricerca, cassa, debito, magazzino, investimenti, riacquisti), 2012-2024, in `ricerca/dati/conti_voci/` (`ricerca/scarica_conti_voci.py`). Chi usa le aste conta anche 0,0043 $ per azione per lato.
* **Dal 28 dicembre 2026**: le barre giornaliere di Alpaca **a volume zero** si buttano prima di ogni conto: ripetono l'ultimo prezzo di titoli sospesi o usciti dalla borsa, a volte per mesi,
  e poi riprendono con un'altra società (83.383 barre su 9 milioni nei file di casa). Per un titolo che non c'è più si indica sempre la data (`asof`).
* **Dal 29 dicembre 2026**: l'elenco dei titoli (`ricerca/dati/titoli_alpaca.csv`) **non ha molte società uscite dalla borsa** (per esempio TWTR, SIVB, ATVI): da solo non fa mai da universo, nemmeno per i
  titoli presi a caso. Si parte da `simboli_noti()` di `ricerca/simboli.py` e si tengono i simboli che hanno barre in quei giorni.
* **Dal 30 dicembre 2026, per le prove nuove col valore di borsa**: il numero di azioni si prende da `ricerca/dati/azioni_frontespizio.parquet` (frontespizio dei bilanci, scritto da `ricerca/scarica_azioni_frontespizio.py`),
  usato solo dopo la data `depositato`, e dove manca dalle voci di `ricerca/dati/conti/`; in `conti/` da soli mancano 300-650 società l'anno, anche grandi. Chi ha più classi di azioni può restare fuori: si dice quante sono. **Attenzione (31/12)**: dopo una fusione con una società veicolo, uno scorporo o un fallimento il numero resta quello di prima per mesi, e sotto 1 milione è finto: non vale finché non esce il primo bilancio della società nuova.
* **Due difetti degli elenchi di titoli, da gestire nella prova finché non sono corretti**: `elenco_titoli()` non ha le borse ARCA e BATS (i fondi vanno esclusi con un elenco proprio); `simboli_noti()` tiene nome vecchio e nuovo
  della stessa società (FB e META): deve contare una volta sola.
* **Dal 31 dicembre 2026, per le prove nuove sui titoli**: prezzi da `ricerca/dati/barre_complete.parquet` e società da `attacca_serie()`, tutti e due in `ricerca/serie_complete.py` (6.312 serie comprese quelle uscite dalla
  borsa, il legame copre il 97,2% dei mesi-società fra le 1.500 più scambiate). `o_a` e `c_a` vanno passati a `correggi()` di `ricerca/rettifiche.py`. Vale al posto di `legame.py`, `simboli_noti()` ed `elenco_titoli()`; i fondi si escludono ancora con un elenco proprio.
* **Dal simbolo scritto nei moduli degli amministratori alla serie di prezzi** (visto il 1° gennaio 2027): il simbolo può essere di un'altra borsa (un «AXP» di una società quotata in Australia porta ad American Express). Prima di usarlo si controlla che il prezzo delle operazioni scritte nei moduli torni con quello della serie.
* **Notizie storiche** (provato il 1° gennaio 2027): quelle di Alpaca tornano vuote per il 2015-2024 e rispondono solo per i giorni recenti; l'archivio pubblico FNSPID ha il giorno ma quasi mai l'ora, è rado negli anni vecchi e finisce a inizio 2024. Per le strategie nei minuti dopo una notizia il dato gratuito non c'è.
* **Barre al minuto e aste per le serie di `barre_tutte.parquet`** (visto il 31/12/2026): `simbolo` è quello di oggi, quindi chiedere ad Alpaca con `asof` alla data del caso ne perde circa uno su dieci. Si chiede senza `asof`, e si controlla che apertura, chiusura e scambi tornino con la serie giornaliera.
* **Voci dei comunicati 8-K dal file `submissions.zip` della SEC** (visto il 31/12/2026): nel 2018-2019 ci sono circa 700 comunicati finti, prove interne della SEC (società dal numero 1068125 al 1068128, «PRODUCTION DATA IN QA»): si tolgono prima di contare.
* **Dal 31 dicembre 2026 sera, per ogni prova nuova sui titoli**: `ricerca/dati/barre_tutte.parquet` e `ricerca/dati/legame_tutte.parquet` al posto di `barre_complete.parquet` e `legame_serie.parquet` (stesse colonne; `attacca_serie(d, L=pd.read_parquet(...))`; fatti da
  `ricerca/serie_piccole.py`). Contengono le stesse serie più 2.622 di società piccole: in `barre_complete.parquet` mancava dal 29 al 55% dei titoli fra 2 e 5 milioni di dollari al giorno e circa il 60% fra 1 e 2, e chi c'era poteva esserci perché diventato grande dopo; ora manca il 3-11%
  (in parte solo per il cambio di simbolo). Resta fuori chi non ha mai avuto due mesi sopra 0,5 milioni al giorno: soglie più basse non si usano. Simbolo riusato o buco di oltre 30 giorni = serie diversa. Le prove già partite con il file vecchio lo tengono e lo scrivono.
* **Dal 1° gennaio 2027**: in `barre_tutte.parquet` ci sono i titoli di prova della borsa, che non sono società e a volte sembrano molto scambiati: tutte le serie CBX, IGZ e ZBZX, e IBO fino al 2018 (dal 2024 IBO è una società vera). Si tolgono dall'universo. I nomi di
  `titoli_alpaca.csv` sono quelli di oggi: un simbolo riusato può dare a una società vecchia il nome di un fondo (BITA, ULTI, SDC, INFO), quindi i fondi non si tolgono solo col nome.
* **Dal 31 dicembre 2026**: `dati/p176d_barre.parquet` non ha in tutto o in parte 31 società, soprattutto chi ha cambiato simbolo (FISV, MRSH, BNY, DOW, LLL, TTE…). Chi lo usa come base riempie i buchi come fa
  `ricerca/prova_272/completa.py` (barre già in casa: `dati/p272/giorni_mancanti.parquet`). Per i frazionamenti serve l'elenco vero: il salto fra prezzo grezzo e corretto prende anche gli scorpori (GE 2023, EXC 2022).
* **Dal 30 dicembre 2026**: ad Alpaca mancano tre dividendi di SPY (18/3/2016, 15/6/2018 e, solo nell'elenco delle operazioni societarie, 20/12/2024: circa mezzo punto l'uno). Il rendimento totale dello SPY si
  prende da Yahoo (`ricerca/dati/SPY.csv`). La chiusura delle barre giornaliere di Alpaca non è sempre quella d'asta (SPY 12/3/2020: 255,24 contro 248,11): chi usa le aste legge le aste.
* **Quote frazionarie (1° gennaio 2027)**: Alpaca le accetta solo con ordini validi per il giorno («day») in orario di borsa. Nelle aste («opg» e «cls») **anche chi compra ha solo quote intere**: con 10.000 $ una regola che compra in asta usa posizioni abbastanza grandi, e il ricercatore riporta quanto è investito davvero.
* **Date dei conti (1° gennaio 2027)**: i comunicati 8-K con la voce 2.02, con l'ora della SEC, sono pronti in `ricerca/dati/p334/annunci.parquet` (`ricerca/annunci.py`, 2015-2024, 176.160 annunci di 6.995 società). La data prevista dall'anno prima (+364 giorni) cade fra un giorno prima e due dopo
  quella vera nel 69-72% dei casi; quella di registrazione per l'assemblea, prevista allo stesso modo, sta entro 5 giorni nel 68,5%.
* **Cedole di Alpaca (1° gennaio 2027)**: cominciano il 4 gennaio 2016; fino al 2018 non hanno data di registrazione né di pagamento, nel 2019 quasi mai, piene dal 2021. La data di stacco c'è sempre.
* **Depositi 8-K già in casa (1° gennaio 2027)**: `ricerca/dati/p184/depositi.parquet` ha tipo, voci e ora di accettazione (2004-2024) di quasi tutte le società; mancano 902 società di `legame_tutte.parquet`, ma quasi tutte sono estere o fondi che non fanno 8-K: controllato sull'indice della SEC, solo 21 ne hanno depositati nel 2016-2024 (1.461 in tutto: IMO, SJT, SBR, MTR, CRT, OTEX, le obbligazioni Entergy, TVE, FLUT, CRH, CNH, AUTL e poche altre).
* **Numero di scambi (1° gennaio 2027)**: ogni barra di Alpaca ha anche `n` (scambi) e `vw` (prezzo medio pesato); quelli giornalieri 2016-2024 sono in `ricerca/dati/p330/`.
* **Fondi che oggi Alpaca non fa vendere allo scoperto** (visto il 1° gennaio 2027): SOXX e XBI.
* **Fonti che vietano gli scarichi automatici o non rispondono (1° gennaio 2027)**: il sito della borsa di Taiwan (mopsov.twse.com.tw) e l'archivio dell'agenzia dell'energia (`eia.gov`, cartella `archive/`) li vietano nel `robots.txt`; le pagine SSRN rispondono 403. Prima di usare un sito si guarda il suo `robots.txt`.
  Wikimedia accetta 10 richieste al minuto da chi non si identifica; la pagina di Wikipedia con l'elenco dell'S&P 600 esiste solo dal 2018; i ricavi mensili di Taiwan si prendono da FinMind (300 richieste l'ora, quota divisa con altri).
* **Quote intere decise il giorno prima (1° gennaio 2027)**: se il prezzo sale fra la decisione e l'asta, la posizione supera di poco i soldi disponibili. Il debito su quel pezzo si conta, oppure si lascia un piccolo margine.
* **Comunicati 8-K a borsa aperta (1° gennaio 2027)**: l'ora di accettazione della SEC in `dati/p184/depositi.parquet` è giusta al secondo (20 controllati su 20). Nel quarto d'ora dopo il deposito la mossa tipica del titolo rispetto allo SPY è la stessa di prima (0,16% contro 0,15%): la notizia di solito è già uscita per altra via.
* **Registro delle spese per i rapporti col Parlamento, `lda.gov` (1° gennaio 2027)**: il cliente è spesso scritto con una controllata, una sigla o il nome di oggi. Una sigla può essere uguale al simbolo di borsa di un'altra società (PATH, CHS): il legame si controlla con la descrizione del cliente nello stesso modulo. I moduli 2015-2023 sono in `ricerca/dati/p288/`.
* **Fondi sul petrolio su Alpaca (visto il 1° gennaio 2027)**: USO e UCO non sono vendibili allo scoperto, SCO sì; UCO e SCO (a leva) chiedono un margine del 100%, quindi non si possono mettere sopra uno SPY tenuto al 100%.
* **Lo SPY di notte (1° gennaio 2027)**: le barre giornaliere di Alpaca non danno i prezzi d'asta (29 notti su 1.760 fra il 2018 e il 2024 distano oltre 0,10% dalle aste ufficiali; Yahoo 10). Chi compra o vende lo SPY in asta usa `ricerca/dati/aste1500`, che ce l'ha dal 2016 al 2024, con il dividendo ricavato da `SPY.csv`.
* **Simboli passati a un'altra società (1° gennaio 2027)**: chiesti ad Alpaca senza data di riferimento (`asof`), AM, SPB e WES fino al 2018-2019 danno barre e aste dell'altra società. Se il controllo con la serie giornaliera non torna, si richiede con `asof` alla data del caso.
* **Moduli 3, 4 e 5 dei grandi soci (1° gennaio 2027)**: chi scende sotto il 10% non deposita più, quindi l'ultima quota scritta può restare vecchia per anni.
* **Telefonate sui conti dell'S&P 500 (1° gennaio 2027)**: il file `zcyeee/sp500-earnings-call-turns` (Hugging Face) non ha tutte le società di allora: 83 su 509 mancano nel 2016, 18 su 504 nel 2024. I conteggi delle parole per telefonata sono in `ricerca/dati/p345/`.
* **Composizione passata dell'S&P 500 (1° gennaio 2027)**: su Wikipedia la tabella dei cambi è stata spostata nella pagina «Historical components of the S&P 500»; chi legge la pagina vecchia trova una tabella vuota. Il `robots.txt` di Wikipedia vieta gli indirizzi sotto `/w/`: si leggono solo le pagine `/wiki/`.
* **Privilegiati e obbligazioni da 25 $ (1° gennaio 2027)**: su Alpaca i privilegiati si scrivono RADICE.PRx (NYSE) o con cinque lettere (Nasdaq); con `asof` si trova la serie anche se poi ha cambiato simbolo. Nei primi giorni di borsa circa una volta su due l'asta di chiusura non c'è. Le cedole di PFF nelle operazioni societarie ci sono tutte (12 l'anno, 2016-2024).
* **Comunicati di accordi chiusi (1° gennaio 2027)**: nel 2016-2024 gli 8-K con la voce 1.02 e senza le voci 1.01, 2.01, 2.03, 3.03 e 5.01 sono 2.925; di società con prezzo da 5 $ e scambi da 2 milioni al giorno 850. In 21 la scritta «Item 1.02» non si trova nel testo ripulito.
* **Statistiche della SEC per titolo e borsa, MIDAS (1° gennaio 2027)**: dal 2012, un file a trimestre (85-190 MB); la NYSE viene dai flussi diretti da maggio 2017, Amex mai fino al 2024; mancano molte estere. La data scritta nel file a volte è dopo il primo giorno del secondo mese: prima di usarle si controlla quando erano pubbliche.
* **Riconoscere lo stesso titolo dai volumi (1° gennaio 2027)**: la correlazione ordinaria non basta, un solo giorno di volume enorme dà 0,95 fra società diverse. Meglio i ranghi, e più di un trimestre.
* **Limite del 200% fra un riporto e l'altro (1° gennaio 2027)**: è il limite di quando si apre. Se i prezzi portano sopra una posizione già aperta non si vende subito, ma finché si è sopra non si compra altro; si riporta al peso una volta al mese e si scrive il massimo toccato.
* **Barre della sera su Alpaca (1° gennaio 2027)**: quelle di un'ora (`feed=sip`) coprono anche le 16:00-20:00: con una richiesta a sera si sceglie chi scaricare al minuto.
* **Titolo sospeso e passato fuori borsa (1° gennaio 2027)**: l'abbonamento gratuito di Alpaca non ne dà i prezzi (`feed=otc` risponde 403), quindi manca il prezzo d'uscita; la regola su come contarlo si scrive prima dei rendimenti.
* **Settore delle società (1° gennaio 2027)**: `ricerca/dati/sec_sic.csv` è molto incompleto (mancava a 60 società su 67 in un conteggio del 2019); il settore si legge dall'intestazione del deposito («STANDARD INDUSTRIAL CLASSIFICATION»). La ricerca a testo intero della SEC (`efts.sec.gov`) non si usa: il suo `robots.txt` risponde 403.
* **Giorni mancanti nel file comune delle barre (2 gennaio 2027)**: in `barre_tutte.parquet` alcune serie hanno buchi nelle prime 30 sedute (KALA 2017, TBIO 2018) e TBIO ha i prezzi corretti moltiplicati per circa 1.080.000. Prima di contare le sedute di un titolo appena quotato si confrontano le date con Alpaca.
* **Copertina dei prospetti 424B4 (2 gennaio 2027)**: il primo prezzo scritto può essere in valuta estera per azione (poi viene quello in dollari) o per un'unità con diritto d'acquisto: si confronta con la chiusura del primo giorno.
* **Modulo 8-A12B della SEC (2 gennaio 2027)**: è la domanda per quotarsi in una borsa, ma si deposita anche per obbligazioni e privilegiati: su 2.090 società con bilanci vecchi e un simbolo, 1.680 erano già in borsa. Gli indici trimestrali (`full-index/AAAA/QTRn/master.gz`) e i dati dei moduli 3, 4 e 5 si scaricano liberamente; i secondi danno il simbolo di borsa per data.
* **Scambi fuori borsa (2 gennaio 2027)**: nei casi controllati le barre di Alpaca non contengono gli scambi del mercato fuori borsa, quindi la prima barra è il primo giorno in borsa.
* **Parole dei bilanci (2 gennaio 2027)**: «traded in the OTC market» compare anche per i contratti derivati, e chi non è ancora quotato può scrivere che «chiederà» la quotazione sull'OTCQB: un filtro di parole va letto a mano.
* **Cambi di simbolo o di classe (2 gennaio 2027)**: Alpaca non sempre li collega (GNCMA e GLIBA): «nessuna barra prima» non prova che la società sia nuova in borsa.
* **Società arrivate dal mercato fuori borsa (2 gennaio 2027)**: 58 su 69 di quelle arrivate nel 2016-2024 oggi non risultano vendibili allo scoperto su Alpaca (molti simboli non esistono più).
* **Note dei moduli 3, 4 e 5 (2 gennaio 2027)**: gli archivi trimestrali della SEC hanno anche le note a piè di pagina: con il codice J («altra operazione») si riconoscono le consegne di azioni dei fondi ai loro soci, di solito depositate due giorni dopo. Più moduli dello stesso giorno ripetono le stesse righe (fondo e gestore): si contano una volta e si tolgono le entrate dalle uscite. La stessa consegna può tornare anche in giorni diversi: i doppioni si tolgono ordinando per data di deposito, non per numero del deposito.
* **Fondi nel file comune delle barre (2 gennaio 2027)**: `barre_tutte.parquet` non contiene IWM né SPY: si chiedono ad Alpaca.
* **Indice Russell (2 gennaio 2027)**: aggiunge le matricole ogni trimestre, non solo a giugno; da dicembre 2026 anche dicembre è un ricambio completo e c'è un ingresso rapido per le grandi.
* **Riconoscere una matricola dagli indici della SEC (2 gennaio 2027)**: non basta un 424B4 con un S-1: va escluso chi depositava già bilanci, e passano anche società estere.
* **Quanti buchi nel file comune delle barre (2 gennaio 2027)**: in `barre_tutte.parquet` 2.695 serie su 8.934 hanno almeno un giorno di borsa mancante in mezzo; fra quelle con scambi mediani da 2 milioni, 113 ne hanno almeno 5 (fra cui TBIO, VIVK, TNXP, WSC). Parte sono sospensioni vere, parte no (DBGI ed EMPD nel 2021: decine di sedute che Alpaca ha). Una prova controlla i suoi casi con Alpaca prima di contare le sedute.
* **Minimo del giorno (2 gennaio 2027)**: `barre_tutte.parquet` non ce l'ha: per la regola SEC 201 va preso dalle barre grezze di Alpaca e confrontato col prezzo corretto (un frazionamento non è un crollo).
* **Studi su nber.org (2 gennaio 2027)**: il sito rifiuta i programmi con un 403, anche sul `robots.txt`: gli studi si cercano altrove.
* **Voti del Senato americano (2 gennaio 2027)**: www.senate.gov non ha un `robots.txt`, ma dopo un centinaio di richieste, una ogni 2 secondi, risponde 403: non si usa per scarichi lunghi.
* **Programmi di vendita a poco a poco nei 424B5 (2 gennaio 2027)**: «at-the-market» e «sales agreement» compaiono anche nelle offerte con sottoscrittori che citano un programma già aperto; e un programma viene spesso rimesso in un prospetto nuovo quando si rinnova la registrazione, anche anni dopo l'accordo.
* **Il conto demo di Alpaca non paga le cedole (2 gennaio 2027)**: la pagina «Paper trading» dice «Paper trading account does NOT simulate dividends» (https://docs.alpaca.markets/docs/paper-trading); non conta nemmeno tasse di vendita e prestito dei titoli. Sul demo un fondo
  che distribuisce gli interessi (BIL, SGOV) rende zero; BOXX li mette nel prezzo: solo prezzo 5,0% nel 2023, 4,9% nel 2024, 4,3% nel 2025, 3,9% nel 2026 (buoni a 3 mesi 5,2%, 5,1%, 4,1%, 3,8%), scarto fra denaro e lettera circa 0,01%, quotato da fine 2022.
* **Limite vero della SEC (2 gennaio 2027)**: con due scarichi insieme ha risposto 429 più volte; ha retto circa una richiesta ogni 4 secondi per il secondo. Uno scarico lungo alla volta.
* **Offerte di azioni nuove, modulo 424B5 (2 gennaio 2027)**: in quelle fatte in una notte la data in copertina del prospetto finale è spesso il giorno dopo l'annuncio, e il prospetto si può usare di solito alla chiusura di due sedute dopo. «from time to time» compare anche nelle copertine di offerte normali: non serve a riconoscere le vendite a poco a poco.
* **Yahoo (2 gennaio 2027)**: il `robots.txt` di `query1.finance.yahoo.com` vieta tutto (`Disallow: /`). Le prove nuove non gli chiedono niente: usano le copie già in casa (`ricerca/dati/`: fondi dei paesi dal 1996, dei settori dal 1998, SPY, QQQ, DIA, IWM, VIX) o Alpaca.
* **Massimo e minimo delle azioni (2 gennaio 2027)**: `barre_tutte.parquet` non li ha; `p176d_barre.parquet` li dà per il 98,8% delle righe dei 1.000 titoli più scambiati (77% di tutte). Fra i titoli da 5 $ con un anno di storia il 1.000° muove fra 33 e 51 milioni di dollari al giorno (mediana, 2017-2024).
* **Prezzi corretti e scorpori inversi (2 gennaio 2027)**: i prezzi corretti di chi ha poi raggruppato le azioni diventano enormi nel passato: per le quote intere e per le soglie di prezzo si usa il prezzo grezzo di quel giorno.
* **Aste e minuti di Alpaca sui titoli molto variabili (2 gennaio 2027)**: l'asta d'apertura coincide in mediana con l'apertura della barra giornaliera; su 924 giorni del 2016-2024 la differenza supera l'1% in 57. Le barre al minuto di un titolo e un giorno a volte mancano anche se la giornaliera c'è (LUMO 2017, CTLP 2019).
* **Barre dal 2016, storia e memoria (2 gennaio 2027)**: con barre che partono dal 2016, una regola che chiede un anno di storia ha il primo universo nel 2017. `rettifiche.correggi()` riscala i prezzi prima del giorno corretto: i confronti esatti fra prezzi vecchi (massimo di 20 giorni, pareggi) possono cambiare per arrotondamento. `p176d_barre.parquet` letto intero costa diversi GB di memoria: si legge una colonna alla volta.
* **Fondi dei paesi prima del 2010, e nomi delle serie (2 gennaio 2027)**: nelle copie di casa dei fondi dei paesi il massimo è spesso uguale al minimo prima del 2010 (EWK: 379 giorni su 2.767 nel 1999-2009). In `barre_tutte.parquet` la colonna `col` non è il simbolo: `correggi()` cerca il simbolo, quindi va chiamata serie per serie col nome del simbolo, se no non corregge niente e non dà errore (`anni_di_ricerca.py` lo fa già).
* **Regola del trader giornaliero, cancellata (2 gennaio 2027)**: dal 4 giugno 2026 la regola 4210 della FINRA non chiede più 25.000 $ a chi fa quattro o più operazioni in giornata in cinque sedute; al suo posto un margine proporzionale all'esposizione della giornata, con i broker che hanno tempo fino al 20 ottobre 2027 (https://www.finra.org/rules-guidance/notices/26-10). Nel passato (2016-2024) la vecchia regola valeva per i conti a margine sotto 25.000 $. Non verificato: da quando Alpaca applica la nuova.
* **Barre di Alpaca sugli estremi (2 gennaio 2027)**: su 12.158 titoli-giorno molto mossi il minimo della barra giornaliera e quello dei minuti differiscono di oltre l'1% in 21 casi, il massimo in 25. Le aste di chiusura si scaricano in fretta a blocchi di un mese per 100 simboli.
* **Massimi e minimi fuori prezzo (2 gennaio 2027)**: in `p176d_barre.parquet` qualche massimo o minimo del giorno è uno scambio isolato fuori prezzo (NVDA 10/6/2024: massimo 195,08 $ con chiusura 121,25 $). Chi entra o esce su un massimo o un minimo giornaliero controlla i casi estremi con il prezzo medio del giorno o con i minuti.
* **Legame fra serie e società (2 gennaio 2027)**: in `legame_tutte.parquet` una società può avere la serie di un'altra che poi ha preso il suo simbolo (Cadence Bancorporation e BancorpSouth, CADE): si confronta il prezzo scritto nel documento con la serie.
* **Depositi congiunti (2 gennaio 2027)**: società gemellate (Carnival spa e plc) depositano lo stesso prospetto con due numeri SEC: i doppioni si tolgono anche per numero di deposito, non solo per società.
* **Ricerca nei dati (2 gennaio 2027)**: chi cerca legge solo `ricerca/anni_di_ricerca.py` (fino al 31/12/2020, con i prezzi riagganciati all'ultimo giorno visibile e senza le serie nate o diventate grandi dopo); chi giudica `ricerca/dati_di_giudizio.py` (fino al 31/12/2024, solo con le ricette salvate).
