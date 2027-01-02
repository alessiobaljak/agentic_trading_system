# Backlog — solo le cose DA FARE o IN ATTESA

**Aggiornato il 14 ottobre 2026, 08:00 ora italiana.** Su richiesta del proprietario qui restano
solo le voci ancora da fare o in attesa di qualcosa. Le voci fatte e le misure già avviate (che si
leggono da sole alla loro data: 3, 7, 14 ott, metà novembre) sono in `docs/backlog_archivio.md`,
con tutti i numeri; il calendario delle letture è nel diario (`docs/andremo_live.md`) e nel
controllo del mattino. Ogni voce qui sotto rimanda all'archivio con la sua sigla per il dettaglio.

**Regola d'ingresso:** ci si mette una voce quando si scopre qualcosa che vale la pena valutare ma
NON si fa subito: cosa, perché rimandata, il numero che l'ha fatta emergere. Senza numero è
un'opinione. **Regola d'uscita:** quando è fatta (il diario dice come e con quale misura) o quando si
decide di non farla, scrivendo perché. **Vincoli:** tutto passa dal GATE, mai solo dal paper; uscite,
size e freni non si toccano fino alle letture del 7-14 ott (revisione del 30 set).

| Gruppo | Voci | Cosa le sblocca |
|---|---|---|
| **0. Aspettano il tuo sì** | P13 (il rimbalzo dopo i crolli estremi: prova sul 2023 e dati sulle posizioni aperte), P11 (si continua finché non si trovano strategie valide: prima la storia del progetto, poi la proposta), P12 (cose trovate scrivendo la storia: l'esportazione di Firebase aspetta una riga nella lista bianca), P8 (robustezza delle soglie a zero, per la prossima versione del protocollo), P7 (il bot che esegue le strategie del protocollo 3: dopo il vault, deciso il 17 ott), P6 (cosa fare dopo la ricerca: il bot resta così, o si cambia direzione) | una tua risposta |
| **1. In lavorazione** | P0 (il protocollo di ricerca: CHIUSO il 12 ott al Passo 7, zero strategie trovate), G7 (fatta il 5 ott: non si sa, 8 contro 16), R1 (fermata il 5 ott), R2 (fatta il 4 ott), J2 (cosa aspetta il sì in dashboard, in automatico), D8 (dati mancanti: attiva dal 1 ott), T2 (curva del vantaggio: primo esito il 2 ott, si rilegge) | lo strumento, poi 2 righe nella lista bianca della VPS |
| **2. Dopo le letture del 7-14 ott** | P1 (correzioni al protocollo dalle campagne 4.4), G8 (porta per direzione e mercato, 8 ott), C5 (sì del 2 ott), I6 (affollamento), K9, K10, G6, B8, E4, I5, D6, T1 | il numero delle letture, poi il tuo sì |
| **3. A metà novembre** | G3 (voto t minimo nel gate) | la lettura H1 |
| **4. Prima dei soldi veri** | C4, K8, K5, K6, K4 | la decisione di passare a soldi veri |
| **5. Solo se serve** | D1 | lo spazio del registro che finisce |
| **6. Parcheggiate da te** | H3, H4, B5, B6, B7 | che tu le riprenda |

---

**Formato (1 ott 2026, J2):** questo file lo legge anche la macchina dopo ogni giro del gate
(`bot/learning/backlog_doc.py`) e lo pubblica in Firebase (`dashboard/backlog`, RTDB `/backlog`):
la dashboard mostra le voci senza una seconda copia da aggiornare. Quindi: un gruppo è
`## N. Nome`, una voce è `### SIGLA. Titolo` (o, nel gruppo 6, `* **SIGLA. Titolo:** testo`), e
le proposte che aspettano il sì del proprietario vanno nel gruppo 0.

## 0. Aspettano il tuo sì

### P13. Il rimbalzo dopo i crolli estremi (scalping sulla volatilità)
**Perché:** l'analisi dello scalping del 18 ott (`research/scalping/risultati.md`, regole scritte prima) dice che dopo
un'esplosione il prezzo non sa dove va, tranne dopo i crolli estremi (movimento di 5 minuti oltre 16 volte il tipico):
1.327 crolli su sei monete nel 2020-2022, rimbalzo medio +0,48% in 60 minuti, +0,35% al netto di un giro a mercato
(intervallo +0,09; +0,62); ma 2020 +0,43%, 2021 +1,18%, 2022 +0,10%. **Proposte (decide il proprietario):** (a) scrivere
adesso la regola esatta e provarla una volta sola sul 2023, che nessuno ha usato per questa domanda; (b) capire quali
crolli rimbalzano con i dati sulle posizioni aperte (interesse aperto che crolla durante il crollo = liquidazioni
forzate): servono i dati `metrics` di Binance, cioè la voce B6 parcheggiata il 23 set; (c) misurare lo scarto di prezzo
vero nei crolli, quando il libro degli ordini si svuota: i costi del 2023 sono ottimisti proprio lì. **Esito (18 ott 2026, programma 5, senza chiedere: delega del proprietario):** provato con le regole scritte prima
(`research/programma5/STATO.md`). Al minuto con l'interesse aperto (I-001) non regge; a qualche ora sì: il long dopo un
crollo di 4 ore (z ≤ −5, tenuta 12 ore, scarto di prezzo doppio) fa +2,51% netto a trade su C (2020-2022), +0,70% su V
(2023) e **+2,20% su R** (2024-2026/09, 211 trade, positivo in ogni anno e su 12 monete su 12, anche a costi doppi e
togliendo il giorno migliore), ma la prova statistica su R è p 0,0037 contro la soglia 0,0017 (`idee/I-017/R.md`): non
supera l'esame, per pochi eventi. I crolli che rimbalzano sono quelli con il perpetuo sotto lo spot (E-004). **Conferma sulle monete mai usate (19 ott 2026, programma 6, quarta prova, `research/programma6/RISULTATI_QUARTA.md`):**
la stessa regola congelata su 440 monete che nessuna prova aveva usato fa +1,77% netto a trade (3.765 trade, p 0,007, batte
il caso), ma −0,35% dall'ottobre 2025 e **−2,0% sui crolli della sola moneta**: rimbalza il mercato dopo i crolli di tutti
(84 giorni dal 2021, il 56% del guadagno in 5 giorni; il 10 ottobre 2025 al contrario). Non confermata; resta solo la
prova sui dati nuovi.

### P12. Trovate scrivendo la storia del progetto (18 ott 2026)
**Perché:** i sette lettori della storia (`docs/storia/`) hanno trovato cose che nessun documento scriveva. Da
decidere prima di riscrivere il gate. (1) **Esportare Firebase e `data/` della macchina: FATTO il 18 ott** (voce `esporta-storia`
aggiunta dal proprietario; `ops` 0624-0627): `ops/results/archivio_20261018/`, 58 file, 191,6 MB, con tutte le
collection di Firestore (707 trade, registro, specifiche), il Realtime DB e le misure della macchina. Restano sulla
macchina 504 file del selettore (7-13 ott, ~1,5 GB non compressi), oltre il tetto di 200 MB: da decidere se copiarli
(alzando `ESPORTA_TETTO_TOTALE_MB`) o lasciarli. Da rifare prima di ogni reset del paper o del registro. (2) **Dopo 3 giorni di gate fermo i report vedono 0
coppie validate** (`coppie_validate` in `bot/core/registry.py` tiene solo le coppie viste negli ultimi
`OPTIMIZER_FRESH_DAYS`, 3 di default), mentre il bot ne opera 249: una lettura del fuori campione oggi uscirebbe vuota
(sezione K10 di `ops` 0622: 0 coppie, contro 207 + 42 in `ops` 0620). (3) **Report giornaliero e backlog in
dashboard fermi dal 13 ott**: si pubblicano alla fine di un giro della discovery (`scripts/discover_strategies.py`),
che col gate fermo esce subito (dedotto dal codice, non verificato sulla macchina). (4) **La misura degli ordini limite
nel paper non è mai stata letta** (tasso di esecuzione, costo, R dei saltati): manca lo strumento. (5) Il supervisore
conta 278 validate, stato e bot 249 (`ops` 0623): non spiegato. (6) Quattro letture andate in tempo scaduto il 12
ott (`edge`, `confidenza`, `costi`, `timeframe`; `ops` 0602, 0603, 0606, 0610) mai rifatte. (7) Il testo di
`ops/gate_fermo` rimanda alla seconda edizione, già chiusa. (8) `docs/firebase_schema.md` elenca 7 collection di
Firestore su 26. (9) Stati vecchi in questo file: P8 e P9 già nel protocollo 4, J2, G7, R1, R2, T2 fatte o fermate
ma nel gruppo «in lavorazione», G3 chiusa dalla regola H1 (`docs/storia/04_backlog.md`, sezione 6.10). (10) Il test
della ricerca rosso su GitHub dal 17 ott sera: **corretto** (573d084d). (11) Il proxy git della sessione rifiuta il
push delle etichette (403): gli elenchi dei trade e dell'avanzamento del paniere (~133 MiB) restano solo sul suo
branch (quelli del gruppo sono già nella storia del principale). (12) Il testo di `ops/gate_fermo` scrive «−0,06 R a
trade in paper», ma è il motore dopo la validazione (`ops` 0600). (13) **Il bot calcola il funding in modo continuo, come se l'intervallo fosse
sempre di 8 ore, e con il tasso letto all'ingresso** (`bot/core/costs.py` righe 27-39, `bot/execution/executor.py` righe
1121-1125): sulle monete a 4 ore conta metà del vero, su quelle a 1 ora un ottavo, e lo accredita anche senza
attraversare una regolazione; il motore della ricerca lo conta per regolazione. Sul paper di oggi pesa poco (funding
+0,31 USDT su 707 trade, `ops` 0623); per il carry è la voce di guadagno (trovato dal revisore della proposta di
ripartenza).

### P11. Dopo LINK6: continuare la ricerca, e come
**Deciso dal proprietario il 18 ott 2026 (~08:40 UTC):** «la domanda non è se vuoi continuare e dobbiamo continuare
fino a quando non trovi delle strategie valide... se serve riscriviamo totalmente il gate non mi interessa (prima però
voglio che tu storicizzi tutti i dati raccolti, quello che abbiamo imparato, cosa abbiamo cambiato, insomma tutto
dall'inizio di questo progetto ad oggi)». Primo passo: la storia in `docs/storia/` (fatta il 18 ott, con l'esportazione
dei dati); poi la proposta di come ripartire: `docs/proposta_ripartenza.md`, seconda bozza dopo due revisioni indipendenti (32
rilievi), **aspetta il tuo sì** sulle dieci decisioni della sezione 7.
**Perché:** la campagna LINK6 (protocollo 4) si è chiusa il 18 ott 2026 senza candidati: 16 idee, 33 varianti su 40,
R medio delle varianti −0,030 contro −0,032 delle loro entrate casuali (`research/campagne/LINK6/lezioni.md`). Con
BTC51 (un candidato caduto nel vault), la ricerca 4.5 (630 varianti, nessuna oltre il vault) e il paniere a barre
giornaliere (nessuna valida), le regole tecniche classiche del catalogo, a 15 minuti-4 ore sulle grandi monete, non
hanno dato un vantaggio di 0,2 R a trade dopo i costi. Il metodo invece vede i vantaggi inseriti (88 su 88 da 0,35 R,
`research/collaudo_4/esiti.md`). **Proposte (sezione 6 delle lezioni), decide il proprietario:** (a) non ripetere la
stessa ricerca su un'altra grande moneta (esito atteso uguale: stima, non misura); (b) se si continua, un cambio
strutturale: idee fuori dal catalogo a una moneta, oppure la stessa regola su più monete insieme perché le strategie
lente arrivino ai trade minimi; (c) le correzioni piccole del testo (delega nel messaggio di apertura, regola dei
tentativi rimasti, un solo testo per il canale delle richieste, comandi della guida provati sotto il guardiano, test
dello scettico per direzione, ultracode). Va decisa insieme a P6. Il paper resta acceso come banco di misura.

### P10. Il prossimo protocollo: le proposte delle lezioni di BTC51
**Perché:** la campagna BTC51 (protocollo 3) si è chiusa il 17 ott 2026 senza strategie valide: l'unico candidato,
V-020, ha superato la validazione con +0,167 R su 80 trade (circa 1,2 errori standard) ed è caduto nel vault
(−0,007 R su 180 trade) e sulle altre monete (1 su 9). Le otto proposte, in ordine di importanza, sono in
`research/campagne/BTC51/lezioni.md`, sezione 5. La prima: provare l'idea sulle altre monete sul periodo già usato,
prima di spendere l'unica apertura del vault. Le soglie a zero e la scelta delle monete sono già qui sotto (P8, P9).
**Bozza scritta il 17 ott 2026** (sì del proprietario «ok sì, scrivi la bozza del prossimo protocollo»):
`research/PROTOCOLLO_4.md`, versione 6, ricerca su LINKUSDT con 9 monete di controllo. **Approvato** dal
proprietario il 17 ott 2026 alle 20:12 UTC («sì, approvato»). **Campagna LINK6 chiusa il 18 ott 2026: nessuna
strategia valida** (seguito in P11). Il protocollo 4 ha messo in pratica tutte e otto le proposte, l'ottava cambiata dopo la revisione
(`research/protocollo_4_note.md`, sezione 2).

### P9. Protocollo 3, per replicare su altre monete: la scelta delle monete e i contratti morti
**Perché:** preparando la prova su altre monete (17 ott, `research/altre_monete_3/risultati.md`) sono emerse due
trappole dei dati. (1) La tabella dei volumi del 7 ottobre (`research/universo/candidate.csv`) ha il volume 2023
solo per i 125 contratti quotati prima del 2022: gli altri 127 con dati nel 2023 (APT, ARB, OP, PEPE...) non hanno
volume, e APT stava fra le prime 9. Calcolati ora in `research/altre_monete_3/selezione.json`. (2) Un contratto
delistato continua ad avere candele finte nell'archivio: MATICUSDT 169 ore a prezzo fermo e volume zero dopo l'ultimo
scambio (2024-09-04 08:00 UTC), e mark e funding fino al 2026-09 senza scambi. **Proposta per il prossimo
protocollo:** scrivere prima (a) il volume «nell'anno» come totale diviso i giorni dell'anno, o una copertura minima,
perché la media sui soli giorni presenti premia i contratti appena quotati (ORDI 55 giorni, 1000SATS 20); (b) che una
serie finisce all'ultima candela con volume sopra zero. Non si cambia adesso: le due scelte sono già dichiarate nel
programma del Passo 6, prima dell'esecuzione.

### P8. Protocollo 3: la robustezza non sposta le soglie che valgono zero
**Perché:** nella ricerca BTC51 (17 ott) il candidato V-020 usa «funding sotto lo 0,00%»; la verifica di
robustezza della Fase 4 sposta ogni parametro del ±20%, e il 20% di zero e' zero, quindi su quella soglia non ha
messo alla prova niente (segnalato dalla sessione di ricerca, `research/campagne/BTC51/STATO.md` sul suo branch).
Non e' un errore degli strumenti: e' la regola del protocollo. **Proposta per la prossima versione:** per le soglie
a zero (funding 0,00%) uno spostamento di un passo fisso, per esempio ±0,005% come l'arrotondamento del funding.
Non si cambia adesso: la ricerca BTC51 ha finito il Passo 2 con le regole approvate.

### P7. Protocollo 3: il bot che esegue le strategie del catalogo (prova di parità del collaudo)
**Perché:** al Passo 0 del protocollo 3 (16 ott) e' risultato che il bot oggi non sa eseguire nessuna variante del
catalogo come la scrive il protocollo (`research/config/bot_3.md`, punto 3): mancano gli incroci, le uscite a tempo,
a fine giornata, trailing e segnale opposto per strategia, l'ingresso a mercato per strategia, il limit con k × ATR,
lo stop minimo dello 0,3%, e il bot applica a tutte le strategie profit-lock, uscita dopo 96 candele e pausa dopo uno
stop. Senza questo la prova C del collaudo (parita' fra motore della ricerca e bot) non si puo' fare. **Cosa decidere:**
farlo subito (aggiunta al bot spenta per le strategie di oggi, piu' un rigioco storico del codice del paper), oppure
solo se un candidato supera il vault, prima del paper (come il testo prevede gia' per gli ingressi limit).

### P6. Dopo la ricerca: cosa fare del bot e della ricerca
**Perché:** la ricerca 4.5 è chiusa (`research/confronto/risultati.md`): 630 varianti, 0 passate nel vault contro 0,02
attese per caso; gli effetti trovati sono più piccoli del costo di un giro. Il bot in paper fa −108,25 USDT su 459
trade (ops 0584, 11 ott) e il gate non trova un vantaggio (lettura del 7 ott: «la prossima modifica va nel gate»).
**Cosa decidere (proposte, non fatte):** (a) lasciare il bot in paper com'è, senza altre modifiche, fino a una
decisione; (b) spegnere il gate e il paper, che non hanno più una ricerca da alimentare; (c) una ricerca nuova solo
se cambia qualcosa di strutturale (per esempio i costi: ordini limit invece che a mercato, perché gli effetti trovati
sono tutti sotto il costo di un giro; tre campagne lo scrivono); (d) le 12 proposte di metodo non decise in
`research/lezioni/metodo.md`. L'analisi dei trade del paper del 12 ott (`docs/analisi_trade_16set_12ott.md`) dice dove non cercare (uscite, trailing, size, referti) e dà tre ipotesi per la storia: costo per trade con ordini limite, tetto di esposizione per verso, orizzonte 4-12 ore. **Prova degli ordini limite fatta il 13 ott** (`research/esperimenti/ordini_limite/risultati.md`, regole scritte prima e approvate): esito «conviene poco» — l'ordine alla chiusura si esegue nel 98% dei casi, il costo scende da 0,062 a 0,039 R a trade (−0,0225 R contro i 0,04 richiesti dalla soglia), il lordo cala di 0,007 R in mediana ma i trade saltati (2,4%) sono i migliori (R medio +0,68); le entrate casuali risparmiano uguale: costi più bassi, nessun vantaggio nuovo; le uscite a limite non convengono. Decide il proprietario se provarla nel paper con una misura (sezione 2.2 del file). **Proposta del 13 ott (alla domanda del proprietario «cosa fare del gate, con che approccio»), in attesa di decisione: seconda edizione del protocollo.** (1) Spegnere la ricerca automatica del gate: 27.000 prove ogni 3 ore, passa lo 0,29%, le passate fanno −0,06 R (ops 0601, 0604); il paper resta come banco di misura. (2) Cambiare orizzonte: barre giornaliere, posizioni da giorni a settimane; il costo per trade passa da 0,06 R a circa 0,01 R (calcolo: stop all'8% → nozionale 12,5 volte il rischio; 0,09% per giro × 12,5 = 0,011 R), fuori dal terreno dei market maker dove la ricerca ha trovato effetti di 0,04-0,09 R contro costi di 0,05-0,14 R. (3) Unità di prova il paniere delle 80 monete del gruppo, non una moneta sola: una moneta a barre giornaliere dà 20-40 trade l'anno, 100-150 in quattro anni, meno dei 74-426 che avevano le campagne e che già non bastavano; gli effetti trovati erano condivisi fra monete (ultima mezz'ora in 6 campagne, ritardo dopo BTC nel gruppo). (4) Idee poche e con fonte pubblica a quell'orizzonte, non 630 varianti: tendenza e momentum temporale (Moskowitz, Ooi, Pedersen 2012; in cripto Liu e Tsyvinski 2021), momentum trasversale fra monete (Liu, Tsyvinski, Wu 2022), dimensione pesata per la volatilità (Moreira e Muir 2017), tetto di esposizione per verso (affollamento misurato nel paper: −0,162 R con 6+ posizioni nello stesso verso, analisi del 12 ott). (5) Stesso esame del protocollo (entrate casuali, placebo, effetto grappolo) con costruzione 2020-2023, validazione 2024-2025 e il 2026 come controllo, dichiarando ciò che del vault si è già visto l'11 ott; l'esame finale è il paper stesso: 3-6 mesi con regola di promozione scritta prima. Ingressi a limite nel bot (prova del 13 ott). Rischio dichiarato: momentum e tendenza in cripto sono documentati fino al 2021-2022 e possono essersi consumati; è proprio ciò che l'esame deve dire. **Il 13 ott sera il proprietario ha detto «procedi con tutto»:** (1) ricerca automatica del gate FERMA (`ops/gate_fermo`, letto da `scripts/optimize.py` e `scripts/discover_strategies.py`); (2) ingressi a ordine limite nel paper (`bot/execution/executor.py`: ordine virtuale alla chiusura della candela di segnale, valido una candela, riempito al suo prezzo se attraversato, maker 0,02% e scarto zero all'ingresso; misure in RTDB `/paper/ordini_limite`: messi, eseguiti, saltati con i loro dettagli); (3) la seconda edizione del protocollo è scritta come BOZZA in `research/PROTOCOLLO_2.md` e aspetta l'approvazione del proprietario (cinque domande aperte nella sezione 13). Da misurare fra 3-4 settimane nel paper: tasso di esecuzione, costo per trade, R dei segnali saltati (ops, lettura di `/paper/ordini_limite` e dei trade chiusi con `ingresso_tipo`). **Il 13 ott alle 21:34 il proprietario ha approvato la seconda edizione** (3 idee, 18 varianti), il Passo 0 è finito in serata (`research/passo0_2/rapporto.md`) e **il 14 ott alle 07:00 ha detto «procedi»** allo STOP: parametri congelati (`research/config/parametri_2.yaml`), esame com'è (ogni variante riportata con t e blocchi), regola del 10% per le monete su cui le entrate casuali non entrano (PROTOCOLLO_2, correzione 3, strumenti e test fatti), funding da ricordare. Prova a placebo a un giorno rifatta con gli strumenti nuovi e sessione di campagna del paniere aperta il 14 ott (diario). **La campagna del paniere ha consegnato il 14 ott alle 16:12: nessuna strategia valida** (due candidate dell'idea «ritardo dopo un giorno forte di Bitcoin» cadute in Fase 4: ritardo di una barra e violazioni di liquidazione; `consegna.md` del branch `research/campagna/PANIERE`, commit 70d17c85). Da qui decide il proprietario: unire le lezioni (Passo 7), e se e come continuare (per esempio un terreno con lo stop in ATR con un tetto, o fermare la ricerca). **Ex P5 (chiusa il 12 ott):**
il proprietario ha saltato il Passo 6 e chiesto il Passo 7, fatto.

## 1. In lavorazione

### P28. Dati nuovi per continuare a cercare — trovata il 26 ott 2026; DECIDE IL PROPRIETARIO (sono a pagamento)

* **Perché**: dopo 107 prove dei programmi 6-7 (176 nel conto) le idee con un perché sui dati che abbiamo sono finite. Regge una sola
  famiglia, «chi paga la leva o la novità perde» (G1/F5, N3, E4), già nel paper; il resto, provato con i dati gratuiti (prezzi, volumi,
  funding, posizioni aperte, libro degli ordini a ore, annunci di Binance, Coinbase, OKX, DefiLlama, ETF, Wikipedia), non regge. Le idee
  che restano aperte hanno bisogno di dati che non abbiamo.
* **Cosa servirebbe, dal più utile**:
  1. **Liquidazioni, funding e posizioni aperte di tutte le borse** (un servizio di dati come Coinglass): l'archivio di Binance non ha più le
     liquidazioni; con il funding e le posizioni di Bybit, OKX e delle altre si misura l'affollamento vero di una moneta, non solo quello di
     Binance (il cuore di G1).
  2. **Lo storico del libro degli ordini e delle opzioni al secondo** (un servizio come Tardis): lo scalping e le scadenze delle opzioni
     (idee 29 e 70) senza questi dati non si possono provare.
     *27 novembre 2026 (audit)*: gli scambi al secondo e, fra maggio 2023 e aprile 2024, il miglior prezzo a ogni cambio sono gratis
     nell'archivio di Binance (vedi P18); a pagamento resta il libro completo.
  3. **I dati delle catene** (flussi verso le borse, grandi portafogli; servizi come Glassnode o CryptoQuant): l'unico dato di fondamentali
     che ha mostrato qualcosa (le commissioni delle catene, prova 95) era gratuito e povero.
* **Senza dati nuovi**: si continua a misurare in avanti (paper, conto demo) le strategie che reggono, si riprovano le idee scritte «da
  riguardare» quando avranno più eventi (Coinbase, chiusure dei future), e si cerca dove il perché è nuovo anche con i dati gratuiti.

### P27. Rifare le prove toccate dall'errore nella lettura delle candele orarie — trovata il 25 ott 2026 (revisione della prova 105); FATTA lo stesso giorno

* **Cosa**: `research/programma6/esecuzione.ore_di` leggeva solo le barre del programma 6 quando esistevano, e per 14 monete (CRV, SUSHI,
  COTI, SHIB, ZEN, CVC, GALA, SAND, CELR, INJ, HBAR, LDO, LIT, EGLD) le barre cominciano il 1° settembre 2023: le ore prima mancavano
  anche se i file mensili erano scaricati. Corretta il 25 ottobre (le barre completate con i file mensili, `tests/test_ore_di.py`).
* **Chi ne è toccato**: (1) i conti a ordine limite di G1, G11, G1N e varianti (prove 56-57, 69, 84, 86-88, 92-94): per quelle monete prima
  di settembre 2023 la variazione si contava a mercato («senza candele»), quindi l'errore andava **contro** le strategie e i loro numeri
  sono un po' prudenti; (2) le prove a eventi con le candele orarie (74 sblocchi, 91 seconda tranche delle monete nuove, 103 tagli della
  leva, 105-106 quotazioni): gli eventi di quelle monete prima di settembre 2023 sparivano senza dirlo. La 105 e la 106 sono rifatte.
* **Perché non subito**: per (1) la correzione può solo migliorare un poco le spese; per (2) le prove 74, 91 e 103 sono bocciate con
  margine (p 0,12-0,29) e gli eventi toccati sono pochi. Da rifare quando si rimette mano a quelle famiglie, o prima di portarne una nel paper.
* **Fatto il 25 ottobre, 16:50 UTC**: le prove 74, 91 e 103 rifatte con la lettura corretta danno **gli stessi numeri** (la 74 non usa le
  candele orarie; nella 91 e nella 103 gli eventi delle 14 monete cadevano dopo settembre 2023). Resta (1): i conti a ordine limite di G1,
  G11, G1N e varianti, dove l'errore andava contro le strategie.
* **Fatto anche (1), il 25 ottobre alle 17:50 UTC**: G1, G11 e G1N rifatti con la lettura corretta. G1: Sharpe 1,97 (era 1,96), spese 6,5%
  l'anno (erano 6,7%), 108.663 variazioni a limite (erano 104.870); G11 2,05, spese 10,2%; G1N 1,91, discesa −23,1% come prima. Gli Sharpe
  corretti con il mazzo completo restano 0,86 (G1), 0,91 (G11), 0,83 (G1N). Voce chiusa.

### P26. Dal paper e dal demo ai soldi veri con G1 — chiesta dal proprietario il 24 ott 2026; PIANO, decide il proprietario
**Perché:** il proprietario (24 ott): «usiamo i dati passati e simuliamo con paper / live demo per qualche giorno, settimana, ma poi
se funziona andiamo live»; non vuole aspettare 60 giorni di copia simulata. **Candidata:** G1 (F5 decisa ogni giorno): Sharpe 1,96
sul passato di Binance 2021-2026, ogni anno positivo, Sharpe corretto 0,91 dopo 142 prove (soglia 0,95); sul conto demo dal 24 ott.
**Piano:** (1) demo e paper accanto per 1-2 settimane: si confrontano esecuzione (ordini limite eseguiti, costi), rendimento e
posizioni; (2) se combaciano, il proprietario decide il passaggio con una cifra piccola, con una richiesta esplicita (la regola di
`DRY_RUN`); (3) il codice per il conto vero si prepara separato dal demo (chiave sua, capitale massimo scritto, interruttore suo).
**Non si fa senza la sua richiesta esplicita.** **Aggiunta del 25 ott:** la versione neutra al mercato di G1 (prova 88, `research/programma7/RISULTATI_VENTISEIESIMA.md`) ha quasi la stessa resa (Sharpe 1,91 contro 1,96; 2,8 punti l'anno in meno, corretto il 29 ottobre) con la discesa massima da −28,8% a −23,1%: per i soldi veri era la variante da proporre (non più dal 29 ottobre, vedi sotto); richiede nel bot il beta giornaliero delle monete (90 giorni) e la scalatura dei lati.
  **29 ottobre, la revisione separata di G1N** (`research/programma7/REVISIONE_G1N.md`): **G1N non è da preferire a G1 per i soldi
  veri.**
  * **I conti sono giusti**: nessun dato futuro, e il bot calcola le stesse cose della ricerca.
  * **Ma la discesa più bassa non è un vantaggio dimostrato**:
    * viene da un solo episodio (novembre 2023 – marzo 2024) e nel ricampionamento c'è solo nel 62% dei casi;
    * dal 2025 G1N fa peggio di G1 (Sharpe 1,94 contro 2,42, discesa −20,6% contro −17,9%);
    * un lato long più pesante del 4% circa, quasi fisso, fa meglio (2,01) senza stimare nessun beta.
  * **La frase «stessa resa» era inesatta**: G1N rende 2,8 punti l'anno in meno. È corretta qui sopra solo con questa nota, e nel codice
    del bot.
  * **Lo Sharpe corretto di oggi**: G1N 0,835 e G1 0,860, sotto lo 0,90 della regola del proprietario.
  * **I rischi per i soldi veri che il paper non vede** (la candidata per i soldi veri torna G1, con questi rischi davanti):
    * il lato venduto è di monete piccole (la metà fra la 51ª e la 100ª);
    * nei giorni di funding uguale per molte monete lo short scende a 5 monete, e una può pesare quasi metà del capitale (BLZ al 47,8% il
      5 febbraio 2024);
    * rialzi improvvisi del lato venduto (nel caso peggiore −11,1% del conto in un giorno);
    * il funding è metà del guadagno (+27% l'anno su 51,5%);
    * con meno di circa 10.000 USDT molti ordini sono sotto il minimo di Binance (con 1.000 USDT il 76%);
    * gli ordini limite sono l'ipotesi più fragile (se il prezzo deve passare il livello dello 0,10%, G1N scende da 1,92 a 1,53);
    * il demo segue G1, non G1N.

  Il limite al numero minimo di monete per lato (contro la moneta sola al 47,8%) è l'idea 97 della coda.
  **25 ottobre, sera della mattina (08:30 UTC)**: G1N (la neutralità al beta, prova 88) gira nel paper del bot accanto a G1 e G11 (`bot/portafoglio/f5.py`, classe `PaperG1N`, interruttore `ops/paper_g1n_acceso`, ramo `/paper_g1n`, nel grafico della dashboard), così quando il proprietario chiederà i soldi veri la versione proposta avrà settimane di paper alle spalle; le prove 93-94 (l'interruttore sulle perdite) non hanno aggiunto niente sopra la neutralità.

### P25. G1 con ordini veri sul conto demo di Binance — chiesta dal proprietario il 24 ott 2026; ACCESO dal 24 ott, 09:11 UTC
**Perché:** il proprietario (24 ott): «perché per le crypto non usiamo Binance demo per simulare i nostri ordini (un paper live)?».
Binance Demo Trading ha i future USDⓈ-M e l'accesso da programma (`demo-fapi.binance.com`, documentazione ufficiale): gli ordini
veri mostrano quello che il nostro paper solo ipotizza (esecuzione degli ordini limite, dimensioni minime, rifiuti, saldo e funding
calcolati da Binance). Binance avverte che prezzi del libro ed esecuzione possono differire dal mercato vero. **Cosa:**
`bot/portafoglio/demo_binance.py` (`DemoG1`): a ogni decisione di G1 porta il conto demo ai pesi di G1 con ordini limite al mark
validi un'ora, poi a mercato; leva 5; ogni ora il conto su RTDB `/demo_binance`; in dashboard accanto al paper. Parla solo con
l'indirizzo demo (`_url` rifiuta gli altri). **Manca:** la chiave del conto demo (il proprietario la crea in Binance Demo Trading,
API Management, solo trading dei future, niente prelievi, e la mette nel `.env` della macchina come `BINANCE_DEMO_API_KEY` e
`BINANCE_DEMO_API_SECRET`), poi un riavvio del bot. **Metro:** G1 sul demo contro G1 nel paper, settimana per settimana; la quota
di ordini limite eseguiti sul demo contro quella del paper (40 su 40 il 24 ottobre).
**Acceso** (24 ott): chiave messa dal proprietario, bot riavviato alle 08:25 UTC. Due errori al primo ribilancio, corretti in giornata: l'identificativo degli ordini con i caratteri di una moneta dal nome cinese (rifiutato da Binance, il ribilancio si fermava) e il secondo tentativo con lo stesso identificativo («ClientOrderId is duplicated»); ora gli ordini aperti di un tentativo interrotto si annullano prima, l'identificativo cambia a ogni tentativo e un rifiuto non ferma gli altri. Alle 09:11 UTC: 20 long e 18 short, equity 4.993,15 USDT; 龙虾USDT rifiutata («Invalid symbol»), da capire. **Non si possono mettere tutte le strategie sullo stesso conto**: un conto tiene una posizione per moneta, e F5, G1 e G11 hanno spesso le stesse monete.
**Aggiunta del 31 ottobre** (il proprietario: «ok aggiungi gli eventi sul demo accanto a G1»): gli eventi (N3 ed E4) si sommano a G1 sullo stesso conto demo, ognuno con il 5% del conto come nel paper; quando il paper apre o chiude un'operazione il demo tocca solo quella moneta e il Bitcoin, dopo il ribilancio di G1 del giorno. Interruttore suo, `ops/demo_binance_eventi_acceso`; test in `tests/test_demo_binance.py`. Il rendimento del demo si confronta con la somma dei due paper (G1 sul capitale del demo più gli eventi al 5%). È anche la prova generale del conto unico per i soldi veri: una strategia del funding più gli eventi.

### P24. Niente entrate del paper su contratti in chiusura — trovata e FATTA il 23 ott 2026 (revisione di G12)
**Perché:** due eventi di E4 erano su contratti che Binance ha tolto dal listino il giorno stesso (`research/programma7/
REVISIONE_G12.md`): un paper che ci entra conta guadagni o perdite impossibili. **Cosa:** `f5.in_chiusura` (la data di consegna
dei perpetui in `exchangeInfo`), usata da `bot/portafoglio/eventi.py` per N3 ed E4. **Fatto anche per F5, G1 e G11** (23 ott, sera):
le monete che Binance chiude entro 8 giorni sono fuori dall'universo, quindi escono dalla banda al cambio successivo (G1 e G11 ogni
giorno, F5 il lunedì). La ricerca invece le tiene fino alla rimozione: la differenza è piccola (le chiusure sono poche) e va a favore
della prudenza nel paper.

### P23. G11 (G1 con il funding fresco) nel paper accanto a G1 — chiesta dal proprietario e FATTA il 23 ott 2026
**Perché:** G11 (prova 69) fa Sharpe 2,05 sul passato, Sharpe corretto 0,948 con il conto corretto (sotto 0,95); il revisore
(`research/programma7/REVISIONE_G11.md`) dice che il vantaggio su G1 è fragile (ordini limite, 2021). Il proprietario (23 ott): «94,8
non la cassiamo corretto ma validiamo in paper come quella del 91%?». Sì: il paper la confronta con G1 sugli stessi giorni, con i
prezzi veri. **Cosa:** `PaperG11` in `bot/portafoglio/f5.py`, interruttore `ops/paper_g11_acceso`, RTDB `/paper_g11`, in dashboard
accanto a G1. **Metro:** G11 contro G1 settimana per settimana, e la quota di ordini limite eseguiti (G11 ne mette di più).

### P22. G1 (F5 decisa ogni giorno) nel paper del bot — trovata e FATTA il 23 ott 2026
**Perché:** il proprietario vuole trading di ogni giorno; G1 (prova 57, `research/programma7/PRIMA.md`) apre e chiude in media 3
posizioni al giorno, Sharpe 1,96 sul passato (F5 settimanale 1,88), Sharpe corretto 0,94: non validata per poco. Il proprietario
(23 ott): «potresti farla passare, qui parliamo di 0,01»: non si cambia la regola per farla passare (sarebbe l'errore del vecchio
gate), ma per portarla nel paper non serve la validazione (delega del 22 ott: le strategie in paper le decide il coordinamento).
**Cosa:** `PaperG1` in `bot/portafoglio/f5.py` (le regole di F5, decisione ogni giorno alle 00:05 UTC, ordini limite), interruttore
`ops/paper_g1_acceso`, stato `data/paper_g1.json` e RTDB `/paper_g1`, in dashboard accanto a F5. **Metro:** stesso capitale
virtuale (10.000), confronto settimana per settimana con F5 settimanale e con il calcolo della ricerca.

### P21. Il funding stimato delle ultime settimane nella ricerca — trovata il 23 ott 2026 (revisione di F5)
**Perché:** il mese in corso non ha ancora il file mensile dell'archivio di Binance, e `seconda.pannello` riempie il funding con
la media dei 90 giorni prima: 11.214 valori di ottobre 2026 (settimane del 28 settembre, 5 e 12 ottobre). Non gonfia F5 (senza
quelle settimane Sharpe 1,95 invece di 1,93), ma non sono numeri veri e toccano anche il paper di ricerca di ogni mattina.
**Cosa:** riempire i giorni senza file mensile con il funding vero di `/fapi/v1/fundingRate` (lo scarico giornaliero c'è già nel
bot) e segnare nei risultati le settimane che restano stimate. **Quando:** prima della prossima prova che usa le ultime settimane.

### P20. Lo scarto delle altcoin misurato, non fissato — trovata il 23 ott 2026 (revisione di F5); MISURA ACCESA il 24 ott (G1 nel bot scrive ogni giorno lo scarto delle 100 monete in RTDB `/misure/scarto`, per fasce 1-10, 11-50, 51-100)
**Perché:** tutte le prove usano uno scarto fisso (0,01% BTC, ETH, SOL; 0,02% le altre) mai misurato sui libri degli ordini di
allora. Con lo 0,10% per le monete fuori dalle prime 50 F5 scende da 1,93 a 1,83; con i costi tripli a 1,60. **Cosa:** misurare
lo scarto vero oggi (il libro degli ordini a ore del programma 5, `research/programma5/`, e `/fapi/v1/depth` dal bot) per fascia
di volume e confrontarlo con lo 0,02%. **Quando:** nei prossimi giorni, è solo una misura.

### P19. F5 troppo concentrata su poche monete calme — trovata il 23 ott 2026 (revisione di F5); PROVATA il 23 ott (prova 61): il tetto del 10% peggiora Sharpe e discesa, non si mette
**Perché:** con i pesi secondo l'inverso della volatilità TRX arriva al 32,5% del lato long ed è sopra l'8% in 111 settimane su 302
(`research/programma6/CONTROLLO_PARITA.md`). Una moneta sola che crolla pesa troppo. **Cosa:** un tetto al peso per moneta (per
esempio 10% del lato) come prova nuova, con la regola scritta prima e nel conto delle prove. **Quando:** dopo le prime settimane
di F5 nel bot.

### P18. I dati per lo scalping vero (il libro degli ordini al secondo) — trovata il 23 ott 2026
**Perché:** lo scalping con le candele al minuto e gli indicatori pubblici non ha vantaggio (prova 54: cinque schemi, il migliore
−0,05 R a operazione; quello in stile canale Telegram arriva al primo obiettivo il 71% delle volte ma perde). Chi guadagna con lo
scalping lavora sul libro degli ordini (chi compra e chi vende in quel momento, a che prezzi) e sulla velocità; noi abbiamo solo
foto del libro a ore (programma 5, fase 4). **Cosa:** dati storici del libro degli ordini e dei singoli scambi dei perpetui di
Binance, al secondo o meglio (esistono a pagamento, per esempio Tardis.dev); poi uno studio dei segnali del libro (squilibrio fra
acquisti e vendite, ordini grandi) con l'esecuzione a limite. **Decide il proprietario** (è una spesa per i dati, non per le
sessioni). Intanto: i segnali del canale Telegram del proprietario, se li esporta, si controllano gratis sui prezzi al minuto.
**27 novembre 2026 (audit del 26 novembre, `audits/reports/2026-11-26-AUDIT_SISTEMA.md`): la premessa è sbagliata a metà.** Nell'archivio pubblico e gratuito di Binance (data.binance.vision, futures/um) ci sono: tutti gli scambi con il lato di chi compra o vende a mercato (aggTrades e trades) fino a ieri; il miglior prezzo di acquisto e di vendita a ogni cambio (bookTicker) da maggio 2023 ad aprile 2024 (BTCUSDT 2–7 GB al mese); il libro a fasce ogni 30 secondi (bookDepth, ±0,2%…±5%). A pagamento resta solo il libro completo. Controllato il 26 novembre con richieste HEAD all'archivio. Quindi una prova a campione dello scalping si può fare gratis (per esempio la prova 133 rifatta con i primi 10 secondi presi dagli scambi), con le regole scritte prima; la propone lo scout se ha un perché forte.


### P17. F5 nel bot con gli ordini limite — trovata il 22 ott 2026; FATTA il 23 ott 2026 (prova 56)
**Perché:** con l'entrata a limite all'apertura del lunedì il 95-98% degli ordini si esegue entro un'ora e il costo per unità
scambiata scende da 0,070% a 0,048% (F3 fra le 100, `research/programma6/ESECUZIONE.md`), da 0,15% a circa 0,07% sulle 101-150
(prova 51): per F5 nel bot vorrebbe dire circa 1,5 punti di spese in meno l'anno (stima dal giro di F5, 1,35 a settimana).
**Cosa:** in `bot/portafoglio/f5.py`, alle 00:05 del lunedì un ordine limite simulato al prezzo mark per ogni variazione, valido
un'ora, poi a mercato; misura della quota eseguita. **Quando:** era «dopo le prime 4 settimane di F5 nel bot a mercato»; la
prova 56 (`research/programma6/CINQUANTASEIESIMA.md`, regola scritta prima: Sharpe 1,99 contro 1,93, spese 3,4% contro 4,9%, 90%
eseguite a limite) ha deciso di passare subito. **Fatto:** `bot/portafoglio/f5.py` (`esito_limite`, `chiudi_ordini`, candele mark
a 1 minuto dell'ora), con il costo tutto a mercato tenuto accanto (`costi_a_mercato_totali`) per il confronto settimana per
settimana; in dashboard nella scheda «Strategie nuove».


### P16. Il paper delle strategie nuove eseguito dal bot (F5 per prima) — trovata il 21 ott 2026; F5 ACCESA il 22 ott (`bot/portafoglio/f5.py`, `ops/paper_f5_acceso`, primo ribilancio lunedì 26 ott 00:05 UTC); N3 ed E4 PRONTE il 22 ott (`bot/portafoglio/eventi.py`, test con dati finti), da accendere con `ops/paper_eventi_acceso` e il riavvio del bot
**Perché:** il proprietario (21 ott): «dimmi quando possiamo accendere il paper con le nuove strategie». Il paper del programma 6
oggi è un **calcolo** di ogni mattina con i prezzi veri (`research/programma6/paper/`, scheda «Strategie nuove»), non ordini
simulati dal bot. Il bot (`bot/`) è fatto per **una posizione per moneta con stop e obiettivo** (`executor.py:200`, dimensione
dallo stop in `risk_manager.py:124`, chiusura forzata dopo 96 candele in `executor.py:207`), decide solo a candele da 1 minuto a
4 ore (`main.py:533`) e non legge la storia del funding: F5 (40-60 posizioni, pesi ogni lunedì) non ci entra così com'è.
**Cosa:** un pezzo nuovo del bot, separato dall'esecutore vecchio: il lunedì alle 00:05 UTC calcola i pesi di F5 dai dati di
Binance (candele giornaliere per la volatilità e il volume, `/fapi/v1/fundingRate` per il funding dei 7 giorni), simula le
operazioni a mercato con commissione e scarto, tiene le posizioni una settimana incassando o pagando il funding vero di ogni 8
ore, scrive il valore ogni giorno su Firebase in un ramo suo; rispetta il kill switch; acceso da un interruttore che di serie è
spento. **Metro:** lo stesso calcolo del paper di ricerca sulle stesse settimane deve dare lo stesso rendimento a meno dei costi
veri. **Prima:** il vecchio paper va fermato (il 21 ott alle 20:27 UTC risultava ancora acceso, `ops/results/0628-21ott-stato-bot.md`).


### P15. Vedere subito quando il funding tocca il tetto (per usare E4 dal vivo) — trovata il 20 ott 2026
**Perché:** la ventiseiesima prova (`research/programma6/VENTISEIESIMA.md`) dà a E4 (short per 7 giorni la moneta quando
Binance accorcia l'intervallo del funding con funding positivo) +11,67% a evento su 62 eventi dal 2023, p 0,0047; è nel paper
(`research/programma6/paper/REGOLE.md`, sezione 9). Il paper conta gli eventi con i file mensili del funding dell'archivio,
quindi li vede fino a un mese dopo: per misurarla bene non serve altro, per **usarla** sì. L'interfaccia pubblica dei futures
di Binance (`/fapi/v1/fundingInfo`, che dice quali monete hanno l'intervallo accorciato) dalla macchina della ricerca non è
raggiungibile (risposta «restricted location», 20 ott); dalla VPS sì.
**Cosa:** un comando in lista bianca sulla VPS che legge `fundingInfo` una volta l'ora e scrive i cambi in `ops/results/`.
**Quando:** solo se E4 regge nel paper e il proprietario vuole usarla; prima non serve (dal 1° novembre 2026 niente attese fisse: `research/programma6/paper/REGOLE.md`, sezione 17).


### P0. Il protocollo di ricerca per moneta — versione 4.5 (approvata il 9 ott). TUTTE E 20 LE MONETE HANNO CONSEGNATO il 9 ott: 3 candidati confermati per il vault (BTCUSDT, BNBUSDT, ADAUSDT; riepilogo in `research/passo4/riepilogo.md` sul branch di coordinamento). Il 10 ott il proprietario ha deciso: (1) SÌ alla campagna di gruppo prima del vault, (2) NO a rifare BTCUSDT. Il 12 ott il PASSO 7 è fatto: zero strategie trovate (630 varianti, 0 passate nel vault contro 0,02 attese per caso), branch uniti nel principale, lezioni in `research/lezioni/metodo.md` e `research/confronto/`. La ricerca 4.5 è chiusa; cosa fare dopo è la voce P6
**Perché:** cinque misure indipendenti dicono la stessa cosa: il gate non trova un vantaggio. Entrate a caso rendono come i segnali (240 trade, ops 0471); dopo la scelta del gate le validate fanno −0,03R su 182 segnali ±0,17 (ops 0498, lettura stampata: «la prossima modifica va nel gate»); una candidata nuova a caso non passa quasi mai (0 su 3.600, ops 0485); i costi superano il lordo (−0,089R netti, +0,088R di costi su 241, ops 0489); il gate rigiocato nel passato, su 8 date, dà promosse peggiori delle bocciate (−0,22R contro −0,14R su 45 trade, non decide, ops 0502). Aspettare il 14 ott non cambia il verdetto.
**Cosa:** salvare `research/PROTOCOLLO.md` (versione 4.2, rivista il 5 ott) ed eseguire il **Passo 0**: fatti (fonte dati e contratti delistati, commissioni, serie degli stop, regole di dimensione e forma di esecuzione del bot), motore con il blocco del periodo chiuso, test di controllo, tabella dei parametri da approvare. Non tocca dati di mercato né il bot. **Regola scritta prima:** il Passo 0 finisce con una tabella e uno STOP; nessuna campagna parte senza l'approvazione dei parametri. **Metro:** la tabella completa, i test di controllo passati, e la risposta alla domanda «il bot può eseguire una strategia scritta come codice?». **Non cambia:** bot, gate, paper, registro; le letture del 7 e 14 ott restano.


### G7. Il gate sul prezzo casuale: quante strategie passa per caso, a 1 ora? — FATTA il 5 ott: candele vere 8 passate su 7.200 (0,11%), rimescolate 16 su 7.200 (0,22%), rapporto 2,0 → per la regola NON SI SA (meno di 10 passate sul vero), ops 0506
**Perché:** a 1 ora il giro vero passa il 2,2% delle prove (218 su 9.840, ops 0468), a 15 minuti lo
0,12% (25 su 20.667, ops 0470); le prime validate a 1 ora entrano nel paper dall'8 ott. **Precisazione
scritta prima dei numeri (4 ott):** le due quote non si confrontano fra loro: la passata a 1 ora rivaluta
soprattutto spec già note a 1 ora (259 su 328, riga ORIGINI di ops 0468), cioè coppie già passate,
mentre il giro «solo urgenti» a 15 minuti è quasi tutto candidate nuove. Il confronto si fa quindi a
parità di tutto: **100 candidate nuove** (generatore del gate, seme 20261004) sulle **72 monete del piano
di R1**, giudicate dal gate di produzione a 1 ora due volte: sulle candele vere e sulle stesse candele
**rimescolate candela per candela** (ogni candela tiene forma e volume, cambia solo l'ordine: stesso
prezzo d'inizio e di fine, nessuna dipendenza nel tempo). Il rimescolamento a blocchi di un giorno della
proposta è stato scartato prima dei numeri: dentro il giorno terrebbe gli schemi veri. **Regola:** quota
sul caso ≥ metà di quella vera → a 1 ora il gate passa soprattutto rumore (la prossima modifica va nelle
soglie del gate, con R1); ≤ un quinto → il gate filtra il rumore (il problema del paper è altrove); in
mezzo → non si sa; con meno di 10 passate sulle candele vere → non si sa (troppo poche per un rapporto).
**Dove:** `scripts/gate_sul_caso.py`, dentro il lancio di R1 (comando `replay-gate`), dopo R2 e prima delle
unità di R1; solo file locali in `data/replay_gate/g7/1h/`; esito in `replay-gate-esito`. Costo stimato
~20 minuti con 4 worker (misurati ~30 s a unità di 100 candidate in locale su candele finte, 144 unità).
15 minuti si aggiunge solo se serve. **Non cambia:** bot, gate, registro, paper.

### R2. Taratura di R1 a parità di candidate — FATTA il 4 ott: 0 passate su 3.600 → lo 0 di R1 è vero (ops 0485); la scelta del piano è in R1b
R1 ha passato 0 candidate su 16.000 in 2 date recenti (17 e 3 set, ops 0458), mentre il gate vero
nell'ultimo giro ne ha passate 44 su 22.632 (0,19%) da un mix di 92 strategie (39 casuali nuove, 28
mutazioni dei quasi-passaggi, 25 rivalutate; ops 0448/0450) che non divide le 44 per origine: non si sa se
le casuali nuove passano quasi mai anche nel gate vero o se R1 è più severo. Prima di spendere le ~36 ore
di macchina rimaste, una prova sola: le stesse 50 candidate di R1 alla data del 17 set (seme della data)
giudicate dal gate di produzione coi dati di oggi sulle 72 coin operate (3.600 coppie), in una cartella
separata dal piano, senza registro né Firebase. **Regola scritta prima dei numeri:** attese 4-7 passate
se le casuali passassero come la media del giro (0,12-0,19%, ops 0423/0448); con ≥ 3 passate R1 è più
severo del gate (difetto da cercare fra holdout, finestre e dati alla data) e si ferma finché non è
corretto; con 0-1 passate lo 0 di R1 è vero e scatta subito il cambio di piano fissato il 2 ott (più
candidate per data, oppure le strategie che il gate ha già visto passare), senza aspettare le 5 date.
Costo ~20-35 min (stima: 3.600 coppie contro 22.632 in 1 h 56, oppure 72 unità × 109 s / 4 processi) e
un'opzione «giudica queste candidate» in `scripts/replay_gate.py`; non tocca bot, gate né paper.

### R1. Rigiocare il gate nel passato — FERMATA dal proprietario il 4 ott (opzione c, dopo R2): il lancio del 5 ott fa solo la prova sul prezzo casuale (G7) e poi toglie il file «attivo»; il gate torna a 8 giri al giorno. La scelta del gate si legge nel fuori campione del 7 e 14 ott
Invece di aspettare il 7-14 ott per sapere se il gate sceglie strategie con un vantaggio vero, si
rifà il gate a 26 date passate e si guarda come sono andate dopo le promosse contro le bocciate.
Regola da scrivere prima dei numeri: promosse meglio delle bocciate oltre il margine → il gate ha un
vantaggio; differenza + margine sotto 0,10R → il gate sceglie la fortuna; altrimenti non si sa.
**Serve:** il tuo sì (prima una prova piccola, poi completa) e 2 righe nuove nella lista bianca
della VPS da aggiungere a mano. **Attenzione tecnica:** non deve scrivere nel registro vero né
cancellare la cache del gate (si caricano i dati fino a oggi e si tagliano in memoria).

### J2. «Cosa aspetta il sì» in dashboard, senza aggiornarlo a mano — in lavorazione (1 ott)
La macchina legge questo file dopo ogni giro del gate e lo pubblica in Firebase; la dashboard mostra
le voci del gruppo 0 («Aspettano il tuo sì») e il resto del backlog. Una sola fonte, nessuna copia.

### D8. Raccolta dei dati mancanti (punto 4 del 1 ott) — ATTIVA dal riavvio del 1 ott 17:24 («[cattura]» nel log del bot)
Dodici dati nuovi, solo raccolta (nessuna decisione cambia: provato con motore ed executor identici
prima e dopo, `tests/test_dati_parita.py`): versione del codice e impostazioni per trade e per avvio;
promessa del gate congelata all'ingresso; verdetto del trailing alla maniera del gate; cosa fa il
prezzo dopo OGNI uscita; il motore rigiocato sullo stesso segnale; percorso dello stop e armamento del
lock; qualità dell'ingresso (prezzo del segnale, ritardo in R); scarti silenziosi contati; una riga al
giorno per sempre (`giorni/{data}`); regime globale all'ingresso; storia del gate in file locali;
motivo d'uscita nel motore. I punti 11 e 12 (gate) partono da soli al prossimo giro; gli altri col
riavvio del bot. **Resta da fare:** gli scarti silenziosi sono contati ma non simulati (costerebbe una
lettura Firestore per segnale); `data/gate_storia` non ha una pulizia automatica (~1-4,5 MB al
giorno, stima): da aggiungere se il disco lo chiede.

### T2. La curva del vantaggio del segnale — FATTA il 2 ott: «nessun vantaggio misurabile» (ops 0437); la sezione resta nel report `mfe` e si rilegge col crescere dei trade
Prima di toccare i TP, misurare SE e PER QUANTO i segnali delle strategie validate hanno un vantaggio:
sui trade del motore fuori campione, il movimento medio dopo 1, 4, 12 e 24 ore (in mosse tipiche di
24 ore della moneta) contro ingressi a caso sulla stessa moneta negli stessi giorni, con margine. Zero
parametri nuovi, sola lettura, non tocca bot, gate né paper: si può fare subito. Dice dove va messo il
TP (dove la curva smette di salire) o l'uscita a tempo. **Regola da scrivere prima dei numeri:** se a
tutte le durate la differenza dal caso sta dentro il margine, il lavoro sui TP si ferma e il problema
è l'ingresso. Contesto: domanda del proprietario «un trader quant serio come costruisce i TP?» (2 ott)
e revisione critica nel diario; legata a T1 e a R1.

## 2. Dopo le letture del 7-14 ottobre (toccano gate, size o freni)

### P2. Trovate preparando la campagna di gruppo (10 ott) e non fatte
**Perché:** le revisioni avversarie del testo e del guardiano (10 ott) hanno trovato cose che non servono alla
sessione di gruppo o che toccano testi congelati. **Cosa, una per una:**
(1) `lezioni/metodo.md` (congelato fino al Passo 7) consiglia `git log -- research/campagne/<SIMBOLO>/`, che nelle
macchine di sessione (storia limitata) il guardiano ora rifiuta: il rifiuto indica la forma giusta, il testo va
aggiornato al Passo 7; (2) il messaggio di apertura delle campagne singole (`apertura/campagna.md`) ha l'ordine
«committa e poi scrivi la nota» che nel gruppo è stato corretto: da allineare prima di una nuova campagna singola;
(3) il guardiano del coordinamento non segue `bash -o pipefail -c '…'` (il coordinamento non è una sessione di
ricerca, rischio basso); (4) restano programmi che eseguono comandi propri (vim -c, ed, m4, java /dev/stdin) e gli
script, che possono aprire la rete: limite già scritto (sezione 11 del protocollo); (5) proposta della revisione degli
strumenti, non fatta: legare la validazione del gruppo ai soli candidati congelati con un file
`candidati/validazione.json` e la sua impronta nel via libera (oggi lo garantisce la regola, non lo strumento);
(6) strategie fra monete e funding come misura dell'affollamento: escluse o non provate dalla prova di gruppo
(`regole.md`, sezioni 3 e 15), dopo il vault non avranno un periodo chiuso; (7) a 15 minuti la (b) di una moneta su
quattro anni occupa circa 1,1 GB per processo (stima della revisione): a 15m conviene usare 2 processi.
**Non cambia:** nulla per le campagne consegnate.


### P1. Correzioni al protocollo emerse dalle campagne 4.4 (da raccogliere in una versione 4.5)
**Stato (9 ott sera):** versione 4.5 SCRITTA in bozza (`research/PROTOCOLLO.md`, commit 895467e1 → bea507fd: corretta dopo la revisione di tre lettori indipendenti), prova a placebo FATTA (l'esame regge: «netta» per caso 0,41%, p sotto 0,10 in validazione 3,26%; `research/taratura/placebo/risultati.md` sul branch di coordinamento), caricatore unico FATTO (a5dd6863). **Approvata il 9 ott alle 12:06 UTC** (correzione del 9 ott alle 17:35 UTC: in validazione serve anche R medio dopo i costi positivo, per tutti i candidati). Le tre scelte approvate: consegne 4.4 di BTC, ETH e SOL valide; soglia del trasferimento più severa anche per il candidato BTC; delega al coordinamento per aprire le sessioni delle 17.
**Perché (8 ott):** (1) la regola 6 esclude dai ritocchi le varianti che battono le due baseline «perché sono
candidati», ma dalla 4.4 un candidato deve anche avere R medio dopo i costi positivo: una variante che batte il
caso e perde dopo i costi non ha una regola (SOLUSDT si è fermata alle 05:51 UTC per chiederlo; DECISO dal proprietario l'8 ott alle 10:14 UTC: «sì», entra nell'ordine dei ritocchi con il suo t contro la (b)); (2) una campagna
che fa una domanda resta ferma senza che nessuno la veda: 2 ore e 40 perse prima del controllo del coordinamento;
(3) il proprietario chiede se rimettere un tempo minimo di lavoro o allargare il budget (8 ott); (4) ogni
sessione di campagna usa il modello Opus 5.5 con ultracode attivo (richiesta del proprietario, 8 ott: già in
CLAUDE.md, da scrivere nella sezione 9 del protocollo; ultracode si eredita dalla sessione che crea ma non sempre:
l'8 ott alle 05:13 si', fra le 13:24 e le 13:50 UTC no in tre aperture, causa non nota; va controllato dopo ogni
apertura). **Cosa:** scrivere
nella 4.5 la risposta del proprietario al punto 1; controlli del coordinamento ogni ora mentre una campagna lavora,
con la domanda girata al proprietario; la scelta sul punto 3. **Non cambia:** le campagne in corso finiscono con le
regole con cui sono partite, salvo la risposta del proprietario alla domanda di SOLUSDT. **Quando:** prima delle
campagne del Passo 4.
**Analisi dell'8 ott sera (domanda del proprietario: «aprire le altre 17 o rilanciare le 3 con più varianti e più
tempo?»; tre letture indipendenti più una critica avversaria, solo file del principale e del coordinamento):**
consiglio aprire le 17 e NON rilanciare le 3, dopo una giornata di preparazione. Numeri: (a) le 3 monete hanno già
46/53/47 varianti sugli stessi dati di costruzione (rapporto della prova r.33 + 30 a testa); un terzo giro con lo
stesso modello e le stesse fonti ripete idee, e la probabilità di almeno una famiglia «netta» per caso per moneta
sui tre giri è stimata 80-93%; (b) rifare BTC toglie dal vault il suo candidato (r.318-319, r.441: resta solo nel
conteggio m); (c) il vault si apre solo dopo tutte le consegne (r.439): le 17 vanno fatte comunque; (d) il tempo
non è il limite: 6 campagne su 6 in 45-180 minuti, il tempo perso è nei blocchi (SOL 4 h 20 ferma); più tempo a
budget fermo non aggiunge prove; il testo dei «90 minuti» non è in nessuna versione committata (la 4.3, primo
commit 613d552, dice già «Non c'è un tempo minimo»); (e) il budget è una regola uguale per tutte (r.90, r.553):
alzarlo per le 17 obbliga a rifare le 3 e BTC perde il candidato; consiglio 30; (f) il limite vero è la potenza:
un vantaggio vero di 0,15 R arriva al vault circa il 12% delle volte (stima), da qui la campagna di gruppo.
**Preparazione proposta prima delle 17:** 4.5 di solo processo (ritocchi già decisi, controlli orari, ultracode
verificato, frase «l'obiettivo è trovare, non finire» nell'apertura, misure di processo nella consegna: minuti per
idea, spiegazioni concorrenti per idea, candidati da idee nuove separati dai ritocchi); PROVA A PLACEBO sui dati
veri delle monete idonee non di campagna fino al 2023 (segnali di tipo reale spostati nel tempo di uno sfasamento
casuale; soglia scritta prima: «netta» al massimo 3%, p sotto 0,10 al massimo 12%; se fallisce si corregge
«nettamente» per tutte e 20 e si rifanno anche le 3) perché la persistenza fra trade lontani non è coperta (r.504);
il caricatore unico per last e mark price che il rapporto della prova prescrive prima del Passo 4 (r.227-229);
decidere se e quando la campagna di gruppo; prima di «APRI IL VAULT» una soglia di trasferimento proporzionale al
numero di monete di verifica (la regola ammette monete nate nel vault: con 1% per caso, 19% di passaggi casuali su
80 monete, 44% su 150). Monete con poca storia: 1000SHIB, MASK, DYDX, GALA hanno 596-682 giorni di costruzione
contro 1022 di BTC; MATIC ha il vault che finisce il 2024-09-30. Stima dei tempi: circa 1 giorno di preparazione,
2-3 giorni di calendario per le 17 su 3 posti (XRP, DOGE, BNB per prime). Aspetta il sì del proprietario.
**Scenario «solo il candidato BTC dopo le 17» (domanda del proprietario, 8 ott sera; verificato da due controlli
indipendenti sul protocollo e sui numeri):** (1) il vault non si apre da solo: servono le consegne, i test rifatti e
la frase «APRI IL VAULT» (r.439); nessuna regola obbliga ad aprirlo subito, e aprirlo per un solo candidato consuma
il 2024-2026 per sempre, per tutte le monete e le idee future (r.35, r.115). (2) «0 su 17» non distingue «nessun
vantaggio» da «vantaggi piccoli che una moneta sola non mostra» (con R medi di 0,05-0,10 servono 300-500 trade,
capito 7 ott): la campagna di gruppo non è nel protocollo, va scritta come regola nuova PRIMA dei numeri e prima del
vault, dicendo su quali dati costruisce e valida (validazioni intatte delle monete senza candidati, oppure le 80
monete idonee non di campagna); conviene scriverla insieme alla 4.5, prima che le 17 consegnino. (3) BTC nel vault:
passa fra circa 13% e 44% delle volte (stima: fiducia che sia vero 22-52% con la calibrazione di Sellke-Berger per
p 0,048, potenza 0,5-0,75, passaggio per caso 3-10%, anche oltre il 10% con trade a grappoli); il suo p 0,048 non è
«netto» (soglia 0,02275) e passa l'asticella solo perché è l'unico candidato (m ≤ 2). (4) Il trasferimento si fa
comunque (r.454), anche se BTC fallisce; serve una soglia proporzionale alle monete di verifica. (5) Se passa: paper
solo su richiesta, prima un'aggiunta al bot (oggi opera solo coppie del gate, indicatori fino a 1h, posizioni al
massimo 96 barre) e il test di parità; 50 trade a circa 2 al mese (frequenza minima) sono circa 24 mesi, oltre i 12:
STOP, decide il proprietario (r.483). (6) Se fallisce: resta fallito (r.444); si fa il Passo 7 (confronto dei
fallimenti); il protocollo non dice cosa viene dopo e non c'è un secondo periodo chiuso: va deciso prima dei numeri;
intanto resta il solo gate (−0,08R su 279 segnali). (7) Il candidato BTC è fragile anche prima del vault: una prova a
placebo bocciata, una regola d'esame cambiata o un ricalcolo dopo una correzione a src/ possono farlo cadere.

### G8. Una porta nel gate per direzione e mercato: niente long validati solo su mercati in salita
**Perché (8 ott, domanda del proprietario: «con un mercato in discesa apriamo più long che short?»):** BTC
−4,4% dal 5 all'8 ott (candele giornaliere Binance), e ieri il paper ha aperto 31 long e 9 short (ops 0551).
Non è un caso isolato: con il regime ribassista all'apertura il paper ha aperto 60 long e 36 short, con quello
rialzista 35 long e 58 short (ops 0538). La casella più frequente è «long mentre BTC scende»: 79 trade dal
27 set, −0,229R a trade, la peggiore; «short mentre BTC sale» +0,134R su 48 (ops 0538; margine non stampato,
stima a mano ~±0,3). Il 7 ott alle 04:18 12 long aperti in 5 minuti, −5,15 USDT (ops 0538). Il riduttore di
size sui trade controcorrente non mostra effetto (−0,170R toccati contro −0,078, «non si vede ancora»).
Era già previsto da J7 (archivio, 26 set): «se i trade contro il contesto perdono, il passo dopo è una porta
nel gate per direzione × contesto». **Cosa:** il gate giudica ogni coppia anche per direzione e contesto di
BTC (salita / discesa) sulla sua storia, e una coppia opera una direzione solo nel contesto in cui lì regge;
regola e soglie scritte prima dei numeri. **Non cambia:** il paper non si ritocca da solo (sarebbe usarlo come
training set); uscite, size e freni. **Metro:** il fuori campione delle coppie dopo la porta contro quelle di
oggi, con la regola del 30 set. **Quando:** dopo la seconda lettura del 14 ott, se conferma «la prossima
modifica va nel gate»; serve il sì del proprietario. **Seconda lettura fatta il 16 ott (ops 0619): la selezione è CONFERMATA** (motore −0,03R su 566 segnali ±0,09R); ma la ricerca del gate è ferma dal 13 ott (`ops/gate_fermo`): G8 ha senso solo se il proprietario decide di riaccenderla.

### C5. Costi allineati a quelli veri di Binance — SÌ del proprietario il 2 ott, da fare DOPO le letture del 14 ott (letture fatte il 16 ott: SBLOCCATA, da confermare col proprietario perché il gate è fermo e il paper misura gli ordini limite dal 13 ott)
Verifica sul codice e sulle tariffe ufficiali (FAQ Binance Futures, ricontrollata da un secondo
revisore). (1) **Commissioni troppo basse:** il modello usa 0,08% andata e ritorno
(`BACKTEST_COST_PER_TRADE`, `executor.py:178`, `engine.py:616`, `discover_strategies.py:3617`); Binance
USDⓈ-M al livello base fa pagare 0,05% a lato da «taker» = 0,10% (0,09% pagando in BNB). Effetto sul
paper: +4,77 USDT su 222 trade (−79,86 invece di −75,09), ~+0,012R a trade; nel gate PF −0,03/−0,04.
(2) **Funding giusto nel totale (−0,01 USDT), sbagliato nella struttura:** il tasso di ogni scadenza è
trattato come se fosse ogni 8 ore (`costs.py:27-39`), ma molte monete piccole pagano ogni 4 ore e quelle
«tirate» ogni ora (regola Binance dal 2 mag 2025): sottostimato ×2 o ×8 proprio dove pesa. (3) **Stop
senza scivolamento** (già K8): ~2,3 USDT per ogni 0,01% di scivolamento. (4) **Spread** plausibile ma
misurato una volta sola, a mercato calmo, prima dell'8 set. Gate e paper restano allineati fra loro.
**Proposta:** commissioni a 0,10% e funding con la sua scadenza vera, insieme nel bot e nel gate, con
la data scritta. Cambiano i verdetti del gate (le coppie vicine a PF 1,25), quindi **meglio dopo le
letture del 14 ott**, per non spostare il metro a metà misura. Prima: verificare che il `.env` della
VPS non cambi già il valore (campo `versione` dei trade dal 1 ott). Dettaglio nel diario del 2 ott.

### I6. Troppe posizioni nello stesso verso insieme (misura dal 2 ott)
Il 2 ott alle 20:47 10 long aperti in 20 s (ops 0442-0443): in parità il bot apre tutti i segnali
validi, il tetto di 5 è spento, il tetto per direzione è in rischio (3%) e con le puntate ridotte
ammette ~20 posizioni; la correlazione blocca solo chi arriva dopo. Nella simulazione il tetto per
direzione alza il PnL e abbassa il drawdown (ops 0387). **Misura** nel report `trades`, sezione
AFFOLLAMENTO (R per fascia 1-2 / 3-5 / 6+, ondate). **Da decidere dopo le letture:** un tetto sul
NUMERO di posizioni per verso (es. 5) o un tetto per direzione che non si riduca col freno.

### K9. La leva torna a 2x dopo una sola vincita
Con peso > 0,80 una strategia torna a leva piena, e ci si arriva con 1 vinta su 1 (`adaptation.py`,
`risk_manager.py`, `metrics.py`). Il 1 ott XPL e TST erano a 2x. È fortuna amplificata e non passa
dal gate. **Proposta da decidere:** un minimo di trade prima che il peso alzi la leva.

### K10. La soglia del win rate abbassata dal supervisore (seconda parte)
Il supervisore l'ha portata da 0,45 a 0,3966 (`tuning.env`) e non l'ha più rimessa. Primo conteggio
(ops 0403): 7 validate su 208 esistono solo grazie alla soglia bassa e nel paper fanno +0,244R su 11
trade, contro −0,054R su 50 di quelle a ≥ 0,45: nessun segno contro, campione minimo; 129 validate
non hanno il win rate salvato. **Da decidere:** rimetterla a 0,45 o no, col conteggio riletto
(sezione «SOGLIA DEL WIN RATE» del report `trades`).

### G6. Pesare di più i dati recenti anche nella validazione
Oggi la recenza (emivita 180 giorni) pesa solo nella scelta di scala, break-even e keep; i criteri
del gate no, quindi chi entra non cambia. Pesare anche la validazione cambia quali coppie passano:
si decide col tasso di passaggio prima/dopo come metro.

### B8. Le varianti giudicate senza i giorni del paper (seconda metà) — dal 2 ott le varianti dai referti sono SPENTE (DISCOVERY_VARIANTI_REFERTI=false): da riaccendere solo col taglio di pre-registrazione
Le varianti nate dai referti dovrebbero essere giudicate solo sui dati PRIMA del paper che le ha
fatte nascere (pre-registrazione). Il taglio è spento dal 24 set (`DISCOVERY_VARIANTI_TRONCATE=false`)
perché raddoppiava la memoria dei worker e ha ucciso quattro giri. Finché è spento, le figlie si
giudicano anche sulle perdite che le hanno generate. **Si riaccende** quando la memoria lo permette;
finora le varianti promosse sono 0 (ops 0391).

### E4. Strategie quasi gemelle e `min_adx` sulle spec già validate
Le nuove gemelle non entrano più; quelle già validate si stampano a ogni giro (`gemelle_validate`) e
vanno decise (tenerle tutte, una per coin, o nessuna). Resta anche `min_adx` sulle spec esistenti,
che seleziona i casi peggiori (salite verticali vendute short, MUBARAKUSDT 21 set +37%).

### I5. Validate senza la loro promessa nel registro
Molte validate non hanno `last_pf` (e ora si è visto: 129 su 208 senza `last_win_rate`), perché sono
state alleggerite prima della promozione. Per loro deriva e veto di regime non agiscono. Si
riempiono da sole quando ripassano il gate; riempirle prima riaccenderebbe il veto di regime, che è un
freno: per questo dopo le letture.

### D6. Le leve della spesa AI — il 2 ott SPENTE idee AI e autopsia (AI_HYPOTHESES_ENABLED=false): spesa attesa ~0 $; resta aperto solo se si riaccendono
Spesa misurata il 30 set: 2,80 $ in 57 chiamate (idee 55%); con filtro monete e ombra spenti dal 30
sera, stima circa 2,10 $ al giorno. Leve, nessuna fatta: (1) idee e autopsia una volta per giro invece
di due (~−0,95 $/giorno, stima); (2) idee solo al giro completo (~−1,3 $/giorno, ma meno idee);
(3) modello più economico (scelta tua). Prima si legge la riga «ORIGINI» del gate (fatta il 1 ott):
se le idee AI non producono validate, la leva (2) costa poco.

### T1. I take profit non si adattano al singolo trade (verificato il 2 ott) — CONGELATA dalla regola di T2 finché la curva del vantaggio non mostra un vantaggio
Oggi la scala dei TP (multipli di R) è scelta dal gate PER COPPIA e congelata all'apertura
(`bot/main.py:1795`, `:1818`; `executor.py:76-83`); per trade cambia solo il prezzo, perché R dipende
dall'ATR del segnale (`exit_logic.py:132-137`, `strategies/base.py:112`). Il paper propone scale
candidate (`scala_dal_paper`, scala per strategia con ≥ 5 trade: `discover_strategies.py:835-933`),
il gate decide sulla storia. Numeri: 111 coppie su 209 hanno la scala 2/4/6 (primo TP a 2R) mentre
il massimo a favore mediano dei trade è 0,85R e solo il 16% arriva a 1,5R; l'89% dei trade non tocca
nessun TP (`docs/state.md` del 1 ott 23:53 UTC; ops 0394, 0417). Cose non fatte, da valutare dopo le
letture (toccano le uscite): (a) misurare nel paper le 5 coppie con scala dal paper contro le altre;
(b) scegliere scala, pareggio e keep INSIEME, non uno dopo l'altro (`:2082-2117`); (c) cercare anche
le quote 30/30/40, oggi fisse; (d) le esplorative usano sempre la scala globale 1,5/3/5; (e) la scala
globale dal paper mescola i timeframe; (f) multipli scelti all'apertura dalle condizioni del momento
(volatilità, ADX) — solo se passa dal gate: i TP sui livelli del grafico sono già stati smentiti (A5).
**Misura del 2 ott (ops 0419, sezione nuova del report `mfe`)** sulle 7 posizioni aperte: da ingressi
casuali negli ultimi 90 giorni della stessa moneta, entro 96 candele e prima dello stop, il TP3 arriva
0-16% delle volte (CROSS a +23,7%: 4%; ENA a −12,4%: 0%; HUMA a −12,8%: 1%) e il TP2 5-23%; il
massimo a favore mediano in 24 ore va da 1,6% a 5,5%. Nel paper il 1% dei trade prende 2 o 3 gradini.
Il TP3 (40% della posizione) sta spesso oltre quanto la moneta si muove in un giorno: la scala in R
non guarda l'orizzonte di 24 ore. Idea da dare al gate dopo le letture: candidate di scala tarate sul
movimento tipico della moneta nell'orizzonte del trade. **Revisione del 2 ott (domanda «come costruisce i TP un quant serio?»):** i TP vanno misurati sul
movimento della moneta nel tempo del trade, non sullo stop (due «orologi» diversi), e scelti sul
guadagno medio, non sul rapporto rischio/rendimento. Oggi i TP decidono poco: l'89% dei trade non ne
tocca nessuno; decidono lo stop (44% delle uscite, −256,82 USDT) e la protezione del profitto (45%,
+98,61 USDT: `docs/state.md` del 1 ott 23:53 UTC). Attenzione: la protezione si arma a metà del
primo TP (`exit_logic.py:175-188`), quindi spostare il TP1 sposta anche lei. In ordine, dopo le
letture e solo se T2 mostra un vantaggio: (1) scala in «mosse tipiche di 24 ore» (ATR a 1 ora x √24),
UNA PER FAMIGLIA invece che per coppia, 2 candidate scritte prima, convertite in R all'ingresso
(l'executor non cambia), livello di armo della protezione fermo in R; prova contro la scala di oggi
nelle finestre e su date mai viste (R1); si scarta se non vince del 10% in 2 finestre su 3 o se
cambia segno spostando i TP del ±25%; (2) per le strategie di ritorno alla media (~70% dei trade
simulati delle passate, ops 0396) TP sulla media (banda di mezzo fissata all'ingresso), stessa prova.
Rinviate: ricerca congiunta scala/pareggio/keep (3-4 volte il tempo del giro), ricerca delle quote,
trailing «chandelier» per il trend. Nota: le scale ricavate dal paper (`ladder_from_mfe`) imparano
dalle uscite di oggi, che tagliano l'mfe: da togliere quando arriva (1). Note: la riga «0 con almeno 5 trade» del log del gate (ops 0411) conta solo la corsia urgente, non le
strategie con scala propria (11 il 1 ott, ops 0386); il freno di deriva confronta l'mfe con il primo
gradino GLOBALE (1,5R), non con quello della coppia (`drift.py:575-576`).
**4 ott (domanda del proprietario: «abbassare il primo incasso a 0,8R?»).** Risposta: non prima del 14 ott. Numeri a favore: nel modello semplificato le scale strette perdono meno (1/1,5/2,5 −0,35R contro 2/4/6 −0,85R su 264 trade, ops 0471); 58 stop su 111 morti sotto il primo gradino con mfe mediana 0,49R. Contro: senza vantaggio all'ingresso cambia la forma, non il segno; e il gate ha già 0,75/1,25/1,75 fra le candidate e la sceglie per 5 coppie sole, perché sulla storia le scale larghe rendono di più. Fatto: colonna 0,8/1,6/2,4 SOLO MISURA nella tabella del report `mfe` (`SCALE_SOLO_MISURA`); si legge il 7 e il 14 ott. Se regge, la mossa è far decidere al gate coppia per coppia.

## 3. A metà novembre

### G3. Un voto t minimo nel gate
La regola H1 è già decisa (solo la t dell'ultimo esame, soglia 1,5, almeno 80 segnali per gruppo).
A metà novembre: se le t alte rendono più delle basse oltre il margine, si propone la soglia nel gate;
se differenza + margine sta sotto 0,25R, l'idea si chiude.

## 4. Prima dei soldi veri (si fanno dopo il 14 ott, quando si decide di passare a soldi veri)

### C4. Nessuna pausa sugli annunci USA (FOMC, CPI, lavoro)
Il bot tiene le posizioni aperte durante i dati macro. Nessuna fonte gratuita e affidabile del
calendario è stata trovata (FRED vieta l'archiviazione). Va fatto prima dei soldi veri, non prima:
adesso renderebbe il paper diverso dal motore e sporcherebbe le letture.

### K8. Lo stop chiude esattamente al suo prezzo
Motore e paper chiudono lo stop al prezzo esatto, senza scivolamento (`executor.py`). Con soldi veri
non succede. I costi pesano già: 0,08R a trade (ops 0401).

### K5. Il quarto di size agisce poco con stop stretti
Con stop stretti il tetto per posizione taglia comunque, e declassata e attiva rischiano quasi uguale
(es. stop 1,3%: 0,125% contro 0,130%); con stop larghi agisce davvero. Il controllo scrive «size
ridotta» anche quando non lo è.

### K6. Il freno globale ha un'uscita irraggiungibile
Per spegnersi chiede un massimo toccato mediano sopra 1,05R: il paper è a 0,87R, il motore a 1,03R,
un prezzo casuale a 0,81R. Se si accende, di fatto non si spegne più.

### K4. Il paper per ora non si distingue dal caso
Con le nostre uscite, un prezzo casuale dà quasi gli stessi numeri del paper (stop 46% contro 46%,
vinti 54% contro 54%, ops 0401). Non è un lavoro da fare: è la condizione da superare prima dei soldi
veri. Lo diranno le letture.

## 5. Solo se serve

### P29. Spostare la macchina da Hetzner ad AWS — domanda del proprietario del 27 ott 2026; VALUTATA, NON ORA
* **Esito**: per le strategie di oggi non serve. G1 e F5 ribilanciano una volta al giorno o alla settimana con ordini limite che restano
  aperti un'ora, quindi qualche decimo di secondo di ritardo verso Binance non cambia niente. La velocità conterebbe solo per lo scalping,
  che nelle prove 108 e 111 non ha retto (`research/REGISTRO.md`). La macchina usa quasi niente: 0 GB di memoria occupata su 15 (ops 0199).
* **Costo (stime, da verificare sui listini)**: Hetzner da 16 GB costa 12-16 € al mese (listino CX43 prima e dopo l'aumento di giugno 2026,
  fonte Northflank). AWS Lightsail da 4 GB, che basterebbero, costa 24 $ al mese (pagina ufficiale AWS). Una macchina AWS da 16 GB con disco,
  indirizzo pubblico (0,005 $ l'ora, AWS) e traffico costa circa 90-150 $ al mese senza impegno. Attenzione: chi cancella un server Hetzner
  perde il prezzo vecchio, perché gli aumenti del 2026 valgono per gli ordini nuovi e i piani CX sono spesso non ordinabili.
* **Regione**: mai negli Stati Uniti, perché Binance risponde «posizione non consentita» (errore 451). Si sceglie Zurigo o Francoforte, oppure
  Tokyo se un giorno servisse la velocità.
* **28 ottobre, la misura dei secondi** (`research/programma7/SECONDI_BNB.md`): dopo gli annunci di Launchpool il BNB fa due terzi del
  movimento in 5 secondi. È l'unico caso trovato in cui la vicinanza a Binance conterebbe, ma vale poco da solo (11 eventi l'anno).
* **Si rifà se**: (a) si passa ai soldi veri e conta l'affidabilità, ma prima basta accendere i backup di Hetzner; (b) una strategia
  provata ha bisogno di millisecondi; (c) la macchina Hetzner dà problemi (oggi il battito di `ops/heartbeat.md` è regolare).
* **Come si fa**: macchina Ubuntu 24.04, poi `scripts/setup_vps.sh`. A mano vanno copiati `.env`, `ops/allowlist`, `data/paper_*.json` e
  l'accesso a GitHub, mai nel repo. Va aggiornata la lista degli indirizzi delle chiavi del demo, se c'è. Prima si spegne il vecchio, poi si
  accende il nuovo, perché due bot accesi insieme scriverebbero sullo stesso Firebase, sullo stesso repo e sullo stesso demo. Il passaggio non
  si fa fra le 00:00 e le 01:30 UTC e non il lunedì. Dopo si controllano il battito, il log e il primo ribilancio.

### D1. Il registro su più documenti
L'unico rimedio che scala, ma tocca bot, learning, quattro script e la dashboard: farlo di fretta
rischia di perdere settimane di conferme. Oggi c'è spazio per circa 17-18 giorni (stima del 1 ott,
dopo K2): si fa se la riga «ci stanno ancora ~N coppie» del gate scende sotto ~500 (soglia proposta, non decisa).
**11 ott: ~325 coppie** (771 KiB su 879, ops 0586; il 10 ott ~444, ops 0571), sotto i 400 dell'allarme del
controllo giornaliero e sotto i ~500 di qui: proposta al proprietario nel referto settimanale dell'11 ott, non fatta.

## 6. Parcheggiate da te

Restano solo come memoria; si riprendono se lo chiedi.

### H3. Stop giornaliero
Il bot si fermerebbe per il resto del giorno dopo una perdita (es. 3%). Tu: «non voglio limitare la
quantità, voglio trade migliori». Rigioco del 1 ott (ops 0404 paper, 0405 gate): sul paper +2,00 (3%)
e +5,09 (2%) su −81,11; sul portafoglio del gate −11.615 (3%) col drawdown da 11,7% a 20,3%. Sul paper
aiuta solo perché toglie esposizione a un sistema che perde: confermato il parcheggio.

### H4. Freno di serie
Meno size dopo una serie di perdite. Win rate dopo 4 perdite di fila 62,5% su 8 contro 68,2% (ops
0387, t −0,34): nessuna prova che serva. Rigioco del 1 ott: sul paper il migliore (3 perdite del bot
→ metà) +15,62 su −81,11; sul gate −3.957. Confermato il parcheggio.

### B5. Notizie e dati macro
Dati esterni: nessuna fonte gratuita e verificata (vedi C4).

### B6. Storico di open interest e long/short
Gratis ma mai usato; servirebbe come variabile nuova del gate.

### B7. Registrare noi lo storico da oggi
Non è «una riga di codice»: dettaglio nell'archivio.

### P30 — Misura in avanti di HLI (il funding di Hyperliquid al contrario) sulle prime 100 (30 ottobre 2026)

**Fatto il 30 ottobre sera**: aggiunta al conto a tavolino come informazione dal 2 novembre 2026, con le regole scritte prima (`research/programma6/paper/REGOLE.md`, sezione 15; codice in `research/programma6/paper/aggiorna.py`, `funding_hyperliquid` e il blocco HLI). Il funding di Hyperliquid si scarica solo dal 20 ottobre in avanti, quindi la routine del mattino resta veloce.

**Cosa**: aggiungere al conto a tavolino del programma 6 (`research/programma6/paper/aggiorna.py`) la regola HLI sulle prime 100 (long il quinto dove Hyperliquid paga più di Binance nei 7 giorni prima, short il più basso, decisa ogni giorno come G1), come **sola informazione**, con il funding di Hyperliquid letto ogni giorno dall'API pubblica (`research/programma7/settantatreesima.py`).
**Perché**: nella prova 135 vendere dove Hyperliquid paga di più faceva Sharpe −2,38 in ogni anno; il verso al contrario sulle prime 100 fa 1,90 con i costi (prova 137, `research/programma7/RISULTATI_SETTANTACINQUESIMA.md`), ma è nato su quei dati, e sulle monete 101-200 non ha battuto G1 (0,72 contro 0,75). Solo i dati nuovi possono dire se è vero.
**Perché non subito**: serve lo scarico giornaliero da Hyperliquid nel conto a tavolino (lento: circa 60 richieste per moneta la prima volta, poi una al giorno), e il verdetto non arriverebbe prima di molti mesi.
**Cosa ci si aspetta**: se l'effetto è vero, la regola sulle prime 100 resta sopra G1 sulle stesse settimane; se era un caso, torna vicino a zero.

### P31 — Il calcolo settimanale della prova in avanti delle notizie (30 ottobre 2026)

**Cosa**: dal 30 novembre 2026, ogni lunedì, il conto a tavolino della regola «GA2 al contrario» (comprare le monete con tanti articoli per dollaro scambiato, vendere quelle molto scambiate senza notizie) sugli articoli raccolti da `research/notizie/raccolta.py`, come scritto in `research/notizie/REGOLE.md` (sezione 3), accanto a G1 sulle stesse settimane.
**Perché non subito**: servono 28 giorni di articoli prima del primo lunedì.
**27 novembre 2026 (audit del 26 novembre)**: lo script c'è (`research/notizie/prova_avanti.py`, test
`tests/test_notizie_audit.py`). Si lancia il lunedì dopo `research.programma6.paper.aggiorna`. Il 30 novembre dice che non ci sono
settimane finite; il primo numero (settimana dal 30 novembre al 6 dicembre) arriva il 7 dicembre. Riporta il conto con e senza ARK,
HIVE, GENIUS, SATS e APR, accanto a G1 a tavolino a limite e a mercato. Non è ancora una riga di `aggiorna.py`. Dallo stesso audit, non
fatti: (1) `raccolta.nomi()` scrive l'elenco del mese anche se CoinGecko non risponde (con 0 monete lette l'elenco avrebbe solo Bitcoin
ed Ether per un mese): non scriverlo sotto le 900 monete e riprovare al giro dopo; (2) le fonti a una pagina arrivano spesso vuote
(CoinJournal 49 giri, ZyCrypto 16, Bitcoinist 12, quasi sempre alle 04 e alle 06): leggere la seconda pagina, se il sito la ha; (3) le
monete con la sigla diversa fra CoinGecko e Binance (RAYSOL, BEAMX, LUNA2, DODOX) non si abbinano mai: si cambia solo con una nota
datata e il conto con e senza; (4) il tempo della prova in avanti cresce con l'archivio (42,5 s per 12.849 articoli).
**Cosa ci si aspetta**: occhiata a 26 settimane (giugno 2027), verdetto a 52 (novembre 2027).

### P26, aggiunta del 31 ottobre 2026 — il rischio dei settori

G1 resta in media comprata sulle reti principali (+11,5% del capitale netto) e venduta su meme, finanza decentralizzata e «altro» (prova 142, `research/programma7/RISULTATI_OTTANTESIMA.md`); il settore più comprato pesa in media il 20%. Toglierlo (G1 dentro ogni settore) costa mezzo punto di Sharpe (1,49 contro 1,98) senza abbassare la discesa: il rischio è anche una parte del guadagno. Con i soldi veri vuol dire che un rialzo forte delle meme o della finanza decentralizzata contro le reti principali pesa su G1 tutto insieme.

### P26, aggiunta del 30 ottobre 2026 — il rischio della borsa

Il 29 ottobre 2026 sera Binance ha subito un furto di circa 6,3 miliardi di dollari («il più grande della storia delle crypto»), secondo i titoli raccolti il 30 ottobre da Cointelegraph, CoinDesk e Decrypt (`research/notizie/archivio/2026-10-30.jsonl.gz`); Binance dice di aver messo da parte 6,34 miliardi per coprire le perdite. Per i soldi veri vale il rischio di tenere tutto il capitale su una sola borsa: da valutare con il proprietario prima di partire (quanto lasciare sul conto, prelievi regolari).


### P26, aggiunta del 1° novembre 2026 — la revisione con le skill (`research/programma7/REVISIONE_SKILL_G1.md`)

Prima dei soldi veri, se il proprietario li chiede: (1) lo Sharpe corretto di G1 oggi è **0,86** (non 0,94: valore vecchio), lo deve accettare lui; (2) il margine incrociato impostato e controllato dal codice (oggi il demo imposta solo la leva 5), esposizione non oltre il 200%; (3) un interruttore che **chiude** tutte le posizioni, uno stop sulla perdita del conto (per esempio −20% o −30%), il confronto ogni giorno fra le posizioni vere e i pesi; (4) almeno 10 monete per lato e un tetto per moneta, da rimisurare sul passato (la prova 61 col solo tetto del 10% alzava la discesa); (5) gli eventi solo sul demo finché N3 non torna positivo sugli eventi nuovi (dal 1° luglio 2025 −2,30% a evento su 213); (6) poco capitale all'inizio, prelievi regolari (rischio della borsa).

### P26, aggiunta del 6 novembre 2026 — il capitale: 250 euro (prova 148)

Il proprietario, 6 novembre 2026: «voglio partire con 250 euro». Sono 280 USDT (cambio 1,1209). Prova 148
(`research/programma7/RISULTATI_OTTANTASEIESIMA.md`): con i minimi veri di Binance, G1 come lo esegue il bot oggi fa sul passato Sharpe
1,90 contro 1,98 senza minimi, ogni anno positivo; **il bot non va toccato** per i minimi. Bordo intorno ai 220 USDT (200 USDT: 1,66).
Con 250 euro niente operazioni a eventi (il 5% del conto è sotto il minimo del Bitcoin). Restano da fare prima dei soldi veri:
* la richiesta esplicita, ripetuta e consapevole del proprietario, con lo Sharpe corretto 0,86 accettato da lui;
* il codice per il conto vero: oggi il bot parla solo con il demo, per costruzione;
* le chiavi del conto vero, solo sulla macchina, senza il permesso di prelievo;
* la verifica che il suo conto Binance possa usare i future.
* **i problemi bassi rimasti del demo** (revisione del 7 novembre 2026, `reviews/reports/2026-11-07-correzione-32.md`): 36, se la
  lettura degli ordini fallisce e non ci sono posizioni, il demo scrive «vuoto» senza annullare l'ordine rimasto; 37, un timeout
  di rete sulla sola lettura degli ordini ferma ancora le chiusure da fermo; 38, l'allarme degli ordini bloccati non si spegne a
  blocco finito; più i Medi e i Bassi 10-24 del primo avvio (429 e 418 con attese crescenti, età della decisione di G1, pesi
  controllati prima di Binance, avvisi sul telefono). Da fare prima del codice del conto vero, con revisione.
* **una versione fissata per il conto vero** (domanda del revisore del 7 novembre 2026): il servizio del bot ha `Restart=always`
  (`docs/hetzner_setup.md:117`) e la macchina scarica il branch ogni minuto, quindi dopo un crash il bot riparte con l'ultimo codice
  spinto, anche non approvato. Per il demo il rischio è piccolo; per i soldi veri il bot deve girare da una versione fissata (un
  tag di rilascio che si sposta solo con l'ok del proprietario), non dalla punta del branch.
* **risposte del proprietario del 7 novembre 2026**: il paper lo decide la sessione principale; niente vault per data; branch
  principale; commissioni e scarto di prezzo delle prove confermati. Le chiavi del conto vero di Binance **non sono limitate
  all'indirizzo della macchina** (da fare prima dei soldi veri: limite all'indirizzo della macchina e niente prelievi). Le regole
  di Firebase: il proprietario non le ha mai toccate (da controllare nella console e pubblicare con il suo identificativo).
* **la revisione completa del percorso degli ordini** (live-path-reviewer, primo avvio del 7 novembre 2026,
  `reviews/reports/2026-11-07-primo-avvio.md`): REQUEST CHANGES; per il demo con soldi finti niente di bloccante, **per il conto
  vero vanno chiusi tutti i 9 problemi Alti**: un ordine a mercato rimandato due volte dopo un errore a metà ribilancio (posizione
  doppia); pulsante e stop sul conto che aspettano fino a 30 minuti dopo un errore e uno stop guardato solo ogni ora; chiudi tutto
  che non garantisce il conto vuoto; un «riparti» rimasto vero che riaccende il demo subito dopo lo stop; `DRY_RUN` letto in modo che
  un valore sbagliato vale falso; tre problemi del vecchio ramo reale dell'esecutore (oggi spento); la parità col backtest (sotto).
  Più 11 Medi e 4 Bassi. Le decisioni per il proprietario sono nel rapporto (stop per posizione, soglia −35%, limiti di G1 come
  costanti con test, vecchio ramo reale da togliere o tenere, «riparti» con un clic).
* **la parità col backtest che spegne i fermi** (trovato dal revisore degli ordini il 7 novembre 2026,
  `reviews/reports/2026-11-07-limiti-leva-perdita-giornaliera.md`, problema 4): `BACKTEST_PARITY=true` (`bot/config.py:672`) spegne
  tutti gli interruttori (`bot/risk/circuit_breakers.py:50-52`) e il tetto delle posizioni (`bot/main.py:1741`), e niente ne vieta
  l'uso fuori dal paper: il codice del conto vero deve rifiutare l'avvio con `DRY_RUN` falso e la parità accesa (da far rivedere a
  live-path-reviewer, ok del proprietario).
* **il primo ingresso alla mezzanotte** (il proprietario, 7 novembre 2026: «si parto con gli acquisti puliti a mezzanotte»): il conto vero
  parte senza posizioni e compra e vende tutto al ribilancio delle 00:00 UTC (ordini limite per un'ora, poi a mercato); se il codice si
  accende durante il giorno, aspetta la mezzanotte dopo e non copia a metà giornata le posizioni del paper. Il demo oggi, acceso a metà
  giornata, ribilancia subito: è quello che il 6 novembre, nel passaggio da 5.000 a 280, è costato circa 11 USDT.

Prima, il demo con un capitale di 280 USDT: **fatto il 6 novembre** (il proprietario: «le chiavi di binance future reali le hai già, si posso usare future binance da svizzera, spegni eventi»): `ops/demo_binance_capitale` con 280, eventi spenti sul demo (`ops/demo_binance_eventi_acceso` tolto; il paper degli eventi resta acceso), filtri severi come quelli veri. Le chiavi del conto vero sono sulla macchina (dice il proprietario): non si leggono e non si usano finché non chiede i soldi veri in modo esplicito.

### P32. Gli eventi delle monete nuove (prova 32) da rifare con il codice corretto — trovata l'11 novembre 2026 (riesame della prova 113)
**Perché:** il riesame della prova 113 (backtest-auditor, `audits/reports/2026-11-11-PROVA113_N3G.md`) ha trovato che il file degli
eventi della prova 32 (`eventi_N3B.csv`, 21 ottobre) è di prima della correzione della lettura oraria del 25 ottobre: 605 dei 613
eventi sono giusti, ma **19 eventi sono spariti senza dirlo** (fra cui ICP, OP, APT, FET, AR, MINA, STX, NMR, PENDLE, SEI; 3 sono
monete distribuite gratis). La voce P27, che ha chiuso le prove toccate da quella correzione, non elencava la 32. Rifatta per
informazione: 632 eventi, +4,26% per evento, p 0,0020 (prima +4,29%, p 0,0017): il verdetto della 32 non cambia; la 113 resta bocciata
(p 0,0268 contro 0,01). **Cosa:** rifare `eventi_N3B.csv` con il codice di oggi; aggiornare le righe 32 e 113 del registro; rifare la 33
e gli script del programma 7 che leggono quel file (`terza.py`, `nona.py`, `ventottesima.py`, `ventinovesima.py`, `conto_unico.py`);
togliere dagli eventi i contratti che non sono monete (due confermati, PAYP e QNTX, circa 20 sospetti: serve l'elenco ufficiale dei
tipi di contratto, chiedibile alla macchina). Insieme: controllare la parità fra N3 nel bot (giorno di quotazione da `onboardDate`,
filtro sul tipo del sottostante) e nella ricerca (prima candela, elenco degli esclusi), e registrare la misura in avanti delle monete
distribuite gratis promessa il 27 ottobre e mai registrata. **Metro:** il numero di eventi e il rendimento per evento prima e dopo.
**Fatta in gran parte il 12 novembre 2026**: `eventi_N3B.csv` rifatto (632 eventi, uguale al riesame), prova 32 +4,26% per evento con
p 0,0020 (resta valida), 113 p 0,0268 (resta bocciata), 33 N3 a portafoglio Sharpe 0,64 (era 0,62), F5 + N3 1,49 (era 1,45), nona p
0,0258, ventottesima e ventinovesima con esiti invariati, conto unico (G1 più eventi) Sharpe 2,83 (era 2,82). **Restano**: l'elenco
ufficiale dei tipi di contratto (24 eventi del 2026 su 87 sono contratti su azioni confermati o sospetti), `programma9/quarta.py` e
`programma6/quarantacinquesima.py` da rifare, `CONTO_UNICO.md` e `RISULTATI_CINQUANTUNESIMA.md` con testo scritto a mano da aggiornare,
la parità N3 bot-ricerca, la misura in avanti delle monete gratis (chiusa il 27 novembre 2026, senza numeri: `programma6/paper/REGOLE.md`, sezione 19).
**12 novembre, i tipi ufficiali** (`exchangeInfo` di Binance, `underlyingType` e `underlyingSubType`): fra gli 87 eventi delle monete
nuove del 2026, **38 sono contratti su azioni o fondi** (non 24 come stimato dai nomi), nessuno nell'elenco degli esclusi; nel pannello
ci sono 72 contratti che non sono monete, ma **nessuno è mai entrato fra le 100 di G1** (la ricerca di G1 non è toccata). Gli eventi
del 2026 rendono −0,31% a evento con tutti e −0,80% con le sole monete. Il bot filtra già con il tipo del sottostante; la ricerca deve
fare lo stesso (non toccando `research/programma6/esclusi.py`, che il bot importa: sarebbe una modifica del percorso degli ordini).

### P33. L'estratto di sola lettura dal conto demo e l'ordine «solo nel libro» — trovata il 12 novembre 2026 (revisione di G1 e confronto)
**Perché:** la revisione di G1 (`audits/reports/2026-11-12-G1_CONTO_VERO.md`, problema 1) e il confronto del 12 novembre
(`gate2/reports/2026-11-12-G1-funding-commissioni.md`) dicono che l'esame di G1 a 280 USDT passa solo se gli ordini limite pagano la
commissione bassa (Sharpe corretto 0,81; tutto a mercato 0,77), e che sul demo non lo sappiamo: l'8 novembre la commissione media
stimata è circa 0,038% del valore scambiato. Il funding del demo è il 70% di quello del paper in 4 giorni, senza una causa dimostrata.
**Cosa:** (1) un comando di sola lettura per la macchina che scrive, per i giorni chiesti, le esecuzioni del demo con valore,
commissione e chi ha tolto liquidità (`/fapi/v1/userTrades`), gli incassi di funding per moneta e regolamento (`/fapi/v1/income`), la
commissione del conto (`/fapi/v1/commissionRate`) e i pesi voluti del paper di G1 per giorno; (2) valutare l'ordine limite «solo nel
libro» (non eseguibile subito a commissione piena) con la misura di quanti ordini restano non eseguiti. Tutte e due toccano il percorso
degli ordini: live-path-reviewer, poi l'ok del proprietario per il riavvio. **Metro:** la quota del valore scambiato a commissione
bassa, prima e dopo; il funding del demo contro il paper, moneta per moneta.
**Stato al 13 novembre:** il punto (1) è fatto per le esecuzioni, il funding e la commissione del demo (`sezione_demo_esecuzioni` di
`scripts/state_snapshot.py`, commit 3566bd4, attivo senza riavvio). Mancano i **pesi e i prezzi mark per moneta del paper di G1** e le
esecuzioni per moneta del demo per giorni passati: le voci 10 e 11 del piano di G1 (`research/programma7/misure_g1/voce10_rapporto.md`,
`voce11_rapporto.md`) si fermano lì (la finestra del 29 ottobre: 1 punto su 1,65 non spiegato; l'8 novembre: il recupero del paper
dalle 20:09). Serve una lettura di sola lettura del diario di `/portafoglio/f5g1` per i giorni chiesti, da aggiungere alla lista
bianca della macchina: live-path-reviewer prima del commit.
**17 novembre**: il confronto del funding regolamento per regolamento è nello stato (d5c6708). Il demo incassa meno perché il conto
demo ha un funding suo (molte meno monete a 4 ore del mercato vero, dove sono 49 su 67): il funding del demo non rappresenta il conto
vero. Da fare: leggere dalla macchina gli intervalli del funding del demo (`demo-fapi` `/fapi/v1/fundingInfo`, pubblico; da qui errore
451) per confermarlo; nel confronto settimanale il funding si giudica contro il mercato vero, non contro il demo.
**17 novembre, 12:30**: confermato senza la lettura dalla macchina, dagli incassi del demo stesso: agli orari diversi da 00, 08 e 16
il demo riceve il funding su 15-20 monete per regolamento, il paper su 52-54 (`MIGLIORARE_G1.md`, diario). Resta aperto solo il punto (2),
l'ordine «solo nel libro»: dal 12 al 17 novembre il 34% del valore paga la commissione piena (0,0273% medio).
**17 novembre, 16:30**: il punto (2) vale al massimo circa 0,9 punti l'anno (0,0025% del conto al giorno, stima dai numeri del
12-17 novembre, `MIGLIORARE_G1.md`), prima degli ordini che non si eseguono: non si fa ora; si riguarda con i 13 giorni a regime (21
novembre) o sul conto vero.

### P34. Il mazzo dello Sharpe corretto si ferma alla prova 102, e il residuo delle parità dentro M7 — trovata il 12 novembre 2026 (riesami 55 e 96)
**Perché:** i riesami del 12 novembre (`audits/reports/2026-11-12-RIESAME_PROVA55.md`, `2026-11-12-RIESAME_PROVA96.md`) dicono che
il mazzo delle serie usato dallo Sharpe corretto (`research/programma6/asticella.py`, `serie_programma7` e dintorni, righe 211-235)
si ferma alla prova 102: le prove dopo, compresa la 96 a eventi, non ci sono, quindi i numeri corretti di oggi sono un po' troppo alti.
E il residuo delle parità del funding (corretto dalla prova 57) è ancora dentro gli ingredienti di M7 (`quattordicesima.py:69,132`):
arrotondandoli cambia il 17,6% delle previsioni, e M7 è dentro la miscela F5 + M7 + K2 misurata a tavolino.
**Cosa:** una funzione unica per l'esame (famiglie) con il mazzo completo e aggiornato a ogni prova; poi rifare il numero corretto di
G1, della miscela e delle prove recenti con il mazzo completo. M7 con le parità corrette come prova nuova, nel conto, prima di toccare
la misura a tavolino. **Metro:** quante serie nel mazzo; quanto cambia lo Sharpe corretto di G1 (oggi 0,86) e della miscela (0,89).
**Stato al 12 novembre, sera**: mazzo completato (`research/programma6/MAZZO_ASTICELLA.md`, test `tests/test_asticella_mazzo.py`):
63 prove in più, da 137 a 267 serie, da 80 a 165 famiglie; soglie e formule invariate. Sharpe corretto per famiglie prima → dopo: G1
0,867 → 0,769 (a 280 USDT 0,814 → 0,698); F5 + M7 + K2 0,890 → 0,822; C3 0,752 → 0,646; prova 152 calcolata come G1 0,744 / 0,685 /
0,732 (i numeri 0,88 / 0,84 / 0,87 scritti nella prova usavano `corretto_rivisto`, che conta solo le prove fino alla 48). Restano: la
verifica indipendente del mazzo (backtest-auditor), la domanda di metodo per il proprietario (le prove fatte **dopo** che G1 è stata
trovata, alla prova 57, devono abbassarne il numero?), il residuo delle parità dentro M7, e `corretto_rivisto` da allineare.
**Dopo la revisione del mazzo** (`audits/reports/2026-11-12-MAZZO_ASTICELLA.md`, FAIL con tre punti) e le correzioni: varianti senza
serie come gruppi a sé (`ASTICELLA.md:31-32`), prove 81 e 82 con il loro filtro, conferme 50 e 106 fuori, nuova funzione dell'esame
`asticella.corretto_famiglie` (mazzo completo; `corretto_rivisto` resta per i riesami «fino alla prova N»). Al taglio 0,5, 191
famiglie: G1 **0,755** (280 USDT 0,682), miscela F5 + M7 + K2 **0,812** (0,797 senza lo spostamento della settimana della 110, 0,731
al taglio 0,7: è sulla soglia), C3 0,632, prova 152 0,729 / 0,669 / 0,717. G1 contando le prove fino alla 57: 0,945; più le sue
varianti: 0,947. Decisione di metodo al proprietario.
**13 novembre, sera**: il test del mazzo (`tests/test_asticella_mazzo.py`) falliva dal commit dei risultati della prova 154: le
prove 153-155 non erano nel mazzo. Aggiunte (`asticella.py`: 154 e 155 con le serie settimanali A e B, 153 senza serie con lo
Sharpe del suo `esame.json`). Al taglio 0,5: 194 famiglie (erano 191); G1 **0,757** (280 USDT 0,685), F5 + M7 + K2 0,813 (al 19
ottobre 0,818), C3 0,634: i numeri quasi non cambiano. **Regola pratica**: a ogni prova nuova, nello stesso commit dei risultati,
si aggiungono le sue serie al mazzo e si lancia questo test.
**15 novembre, sera: le serie a incasso quasi fisso falsano il mazzo.** Le prove 157 e 161 (funding coperto) hanno uno Sharpe
settimanale di 3,5-3,9 gonfiato dalle settimane legate fra loro (correlazione con la settimana prima 0,76, revisione della 161,
`audits/reports/2026-11-15-PROVA161.md`, problema Alto 1; a scala d'anno circa 0,9-1,0). Entrando nel mazzo alzano la dispersione
degli Sharpe e abbassano lo Sharpe corretto di tutte le prove, senza che le prove siano cambiate: G1 da **0,756** (senza 157, 159 e
161) a **0,596** (mazzo del 15 novembre sera), la miscela F5 + M7 + K2 da 0,817 a 0,705 (misura della sessione principale con le
misure delle candidate di `mazzo_asticella.candidate()`). **Proposta, da decidere con il proprietario** (cambia il modo di contare
approvato l'11 novembre): nel mazzo, per ogni serie, lo Sharpe corretto per le settimane legate (Lo, «The statistics of Sharpe
ratios», Financial Analysts Journal 2002) al posto di quello semplice; finché non si decide, i numeri corretti dal 15 novembre si
scrivono con e senza le serie a incasso quasi fisso.

### P35. Le serie salvate di G1, G11 e G1 neutra non coincidono con quelle rifatte oggi, e la F5 del mazzo è quella vecchia — trovata il 22 novembre 2026 (prova 168)
* **Cosa**: rifacendo G1, G11 e G1 neutra con il codice di oggi, le spese cambiano in 140 settimane su 300 (di norma meno di un decimo di
  punto) e il netto dell'ultima settimana (28 settembre 2026) fino a 0,73-0,91 punti; G1 rifatta +54,4% l'anno contro +54,1%, Sharpe 1,98
  contro 1,97, ordini 117.037 contro 117.045 (`research/programma7/RISULTATI_CENTOSESTA.md`, `risultati_centosesta/rifatte.json`). La
  causa non è stata trovata. In più il mazzo dello Sharpe corretto (`research/programma6/asticella.py`) contiene ancora la F5 della prova 24
  di prima della correzione del funding del 23 ottobre (`programma6/CONTROLLO_PARITA.md`).
* **Perché non subito**: le differenze sono piccole e non cambiano nessun esito; trovare la causa chiede di confrontare i due codici
  settimana per settimana.
* **Cosa ci si aspetta**: una riga che spiega la differenza (dati aggiornati dell'archivio o una modifica del motore) e, se serve, le serie
  del mazzo rifatte; lo Sharpe corretto di G1 e delle miscele potrebbe muoversi di qualche centesimo.
* **23 novembre 2026, P34 in parte chiusa dal proprietario** («Sì scrivilo», `docs/decisioni_del_proprietario.md`): lo sconto per le
  prove si applica una volta sola, quando una strategia viene scelta (G1: prova 57, 0,945); dopo conta la conferma in avanti. Resta
  aperta la parte tecnica (la correzione per le settimane legate delle serie a incasso quasi fisso, e la F5 vecchia nel mazzo, P35).
* **27 novembre 2026 (audit del 26 novembre, esame-7)**: la parte del mazzo pesa al massimo 0,001 e si può chiudere, ma le serie vecchie
  (di prima della correzione delle parità del 23 ottobre) sono quattro, non solo F5: 24 F5, K2, F5+M7+K2 e 56 F9 (`asticella.py:82`, `:85-86`,
  `:205`). Le versioni corrette sono in `research/programma6/risultati_controllo_parita/`: sostituirle per pulizia.
* **27 novembre 2026, fatta la funzione unica dell'esame** (`research/programma6/asticella.esame`, test `tests/test_esame_unico.py`): scrive
  accanto al verdetto in vigore i numeri con e senza le serie a incasso quasi fisso (regola del 15 novembre), con la V simmetrica e con il t
  robusto. Corretti i dati del mazzo (151 e 153 B con le loro settimane, G10, vuoti della 149): in V 154, deviazione 0,6891, ogni candidata
  circa −0,03. La decisione sul metodo resta al proprietario. Esame-7 non fatto: le quattro serie vecchie restano nel mazzo (effetto al
  massimo 0,0003). Tabella: `research/programma6/ESAME_NUMERI_2026-11-27.md`.

### P36. Prima di accendere il conto vero (su F5 dal 25 novembre, su G1 a 250 USDT dal 28 novembre, di nuovo su F5 a 1.000 USDT dal 3 dicembre) — trovata il 25 novembre 2026 (revisioni `reviews/reports/2026-11-25-conto-vero-F5*.md`)
* **Cosa**: il conto vero esegue F5 (commit del 25 novembre, approvato per il commit, spento). Prima dell'approvazione per l'accensione:
  il 183 (testi «G1» rimasti: allarmi dei pesi `demo_binance.py:139` e `:934`, tre righe del log, il titolo in `scripts/state_snapshot.py`,
  il piano `docs/conto_vero.md`, `/conto_vero/versione` senza la strategia); il 180 (pesi fermi 7 giorni, limiti controllati solo il lunedì:
  misurare il peso massimo per moneta di F5 sul passato con la deriva della settimana, oggi c'è solo quello di G1, 47,8%); il 181 (un blocco
  sopra il lunedì salta la settimana); le decisioni per il proprietario delle revisioni (età di 194 ore, nessuno stop per posizione, F5 mai
  su un demo) e i vecchi 54 (ii), 70, 78.
* **Perché non subito**: il conto vero è spento e i soldi veri si accendono solo quando il proprietario lo chiede.
* **27 novembre 2026, revisione del revisore delle prove** (`audits/reports/2026-11-27-F5_CONTO_VERO.md`): **FAIL per F5 a 280-300 USDT,
  PASS tecnico a 1.000 USDT**. La strategia in sé è pulita (rifatta identica, Sharpe 1,88, nessun dato del futuro, paper del bot uguale alla
  ricerca in 307 lunedì su 307). Ma con i minimi veri di Binance (`bot/portafoglio/filtri_conto_vero.json`) a 280 USDT il conto rifiuterebbe
  il 61% delle variazioni: Sharpe 1,40-1,57, 2026 fra −5% e +1% l'anno, discesa −32/−33%; a 1.000 USDT 1,69-1,93, ogni anno positivo. In più
  il bot non chiude le posizioni rimaste sotto il minimo (`demo_binance.py:280` e `:1420`, anche quelle che Binance accetterebbe come «solo
  riduzione»): a 280 USDT circa 7 per lunedì, e una sola (TUT, +1.049% in una settimana nell'agosto 2026) costa il 13,8% del conto. Lo stesso
  salto c'è sul demo di G1 a 1.000 USDT (da misurare quanto pesa). Prima di accendere: una prova con le regole scritte prima su F5 a 280 e
  300 USDT (filtri di oggi, partenza vuota di lunedì, limiti con margini, chiusure come il bot e «solo riduzione»); la correzione delle
  chiusure sotto il minimo (percorso degli ordini: live-path-reviewer, poi l'ok del proprietario al riavvio); le decisioni del proprietario
  (quale N per l'esame: 24 → 0,96, 56 → 0,90, oggi → 0,51; la taglia, oggi il codice si ferma a 300; lo stop a −35%; i limiti fissi).
* **27 novembre 2026, correzioni del bot dell'audit** (commit `16c5712`, `reviews/reports/2026-11-27-bot-bis.md`, APPROVE con condizioni):
  prima di accendere il conto vero vanno corretti anche 211 (il «telefono» scritto nell'allarme prima che l'invio riesca), 213 (l'inversione
  su una moneta che si può solo ridurre resta aperta nel verso sbagliato), 219 (un 429 di Binance che dura ore non arriva mai al telefono)
  e 220 (il monitor applica «uno all'ora» per nodo, il bot per tipo di avviso). Aperti anche 217 (i rami delle letture di ogni ora crescono
  senza pulizia, circa 62 MB l'anno, stima) e 221 (il test del 215 risulta saltato invece che fallito se si toglie il controllo di `CI`).
  Per il riavvio servono quattro letture che lo «stato» non fa: `/commands/bot_state` (atteso «emergency»), `/commands/kill_switch`
  (atteso falso), `/positions` e `/ordini_limite` (attesi vuoti): una voce nuova di sola lettura nello stato, da far rivedere, oppure la
  console di Firebase del proprietario.
* **28 novembre 2026, conto vero su G1** (`reviews/reports/2026-11-28-conto-vero-G1.md` e `-bis.md`): commit approvato; per l'accensione
  restano 54 (ii) Alto, 70 Medio, 78, 271-273, 275 (testi in testa a `demo_binance.py`), 217 e 221 Bassi, le cose del proprietario di
  `docs/conto_vero.md` e le verifiche vere (lettura del saldo, rifare S1b, S2b, S4 e `mutazioni2.py`, revisione nuova). Da vedere sul demo alla
  prima mezzanotte dopo il riavvio: se Binance accetta la chiusura «solo riduzione» sotto i 5 USDT (`-4164` fra i rifiutati).
* **28 novembre 2026, il conto vero torna a G1 e il capitale si legge da Binance** (decisioni del proprietario del 28 novembre): nel
  codice (non ancora committato né rivisto) G1 al posto di F5 (file del paper di G1, 26 ore, testi, `/conto_vero/versione` con la
  strategia, il giro subito dopo il paper di G1), il capitale = il saldo USDT del portafoglio dei future a ogni fase nuova (al massimo
  300; il file diventa un limite più basso facoltativo; un prelievo fa ripartire da zero alla decisione dopo), le chiusure sotto il
  minimo con «solo riduzione» (Alto 2 dell'audit di F5), 211, 213, 219, 220 e 183. **Restano**: la revisione di live-path-reviewer e
  l'ok del proprietario al riavvio; i testi «F5» della dashboard (`ComandiContoVero.tsx`: «la prossima decisione di F5 (il lunedì)»;
  `strategie.ts`: «F5 sul conto vero»), non toccati (area della dashboard); 217 e 221; che Binance accetti la «solo riduzione» sotto
  i 5 USDT (da leggere sul demo alla prima mezzanotte dopo il riavvio); un caso raro da decidere: un prelievo e poi uno stop prima
  della decisione (la fase nuova del prelievo parte con il saldo che resta e il pavimento si rifà su quello); i punti 180 e 181 erano
  di F5 (pesi fermi 7 giorni, blocco sopra il lunedì) e con G1 contano meno, da richiudere nella revisione.

* **3 dicembre 2026, di nuovo F5 con un tetto di 1.000 USDT** (decisione del proprietario; revisione
  `reviews/reports/2026-12-03-conto-vero-F5-1000.md`: APPROVE per il commit, REQUEST CHANGES per l'accensione). Da fare prima di accendere:
  C281 (le lettere sì o no di `docs/conto_vero.md` parlano ancora di G1, 300, 600, 26 ore); C283 (dopo un prelievo lo stop guarda il
  valore del bot fino al lunedì: 600 prelevati e 300 di perdita lasciano 100 veri, il bot ne vede 700); C285 (nessun capitale minimo:
  con circa 250 USDT il bot eseguirebbe F5 alla taglia bocciata dalla revisione delle prove); 180, 181 e 182 riaperti (pesi fermi fino a
  7 giorni, una moneta fino al 44,8%, la settimana saltata); C282 e C284 (testi rimasti e un test del prelievo con il ciclo del lunedì);
  la revisione delle prove di F5 a 1.000 con le chiusure «solo riduzione» e il capitale dal saldo (backtest-auditor); il margine di
  mantenimento delle monete di F5 a 2.000 USDT di posizioni; F5 non è mai passata da un conto demo. Consiglio del revisore: un test che
  leghi i testi della dashboard a `STRATEGIA` e `CAPITALE_MASSIMO` (terza volta che restano indietro).
* **3 dicembre 2026, più tardi: nessun tetto e i versamenti** (il proprietario: «non esiste un massimo il conto vero userà sempre il
  valore presente su Binance future per USDT»; revisione `reviews/reports/2026-12-03-conto-vero-senza-tetto.md`, secondo giro: APPROVE
  per il commit, REQUEST CHANGES per l'accensione). Da fare prima di accendere: **C287 per il prelievo (Alto)**: un prelievo fa una fase
  nuova che rimette il massimo dello stop al capitale nuovo (10 USDT prelevati spostano lo stop da 845 a 578,5; c'è dal 28 novembre):
  togliere il prelevato da capitale, capitale di partenza e massimo senza chiudere, come il versamento; **C293 (Medio)**: il versato si
  calcola dal saldo meno capitale più redditi letti, quindi comprende i redditi non ancora letti, che poi si contano due volte (un
  prelievo falso il lunedì dopo): prendere il versato dalle righe TRANSFER e niente versamento se l'ultima lettura dei redditi è fallita;
  C295 (lo stato mostra lo stop di prima fino a 59 minuti), C296 (la dashboard conta il versamento come guadagno del giorno), C297 (con il
  file più alto del saldo il versamento si ignora in silenzio), C289 (sopra 1.000 USDT F5 non è mai stata misurata), C290-C292 in parte.
  Da chiedere al proprietario: i premi di Binance entrano nel saldo USDT (e quindi come versamento)?
  Terzo giro della stessa revisione (APPROVE per il commit, sezione «Terzo giro»): C287 per il prelievo e C293 chiusi (lo stop dopo
  un prelievo portato avanti in proporzione; il versato dai movimenti letti). Nuovi, per l'accensione: C298 (Medio: la stima del
  prelevato si scrive alla prima lettura e non si aggiorna; un secondo prelievo nella stessa settimana non conta; con i redditi in
  errore una perdita non letta diventa «prelevato»: misurarlo alla decisione, con i redditi in errore rimandare o prelevato 0); C299
  (Medio: con un prelievo in attesa e un numero nuovo più basso nel file la fase resta «prelievo» e porta lo stop su quel capitale:
  portarlo avanti solo se il file non è cambiato); C300 (Medio, scelta: il versamento aggiunge in soldi, il prelievo riduce in
  proporzione; una regola sola nei due versi); il pavimento del «riparti» che scende dopo un prelievo di guadagni (W14); C301-C303 Bassi.
  Quarto giro (4 dicembre, sezione «Quarto giro» dello stesso rapporto): chiusi C298 (il prelevato misurato alla decisione), C299 (il
  file vince sul prelievo), C300 (versamenti e prelievi in proporzione, scelta della sessione). Il **capitale minimo** (C285) è stato tolto
  dal commit: la prima versione (500 USDT come blocco duro) bloccava anche la fase nuova del prelievo (C304, Alto: con le posizioni aperte
  e un prelievo che porta il saldo sotto il minimo, nessuna chiusura per settimane e lo stop a −90% del rimasto). Da rifare: con una fase in
  corso la fase nuova del prelievo chiude tutto come oggi; dopo le chiusure, se il capitale è sotto il minimo, niente ribilancio e conto
  vuoto con l'allarme; il minimo come blocco duro solo senza posizioni del bot; il valore (500) è da far scegliere al proprietario. Medi
  nuovi: C305 (la quota del versamento si calcola sul valore senza gli utili non realizzati: con 200 di utili non realizzati e 1.000
  versati lo stop scatta subito; usare il valore con gli utili non realizzati), C306 (il minimo deve guardare il capitale della fase, non
  il saldo, se il file è più basso), C307 (con i redditi in errore alla decisione il prelevato diventa zero e un prelievo vero fa
  scattare lo stop: rimandare il giro degli ordini con i redditi in errore). Basso C308.
  Quinto giro (5 dicembre, sezione «Quinto giro» dello stesso rapporto): il minimo rifatto (500 USDT, da confermare dal proprietario) con
  C305, C306 e C307 chiusi; C309 (Alto: una chiusura rifiutata alla fase sotto il minimo restava aperta per settimane con l'allarme
  «vuoto») e C310 (con il file del capitale il conto restava vuoto per sempre anche dopo un versamento) corretti con le prove Z7, Z8 e Z9.
  **Aperti (Medi, non fermano il commit)**: C311 (il minimo guarda il capitale della fase, non il valore: dopo un «riparti» a 480 USDT o
  con le perdite a 490 F5 lavora sotto 500, fino al pavimento dello stop; decidere se il minimo deve guardare anche il valore), C312 (con i
  redditi illeggibili a lungo la fase del prelievo aspetta senza limite, con le posizioni della fase vecchia e lo stop sul valore del bot:
  serve un limite, per esempio il lunedì dopo; controllare se `/fapi/v1/income` accetta una finestra più lunga di 7 giorni). **Basso**:
  C313 (testi, prove e test del quinto giro).
  Sesto giro (5 dicembre): C314 (Alto, il resto di C309: con il rifiuto e la lettura dopo fallita il controllo non tornava più) corretto
  con la controprova del revisore (rifiuto segnato o lettura fallita = chiudi tutto) e la prova Z7d. **Bassi aperti**: C315 (il ramo «solo
  ordini aperti, nessuna posizione» senza test; il riavvio del bot nei secondi fra le chiusure e il controllo, Z7f: una chiave «da
  verificare» scritta da `parti_da_zero` e tolta solo dopo una lettura vuota lo coprirebbe), C316 (dopo questo fermo `/conto_vero/stato`
  può dire «acceso» circa una volta su 60, Z7g; il secondo passo del «riparti» sulla dashboard promette di riaprire le posizioni, ma
  sotto il minimo il conto resta vuoto). **Scelta per il proprietario**: dopo una chiusura rifiutata sotto il minimo il conto si ferma e
  aspetta il suo «riparti» (anche se la posizione si chiude al secondo tentativo); l'altra strada è richiudere a ogni giro senza fermarsi.
  Settimo giro (5 dicembre): **APPROVE** su C314. Basso nuovo C317: i test non separano i due inneschi (rifiuto segnato e lettura fallita);
  serve un test con un `ReadTimeout` sulla lettura senza rifiuti, perché se un giorno le eccezioni si riducono al solo `RuntimeError` C314
  tornerebbe per gli errori di rete senza che cada niente.
  6 dicembre, la copia dei filtri del conto vero riletta (identica, 522 su 522; APPROVE, `reviews/reports/2026-12-06-filtri-veri-riletti.md`):
  Bassi C318 (la fonte contiene anche la data vecchia: se la costante tornasse al 6 novembre test_16 passerebbe, la ferma solo la guardia)
  e C319 (la costante dice 6 dicembre, il listino è del 5; il listino scaricato non è salvato nel repository). Entra con il prossimo riavvio.
  6 dicembre, domanda aperta del quinto giro su C312 chiusa con la documentazione ufficiale di Binance (GET /fapi/v1/income, pagina
  «Get Income History»): senza date restituisce gli ultimi 7 giorni, ma con startTime ed endTime **non c'è un limite all'intervallo**; lo
  storico copre **solo gli ultimi tre mesi**; al massimo 1.000 righe per risposta, peso 30. Quindi una macchina ferma pochi giorni non
  blocca la lettura dei redditi; il limite vero di C312 resta un errore di rete che dura (e una macchina ferma oltre tre mesi).
* **Ricerca, 6 dicembre (prova 178)**: nel codice della prova 158 (`novantaseiesima.py`) e in `capitale_finale.py` il G1 con lo stop riparte
  di **venerdì** e non del lunedì scritto nelle regole (si conta l'indice del giorno, non la data): ripartenze 2024-01-12, 2024-01-19 e
  2026-08-14. Tocca solo i 3 stop di G1 a 300-400% e i numeri dati al proprietario il 6 dicembre; non corretto, riprodotto nella 178 per la
  parità. Da correggere se si rifanno le serie di G1 con lo stop. (Il bot non c'entra: lo stop del demo e del conto vero ha la sua regola.)
* **7 dicembre, tutte le strategie al 300%** (APPROVE, `reviews/reports/2026-12-07-trecento.md`): **C320 (Medio, per l'accensione del
  conto vero)**: un'apertura rifiutata per margine resta fuori fino alla decisione dopo (per F5 una settimana) e il resto a mercato vede
  solo gli ordini piazzati; il demo non lo mostra (dietro i 1.000 ci sono circa 5.446 USDT veri: garanzia reale intorno al 12%). Bassi:
  C321 (commenti ancora al 200% in `conto_vero.py:145` e `demo_binance.py:16-17`), C322 (chiuso con il test di guardia del 300%), C323
  (la prova a secco pubblica i pesi senza il moltiplicatore; nella fotografia dello stato la colonna «senza le monete mancanti» dei
  giorni prima del passaggio risulta 1,5 volte troppo grande). Prima dell'accensione: F5 al 300% non rispetta il criterio scritto del
  conto vero (stop 3 volte contro 2, probabilità 0,67, garanzia oltre il 100% per 9 ore nella prova 174): da riconfermare dal proprietario.
* **7 dicembre, C320 corretto** (APPROVE, `reviews/reports/2026-12-07-c320.md`): un'apertura rifiutata per margine va a mercato dopo
  l'ora, una volta sola. Restano per l'accensione: **C324 (Medio)** i resti partono in ordine alfabetico, quindi la riprova può arrivare
  prima delle riduzioni che liberano garanzia e venire rifiutata di nuovo (correzione: mandare le riprove per ultime); Bassi C325 (se il
  -2019 viene dalla chiamata della leva la leva non è impostata: `and s in leve`), C326 (allarme e conteggi contano la riprova come
  rifiuto e come ordine limite), C327 (test mancanti: secondo rifiuto, conto vero, blocco nell'ora).
* **8 dicembre, C324-C326 corretti e C327 in parte** (APPROVE, `reviews/reports/2026-12-08-c324-c327.md`): le riprove partono per
  ultime, solo se la leva è impostata, e entrano nell'allarme solo se rifiutate di nuovo; il registro `ordini` conta solo gli ordini
  limite (campo nuovo `riprove_a_mercato_dopo_l_ora`). Entrano con il prossimo riavvio (ok del proprietario). **Bassi aperti**: resto di
  C326 (`ordini_in_attesa` e `ordini_in_corso` contano ancora le riprove: la dashboard mostra un ordine limite in più); resto di C327
  (test della riprova sul conto vero e del blocco nell'ora); **C328** (chi legge `rifiutati` conta una riprova riuscita come moneta che il
  demo non ha avuto: `state_snapshot.py:1021-1032`, `:745-750`, `:1514-1521`, dashboard `Dettagli.tsx:70` e `:97`, `SchedaStrategia.tsx:27-28`;
  solo le misure, non gli ordini); **C329** (due casi rari in cui la riprova sparisce senza allarme: all'ora la moneta non ha più filtri o
  prezzo, `demo_binance.py:2061`; sul conto vero con un blocco nell'ora restano solo `ordini_vietati` e `scaduti_senza_mercato`). Da
  chiudere prima dell'accensione insieme a C311 e C312.
* **8 dicembre, revisione di F5 al 300% per il conto vero** (`audits/reports/2026-12-08-F5_300_CONTO_VERO.md`): PASS tecnico dei
  numeri, nessun Bloccante. **Alti, tutti decisioni o informazioni per il proprietario**: (1) il 300% non passa le regole scritte prima
  (0,68 contro 0,80, 3 stop contro 2); (2) il risultato dipende dalla ripartenza dopo lo stop: dal 2021 +6.337% ripartendo dopo 3 giorni,
  +3.849% dopo 28, +3,8% mai; il 27% delle partenze di un anno al 300% tocca lo stop (al 200%: 0%); se lo stop scatta prima che il conto
  salga, il «riparti» è rifiutato finché non si apre una fase nuova (circa 650 su 1.000); (3) i limiti contati «al tocco»: da 1.000
  USDT dal 2021 103.931 al tocco, 86.674 tutto a mercato, 72.488 solo oltre lo 0,05% (misurare la quota vera a limite sul demo al 300%);
  (4) concentrazione: una moneta fino al 65,6% del conto il lunedì (72,7% in settimana), un +55% di quella sola porta allo stop. Medi:
  margine delle aperture del lunedì che non basta in 3 lunedì su 308; stop sul filo (con la leva ±10-20% diventano 0-5); entrata alle
  00:00 contro le 00:05-00:25 del bot (circa −0,05 di Sharpe); nessun dato in avanti al 300% prima del 14 dicembre. Per
  live-path-reviewer: ordini del lunedì in ordine alfabetico (`demo_binance.py:1815`), pavimento e «riparti» (`demo_binance.py:295-309`),
  lunedì saltato dopo un blocco (`conto_vero.py:1172`, `:1182`), commento «200%» in `conto_vero.py:145`.

### P38. I dati della ricerca ricostruiti dopo il cambio di contenitore — trovata l'8 dicembre 2026
* `research/data` (17 GB, fuori da git) è sparito con il cambio di contenitore dell'8 dicembre. Ricostruiti: candele giornaliere e funding
  di tutti i perpetui, pannello (685 contratti), candele a 1 ora dai file mensili di 376 monete; il programma 5 riscarica i minuti dal
  giugno 2025. **Mancano**: le barre a 1 ora fatte dai minuti del programma 6 (`research/data/p6`), le candele a 1 ora di 32 monete
  entrate fra le 30 più scambiate (FTT, LOOM, RARE e quotazioni recenti: prova 182), i dati delle prove vecchie (OKX, descrizioni).
  **Effetto misurato**: la prova 183 ricalcola F5 al 300% a +6337% contro +6298% della 174, con 433 monete-settimana senza candele su
  15.173 (nella 174: 0) e 573 variazioni a limite senza candele (nella 174: 25); stessi stop, stessa sostanza. Da fare quando serve una
  prova sulle ore: riscaricare le 32 monete e rifare le barre dai minuti; e mettere `research/data` al riparo (una copia fuori dal
  contenitore, da decidere con il proprietario se costa).

### P52. Il secondo conto demo e F5 con la tendenza e il tetto nel paper: i punti aperti della revisione del 20 dicembre 2026 (`reviews/reports/2026-12-20-secondo-demo.md`)
Approvato al secondo giro (C414 Alto chiuso: con il conto non vuoto o con le chiavi di un altro conto il secondo demo non manda ordini). Condizioni fuori dal
codice: `ops/demo_binance_2_acceso` entra nel repository solo con l'ok del proprietario al riavvio, e lui conferma che il secondo conto demo è un conto diverso
dal primo. **C416 (Medio)**: il secondo demo non si vede da nessuna parte (non è nel monitor `scripts/monitor.py`, né nello «stato», né in dashboard; le regole di
Firebase non hanno i suoi comandi): se le chiavi mancano non lo sa nessuno. **20 dicembre, sera: in dashboard c'è** (la scheda fra gli ordini veri, la
pagina Dettagli con i pesi di `/paper_f5tb`, gli allarmi e il fermo nella riga in cima; richiesta del proprietario «mettila nella dashboard
immediatamente»); restano i pulsanti «chiudi tutto» e «riparti» (servono le regole di Firebase per `/commands/demo_binance_2_*`, da pubblicare
a mano, e il revisore del percorso degli ordini) e il monitor. **20 dicembre, sera: i pulsanti ci sono** («Chiudi tutto», «Riparti» e, da fermo
dopo lo stop, «Tieni fermo»; revisione `reviews/reports/2026-12-20-pulsanti-secondo-demo.md`, APPROVE, C428-C432 chiusi); funzionano quando il
proprietario pubblica `firebase/database.rules.json` dalla console (fino ad allora «permesso negato»; il file `ops/demo_binance_2_chiudi_tutto`
funziona già). Domanda aperta del revisore: le regole pubblicate sono ancora quelle del 12 novembre, senza i blocchi del primo demo? Il monitor: fatto il
23 dicembre (`scripts/monitor.py`, C416: il fermo e gli allarmi del secondo demo arrivano al telefono anche con il bot fermo).
Terzo controllo (APPROVE): C434 corretto (il testo della conferma da bloccato); **C433 (Basso)**: la scheda decide «sotto il 65%» con il valore
scritto allo stop, il bot con quello letto al «riparti» (e con «minore o uguale»): in una finestra stretta la scheda può dire «riparte da solo» e il
bot rifiutare; i testi scrivono sempre la condizione, quindi non dicono il falso. **21 dicembre: le regole pubblicate dal proprietario funzionano** («Prova i pulsanti»: G1 demo, secondo demo e «chiudi tutto» del conto vero accettati da Firebase); la domanda sulle regole del 12 novembre è chiusa. Bassi: C415 il primo giro dopo un riavvio prima del lunedì dura circa 11,5 minuti;
C417 due avvisi la domenica con testi su G1; C418 il blocco 418 non è condiviso fra i due demo; C419 test (mutazioni vive); C420 se alla prima accensione il conto
è vuoto e poi G1 compra sullo stesso conto il secondo non se ne accorge; C421 con lo stato perso e Firebase muto al riavvio niente stop né pulsante finché
Firebase non risponde; C422 da bloccato due letture ogni 30 secondi e il «chiudi tutto» vale solo a conto vuoto. Dal primo giro: la ripartenza dopo lo stop non
è quella della prova (C352); gli stop di sabato e domenica nella prova ripartono una settimana dopo.

### P53. Gli ordini limite di F5 il lunedì costano più del mercato (22 dicembre 2026)
Lunedì 21 dicembre 71,78 dollari contro 16,30 a mercato (0,46% del conto), il 14 dicembre 29,76 contro 18,18; dall'inizio 122,92 contro 96,62
(`research/miglioramenti/misure_f5/controllo_codice_22dic.md`, gate2 A19). Per G1 e G1 neutra i limite convengono. Da misurare su tutti i lunedì prima di
proporre F5 a mercato (tocca il percorso degli ordini: revisore e ok del proprietario). Da capire anche la moneta venduta in più di F5 nel bot il 21 dicembre (51
contro 50) e il buco di G1 contro la ricerca (gate2 A26), misurando alle stesse ore.
**Misurato lo stesso giorno** (tutte le righe «ordini limite» dei registri in `ops/results/`): F5 6 lunedì, 114,04 dollari contro 65,77 a mercato, ma peggio in 2
lunedì su 6 (14 e 21 dicembre) e meglio negli altri 4; G1 41 notti 72,94 contro 125,49; G11 41 notti 121,48 contro 176,14; G1 neutra 40 notti 91,12 contro 120,38. In tutto i
limite hanno risparmiato circa 88 dollari su 128 giri, e perdono in 23. **Non si cambia**: sei lunedì sono pochi e la perdita viene da un giorno solo; si riguarda ogni lunedì.
**Dal 2021 a oggi** (il proprietario, 22 dicembre; `research/miglioramenti/misure_f5/f5_limite_o_mercato.py`, 311 lunedì fino al 14 dicembre 2026, 19.469 ordini, al 300%):
aspettando 30,0% del conto in tutto (5,0% l'anno), a mercato 44,3% (7,4%); aspettare conviene in 269 lunedì su 311 e in ogni anno (nel 2026 quasi pari: 6,0% contro 6,3%); il
saldo finale comprando subito sarebbe il 13% più basso. **Più di metà della spesa (16,7 punti su 30) viene dal 2% degli ordini che non si eseguono**, che a mercato subito sarebbero
costati 0,7: idea 296 (smettere di aspettare quando il prezzo scappa oltre una soglia).
**Gate2 A26 per G1, misurato alle stesse ore** (`settimana_g1_controllo.py`): dall'8 al 20 dicembre il bot sta 1,7 punti sotto la ricerca, quasi tutti l'8, il 9 e il 14 dicembre (i giorni con
tanti cambi); negli altri giorni le differenze sono piccole e si compensano. Ipotesi: i 9-14 minuti fra la mezzanotte e l'acquisto → prova 292.
**22 dicembre, chiuso**: prova 290 (smettere di aspettare) no; prova 292 no: su quattro anni i minuti non costano a F5, e a F5 con la tendenza e il tetto 0,6 punti l'anno al minuto 15 (saldo −3% in
quattro anni). I 1,7 punti di G1 in tredici giorni sono quindi compatibili con il caso; si riguardano a ogni confronto settimanale, misurando da ribilancio a ribilancio.

### P54. Il secondo demo non è una copia fedele del suo paper: mancano 4 monete su 25 (22 dicembre 2026)
Sul conto demo di Binance non ci sono FF, PIEVERSE, MMT ed EVAA: insieme il 12% dei pesi di F5 con la tendenza questa settimana (FF e PIEVERSE da sole un quinto del lato venduto). Il 22 dicembre alle
16:21 UTC il secondo demo è a −5,20%, il suo paper a −2,96%: 2,2 punti di differenza in un giorno e mezzo. Per il 4 gennaio si guarda il **paper** per il risultato e il demo solo per gli ordini;
nel riepilogo del lunedì i due numeri vanno scritti con questa nota. **Risposta alla domanda A24 (23 dicembre)**: le sette monete che mancano sul demo (BTW, ELSA, EVAA, FF, LIT, MMT, PIEVERSE)
**esistono sul Binance vero**: il paper sceglie solo fra i perpetui in scambio nell'elenco di `fapi.binance.com` (`f5.py`, righe 231-235), e i file giornalieri di Binance del 21 dicembre ci sono per
tutte e sette (`data.binance.vision`). Pesano l'11,3% di F5 e il 12,5% di F5 con la tendenza. Resta una sola incertezza: un limite del singolo conto (paese, tipo di contratto), che si vede solo con la
chiave del conto vero, in sola lettura, prima dell'accensione.

### P59. Le candele a un'ora dei contratti rilanciati contengono anche quelle del contratto vecchio (23 dicembre 2026)
Trovato dalla verifica della prova 298: `esecuzione.ore_di`, per la colonna nuova di un contratto rilanciato, restituisce anche le ore di prima del rilancio. Nella 298 riguarda una moneta sola (tagliata nel
programma della prova). I rilanci nel pannello sono 5; le prove che leggono le ore solo nei giorni in cui la moneta è nell'universo non ne risentono. Da controllare con un test prima di correggere il lettore
comune, perché lo usano molte prove.

### P58. Le strategie non sono confrontate proprio alla pari (domanda del proprietario del 23 dicembre 2026)
Controllato sul codice e sulle serie della tabella «Mese per mese»: capitale sempre quello del giorno (prodotto dei giorni uguale al capitale scritto, scarto 1e-14) e, dopo uno stop, ripartenza con quello rimasto
(tutti gli stop riletti). Restano queste differenze: (a) **lo stop** è controllato al minuto per la famiglia di F5, a ogni ora per G1, G1 con la tendenza e G11, a fine giornata per G1 neutra (mai scattato, ma la
discesa di fine giornata arriva a −34,8%: guardato ogni ora scatterebbe), mai per gli eventi e per i conti virtuali del bot; per F5 passare dall'ora al minuto cambia il saldo del 2021-2024 di −3%, quindi
poco; (b) **dopo uno stop** la prova riparte sempre, il bot no: non riparte da solo se il conto resta sotto il 65% del capitale di partenza (nel passato non è mai successo, ma succede se il −35% arriva
subito dopo l'accensione); (c) **nel paper** il 300% vale dall'8 dicembre (F5 dal 14) e le partenze sono di giorni diversi: alla pari si confronta solo **dal 21 dicembre 2026**. Da fare per il 4 gennaio: il
riepilogo di lunedì 28 con tutte le strategie dal 21 dicembre, stessa partenza e stesso 300%; G1 neutra con lo stop orario se serve alla scelta.

### P57. L'esame taglia le serie al 5 ottobre 2026 (23 dicembre 2026)
`research/programma6/asticella.py`, `periodo`: le settimane dopo il 5 ottobre 2026 non entrano nell'esame. Per le prove solo in avanti (la 291, dal 28 dicembre 2026) l'esame oggi non vedrebbe niente: va
sistemato prima delle 26 settimane, con un parametro per le serie in avanti, senza cambiare il conto delle prove già giudicate.

### P56. L'interesse aperto «di fine giornata» era spesso quello di inizio giornata, dal 2024 (23 dicembre 2026)
Trovato dalla verifica della prova 294. L'archivio di Binance pubblica i file delle posizioni con le righe in disordine (campione alla fonte: 1 file su 36 nel 2022-2023, 20 su 20 nel 2024), e
`research/programma6/scarico_metrics.py` prendeva l'ultima riga: un valore vecchio fino a 24 ore, **mai del futuro**. Corretto, con un test; i riassunti si rifanno con `rifai_metrics`.
**Chi lo usa**: il segnale K1 (prove di K1 del programma 6 e 7, con la sua riga nel conto a tavolino), le prove 11, 14 e 218, il programma 9; la 185 e la 242 hanno un lettore loro, la 260 usa solo i rapporti medi. **Non** lo usa nessuna strategia del bot (G1, G1 neutra, G11, F5,
le versioni con la tendenza: solo funding e prezzi). **Ricontrollo fatto il 23 dicembre** (`research/programma6/ricontrollo_oi.py`, solo fino al 2024): **nessun verdetto cambia**. Sharpe dal 2022, serie salvata allora → rifatta oggi: K1 0,71 → 0,67, K2 1,08 → 1,07, M7
1,11 → 1,36, la miscela F5 + M7 + K2 1,72 → 1,83 (F5 da sola 1,77 → 1,67: non usa l'interesse aperto, quindi una parte delle differenze viene dal pannello corretto a novembre, non da questo errore).
La 218 sul dato corretto: tutte e tre le varianti in perdita (−17%, −51% e −46%), resta no. I dati del 2025-2026 si rifanno per il conto a tavolino (K1, K2 e la miscela), che si aggiorna da solo la mattina dopo.

### P55. Prima di accendere F5 con la tendenza sul conto vero (revisione del 23 dicembre 2026, `reviews/reports/2026-12-23-tendenza-conto-vero.md`)
Pronta e spenta in `conto_vero.STRATEGIE`; si accende cambiando `STRATEGIA`, con un'altra revisione, l'approvazione del proprietario dalla dashboard e il riavvio. **Fatti il 23 dicembre**: C440 (il
messaggio del monitor per i conti che ripartono da soli), C441 (la dashboard mostra la strategia prima di approvare), parte di C444; la misura dei minimi di Binance con la strategia esatta
(`research/miglioramenti/misure_f5/f5tb_minimi.py`, 2021-2024: con 1.000 USDT il saldo finale è 1,01 volte quello senza minimi, con 650 dopo uno stop 1,02, con 500 0,98; ordini saltati 6-8%). **Fatti il 24 dicembre** (revisione APPROVE,
`reviews/reports/2026-12-24-controlli-conto-vero.md`; si caricano al prossimo riavvio approvato): C445 (limite per moneta 51% per la tendenza e il secondo demo, 90% per F5), C443 (una decisione mai eseguita non passa
alla settimana dopo), C446 (la conferma in dashboard ricontrolla), i test della catena del lunedì (C444). **Restano**:
* **C442** (Basso, lasciato apposta): un riavvio il lunedì fra la decisione di F5 e quella dei filtri fa riscaricare tutto tre volte prima del conto vero: basta non riavviare il lunedì fra le 00:00 e le 01:15 UTC;
* **C447** (Basso): «non è mai stata eseguita» è falso dopo una moneta in margine separato o uno stato perso, meglio «non risulta eseguita»; due test (fase nuova con la settimana finita, «Chiudi tutto» senza strategia);
* **C448** (Basso, c'era già): sbloccando la domenica alle 23:57 parte la decisione che sta per scadere e quella nuova slitta alle 00:57; viene da «la settimana non si salta mai», proposta del revisore: lasciare così;
* solo se si sceglie la tendenza: il commit di `STRATEGIA` con 11 test (nome, file e limite), `docs/conto_vero.md` (dice 90% per tutte) e la testata di `conto_vero.py`, poi una revisione. Con F5 `STRATEGIA` non cambia.
  In tutti e due i casi: riavvio, approvazione della versione dalla dashboard, interruttori;
* con le chiavi del secondo demo mancanti nessun allarme (resto di C416).
**La data**: il 4 gennaio 2027 è un lunedì; per comprare quel lunedì tutto va acceso entro domenica 3 gennaio sera, altrimenti il primo acquisto è l'11.

### P61. Conto vero: quello che resta dopo le tre revisioni del 25 dicembre 2026 (`reviews/reports/2026-12-25-conto-vero-medi.md`)
Con F5 il codice è pronto: resta la revisione finale del commit da approvare. Non fatti, con il motivo:
* **C461** (Medio, solo se si accende il riavvio da solo): la guardia deve scrivere lo stato prima di riavviare, riavviare solo un servizio attivo, e l'interruttore deve stare in `/etc/trading-ops/`. Oggi è spento.
* **C457** (Basso): un ordine tolto dal libro da Binance durante un blocco non conta come «non finito» (meglio confrontare posizioni e obiettivi); dopo uno stop con ripartenza il riconto può riportare il massimo di
  prima (verso prudente). **C462** (Basso): mentre l'agente esegue una richiesta lunga la guardia non gira, l'avviso può tardare fino a 25 minuti.
* **Prove da fare dopo il riavvio**: la guardia con un fermo vero del bot; la chiave di GitHub «rifiutata per permesso» (`connectivity.yml` a mano); sul demo «solo riduzione» sotto i 5 USDT e quota degli ordini limite eseguiti al 300%.
* Voci chiuse: 14 del primo avvio, 180, 181, C281, C283, C311, C312, C352, C353, C371, C372, C373, C449, C450, C452, C454, C455, C458-C460. Aperto Alto 54 (ii) e C456 finché il proprietario non fa i passi 2 e 3 della sua lista.

### P63. Dalla revisione della prova 302 (26 dicembre 2026)
* **Le prove che scompongono o ritoccano una strategia già scelta** chiedono un composto più alto dell'originale, ma non quanto è grande l'errore della differenza: la 302 passava quel punto per una settimana sola. Dalla prossima, le regole scrivono la
  differenza in logaritmo con il suo errore, e sotto un errore si dice «pari» (scritto in `research/programma7/METODO.md`). Le soglie dell'esame non cambiano.
* **I rapporti del revisore dividono i risultati del periodo chiuso** per lato, moneta e clima (per esempio quello della 278), e li legge anche chi scrive idee nuove: da mettere in un file a parte, che lo scout e i ricercatori non leggono.
* **Se si volesse la tendenza solo sulle comprate nel paper del bot**: manca la scelta del lato in `_ConTendenza`, una classe del paper con interruttore e stato, il giro in `bot/main.py`, la dashboard e i test. Non fatto: contro il filtro sui due lati
  nessun numero ragionevole di settimane direbbe quale è meglio (circa 4.700 per un t di 2); si misura a tavolino.

### P62. Il bot si riavvia da solo verso le 06:10 UTC (trovato il 25 dicembre 2026)
Il 25 dicembre il servizio è ripartito due volte alle 06:08 (`ops/results/0878`, commit caricato `4aa030746`) senza una richiesta nel canale, come il 18 dicembre alle 06:10 (`0846`): la domanda aperta al proprietario su quel riavvio
ha quasi di sicuro questa risposta. Causa probabile, non provata: gli aggiornamenti automatici di sicurezza del sistema (di solito fra le 06:00 e le 07:00), che riavviano i servizi delle librerie aggiornate. Oggi non fa danni (posizioni e stato
restano), ma carica l'ultimo codice del branch senza l'ok del proprietario, e sul conto vero fermerebbe gli ordini nuovi finché la versione non è riapprovata. **Prima dell'accensione**: confermare la causa sulla macchina ed escludere
`trading-bot` dai riavvii automatici (un comando del proprietario), oppure caricare all'avvio solo la versione approvata.

### P60. Le candele orarie di 17 monete mancavano fino al 24 dicembre 2026
La verifica della prova 299 ha scaricato 272 file orari che mancavano (17 monete, 2021-2024). Prima le ore di 77 monete-settimana di F5 (0,54% del peso) non c'erano e lo stop di conto le leggeva dalle giornaliere.
Con i file completi il conto di F5 cambia dello 0,08% alla fine e fino a 5 punti in un giorno (`programma7/RISULTATI_TRECENTESIMA.md`): nessun verdetto dipende da questo, ma i confronti «identico alla base salvata» delle
prove nuove falliscono. Da fare: rifare una volta sola le serie base salvate (`base_F5` della 257, `confronto_T1s_F5` della 289) e i mesi della dashboard, e controllare che nessun verdetto cambi. Rinviato a dopo il 4 gennaio:
non cambia la scelta. **30 dicembre** (prova 323, `research/insieme/RISULTATI_323.md`): F5 con la tendenza e il tetto al 30%, rifatta con le candele di oggi, finisce il 2021-2024 al **7,9% in meno** della serie salvata (quella in dashboard);
senza i file arrivati dopo il 24 dicembre è identica. Le altre otto strategie restano entro lo 0,9%. Rende il rifacimento più utile, sempre insieme a P71 e P72.

### P51. Vercel ha fermato le pubblicazioni della dashboard per 24 ore (19 dicembre 2026)
Il commit 6814326 (le tre strategie nuove del paper nella dashboard) ha lo stato di Vercel «Deployment rate limited — retry in 24 hours» (20:56 UTC);
l'ultima pubblicazione riuscita è b7f205a (20:13 UTC). Il piano gratuito ha un tetto di pubblicazioni al giorno, e il branch riceve decine di push al
giorno (ricerca, risposte della macchina ogni ora): anche quelle saltate da `ignoreCommand` (`dashboard/vercel.json`) possono contare. Da fare: il 20
dicembre dopo le 21:00 UTC controllare che una pubblicazione nuova parta (un push che tocca `dashboard/`, o «Redeploy» dal pannello di Vercel); poi
valutare come ridurre i push che arrivano a Vercel (per esempio pubblicare solo da un branch della dashboard, o meno merge con le risposte della macchina).
**20 dicembre, 06:55 UTC**: pubblicata (e3a42ed); il blocco era già finito. I commit che non toccano `dashboard/` sono «Canceled by Ignored Build Step»
(contano comunque fra le pubblicazioni del giorno? da capire se il blocco torna).
**24 dicembre, 08:15 UTC: il blocco è tornato** («Deployment rate limited — retry in 24 hours» dalle 08:15; ultima pubblicazione riuscita 3c99f7d alle 06:05). Ogni spinta conta, anche quelle che non toccano `dashboard/`: in
24 ore circa 110 salvataggi sul ramo, solo 23 con `dashboard/`. **Proposta (serve l'ok del proprietario, tocca la regola «un solo branch» e un passo suo su Vercel)**: un ramo `dashboard` che GitHub aggiorna da solo soltanto
quando cambia `dashboard/`; su Vercel, Settings → Git → Production Branch = `dashboard`; in `dashboard/vercel.json` le pubblicazioni spente sul ramo di lavoro (`git.deploymentEnabled`). Le pubblicazioni scendono a circa 20 al giorno.
Dopo: leggere i giorni del paper delle azioni direttamente dal repository, senza una pubblicazione al giorno.
**30 dicembre, 11:17 UTC: terzo blocco**, proprio sul commit che toglie gli ordini sotto il prezzo dalla dashboard (322c289). Causa: più di 100 salvataggi in 24 ore fra le due sessioni e la macchina (la ricerca di oggi ne ha fatti circa 35 da sola); contano anche quelli che non toccano `dashboard/`.
Da oggi: la sessione crypto raccoglie i salvataggi e li manda in gruppo (uno per prova finita, non uno per passaggio). Rimedio vero, serve un passo del proprietario: su Vercel un indirizzo di pubblicazione («Deploy Hook») salvato come segreto di GitHub, e un lavoro di GitHub che lo chiama solo quando cambia
`dashboard/`; poi si spengono le pubblicazioni automatiche (`vercel.json`, `git.deploymentEnabled`).
**31 dicembre, 06:59 UTC, chiuso dal proprietario**: «No, lasciamo un ramo solo». Tolti il lavoro di GitHub e lo script preparati il 30. Resta quello che già funziona: i salvataggi si mandano in gruppo e la prima pubblicazione accettata porta online tutto (`dashboard/strumenti/da_pubblicare.sh`). Se il ritardo pesa di nuovo, l'unica altra strada è l'indirizzo di pubblicazione di Vercel, sullo stesso ramo.
**2 gennaio 2027, quarto blocco e rimedio vero**: il proprietario chiede una regola per non saturare Vercel. Trovata una strada su un ramo solo e senza passi suoi: pubblicazioni spente in `vercel.json`, e un lavoro di GitHub che le accende per il solo commit da pubblicare, ogni due ore, con un tetto di 20 al giorno (`scripts/pubblica_dashboard.py`). Provata alle 08:28 UTC: online in due minuti. **Chiuso.**

### P50. G1 con la tendenza nel paper: i punti aperti della revisione del 19 dicembre 2026 (`reviews/reports/2026-12-19-paper-g1-tendenza.md`)
Approvato in due giri (C401 giro lungo, C402 confronto non alla pari e C407 chiusi: G1T e G1TM partono dalla decisione di G1, circa +35 secondi a
mezzanotte). Bassi aperti: **C409** le richieste del funding fra le 00:09 e le 00:14 salgono a circa 400 (tetto di Binance 500 ogni 5 minuti, da
confermare): se si superasse, G11 potrebbe decidere con il funding a zero per al massimo il 10% delle monete; correzione possibile, una pausa più
lunga per G1T e G1TM o il funding letto da G1; C408 una moneta dei pesi senza giornaliere rende «non un numero» quel lato di G1T; C410 il test del
collegamento passa anche con un'altra fonte; C411 G1T può eseguire una decisione che G1 non ha eseguito (si riallinea il giorno dopo); C412 primo
avvio fra le 00:00 e le 00:05, prima decisione 30 minuti dopo; C403 in parte (manca il test che un errore di G1T non fermi il giro), C405 «long» e
«short» del ribilancio contano la banda, C406 quattro chiamate a Firebase per giro fino alla prima mezzanotte. Prima di un demo di G1T o G1TM: un
tetto per moneta (la prova 275 ha visto una moneta all'88,5%, il demo rifiuta sopra il 90%) e la misura con l'entrata alle 00:05 (prova 277: il
ritardo costa molto al filtro). Riavviare lontano dalla mezzanotte: il primo giro dopo il riavvio dura circa 9 minuti in più (prova a secco).
**19 dicembre, terzo giro** (F5T, F5 con la tendenza, nel paper accanto a F5; APPROVE senza Medi): C410 corretto (il test vuole la fonte esatta);
C403 si allarga (nessun test che un errore di F5T non fermi il giro); **C413** senza la decisione di F5 in memoria F5T parte dalla banda del paper della
ricerca e si riallinea il lunedì dopo. Prima di un demo o del conto vero con F5T: tetto per moneta (82,8% al lunedì, fino al 99,5% a metà settimana) e
stop al minuto sul prezzo mark (problema Alto della revisione della 278). Riavviare lontano dalla mezzanotte e mai il lunedì fra le 00:00 e le 00:20 (il
primo giro dopo il riavvio dura circa 13 minuti in più).

### P49. I punti aperti delle revisioni del 18 dicembre 2026 (miscela e Bybit; `reviews/reports/2026-12-18-miscela-f5-g11-2.md`, `2026-12-18-bybit-dalla-macchina-2.md`)
Miscela (spenta; prima di accenderla, insieme, con una revisione): **C395** togliere `compra_dal` solo quando la decisione si esegue davvero
(con due file del paper sbagliati insieme ricompra prima del lunedì); C393 nel doppio guasto (stato e copia persi) lo stato ricostruito
non ha `compra_dal`; C389 fatto. Decisioni del proprietario: **C392/C394** con la miscela il «riparti» a mano ricompra alla mezzanotte
dopo o il lunedì? **C352** dopo uno stop di sabato o domenica si riparte il lunedì subito dopo (la ricerca aspetta 3 giorni). Bybit
(approvato, si può lanciare): C396 `fullmatch` sui nomi; C397 una risposta che non è un oggetto ferma il lancio senza scrivere il motivo;
C398 gli altri errori dell'interfaccia lasciano un file vuoto che non si riprova; C399 testi «BTC ed ETH» e un test del 403 lungo; C400
`bybit-prova` con un 403 senza «country» tiene l'agente fermo circa 6 minuti; C386 dopo il lancio guardare il battito. Regola di metodo:
per i file che la macchina esegue come root, prima la revisione e poi il commit, anche per le correzioni chieste dal revisore.
**19 dicembre**: lo scaricamento è finito il 18 alle 23:58 UTC (`ops/results/bybit/LEGGIMI.md`: 1.182 monete con funding, 45,5 MB, 10 dati non dati
dall'interfaccia); il battito della macchina è avanzato dopo il push (C386 a posto). Da sapere per chi usa i dati: una riga di funding di LDOUSDT con l'ora 0
del 1970 (file `funding_1970.csv.gz`) da scartare; le monete tolte prima del 2022 l'interfaccia le dà poco (102 monete con funding nel 2021).

### P48. La miscela F5 e G11 sul conto vero: la parte di F5 che deriva nella settimana (18 dicembre 2026)
Il codice preparato (`bot/portafoglio/miscela.py`, spento: `conto_vero.STRATEGIA` resta «F5») riporta ogni giorno tutto il conto a
0,5 × F5 del lunedì + 0,5 × G11 del giorno. Nel confronto per gennaio (`allocazione/CONFRONTO_GENNAIO_RISULTATI.md`, sezione «come il
bot») rende **circa 5 punti l'anno meno** delle due parti tenute separate (2021-2026 +124% contro +129% l'anno, Sharpe 2,28 contro 2,33;
periodo chiuso +107% contro +114%), con le spese quasi uguali: la differenza viene dal riportare ogni giorno la parte di F5 ai pesi del
lunedì, cioè vendere ogni giorno un po' di quello che sale nella settimana. Da fare, se il proprietario accende la miscela: la parte di F5
con i pesi che derivano come una posizione tenuta (le quantità e i prezzi del paper di F5, `quantita` e `prezzi_rif` in
`data/paper_f5.json`, con i prezzi del momento del ribilancio), misurata prima nel motore della ricerca. Non fatto ora perché chiede i
prezzi dentro il ribilancio, cioè più codice nel percorso degli ordini, per una miscela che parte solo dopo l'apertura di gennaio.

### P47. Lo scaricatore di Bybit dalla macchina: i punti della revisione del 18 dicembre 2026 (`reviews/reports/2026-12-18-bybit-dalla-macchina.md`)
Approvato. Corretti prima del commit: C377 (si ferma sotto i 2 GB liberi), C378 (composizione riga per riga, poca memoria), C379 (blocco
`flock`), C380 (nomi delle monete controllati), C381 (file provvisori fuori da `ops/results`), C382 (errori passeggeri 10000 e 10018
riprovati), C383 (blocco per paese letto su 4000 byte, errori dell'elenco scritti nello stato), C384 (testi, `__init__.py`), C385 (test).
Aperti: **C386** il primo push dell'agente porta 50-85 MB in una volta (limite di 120 s): dopo il lancio guardare che il battito avanzi;
i file del 2025-2026 stanno in chiaro nel repository (il periodo chiuso resta una regola dei programmi, come per i dati di Binance: da
far vedere al revisore delle prove alla prima prova che li usa); le finestre di open interest e del rapporto dei conti si fermano alla
prima finestra vuota (una moneta ferma più di 200 giorni e poi tornata perde la parte vecchia).

### P46. La ripartenza dopo lo stop nel motore orario di G1 della prova 158 (trovato il 18 dicembre 2026 dal ricercatore della 257)
`research/programma7/novantaseiesima.py` calcola il «primo lunedì ≥ stop + 3» con `lun_ok(k + 3)` sull'indice del giorno nel periodo, non
sul giorno dall'epoca: lo stop di G1 al 300% del 16 gennaio 2024 riparte venerdì 19 invece che lunedì 22. La prova 174 (F5) usa i giorni
dall'epoca ed è giusta. Effetto sui numeri della 158 (e di chi ne usa le serie: G1 al 300% nel conto delle prove, le prove 240 e 243) non
misurato, probabilmente piccolo (uno stop nello sviluppo). Il bot non è toccato (il suo stop è in `bot/portafoglio/`, codice diverso). Da
fare: ricalcolare la 158 con la ripartenza giusta e farla vedere al revisore; la prova 257 usa già quella giusta.

### P45. Due anomalie del pannello di F5 trovate dalla prova 185 (16 dicembre 2026)
* Il lunedì 28 febbraio 2022 l'universo di F5 ha 70 monete invece di 100 (i lunedì vicini 100): errore del pannello o di
  `pannello_settimane`, da guardare.
* Il riferimento di F5 ricalcolato oggi dal motore e `risultati_controllo_parita/settimane_F5.csv.gz` differiscono in 16 lunedì di fila,
  dal 27 febbraio al 12 giugno 2023 (al massimo 0,0063 a settimana sul lordo, 0,00018 sul funding); probabile causa: le tabelle di
  ottobre sono prima delle correzioni del pannello del 27 novembre. Non cambia l'esito della 185; da verificare quale dei due è giusto.
* Il 18 dicembre la prova 257 trova la stessa data per G1: dal lunedì 27 febbraio 2023 l'universo del pannello tagliato allo sviluppo ha 51
  monete contro 50 del file della prova 57 (G1 al 300% fino al 29 dicembre 2024: ×18,09 contro ×18,25). Il ricercatore segnala anche che
  `_taglia` di `research/src/vault.py` taglia solo gli array con la prima dimensione uguale al numero dei giorni: da far guardare al
  revisore (un array di forma diversa resterebbe intero).

### P44. Il file vecchio di F5 usato come riferimento nelle prove 224, 228 e 230 (trovato il 16 dicembre 2026 dal ricercatore della 229)
* `research/programma6/risultati_ventiquattresima/settimane_F5.csv.gz` non ha la correzione del funding del 23 ottobre; quello corretto è
  `research/programma6/risultati_controllo_parita/settimane_F5.csv.gz` (lo usa `prima.py`). Differenza media 0,24 punti a settimana,
  massimo 7,9. Sul 2021-2024 il vecchio dà Sharpe 2,09, il corretto 2,04; sul 2022-2024 1,77 contro 1,69 (calcolo della sessione
  principale, 16 dicembre).
* Usato come F5 nelle prove 224 (`duecentoventiquattresima.py:108`), 228 e 230 (`FILE` in testa ai due programmi) e nel conto delle prove
  come «24 F5» (`asticella.py:110`). L'F5 vecchio è un po' più alto: le rivali sono state confrontate con un'asticella un po' più alta. Gli
  esiti di 228 e 230 non cambiano (le varianti restano sotto anche l'F5 corretto: 228 al massimo 1,86 contro 2,04; 230 al massimo 0,99
  contro 1,69); per la 224 i criteri sono tutti relativi alla base e la differenza è piccola, ma va rifatto il conto con il file corretto.
* Da fare: rifare la tabella della 224 con l'F5 corretto (stesso codice, solo il file), e decidere se nel conto delle prove «24 F5» resta la
  serie della prova com'era (scelta di oggi: resta, è la serie della prova 24) o passa a quella corretta.

### P43. Il conto vero per gennaio: i punti della revisione del 15 dicembre 2026 (`reviews/reports/2026-12-15-conto-vero-gennaio.md`)
* **C360 (Alto, c'era già prima, vale anche per il demo di oggi)**: `chiudi_tutto` salva lo stato prima di chiudere; con il disco della macchina
  pieno il salvataggio fallisce e nessuna chiusura parte (sonda: −40% per tre giri, zero chiusure). Correzione: se il salvataggio fallisce,
  allarme e chiusura lo stesso, poi si riprova a salvare; test con il file che dà errore. **Prima dell'accensione**, con il prossimo riavvio
  approvato dal proprietario.
* Medi: C361 (prelievo di tutto il saldo: divisione per zero), C362 (massimo abbassato perso se la scrittura su Firebase si perde), C363
  (ripresa dello stato prima del pulsante), C364 (una chiamata a Firebase prima delle chiusure dello stop), C365 (un prelievo vicino allo stop
  chiude tutto: decisione del proprietario), C366 (copia dello stato su Firebase usata senza controlli, sotto il 54 ii). Bassi C367-C370.
* **16 dicembre**: corretti C360 (Alto), C361, C362, C364, C368 (prima parte), C363 e C366 in parte; revisione APPROVE per il commit
  (`reviews/reports/2026-12-16-conto-vero-correzioni.md`). Nuovi Medi: **C371** (copia con campi non controllati: `_aggiorna_redditi`
  solleva a ogni giro prima del pulsante e dello stop; un errore non di Binance nella ripresa deve valere il fermo dello stato perso),
  **C373** (ripresa da una copia con un ribilancio in corso: annullata anche la gamba di copertura; rifare la decisione dal file della
  strategia). Bassi: C372 (risposta malformata di Binance alla ripresa → fermo), C374 (disco pieno + pulsante + riavvio: il fermo si
  perde), C375 (prelievo di tutto con posizioni aperte: lo stop scatta solo a −86%), C376 (buchi nei test: mutazioni P4, P5, P9, P14, N1,
  N3). Decisioni per il proprietario: C365, conto riacceso a metà settimana, C367, C373, C375 (proposte nel rapporto).
* Perché non subito: il commit del 15 dicembre è approvato; questi punti vanno chiusi in un gruppo prima dell'accensione di gennaio.

### P42. Dati gratuiti da cominciare a salvare oggi, perché il passato non si compra (strategy-scout, 13 dicembre 2026, `research/programma7/bozze/idee_2026-12-13_giro0817.md`)
* **Le opzioni di Deribit** (riepilogo pubblico: gamma, rapporto vendita/acquisto, scadenze): nessuno storico gratuito; salvarlo ogni 4 ore
  nella raccolta (`research/notizie/raccolta.py`) da oggi; lo storico a pagamento (Tardis) ha un prezzo non verificato.
* **Le liquidazioni vere**: Binance non dà lo storico (`liquidationSnapshot` vuoto, 13 dicembre); servirebbe registrare dalla macchina il
  flusso in tempo reale (`!forceOrder@arr`, gratis: un servizio nuovo sulla macchina, quindi revisione e ok del proprietario) o la chiave
  gratuita di Coinalyze (idea 133, la registrazione la fa il proprietario).
* **Il calendario di CoinMarketCap** (idea 146): controllare se il salvataggio di ogni giorno è partito.
* **Il libro delle opzioni di Deribit** (scout del 15 dicembre, `research/programma7/bozze/idee_2026-12-15_giro2017_opzioni.md`): una fotografia
  ogni ora, gratis, fa nascere uno storico vero da oggi (lo storico pubblico degli scambi oggi parte solo dal 22 novembre 2024; Tardis costa da
  350 dollari al mese). Serve per la prova scritta in `bozze/regole_vendita_opzioni_prezzi_veri_2026-12-15.md`.
Perché non subito: oggi si danno le prove con i dati che ci sono (217-219); ogni giorno di attesa però è un giorno di storia in meno.
Atteso stimato dallo scout circa 1 USDT l'anno su 1.000 per ciascuna (ordini di grandezza).

### P41. La ripartenza da sola del conto vero: i punti Medi e Bassi delle revisioni del 12 dicembre 2026 (`reviews/reports/2026-12-12-conto-vero-ripartenza-e-mancanti.md`, `-2.md`)
* **C352** (decisione del proprietario, chiesta il 12 dicembre): la ripartenza com'è (solo sopra il 65% del capitale di partenza, da 500
  USDT) o come le prove 174/187/188 (sempre, con una fase nuova).
* **C353** in parte: i testi di `/conto_vero/avvio` e del piano `docs/conto_vero.md` dicono ancora «fermo fino al riparti»; **C354**: una
  ripartenza arrivata dopo le 00:05 del lunedì salta la settimana.
* **C357**: il «Tieni fermo» si consuma su Firebase prima che il segno sia salvato nel file: se il processo cade in quell'attimo il segno si
  perde. Segnare e salvare prima di consumare. **C358** testi (corretto il nome del pulsante; manca la conferma dopo il segno e dopo il
  rifiuto). **C359**: due mutazioni non prese dai test (segno senza salvataggio, segno senza scrittura su Firebase).
* Da dire al proprietario prima dell'accensione: per tenere fermo il conto dopo uno stop si preme «Tieni fermo» entro la mezzanotte UTC del
  giorno dello stop.

### P40. Il canale della macchina: i punti della revisione non chiusi subito — trovata l'11 dicembre 2026 (`reviews/reports/2026-12-11-canali-per-area-2.md`)
* **C339** (c'era già): `riconcilia` non pulisce i file non tracciati fuori da `ops/`; dipende da `data/` esclusa da git sulla macchina
  (da verificare).
* **C346**: i comandi di un'area partono dalla cartella del repository, quindi il suo utente separato legge ogni file leggibile da tutti.
  Si chiude con i permessi sulla macchina (passi al proprietario: con `runuser -u <utente> -- cat` il file delle chiavi non si deve
  leggere), non nel codice.
* **C347** (c'era già): se le risposte in `ops/results/` vengono spostate senza le richieste, tutte le richieste vecchie si rieseguono
  (59 `riavvia-bot` nel repository). Da fare prima del prossimo archivio: spostare insieme richieste e risposte, o segnare le richieste
  già fatte.
* **C340/C341** (in parte): `ops/README.md` non descrive ancora i canali per area (al terzo giro le mutazioni non prese sono equivalenti).
* **C348, C349** (Bassi, c'erano già; `reviews/reports/2026-12-11-canali-per-area-3.md`): un battito committato come collegamento a un file
  che cambia a ogni giro non si scrive mai (falso allarme «canale fermo» dopo 3 ore); con tutta `ops/` collegata a una cartella della
  macchina root vi riscrive `heartbeat.md` (nome fisso, testo non scelto da chi committa).

### P39. Il bot ripartito da solo il 10 dicembre — trovata l'11 dicembre 2026
* Il 10 dicembre alle 06:16 UTC il servizio del bot si è fermato «pulito» (systemd: «Deactivated successfully») ed è ripartito due volte in
  pochi secondi con il commit 8ca9ad2e (`ops/results/0821-10dic-log-dopo-la-pausa.md`, righe 87-101): nessuna richiesta in `ops/requests`,
  nessun commit nel repository in quell'ora, la sessione era ferma. Causa probabile (da verificare): gli aggiornamenti automatici della
  macchina, che riavviano i servizi dopo l'aggiornamento di una libreria. Effetto: sono entrate le correzioni C320 e C324-C326 (approvate
  dal revisore, senza l'ok del proprietario al riavvio). **Rischio per il conto vero**: ogni riavvio carica il codice del branch che la
  macchina ha in quel momento; il conto vero ha l'approvazione della versione (pulsante del proprietario), il demo e il paper no. Da fare:
  leggere sulla macchina il registro degli aggiornamenti automatici (comando da aggiungere alla lista bianca, con l'ok del proprietario) e
  decidere se spegnerli o farli riavviare solo in una fascia sicura.

### P37. Dall'audit del sistema del 26 novembre: le cose trovate e non fatte subito — trovata il 26-27 novembre 2026 (`audits/reports/2026-11-26-AUDIT_SISTEMA.md`)
* **Per il proprietario (cambiano l'esame, decide lui)**: (a) la dispersione V dell'asticella toglie solo le prove perdenti (t sotto −3)
  e tiene le vincenti: ogni strategia buona trovata alza l'asticella di tutte; con la regola simmetrica la soglia delle prove nuove su 300
  settimane scende da uno Sharpe di 2,21 a 1,90; (b) il t e la probabilità contano 300 settimane come indipendenti, ma quelle di G1 e
  delle parenti sono legate (correlazione 0,16-0,19 a 1-3 settimane): il t di G1 scende da 4,73 a circa 3,7 con 4-5 ritardi, e lo 0,945
  vale circa 0,84-0,90; (c) le varianti di G1 si giudicano contro 200 famiglie e G1 contro 65: con il mazzo di oggi a una variante
  servirebbe uno Sharpe di 2,21 (G1 ha 1,97). Le due correzioni (a) e (b) insieme: 168 B 0,86, miscela F5+M7+K2 0,84, G1 con l'N di
  oggi 0,79 (rifatti dall'audit: script e numeri nel rapporto). Finché non decide, l'esame scrive i numeri accanto (funzione unica, P34).
  **Rifatti il 27 novembre dopo le correzioni dei dati del mazzo** (`research/programma6/ESAME_NUMERI_2026-11-27.md`): (a) e (b) insieme,
  cioè (d): 168 B 0,852, miscela 0,829, G1 0,765 (0,773 con la misura del 12 novembre). Sharpe che serve su 300 settimane: 2,27 in vigore
  (era 2,21-2,23), 1,96 con la V simmetrica (era 1,90). Esame-6 ed esame-9 ora sono scritti in `ASTICELLA.md`, sezione 6.
  **27 novembre, pomeriggio: il proprietario ha scelto (a) e (b) insieme** («usali»): sono l'esame in vigore (`asticella.esame`,
  `ASTICELLA.md` sezione 7). Restano tre punti aperti, senza effetto sugli esiti di oggi salvo il primo: (1) tenere in V la famiglia della
  candidata (G11 da 0,823 a 0,787, la miscela del riesame da 0,829 a 0,7998; la 168 passa lo stesso); (2) un tetto alle settimane efficaci
  (129 serie su 290 ne hanno più delle settimane); (3) V che scarta le famiglie con il t semplice (−0,011). Le prove già fatte (153-169) e
  `corretto_rivisto`, `corretto_famiglie`, `centosesta.esito_regole` restano sulla regola di prima: una prova nuova che copia la 168 o la
  169 deve chiamare `asticella.esame`.
  **Prova 168 dal revisore (27 novembre)**: PASS tecnico A e B, con tre domande per il proprietario: la famiglia della candidata in V
  (0,810/0,822), il costo dei limiti nell'esame (tutto a mercato 0,791: no; 27% a mercato come sul demo 0,833/0,837), A o B per la
  produzione (su un conto solo solo B). Prima di un paper di B nel bot: il codice di B, il controllo di parità giorno per giorno con
  `centosesta.py` (e quello di G11, che manca), la quota vera di ordini a mercato di B, `SOMMA_PESI_MASSIMA` con la leva lorda 2,0000000000000004.
* **esame-6**: N non conta le circa 60 idee del programma 5, il vecchio sistema automatico e i protocolli 1-4. Scrivere in `ASTICELLA.md`
  la scelta e il perché. Effetto stimato: fino a −0,05/−0,07 sul numero di G1 alla prova 57; nessun verdetto di oggi cambia.
* **esame-9**: «ogni anno positivo» si misura sulla somma delle settimane, non sul conto composto, e un anno parziale conta qualunque sia
  la sua lunghezza (la prova 165 usa «almeno 8 settimane»). Una sola regola per tutte le prove, da proporre al proprietario.
* **esame-5**: le 26 varianti di 108 e 111 contano come 26 famiglie (N 200 invece di circa 176; +0,02/+0,03 su ogni candidata se contassero
  come 2): è la decisione 2 della revisione del mazzo, resta com'è finché non si rifanno le loro serie.
* **motore-3**: le candele da 1 minuto ci sono solo per 100 monete scelte a settembre 2026 fra quelle ancora quotate: le prove in giornata
  sul passato vedono solo le sopravvissute. Servono i minuti delle monete chiuse (decine di GB); come minimo scriverlo nei verdetti.
* **motore-6**: i buchi del 2022 (26-28 febbraio e 1-2 aprile, circa 48 monete) sono ancora nel pannello, ma l'interfaccia di Binance ha
  quei giorni: lanciare `python3 -m research.programma6.buchi_archivio --dal 2020-01-01` (circa 100 richieste), ricostruire il pannello e
  rifare le serie del mazzo insieme a P35. Effetto: circa 2 punti persi nella settimana del 28 febbraio 2022 (audit del 12 novembre).
* **motore-7 e punti ciechi 5**: le «monete nate dopo ottobre» sono una sola (CTUSDT): da ottobre Binance quota quasi solo azioni (36
  contratti su 40). La ricerca dell'8 novembre così com'è non si può fare: dirlo al proprietario e fargli decidere di quale area sono i
  perpetui su azioni (`AREE.md`). Per le quotazioni nuove usare exchangeInfo, non l'elenco dei file mensili.
* **ordini-2** (va in P36): il conto vero (F5, al massimo 300 USDT) non è rappresentato dal demo a 1.000: a 280 USDT 15 monete su 58 non
  si aprono per i minimi. Prima dell'accensione una prova come la 148 su F5 a 280 e a 300 USDT, partenza vuota di lunedì, filtri di oggi.
* **ordini-6** (va in P36 e P33): le chiusure intere sotto il minimo si potrebbero fare con «solo riduzione» (Binance la esenta dal minimo:
  testo dell'errore -4164). Prova A3 con le regole scritte prima sul motore della 148, per G1 e F5 a 280 e 1.000 USDT; poi verificare
  sul demo che l'esenzione funzioni.
* **raccolta-7, parte di Binance**: le liquidazioni di Binance non sono nell'archivio pubblico e nessuno le registra: un registratore del
  flusso pubblico sulla macchina, separato dal bot, si propone al proprietario solo se un'idea in coda ne ha bisogno.
* **raccolta-10**: la prima tornata del programma 5, già giudicata (M-002, M-003, M-001c: non passano), si ricalcola ogni mattina e
  consuma il tempo del comando: salvare il verdetto al 400° trade e calcolarla una volta a settimana.
* **salute-2, punto 2**: le candele giornaliere si scaricano tre-quattro volte a mezzanotte (F5, G1, G11, G1 neutra): scaricarle una volta
  sola a 100 giorni, oppure i ribilanci dei paper in un filo separato. Cambio strutturale del ciclo del bot: live-path-reviewer e riavvio.
* **salute-7**: il ciclo principale e la chiusura d'emergenza non hanno test; 252 usi di `inspect.getsource` in 82 file di test
  controllano il testo del codice, non quello che fa. Aggiungere almeno un test di `run()` con un orologio finto.
* **Scarico del paper delle candidate (raccolta-3, corretto il 27 novembre: l'errore di una moneta non ferma le altre e PAPER.md
  dice «Scarico incompleto»)**. Restano: il paper ha 2 giorni di ritardo perché l'archivio pubblica il giorno prima fra le 08:16 e le
  08:46 UTC e lo scarico gira prima delle 07:35 (aggiornarlo anche al giro delle 12:17, o prendere l'ultimo giorno dall'interfaccia
  pubblica come fa `buchi_archivio.py`); la riga «Scarico incompleto» c'è solo in PAPER.md, non in paper.json che legge la dashboard;
  lo scarico del programma 5 in avanti (`programma5/strumenti/scarico.py`, `main`) ha lo stesso schema, nascosto da `|| true` in
  `programma5/avanti/aggiorna.sh`; `paper/aggiorna.py:361` passa `log=lambda x: None` al pannello, quindi «tolti N giorni in coda»
  non si vede mai.
* **Le monete gratis su un'altra borsa (punti ciechi 8, proposta)**: la misura in avanti della prova 113 è chiusa perché dal 22 ottobre
  Binance non apre perpetui su monete (36 dei 38 contratti nuovi dal 1° ottobre sono azioni, `programma6/tipi_contratto.json`). Il perché
  vale per ogni borsa che distribuisce monete gratis e poi le quota con un perpetuo (su Binance +12,11% a evento sulle 87 monete gratis
  contro +2,99% sulle altre, p 0,027): strategy-scout controlla se gli annunci di Gate.io, Bybit o OKX si leggono gratis e quanti perpetui
  nuovi su monete aprono al mese; con almeno 2-3 eventi gratis al mese, regole scritte prima. Una registrazione la decide il proprietario.
* **Idea 45, il dato del bot (facoltativa)**: il `funding_medio_7` che il bot scrive dal 25 ottobre resta su Firebase e nessuno lo legge;
  farlo uscire nello stato della macchina darebbe ogni lunedì la parità bot-ricerca della misura (`paper/funding_medio.py`). Non tocca gli
  ordini ma passa dalla macchina (live-path-reviewer).
* **Il registro**: `--cerca` ora legge anche la coda delle idee (27 novembre: tre scout su tre non vedevano le idee 135 e 150).
* **Hyperliquid (raccolta-7, corretti il 27 novembre la mappa, le balene e il mercato salvato a ogni giro)**. Restano: un registratore
  delle liquidazioni di Binance (sulla macchina, separato dal bot: si propone al proprietario solo se un'idea in coda ne ha bisogno, e
  prima si verifica che il flusso pubblico dia al massimo una liquidazione al secondo per moneta); la pausa per tutti i fili dopo un
  rifiuto anche nel giro di ogni 4 ore della mappa, se si ripetono conti persi (il 27 novembre alle 04:18: 598 su 600, l'unico giro su 35).
  **30 novembre, la prima scelta nuova**: in 4 minuti letti solo 795 candidati su 1.500 (813 tentati, 18 rifiutati o falliti; nella
  prova del 27 novembre 1.228), quindi dei 600 scelti solo 442 hanno posizioni aperte (prima 329, nella prova 600). Da valutare: più tempo
  per la scelta settimanale (una volta a settimana, alle 00:17 del lunedì) o una lettura più veloce entro il limite di Hyperliquid.
* **Test di GitHub, dal secondo giro dell'audit (27 novembre)**: corretti subito i requisiti della ricerca (`requirements-ricerca.txt`), i
  quattro test del documento storico, i tempi e i due lavori. Restano: **ci-6**, versioni fisse anche per la macchina del bot (un file di
  vincoli con le versioni della sua .venv: live-path-reviewer e ok del proprietario), test anche su Python 3.12 (la macchina usa 3.12),
  avvisi di sicurezza delle librerie (impostazione del repository: la accende il proprietario), poi aggiornare aiohttp, requests e jinja2;
  **ci-7**, su GitHub far fallire invece di saltare i 63 test che si saltano se manca una libreria (per esempio con CI=1), con l'elenco dei
  salti voluti; **ci-8**, i test del trader AI e delle azioni non li lancia GitHub (lo decidono quelle due sessioni); **ci-9**, da GitHub
  Binance risponde 451: nello stato scrivere «non calcolato» invece di togliere il confronto con BTC, e nel controllo di connettività
  segnare i due controlli di Binance come attesi (con la correzione dello stato); **ci-4**, per sapere in pochi minuti che la macchina è
  ferma serve un servizio esterno che aspetta il battito (richiede una registrazione: decide il proprietario, prima dei soldi veri).
* **pandas 3** (27 novembre, dalla sessione del trading AI): `test_libro_squilibrio_e_liquidita_a_ore` (`research/programma5/strumenti/libro.py`,
  `aggrega_giorno`) fallisce con pandas 3.0.5 e passa con la 2.2.2 fissata in `requirements.txt`. Da sistemare prima di passare a pandas 3;
  gli altri moduli della ricerca non sono stati provati con la 3.
* **Motore della ricerca, dopo la correzione del 27 novembre** (funding vero, non monete fuori, rilanci divisi; due verifiche indipendenti):
  (a) `quattordicesima._taker_ls` legge per nome: oggi coperto dai file `p6m/<SIMBOLO>_prima_del_*.pkl` (copie, scritte ogni mattina);
  più pulito con `simbolo_base` (3 righe). (b) Le prove vecchie che leggono o scaricano per nome dal pannello danno dati vuoti alle parti
  vecchie dei rilanci se si rifanno: non misurato. (c) M1, M6, M7, M8 e C1 si spostano molto per un cambio piccolo dei dati (C1 nel
  periodo P da −25,85% a −8,55% per la sola divisione di 10 rilanci; M8 −34,90 punti sul passato senza i file delle colonne vecchie):
  da sapere quando si leggono. (d) Il bot tratta i perpetui di pre-mercato su una moneta (PREDICTUSDT) come non monete, la ricerca no
  (`tipi_contratto.e_moneta_ricerca`, regola scritta della sezione 11 del paper): allinearlo vuol dire cambiare il bot, quindi
  live-path-reviewer e l'ok del proprietario. (e) Le misure delle voci 9 e 11 di G1 vanno rifatte con il funding vero. (f)
  `tipi_contratto.json` cambia in git ogni giorno per la sola data (Basso).
* **Perché non subito**: cambi di regola dell'esame (decide il proprietario), scarichi grandi, prove nuove con le regole da scrivere,
  cambi strutturali del bot. Le altre correzioni dell'audit sono state fatte il 27 novembre (vedi il rapporto).
* **3 dicembre 2026, prova 171** (`research/programma7/RISULTATI_CENTONONA.md`): `esecuzione.ore_di` ha righe orarie con i prezzi
  vuoti per 41 monete (120 ore per SOL, XRP, LTC, TRX e altre: 26 febbraio 2022 per 72 ore, 1 aprile 2022 per 48; ICP 626 ore, GMT 48,
  PUMP 7): la verifica le contava come presenti perché contava le righe. Da capire se sono buchi veri dell'archivio o un errore del
  caricatore, e quali prove a ore li hanno sommati senza accorgersene (la 171 li ha trattati come barre che non esistono). Nella stessa
  prova 79.308 barre da 4 ore e 13.200 da 1 giorno hanno il massimo uguale al minimo (prezzo fermo dopo la chiusura del contratto: FTT,
  WAVES, OCEAN): non tolte perché le regole non lo dicevano.

### P64 — Se una folla fa la stessa cosa di F5 (27 dicembre 2026, domanda del proprietario)

Oggi non si vede (`research/miglioramenti/misure_f5/affollamento.md`, ogni lunedì, allarme sopra 200.000 USDT e tre volte l'errore). **Se scatta l'allarme**: spostare o spalmare l'ora del ribilancio (prova 276 su G1: le 24 ore rendono uguale entro il rumore; per F5 e per le versioni con la tendenza da provare, la 277 dice che il filtro va eseguito subito dopo la decisione). **Non misurato**: chi segue la stessa logica in altri giorni e ore o con ordini limite (la misura sugli scambi lo vede solo sopra circa 200.000-500.000 USDT), e la chiusura di tutti insieme in un crollo (in un giorno normale 0,5 punti con un milione).

### P65 — Il caricatore orario legge le ore di prima del rilancio (27 dicembre 2026, verifica della prova 305)

Per BNXUSDT `esecuzione.ore_di` restituisce anche 7.221 ore di prima del rilancio (la colonna vecchia `_prima_del_` è tagliata giusta, quella nuova no). Nella 305 l'effetto è zero e il codice della prova le toglie. **Da fare** insieme a P60 (serie base da rifare): tagliare la colonna nuova dal giorno del rilancio, con un test, e contare quali prove orarie ne sono toccate.
**Un altro buco, trovato dalla prova 306 (27 dicembre)**: le candele orarie mancano il 26-27 febbraio e l'1-2 aprile 2022 (3.744 ore-moneta), mentre i minuti nell'archivio di Binance ci sono. Nella 306 non cambia l'esito; nella 305 il revisore ha rifatto tutti gli eseguiti al minuto, ma in quelle ore gli ordini non nascono. Da colmare con i minuti nello stesso giro di P60.
**Funding dei primi mesi (28 dicembre, prova 308)**: in casa mancano i regolamenti dei primi mesi di ICPUSDT, della vecchia BNXUSDT e della vecchia TLMUSDT, che l'interfaccia di Binance ha ancora. Nella 308 non cambiano l'esito (scaricati a parte). Da colmare nello stesso giro di P60.

### P66 — Prova 305 nel paper come il demo (27 dicembre 2026)

**Deciso dal proprietario lo stesso giorno: niente terzo conto demo.** La strategia va nel paper con la borsa finta (`bot/portafoglio/borsa_finta.py`), che ha già ordini limite, rifiuti, margine e minimi del demo; resta da scrivere il conto che tiene gli ordini rinnovati ogni ora. Quello che la borsa finta non può
misurare (rifiuti e ritardi veri nelle ore di crollo) resta un dubbio da dichiarare prima dei soldi veri. Sotto, il testo di prima.

La strategia degli ordini d'acquisto in attesa sotto il prezzo ha PASS tecnico (`audits/reports/2026-12-27-PROVA_305.md`) e gira in ombra dal 28 dicembre (`research/programma7/OMBRA_305.md`). **Non fatto**: codice nel bot che tenga fino a 100 ordini limite rinnovati ogni ora. Serve a misurare quello che l'ombra
non vede: ordini a −10% e −20% accettati, secondi per rinnovarli, rifiuti nelle ore di crollo, margine tenuto, prezzo d'uscita. **Condizioni**: un conto demo a parte (sullo stesso conto un acquisto ridurrebbe le vendite di F5), revisione del percorso degli ordini, ok del proprietario per il riavvio. **Da decidere prima
dei soldi veri**: lo stop (al −35% la strategia fa +258% invece di +677% nel 2021-2024 e si ferma due volte), il capitale (80/20 con F5 da 1.250 USDT in su), il criterio delle settimane mescolate (OA-B non lo passa accanto a F5), e che con F5 con la tendenza come base nessuna variante passa. Le idee del programma 5
non stanno nel mazzo dell'esame: contandole la probabilità di OA-B scende da 0,95 a 0,92 (due esplorazioni) o 0,80 (tutte le celle).

### P67 — Quanto è fedele la copia del demo (27 dicembre 2026, scritto prima di vedere i numeri)

I conti paper come il demo (`bot/portafoglio/paper_come_demo.py`) partono con la decisione di lunedì 28 dicembre 2026. G1 e F5 con la tendenza (tetto 50%) girano anche sui due demo veri. **La copia si dice fedele** se, dai giorni chiusi dopo il 28 (il primo giorno la copia compra da zero e il demo no), con almeno 10 giorni: la
differenza media con segno fra copia e demo sta entro 0,15 punti al giorno e quella tipica senza segno entro 0,5 punti. Fuori da lì si cerca il perché (funding A21, ordini, monete mancanti) e lo si dice al proprietario. Il numero va nel riepilogo del lunedì.
**Aperto dalla revisione** (`reviews/reports/2026-12-27-paper-come-demo.md`): i tassi pubblici di `demo-fapi` sono quelli che il conto demo paga davvero? (voce A21); libro sottile degli ordini a mercato (C475); prima dei soldi veri, il ritardo che nove conti possono dare ai demo con una rete lenta (al massimo circa 90 secondi, C468).

### P68 — Prima del conto vero: i conti degli ordini sotto il prezzo e il giro del bot (27 dicembre 2026)

Dalla revisione `reviews/reports/2026-12-27-paper-rete.md` (APPROVE). **Prima dei soldi veri**: un tetto unico di tempo per `Reti.tick` (C482: con il mercato lento un giro può durare 116-141 secondi; oggi va bene), oppure spegnere questi due conti (`ops/paper_rete_acceso`). Bassi, senza fretta: una lettura fallita a metà delle vendite toglie dal diario quelle già fatte, il saldo è giusto (C491); un acquisto nell'ultimo minuto tiene ferma la moneta un'ora in più e una vendita rifiutata scrive su Firebase a ogni giro (C492). Le strategie: F5 con la tendenza solo sulle comprate (prova 302) e gli ordini sotto il prezzo (prova 305), nel paper dal primo riavvio dopo il 27 dicembre.

### P69 — I conti paper sui dati del mercato vero (28 dicembre 2026, FATTO: sì del proprietario lo stesso giorno)

Il demo di Binance non è un buon metro per scegliere: sulle stesse monete ha pagato a G1 un funding circa 2,3 volte quello vero (21-25 dicembre: 1,66% contro circa 0,7%; `gate2/reports/2026-12-28.md`) e il 28 dicembre gli mancavano 9 monete su 60 (42,6 punti di conto su 300 di esposizione). I nove conti paper come il demo copiano anche questi difetti. **Proposta** (`allocazione/reports/2026-12-28.md`): stesso codice e stesse regole d'ordine, ma prezzi, monete, funding e commissioni (0,02% e 0,05%) del mercato vero (`MercatoVero` di `paper_rete.py` li legge già); restano sui dati del demo due gemelli, G1 e F5 con la tendenza e il tetto al 50%, per misurare quanto la copia è fedele (P67). Serve: codice, live-path-reviewer (peso delle letture su fapi, dove leggerà anche il conto vero), riavvio con l'ok del proprietario; la serie in avanti riparte.
**Senza fretta, dalla stessa riconciliazione**: pubblicare nello stato le esecuzioni e le commissioni del secondo demo (i costi degli ordini limite di F5 non si vedono, P53) e la lista completa dei pesi di F5 e delle versioni con la tendenza.
**Fatto il 28 dicembre** (`reviews/reports/2026-12-28-paper-mercato-vero.md`, APPROVE): `/paper_mercato/<nome>` per tutte le strategie, gemelli `/paper_come_demo/g1` e `f5tb`. **Prima dei soldi veri** (C493 con C482, voce P68): un tetto di tempo unico per giro su tutti i conti finti, perché con i due mercati lenti un giro può durare 5-8 minuti e intanto i demo non guardano lo stop. Senza fretta (C496): il testo «non disponibili sul demo» nel log del gruppo vero; i sette conti di ieri su Firebase restano «acceso» con numeri fermi.

### P70 — Gli ordini sotto il prezzo: bocciati sul 2025-2026 (29 dicembre 2026, FATTO: tolti dal paper la sera stessa con il sì del proprietario)

**Resta, senza fretta**: spegnere un conto con la borsa finta lo congela con le posizioni aperte (OA-C: quattro monete, 994,37 USDT); per le prossime strategie serve un «vendi tutto e spegni», da scrivere insieme al primo cambio del bot che chiede comunque un riavvio.

Prova 305, periodo chiuso: OA-B −3,1%, non passa; OA-C +73,8% ma con il conto sotto zero ai minimi delle 21 UTC del 10 ottobre 2025 (100 posizioni aperte, 200% del conto). Spegnerli: togliere `ops/paper_rete_acceso` (si legge a ogni giro, nessun riavvio); i file e lo storico restano. L'ombra a tavolino `ombra_305` si ferma con loro. Un ritocco (meno posizioni insieme, protezione sul conto) sarebbe una prova nuova: quel periodo ormai l'ha visto, si giudicherebbe solo in avanti.

### P71 — La moneta T (Threshold, `TUSDT`) manca dai dati della ricerca (30 dicembre 2026, da fare con P60)

Trovato verificando la prova 313. Il filtro delle monete stabili toglie ogni simbolo che **comincia** con TUSD (`research/programma5/strumenti/universo.py:40`, `research/programma6/scarico_giorni.py:46`), e `TUSDT` (moneta T più USDT) ci cade dentro per sbaglio. Il bot invece la usa (compare nei pesi di `docs/state.md`): una moneta su circa 400, dal febbraio 2023. Effetto atteso piccolo, ma è una differenza vera fra ricerca e paper, e una moneta in più sposta le graduatorie di F5 e G1.
**Da fare** insieme al rifacimento delle serie base (P60), non prima: togliere solo `TUSDUSDT`, scaricare la moneta, rifare le serie e scrivere accanto la differenza. Le prove già fatte non si ricalcolano.
**Insieme**: nel funding in casa mancano periodi interi di monete che scambiavano (ICPUSDT 10 giugno 2021 - 25 giugno 2022, TLMUSDT 15 agosto 2021 - 23 giugno 2022, BNXUSDT 18 maggio 2022 - 31 gennaio 2023; conteggi della verifica della prova 314). G1 e F5 usano il funding per scegliere: al rifacimento si prova l'archivio pubblico e si scrive quanto cambia.

### P72 — Cinque giorni senza candele nel 2022 per una cinquantina di monete (30 dicembre 2026, da fare con P60 e P71)

Trovato dalla verifica della prova 316: nel pannello giornaliero della ricerca mancano il 26, 27 e 28 febbraio 2022 (48 monete, i nomi dalla F in poi: FIL, FLOW, FTM, GRT, HBAR, ICP...) e l'1 e il 2 aprile 2022 (49 monete); l'archivio pubblico non li ha, l'interfaccia di Binance sì. Con la regola «30 giorni pieni» quelle monete restano fuori dall'universo dal 1° marzo al 1° maggio 2022.
**Misurato** (`research/miglioramenti/misure_f5/buco_2022.py` e `.json`, giorni riempiti in memoria, 300% con lo stop, 2021-2024): F5 nel 2022 passa da +57,9% a +55,1% (tutto da +2.819% a +2.768%, Sharpe 2,04 → 2,03), G1 da +50,3% a +47,1% (Sharpe 1,79 → 1,78), G11 da +85,6% a +82,3%; la discesa massima non cambia. **Nessun verdetto cambia.**
**Da fare** una volta sola, insieme a P60 e P71: riempire i giorni (`buchi_archivio.py --dal 2021-01-01`), rifare le serie base e scrivere la differenza accanto. Fino ad allora le prove usano il pannello com'è, uguale per tutte; una prova che passa o sfiora l'esame si rifà con i giorni pieni prima della revisione (regola scritta nelle prove 316 e 317).
**30 dicembre, pomeriggio**: i cinque giorni veri sono ora in `research/programma7/pannello_pieno_giorni.csv` (237 candele); una prova li usa con `pannello_pieno.sviluppo()`, senza toccare il pannello comune. Il rifacimento delle serie base resta da fare con P60 e P71.

### P73 — Gli agenti in dashboard passo per passo, non solo quando consegnano (30 dicembre 2026)
La pagina «Agenti» si ricostruisce dai titoli dei commit: vede ogni consegna entro due minuti, non i passi interni (quale agente sta leggendo o calcolando in questo momento). Le sessioni hanno quei dati (il registro di lavoro di ogni agente, con inizio, fine e numero di azioni), ma per mostrarli dal vivo devono scriverli da qualche parte: un commento
pubblico su GitHub non va bene (racconta il lavoro interno in un repository pubblico), un commit a ogni passo supera il limite di Vercel (P51). Rimedio possibile: un ramo di Firebase solo per questo, con una chiave che può scrivere solo lì, messa dal proprietario nell'ambiente delle due sessioni. Non fatto: serve il proprietario, e la pagina è già viva così.

### P74 — F5 con la tendenza dipende molto da segnali freschi (30 dicembre 2026, da guardare prima del conto vero)
La prova 338 ha rifatto le due candidate al conto vero con un giorno di ritardo nei dati (ordini sempre il lunedì): in quattro anni il capitale passa da 82-100 volte a circa 25, e la discesa da −38% a −44/−54%. Il bot decide alle 00:05 con i dati della domenica, quindi oggi non c'è ritardo; ma un lunedì deciso con dati vecchi (macchina ferma, archivio in
ritardo) costerebbe caro. Da fare: contare quante volte il paper e i demo hanno deciso con dati non freschi, e scrivere cosa deve fare il conto vero se i dati della domenica non ci sono (oggi: tiene le posizioni di prima, scelta 5 del proprietario). Numeri in `research/programma7/RISULTATI_TRECENTOTRENTOTTESIMA.md`.
**31 dicembre, misurato** (strategy-improver, `research/miglioramenti/misure_f5/dati_freschi.py`): dal 24 ottobre al 31 dicembre 302 decisioni, 300 entro 25 minuti dalla mezzanotte; le due in ritardo sono prime accensioni. Nessuna con dati vecchi, costo zero. Il caso della prova 338 non può succedere dal codice: una moneta senza la candela della domenica resta fuori.
**Buco trovato e corretto**: se lo scarico del funding di una moneta falliva, il segnale valeva zero, cioè fra le più convenienti da comprare. Ora si riprova, si rinvia al massimo un'ora, poi si decide senza quella moneta; lo stesso per le candele di una moneta tenuta; se Binance non risponde per oltre il 10% delle monete si rinvia sempre e non si chiude mai tutto (`bot/portafoglio/f5.py`, APPROVE in due passate, `reviews/reports/2026-12-31-funding-non-letto.md`).
Restano, bassi: l'elenco delle monete senza dati non arriva ai conti con la tendenza; una risposta vecchia (senza la candela di ieri) toglie ancora la moneta subito. **Nel bot dal 31 dicembre, 09:22 UTC.** Prima del conto vero resta il tetto di tempo unico già chiesto (un tentativo può durare 44-88 minuti se Binance non risponde).

### P75 — Le misure in avanti contro il solo Bitcoin misurano anche il mercato (31 dicembre 2026)
La revisione della prova 255 ha trovato che, con il paragone sul solo Bitcoin, monete a caso superano la stessa soglia nel 22,6% delle corse guardando ogni lunedì e nel 32,2% guardando ogni giorno (il 2,28% scritto); contro la media delle altre monete il 3,6% e il 5,5%. I fatti gravi e la voce 14 usano regole simili: da controllare prima di credere a un loro «serve».
Le regole scritte non si cambiano a metà: si aggiunge accanto una seconda colonna contro la media delle altre monete. Fonte: `audits/reports/2026-12-31-PROVA_255.md`.

### P76 — Quello che resta dopo il controllo delle due sessioni (31 dicembre 2026)
* La libreria `statsmodels` chiesta dalle azioni per la loro prova 235 non è stata aggiunta a `requirements-ricerca.txt`: la 0.15.0 porterebbe `scipy` dalla 1.13.0 alla 1.18.1 per tutti. Serve una versione che tenga `scipy` com'è, provata sui test.
* Chiuso il 31 dicembre: il controllo delle aree non scambia più parole e percorsi fra virgolette per file delle crypto (`tests/test_hook_aree.py`).
* I sei agenti comuni hanno ancora nel testo esempi delle crypto: la scheda dell'area dice cosa vale al loro posto. Se un rapporto delle azioni li usa per sbaglio, si toglie l'esempio.

### P78 — Prima dei soldi veri: la macchina esegue come root programmi presi dal ramo (31 dicembre 2026)
`scripts/ops_agent.py` gira ogni minuto come root dalla cartella del repository, e il bot anche: chi riesce a scrivere nel ramo comanda la macchina, e la lista dei comandi permessi da sola non basta a fermarlo. Oggi ci sono solo soldi finti. Prima del conto vero: una copia di `ops_agent.py` e di `installa_azioni.py` fuori dal repository, di root, aggiornata solo dal proprietario; il ramo protetto su GitHub;
l'approvazione della versione con il suo identificativo, come già previsto per il conto vero (`conto_vero_versione_approvata`).

### P80 — La prova 348 prima del demo o dei soldi veri (1° gennaio 2027)
Da `audits/reports/2027-01-01-PROVA_348.md`. (1) La quota per posizione: al 10% il 10 ottobre 2025 costa il 54-57% dentro la giornata, al 5% circa il 29%. (2) Lo stop del conto a −35% dal massimo (`bot/portafoglio/demo_binance.py`) scatterebbe quasi sul fondo: con quello stop il 2025 fa −14% e la prova non passa; serve uno stop diverso o la quota più piccola. (3) Togliere 40 ordini entro 53 secondi dalla decima esecuzione, partendo dagli avvisi della borsa e non da un giro a minuti: da misurare sul demo. (4) Le fasce di margine del 10 ottobre 2025 non sono pubblicate: il conto usa quelle di oggi.
Dal regista (1° gennaio): con leva 5 e il 10% per posizione i 50 ordini occupano tutto il margine; con una posizione aperta non ci stanno più tutti. Prima di qualunque demo va scritto quali si tolgono (proposta: prima le monete con meno volume).

### P81 — Dati che spariscono se non si salvano (1° gennaio 2027)
Dalla ricerca dei dati mai usati. Le liquidazioni di Gate si possono rileggere solo per 180 giorni, le cautele di Upbit (`api.upbit.com/v1/market/all?is_details=true`) solo nel giorno, gli scambi di opzioni di Deribit prima del 21 novembre 2024 sono già spariti. Nessuna idea pronta li chiede oggi
e il guadagno stimato delle opzioni è circa 1 USDT l'anno su 1.000: non si fa subito. Da decidere entro marzo 2027 (le liquidazioni di Gate di ottobre 2026 scadono ad aprile).

### P82 — I dati pieni anche per le strategie in corso (1° gennaio 2027)
Le prove nuove usano già i dati pieni (`research/src/lettori.py`). Il pannello comune, che calcola F5, G1 e le altre in corso, ha ancora tre difetti del 2021-2023: il funding di ICP, TLM e BNX è **zero** in 995 giorni (più gennaio 2023 di BNX, non segnato), BNX finisce undici giorni prima, cinque giorni del 2022 mancano a 48 monete.
Effetto misurato due volte, da zero (al 300%, con lo stop): F5 da 96.057 a 99.546 (+3,6%), F5 con la tendenza e il tetto da 1.884.142 a 1.862.533 (−1,1%), G1 da 73.295 a 70.352 (−4,0%), G11 da 135.135 a 143.509 (+6,2%). Nessun anno negativo, cadute e giorni degli stop identici, nessuna decisione diversa nel 2025-2026. Il 2023 di G1 e G11 scende a +4,9%; il voto di G1 sul 2021-2024 va da 2,78 a 2,73 (era già sotto 3).
Da fare con calma: il pannello pieno anche per loro, con i numeri di prima accanto (lo storico in dashboard non si tocca senza il sì del proprietario). I due difetti di BNX si correggono insieme.

### P85 — Due cose piccole nel bot, dalla stessa misura (1° gennaio 2027)
* `bot/portafoglio/f5.py`, `funding_7`: se mancasse un giorno di tassi in mezzo ai sette, varrebbe zero senza avviso. Oggi non succede; va trattato come «non letto». Nel prossimo gruppo di modifiche al percorso degli ordini, con il revisore.
* Una moneta che Binance chiude fra un lunedì e l'altro, con l'avviso arrivato dopo il lunedì, nel paper di F5 resta valutata al prezzo di riferimento anche dopo la chiusura. Sul demo e sul conto vero la chiude Binance. Oggi nessun perpetuo ha una chiusura fissata.

### P83 — Le cose rimandate dalla revisione degli agenti (1° gennaio 2027)
Rapporto `audits/reports/2027-01-01-REVISIONE_AGENTI.md`. Rimandate apposta (un progetto grande alla volta):
* **quando si sposta il periodo chiuso**: il 2026 è finito e il 2025-2026 è stato aperto 18 volte; che cosa succede con il 2027 va deciso con il proprietario prima che servano altri anni mai visti;
* **che cosa si fa se Binance si ferma o blocca il conto** con le posizioni aperte (una riga è nella pagina delle soglie, manca la procedura);
* una spia che avvisi se il vantaggio di una strategia sta finendo: guardando solo il guadagno servono 70-80 settimane;
* un solo modo di contare i giorni nell'esame delle tre aree: prima si conta quante prove cambierebbero esito;
* quanto consumano gli agenti delle tre sessioni: un conto il lunedì, prima di aumentare i giri dello scout;
* la prova della fuga una volta al mese: la prima (1° gennaio) dice che le pagine dei fatti sono pulite, ma una sessione già aperta passa ai suoi agenti la versione di `CLAUDE.md` che aveva in memoria: dopo ogni riassunto si ricontrolla.

### P90 — Interesse aperto e rapporti di tutte le monete (2 gennaio 2027)
I dati delle posizioni furono scaricati solo per le monete entrate fra le 100 più scambiate, nei 30 giorni prima: fuori dalle prime 100 «il dato c'è» vuol dire spesso «sta per entrarci» (nel 2022 51% contro 5% entro 30 giorni; conteggio con `lettori.posizioni`). Oggi la regola è: usarli solo fra le prime 100 (`METODO_PROVE.md`, parte 3 punto 10).
Per usarli su 150 o 200 monete servono circa 200-250 mila file giornalieri dell'archivio pubblico (stima: 1.100 giorni per le monete vive dal dicembre 2021). Non fatto adesso: nessuna prova in corso li usa oltre le prime 100. Si fa quando una ricerca nei dati li chiede. Lo stesso controllo («con quale elenco fu scaricato?») vale per ogni dato vecchio prima di darlo a un modello.

### P89 — Dal controllo sul capitale (2 gennaio 2027, `audits/reports/2027-01-02-CAPITALE.md`)
Nessuna strategia è stata scartata per i 1.000 USDT. Restano tre cose, nessuna urgente: (1) **«Comprare i crolli» prima dei soldi veri**: sotto 937 USDT, o con il Bitcoin sopra 100.000, un conto da 1.000 non riesce a comprare la copertura; servono 2.000, e va misurato il minuto peggiore senza copertura (19 maggio 2021);
(2) **monete di tendenza** con tutte le monete invece di dieci a sorte: servono 5.000 USDT; un conto paper in più accanto, quando la misura in avanti ha abbastanza casi; (3) **idea 314, opzioni sul Bitcoin**: messa da parte anche per il capitale, ma manca soprattutto il dato (niente prezzi prima del 21 novembre 2024).

### P88 — I conti paper al 200%, se il proprietario sceglie il 200% (progetto del 2 gennaio 2027, da fare entro domenica sera dopo la risposta)
Tre conti nuovi nel gruppo `paper_mercato`, accanto agli altri: F5, F5 con la tendenza e il tetto, G1, con 1.000 USDT. Solo `bot/portafoglio/paper_come_demo.py`, niente in `demo_binance.py`:
* una riga in `STRATEGIE` con la leva del conto; prima di ogni giro il conto scrive in `data/paper_mercato/` una copia della decisione alla sua leva e legge quella;
* F5 e G1: pesi del paper (150% per lato) per 2/3. **F5 con il tetto no**: il tetto è il 50% del conto a qualunque leva (così è nella ricerca), quindi si parte da `paper_f5t.json` diviso 1,5 e si rifà `f5.tetto_per_moneta(pesi, 0.5, 1.0)`;
* la copia porta lo stesso giorno della decisione e si scrive in un colpo solo; se la decisione manca o è rotta, nessuna copia nuova;
* prima decisione lunedì 4 gennaio; test con le tre strategie, revisore, ok del proprietario al riavvio (mai fra le 23:30 e le 01:45 UTC);
* `gate2/confronto_giorni.py` ha già `--leva 2`; in dashboard una riga «al 200%» accanto alla strategia, senza toccare lo storico.

### P87 — Prima di aprire il periodo chiuso della 357 (1° gennaio 2027)
Solo se il proprietario dice di aprire: il programma `research/insieme/prova_357_chiuso.py` non avvisa se mancano candele orarie di F5 (togliendole a 10 monete fra le più tenute A va da 313% a 263% l'anno senza nessun messaggio). Da fare prima: contare il peso senza ore e il funding stimato e fermarsi sopra una soglia scritta prima; aggiungere le colonne al minuto e a 20 posizioni; consenso esplicito del proprietario scritto nel programma, non un ritocco al controllo.

### P86 — Il blocco delle prove indipendenti ferma due comandi innocui di chi scrive le idee (1° gennaio 2027)
Visto stasera: tre comandi di uno scout fermati senza motivo. Cause, in `.claude/hooks/prove_indipendenti.py`: `_LARGHE` prende per il comando `find` anche il metodo Python `.find(`; `_UN_FILE_DI_CODICE` non riconosce `grep "a\|b" file.py` perché si ferma alla barra. Correzione pronta: `(?<![.\w])` davanti a `find` e, prima del controllo, togliere la stringa cercata dopo `grep`. I nomi vietati si cercherebbero sempre in tutto il testo, quindi non si apre niente. Non fatta: allenta una protezione voluta dal proprietario, serve il suo sì. Intanto i conteggi fermati li fa chi verifica le regole.

### P84 — FATTO il 1° gennaio 2027: la ricerca giorno per giorno per F5, F5 con la tendenza e il tetto, G1
`python3 -W ignore -m gate2.confronto_giorni` (ogni lunedì, e quando serve): rifà i pesi con le regole del bot, legge il valore dei conti paper da `docs/state.md` e scrive `gate2/confronto_giorni.md`. Controllato sui conti del 21-25 dicembre del controllore: F5 con la tendenza e il tetto identico. Il pannello arriva a due giorni fa: gli ultimi giorni si aggiungono al giro dopo.

### P79 — L'installatore: quello che resta (31 dicembre 2026)
**Primo uso vero il 31 dicembre, 14:31 UTC: riuscito** (versione 0536da50, 59 secondi, prova a posto, `ops/results/0914`); il blocco dell'agente provato in una sessione vera.
Da `reviews/reports/2026-12-31-installatore.md`. (1) **Il primo demo delle azioni si installa ancora a mano** (C526): la sua `--prova` non carica strategia né librerie, e `installa.sh` aggiorna le librerie del servizio acceso. Prima di aprirlo: una prova che carica davvero tutto, e il ritorno anche delle librerie. (2) Mentre installa (al massimo 15 minuti) `ops_agent` non fa altro: si fermano la guardia del bot e i
file che chiudono tutto (C536). Da risolvere prima del conto vero, insieme a P78. (3) Senza la riga fissa basta un APPROVE in un rapporto senza richieste di correzioni (C541), e un ritocco salvato insieme al rapporto passa per rivisto (C542): il guardiano scriva sempre la riga fissa e le impronte.

### P77 — Il conto delle monete di tendenza: i bassi rimasti dalla revisione (31 dicembre 2026)
Dal rapporto `reviews/reports/2026-12-31-paper-monete-di-tendenza.md` (APPROVE alla seconda passata). Non fermano niente:
* C520, in parte: con un buco della raccolta fra uno e sette giorni entrano insieme anche monete entrate in lista giorni prima. È lo stesso della ricerca: si guarda solo se la raccolta si ferma davvero.
* C521: finché il gruppo non è completo (al massimo mezz'ora) lo stop della venduta non si guarda.
* C523: una gamba comprata, non scritta e seguita da oltre mezz'ora di fermo resta fuori dal caso. Finestra di millesimi di secondo; cura: cercare alla borsa anche le monete candidate, non solo la venduta.
* A 30 casi (circa l'8 gennaio) serve il confronto fra il conto e il calcolo con le stesse monete: i prezzi di ogni caso sono su Firebase e nelle righe «Monete di tendenza» dello stato della macchina.
