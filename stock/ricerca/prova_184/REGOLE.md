# Prova 184: la notte fra azioni (176 V2) con le notizie ufficiali della SEC note alle 15:30, il settore e i titoli gemelli
Regole scritte il 25/12/2026 dallo scout, prima di ogni calcolo. Controllato solo che i dati rispondano e quante righe si legano a una società. Nessun rendimento né segnale guardato.

## Idea
Il guadagno della 176 sta fra la chiusura e l'apertura. In quelle ore escono i risultati trimestrali e il mercato assorbe le notizie. I 25 dati della 176 (`T.F`) sono solo prezzo e volume: il modello non sa se stanotte escono i conti, né se il movimento di oggi viene da un comunicato.
Perché può rendere: (1) chi tiene un titolo nella notte dei risultati è pagato in media di più (Frazzini e Lamont 2007, https://www.nber.org/papers/w13090), ma il premio si sarebbe in parte spostato sui giorni dei comunicati 8-K («The Disappearing Earnings Announcement Premium», https://www.iimb.ac.in/ARC2020/Papers/The_Disappearing_Earnings_Announcement_Premium.pdf); (2) le notizie pubbliche fanno circa metà dell'oscillazione propria di notte, contro il 12% di giorno (Boudoukh, Feldman, Kogan, Richardson 2019, https://ideas.repec.org/a/oup/rfinst/v32y2019i3p992-1033..html); (3) dopo un movimento con notizia i prezzi proseguono, senza notizia tornano (Chan 2003; prova 90: effetto visibile ma piccolo da solo).
Contro: Lou, Polk e Skouras (https://personal.lse.ac.uk/polk/research/TugOfWar.pdf) non trovano differenza fra mesi con e senza notizie; le prove 3, 5, 22, 26 sugli utili da soli non passano. Qui le notizie non sono una strategia: sono dati in più per il modello.

## Dati nuovi (tutti gratuiti)
| Dato | Fonte | Quando si conosce | Scarico |
|---|---|---|---|
| Comunicati 8-K con voci e ora di accettazione, moduli S-3 e 424B, codice di settore | https://www.sec.gov/Archives/edgar/daily-index/bulkdata/submissions.zip (1,6 GB, comprende le società uscite; risponde) | all'ora di accettazione, in ora universale (controllato su un 8-K Apple: 21:30Z = 16:30 di New York) | un file, meno di 10 minuti, senza Alpaca |
| Simbolo di allora -> società | moduli 3/4/5 già in `prova_151/dati/form345` (2015q3-2024q4) | data di deposito | già in casa |
| Titoli gemelli | barre giornaliere già in `ricerca/dati` | fino al giorno prima | già in casa |
| Volume venduto allo scoperto FINRA, per titolo | https://cdn.finra.org/equity/regsho/daily/CNMSshvolAAAAMMGG.txt (dal 1/8/2018; il 2016 risponde 403) | la sera: si usa solo il giorno prima | circa 1.600 file, circa 10 minuti |

Nome del programma per la SEC: «ricerca-azioni contatto@example.com», al massimo 8 richieste al secondo. Prima del calcolo: 20 depositi a caso confrontati con la pagina dell'indice (campo «Accepted»); se l'ora non torna su uno, ci si ferma.
**Legame simbolo -> società**: l'ultimo modulo 3/4/5 con quel simbolo depositato prima di g, non più vecchio di 540 giorni. Mai `company_tickers.json` (è l'elenco di oggi). Copertura misurata: 88,5% delle righe dei 500 (uscite dopo 81,5%, vive 89,7%), 80,7% del resto dei 1.500 (81,7% e 80,5%). Mancano soprattutto le società estere e le rinominate. Dato mancante = valore neutro, mai «vuoto».

## I dati d'ingresso aggiunti
Si usa solo ciò che è accettato entro le **15:30** di New York del giorno g (margine di 15 minuti sulla decisione).

**Notizie (8 colonne).** Data prevista dei risultati: la data dell'8-K voce 2.02 di quattro trimestri prima più 364 giorni, spostata sul giorno di borsa; nessuna previsione se manca quella storia o se c'è stato un 2.02 negli ultimi 45 giorni. L'ora solita (prima dell'apertura o dopo la chiusura) è la maggioranza degli ultimi 4. La «notte di g» va dalle 16:00 di g alle 9:30 della seduta dopo.
1. `stanotte`: 1 se la finestra prevista (data e ora solita) cade nella notte di g, con un giorno di borsa di tolleranza prima e dopo.
2. `distanza`: giorni di borsa da g alla data prevista, tagliati fra -15 e +15 (+15 se non nota).
3. `ora_solita`: +1 dopo la chiusura, -1 prima dell'apertura, 0 se mista o non nota.
4. `usciti`: 1 se un 2.02 è accettato fra le 16:00 della seduta prima e le 15:30 di g.
5. `da_ultimi`: giorni di calendario dall'ultimo 2.02, tagliati a 120 (120 se non noto).
6. `altro_8k`: numero di 8-K senza voce 2.02 nella stessa finestra di `usciti`, al massimo 3.
7. `emissione`: 1 se c'è un 424B o un 8-K voce 3.02 nelle ultime 2 sedute.
8. `notti_prima`: media della notte dello stesso titolo, meno lo SPY, dopo i suoi ultimi 8 comunicati 2.02 (solo notti già finite; 0 se meno di 4).

**Settore e gemelli (4 colonne).** Movimento di oggi (dall'apertura alle 15:45, il dato `oggi` prima del posto) medio dei titoli dello stesso settore (prime due cifre del codice, senza il titolo stesso; 0 se meno di 5) e scarto del titolo da quella media; gli stessi due numeri per i 10 titoli con la correlazione giornaliera più alta nelle 252 sedute fino a g-1. Il codice di settore è quello di oggi (difetto dichiarato).

**Vendite allo scoperto (2 colonne).** Quota del volume venduto allo scoperto di g-1; la stessa meno la sua media delle 20 sedute prima. Prima del 1/8/2018: 0 in tutte e due.

## Modello: identico alla 176 V2 tranne le colonne
`insieme.anni`: 500 grandi e 501-1.500 insieme, stessi posti, 5 `HistGradientBoostingRegressor` con gli stessi parametri e semi, bersaglio notte d'asta meno notte dello SPY tagliata a ±5%, ogni anno 2018-2024 allenato sul 2016…anno prima con gli ultimi 5 giorni esclusi. Stesse righe, stesso universo, aste ufficiali, 25 comprati e 25 venduti, niente corti sotto -7% né su titoli non facili da prestare, prestito 3%.
Primo passo: rifare la V2 senza colonne nuove e controllare che dia le stesse previsioni salvate (differenza sotto 1e-6).

## Versioni: 3, più un controllo
* **V0 fissata**: V2 + notizie (8 colonne).
* V1: V2 + settore e gemelli (4).
* V2bis: V2 + tutte le 14.
* C (controllo, non si sceglie): V2 + la sola colonna «società legata, sì o no». Se C supera la V2 di oltre 1 punto l'anno, il legame porta informazione dal futuro: V0 e V2bis sono annullate.

## Conto, spese, confronto
Sviluppo **2/1/2018 - 31/12/2024**; il 2025 e il 2026 non si leggono, non si scaricano e non si salvano (`ricerca/vault.py`). Leva 1, oltre i contanti. Spese di riferimento 0,01% per lato; accanto 0% e 0,02%.
Due conti, gli stessi della 176: elenco di partenza (`insieme.conto`) ed **elenco completo con il prezzo peggiore** quando asta e barra distano oltre il 5% (`completo_sviluppo.py`, `conto_finale.py`). La lettura usa il secondo.
Confronto: la V2 senza dati nuovi, stessi giorni, stessi titoli, stesse spese; si riporta la serie differenza. Accanto lo SPY degli stessi giorni.
Spese contro guadagno: la V2 rende circa 13 punti base lordi per posizione a notte contro 2 di spese (oltre 6 volte); i dati nuovi non aggiungono operazioni.

## Esame e lettura, scritti prima
Si riporta l'esame intero con `esame(x, confronto=V2, contanti=contanti, sharpe_versioni=[V0, V1, V2bis], n_versioni=3)` e lo stesso con confronto SPY (`ricerca/prova_001/esame.py`).
La **V0** passa solo se, con 0,01% per lato nell'elenco completo, valgono tutte:
1. criterio del proprietario: rende più dello SPY degli stessi giorni con discesa peggiore non superiore;
2. rende almeno **2 punti l'anno** più della V2, con la differenza positiva in almeno 5 anni su 7;
3. t robusto della serie differenza almeno 2;
4. probabilità di battere la V2, con lo sconto, almeno 0,80;
5. discesa peggiore non oltre quella della V2 più 1 punto;
6. la differenza resta positiva senza il 2020.

V1 e V2bis si riportano; non sostituiscono la V0. Se non passa la V0, la prova non passa.

## Rimescolati
I blocchi di colonne nuove di V0 si rimescolano fra i titoli dello stesso giorno (riga intera, in allenamento e in prova), 20 volte, con riallenamento. Per contenere il tempo, qui e nel loro confronto si usa il solo seme 1 (V0 e V2 rifatte anch'esse con il solo seme 1). Si conta quante volte su 20 passano le condizioni 2, 3, 5 e 6, e dove sta la differenza vera. La prova vale solo se passano al massimo 1 volta su 20 e la differenza vera supera il 95° percentile.

## Da riportare comunque
Quota di posizioni con `stanotte` = 1 nella V2 e nella V0, quanto rendono per lato e quanto pesano sulle 10 notti peggiori; copertura del legame per anno; giorni buoni. Diagnostica dichiarata, non giudicata e non usabile: la V0 con la data vera del comunicato al posto della prevista (guarda nel futuro, dice solo quanto varrebbe un calendario migliore).

## Periodo chiuso
2025-2026: una volta sola, solo dopo il PASS scritto di backtest-auditor, per la V0 senza cambiamenti (modello per il 2025 allenato sul 2016-2024, per il 2026 sul 2016-2025; legame e depositi estesi allora). Si legge: V0 sopra lo SPY con discesa non peggiore, e sopra la V2 negli stessi giorni. Quelle notti sono già state lette molte volte per questa famiglia: non è un periodo pulito.
Il paper in corso della 176 non cambia senza l'ok del proprietario; se la V0 passa, va **accanto**. In diretta serve leggere il flusso dei depositi della SEC prima delle 15:30.

## Stima e tempo
Guadagno atteso: +3 punti l'anno sopra la V2 a leva 1, probabilità 0,30 (0,9). È una stima, non una misura.
Cosa può farla fallire: il modello sente già le notizie da prezzo e volume; il premio dei risultati è quasi sparito; la data prevista sbaglia di qualche giorno; le notti dei risultati aumentano la discesa; il bersaglio tagliato a ±5% nasconde i salti grandi.
Tempo (stima): scarico 20 minuti, tabella 30, modelli circa 2 ore, rimescolati circa 1 ora su 4 processori.
