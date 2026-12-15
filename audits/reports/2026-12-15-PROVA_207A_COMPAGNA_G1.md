# Revisione della prova 207 variante A come compagna di G1 al 20% (80% G1 + 20% 207 A, scelta dalla prova 224)

Data: 15 dicembre 2026. Area: crypto. Revisore: backtest-auditor. Solo periodo di sviluppo (fino al 31 dicembre 2024): nessun dato della
207 dal 1° gennaio 2025 letto o stampato; G1 tagliata al 23 dicembre 2024 appena letta; i file `vault_` non sono stati letti.
Riproduzione: `audits/repro/prova207a_2026-12-15.py` (esiti `audits/repro/prova207a_2026-12-15_esito_<parte>.json`), eseguito dalla radice
con `python3 -I audits/repro/prova207a_2026-12-15.py <parte>`; prima `rifai` (cache nella cartella temporanea della sessione).

## Riepilogo e verdetto

**PASS tecnico dei numeri dello sviluppo; ma la scelta non mostra che 207 A aggiunga qualcosa a G1 oltre al Bitcoin con lo stesso
interruttore.** Nessun problema Bloccante nel calcolo: la serie di 207 A si rifà identica dal codice (differenza 1e-16), la miscela della 224
identica (1e-16), i cinque criteri della 224 identici; la prova del taglio dà pesi identici in 12 lunedì su 12 (nessuno sguardo nel futuro);
costi, funding (uguale ai regolamenti al centesimo), dati e leva (1, nessuna liquidazione possibile) sono puliti.

Cinque problemi Alti, che riguardano cosa la scelta dimostra e come aprire il periodo chiuso:
1. **Il vantaggio viene dall'interruttore su Bitcoin e dal comprare il mercato, non dal momento.** G1 + 20% Bitcoin con lo stesso interruttore
   (sopra la media dei 100 giorni) passa anche lui tutti e cinque i criteri della 224 (Sharpe 1,961, discesa uguale al riferimento); tutte le
   monete ammesse con l'interruttore 1,969; 200 scelte a caso con la stessa banda e lo stesso interruttore: mediana 1,947, il 22% fa meglio di
   207 A e l'**8% passa tutti e cinque i criteri**; senza interruttore 207 A scende a 1,845 (come G1 sola, 1,835).
2. **La scelta è al livello del rumore e sta su un picco.** Margine sul riferimento +0,038 di Sharpe: nel ricampionamento a blocchi è sotto zero
   nel 45-46% dei casi; con la media di Bitcoin a 80, 90, 110 o 120 giorni (±10% e ±20%) 207 A non passa più la scelta (a 110 cambiano solo 4
   settimane); entrata un giorno dopo: non passa; senza le 3 settimane migliori di 207 A la miscela (1,854) scende sotto il riferimento (1,890)
   e torna come G1 (1,855); passa una sola altra candidata su 200, e 5 su 200 battono il riferimento con margini simili.
3. **L'esame in vigore non è passato**: miscela 0,50 (t robusto 2,95, sotto 3); 207 A da sola 0,00 (t 0,98, 2022 e 2024 negativi). La regola 4
   del periodo chiuso (`research/VAULT.md:21`) chiede esame e revisione: l'apertura sarebbe solo per scelta del proprietario, come per 205 e 223,
   e consuma l'unica apertura della 207 (A e B, anche accanto a F5).
4. **Il criterio della conferma non lo passa nemmeno lo sviluppo**: «rendimento composto almeno pari a G1 da sola» — sullo sviluppo la
   miscela fa +560% contro +636% di G1 (+60,3% l'anno contro +64,7%): un «no» nel periodo chiuso è probabile anche se 207 A funzionasse come nello
   sviluppo, e un «sì» misurerebbe soprattutto le altcoin con l'interruttore nel 2025-2026.
5. **Il programma del periodo chiuso non c'è ancora e le regole hanno un buco**: il `main` della 207 non può girare sul periodo chiuso (righe
   102, 111, 118, 162, 178-186); le sue funzioni sì (verificato: stessi pesi del `main`, differenza 0). La serie «57 G1» finisce il 28 settembre
   2026, le regole chiedono fino al 29 novembre 2026, e la funzione della 224 riempie le settimane mancanti con zero.

PASS vuol dire «tecnicamente credibile», non «da aprire» né «da promuovere».

**Indipendenza.** Il brief non conteneva giudizi sul risultato; diceva che 207 A è «scelta dalla prova 224». Le regole della 224 (sezione del
periodo chiuso, `DUECENTOVENTIQUATTRESIMA.md:64-67`) contengono i numeri della scelta (Sharpe 1,99 contro 1,84, discesa −15,4% contro −28,8%):
li ho letti perché fanno parte del file di regole; il verdetto non li usa, li rifà. Ho letto gli audit precedenti (204, 205, 223) solo dopo aver
formato il verdetto.

## Oggetto

* **Strategia**: prova 207 variante A, «le monete forti nei rialzi»: ogni lunedì alle 00:00, se la chiusura di Bitcoin della domenica è sopra la
  media delle ultime 100 chiusure, compra il 20% delle 100 monete più liquide con il rendimento a 28 giorni più alto (entra nel 20%, esce sotto il
  40%), pesi inverso della volatilità a 30 giorni, somma 100%, tetto 25% a moneta, ordini limite all'apertura e poi a mercato, funding vero;
  altrimenti contanti. Messa al **20% accanto a G1** (serie «57 G1», G1 al 200%), ribilanciata ogni lunedì, come dalla prova 224.
* **Regole**: 207 `research/programma7/DUECENTOSETTESIMA.md`, commit `06d5b5b` (12 dic 19:38:23) e `f4caa14` (19:38:50, solo il titolo della 205);
  224 `research/programma7/DUECENTOVENTIQUATTRESIMA.md`, commit `1b6f215` (15 dic 06:03:10), sezione del periodo chiuso `4f5539c` (06:42:35).
* **Codice e risultati**: 207 `duecentosettesima.py`, risultati e registro `e01ffe8` (19:43:49; varianti scritte alle 19:42:39 col commit
  `f4caa14` in testa e il codice non ancora committato: il codice committato rifà i numeri a 1e-16); 224 `duecentoventiquattresima.py` e risultati
  `62006d0` (06:08:20). Ordine regole → risultati rispettato per tutte e due (`git log --format='%h %ci %s' -- <regole> <risultati>`; copia
  locale troncata, ma i commit sono dopo il 30 ottobre e ci sono tutti). Repository durante l'audit: da `4f5539c` a `4f8d1cc` (commit della
  sessione principale sulla 223; nessun file della 207, della 224, di `vault.py`, `asticella.py` o dei motori cambiato).
* **Configurazione**: commissioni 0,05% a mercato e 0,02% a limite, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre (`motore.py:23`,
  `motore5.py:47-49`, `seconda.costi_moneta`); capitale non dichiarato (serie per unità di capitale, composta).
* **Periodo**: 208 lunedì dal 4 gennaio 2021 al 23 dicembre 2024 (settimana finita il 29 dicembre), come scritto (`DUECENTOSETTESIMA.md:24`,
  `DUECENTOVENTIQUATTRESIMA.md:24-25`). Scala di tempo: settimana da lunedì a lunedì con candele giornaliere; candele a 1 ora solo per
  l'esecuzione degli ordini limite del lunedì alle 00:00-01:00.

## Checklist A–F

### A. Dati

* **Buchi, doppioni, ordine, orari, valori anomali — OK.** Parte `dati` e `anomali`: 2.710 settimane-moneta e 18.970 giorni-moneta tenuti, nessun
  giorno tenuto senza candela, nessun volume zero, nessuna moneta ferma; pannello come matrice per giorno dall'epoca (niente doppioni né disordine
  per costruzione), candele orarie del lunedì senza doppioni e in ordine; orari in UTC (giorni e ore dall'epoca). Giorni tenuti oltre +60% o sotto
  −40%: 8, tutti fatti veri (BNB 19 feb 2021, XLM 13 lug 2023, crollo di REEF 15-16 ott 2024); una sola candela con il minimo a un terzo
  dell'apertura (REEF 15 ott 2024, vera). 13 monete tenute escono dal listino prima del 2025: nessuna era tenuta nell'ultima settimana di vita
  (la più vicina MATIC, 10 giorni).
* **Buchi del 2022 — OK con nota (Basso).** Parte `buchi`: mancano 26-28 febbraio (48 monete) e 1-2 aprile 2022 (49); la regola «90 chiusure tutte
  presenti» (`duecentosettesima.py:44-45`) toglie 33-38 monete per 16 lunedì (marzo-giugno 2022), di cui 2 con l'interruttore acceso (4 e 11
  aprile); con «almeno 85 su 90» cambiano 2 settimane e la miscela va da 1,992 a 1,993.
* **Funding — OK.** Giorni tenuti con funding stimato: 0; mancante: 0; esattamente zero (giorno senza regolamento): 43. Il funding del pannello è
  uguale alla somma dei regolamenti veri del simbolo (`seconda.funding_giorni(simbolo, api=False)`, che attribuisce il regolamento delle 00:00 al
  giorno prima, `seconda.py:91-96`) per BTC, SOL, FTM, VET e XRP: differenza massima 0,0.
* **Periodi uguali a quelli dichiarati — OK.** 208 settimane, prima 4 gen 2021, ultima 23 dic 2024 (`duecentosettesima.py:116-118`; la 224 a
  `duecentoventiquattresima.py:23-26`); nessun giorno oltre il 31 dicembre 2024 (`vault.controlla_serie`). Per la miscela, «57 G1» tagliata al 23
  dicembre 2024 (riga 106 della 224 taglia solo le prove dalla 184; G1 si usa con `serie_del(base_full, LUNEDI)`, solo settimane di sviluppo).

### B. Sguardo nel futuro e tempi

* **Segnale alla chiusura, esecuzione dopo — OK con nota (Medio, voce 14).** Interruttore e momento usano la chiusura della domenica
  (`duecentosettesima.py:41,47,49-50`); il rendimento va dall'apertura del lunedì all'apertura del lunedì dopo (`seconda.rendimenti`,
  `seconda.py:446-453`; `terza.py:135-138`): stesso istante della decisione. L'ordine limite all'apertura delle 00:00 è eseguito se il prezzo va
  oltre nell'ora, altrimenti a mercato all'apertura delle 01:00 con il movimento contro (`cinquantaseiesima.py:28-33,36-54`). Parte `tempi`:
  entrata un giorno dopo (a mercato) miscela 1,976, discesa −18,5%: **non passa più il criterio 4**; pesi di una settimana prima 1,651 (207 A da
  sola Sharpe 0,07).
* **Indicatori senza dati futuri — OK.** Volatilità dei 30 giorni prima del lunedì (`ottava.py:26-41`), universo con il volume dei 30 giorni
  prima, la chiusura della domenica e l'apertura del lunedì (`terza.py:99-117`), ranghi per settimana. **Prova del taglio** (parte `taglio`):
  12 lunedì (10 a caso con l'interruttore acceso, il primo e l'ultimo) col pannello fermo all'apertura del lunedì e 7 giorni vuoti dopo: pesi
  identici (differenza 0,0) e interruttore uguale in 12 su 12.
* **Più scale di tempo — OK.** Le candele a 1 ora servono solo per sapere se l'ordine del lunedì si esegue in quell'ora; nessun segnale orario.
* **Stop e obiettivo nella stessa candela — non si applica** (nessuno stop né obiettivo).
* **Solo candele chiuse — OK** nella prova; per il bot vedi «Segnalazioni».

### C. Esecuzione e costi

* **Commissioni — OK.** 0,05% a mercato più lo scarto (0,01%/0,02%), 0,02% a limite (`motore.py:23`, `motore5.py:47-49`,
  `seconda.py:481-483`), come le regole e la decisione del 7 novembre (commissioni «da verificare» sui listini di Binance, come negli audit
  precedenti). Spese 1,3 punti l'anno, costo medio per unità di giro 0,056%.
* **Ordine limite — OK con nota (Basso, voce 26).** Eseguito se il prezzo va **oltre** l'apertura (`l < o`), non se la tocca: 3.574 su 3.664
  variazioni (97,5%), 32 senza candele orarie (a mercato; 17 monete dell'universo senza file orari, voce 57). Più severo: oltre 0,05% (93,7% a
  limite) miscela 1,978, margine +0,024; oltre 0,10% (90,3%) 1,967, +0,013: passa ancora. A mercato 1,988.
* **Funding — OK.** `terza.conto` sottrae peso × funding della settimana (`terza.py:303-307`): il lungo paga il funding positivo (circa 12 punti
  l'anno). Nota (Basso): il funding è sul peso del lunedì, non sul peso che deriva col prezzo nella settimana.
* **Leva, margine, liquidazione — OK.** Esposizione 100% senza leva (somma dei pesi al massimo 1,0000), solo acquisto: la perdita non può arrivare
  a −100% nel giorno. Giorno peggiore della parte 207 A −18,0% (9 nov 2022); limite prudente con tutti i minimi del giorno insieme −34,2% (7 set
  2021). Nella miscela su un conto: G1 al 200% e 207 A al 100% fanno al massimo 1,8 volte il capitale.
* **Passi, minimi — PROBLEMA (Medio, voce 45).** La prova non dichiara il capitale. Parte `minimi` con i filtri veri
  (`bot/portafoglio/filtri_conto_vero.json`; 57 monete tenute non sono più nel file, contate a 5 USDT): con 1.000 USDT di conto (parte 207 A di
  200 USDT) il 56% degli ordini che non chiudono e il 20% delle posizioni sono sotto il minimo; con 3.000 USDT (parte di 600) 39% e 1,6%; con
  10.000 (parte di 2.000) 17% e 0%.
* **Dimensionamento e limiti fissi — OK con nota.** Serie composta per unità di capitale; tetto 25% a moneta (5% del conto misto). Perdita
  giornaliera del 5% (`hard_limits.py:21`) sul conto misto (G1 giornaliera e 207 A con i pesi della settimana): 2 giorni sotto −5% (G1 sola 4,
  207 A sola 92), peggiore −5,9% (30 gen 2021).

### D. Misure

* **Annualizzazione — OK**: 52 settimane (`duecentosettesima.py:92`, `terza.py:340-342`, `asticella.py:162-164`).
* **Numeri principali** (parte `misure`, sviluppo, 208 settimane):

| | composto | l'anno | Sharpe | Sortino | discesa | durata della discesa | 2021 / 2022 / 2023 / 2024 |
|---|---|---|---|---|---|---|---|
| G1 sola | +636% | +64,7% | 1,84 | 3,64 | −28,8% | 47 settimane | +178% / +33% / +5% / +90% |
| G1 + 20% Bitcoin (riferimento) | +535% | +58,7% | 1,95 | 3,95 | −16,8% | 36 | +143% / +5% / +27% / +96% |
| **80% G1 + 20% 207 A** | **+560%** | **+60,3%** | **1,99** | 4,39 | **−15,4%** | 51 | +217% / +16% / +11% / +62% |
| 207 A da sola | +78% | +15,5% | 0,54 | 0,85 | −73,0% | mai recuperata entro il 2024 | +290% / −40% / +16% / −35% |

  Sharpe per anno della miscela contro il riferimento: 2021 3,57 contro 2,87; 2022 0,87 contro 0,33; 2023 0,71 contro 1,37; 2024 2,02 contro 2,73
  (meglio in 2 anni su 4). 207 A: 118 settimane in mercato su 208 (57%), circa 23 monete, rendimento medio per settimana in mercato +1,19% contro
  spese 0,04% e funding 0,42%.
* **Concentrazione — PROBLEMA (Alto 2).** 207 A: le 5 settimane migliori fanno il 105% del guadagno e i 3 mesi migliori il 127%. Miscela: 31% e 44%
  (G1 sola 30% e 41%). Senza le 3 settimane migliori di 207 A (1 e 8 febbraio 2021, 4 marzo 2024) la miscela fa 1,854, il riferimento 1,890, G1 1,855.
* **Clima di mercato** (Bitcoin nella settimana sopra +5%, sotto −5%, in mezzo, definizione della 207): miscela +1,96% / +0,50% / +0,69% a
  settimana; G1 +0,67% / +2,37% / +0,76%; riferimento +2,76% / −0,32% / +0,58%; 207 A +7,11% / −6,97% / +0,42%. Con l'interruttore acceso 207 A
  +1,19% a settimana, spento −0,01%.

### E. Eccesso di adattamento e conto delle prove

* **Varianti — OK.** 207: 2 varianti (A, B) nel registro (`research/trials/duecentosettesima.csv`, 2 righe), conto delle prove 340
  (`python3 -m research.src.registro --riepilogo`). 224: 200 candidate valutate accanto a G1 (268 confrontabili, 68 tolte per correlazione sopra
  0,5; nessuna valutata sotto 155 settimane; tutte le 291 serie con l'indice sul lunedì, controllato), 202 accanto a F5; «nessuna variante nuova al
  conto», con il criterio 5 e la conferma al posto dello sconto (`DUECENTOVENTIQUATTRESIMA.md:62`).
* **Correzione per il numero di prove — PROBLEMA (Alto 3).** Parte `esame` (mazzo tagliato al 2024, famiglie 221): miscela 80/20 probabilità 0,50,
  t robusto 2,95 (regola di prima 0,15, t 3,98) → non promettente; G1 + 20% Bitcoin 0,48; G1 sola sullo sviluppo 0,40. 207 A da sola 0,00, t 0,98
  (`risultati_duecentosettesima/esame.json`). La miscela sta nella famiglia di G1 (84 serie).
* **Il conto delle candidate — PROBLEMA (Alto 2).** Fra 200 candidate passano 2; 207 A batte il riferimento di +0,038, la deviazione di quel margine
  nel ricampionamento a blocchi è 0,22-0,25 (parte `bootstrap`). Il criterio 5 (settimane mescolate) dà p 0,021 con 10.000 giri e passa con tutti
  i 50 semi provati (parte `scelta`), ma prova solo che 207 A è legata negativamente a G1 (correlazione −0,14): lo passa anche Bitcoin con
  l'interruttore (−0,15) e lo passano 38 su 200 scelte a caso.
* **Sensibilità ±10% e ±20% — PROBLEMA (Alto 2).** Parte `sensi` (margine sul riferimento; passa = tutti e cinque i criteri):

| parametro | −20% | −10% | scritto | +10% | +20% |
|---|---|---|---|---|---|
| momento (28 giorni) | +0,031 sì | +0,035 sì | +0,038 sì | +0,030 sì | +0,023 sì |
| **media di Bitcoin (100)** | **+0,007 no** (4) | **−0,025 no** (1, 4) | +0,038 sì | **+0,020 no** (4, 5) | **+0,020 no** (4, 5) |
| storia valida (90) | uguale | uguale | | uguale | uguale |
| tetto (25%) | uguale | uguale | | −0,001 | −0,001 |
| entrata nel quinto (20%) | +0,003 sì | +0,050 sì | | +0,023 sì | +0,002 sì |
| uscita (40%) | +0,056 sì | +0,041 sì | | +0,034 sì | +0,040 sì |
| quota della compagna (20%) | +0,036 sì | +0,037 sì | | +0,035 sì | +0,032 sì |

  Con la media a 110 e a 120 l'interruttore è identico (cambiano 4 settimane su 208 rispetto a 100); a 80 cambiano 12, a 90 8.
* **Parametri e operazioni — OK.** Sei parametri fissati prima e non cercati (`DUECENTOSETTESIMA.md:38`), 118 settimane in mercato, 3.664
  variazioni. Nessuna validazione a finestre prevista dalle regole.

### F. Riproducibilità e parità

* **Riproducibilità — OK.** Parte `rifai`: 207 A dal codice della 207 sul pannello di sviluppo, differenza massima 1,0e-16 (netto) e 9,9e-17
  (netto a mercato), ordini [3664, 3574, 32] uguali; parte `scelta`: miscela uguale al file della 224 (9,7e-17), criteri identici (1,9916,
  −15,39%, riferimento 1,9540 e −16,76%, guadagno 0,156, 95° percentile 0,122).
* **Parità con il bot — NON VERIFICABILE.** 207 A non è nel bot né nel paper; nessun secondo calcolo da confrontare (per G1 resta
  `revisione_g1n/parita_bot.py`). Serve prima del paper.
* **Il codice sul periodo chiuso** (parte `vault`): `vault.pannello_aperto(207)` rifiuta (nessuna apertura scritta, `research/vault/aperture.json`).
  Il `main` della 207 non può girare senza cambiamenti: legge `vault.pannello_sviluppo()` (riga 102) e `vault.ore_sviluppo` (111), si ferma su
  `assert ... <= vault.GIORNO_FINE` (118) e su `controlla_serie` (162), taglia F5, 184 A e G1 al 2024 e pretende le settimane di F5 (178-186),
  scrive in `risultati_duecentosettesima/` e nel registro (163-164, 266-268). Le funzioni `segnali_mf`, `pesi_lungo` e
  `centosettantaquattresima.conta` non usano il periodo di sviluppo e prendono il pannello e le candele da fuori: la catena ricostruita dà gli
  stessi pesi del `main` (differenza 0,0). Quindi un programma nuovo, come chiede la regola 2 della 224, può usare il codice della 207 senza
  cambiarlo.

## Problemi

**Alto 1 — Il vantaggio della miscela viene dall'interruttore su Bitcoin e dal comprare il mercato, non dalle monete forti.**
Evidenza (parte `banale`, `caso_scelta`; sviluppo, criteri della 224 rifatti con lo stesso codice):

| 20% accanto a G1 | Sharpe miscela | discesa | margine sul riferimento | criteri 1-5 |
|---|---|---|---|---|
| 207 A (a limite / a mercato) | 1,992 / 1,988 | −15,4% | +0,038 / +0,034 | tutti |
| Bitcoin sempre (il riferimento senza costo di ribilancio) | 1,955 | −16,8% | +0,001 | manca il 5 |
| **Bitcoin con lo stesso interruttore** (quota 205 B) | **1,961** | −16,8% | +0,007 | **tutti** (il 4 sul filo) |
| tutte le ammesse, inverso della volatilità, con l'interruttore | 1,969 | −15,5% | +0,015 | manca il 5 (composto +588%, più di 207 A) |
| tutte le ammesse sempre | 1,859 | −16,7% | −0,095 | no |
| 207 A senza l'interruttore | 1,845 | −17,8% | −0,109 | no |
| momento rovesciato (il 20% più debole) con l'interruttore | 1,895 | −16,3% | −0,059 | no |
| 200 scelte a caso, stessa banda e stesso interruttore | mediana 1,947 (5°-95°: 1,853-2,028) | | 35% batte il riferimento | **8% passa tutti e cinque** |

207 A è al 78° percentile delle scelte a caso. Il criterio 4 della 224 confronta con Bitcoin **sempre** comprato, il 5 mescola le settimane: nessuno
dei due separa l'interruttore (che è la stessa idea della 205 B) dal momento. Come riprodurre: `python3 -I audits/repro/prova207a_2026-12-15.py
banale` e `caso_scelta`. Correzione suggerita alla sessione principale: nessun ritocco della strategia; nel programma del periodo chiuso
riportare **accanto** (scritto prima dell'apertura, non decide) G1 + 20% Bitcoin con lo stesso interruttore e G1 + 20% tutte le ammesse con
l'interruttore sulle stesse settimane; dire al proprietario che un «sì» di 207 A vale qualcosa solo se batte anche quelle.

**Alto 2 — La scelta è al livello del rumore e su un picco della media di Bitcoin.**
Evidenza: margine +0,038 sul riferimento, ricampionamento a blocchi di 4, 8 e 13 settimane: sotto zero nel 45%, 46% e 46% dei casi (contro
Bitcoin con l'interruttore: 44-45%; guadagno su G1 sotto +0,10 nel 43%); con la media di Bitcoin a 80, 90, 110, 120 la scelta non passa (tabella
in E); entrata un giorno dopo non passa (criterio 4, discesa −18,5%); senza le 3 settimane migliori di 207 A la miscela è sotto il riferimento; su
200 candidate 5 battono il riferimento (margini da +0,026 a +0,038: 219 B +0,038, 207 A +0,038, 149 BNB B +0,037, 123 RRB +0,037, 207 B +0,026) e 2
passano tutto: è la cima di una coda di 200, non un caso isolato. Come riprodurre: parti
`bootstrap`, `sensi`, `tempi`, `scelta`. Correzione suggerita: nessuna sulla strategia (la media 100 era scritta prima e non si cambia); scriverlo
accanto alla scelta nel registro e al proprietario; il solo esame vero è il periodo chiuso (o in avanti).

**Alto 3 — L'esame in vigore non è passato e la regola 4 del periodo chiuso non è soddisfatta.**
Evidenza: miscela 0,50 (t robusto 2,95 sotto 3), 207 A da sola 0,00 (t 0,98; 2022 −40%, 2024 −35%); `research/VAULT.md:21-24` apre solo dopo
esame e revisione; `DUECENTOVENTIQUATTRESIMA.md:62` mette la conferma al posto dello sconto, ma non cambia la regola del periodo chiuso. L'apertura
vale una volta sola per la prova (`VAULT.md:27-29`): dopo, 207 A e B (anche accanto a F5) si giudicano solo in avanti. Come riprodurre: parte `esame`.
Correzione suggerita: se il proprietario la vuole lo stesso (come per 205 e 223), scrivere nel motivo di `segna_apertura(207, ...)` l'eccezione
alla regola 4 con i due numeri (0,50 e 0,00).

**Alto 4 — Il criterio della conferma non è passato nemmeno sul periodo di sviluppo.**
Evidenza: regola 4 della sezione del periodo chiuso (`DUECENTOVENTIQUATTRESIMA.md:75-77`): composto della miscela almeno pari a G1 da sola,
discesa non più profonda, Sharpe sopra G1 + 20% Bitcoin. Sullo sviluppo: composto +560% contro +636% (no), discesa −15,4% contro −28,8% (sì),
Sharpe 1,99 contro 1,95 (sì). La scelta (criteri 1-5) non chiedeva il composto. Quindi la conferma chiede più della scelta: un «no» è probabile
anche se 207 A si comportasse come nello sviluppo, e non dice se il momento funziona; un «sì» peserebbe soprattutto le altcoin con l'interruttore
nel 2025-2026. Correzione suggerita: nessun cambio del criterio (scritto prima); dirlo al proprietario prima di spendere l'apertura e riportare,
accanto, le tre condizioni separate e i numeri dello sviluppo.

**Alto 5 — Il programma del periodo chiuso: data di fine, zeri e buchi da fissare prima.**
Evidenza: (a) «57 G1» finisce il 28 settembre 2026 (parte `vault`: ultima settimana 2026-09-28, 91 settimane dal 2025), la regola 3
(`DUECENTOVENTIQUATTRESIMA.md:73-74`) chiede fino al 29 novembre 2026; con `serie_del` della 224 (`duecentoventiquattresima.py:53-54`,
`reindex().fillna(0.0)`) G1 varrebbe zero in ottobre e novembre 2026 e la miscela si confronterebbe con zeri; (b) il `main` della 207 non può
girare (righe in F): serve il programma nuovo con le funzioni, `pannello_aperto(207)` e `ore_aperte(207, s)`, solo file `vault_`; (c) la regola
«90 chiusure tutte presenti» toglie una moneta per 90 giorni per un solo giorno mancante: un buco comune nel periodo chiuso (per esempio il 28
ottobre 2026, voce 1, se il pannello non lo riempie) lascerebbe 207 A in contanti fino a 90 giorni; nello sviluppo i buchi del 2022 l'hanno fatto a
33-38 monete per 16 lunedì. Come riprodurre: parti `vault`, `buchi`. Correzione suggerita: scrivere prima dell'apertura la fine (28 settembre
2026, l'ultima settimana comune, come la conferma della 224 per le altre candidate, oppure G1 rifatta fino a novembre con il suo codice), fare
fermare il programma se una settimana della base manca invece di metterla a zero, contare e scrivere accanto le settimane con l'interruttore
acceso e meno di 20 monete ammesse o con esclusioni per buchi; prova a secco sul pannello di sviluppo che rifaccia le 208 settimane identiche;
poi revisione del programma prima di `segna_apertura`.

**Medio 1 — Minimi degli ordini con un conto piccolo** (voce 45): con 1.000 USDT di conto la parte di 200 USDT ha il 56% degli ordini e il 20%
delle posizioni sotto i minimi veri. Parte `minimi`. Prima del demo o del conto vero: prova a capitale dichiarato.

**Medio 2 — Il periodo chiuso non è «al buio» per la parte di mercato.** La 205 (Bitcoin con lo stesso interruttore accanto a F5) è stata aperta il
12 dicembre (`research/vault/aperture.json`) e la rassegna delle compagne lo usa per motivare il criterio 4 della 224
(`compagne_f5/RASSEGNA.md:11`, «la 205 nel periodo chiuso 2025-2026 ha fatto peggio di F5», commit `a43dad3` alle 05:59, quattro minuti prima delle
regole della 224): un risultato del periodo chiuso usato per scrivere le regole di un'altra prova (`VAULT.md:27-29`). Ha reso le regole più
severe, non più facili; i risultati della 224 (06:08) mostravano anche G1 e G1 + 20% Bitcoin nel 2025-2026 prima della sezione del periodo
chiuso (06:42), che però ripete il criterio scritto alle 06:03. Correzione: dirlo nel motivo dell'apertura.

**Medio 3 — Due criteri scritti prima per la stessa apertura.** `DUECENTOSETTESIMA.md:25`: «rendimento netto positivo e Sharpe almeno la metà
di quello dello sviluppo» (non dice se di 207 A sola, 0,54, o della miscela con F5, 2,24); `DUECENTOVENTIQUATTRESIMA.md:75-77`: il confronto
con G1. Va scritto prima quale decide; riportare tutti e due.

**Medio 4 — Entrata nell'istante della decisione** (voce 14): un giorno dopo la scelta non passa (sopra).

**Basso 1 — «57 G1» è la settimana come somma dei giorni** (`prima.py:46`, voce 63), le regole della 224 dicono «rendimenti composti»
(`DUECENTOVENTIQUATTRESIMA.md:15-16`): con la settimana composta dai giorni base 1,826, miscela 1,986, riferimento 1,947, passa uguale (parte
`g1composta`). Nel programma del periodo chiuso usare la stessa G1 della scelta e scriverlo.
**Basso 2 — Costo del ribilancio solo sul riferimento** (`duecentoventiquattresima.py:61-68` contro la riga 153): con lo stesso costo a tutte e due
margine +0,036 invece di +0,038 (parte `ribilancio`).
**Basso 3 — Guardia fragile in `segnali_mf`** (`duecentosettesima.py:42`): controlla solo la media di Bitcoin; con la storia più lunga della media la
fetta è vuota e il calcolo si ferma (nessun effetto con i parametri scritti, 100 e 90; il programma non deve cambiarli).
**Basso 4 — Funding sul peso del lunedì** e non sul peso che deriva nella settimana (`terza.py:304`).
**Basso 5 — Il «fatto misurato oggi» della 207** (`DUECENTOSETTESIMA.md:9`, F5 +0,51% nei rialzi e +2,75% nei ribassi) non torna sullo sviluppo
(+0,98% e +3,02% dal 2021, +0,61% e +2,89% dal 2020): probabilmente è sulla serie intera, con il 2025-2026 (non verificato, per non leggere quel
periodo). È solo il perché dell'idea.
**Basso 6 — G1 al 300% nel bot** (dal 7 dicembre) e al 200% nella serie: con la parte di G1 per 1,5 (approssimazione lineare, parte `g1_300`) la
miscela fa 2,00 contro 1,97 con Bitcoin sempre e 1,95 con Bitcoin con l'interruttore; la discesa di G1 da sola al 300% sarebbe −40,4%.

## Problemi tornati da audit precedenti

* **Voce 61** (miscela «promettente» per l'esposizione al mercato, 204 e 205): torna, Alto 1; qui anche con lo stesso interruttore della 205 B.
* **Voce 62** (condizione della prova senza l'esame in vigore): torna, Alto 3 (0,50).
* **Voce 70** (codice della prova che non gira sul periodo chiuso; fine del periodo decisa da altro che le date, 223): torna, Alto 5 (qui le
  funzioni girano; la fine la decide la serie di G1 che finisce prima).
* **Voce 51** (esito che cambia nell'intorno): torna sulla media di Bitcoin (Alto 2).
* **Voce 45** (parte piccola di una miscela sotto i minimi): torna, Medio 1.
* **Voce 63** (settimana come somma dei giorni): torna in «57 G1», Basso 1.
* **Voce 14** (entrata all'istante della decisione): torna, Medio 4. **Voce 26** (limite al tocco): torna, Basso (effetto piccolo qui).
* **Voce 1** (buchi del 2022): torna con un effetto nuovo (esclusione per 90 giorni), Basso; e come rischio nel periodo chiuso (Alto 5).
* **Voce 71** (condizioni viste in una misura poco prima delle regole): la rassegna delle compagne (05:59) guarda le miscele 80/20 con F5 quattro
  minuti prima delle regole della 224 (06:03); per G1 nessuna rassegna prima. Medio 2.
* Risolti rispetto alla 205: l'interruttore usa la chiusura della domenica (taglio pulito); dati e funding puliti.

## Segnalazioni per live-path-reviewer

* 207 A non esiste nel bot: prima del paper serve il codice e un controllo di parità con `segnali_mf`/`pesi_lungo` (ranghi, banda che riparte
  da zero con l'interruttore spento, tetto 25% tagliato con il resto in contanti, 90 chiusure tutte presenti).
* L'interruttore deve usare la candela giornaliera **chiusa** della domenica di Bitcoin (dopo le 00:00 UTC del lunedì), non il prezzo del momento.
* Su un conto con G1: la stessa moneta comprata da 207 A e venduta da G1 si compensa nel modo a posizione unica; la ricerca somma le due serie
  senza compensare spese e funding. Va deciso come il bot divide il capitale e ribilancia ogni lunedì (la 224 non ne conta il costo).
* Ordini sotto il minimo (56% a 1.000 USDT di conto) e chiusure «solo riduzione» (voce 44) da gestire.

## Decisioni per Alessio

1. Aprire il periodo chiuso della 207 per la miscela con G1, sapendo che: l'esame è 0,50 (sotto 0,80, regola 4 del periodo chiuso non soddisfatta);
   lo stesso esito sullo sviluppo lo dà il 20% di Bitcoin con lo stesso interruttore; la conferma chiede un composto almeno pari a G1 che la
   miscela non aveva nemmeno sullo sviluppo; l'apertura è una sola per tutta la 207.
2. Se sì: mettere accanto, senza che decida, G1 + 20% Bitcoin con lo stesso interruttore e G1 + 20% di tutte le ammesse con l'interruttore.
3. La fine del periodo chiuso per la miscela: 28 settembre 2026 (ultima settimana di G1) o G1 rifatta fino al 29 novembre 2026.
4. Il capitale: a 1.000 USDT la parte di 200 USDT ha più di metà degli ordini sotto i minimi.
5. (Già aperte) soglie dell'esame, valori di commissioni e scarto: restano quelli del 7 novembre; la regola delle compagne del 15 dicembre non
   dice niente sull'esame.

## Domande aperte

1. Nel programma del periodo chiuso, la fine è il 28 settembre 2026 (ultima settimana della serie «57 G1», 91 settimane) o il 29 novembre 2026
   come scritto nella regola 3 (e allora con quale G1 per ottobre e novembre)?
2. Quale criterio decide l'apertura della 207: quello della 207 (`DUECENTOSETTESIMA.md:25`, «rendimento netto positivo e Sharpe almeno la metà
   dello sviluppo», su 207 A sola o sulla miscela con F5?) o quello della 224 (`DUECENTOVENTIQUATTRESIMA.md:75-77`, contro G1)? Si riportano tutti
   e due?
3. Un giorno mancante per molte monete nel periodo chiuso conta come nello sviluppo (moneta fuori per 90 giorni, regola 3 «buchi come nello
   sviluppo») anche se svuota la lista? Con quale quota scritta accanto?
4. La G1 del programma è la stessa della scelta («57 G1», settimana come somma dei giorni) o quella composta che dicono le regole della 224?
5. La regola delle compagne del proprietario (15 dicembre) sostituisce l'esame per le compagne, o vale ancora la regola 4 del periodo chiuso
   (esame e revisione)? Per la 205 e la 223 l'apertura è stata un'eccezione scritta del proprietario.

---

## Aggiunta (15 dicembre 2026): revisione del programma del periodo chiuso, prima dell'apertura

**Oggetto**: risposte nelle regole `DUECENTOVENTIQUATTRESIMA.md` («Risposte alla revisione di 207 A accanto a G1», commit `0bf984c`, 07:11:14),
programma `research/programma7/duecentoventiquattresima_chiuso.py` (`b4be2c5`, 07:15:02), prova a secco
`risultati_duecentoventiquattresima/vault_secco.json` (`94106cf`). Non eseguito sul periodo chiuso. Riproduzione:
`python3 -I audits/repro/prova224_chiuso_2026-12-15.py secco|chiuso|buchi` (cartelle dei risultati dirottate nella cartella temporanea,
registro spento; esiti `audits/repro/prova224_chiuso_2026-12-15_esito_*.json`).

**Verdetto: APPROVA.** Nessun Bloccante né Alto. Tre Medi da correggere prima di eseguire: sono solo quote e informazioni accanto, non
cambiano il criterio che decide.

Verificato:
* **Si ferma senza apertura**: `main("chiuso")` si ferma con `PeriodoChiuso` alla riga 129, prima di leggere dati o scrivere file (parte
  `chiuso`: nella cartella dirottata resta solo la copia d'ingresso).
* **Prova a secco rifatta da me**: stessi numeri del file committato (207 A 1,0e-16, a mercato 9,9e-17, miscela contro il file della 224
  1,1e-16), stessa impronta del pannello di sviluppo `43704f62480f0686`, stesso criterio. Sullo sviluppo il criterio dà composto no, discesa sì,
  Sharpe sì, quindi superato = no, come detto nell'Alto 4.
* **Risposte alle domande** applicate nel codice:
  * fine alla settimana del 28 settembre 2026, 91 settimane decise dalle date (righe 41-45, 141-147);
  * G1 non si riempie con zeri: il programma si ferma se manca una settimana (146-147);
  * «57 G1» come nella scelta (58-62);
  * 207 A con le funzioni della 207 senza cambiarle (175-176, 182);
  * criterio della 224 come scritto (109-117; riferimento con lo 0,05% sul ribilancio come nella conferma della 224);
  * accanto, senza che decidano: Bitcoin con l'interruttore, tutte le ammesse con l'interruttore (stessa costruzione della mia parte
    `banale`, 1,9613 e 1,9693), la regola della 207, 207 A a mercato;
  * lo stesso conto sullo sviluppo nella stessa esecuzione (258-260);
  * file solo `vault_`, che `tests/test_vault.py:62` lascia fuori.

**Medio 1 — Le quote dei buchi non vedono i buchi di più giorni.** `quote_buchi` (righe 93-99) conta un giorno come buco comune solo se la
moneta ha la chiusura il giorno prima e il giorno dopo. Così i buchi del 26-28 febbraio e dell'1-2 aprile 2022 (35% delle monete, sopra la
soglia del 30%) danno 0 giorni (`vault_secco.json`: `giorni_con_buco_comune_30pc_numero` 0). Contando le monete con prezzi prima e dopo il buco
sono 5 giorni (parte `buchi`). La risposta 3 chiede anche quali lunedì e quali monete sono toccati: il programma dà solo i conti. Correzione:
contare il buco come fa la parte `buchi` e scrivere l'elenco dei lunedì e delle monete.

**Medio 2 — Manca la quota del funding stimato.** La regola 3 dice «buchi e funding stimato come nello sviluppo, con le quote scritte accanto».
Il programma non conta i giorni tenuti da 207 A con `funding_stimato` vero nelle settimane chiuse. Correzione: aggiungerla, insieme ai giorni
tenuti con funding zero e alle variazioni senza candele orarie nelle sole settimane chiuse. Oggi `ordini` somma tutto dal 2020: voce 57, nei
dati ricostruiti mancano candele orarie.

**Medio 3 — La miscela con F5 accanto (risposta 2) risulterà vuota.** `f5_serie(True)` legge `risultati_centottantaseiesima/settimane_riferimento.csv.gz`,
che finisce il 23 dicembre 2024 (ultimo indice 20080). Sul periodo chiuso `comuni` sarà vuoto e il programma scriverà solo «settimane_con_F5: 0».
Correzione: usare la F5 della prova 24 (`settimane_F5.csv.gz`, come la 224), oppure togliere la voce e dirlo.

**Basso 1 — Nessun controllo esplicito che il pannello aperto sia lo stesso della prova a secco.** Il programma scrive l'impronta del pannello
intero (non confrontabile con `43704f62480f0686`), e la differenza dello sviluppo (`ctrl`, riga 260) è solo scritta. Correzione: scrivere anche
l'impronta del pannello aperto tagliato al 31 dicembre 2024 e un campo «controllo superato» (`ctrl` sotto 1e-9 e impronta uguale), da leggere
prima del risultato.

**Basso 2 — Bitcoin paga l'apertura alla prima settimana e la chiusura all'ultima, 207 A no.** `quota` sulla sola finestra (righe 209, 217)
mette una spesa di apertura il 6 gennaio 2025 e una di chiusura alla fine, mentre il conto di 207 A è continuo: circa 0,02 punti, a sfavore del
riferimento. Si può lasciare, ma va scritto.

Per Alessio resta tutto quanto scritto sopra (Alti 1-4): la conferma la decide il criterio della 224, che lo sviluppo non passa.
