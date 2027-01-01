# Prova 288: ambiguità chiuse prima di ogni rendimento (ora UTC)

## 31 dicembre 2026, circa le 10:05 (nessun rendimento calcolato)
1. **Scarico.** `lda.gov` non offre archivi interi per anno o trimestre; senza chiave il limite scritto nella documentazione (`/api/openapi/v1/`) è 15 richieste al minuto, 25 moduli a pagina. Si scarica a una richiesta ogni 4,2 secondi,
   per anno e trimestre, con i filtri `filing_amount_reported_min=1` (solo moduli con un importo) e `filing_dt_posted_before=1° aprile di Y+1` (niente dopo il 31 marzo). Script `scarica.py`, ripresa da `dati/p288/avanzamento.json`.
   Restano fuori: moduli senza importo («meno di 5.000 dollari» o nessuna attività). Un emendamento che porta un importo a «senza importo» non si vede e resta quello di prima.
2. **Scelta di aprile 2015 (gennaio-marzo 2016).** Non si può fare: i prezzi di Alpaca cominciano il 4 gennaio 2016 e l'universo al 31 marzo 2015 chiede 63 giorni di scambi. Scegliere l'universo con i dati del 2016 sarebbe guardare avanti,
   usare un'altra fonte lascerebbe fuori le società uscite dalla borsa. Lettura: **dal 4 gennaio 2016 alla chiusura del 1° aprile 2016 tutte le versioni tengono lo SPY** (in V2 niente posizioni). Quindi non si scarica Y=2014.
3. **Controllo delle 50 spese più grandi.** Fra i clienti con le spese più grandi ci sono associazioni di categoria, coalizioni, enti pubblici, società non quotate: non possono avere una società SEC. Lettura: le «50 spese più grandi»
   sono le 50 più grandi **fra i clienti che in quell'anno erano società con azioni quotate negli Stati Uniti** (o loro controllate), decise a mano e salvate in `tabelle/prime_spese.csv`; almeno 45 devono essere legate. Si controlla ogni anno
   2015-2023; uno solo sotto 45 ferma la prova. Si riporta anche il conto letterale (tutte le prime 50 clienti).
4. **Le «prime 50» del controllo a mano** sono le 50 scelte per intensità ogni anno (tutti gli anni insieme), 20 a caso con seme 288.
5. **Universo.** Ultimo giorno di borsa fino al 31 marzo; controvalore sommato sugli ultimi 63 giorni (nel 2016 sono 61: i prezzi cominciano il 4 gennaio); chiusura non corretta sopra 5 $; società da `attacca_serie()`; «ordinaria americana» = ha depositato un 10-K o 10-Q (con l'attivo) negli
   ultimi 18 mesi prima del 31 marzo; fuori le società veicolo (codice 6770), i fondi su merci e simili (6221, 6726) e i nomi da fondo quotato (ETF, ETN, iShares, SPDR, ProShares, Direxion, Index Fund). Una società con due classi di azioni
   conta una volta (la più scambiata).
6. **Attivo totale**: voce `Assets` in dollari di `dati/conti/`, da moduli accettati entro il 31 marzo, la data di bilancio più recente e non più vecchia di 18 mesi.
7. **Ultima versione**: per ogni coppia depositante-cliente, anno e trimestre, il modulo con `dt_posted` più recente (entro il 31 marzo di Y+1).
8. **In proprio o consulenti**: se fra i moduli legati alla società ce n'è uno con `expenses`, la spesa è la somma delle `expenses` (comprende già i consulenti); altrimenti la somma degli `income`.
   I moduli dei subappaltatori (cliente scritto «X on behalf of Y», «obo», «o/b/o», «(for Y)») si scartano: l'incasso del consulente principale li contiene già, contarli sarebbe la stessa spesa due volte.
9. **Legame nome-società**: nomi SEC di oggi e passati (moduli dei bilanci 2009-2024 ed elenco `formerNames` della SEC) e nomi dei clienti, resi uguali togliendo segni, forma giuridica, sigla dello Stato, «the», «and subsidiaries»
   e le parti fra parentesi (il «formerly X» si prova come secondo nome). Si confronta solo con le società dell'universo di quell'anno. Il resto (controllate con nome proprio, casi dubbi, omonimi) sta in `tabelle/legami_a_mano.csv`,
   scritta prima di ogni rendimento. Una controllata quotata a sé non va alla controllante.
10. **Gruppi di V3**: ad aprile il peso di ogni titolo è la media dei pesi uguali delle ultime tre scelte (una sola nel 2016, due nel 2017); si riportano tutti i titoli a quel peso.
11. **Acquisto e vendita**: asta di chiusura del primo giorno di borsa di aprile (prezzo ufficiale di Alpaca; se manca o dista più del 10% dalla chiusura della barra, la chiusura della barra). Alla fine del 2024 le posizioni restano
    valutate alla chiusura. Un titolo uscito dalla borsa resta in contanti all'ultimo prezzo, senza interessi, fino alla scelta dopo.
12. **SPY**: chiusure di Yahoo (`dati/SPY.csv`), rendimento totale da «Adj Close». I contanti dell'esame da `contanti.py`.
13. **Le due probabilità**: quella dello Sharpe sopra quello dello SPY (`confronto_spy`) e quella della serie «strategia meno SPY» con lo sconto per le 3 versioni.

## 31 dicembre 2026, 12:20 (nessun rendimento calcolato)
14. **Nomi dei clienti.** `lda.gov` dà spesso il nome del cliente di oggi anche nei moduli vecchi (per esempio «Meta Platforms» nel 2015): per questo si usano i nomi SEC di oggi e passati, e la tabella a mano.
15. **Tabella a mano**: `tabelle/legami_a_mano.csv`; più numeri SEC sulla stessa riga = società riorganizzata, vale quello che è nell'universo di quell'anno. Si completa sulle spese più grandi di ogni anno **prima** di ogni rendimento.
16. **Controllo del 2015**: 50 società americane quotate fra le spese più grandi (`tabelle/quotate.csv`), 46 legate in automatico, 50 con la tabella a mano (soglia 45). Conto letterale sulle prime 50 clienti: 26 (il resto sono associazioni, private, estere).
17. **Buco nei dati comuni (segnalato, non corretto)**: `barre_complete.parquet` e il legame non hanno la vecchia Dow Chemical (simbolo DOW, gennaio 2016 - agosto 2017): manca dall'universo 2016 e 2017.
    La sua intensità (circa 10 milioni di spesa su un attivo di decine di miliardi) è lontana da quelle delle piccole società.

## Ripresa (per chi continua)
1. Scarico: `pgrep -f prova_288/scarica.py`; se è fermo, `nohup setsid python3 stock/ricerca/prova_288/scarica.py > /dev/null 2>&1 &` (riprende da `dati/p288/avanzamento.json`). Finito quando `dati/p288/diario.txt` dice `SCARICO COMPLETO`.
2. `controlli prime`, poi aggiungere a `tabelle/quotate.csv` (2016-2023) e a `tabelle/legami_a_mano.csv`, poi `controlli conta` (almeno 45 ogni anno).
3. `controlli venti` (20 casi a mano; più di 2 errori: una sola regola generale, qui scritta, e 20 nuovi) e `controlli uscite`.
4. Solo dopo: `python3 -m stock.ricerca.prova_288.prova` (scarica le aste, al massimo 14 richieste al minuto, e calcola V1, V2, V3 e il rimescolato; scrive `varianti.csv`, `serie.csv`, `risultati.json`). Poi `RISULTATI.md`.
   `prova.py` non è ancora mai girato su dati veri (il motore `conto.py` è provato con `prova_motore.py`).

## Dove sta nel calcolo ogni costo di `stock/README.md` (file `conto.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | niente da togliere |
| 0,0043 $ per azione per lato (aste) | `spese()`, su ogni acquisto e vendita, sulle azioni al prezzo non corretto |
| Tassa SEC 20,60 $ per milione venduto | `spese()`, sulle vendite |
| Tassa FINRA 0,000166 $ per azione, al massimo 8,30 $ | `spese()`, sulle vendite |
| Scarto di prezzo | 0: solo aste |
| Prestito 3% sui corti | `gira()`, ogni giorno di calendario sul valore dello SPY corto (V2) |
| Debito 6,75% su 360 giorni | `gira()`, sui lunghi oltre il 100% del conto; il ricavato dei corti non lo riduce |
| Margine e chiusura forzata | `gira()`, ogni giorno: corti il più alto fra 5 $ a quota e 30%, lunghi 25% |
| Dividendi | prezzi corretti «all» di Alpaca (lunghi) e «Adj Close» di Yahoo (SPY, anche corto) |
| Quote intere allo scoperto | SPY corto arrotondato per difetto |
| Adesioni volontarie 100 $ | non si aderisce a nessuna |

## 1° gennaio 2027, ripresa dalle 13:45 (nessun rendimento calcolato)
18. **Quotate del 2016-2023** aggiunte a `tabelle/quotate.csv` alle 13:52, guardando solo anno, nome e spesa (senza la colonna del legame), fra le prime 100 spese di ogni anno: 51-57 nomi per anno. Società americane quotate quell'anno e loro controllate (punto 3); fuori le controllate di gruppi esteri (come nel 2015),
    Calpine dal 2018 (privata) e iHeartMedia 2017 (non quotata in una borsa); dentro Medtronic, Horizon, Invesco e Teva. Prima di scrivere l'elenco avevo visto solo, per anno, quante delle prime 50 clienti (tutte, con la tabella a mano) erano legate.
19. **Primo conto automatico** (`conta_auto.py`, senza tabella a mano), su 50: 2015 46, 2016 43, 2017 44, 2018 43, 2019 46, 2020 43, 2021 44, 2022 46, 2023 47. Sotto la soglia di 45: la prova si era fermata. Poi la «Seconda nota della sessione» in `REGOLE.md`.

## 1° gennaio 2027, 13:57: letture della seconda nota, scritte prima di rifare il conto
20. **Regola 1.** Vale sul nome reso uguale del cliente, dopo che tutti i modi di prima (nome, nome di prima, controllata) non hanno trovato niente. Se alla fine del nome stanno più espressioni dell'elenco, si toglie la più lunga («north america» prima di «america», «client services» prima di «services»). Resta sempre almeno una parola.
    Dopo ogni taglio si cerca il nome intero rimasto fra i nomi SEC; se corrisponde a più di una società dell'universo di quell'anno non si lega e ci si ferma.
21. **Regola 2.** «Nome di una parola sola» è il nome del cliente reso uguale, non quello rimasto dopo i tagli. «Simbolo usato quell'anno»: il simbolo più frequente scritto dalla società nei moduli 3, 4 e 5 della SEC (`prova_184/scarica.py`, `moduli()`) depositati dal 1° gennaio dell'anno della spesa al 31 marzo dopo; non il simbolo di oggi.
    Serve che una sola società dell'universo di quell'anno lo usi.
22. **I 30 legami nuovi**: le coppie diverse (nome del cliente reso uguale, società) create dalle due regole su tutti i moduli 2015-2023, 30 a caso con seme 288 (tutte, se sono meno di 30). Più di 2 sbagliate fermano la prova.
    I subappaltatori restano scartati come al punto 8.
23. **Il conto** è quello di prima, con `conta_auto.py` senza cambiare il modo di contare (una società è nell'elenco se è nell'elenco il nome del primo modulo del suo gruppo). Lo stesso giro stampa i 30 legami e, solo come informazione, i nomi dell'elenco che finiscono in un gruppo con un altro primo nome.

## 1° gennaio 2027, 13:59: esito (nessun rendimento calcolato)
24. **Conto rifatto, una volta**: 2015 46 su 49, 2016 45 su 50, **2017 43 su 48**, 2018 45, 2019 47, 2020 45, **2021 44 su 50**, 2022 46, 2023 47. Due anni sotto 45.
25. **I 30 legami nuovi: almeno 9 sbagliati** (soglia 2), tutti dalla regola del simbolo: INSP (rete televisiva), WTW (ruote per auto), CSL (armatore canadese), CMG (consorzio per la difesa), PATH (ente per la salute), ESS (accumulo di energia), WING (società di Alphabet), CHS (cooperativa agricola), FHN (sistema sanitario).
    Dubbio ADM; giusti o non controllati sul modulo gli altri. Letti con il nome scritto, chi deposita e la descrizione del cliente su `lda.gov` (13 richieste, un modulo per nome).
26. **Difetto del conto (mio, non corretto)**: quando più nomi finiscono nella stessa società, il nome dell'elenco che non è il primo del gruppo esce dall'elenco anche se è legato (per questo 49 e 48 invece di 50). Sposta il conteggio, non l'esito: il punto 25 basta da solo a fermare.
27. **La prova si chiude come non misurabile** (seconda nota di `REGOLE.md`). La tabella a mano non è stata completata e i punti 3 e 4 della «Ripresa» non si fanno.
