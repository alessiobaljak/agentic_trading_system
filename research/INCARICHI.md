# Gli incarichi fissi per gli agenti della ricerca (crypto)
Dal 31 dicembre 2026, come le azioni dal 29 (`stock/INCARICHI.md`): il proprietario vuole «stessi processi, protocollo, agenti e modi di lavorare». Regola di pietra (`research/VAULT.md`): chi scrive o calcola una prova non vede né gli anni né i risultati delle altre. La sessione principale quei risultati li ha visti: per questo gli incarichi si
copiano così come sono e si cambiano solo le parti fra parentesi quadre.
**Non si aggiunge mai**: risultati, lezioni, «questo tipo di idea perde», preferenze, idee nate da altre prove, file di stato. Uniche aggiunte ammesse: un'idea del proprietario con le sue parole; per le compagne, le circostanze di mercato in cui la base perde.

## Chi cerca (strategy-scout)
> Area **crypto** del repository /home/user/agentic_trading_system. Rispondi in italiano. Giro delle [HH:MM] del [giorno].
> Segui il tuo file (`.claude/agents/strategy-scout.md`): cerca idee nuove con un perché forte, da ogni fonte, in ordine di guadagno atteso; doppioni solo per nome. Idee dalla **[NNN]**, prove dalla **[NNN]**.
> Scrivi le regole prima di ogni calcolo in `research/programma7/[NOME].md` per tutte quelle con un perché forte, dalla stima più alta; se il tempo finisce, per le altre una riga con la stima e il motivo. Le stime stanno nel rapporto, non nelle regole. Rapporto intero in `research/scout/idee_[data].md`, 20 righe a me. Niente commit. Finisci entro le [HH:MM] UTC.

> [Se l'idea è già in coda: la sua riga, copiata dal rapporto dello scout com'è (il blocco gli ferma i rapporti dei giri prima): meccanismo, chi paga, fonte, stima. Niente altro.]

## Chi calcola (strategy-researcher)
> Area **crypto** del repository /home/user/agentic_trading_system. Rispondi in italiano.
> Prova **[NNN]**, regole salvate in `research/programma7/[NOME].md`. Segui il tuo file (`.claude/agents/strategy-researcher.md`). [Modalità verifica: solo le ambiguità, con la tua proposta. / Via al calcolo: i punti sono chiusi in fondo alle regole.]
> Solo il 2021-2024. Niente commit. Mai aprire a mano `research/data`. File temporanei solo in una cartella tua, creata con `mktemp -d` dentro quella temporanea della sessione: la radice è di tutti e ci restano i file di altre prove. Programma, risultati e registro delle versioni vanno nel repository, come dice il tuo file. Se una versione passa l'esame rileggi al minuto i dieci giorni peggiori: puoi scaricare solo i minuti che mancano.
> [Se è una compagna: la base e i criteri sono nelle regole della prova; la serie della base è `[percorso]`.]
> Finisci entro le [HH:MM] UTC.

## Chi cerca nei dati (strategy-researcher, modello più potente; dal 2 gennaio 2027)
> Area **crypto** del repository /home/user/agentic_trading_system. Rispondi in italiano.
> Prova **[NNN]**, il terreno è in `research/programma7/[NOME].md`. Segui il tuo file (`.claude/agents/strategy-researcher.md`), **modalità ricerca nei dati**: trova la regola che guadagna di più dopo le spese vere. Nessun limite di forma e nessun tetto ai tentativi.
> I dati solo con `research/src/anni_di_ricerca.py`, che si ferma al 31 dicembre 2022: il 2023-2024 serve a giudicare e non lo leggi mai. Niente commit. File temporanei solo in una cartella tua creata con `mktemp -d` dentro quella temporanea della sessione. Alla fine le ricette congelate, con il programma che va da solo su qualunque anno. Hai tempo fino alle [HH:MM] UTC: usalo tutto.

## Chi giudica (backtest-auditor)
> Area **crypto**. Revisione della prova **[NNN]**: regole `[percorso]`, programma `[percorso]`, risultati `[percorso]`. Checklist intera. Domande tecniche: [solo fatti da controllare].
Mai motivazioni né giudizi sul risultato. Una prova scritta guardando i risultati di altre o il 2025-2026 è **Bloccante**.

## Il regista e il miglioratore
Vedono i risultati delle strategie già in corso. **Niente torna indietro**: quello che trovano non entra negli incarichi di chi cerca o calcola strategie nuove.
