# Le cose che servono dal proprietario

Una lista sola, corta, con quello che sblocca ogni passo. La sessione la tiene aggiornata e la mette davanti al proprietario quando blocca il lavoro e nel
riepilogo del lunedì. Riscritta il 25 dicembre 2026. Mai segreti qui: chiavi e indirizzi si mettono solo sulla macchina o nei posti indicati, mai in chat.

## Per accendere il conto vero: quando lo decide lui (25 dicembre: «possiamo partire anche dopo preferisco avere più dati»)
Nessuna data. Il bot compra il lunedì: per partire un lunedì tutto dev'essere acceso entro la domenica sera. I passi 2, 3, 4 e 5 si possono fare anche prima, con calma.

| # | Cosa | Dove | Tempo | Sblocca |
|---|---|---|---|---|
| 1 | **Scegliere la strategia**: F5, oppure F5 con la tendenza e il tetto al 50% (serve un giorno in più alla sessione) | chat | — | il codice finale e l'ultima revisione |
| 2 | **Chiave di sola lettura per GitHub**: console.cloud.google.com, progetto di Firebase, «IAM e amministrazione» → «Account di servizio» → «Crea», nome `github-sola-lettura`, ruoli «Firebase Realtime Database Viewer» e «Cloud Datastore Viewer»; «Chiavi» → «Aggiungi chiave» → JSON. Su GitHub: Settings → Secrets and variables → Actions → `FIREBASE_SERVICE_ACCOUNT` → «Update», incollare tutto il file. Poi cancellare il file | Google Cloud e GitHub | 5 minuti | nessun lavoro di GitHub può approvare da sé la versione del conto vero |
| 3 | **Avviso se la macchina si spegne**: iscrizione gratuita a healthchecks.io, un controllo nuovo («Period» 1 minuto, «Grace» 10 minuti), notifiche sul telefono; copiare l'indirizzo del controllo nel file delle chiavi della macchina, riga `SEGNALE_DI_VITA_URL=` | healthchecks.io e macchina | 5 minuti | con la macchina spenta nessuno protegge le posizioni: lo si sa in 10 minuti invece che in ore |
| 4 | **Chiave del conto vero**: togliere il permesso di prelievo e limitarla all'indirizzo della macchina (Hetzner, il server, «Networking», «Public IP») | Binance, «Gestione API» | 5 minuti | un furto della chiave non porta via i soldi |
| 5 | **Conto dei future**: una posizione per moneta, margine solo in USDT (niente «multi-assets»), niente «portfolio margin», niente BNB per le commissioni, nessuna posizione aperta | Binance, impostazioni dei future | 5 minuti | il bot lavora come nelle prove |
| 6 | **I soldi** in USDT nel portafoglio dei future | Binance | 2 minuti | il capitale: il bot usa tutto il saldo |
| 7 | «ok» al **riavvio** del bot (carica il codice nuovo; mai il lunedì fra le 00:00 e le 01:15 UTC) | chat | — | le protezioni nuove anche sui demo |
| 8 | «**Approva questa versione**» nella scheda del conto vero, dopo il riavvio, quando la sessione dice che il codice è finale | dashboard | 1 minuto | il bot accetta solo quel codice |
| 9 | Scrivere «**accendi il conto vero**» | chat | — | l'accensione |

## Le scelte che aspettano un sì (la proposta è già nel codice: basta «ok a tutte», o il numero di quella che non va)
1. **Prelievo**: non chiude niente e lo stop scende della stessa cifra, anche il limite minimo del 65%. Con il conto già vicino allo stop, un prelievo grande può farlo scattare.
2. **Conto spento e riacceso a metà settimana**: compra subito.
3. **Bot bloccato** nell'ora del ribilancio: finisce di comprare appena si sblocca.
4. **Movimenti di Binance illeggibili** dopo un calo del saldo: si trattano come un prelievo, con un messaggio; appena si leggono il bot rifà il conto.
5. **F5 che non decide** (file vecchio o pesi fuori dai limiti): si tengono le posizioni della settimana prima, protette dallo stop.
6. **Conto non vuoto alla prima accensione**: il bot non compra e non tocca quelle posizioni. **Conto spento con posizioni aperte**: solo ordini di chiusura.
7. **Nessuno stop per singola moneta**: proteggono lo stop del 35% sul conto e il pulsante.
8. **Chiusura rifiutata da Binance** sotto il minimo: il bot riprova ogni minuto e avvisa, e non riapre finché il conto non è vuoto.
9. **Capitale oltre 1.000 USDT**: si cresce un passo alla volta. Stima del 27 dicembre: i nostri ordini cominciano a pesare davvero solo sopra i 250.000 USDT.
Il testo intero è in `docs/conto_vero.md`, punto 4.

## Altre cose
* **La regola che salva le risposte date in dashboard** (30 dicembre 2026): Firebase, Realtime Database, «Regole»: aggiungere il blocco `risposte` di `firebase/database.rules.json` con il suo identificativo, poi «Pubblica». Due minuti, una volta sola.
* **La dashboard che si blocca per troppe pubblicazioni** (24 dicembre): un ramo a parte `dashboard`, aggiornato da solo quando cambia la dashboard. Serve il suo ok, poi un campo su Vercel
  (Settings → Git → Production Branch). Backlog P51.
* **Il bot che si riavvia da solo** (18 dicembre 06:10 e 25 dicembre 06:08 UTC): probabilmente gli aggiornamenti automatici della macchina. Prima dei soldi veri serve un suo comando sulla macchina per
  escludere il bot; la sessione lo prepara (backlog P62).
* **Due iscrizioni gratuite** (15 dicembre): Coinalyze ed Etherscan, per le prove 225, 226 e 227 già scritte. Le chiavi solo nel modulo sicuro.
* **Canale della macchina per le azioni** (11 dicembre): la cartella `/etc/trading-ops`, l'utente `azioni`, chiavi leggibili solo da root.
* Nessuna spesa (4 dicembre): niente servizi a pagamento.

## Già deciso (serve al codice, che cita questi numeri)
Le risposte del proprietario del 13 dicembre 2026 (revisione del 12 dicembre, `reviews/reports/2026-12-12-conto-vero-ripartenza-e-mancanti.md`); il codice è fatto per tutte:
1. **Niente copia separata del codice** («non la voglio»): gli sviluppi e i rilasci li gestisce la sessione. Per chiudere il rischio che un
   lavoro di GitHub possa scrivere l'approvazione della versione, i lavori di GitHub useranno una chiave di Firebase che può **solo leggere**
   (la chiave piena resta solo sulla macchina, per il bot). Da fare: la sessione (codice e regole), lui pubblica le regole.
2. **Confermato** (13 dicembre): dopo uno stop si riparte da soli il lunedì dopo, sopra il 65% del capitale e da 500 USDT in su.
3. **Confermato**: capitale minimo 500 USDT.
4. **Confermato**: un versamento si aggiunge al capitale alla decisione del lunedì dopo, e il riferimento dello stop sale della stessa cifra.
5. Spiegato: Binance non accetta ordini sotto circa 5 USDT (il paper simula 10.000 USDT e non ha minimi). Se a conto sotto il minimo una
   chiusura viene rifiutata, il bot riprova ogni minuto con l'ordine di sola chiusura e lo avvisa; resta la proposta: aspetta il suo
   «riparti» prima di riaprire. **Da confermare.**
6. **Deciso**: il valore è sempre il saldo letto da Binance. Un prelievo non chiude niente: il bot usa subito il saldo nuovo e abbassa il
   riferimento dello stop della stessa cifra, così il prelievo non sembra una perdita. Da fare: la sessione (codice e revisione).
7. **Va bene così**: le quantità ferme per la settimana sono come nel paper e nelle prove; la protezione è lo stop sul conto.
8. **Deciso**: la settimana non si salta mai. Se alla decisione del lunedì il bot è bloccato, la esegue appena il blocco finisce, in
   qualunque giorno. Da fare: la sessione (codice e revisione).
9. **Deciso** («fai in modo che non accada»): la memoria del bot non si deve perdere: una copia dello stato su Firebase da cui il bot
   si rimette da solo; e se si perde lo stesso, lo stop resta attivo con il saldo di Binance come nuovo massimo. Da fare: la sessione.
10. **Confermato**: si parte con circa 1.000 USDT e si misura prima di crescere.
11. **300%** per partire (12 dicembre; confermato il 15), con ciò che sfora accettato per iscritto; **nessun tetto nuovo per moneta** con F5 (prova 187: no).
12. Regole di Firebase pubblicate e pulsanti provati (20 e 21 dicembre).
