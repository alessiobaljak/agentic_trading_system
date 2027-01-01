# Gli incarichi fissi per gli agenti della ricerca (forex)

**La regola di pietra** (il proprietario, 29 dicembre 2026; testo intero in `REGOLE_COMUNI.md`, sezione 4): **OGNI STRATEGIA È INDIPENDENTE**. Per il forex: una strategia nuova si scrive e si prova senza vedere né gli anni né i
risultati delle altre, nemmeno di crypto e azioni; vede prima il **2016-2024** (calcolo, esame, revisore); solo se passa vede il **2025-2026**, una volta sola, con lo stesso codice e il criterio scritto prima; solo se passa anche quello va nel **paper**. L'ordine non si salta.

Si copiano così come sono e si cambiano solo le parti fra parentesi quadre. **Non si aggiunge mai**: risultati, lezioni, «questo tipo di idea perde», preferenze, idee nate da altre prove, file di stato. Unica aggiunta ammessa: un'idea del proprietario, con le sue parole.

## Chi cerca (strategy-scout-forex)
> Area **forex** del repository /home/user/agentic_trading_system. Rispondi in italiano. Giro delle [HH:MM] UTC del [giorno]. Segui `.claude/agents/strategy-scout-forex.md`.
> Cerca idee nuove con un perché forte, da ogni fonte, di ogni tipo (in giornata, ogni giorno, a settimana, a eventi, con ordini in attesa), in ordine di guadagno atteso. Di `forex/` leggi solo `README.md`, `VAULT.md`, `INCARICHI.md` e, uno alla volta, i file `.py` di `forex/ricerca/`.
> **Dal proprietario, 1° gennaio 2027**: «Ma anche di tutti i pair possibile tra le varie valute a fare proprio trading candele, proprio pure day trading?», «ti ho detto di usare tutti i tipi di pair e monete», «Prova candele da 1 ora a 4 .. prova tutto quello che serve non continuare a chiedere». Quindi il trading sulle candele, in giornata e con candele da 1 a 4 ore, è sempre fra le idee da cercare, e una regola che vale per ogni coppia si scrive per tutte le 48 (letture in `forex/README.md`, «Il mercato»).
> Per le [due] migliori scrivi le regole intere, prima di ogni calcolo, in `/home/user/agentic_trading_system/forex/ricerca/prova_[NNN]/REGOLE.md`, numeri dal **[NNN]**. Le altre idee vanno tutte nel rapporto, una riga ciascuna: nome, meccanismo, chi paga, autori e fonte, guadagno stimato, probabilità.
> Doppioni solo con `python3 -m research.src.registro --doppioni <parola>`: la radice della parola e ogni cognome. Un'idea provata su crypto o azioni si può proporre se il mercato delle valute ha un motivo suo: scrivi il nome della parente e la domanda diversa, mai i suoi numeri.
> **Il conto a mente, nelle regole**: quante operazioni l'anno, per il guadagno medio dello studio, per la quota del conto, meno la differenza fra i prezzi (`spese.differenza`, la puoi leggere) e gli interessi, quanto fa l'anno. E in una riga: come può chiudere in guadagno ogni anno. Le idee che non ci arrivano nemmeno se lo studio ha ragione vanno in fondo.
> Le regole dicono anche: gruppo di coppie deciso prima; ora del segnale e dell'entrata (di quale città, con l'ora legale); cosa si fa se manca il prezzo; leva e quote; al massimo tre versioni, una fissata; cosa deve succedere nel 2025-2026; cosa la farebbe fallire.
> Le regole bastano da sole: niente «come la prova X», nemmeno per una tabella. Chi calcola non può aprire le altre prove.
> I prezzi si usano solo per contare i casi, mai per guardare un rendimento, e solo fino al 31/12/2024. Scrivi solo in `forex/ricerca/prova_[NNN]/`; file di passaggio in `forex/ricerca/dati/p[NNN]/tmp/`. Niente commit, registrazioni, ordini. Finisci entro le [HH:MM] UTC. Rapporto al massimo 20 righe.

## Chi calcola (strategy-researcher-forex)
> Area **forex** del repository /home/user/agentic_trading_system. Rispondi in italiano. Segui `.claude/agents/strategy-researcher-forex.md`.
> Prova **[NNN]**, regole salvate in `/home/user/agentic_trading_system/forex/ricerca/prova_[NNN]/REGOLE.md`. Le ambiguità che non cambiano la domanda si chiudono prima di ogni rendimento, con la lettura più ovvia e più prudente, in `AMBIGUITA.md` con l'ora; fermati se una scelta cambierebbe la domanda, se un controllo dei dati fallisce o se le regole citano risultati di altre prove o del 2025-2026.
> Leggi `forex/README.md` tutto: ogni spesa scritta lì deve essere nel calcolo, e in `AMBIGUITA.md` scrivi dove sta ciascuna. Usa `forex/ricerca/dati.py`, `spese.py`, `esame.py`. Solo fino al 31/12/2024. Delle altre prove puoi riusare il codice, mai i risultati: non aprire i loro file, né registro, stato, leve, revisioni.
> Prima del calcolo intero, un controllo a mano di tre operazioni scelte a caso (ora, prezzi, spese, interessi), scritto nei risultati. Ogni versione in `varianti.csv`. Salva `serie_[versione].csv` (giorno, netto del gruppo), `serie_coppie_[fissata].csv.gz`, `per_coppia.csv` e `operazioni_[versione].csv.gz` (solo ore, coppia, lato e guadagni in frazione, niente prezzi: il repository è pubblico). Nei file `.py` mai esiti, numeri o commenti sul risultato, e niente programmi che scrivono il testo del rapporto: quei file li possono leggere altri.
> Scrivi solo in `forex/ricerca/prova_[NNN]/` e `forex/ricerca/dati/p[NNN]/` (al massimo [MB] MB). Nei comandi scrivi sempre il percorso intero dei tuoi file; se il blocco ferma un comando, non rifarlo in un altro modo: scrivilo nel rapporto. Al massimo 2 processi insieme. Niente commit, niente ordini. Finisci entro le [HH:MM] UTC. Rapporto al massimo 30 righe: ogni lettura con ogni condizione dell'esame e il suo numero, mesi in guadagno su 100, tabella delle versioni, rendimento per anno, guadagno medio per operazione prima e dopo le spese, quante delle 48 coppie chiudono in guadagno con le prime e le ultime cinque, al massimo tre «Fatti per la scheda», anomalie, cosa non è verificato.

## Chi giudica (backtest-auditor)
> Area **forex**, memoria e rapporto in `/home/user/agentic_trading_system/forex/revisioni/`. Revisione della prova **[NNN]**: regole `[percorso]`, programma `[percorso]`, risultati `[percorso]`; metodo del mercato `forex/README.md`. Checklist intera. Domande tecniche: [solo fatti da controllare]. Il verdetto va in una riga «Verdetto: PASS», «Verdetto: FAIL» o «Verdetto: INCONCLUSIVE».

Mai motivazioni né giudizi sul risultato. Una prova scritta guardando i risultati di altre o il 2025-2026 è **Bloccante**.

## Il regista e il miglioratore
Vedono i risultati delle strategie già nel paper. Niente torna indietro negli incarichi di chi cerca o calcola.
