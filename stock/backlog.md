# Difetti e cose da fare dell'area azioni (lista unica, dal 23 dicembre 2026)

Una riga per cosa, con il peso e dove è stata trovata. Quando si chiude, si toglie e si scrive in `STATO.md`.

## Codice degli ordini (un solo gruppo di correzioni, poi live-path-reviewer, poi l'ok del proprietario)
| Peso | Dove | Cosa | Trovato in |
|---|---|---|---|
| Basso | barre a volume zero di Alpaca nelle prove a eventi già fatte (190 bis, 195, 196 e vicine): non passate, non si rifanno; la notte fra azioni è controllata (0-4 posizioni toccate) |
| Basso | `ricerca/rettifiche_sbagliate.csv`: manca lo scorporo di LGND (OABI, novembre 2022: crollo finto del 14%) e FF è resa neutra alla data sbagliata (trovati dalla 206). Correggere e controllare che la 13 e la 176 non cambino |
| Basso | `demo2/macchina/avvia.py`, `--prova` | con Yahoo o la Cboe fermi da molti giorni dice ancora «tutto a posto», con una nota: limitarla a un giorno di ritardo | `revisioni/2026-12-23-demo2-macchina.md` |
| Medio | **il blocco dello scout lascia leggere alcuni file con risultati** (29/12): `PROGRAMMA_OGNI_GIORNO.md`, `METODO_REVISIONE.md`, `da_fare_proprietario.md`, `domande_intermediari.md` e i dati della scheda in dashboard. L'incarico fisso li vieta; il blocco sta in `.claude/hooks/prove_indipendenti.py`, che cambia la sessione custode |
| Medio | **dividendi nel secondo demo**: da marzo 2027 il paper conterà i dividendi dello SPY e le parti del demo no (confronto del 28/12). Stima dell'allocatore: circa 1 punto l'anno. Da correggere prima di marzo, con live-path-reviewer e reinstallazione |
| Basso | confronto del lunedì: il giornale e lo stato del demo stanno solo sulla macchina dal 24/12; la divisione per strategia si ricostruisce a mano. Serve un'esportazione settimanale senza chiavi (cassetta delle richieste, riga 4 di `da_fare_proprietario.md`) e una linea del paper a leva 2 con le regole del demo |
| Basso | `README.md`, costi: manca la voce «CAT» (0,01 $ al giorno con ordini) |
| Medio | **venduti difficili da prestare** (revisore della 197): il paper salva dal 28/12 i non prestabili del pomeriggio, ma non il costo del prestito, che Alpaca non pubblica gratis. Senza costo vero il 3% resta un'ipotesi; con il 24-29% il vantaggio del 2025-2026 sparisce |
| Basso | `prova_176/completo.py` tiene due simboli per 34 società (FI/FISV, BK/BNY): tolti a valle in `conto_finale.pulita()`; le prove 176, 180, 189 e 192 usano ancora `prudente()` (differenza sotto 0,3 punti l'anno) |
| Medio | `servizio/strategia_vix.py`, blocco «ordine non partito» | se la rete cade dopo che Alpaca ha accettato l'ordine, la cassa torna com'era e la regola resta ferma fino a un intervento a mano | `revisioni/2026-12-18-tetto-10k.md`, Medio B1 |
| Medio | `servizio/strategia_vix.py` | nessun allarme se l'ordine si esegue solo in parte; motivo di un ordine respinto non salvato | `revisioni/2026-12-16-ordine-day.md`, Medio 1; `2026-12-13-servizio-v2.md`, Medio 5 |
| Medio | `demo2/esegui.py`, righe del giornale | a borsa chiusa le righe portano la data della seduta dopo | controllo di qualità del 22/12 |
| Medio | `demo2/giro.sh` | se il salvataggio fallisce dopo un ordine, l'ordine resta fuori dal giornale | `revisioni/2026-12-17-secondo-demo.md` |
| Medio | `demo2/esegui.py`, fine del giro | se lo SPY è eseguito e poi cade l'ordine dell'IEF, la riga dello SPY non entra nel giornale (parti e posizione restano giuste) | `revisioni/2026-12-23-demo2-macchina.md`, Medio 4 |
| Medio | `demo2/` | dividendi e interessi sui contanti entrano nel conto ma non nelle cinque parti (circa 2,4 punti l'anno in meno per una parte sempre nello SPY, stima); prossimo stacco dello SPY a marzo 2027 | `revisioni/2026-12-21-leva-2.md`, Medio 3 |
| Medio | `demo2/` | `FERMO` blocca anche le vendite; manca un comando che venda tutto (decisione del proprietario) | idem, decisione 4 |
| Basso | `demo2/esegui.py`, `interessi` | contati dallo scambio e non dal regolamento | revisione della 153, trappola 54 |
| Basso | `demo2/esegui.py` | quote divise male fra le parti se la vendita «tutte ferme» si esegue in parte; piccole vendite di pochi dollari ogni giorno; controllo del potere d'acquisto solo dal campo di Alpaca; `assert 1.0 <= LEVA` | `revisioni/2026-12-21-leva-2.md`, R1, R2, Bassi 5 e 6 |

## Prezzi di Yahoo con i buchi (seconda fonte, 23/12/2026)
| Peso | Cosa |
|---|---|
| Basso | paper: un buco mai riempito smette di essere un errore dopo 15 giorni di borsa, e una riga unirebbe due giorni; una chiusura della borsa fuori programma fermerebbe il paper per 15 giorni |
| Basso | paper: fra le 16:15 e le 16:31 di New York la barra di Alpaca di oggi può non essere intera (il paper non gira a quell'ora) |
| Basso | demo: il riempimento si vede solo in `journalctl`, non in dashboard |
| Basso | soglia del controllo dei dividendi (1e-4) stretta per i fondi a prezzo basso: 13 buchi su 860 non riempiti per l'arrotondamento al centesimo; portarla a 5e-4. Se la IEX risponde con un errore non si riempie niente |

## Dashboard
| Peso | Cosa |
|---|---|
| Medio | le viste chieste dalla regola comune 7: guadagno a 7 giorni, 30 giorni e dall'inizio, giorno per giorno, per demo 1, demo 2 e paper; paper, demo e ricerca sugli stessi giorni (il mattone `CurveA100` esiste) |
| Medio | il paper mostra i numeri in avanti solo per la 13: aggiungere le altre dieci linee con lo SPY accanto |

## Ricerca
| Peso | Cosa |
|---|---|
| Medio | la 56 resta nel paper come calcolo, bocciata: il suo 2025-2026 usa anch'esso valori corretti dopo |
| Medio | strategie in corso mai passate dal revisore: 35, 60, 61 |
| Medio | controllare le altre prove con serie FRED ricalcolate (trappola 61) e con lo SPY su giorni diversi (trappola 62) |
| Medio | la 50 nel 2025-2026 fa 12,5% l'anno con un giorno di attesa e 3,6% senza |
| Medio | da riaprire ora che il sito della SEC risponde: 25 (testi dei bilanci, 15-20 GB da leggere al volo) e 79 (avvisi di cancellazione: 12.945 depositi con voce 3.01 dal 2016 in `dati/depositi_sec/`, simbolo per il 93%; il corto però su questi titoli quasi sempre non si può fare). 70 e 72 riaperte il 25/12 |
| Basso | 72 bis: il controllo sul modulo 25-NSE scarta società vere quando tolgono dalla borsa solo un'obbligazione (Otis, Carrier, Fortive, Yum China); correggerlo prima di riusarlo. Non rifatta: con differenza zero e t zero non cambierebbe la decisione |
| Basso | 118 e 120 hanno salvato serie del 2025-2026 senza registrarle (basi già aperte) |
| Basso | dalla 13 in poi il codice di salvataggio delle regole c'è in 31 righe del registro su 146: dalla 159 si scrive sempre |
| Basso | BATS e TXSE fuori dal filtro dei titoli della 13; 249 MB di file nel repository (in gran parte la 31) |
| Medio | quanto capitale alla 88 nel secondo demo (per portfolio-allocator, lunedì 28/12): senza la 88 il gruppo fa 18,0%/−27,9% invece di 16,6%/−24,0% nel 2016-2024 e 18,8%/−18,7% invece di 16,7%/−15,2% nel 2025-2026 (`ricerca/prova_153/risultati/nel_demo.txt`). Rinviato: la discesa recente resterebbe sotto lo SPY per 0,1 punti e la 88 è l'unica con prove esterne solide. Ogni cambio lo decide il proprietario |
| Basso | `demo_notte/` (non accesa): con il disco pieno l'uscita non parte, perché lo stato si scrive prima degli ordini (`avvia.py`, `esegui.py`); `costo_pb` contiene anche un'ora di movimento dei prezzi. Da chiudere prima di un'eventuale accensione |
| Fatto (26/12) | legame simbolo-società: rifatto in `ricerca/legame.py` confrontando i prezzi scritti dagli amministratori nei moduli con le chiusure di tutte le serie. Copre l'87,8% delle righe dei 1.500 titoli (prima 83,5%), l'86% con l'impronta controllata; riconosce chi ha cambiato simbolo (META, GOOGL, XYZ) e toglie le società sbagliate per un simbolo riusato (COR, WTW, AXON: 1% delle righe). Restano fuori quasi solo le società estere, che non depositano quei moduli. **Le prove nuove usano `legame.attacca()`**, non più `prova_184/scarica.moduli()`. Le prove 184, 187, 25 bis, 70 bis, 72 bis, 190 bis, 195 e 196 non sono passate e non si rifanno |
| Medio | **scorpori corretti al contrario da Alpaca** (trovato il 25/12 dalla 25 bis): 80 giorni in cui le barre corrette inventano un crollo o un balzo (RTX 3/4/2020 −71%, NVS 9/4/2019 −82%); elenco `ricerca/rettifiche_sbagliate.csv`, correzione `ricerca/rettifiche.py`. Controllate la 13 (nessuno di quei titoli era nella classifica alta o bassa) e la 176 V2 (43 posizioni con una correzione, −0,2 punti in 7 anni; un corto su BHVN il 3/10/2022 vale +1,45 punti finti su 224). Da fare: rifare solo le prove con poche azioni in mano bocciate per poco; le altre no, l'effetto su una cesta di 500 titoli è di pochi decimi l'anno [stima] |
| Basso | `dati/p176d`: per GRUB, CZR, WES e SPB c'è un'asta di un altro titolo datata dopo l'ultima barra (`ricerca/prova_188/risultati/aste_dopo_l_ultima_barra.csv`). Nessuna posizione della 176 V2 la usa (contate il 25/12); restano 4 righe d'allenamento su 2,5 milioni. Da togliere quando si riscaricano i dati per il modello del 2027 |
| Basso | `prova_134/dati`: nessuna fusione in contanti prima del 2020 e alcune mancanti nel 2020 (TSRO, LOXO, ARQL, THOR da verificare): chi tiene azioni oltre una notte prende un −30% finto; nella 188 al massimo 1,1 punti l'anno, esito uguale |
| Basso | **le prime 5 notti di ogni mese hanno circa il 10% di titoli in meno nella ricerca della 176** (446 e 860 invece di 496 e 985, contati il 26/12 su `dati/p176_*`): i titoli entrati nell'elenco quel mese non hanno le aste scaricate dei giorni prima. Nel paper ci sono, quindi in quelle notti la scelta può differire. Non è un errore di calcolo (chi manca non si compra), ma nel confronto settimanale va tenuto a parte |
| Medio | `demo_notte/` (non accesa): dopo l'approvazione del 25/12 sono cambiati il modello del 2027 nella lista dei file (`macchina/file.txt`) e `paper/notte_t5.py` (un argomento in più in `decidi`, che il demo non chiama; media divisa per il numero vero dei modelli). Prima di un'eventuale accensione un passaggio di live-path-reviewer su queste due cose insieme ai bassi già scritti |
| Medio | `ricerca/legame.py` non riconosce alcune società grandi, anche uscite dalla borsa (EQR, AET, CBS/VIAC, SIVB, MON): restano fuori dall'universo delle prove che lo usano, circa lo 0,6% dei mesi-società (stima della 215, 29/12). Da correggere a mano prima della prossima prova che passi il suo esame con questo strumento |
| Basso | le barre in casa scaricate senza `asof` possono nascondere la società vecchia di un simbolo riusato; DD e DOW hanno la stessa serie in 8 mesi, casi simili IQV/Q e LOGC/WISH (visto nella 215, 29/12) |
| Medio | **per la sessione custode**: a ogni avvio `.claude/hooks/session-start.sh` prova a installare `requirements.txt` con Python 3.13, non ci riesce (numpy 1.26.4, pandas e aiohttp 3.9.5 da compilare) e lascia ogni volta circa 300 MB in `/tmp/pip-*`: il 29/12 erano 1.627 cartelle, circa 22 GB, e il disco era pieno (181 MB liberi). Rimedio: saltare l'installazione se i pacchetti ci sono già, o cancellare gli avanzi alla fine. Fino ad allora, se il disco scende sotto 2 GB: cancellare `/tmp/pip-*` quando nessuna installazione è in corso |
| Medio | **prima della prossima reinstallazione del secondo demo**: dal 29/12 `paper/aggiorna.py`, che il demo importa, usa `paper/ordine.py`; mancava nell'elenco dei file da copiare (la copia non sarebbe partita), aggiunto la sera del 29/12 in `demo2/macchina/file.txt` e `demo_notte/macchina/file.txt`. Il demo non chiama quel controllo e la copia sulla macchina non è cambiata. Alla reinstallazione live-path-reviewer guardi insieme `aggiorna.py`, `ordine.py`, `ricerca/vault.py` e i due elenchi |
| Basso | `demo_notte/` (non accesa): due test dell'allarme dipendono dalla data vera e dal 28/12 non passano («il 2026-12-28 non c'è stata nessuna entrata»); fissare la data nei test prima di un'eventuale accensione |
| Medio | **per la sessione custode**: per le azioni il proprietario il 29/12 sera accetta un anno in perdita («1 anno in perdita lo possiamo accettare»); `REGOLE_COMUNI.md` sezione 4 punto 4 dice ancora «ogni anno positivo». Da aggiornare per le azioni; per le crypto va chiesto a lui |
| Medio | le prove 118, 120, 126, 131, 135, 145, 179, 181 e 184 usano le serie della 13 o della 176 salvate senza la commissione di 0,0043 $ per azione (vista nella 217, 29/12): i loro numeri con la notte sono più belli del vero. Nessuna è nel paper o sul demo; da rifare solo se una si riapre. Nel paper la riga più vicina al vero per la 13 è `13-notte+1pb` |
| Basso | idea lasciata dallo scout il 30/12: le sospensioni degli scambi per movimento troppo veloce (elenco storico di Nasdaq, gratis dal 2016, mai usato). Lo scout ha letto uno studio esterno con risultati del 2024-2026 e non l'ha scritta: se si prova, la scrive un altro giro che non li ha visti |
| Medio | **con 10.000 $ le due strategie della notte non si aprono intere** (30/12, controllo della base): allo scoperto servono azioni intere. Nella 13 ogni posizione vale 100 $ e il 47% delle vendite del 2024 riguarda azioni sopra 100 $ (1.247 contate, un giorno ogni 10); nella 176 vale 200 $ e il 6% è sopra 200 $. In più le aste di Alpaca chiedono un conto da 30.000 $ (prova 193). Nel paper i conti sono in percentuale e non lo vedono: prima di un demo della notte va rifatto il conto con le quote intere, o si usano meno posizioni |
| Medio | in dashboard il passato mese per mese della notte fra azioni (`dashboard/strumenti/azioni_dati.py`, `serie_passate`) usa la serie senza la commissione di 0,0043 $ per azione: più bella del vero di circa 6 punti l'anno (prova 217). `paper/CONFRONTO_SPY.md` la conta già. Da rifare salvando in git la serie con la commissione |
| Basso | le prove vecchie che prendono lo SPY di confronto dalle barre corrette di Alpaca lo vedono più basso di circa mezzo punto nel 2016 e nel 2018 (due dividendi mancanti, visto nella 222, 30/12): circa 0,1 punti l'anno a loro favore. Nessuna decisione cambia da sola; da correggere se una si riapre |
