# Verifica della prova 282 (F5 con la tendenza, stop al minuto, tetto per moneta) — 20 dicembre 2026

Modalità verifica: nessun risultato calcolato, nessuna regola o registro toccato. Regole `DUECENTOTTANTADUESIMA.md` (commit b40dcb0, committato).
Letti: `DUECENTOSETTANTOTTESIMA.md`, `duecentosettantottesima.py`, `duecentocinquantasettesima.py` (`contesto`, `periodi_F5`, `simula`, `metriche`),
`duecentosettantacinquesima.py` (`pesi_e`, `pesi_sm`), `centosettantaquattresima.rapporti_orari`, `audits/repro/prova278_2026-12-19.py` (`parte_stop`,
`parte_minuti`), la revisione della 278, `bot/portafoglio/demo_binance.py` (`protezioni`, `_conto`, `livello_di_stop`), `conto_vero.py` (`_valori`).
Scaricati a prova 3 file del mark a 1 minuto (BTC 17 maggio 2021, ATOM 17 maggio 2021, BTC 15 gennaio 2020; 31-46 KB l'uno), poi cancellati.

## Cosa fa davvero lo stop del bot
* Valore: `totalMarginBalance` di Binance (saldo + utili non realizzati **al prezzo mark**); sul conto vero capitale + redditi letti + utili non realizzati
  (`conto_vero._valori`, problema 58). Include quindi funding e commissioni già pagati; se i redditi non si leggono resta il valore di prima.
* Quando: `protezioni`, a ogni giro, ma la lettura del conto solo se sono passati 60 secondi (`OGNI_CONTROLLO_STOP_S`). È una **foto del mark ogni ~60 s**
  (non la chiusura del minuto) e può saltare se Binance limita le richieste (`_protezioni_ferme_fino`).
* Massimo: `max(massimo, equity)` aggiornato **solo con quelle foto**; livello = `max(0,65 × massimo, 0,65 × capitale di partenza della fase)`
  (`livello_di_stop`). Nel motore: `max(0,65 × run_max, 0,65 × cap_fase)`, con `run_max` sulle chiusure orarie. Stessa formula, massimo più alto al minuto.
* Chiusura: `chiudi_tutto` a mercato sul prezzo di quel momento, dopo la lettura (fino a 60 s + tempo degli ordini). Il motore chiude alla chiusura del
  minuto della prima violazione: ottimistico di un po' (non modellato, da scrivere).

## Ambiguità e chiusure proposte

**1. Il valore prudente non è un limite sicuro, per tre motivi.**
(a) Il massimo del conto: la soglia usa `run_max` dalle chiusure orarie, che è più basso del massimo vero al minuto, quindi la soglia è più bassa e il filtro
può non vedere uno stop vero. (b) Le candele a 1 ora (`ore_sviluppo`) sono del prezzo scambiato, il mark può uscire dal loro minimo e massimo (la revisione ha
trovato anche il caso opposto, 10 ottobre 2025). (c) Le monete senza candele orarie nella settimana hanno `Lo = Hi = 1` tranne l'ultima ora (`rapporti_orari`):
il valore prudente non vede niente; la revisione le copriva con minimo e massimo del giorno dal pannello.
*Chiusura*: (a) la soglia del filtro si calcola con un massimo **per eccesso**: massimo del valore con ogni moneta al suo prezzo migliore dell'ora (massimo per le
comprate, minimo per le vendute), da inizio fase; (b) un'ora è «a rischio» se valore prudente ≤ soglia × 1,03 (3 punti di margine, scritto qui e non
ritoccato dopo); (c) per le monete senza candele orarie in quella settimana minimo e massimo del giorno dal pannello su tutte le 24 ore del giorno (come
`parte_stop`); ora con candela mancante dentro la settimana: nessuna informazione, si usa la chiusura portata avanti (come `rapporti_orari`). Controllo da
scrivere nel programma: ogni stop orario del motore cade in un giorno a rischio (se no, il filtro non è sicuro e ci si ferma).

**2. Quali giorni e unità del controllo.** Il testo dice «per quel giorno».
*Chiusura*: si scarica ogni **giorno di calendario UTC** con almeno un'ora a rischio (non solo il primo della settimana), per **tutte le monete tenute in
quella settimana** (`nz`, anche quelle dei due lati). Prima passata senza scaricare: la lista dei giorni a rischio di tutte e 8 le serie (A, B, C, R, ognuna
con stop al minuto e orario) scritta in `risultati_duecentottantaduesima/giorni_a_rischio.json` con il conto di giorni e file; se i giorni distinti superano
150 o i file 1.800, ci si ferma e si chiede. Il percorso al minuto è dinamico: dopo uno stop al minuto le settimane dopo cambiano, quindi i giorni si
scoprono mentre si simula (si scarica a richiesta, con cartella di appoggio). I giorni dal 1° gennaio 2025 non si scaricano mai (guardia nel codice,
`research/VAULT.md`).

**3. Quanto pesa «5% del peso» e cosa si fa con le monete mancanti.**
*Chiusura*: 5% di `|w_j| / Σ|w|` della settimana. File mancante di una moneta sotto il 5%: per quella moneta si usano le chiusure orarie del motore ripetute
60 volte (come `parte_minuti`); somma delle monete mancanti sopra il 5% in totale vale come caso sopra. Si scrive quanti giorni, quali monete e il peso.
Nei file mancano minuti: si riempie con l'ultimo valore, poi con il primo (come `parte_minuti`).

**4. Come si passa dall'ora al minuto e si torna dentro `simula`** (non scritto).
*Chiusura*: nel giorno `d` della settimana, se il giorno è letto per intero: valore al minuto `m` = `capS × (1 + Σ w_j (A_j × M_j(m)/M_j(0) − 1))`, dove `M_j` è
la **chiusura** del minuto del mark (colonna 5), `M_j(0)` l'**apertura** del minuto 00:00 (colonna 2), `A_j` la chiusura oraria del motore alle 23 del giorno
prima (1 per il lunedì). Il valore al minuto sostituisce il controllo orario di quelle 24 ore (come il bot, che vede solo il mark): il motore orario non può
fermarsi in quelle ore. Se nessun minuto tocca la soglia, tutto il resto del motore resta com'è (E, spese, funding orari, chiusura di fine giorno
invariati). Se un minuto la tocca: lo stop è alla **prima chiusura sotto o uguale** alla soglia (`<=` come il motore); valore del conto quello del minuto;
costo di chiusura `Σ|w_j| × (A_j × M_j(m)/M_j(0)) × costo_j` (stessa formula del motore con il rapporto al minuto); funding `fund × (j + (m+1)/60)/H` con
`j` l'ora dentro la settimana (uguale al motore per `m = 59`); evento con `giorno`, `ora`, `minuto`; ripartenza come nel motore (`lun_ok(D + 3)`).
Massimo corrente `run_max`: nei giorni letti si aggiorna con le chiusure al minuto (non con le orarie), negli altri con le orarie. Il giorno dello stop
orario che il minuto non conferma (mark più alto del prezzo scambiato) **non** ferma: si conta e si scrive quanti.

**5. La discesa «al minuto dove letto, se no oraria».**
*Chiusura*: serie dei valori = chiusure orarie del motore, con i giorni letti sostituiti dai 1.440 valori al minuto del punto 4; discesa = minimo di
valore/massimo corrente su quella serie, su 2021-2024 (come i 5 punti della 278); si scrive accanto la discesa 2022-2024. Per le serie con stop orario
resta la discesa oraria. (Se un giorno non letto è a rischio per mancanza di file, resta l'oraria.)

**6. Le serie «con lo stop orario» accanto.** Sono R_orario, A_orario, B_orario, C_orario.
*Chiusura*: si calcolano e si scrivono ma **non** sono varianti (le varianti sono 3: A, B, C con lo stop al minuto) e non entrano nel conto dell'esame né nei
5 punti; R_orario con c assente deve ridare `base_F5` (controllo del file) e A_orario `giorni_F5_T1_s.csv.gz` della 278 entro lo 0,1% (finale e stop negli
stessi giorni). Riferimenti nel registro come «riferimento, non variante» (come la 278).

**7. F5T = T1_s.** Le regole dicono «F5T (prova 278, variante T1_s)» ma non lo ripetono nei calcoli.
*Chiusura*: F5T = pesi `T1_s` della 278 (`pesi_sm(W5, sig_s, tendenze278(pan, lun)["T1"], "s")`), calcolati su tutte le 260 righe; la regola dei 5 resta
com'è nella 278 (`MIN_LATO = 5`, il filtro si spegne se restano meno di 5 monete accordo).

**8. Il tetto: su che pesi e dove sta.**
*Chiusura*: il tetto vale sul peso già moltiplicato per 1,5, cioè sul **capitale** (come i limiti del bot, `PESO_MASSIMO_MONETA = 0,90` sul peso di capitale):
`|w| ≤ c` con `w = W5 × 1,5`. Con ogni lato a 1,5 un lato con `n` monete regge al più `n × c`: con c = 50% servono 3 monete, con c = 30% servono 5 (e con 5
monete tutte devono pesare esattamente 30%, quindi il lato diventa uguale pesato). **Il tetto 30% mette quasi sempre contanti**: lati con meno di 5 monete
(la banda F5 non ne garantisce 5, il minimo di 5 vale solo per il filtro). Si scrive nel rapporto il peso medio dei contanti per lato e per anno.

**9. Come si ridistribuisce.** «in proporzione al loro peso, ripetendo».
*Chiusura*: per ogni riga (lunedì) e ogni lato separatamente: le monete con `|w| > c` (tolleranza 1e-12) si portano a `c`; l'eccesso totale si divide fra le
monete **non ancora a tetto** dello stesso lato in proporzione al loro peso `|w|` di quel passo; si ripete finché nessuna supera `c` (al massimo `n`
passi); se tutte le monete del lato sono a tetto e resta eccesso, l'eccesso è contanti (peso zero, nessun interesse, nessun costo, nessun funding). Il segno
del lato non cambia, i lati non si scambiano pesi.

**10. Tetto e regola dei 5, filtro, banda.**
*Chiusura*: il tetto si applica **dopo** il filtro T1_s e dopo la regola dei 5, solo sul peso di esecuzione; non sposta monete fra lati, non aggiunge monete,
non cambia la banda (lo stato della banda e le monete «tenute» restano quelli di F5T senza tetto), non cambia il segnale delle settimane dopo. La regola dei
5 non si controlla sul numero di monete dopo il tetto. Costi di ribilancio, spese e funding si ricalcolano con i pesi con il tetto (`c174.conta` con il
`W5` cappato, anche per i costi di apertura dopo uno stop: `apertura(k)` dalla riga cappata). Il tetto si applica a tutte le 260 righe (anche le 52 prima del
2021: la riga di prima serve per i costi della prima settimana).

**11. Il peso di una moneta «al lunedì e in settimana».**
*Chiusura*: al lunedì `|w_j|` (il capitale vale 1 meno le spese); in settimana `max` sulle ore di `|w_j × C_j(t)| / V(t)`, con `C_j` la chiusura oraria e `V`
il valore del conto di quell'ora; si scrive il massimo sulle 208 settimane e il numero di settimane oltre il 90%.

**12. «Guadagno l'anno» e «spese l'anno».**
*Chiusura*: guadagno l'anno = rendimento composto annuo `(1+composto)^(1/anni) − 1` su 2021-2024 (4 anni) e su 2022-2024 (3 anni); spese l'anno = `costo_annuo_punti`
di `metriche` (punti di capitale l'anno, come la 278). Anni solari: `per_anno_composto`.

**13. Criteri.**
* (1) composto 2022-2024 = `E[-1]/E[ultimo giorno 2021] − 1` come la 278; «più alto in almeno 2 anni su 3» = composto dell'anno di B (o C) > quello di R per 2022, 2023, 2024.
* (2) Sharpe dei giorni 2022-2024 come la 278 (`mean/std(ddof=1) × √365`), `>=` quello di R.
* (3) discesa: quella del punto 5 su 2021-2024; B o C passa se `disc ≥ disc_R − 0,03`.
* (4) `asticella.esame(nuove, candidate)`: **nuove = serie settimanali di A, B, C (stop al minuto, `wk`)**, nome con il suffisso `_282`; **candidate = B e C
  entrambe** (ognuna con il suo esito; la 278 ne aveva una per strategia); le 12 serie della 275 e la T1_s della 278 sono già nel mazzo e non si rimettono.
  «nessun anno negativo»: tutti i quattro anni 2021-2024 (come la 278; 2021 compreso).
* (5) vantaggio = **composto 2022-2024 della variante meno composto 2022-2024 di R**: `(B − R) / (A − R) ≥ 0,70`. Se `A − R ≤ 0` il punto è «non applicabile = non
  passa» e si scrive. Si scrive accanto lo stesso rapporto sul logaritmo del capitale.
* Se passano B e C: si propone C (tetto più basso); la proposta non è un verdetto.
* La differenza settimanale contro R (media, t con le settimane efficaci, `ast.rapporto_robusto`, `ast.RITARDI`) si calcola come `tdiff` della 278, su 208
  settimane e su 2022-2024 (settimane che iniziano dopo il 3 gennaio 2022).

**14. Cosa fa «resta com'è» per R (F5 com'è).** R è F5 senza filtro (W5), stessa regola di stop al minuto, senza tetto. Controllo: R_orario = `base_F5`
della 257 entro lo 0,1% (come nella 278).

**15. Il periodo.** Dati orari come nella 278 (`vault.pannello_sviluppo`, `vault.ore_sviluppo`); minuti solo di giorni fino al 29 dicembre 2024 (ultimo giorno
del motore 20086 = 29 dicembre 2024). Il formato dei file è senza intestazione, 12 colonne, tempo in millisecondi nel 2021 (la revisione gestisce anche
microsecondi per i file più nuovi: qui non servono ma la guardia `tt > 1e14` si tiene). 1.440 righe per file; i file di prova (2020 e 2021) esistono.

**16. Cartella dei file.** I file del mark non sono ignorati da git (nessuna regola per `research/programma7/risultati_*`).
*Chiusura*: cartella `research/programma7/risultati_duecentottantaduesima/mark_1m/` e riga `research/programma7/risultati_duecentottantaduesima/mark_1m/` in `.gitignore`
(la aggiunge la sessione principale; io non tocco `.gitignore`), oppure cartella fuori dal repo. Senza una delle due non si scarica.

**17. Cosa non si modella e va scritto.** Ritardo fra violazione e ordine (fino a 60 s + tempo degli ordini), scarto del prezzo di una chiusura in una caduta
veloce (costo di sempre), stop del bot sospeso dai limiti di Binance (429), il mark del bot è una foto e non la chiusura del minuto. Tutto a favore del motore.
Nessuna variante nuova su questo: una lettura al minuto successivo si può proporre dopo, non si esegue.

## Stima di tempo e file
* Calcolo: la 278 ha girato 732 s per 26 simulazioni (motore orario in Python). Qui: 8 serie (A, B, C, R × orario e minuto) + 2 controlli ≈ 10 simulazioni, ma i
  pesi con tetto e il filtro sono veloci: **circa 5-8 minuti** di calcolo, più il percorso al minuto (vettoriale, pochi secondi per giorno).
* File: la revisione ha trovato nello sviluppo 12 settimane a rischio per F5T e 9 per F5 con il filtro più stretto; con massimo per eccesso e margine del 3%
  (punti 1) e più giorni per settimana si attendono **circa 40-100 giorni distinti × circa 10-14 monete ≈ 400-1.400 file da 30-45 KB: 15-60 MB**, scaricati uno alla
  volta (circa 0,3 s l'uno): **5-15 minuti** la prima volta, poi in cache. Questa è una stima; il numero vero esce dalla prima passata del punto 2.
* Schermo: al massimo 20 righe; tutto su file.

## Domande aperte
1. Il margine del 3% e il massimo per eccesso (punto 1) vanno bene, o si vuole il valore prudente puro come scritto (meno sicuro)?
2. Nei giorni letti il minuto sostituisce il controllo orario (punto 4): confermi che uno stop orario non confermato dal mark non scatta?
3. Il punto 5 dei criteri sul composto (non sul logaritmo) e le due candidate B e C insieme nell'esame (punto 13)?
4. La cartella dei file (punto 16): regola in `.gitignore` o cartella fuori dal repo?
