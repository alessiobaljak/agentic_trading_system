# Prova 174 — F5 con la leva più alta (esposizione lorda 300% e 400%), sul passato e in avanti sul paper

Regole scritte il 6 dicembre 2026 da strategy-improver, **prima di ogni calcolo**: nessun risultato di questa prova è stato guardato.
Richiesta del proprietario (6 dicembre 2026): «rifai un'analisi su F5 da oggi, in passato, [...] con le diverse variabili di cosa sarebbe
successo se avessimo usato il 40% del capitale, il 60% o l'80%, un po' come hai fatto con G1». Nel suo linguaggio «40/60/80% del capitale» è
la **garanzia (margine) bloccata da Binance con la leva 5**, cioè **esposizione lorda 200% (F5 com'è), 300% e 400%** (garanzia = esposizione / 5).
È la prova 158 (`NOVANTASEIESIMA.md`, codice `novantaseiesima.py`, regole corrette nella sua ultima sezione e `VERIFICA_NOVANTASEIESIMA.md`)
**rifatta su F5 invece che su G1**. La esegue strategy-researcher (prima in modalità verifica: le ambiguità si chiudono e si ricommittano
prima del calcolo), il giudizio lo dà backtest-auditor. Non spegne e non tocca niente: F5 nel paper del bot, il conto vero (spento), G1 sul
demo restano come sono; la variante vive solo nella ricerca. Il numero 174 segue la 173 (ultima riga del registro vista il 6 dicembre).

## Avviso onesto, da leggere per primo
Come nella 158: **oltre il 200% di esposizione si cambiano i limiti fissi** (somma dei pesi, 60% per moneta: `docs/conto_vero.md`, punto 4b;
nel bot `somma_pesi_massima 2.5` e `peso_massimo_moneta 0.6`, riga di avvio del demo in `ops/results/0808-5dic-log-paper-f5.md`). Lo decide
**solo il proprietario**, con una decisione scritta; la prova non lo autorizza, nemmeno se l'esame è superato. Un PASS vuol dire solo «sul
passato, con queste regole, la leva più alta ha reso di più senza liquidazioni e con pochi stop».
**Differenza grande rispetto a G1, da dire subito nel rapporto**: F5 **non ribilancia dentro la settimana** (quantità ferme da un lunedì
all'altro). I pesi derivano coi prezzi: la misura del 25 novembre (`misure_g1/f5_peso_massimo.md`) trova, già con m = 1, una somma dei pesi fino
a 397% in settimana (mediana dei massimi 210%) e il 99° percentile 268%. Con m = 2 l'esposizione vera in settimana può quindi essere molto
oltre il 400% scritto, e la garanzia usata oltre l'80%: per questo si misura anche la **garanzia usata ora per ora** (sotto). Sono stime
d'ordine di grandezza, non risultati.

## Il perché
Moltiplicare i pesi non cambia lo Sharpe: rendimento, volatilità, spese lorde e funding crescono insieme. La prova misura quello che la leva
cambia davvero: (1) rendimento composto e discesa; (2) spese e funding in valore, che crescono con i pesi mentre il capitale no; (3) **quante
volte scatta lo stop del conto vero** (chiude tutto, riparte solo col pulsante); (4) **il rischio di liquidazione dentro la settimana**, che i
dati settimanali non vedono; (5) la garanzia che serve davvero quando i pesi derivano. Numero di partenza: F5 sul passato ha +55,0% l'anno,
Sharpe 1,87, discesa massima −26,9% a fine settimana (`programma6/CONTROLLO_PARITA.md`, tabella; sono i numeri **a mercato**, il confronto con i
numeri di oggi è nel rapporto). Con ×1,5 e ×2 la discesa attesa è oltre il −35% dello stop: la domanda è quante volte e con che effetto.

## Parte 1 — il passato

### Il motore (fissato qui)
* Le **stesse scelte di F5**, nessuna rifatta: `research/programma6/controllo_parita.py` (righe 29-38) e `research/programma7/misure_g1/f5_peso_massimo.py`:
  `pan = sc.pannello()`; `ps = te.pannello_settimane(pan, log=lambda x: None, indicatori_si=False)`; `lun = ps["lunedi"] - pan["t0"]`;
  `sig = ot.sigma_30(pan, lun)`; `S7 = se.funding_7(pan, lun)` (arrotondato a 12 decimali, parità vere); `W5 = vq.pesi_banda(np.where(np.isfinite(sig), -S7, np.nan), ps["U"], sig)`
  (universo 100 monete, entrata nel 20%, uscita sotto il 40%, inverso della volatilità a 30 giorni; `VENTIQUATTRESIMA.md`). Una riga per lunedì di
  decisione; pesi come frazione del capitale di quel lunedì. `R = ps["R"]`, `F = ps["F"]`, `costo = sc.costi_moneta(ps["simboli"])`.
* Si usa **`m × W5` con m = 1 (riferimento), 1,5 (A, esposizione 300%, garanzia 60%), 2 (B, esposizione 400%, garanzia 80%)**.
* **Periodo = quello della 158**: dal lunedì 4 gennaio 2021 (`se.INIZIO`) fino ai lunedì con data < `prima.FINE` (5 ottobre 2026), quindi
  **300 settimane**, l'ultima dal 28 settembre al 4 ottobre 2026 compreso. Il 2021 e il 2026 sono parziali e contano tutti e due per «ogni
  anno positivo». Anni = 300 × 7 / 365,25 = 5,75.
* **Spese e funding ricalcolati sulla matrice nuova, nessuna scorciatoia** «per m»: `d = te.conto(m·W5, R, F, costo)` (spese a mercato 0,05%,
  scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre: commissioni e scarto confermati il 7 novembre, `CLAUDE.md`), poi la **versione principale a
  ordini limite** come fa il bot (371 su 371 eseguiti nel paper, `ops/results/0809-5dic-stato-paper-f5.md`): `cs.spese_a_limite(m·W5, R, ps["lunedi"], ps["simboli"], costo, ore_di=...)`
  (0,02% dove l'ora lo permette, poi a mercato; `cinquantaseiesima.py`), `spese = ...`, `netto = lordo − spese − funding`. Si scrivono **tutte e due**
  (a mercato e a limite); l'esame e lo stop usano **la versione a limite** (è quella del bot). Il numero delle variazioni senza candele a 1 ora e
  delle eseguite con il limite va nel rapporto per ogni m.

### Il controllo di parità (prima di ogni altra cosa, prima dello stop)
La serie giusta di F5 già registrata, **con le parità corrette e lo stesso funding a 7 giorni**, è quella usata da `prima.py` come «F5 settimanale (parità corrette)»:
* a mercato: `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz` (indice = lunedì in giorni dall'epoca; colonne `lordo, spese, funding, netto, giro, monete`, …);
* a limite: `research/programma6/risultati_controllo_parita/settimane_F9.csv.gz` (F5 con gli ordini limite, stesse colonne).
Con m = 1 si confrontano, per ogni lunedì da `se.INIZIO` al **21 settembre 2026 compreso** (le tre settimane dal 28 settembre hanno il funding stimato nei file
di ottobre: si scrivono ma non contano), le colonne `lordo`, `funding`, `giro`, `monete` (e, a mercato, `spese` e `netto`).
1. **Valido** se `lordo`, `funding`, `giro`, `monete` coincidono entro **1e-12** su tutti quei lunedì, come nella 158.
2. Le **spese a limite** dipendono dalle candele a 1 ora, che da ottobre sono cambiate: nella 158 le spese del riferimento differivano nei giorni con
   candele mancanti. Si scrive il numero di variazioni senza candele di oggi e la differenza delle spese a limite per anno; non è un errore se la
   differenza sta nelle settimane con candele mancanti nel riferimento; la differenza della spesa **a mercato** (non dipende dalle candele) deve essere sotto 1e-12.
3. **Se il punto 1 non regge**: le tabelle di ottobre sono anteriori alle correzioni del pannello del 27 novembre (contratti che non sono monete tolti, simboli
   rilanciati separati). Si elencano le settimane e le colonne che differiscono e **non ci si ferma subito**: si fa il secondo controllo, sulla stessa
   catena di oggi, `research/programma6/paper/paper.json`, chiave `passato` → `F5` (71 valori mensili, 100 investiti il 4 gennaio 2021, **a mercato**, calcolati dal
   pannello di oggi da `aggiorna.py`, righe 519-526). Si ricostruisce lo stesso indice dalla serie `netto` a mercato di m = 1 (`100·cumprod(1+netto)`, ultimo valore di ogni mese
   solare, `_crescita`): **valido se tutti i 71 valori coincidono entro 0,011** (l'arrotondamento a due decimali). Se non coincide neppure questo, **ci si ferma e lo si scrive**.
4. Si scrive anche il **suo esame accanto** (Sharpe, annuo, discesa, spese annue) di F5 a mercato e a limite con m = 1 e quello delle due tabelle di riferimento.
5. Controlli di coerenza (si scrivono, non sono soglie): `lordo(m) = m × lordo(1)` e `funding(m) = m × funding(1)` entro 1e-12; le variazioni eseguite con il
   limite non sono le stesse per ogni m a rigore (il peso cambia la deriva, l'ora no): si scrive il numero per m; le spese per m salgono più che in proporzione (come nella 158: 1,51× e 2,04× per G1).

### Il conto per ora dentro la settimana (liquidazione, discesa, garanzia)
Stessa costruzione della 158, con la finestra di **una settimana (168 ore)** invece che di un giorno; i pesi **non si ribilanciano** fino al lunedì dopo.
* Ogni lunedì L alle 00:00 UTC i pesi `m × W5[L]` sono frazioni del capitale di quel momento. Le spese del giro si pagano alle 00:00. Il funding della settimana (`d["funding"]`,
  quello di `te.conto`) si somma **alla chiusura della settimana**; se lo stop scatta all'ora h (0..167) si prende `funding × (h+1)/168` (pro rata, dichiarato: è piccolo).
* Per ogni moneta con peso non nullo le **candele a 1 ora** (`es.ore_di`, le stesse delle spese a limite): indice ora = `giorno·24 + ora`; rapporti al prezzo di **apertura dell'ora 0 del lunedì**:
  `C[h] = close[h]/open[0]`, `Hi[h] = high[h]/open[0]`, `Lo[h] = low[h]/open[0]`, h = 0..167 (buchi dentro la settimana: ffill della chiusura, high/low = chiusura).
  **Monete-settimana senza candele**: per quella moneta si usa solo la chiusura della settimana, `1 + R0` all'ora 167 (e 1 prima); si contano le monete-settimana e la quota del peso, per anno
  (il rischio dentro la settimana è lì **sottostimato**, lo si scrive).
* Valore del conto all'ora h (in capitale del lunedì): `Vc[h] = 1 + (C[h]−1)·w − sp`, con `w = m·W5[L]` e `sp` = spese del giro del lunedì (a limite). **Misura principale, il caso peggiore
  dell'ora**: `peg = Lo` per i comprati e `Hi` per i venduti, tutti insieme: `Vw[h] = 1 + (peg−1)·w − sp`, `Pw[h] = peg·|w|` (limite alto del rischio). **Descrittiva: le chiusure orarie** `Vc`.
* **Liquidazione** all'ora h se `Vw[h] ≤ 1% × Pw[h]` (margine unico, `CROSSED`; il 1% è una semplificazione dichiarata, Binance usa scaglioni da 0,4% a 5% e più); si ripete con **2,5%**
  come sensibilità (non cambia l'esame). Commissione di liquidazione non contata.
* **Controllo per singola moneta** (margine separato, leva 5, descrittivo, non dipende da m): venduta liquidata se `max(Hi)` della settimana ≥ 1,2/1,01; comprata se `min(Lo)` ≤ 0,8/0,99
  (rapporti al prezzo del lunedì: **qui conta la settimana intera**, non il giorno). Si scrive quante volte, quali monete, che quota del portafoglio.
* **Garanzia usata, descrittiva (la domanda del 40/60/80%)**: all'ora h `garanzia[h] = (C[h]·|w|) / 5 / Vc[h]`, cioè il valore vero delle posizioni (con la deriva) diviso 5 e diviso il valore del conto.
  Si scrivono: al lunedì (`Σ|w|/5` = 40%, 60%, 80%), il **massimo in settimana**, e **quante ore** sopra il 100% (garanzia non più coperta dal conto: sotto liquidazione o vicino a essa), con la prima data.
  Si scrive anche l'**esposizione vera massima** in settimana (`C·|w|/Vc`, somma) e il **peso massimo per moneta** vero (`C_j·|w_j|/Vc`), accanto a quelli del lunedì.
* **Peso per moneta e limite del 60%**: peso massimo di una moneta al lunedì (`m × max|W5|`; per F5 con m=1 è 43,7%, misura del 25 novembre), numero di lunedì sopra il 60% al lunedì e **in settimana**
  (peso vero in chiusura oraria); descrittivo: sopra il 60% la variante non rispetta i limiti attuali nemmeno oltre il 200%.

### Lo stop del conto vero (stessa regola della 158, `docs/conto_vero.md` punti 4b e 4k)
Stop a **−35% dal massimo**, pavimento al 65% del capitale della fase; si applica a tutte le varianti **e a F5 con m = 1**.
* **Quando**: alla prima ora in cui `cap × Vc[h]` (chiusura oraria) scende al più alto fra due livelli: il 65% del massimo corrente delle ore dall'inizio della fase e il 65% del capitale della fase. Capitale e massimo di fase partono dal valore **prima** delle spese di apertura (come nella 158).
* **Cosa succede**: si chiude tutto a quell'ora, ai prezzi di chiusura, con commissione a mercato (0,05% + scarto per moneta) sul valore chiuso, `chius = Σ |w|·C[h]·costo`; **la perdita oltre il livello si tiene** (nessun credito); se il conto è già sotto il pavimento si segna «pavimento superato» e di quanto. Rendimento della settimana: `(Vc[h]−1) − funding×(h+1)/168 − chius`.
* **Dopo lo stop**: fuori (zero rendimento, nessun interesse) fino alla mezzanotte del **primo lunedì con data ≥ giorno dello stop + 3** (`lun_ok(D+3)`, D = lunedì della settimana + `h//24`); lì riparte con i pesi di F5 di quel lunedì, **pagando le spese di apertura dal vuoto**
  (`cs.spese_a_limite` su `[0, m·W5[L]]`, come `spese_apertura` della 158), con capitale della fase = valore del conto e massimo azzerato. Le spese delle settimane **dopo** la ripartenza sono quelle della serie senza stop (approssimazione dichiarata: si scrive la differenza di spesa fra apertura e giro normale di quella settimana).
  Per F5 ogni stop vale quindi almeno una settimana fuori (decisione sul lunedì).
* **Sensibilità descrittive (non varianti)**: ripartenza al **primo lunedì dopo lo stop** (anche con meno di 3 giorni), al primo lunedì dopo 28 giorni, e mai (fuori per sempre).
* Si segnano: quante volte scatta (ogni pavimento superato conta come scatto), data e ora, durata fuori, valore del conto allo stop, rendimento perso nelle settimane fuori (della serie senza stop).
* **Composta**: l'equity con lo stop è composta (settimana per settimana); Sharpe e t si calcolano sulle **300 settimane** dell'equity composta (rendimento della settimana = equity al lunedì dopo / equity al lunedì − 1, fuori = 0); la settimana appartiene all'anno del suo lunedì. Se il numero sui rendimenti sommati diverge, lo si scrive accanto.

### Varianti (fissate, al massimo 2; nessun'altra dopo i risultati)
* **A**: esposizione lorda 300% (m = 1,5, garanzia 60%). **B**: esposizione lorda 400% (m = 2, garanzia 80%). Riferimento: **F5 con m = 1 (200%, garanzia 40%) con lo stop**. Conta **2 prove**.

### L'esame (quello in vigore dal 27 novembre, `asticella.esame`, `ASTICELLA.md` sezione 7)
**1. Esame approvato**, sulla serie settimanale con lo stop: netto positivo; **ogni anno positivo** (2021 e 2026 compresi, anni composti con lo stop); **t robusto da 3** (Newey e West, 4 ritardi); **probabilità che non sia fortuna almeno 0,80**
(settimane efficaci, V simmetrica). Chiamata: `ast.esame({"174 A": sett_A, "174 B": sett_B}, {"174 A": mis_A, "174 B": mis_B})`, con `mis = {**te.numeri_settimana(sett), "annuo": annuo_composto, "per_anno": per_anno_composto_con_stop}`;
F5 di confronto in una chiamata a parte, `{"174 F5": sett_F5}` (a parità di nome con una serie del mazzo, `esame` la sostituisce: i nomi «174 …» sono nuovi). Si scrivono accanto, non ufficiali, i numeri che `esame` già dà (regola fino al 27 novembre, controllo con 13 ritardi, famiglie senza incasso fisso).
**Nota scritta prima**: con la leva lo Sharpe quasi non cambia, quindi il numero è quasi quello di F5 (nella 158 G1: 0,74-0,76 contro 0,75); A e B sono nella **stessa famiglia** di F5 (correlazione ~1). Passare l'esame non dice che la leva aiuta; lo dicono i punti 2 e 3.
**2. Criterio per il conto vero** (se ne manca uno, «non adatta al conto vero» anche con l'esame superato): **nessuna liquidazione** con margine 1% e caso peggiore dell'ora, **sulla serie con lo stop** (la serie senza stop si scrive accanto, perché se Binance blocca l'indirizzo della macchina lo stop non protegge, `docs/conto_vero.md` 4i);
**stop al massimo N = 2 volte in 5,75 anni** (stesso N della 158, scritto prima e non cambiato); il peso massimo per moneta (peso × m) si scrive, oltre il 60% è una violazione dei limiti attuali da segnalare al proprietario.
**3. Il rendimento composto anno per anno con lo stop contro F5** (tabella 2021 parziale … 2026 parziale per F5, A, B, e senza stop accanto); poi composto sul periodo, annuo, discesa massima, spese e funding annui in punti del capitale, giorno peggiore e settimana peggiore. Giudizio descrittivo: la leva «rende di più» solo se il composto con lo stop supera quello di F5 con stop **e** i criteri del punto 2 sono tutti rispettati; nessun PASS su questo.

### Controlli descrittivi (non varianti)
Serie senza stop di F5, A e B (discesa, settimana peggiore); correlazione settimanale con F5 (attesa 1); le 10 settimane peggiori con la moneta responsabile; quota di settimane con perdita oltre il 10% del capitale; peso del lato venduto in settimana quando una venduta sale oltre il 30%;
F5 a mercato contro a limite per ogni m (differenza di composto).

## Parte 2 — in avanti, sul paper
**Che cosa è leggibile dal repository (e che cosa no).**
* **Paper della ricerca** (esiste dal 20 ottobre; F5 «informazione», settimane dal 26 ottobre 2026, `INIZIO_SETTIMANE` di `research/programma6/paper/aggiorna.py`): `research/programma6/paper/paper.json` chiave `candidate.F5.settimane` (rendimento netto di ogni settimana completa, composto: 5 settimane da 26 ottobre a 23 novembre, +17,17% con dati al 3 dicembre) e `settimana_in_corso.F5.netto_senza_costi`.
  **Sono solo i netti** (a mercato, `te.conto`): da soli non permettono di scalare (le spese non scalano esattamente). Perciò i componenti **settimana per settimana** (`lordo`, `funding`, `spese`) si **ricalcolano dallo stesso pannello** con lo stesso codice di `aggiorna.f2_e_c1`
  (`te.conto(W5, R, F, costo)` sulle righe con lunedì ≥ `INIZIO_SETTIMANE`), leggendo `sc.pannello()`. **Se il pannello salvato non contiene ancora la fine dell'ultima settimana completa del `paper.json`** (si controlla `pan["t0"] + pan["close"].shape[0] − 1` contro `dati_fino_al`), il pannello va aggiornato come fa `aggiorna.py` (scarica dati: lo fa la sessione principale); **se non si può, la Parte 2 si segna «non leggibile» e non si scrive nessun numero scalato** (niente dati inventati).
* **Paper del bot** (`bot/portafoglio/f5.py`, stato `data/paper_f5.json` sulla macchina e su Firebase `/paper_f5`): **la serie settimana per settimana non è leggibile dal repository** (Firebase non si legge). Nel repository ci sono solo le **istantanee** nelle risposte della macchina `ops/results/*stato*.md`, sezione «## Paper F5» (righe `equity`, `costi`, `funding pagato`, `ultimo ribilancio`; ultima: 5 dicembre 2026 19:55 UTC, equity 12.125,20 su 10.000, costi 15,03, funding pagato −660,91, cioè incassato).
  Si prende con `grep -n -A8 "^## Paper F5" ops/results/*stato*.md` (mai l'archivio `ops/results/archivio_*`), si fa la **tabella data, equity, costi, funding** e si usa **solo come confronto con m = 1**, non come base della scalatura.

**La formula esatta (quantità ferme da un lunedì all'altro, ribilancio solo il lunedì).** Per la settimana s con capitale del lunedì `C_s(m)` e pesi `x_s` (frazioni del capitale al lunedì), con `L_s = Σ x_{s,j} R_{s,j}` (rendimento di apertura a apertura del lunedì dopo), `F_s = Σ x_{s,j} F_{s,j}` (funding dal lunedì 08:00 al lunedì dopo 00:00, come `te.conto`):
* `lordo_s(m) = m · L_s` e `funding_s(m) = m · F_s` (**lineari in m, esatte**: il guadagno dentro la settimana è lineare nell'esposizione perché le quantità non cambiano);
* `spese_s(m) = Σ_j |m·x_{s,j} − d_{s,j}(m)| · c_j` con la deriva `d_{s,j}(m) = m·x_{s−1,j}(1+R_{s−1,j})/(1+netto_{s−1}(m))` (a mercato, `te.conto` su `m·W5`); a limite `cs.spese_a_limite(m·W5, ...)`. **Non si usa «spese(1) × m»**: la deriva e le candele cambiano con m;
* `netto_s(m) = m·(L_s − F_s) − spese_s(m)`; capitale `C_{s+1}(m) = C_s(m)·(1 + netto_s(m))`; la prima settimana (26 ottobre) include l'apertura dal vuoto (spese ∝ m, e a limite con le candele).
**Cosa si scrive**, per m = 1, 1,5, 2 (200/300/400%, garanzia 40/60/80%), sulle settimane complete del `paper.json`: ogni settimana (lordo, funding, spese, netto), composto totale da 26 ottobre, equity iniziale 10.000, discesa a fine settimana, settimana peggiore; **a mercato** (come il `paper.json`) **e a limite** (come il bot).
**Controllo di parità in avanti (m = 1, a mercato)**: le settimane ricalcolate devono riprodurre `candidate.F5.settimane` del `paper.json` **entro 5e-7 per settimana** (il file è arrotondato a 6 decimali). Se una settimana differisce: non è un errore a priori (il funding stimato può essere stato sostituito col vero dopo la scrittura del file), si **scrivono le settimane e la differenza** e si usano i numeri ricalcolati.
**Confronto descrittivo con il paper del bot** (non decide niente): composto del bot dall'istantanea più vicina al 26 ottobre fino all'ultima, contro il composto di m = 1 a limite della ricerca sullo stesso intervallo di date (le settimane intere, più la parte della settimana in corso fino all'ultimo giorno del pannello); la differenza si scrive, senza spiegarla se non c'è una causa letta nei file.
**Settimana in corso** (dal 30 novembre): separata, **non entra nei totali principali**. Lordo e funding fino all'ultimo giorno del pannello (come `aggiorna.py` righe 205-214: `close[ultimo]/open[lunedì] − 1` e funding sommato dal lunedì) scalati con `m`, più le spese del lunedì di quella settimana ricalcolate; accanto un totale «fino all'ultimo giorno».
**Stop e discesa in avanti**: se le candele a 1 ora arrivano alla fine delle settimane complete (si controlla l'ultima ora di `es.ore_di` per le monete in portafoglio), si applica **lo stesso conto per ora della Parte 1** a quelle settimane (discesa dentro la settimana nel caso peggiore e sulle chiusure, garanzia usata massima, stop scattato sì/no; capitale di partenza 1 al 26 ottobre); altrimenti si scrive «candele non arrivano alla fine» e si danno solo i numeri settimanali. Cinque settimane non dicono niente sullo Sharpe: **nessun giudizio statistico** in avanti, solo i numeri; il verdetto a 52 e 104 settimane non c'è mai (`paper/REGOLE.md`).

## Le uscite per il proprietario (in parole semplici)
File `research/programma7/risultati_centosettantaquattresima/PER_IL_PROPRIETARIO.md`, **al massimo 30 righe**, niente sigle, per **200% (garanzia 40%, F5 com'è), 300% (60%), 400% (80%)**, con lo stop del conto vero e, accanto, senza stop:
1. **Guadagno composto per ogni anno** (2021 parziale … 2026 parziale) e **sul periodo**, e **guadagno annuo**; spese e funding all'anno in punti del capitale.
2. **Discesa più grande**: a fine settimana, a fine giorno (la chiusura delle 23 di ogni giorno), dentro la giornata/settimana nel caso peggiore e sulle chiusure orarie.
3. **Ora peggiore**: la **perdita più grande in una sola ora** (chiusure e caso peggiore, data e ora UTC) **e** l'ora del punto più basso della discesa massima (data e ora UTC).
4. **Quante volte lo stop chiude tutto** (date, giorni fuori, soldi persi nei giorni fuori) e **quante volte il conto sarebbe stato liquidato** (margine 1% e 2,5%; per moneta).
5. **Garanzia che serve davvero** in settimana (massimo e ore sopra il 100%) e **peso massimo per moneta** contro il limite del 60%.
6. **In avanti, sul paper di ricerca dal 26 ottobre**: composto per 200/300/400% (a mercato e a limite), settimana peggiore, e accanto il risultato vero del paper del bot (istantanea più recente); se la Parte 2 è «non leggibile», lo si dice in una riga.
7. Una riga di giudizio descrittivo («rende di più di F5 con stop? rispetta i criteri del conto vero?») e l'avviso: oltre il 200% decide solo il proprietario.

## Cosa si consegna
Rapporto `research/programma7/RISULTATI_CENTOSETTANTAQUATTRESIMA.md`; serie in `research/programma7/risultati_centosettantaquattresima/` (`settimane_F5.csv.gz`, `settimane_A.csv.gz`, `settimane_B.csv.gz` colonna `netto` con indice il lunedì; `ore_*_con_stop.csv.gz` se serve;
`parita.json`, `esame.json`, `avanti.json`, `avanti_settimane.csv`, `PER_IL_PROPRIETARIO.md`); script d'ingresso `research/programma7/centosettantaquattresima.py` (copiare la struttura di `novantaseiesima.py`: parità, rapporti orari, `simula`, `metriche`; per la Parte 2 un secondo file `centosettantaquattresima_avanti.py`);
registro delle varianti `research/trials/centosettantaquattresima.csv` via `research.src.prove.registra("centosettantaquattresima", ...)` (parità, F5 con stop riferimento, A, B; **non si tronca, anche se fallita**), seme 174; a schermo al massimo 20 righe. Non si tocca `research/REGISTRO.md` (lo aggiorna la sessione principale). Nessun vault per data. Dati d'ingresso: `sc.pannello()`, `es.ore_di`, i due file di parità e `paper.json` sopra; nessun dato dal bot.

## Testo della riga del registro
| 174 | **F5 con la leva più alta** (richiesta del proprietario del 6 dicembre: «cosa sarebbe successo se avessimo usato il 40% del capitale, il 60% o l'80%»; è la prova 158 rifatta su F5; regole di strategy-improver): pesi ×1,5 (esposizione lorda 300%, garanzia 60%, A) e ×2 (400%, 80%, B) sulle stesse scelte di F5, ribilancio solo il lunedì, con lo stop del conto vero (−35% dal massimo, fuori fino al primo lunedì almeno 3 giorni dopo), liquidazione e garanzia usata misurate con le candele a 1 ora, esame in vigore dal 27 novembre + nessuna liquidazione + stop al massimo 2 volte in 5,75 anni (`programma7/CENTOSETTANTAQUATTRESIMA.md`); in avanti: stesse leve sul paper della ricerca dal 26 ottobre (formula lineare nei guadagni, spese ricalcolate); oltre il 200% servono nuovi limiti del conto vero, decisione solo del proprietario | 2 | da fare | da fare |

## Letture scelte per non lasciare ambiguità (strategy-researcher le conferma o le corregge in modalità verifica, prima del calcolo)
1. «Ora peggiore» = la perdita più grande in una sola ora **e** il punto più basso della discesa massima (si danno tutti e due).
2. Parità con m = 1: i file di ottobre possono essere anteriori alle correzioni del pannello del 27 novembre; per questo il secondo controllo (`paper.json`, `passato`, 0,011) c'è solo se il primo non regge.
3. A e B si giudicano con le spese **a limite** (il bot esegue a limite); a mercato si scrive accanto.
4. La settimana in cui lo stop scatta a metà non è un rendimento «di una settimana intera»: entra nella serie settimanale così com'è (ripartenza lunedì; fuori = 0 nelle settimane dopo).
5. Il 28 settembre 2026 è l'ultimo lunedì (settimana fino al 4 ottobre compreso), con funding in parte stimato (lo dichiara `CONTROLLO_PARITA.md`): non sposta il periodo, si segna.
