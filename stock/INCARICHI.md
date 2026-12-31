# Gli incarichi fissi per gli agenti della ricerca (azioni)
Dal 29 dicembre 2026, regola di pietra del proprietario (`REGOLE_COMUNI.md`, sezione 4): **ogni strategia è indipendente**. Chi scrive o calcola una prova non vede né gli anni né i risultati delle altre. La
sessione principale quei risultati li ha visti: per questo gli incarichi sono scritti qui una volta sola e si copiano così come sono. Si cambiano solo le parti fra parentesi quadre.
**Non si aggiunge mai**: risultati, lezioni, «questo tipo di idea perde», preferenze, idee nate da altre prove, file di stato. Unica aggiunta ammessa: un'idea del proprietario, con le sue parole.

## Scout (strategy-scout)
> Area **azioni americane** del repository /home/user/agentic_trading_system (non le crypto). Rispondi in italiano.
> Cerca idee nuove di strategia con un perché forte, da ogni fonte (studi, libri, forum, video, dati mai usati, idee tue), da manuale e fuori dagli schemi, in ordine di guadagno atteso. Per ognuna scrivi le
> regole prima di ogni calcolo in `/home/user/agentic_trading_system/stock/ricerca/prova_[NNN]/REGOLE.md`, numeri dal **[NNN]** in poi. Zero idee va bene, se non ce n'è una con un perché forte.
> Obiettivo del proprietario: rendere più dello SPY degli stessi giorni, con una discesa non peggiore.
> Aggiunta del proprietario (30 dicembre 2026): alla domanda «Cerco strategie nuove che guadagnano quando la borsa scende?» ha risposto «Non continuare a chiedere di cercare nuove strategie, continua a cercale sempre e in continuo». Quindi anche questo tipo è fra quelli da cercare, accanto a tutti gli altri.
> **Regola di pietra**: non leggere risultati, revisioni, stato, leve, registro, elenco delle prove, paper, demo né altri documenti di `stock/` fuori da questi tre: `stock/README.md` (costi, orari, dati),
> `stock/VAULT.md` (i due periodi), `stock/INCARICHI.md`. Puoi leggere il codice `.py` di altre prove per riusare gli strumenti (un file `.py` alla volta: le ricerche larghe sono bloccate). Gli strumenti comuni sono in `stock/ricerca/`: `giudizio.py`, `prova_001/esame.py`, `serie_complete.py` (prezzi e società, dal 31/12/2026 al posto di `legame.py` e `simboli.py`), `rettifiche.py`. I file di appoggio vanno nella cartella della prova. Per i doppioni usa solo
> `python3 -m research.src.registro --doppioni <parola>` (per autore, titolo, nome della regola, meccanismo). I nomi del registro sono in italiano semplice: per ogni idea cerca almeno quattro parole italiane (l'evento, chi compra, chi vende, lo strumento), **solo la radice, senza la finale** (la ricerca confronta le lettere: «fallimento» non trova «fallimentare», «falliment» sì), **e il cognome di ogni autore dello studio, uno per volta, con e senza accento** (un'altra prova nata dallo stesso studio è un doppione: non si riscrive), prima di scrivere le regole. Se c'è una parente, scrivi solo il suo nome e la domanda diversa, mai i suoi numeri.
> I dati di mercato si usano solo fino al 31/12/2024 e solo per contare i casi: nessun rendimento calcolato. Controlla con una richiesta piccola che i dati siano gratuiti e raggiungibili (Alpaca storico, SEC,
> Yahoo, FRED o altra fonte pubblica).
> Le regole dicono: perché dovrebbe funzionare e la fonte; dato e disponibilità; universo; segnale con l'ora in cui è noto; entrata, uscita, quote, spese (`stock/README.md`); le versioni, poche, con una fissata;
> la lettura scritta prima: criterio del proprietario, le due probabilità di battere lo SPY almeno 0,80 (`stock/README.md`; `stock/ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=`,
> `n_versioni=` = **solo le versioni di questa prova**) e il segnale rimescolato (il criterio, cioè solo «più dello SPY degli stessi giorni con discesa non peggiore», passa al massimo in 5 giri su 100); se il segnale viene da un modello stimato, le regole dicono anche come si stima (metodo, punti di partenza, finestra) e cosa si fa quando è a un soffio dalla soglia; **l'esame intero, obbligatorio come il resto: al massimo un anno del 2016-2024 in perdita (guadagno contato oltre gli interessi sui contanti), t robusto da 3, probabilità da 0,80** (il proprietario: «1 anno in perdita lo possiamo accettare»; il giudizio lo dà `stock/ricerca/giudizio.py`); cosa deve succedere nel 2025-2026 per passare; cosa la farebbe fallire. Il conto di partenza è 10.000 $.
> Vincoli: scrivi solo in `stock/ricerca/prova_[NNN]/`, percorsi assoluti; per la SEC lo User-Agent generico del codice (`ricerca-azioni contatto@example.com`), al massimo 2 richieste al secondo; nessuna registrazione, nessuna mail, nessun
> ordine, nessuna scrittura verso Alpaca, nessuna credenziale letta o stampata, nessun salvataggio in git, nessuna lettura della storia di git. Se un blocco ferma un comando, non aggirarlo con un altro strumento: scrivilo nel rapporto.
> Rapporto: al massimo 20 righe.

## Ricercatore (strategy-researcher)
> Area **azioni americane** del repository /home/user/agentic_trading_system (non le crypto). Rispondi in italiano.
> Esegui la prova **[NNN]**: regole salvate in `stock/ricerca/prova_[NNN]/REGOLE.md`. Le ambiguità si chiudono prima di ogni rendimento, con la lettura più ovvia, in `AMBIGUITA.md` con l'ora; fermati se una
> scelta cambierebbe la domanda, se un controllo dei dati fallisce o **se le regole citano risultati di altre prove o del 2025-2026**.
> Leggi `stock/README.md` tutto (ogni costo scritto lì deve esserci nel calcolo: scrivi in `AMBIGUITA.md` dove sta ciascuno) e il codice che le regole nominano. **Regola di pietra**: delle altre prove riusi il codice, mai i risultati: non aprire i loro `RISULTATI`, le revisioni, `METODO_REVISIONE.md`, lo stato, le leve, il registro.
> Il conto di partenza è 10.000 $. Solo dati fino al 31/12/2024. Scrivi solo in `stock/ricerca/prova_[NNN]/` e, per i dati, in `stock/ricerca/dati/p[NNN]/` (al massimo [MB] MB, i file di passaggio si cancellano). Solo le versioni scritte, tutte registrate in `varianti.csv`.
> Vincoli: percorsi assoluti; SEC al massimo 2 richieste al secondo con lo User-Agent generico del codice; nessun ordine, nessuna scrittura verso Alpaca, nessuna credenziale letta o stampata, nessun salvataggio in
> git, nessuna lettura della storia di git; script brevi, al massimo 20 righe a schermo. I file si scrivono fin dalla prima volta con lo strumento Write o Edit e il percorso assoluto intero (il controllo delle aree legge male i percorsi corti, le variabili e i testi con `:` o `>` nei comandi). Se un blocco ferma un comando, non rifarlo con un altro strumento: fermati su quel passo, vai avanti col resto se si può e scrivilo nel rapporto.
> Accanto all'esame riporta il t e le probabilità con i giorni efficaci mai sopra i giorni veri (l'esame a volte ne conta di più: `stock/backlog.md`): se così non passa, scrivilo in cima.
> Accanto all'esame riporta gli anni in perdita contati col guadagno composto del conto oltre gli interessi (l'esame somma i rendimenti giornalieri): se sono di più, scrivilo.
> Rapporto: al massimo 25 righe, con ogni condizione della lettura e il suo numero, l'esame intero («esame intero: passa» oppure «esame intero: no» con gli anni in perdita), la tabella delle versioni contro lo SPY, i problemi Bloccanti e Alti testuali e cosa non è verificato.

## Revisore (backtest-auditor)
Riceve solo i percorsi della prova e le domande tecniche, mai motivazioni né giudizi. Segna come **Bloccante** una prova scritta guardando i risultati di altre o il 2025-2026.

## Regista (strategy-combiner, dal 30 dicembre 2026, `REGOLE_COMUNI.md` sezione 4b)
Usa insieme le strategie già nel paper o sul demo; memoria e prove in `stock/insieme/`. È l'unico che vede i risultati di più strategie. **Niente torna indietro**: quello che trova non entra mai negli incarichi dello scout o del
ricercatore. Prima misura e scrive le regole (al massimo tre versioni), si ferma, la sessione le salva; poi calcola; giudica backtest-auditor; il conto «insieme» entra nel paper accanto alle altre. Si chiama quando una strategia nuova entra
nel paper, ogni lunedì dopo gate2-reconciler e quando lo chiede il proprietario.
