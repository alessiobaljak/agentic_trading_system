# Secondo demo: chiusa anche la 20, il conto resta senza strategie; il conto insieme 224 spento nel paper (2 gennaio 2027)

### Riepilogo e verdetto
**APPROVE.** Nessun Bloccante, nessun Alto. Un Medio sulla pagina e sei Bassi: non fermano né il salvataggio né l'installazione.

Al primo giro il programma nuovo vende tutte le 27,1539 quote di SPY, quantità esatta, e da lì non ordina più niente. In nessuna delle prove ha comprato qualcosa, è andato sotto zero o ha venduto più di quello che c'era. Se la vendita va male, il giro dopo la riprende da solo.

### Oggetto
* Lavoro non salvato, letto con `git diff` (la storia di git dell'area resta chiusa). Impronte rivedute (sha256, prime 12 cifre): `stock/demo2/esegui.py` 15b3245abbaa, `stock/paper/ordine.py` b4e529b5d52c, `stock/demo2/test_esegui.py` bf49153bbc04, `stock/demo2/macchina/test_macchina.py` 346ecb86a8d2.
  Uguali alla revisione di stamattina: `macchina/avvia.py` 69602b4ed343, `macchina/controllo.py` 972e49c06e89, `stock/demo2_dashboard.py` 0ec439ce1c63, `stock/paper/aggiorna.py` 559f9b0686e0. L'approvazione vale per questi file.
* Nel codice degli ordini cambia **una riga**: la 20 entra in `CHIUSE` (`stock/demo2/esegui.py:89`), più il suo commento. Il resto sono prove, testi, pagina e una riga del paper (`stock/paper/ordine.py:17`).
* Decisione del proprietario: «Perché chiedi ancora di spegnerle se ti ho già detto la regola! Fallo se queste perdono dal 2021 a oggi», 2 gennaio 2027, scritta in `stock/STATO.md:656`. I numeri tornano: la 20 a leva 2 fa −8,94% nel 2022 (`stock/paper/confronto_spy.csv`), la 224 fa −10,30% nel 2022
  (`stock/insieme/risultati_224/per_anno.csv`). Le due che restano accese, la 176 e la regola sul VIX, non hanno anni in perdita dal 2021.
* Conto vero del demo, letto oggi: 27,1539 SPY, tutte libere da vendere, nessun altro titolo, nessun ordine aperto.

### Le sei domande
| Domanda | Esito | Prova |
|---|---|---|
| 1. Vende tutto lo SPY e non compra niente | sì | lunedì alle 15:33 vende 27,1539; niente SPY, BOXX, IEF; provato fino al 9 febbraio, compresi l'8 e il 25 gennaio, quando la regola sarebbe entrata e uscita. Mai corti (`esegui.py:677`, `:699`) |
| 2. Vendita respinta, parziale o non chiusa | la riprende | nove casi sotto |
| 3. Tutte chiuse: niente divisioni per zero o liste vuote | regge | interessi a zero, pagina a zero strategie, allarmi spenti, controllo dell'installatore e prova a secco passano, prima e dopo la vendita; i tipi della pagina tornano |
| 4. Una fonte non arriva | la vendita parte lo stesso | Yahoo giù, prezzo di BOXX o dell'IEF mancante o vecchio: vende alle 15:33. Fa eccezione il prezzo dello SPY stesso (Basso 1) |
| 5. I giri dopo | nessun ordine, nessun allarme | 26 giorni di borsa di fila, due orari al giorno |
| 6. Primo demo e resto del paper | uguali | nessun file di `stock/servizio` toccato; `MAI_PARTITE` lo legge solo l'ultimo pezzo di `aggiorna.py` (`:1982`), che salta la 224 e basta |

**Vendita andata male, lunedì 4 gennaio** (giro intero della macchina, Alpaca finto)
| Caso | Cosa succede |
|---|---|
| rifiutata da Alpaca a tutti e due gli orari, o mai arrivata | allarme; martedì vende 27,1539 |
| accettata e poi respinta | allarme; martedì vende 27,1539 |
| risposta persa ma ordine eseguito | nessuna seconda vendita; alle 15:43 i conti tornano |
| eseguita al 40% e chiusa | 16,2923 quote restano alla 20; martedì le vende |
| eseguita al 40%, aperta, scaduta la sera | uguale |
| ancora aperta dopo 60 secondi, eseguita dopo | martedì la registra, nessun altro ordine |
| incastrata tre giorni | allarme ogni giorno, nessun doppione; quando si chiude vende il resto |
| quote toccate a mano | si ferma con allarme, non ordina |

**Se non si installa in tempo lunedì**: la versione di oggi vende lo SPY da sola (la regola esce proprio il 4 gennaio) e compra circa 82 quote di BOXX. La versione nuova le vende al primo giro, anche senza il prezzo di BOXX, e se la vendita è rifiutata o parziale riprova il giorno dopo. Provato in quattro casi.

**Guasti a caso** (`caso_lungo.py`): 30 partenze (solo SPY, solo BOXX, più strategie insieme), 26 giorni ognuna, 1.560 giri, 120 ordini, tutti vendite. Parti uguali al conto ogni giorno; al più tardi dal primo giorno senza guasti il conto è vuoto e non si ordina più.

### Checklist A–F
**A. Limiti e interruttori.** `hard_limits.py`: non applicabile (area azioni). Leva, tetto dell'ordine, finestra, lista dei simboli: OK, invariati (`esegui.py:48-75`). `CHIUSE` è una costante nel codice, non un'impostazione: OK. Parametri dalla dashboard: non applicabile, non ce ne sono. Interruttore `FERMO`: OK, provato; ferma
anche la vendita, come sempre, quindi non va messo prima che il conto sia vuoto. Pulsante che chiude tutto: non c'è (già nel backlog); questa modifica fa lo stesso lavoro.

**B. Ordini.** Quantità esatta del conto: OK (`:683`). Identificativo unico per giorno e simbolo, riusato: OK, nessun doppione. Solo vendite e mai sotto zero: OK. Stop per posizione: non applicabile, il conto si svuota. Leva e tipo di margine: non applicabile.

**C. Stato e resilienza.** Posizione vera contro lo stato prima di ogni giro: OK (`avvia.py:95`). Ordini in volo riconciliati: OK. Firebase giù non ferma la vendita: OK, `avvia.py` scrive su Firebase dopo il giro. Tentativi senza fine: OK, due al giorno. Prezzo dello SPY mancante: PROBLEMA (Basso 1).

**D. Separazione dal conto vero.** OK, righe non toccate: solo l'indirizzo del demo, nessun rimando, impronta del conto, chiavi dei soldi veri rifiutate.

**E. Segreti.** OK: nessuna chiave nelle modifiche, nelle prove o in questo rapporto. Permessi delle chiavi e regole pubblicate su Firebase: da confermare con il proprietario, come già scritto.

**F. Test.** OK, rilanciati da me:
* `python3 -m pytest stock/demo2/test_esegui.py stock/demo2/macchina -q`: 159 passati;
* pagina, regole, base, installatore, anni in perdita, agenti: 93 passati; primo demo, aree e fonti del paper: 177; notte: 53;
* cinque errori messi apposta su una copia: le prove li trovano tutti e cinque (compresi «la 20 non è fra le chiuse» e «compra BOXX anche se chiusa»).

### Problemi
**Medio 1. Finché lo SPY non è venduto, la pagina non dice più se un giro manca** (`dashboard/app/components/stock/elenco.ts:56`; `StrategieAzioni.tsx:39`; `DettagliAzioni.tsx:94`). Con `demo20` fra le spente nessuna scheda usa più il secondo conto, e spariscono l'avviso «Un giro manca» e il riquadro degli ordini. Gli allarmi scritti
dalla macchina restano in cima. Scenario: lunedì l'orario automatico del secondo demo non parte; nessun programma gira, quindi nessun allarme, e 19.600 $ di SPY a leva 2 restano lì senza che niente lo dica, tranne una nota in Archivio. Correzione: mostrare l'avviso finché una parte ha quote o fondo
(`tutte.demo2.parti.some((p) => p.dentro || p.fondo)`). Se non la si fa prima, **la sessione guarda lunedì sera che le quote siano zero**.

**Basso 1. Il prezzo dello SPY serve ancora** (`esegui.py:145`, `:983`, `:1017`). Se manca o è vecchio a tutti e due gli orari, la vendita slitta di un giorno con allarme; e a conto già vuoto lo stesso guasto dà «errore» e «non c'è stato nessun giro» per un conto senza strategie. Provati tutti e due. Per vendere tutto il prezzo non serve, come già
per BOXX. Correzione, con la prossima modifica: in `serve` lo SPY come l'IEF, e niente blocco per il prezzo quando si vende tutto.

**Basso 2. La prova d'installazione chiede ancora Yahoo** (`macchina/avvia.py:253`), che non serve più a nessuna strategia. Se in quel momento non risponde, l'installatore rimette la versione di prima. Provato. Non è pericoloso: si rilancia.

**Basso 3. `macchina/controllo.py:37` rifiuta uno stato con tutte le parti vuote** («la pagina non torna»). Riprovato oggi, già nel backlog. Ora conta di più, perché il conto resterà vuoto: non copiare lo stato della macchina in `stock/demo2/stato.json` finché non è corretto.

**Basso 4. La domanda `spegni-feste-insieme` è ancora aperta in `domande/azioni.json`.** È proprio quella per cui il proprietario ha protestato. Va tolta nello stesso salvataggio.

**Basso 5. Testi rimasti indietro**: `DettagliAzioni.tsx:93` («spente il 31 dicembre»); `stock/paper/README.md:5-6` (la 224 ancora «in corso»); `stock/paper/confronto_spy.py:52` (la 20 manca in `TOLTA_DAL_DEMO`, quindi la tabella la scrive ancora «demo 2», e la riga `k == "20"` ha il posto scritto a mano). `scripts/parita_aree.py:88` tiene la 224
fra le eccezioni: lo cambia la sessione custode, che va avvisata.

**Basso 6. Nessuna prova del repository fa il giro intero con la configurazione vera**: `test_tutte_chiuse_si_svuota_e_non_ordina_piu` gira con `PARCHEGGIANO` vuoto. Il pezzo che conta è coperto da un'altra prova. Correzione: aggiungere lì `PARCHEGGIANO_VERE`.

### Invarianti modificati
| Invariante | Prima | Adesso |
|---|---|---|
| Strategie del secondo demo che possono comprare (`esegui.py:89`) | la 20 | **nessuna** |
| Esposizione massima voluta del secondo demo | circa 20.000 $ | **zero** |
| Acquisti di BOXX | quando la 20 è fuori | **mai**; si vende quello che ci fosse |
| Linee accese nel paper | 176 e 224 | 176 |

Tutti gli altri invariati. L'area azioni non ha un file con la mappa del percorso degli ordini: valgono queste righe e quelle dei rapporti del 31 dicembre e del 2 gennaio.

### Decisioni per Alessio
Nessuna. Da sapere: per riaccendere una strategia su quel conto servono il percorso intero, il suo sì e una nuova revisione.

### Domande aperte
Nessuna nuova. Lo stato vero sulla macchina da qui non si vede: se non tornasse con il conto, la prova dell'installazione non passa e resta la versione di prima.

### Per l'installazione
* Salvare questo rapporto insieme al codice o dopo, mai prima. Serve un ordine nuovo in `ops/installazioni/azioni.json`: versione nuova, questo rapporto, e scritto che **spegne la 20** con le parole del proprietario.
* Lunedì l'installatore rifiuta dalle 18:10 alle 18:55 e dalle 21:10 alle 22:10 italiane.
* Dopo, non spegnere l'orario automatico e non mettere `FERMO` finché il conto non è vuoto.

### Cosa ho eseguito e cosa no
* Eseguito: le prove dette sopra; 24 casi e la simulazione a caso (`repro_demo2_chiusura20/casi.py` e `caso_lungo.py`, con il finto Alpaca di `repro_demo2_boxx/finto.py`); il controllo dell'installatore sulla copia dei soli file; il controllo dei tipi della pagina, senza errori.
* Sul conto demo vero, **solo lettura** e invio degli ordini tolto dal programma: «PROVA, TUTTO A POSTO», venderebbe 27,1539 SPY e nient'altro. Lo stato della parte l'ho ricostruito dalle quote del conto.
* Non eseguito: gli installatori, la pagina in un browser, il giro del paper (solo letto), lo stato vero della macchina (non lo vedo).

INSTALLABILE: demo2
