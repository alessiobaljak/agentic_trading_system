# Le risposte del proprietario date dalla dashboard (30 dicembre 2026)

### Riepilogo e verdetto
**APPROVE per il commit e per la pubblicazione della regola** (nessun Bloccante, nessun Alto). Un Medio, **C497**, da correggere preferibilmente
nello stesso commit (tre righe); Bassi C498-C501.
Il percorso degli ordini non cambia: `bot/`, `ops/`, `bot/risk/` e `firebase/firestore.rules` non sono toccati, il bot non legge `/risposte`, le regole fuori dal blocco
nuovo sono identiche a prima.

### Oggetto
Branch `claude/brave-albattani-1b12fv`, modifica non committata sopra `a0d642d`. Impronte md5 dei file rivisti:
- `firebase/database.rules.json` cedb5962 (blocco `:66-83`)
- `scripts/leggi_risposte.py` 7f5fc59f (nuovo)
- `.github/workflows/snapshot.yml` 0186d0f4 (`:37-42`, `:52`)
- `dashboard/app/lib/domande.ts` 8f023613, `dashboard/app/components/domande/Domande.tsx` 2b65d62c
- `tests/test_conto_vero.py` 906e3725, `tests/test_dashboard_agenti.py` efa3ef47, `domande/README.md` f5733b85
Invariati: `hard_limits.py` 841f04e6, `conto_vero.py` 87103879, `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `firestore.rules` 59415a98.
Invarianti coinvolti: chi può scrivere su Firebase; «da GitHub si legge soltanto» (25 dicembre); l'approvazione di demo, soldi veri e riavvii.

Prove: sonde in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/risposte/sonde/` (`regole.js` con il simulatore `targaryen`
3.1.0, `script.py` con un Firebase finto). Il simulatore non è Firebase vero: la prova finale è il primo tocco dopo la pubblicazione.

### Cosa regge (provato)
- Tolto il blocco `risposte`, il file delle regole è identico a quello di prima. 972 confronti prima e dopo (quattro utenti: proprietario, azioni, un altro, nessuno; tutti i
  comandi, `/conto_vero`, `/azioni`, `/account`, `/positions`, radice; otto valori, più la lettura): **zero differenze**.
- Una scrittura a più percorsi che mette insieme una risposta e `/conto_vero/acceso` è rifiutata per intero.
- Scrive e cancella solo il proprietario, una domanda alla volta. L'utente delle azioni, un altro utente e chi non è entrato: rifiutati, anche nella cancellazione e nella
  lettura. Area intera e `/risposte` intero non si scrivono e non si cancellano.
- `.validate` su `$area` funziona: `forex` rifiutata, `crypto` e `azioni` accettate, anche se l'area non esiste ancora. Forma: 240 caratteri sì, 241 no; numero al posto del testo,
  ora come testo, campo mancante, campo in più, valore annidato, testo secco: rifiutati. La cancellazione passa (le `.validate` non valgono quando si cancella); togliere solo
  `ora` no. L'ora del server di Firebase (`serverTimestamp`) passa come numero.
- Il bot legge solo percorsi nominati, nessuno è `/risposte` né la radice. L'unico che copia tutti i rami è `scripts/esporta_storia.py:345`, a mano: esporterebbe anche le risposte
  (che diventano pubbliche comunque).
- Il lavoro di GitHub fa una sola lettura (`leggi_risposte.py:61` → `firebase_client.py:684-705`, solo `.get()`), con le stesse chiavi del passo accanto: nessuna chiave nuova. A
  schermo non stampa né risposte né chiavi; gli errori del client sono gli stessi del passo prima. Il lavoro non parte da richieste esterne (solo orario, a mano, push sul branch).
- Testo ostile (`$(...)`, apici, a capo, `::set-output`, `[skip ci]`, codici del terminale) finisce solo come testo dentro il file, su una riga, con i caratteri di controllo
  neutralizzati; non entra in nessun comando né nel messaggio del commit, e `--nuove` lo segnala «non è fra le opzioni: chiedere».

### Checklist A-F
**A. Limiti fissi e interruttori.** Limiti invariati: OK (`hard_limits.py` 841f04e6). Nessun limite spostato in configurazione o Firebase: OK. Parametri della dashboard: NON APPLICABILE (non toccati).
Limiti del demo: NON APPLICABILE. Pulsante che chiude tutto: OK, regole dei comandi identiche (`database.rules.json:6-64`); dopo la pubblicazione va riprovato (sotto).
**B. Ordini.** NON APPLICABILE in tutti i punti: nessun file che manda ordini è toccato.
**C. Stato e resilienza.** Scrittura su Firebase che fallisce: OK, non riguarda il bot; la pagina copia la frase (`Domande.tsx:18-30`). Lettura muta scambiata per «nessuna risposta»: PROBLEMA C497.
Gli altri punti: NON APPLICABILE.
**D. Paper, demo e conto vero.** OK: nessuna via nuova verso ordini, `DRY_RUN` e chiavi di Binance non toccati.
**E. Segreti e sicurezza.** Nessuna chiave nel codice: OK. Regole: OK, segnaposto al posto dell'identificativo. Chiavi di Binance: NON APPLICABILE. Quali regole siano pubblicate: da confermare con Alessio.
Resta il 54 (ii), già noto: la chiave di amministratore ignora le regole, quindi «solo lui può» vale per chi passa dalla dashboard, non per i lavori di GitHub né per la macchina.
**F. Test.** `python3 -m pytest tests/ -q`: **3644 passed, 1 failed** in 250 s. Il fallito è `tests/test_asticella_mazzo.py` (prova 338 ancora in corso, tre varianti da aggiungere al mazzo): non dipende da questa
modifica, ma se quei file entrano nello stesso push i test di GitHub diventano rossi. Limiti e regole (`test_risk`, `test_sizing`, `test_conto_vero`, `test_kill_switch_levels`, `test_controllo`,
`test_dashboard_agenti`): 199 passed. Copertura della modifica: in parte (C501). Non eseguiti: compilazione della dashboard (la cartella delle sue librerie è vietata in questa sessione) e il lavoro di GitHub vero.

### Problemi
**C497, Medio. Una risposta tolta resta valida quando era l'unica.** `scripts/leggi_risposte.py:61-64`: se Firebase non ha risposte lo script lascia il file com'è, perché con `get_rtdb` «vuoto» e «muto» sono
uguali. Provato: Alessio tocca «Spegni i due conti demo», il lavoro salva; poi tocca «Togli la risposta»; `/risposte` è vuoto, il file non cambia e `--nuove` continua a dire «Spegni i due conti demo», per sempre. La
sessione metterebbe in pratica una decisione ritirata (se resta un'altra risposta funziona). Lo frena solo la conferma in chat, che vale per soldi veri, riavvii e spegnimenti, non per il resto (per esempio le sei regole sul
capitale). Correzione: `letto, grezze = get_firebase().leggi_rtdb_davvero("/risposte")`; se `letto` è falso, file com'è; se è vero, anche vuoto, si riscrive (`{}`; `--nuove` lo legge bene, provato). E una riga
nella guida: prima di mettere in pratica una risposta si rilancia il lavoro di GitHub e si rilegge, perché il file può avere due ore o più e la pagina promette «finché non l'ha letta si può cambiare».

**C498, Basso. Un identificativo riusato prende la risposta vecchia.** Le risposte restano su Firebase per sempre e `nuove` (`:48-51`) guarda solo l'`id`. Provato: domanda nuova del 2027 con id `demo` e opzioni «Sì» e «No»
→ risulta già risposta con il «Sì» del 2026, e la pagina la mostra come risposta. Correzione: ignorare (qui e nella pagina) le risposte con l'ora prima del giorno `del` della domanda, e scrivere nella guida che un id non si riusa.

**C499, Basso. Un valore strano ferma tutte le risposte.** `leggi_risposte.py:34`: un'ora fuori scala (`1e300`, ammessa dalla regola) fa cadere lo script e il lavoro dice solo «lettura saltata»; `:66-67`: con mezzo carattere speciale (surrogato) la
scrittura si rompe dopo aver svuotato il file, che verrebbe committato vuoto. La pagina non può produrli, solo la console o la chiave di amministratore. Correzione: `try` per voce in `pulite` (anche su `testo.encode`),
e nella regola `newData.val() <= now + 60000`. Vicino: un id con maiuscole o trattino basso verrebbe salvato su Firebase («Salvata») ma scartato da `:30` senza dirlo; i sette id di oggi vanno bene, basta un controllo nel test delle domande.

**C500, Basso. «Salvata» prima che Firebase confermi.** `Domande.tsx:56-60`: la libreria di Firebase mostra subito il valore locale, quindi senza rete la pagina scrive «Salvata» mentre il salvataggio è in attesa; se si chiude la
pagina la risposta si perde (la domanda ricompare, nessun danno). Dal comportamento noto della libreria, non provato. Correzione: mostrare «Salvata» solo quando `inCorso` è nullo.

**C501, Basso. Test parziali.** `tests/test_conto_vero.py:2016-2019` controlla chi scrive ma non `.validate` di `$area`, `scelta` e `ora`; la guardia cerca «/risposte» e non vedrebbe `get_rtdb("risposte")`; `main()` dello script non
ha test (per questo C497 non si vede). Correzione: confrontare tutto il blocco con il dizionario atteso e provare `main()` con Firebase vuoto, muto e pieno.

### Invarianti modificati
Nessun limite, ordine o protezione. **Nuovo**: `/risposte/<area>/<domanda>` è il terzo ramo scrivibile dalla dashboard; nessuna macchina lo esegue, lo leggono le sessioni attraverso un file pubblico del repository.

### Decisioni per Alessio
1. Pubblicare il blocco (aggiungerlo, senza sostituire il resto, con il suo identificativo) e subito dopo toccare **«Prova i pulsanti»** nella pagina Strategie: pubblicare riscrive tutte le regole, e un errore lì toglierebbe i pulsanti «Chiudi tutto».
2. Consiglio: anche l'**accensione** di una strategia sul demo e ogni cambio dei **limiti** si confermano in chat, come soldi veri, riavvii e spegnimenti. Un tocco nel file non basta come prova del suo ok: il file lo può scrivere chiunque scriva sul branch.

### Domande aperte
- Le regole pubblicate oggi sono uguali a quelle del repository, a parte gli identificativi? Dal codice non si vede (l'ultima pubblicazione detta da Alessio è del 20 dicembre).
