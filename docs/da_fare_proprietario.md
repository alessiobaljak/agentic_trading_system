# Le cose che servono dal proprietario

Una lista sola, corta, con quello che sblocca ogni passo (4 dicembre 2026, punto 3 dell'autocritica: «aspetto invece di spingere»). La
sessione la tiene aggiornata e la mette davanti al proprietario quando blocca il lavoro e nel riepilogo del lunedì. Mai segreti qui:
chiavi e identificativi si danno solo nel modulo sicuro dell'ambiente o si mettono solo sulla macchina, mai in chat.

## La dashboard che si blocca per troppe pubblicazioni (24 dicembre)
* **Un ok e un passo su Vercel** (2 minuti): oggi ogni salvataggio, anche della ricerca, conta come una pubblicazione, e superato il tetto del giorno Vercel si ferma per 24 ore. Proposta: un ramo a parte, `dashboard`, che si
  aggiorna da solo soltanto quando cambia la dashboard. Dopo il suo ok la sessione lo prepara; lui cambia un campo su Vercel (Settings → Git → Production Branch). Sblocca: niente più blocchi (backlog P51).

## Scelte sulle strategie (19 dicembre)
* **Il riavvio del 18 dicembre alle 06:10 UTC**: il bot è stato riavviato senza una richiesta nel canale (commit `0db259e`), e con lui sono
  partite correzioni che aspettavano il suo ok. Serve sapere se l'ha fatto lui. Sblocca: il registro delle revisioni («in funzione» o
  «riavvio approvato»).

## Per accendere il conto vero (F5, tutto il saldo dei future di Binance)
Prima che il conto vero possa guadagnare servono queste cose sue, in quest'ordine; insieme circa 20 minuti.

| # | Cosa | Dove | Tempo | Sblocca |
|---|---|---|---|---|
| 1 | ~~Mandare in chat l'identificativo utente di Firebase~~ **fatto il 20 dicembre** (le regole con l'identificativo gli sono state mandate come file, mai nel repository) | console di Firebase | 2 minuti | le regole di Firebase che la sessione prepara e lui incolla: senza, chiunque abbia la chiave potrebbe scrivere comandi |
| 2 | ~~Incollare e pubblicare le regole che la sessione gli manda~~ **fatto il 20 dicembre**, provato il 21 con «Prova i pulsanti»: i tre conti ✓ | console di Firebase, «Rules» | 5 minuti | il pulsante «chiudi tutto» e l'approvazione della versione sicuri; dal 20 dicembre anche i pulsanti del secondo conto demo («Chiudi tutto», «Riparti», «Tieni fermo»); anche la chiave di Firebase delle azioni (12 dicembre) potrà scrivere solo sotto `/azioni`, se il loro servizio la usa con il suo utente |
| 2b | **La chiave di sola lettura per GitHub** (decisa il 13 dicembre, il lavoro della sessione è fatto il 25): su console.cloud.google.com, nel progetto di Firebase, «IAM e amministrazione» → «Account di servizio» → «Crea»; nome `github-sola-lettura`; due ruoli: «Firebase Realtime Database Viewer» e «Cloud Datastore Viewer»; poi «Chiavi» → «Aggiungi chiave» → JSON. Su GitHub, il repository → Settings → Secrets and variables → Actions → `FIREBASE_SERVICE_ACCOUNT` → «Update», incollare tutto il contenuto del file. Poi cancellare il file dal computer. Mai in chat | Google Cloud e GitHub | 5 minuti | un lavoro di GitHub non può approvare da sé la versione del conto vero. La sessione controlla subito dopo che le scritture siano rifiutate |
| 3 | Chiave del conto vero su Binance: togliere il permesso di prelievo e limitarla all'indirizzo della macchina (console di Hetzner, il server, «Networking», «Public IP») | Binance, «Gestione API» | 5 minuti | un furto della chiave non può portare via i soldi |
| 4 | Conto dei future: modalità a una posizione per moneta, margine solo in USDT (niente «multi-assets»), niente «portfolio margin», niente BNB per le commissioni, nessuna posizione aperta | Binance, impostazioni dei future | 5 minuti | il bot lavora sul conto come nelle prove |
| 5 | Mettere i soldi in USDT nel portafoglio dei future | Binance | 2 minuti | il capitale (il bot usa tutto il saldo) |
| 6 | Quando la sessione dice che il codice è finale: «Approva questa versione» nella scheda del conto vero | dashboard | 1 minuto | il bot accetta solo il codice approvato da lui |
| 7 | Scrivere in chat: «accendi il conto vero» | chat | — | l'accensione (interruttore, `DRY_RUN` spento solo per il conto vero, riavvio) |

**16 dicembre: cinque scelte nuove** (revisione `reviews/reports/2026-12-16-conto-vero-correzioni.md`), con la proposta:
1. **Prelievo vicino allo stop**: oggi un prelievo grande con il conto già in perdita può far scattare lo stop e chiudere tutto. Proposta
   del revisore: restare così (la sessione aveva proposto l'altra strada: il prelievo non chiude mai).
2. **Conto spento e riacceso a metà settimana**: oggi compra subito. Proposta: compra subito.
3. **Stato del bot perso e ricostruito**: lo stop riparte dal saldo di Binance o dal massimo rimasto su Firebase? Oggi dal saldo, come ha deciso il 13 dicembre;
   proposta: restare così.
4. **Ribilancio rimasto a metà dopo una ripresa**: si rifà la decisione dal file della strategia. Proposta: sì.
5. **Prelievo di tutto il saldo**: chiude tutto e resta fermo fino al suo «riparti». Proposta: sì.
E il **riavvio del bot** (porta sul demo, insieme, le correzioni del 7, dell'8 e del 16 dicembre): solo con il suo ok.

Le decisioni sì o no del revisore (lettere a-l di `docs/conto_vero.md`): la sessione propone le risposte, al proprietario basta «ok».

Tre scelte sue (4-5 dicembre), con la proposta della sessione:
- **Capitale minimo**: sotto quale saldo il conto vero non deve operare? Proposta: 500 USDT (sotto, F5 regge male per i minimi di
  Binance); sotto il minimo il bot chiude tutto e resta vuoto finché non si versa.
- **Versamenti e prelievi**: lo stop di sicurezza segue il rendimento (in proporzione, come le quote di un fondo: versare in un momento
  di perdita non dà più spazio allo stop) o i soldi (si somma il versato)? Proposta: in proporzione, com'è oggi nel codice.
- **Chiusura rifiutata sotto il minimo** (5 dicembre): se Binance rifiuta una chiusura quando il conto scende sotto il minimo, il
  bot si ferma, richiude ogni minuto e aspetta il suo «riparti». Oppure richiude e basta, senza fermarsi? Proposta: si ferma (più
  prudente; costa solo un «riparti» a mano).

Tre decisioni dalla revisione dell'8 dicembre (`audits/reports/2026-12-08-F5_300_CONTO_VERO.md`), con la proposta della sessione:
- **300% o 200% per partire?** Sul passato, partendo in un lunedì qualunque, il 300% tocca lo stop entro un anno nel 27% dei casi; il
  200% mai. Un anno tipico: ×1,68 al 300%, ×1,47 al 200%. **Deciso il 12 dicembre: si parte al 300%** («si parte al 300%»).
- **Dopo uno stop**: si riparte il lunedì dopo (regola scritta) o decide lui ogni volta? Dal 2021 il 300% fa +6.337% ripartendo dopo 3
  giorni, +3.849% dopo 28, +3,8% senza ripartire mai. **Deciso il 12 dicembre: si riparte da soli il lunedì dopo** («va bene il lunedì
  dopo»); il codice va cambiato prima dell'accensione (oggi serve il suo «riparti»).
- **Una moneta sola** può pesare fino al 65% del conto al 300% (limite di oggi 90%): un +55% di quella moneta porta allo stop. Proposta:
  tetto al 40% per moneta. **12 dicembre: «si lancia una prova sul passato al 40%»** → prova 187: **no** (nessuno stop in meno, circa 1 punto l'anno in
  meno): proposta della sessione, nessun tetto nuovo (resta il limite del 90%).
- Accettazione scritta di ciò che il 300% sfora (probabilità 0,68 contro 0,80, 3 stop contro 2): data con la scelta del 300% il 12
  dicembre; nella risposta gli è stato ripetuto che sul passato una partenza su quattro tocca lo stop entro un anno.

**Le decisioni per l'accensione** (revisione del 12 dicembre, `reviews/reports/2026-12-12-conto-vero-ripartenza-e-mancanti.md`, sezione
«Decisioni per Alessio»). Risposte del proprietario del 13 dicembre e cosa ne segue:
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

## Cosa fa la sessione nel frattempo (senza aspettare)
Le correzioni rimaste per l'accensione (la ripartenza da sola il lunedì dopo uno stop, decisa il 12 dicembre; backlog P36: il secondo prelievo nella stessa settimana, il file del capitale con un prelievo,
una regola sola per versamenti e prelievi, lo stop dopo un prelievo, il capitale minimo, i pesi fermi fino a 7 giorni), la proposta per
la chiave di amministratore di Firebase (problema 54), la prova della chiusura «solo riduzione» sul demo, una revisione sola alla fine.

## Altre cose aperte
- **Le due iscrizioni gratuite** (15 dicembre, «faccio punto 1 io»): Coinalyze (storico delle liquidazioni) ed Etherscan (movimenti delle
  monete verso le borse). Sbloccano le prove 225, 226 e 227, già scritte. Quando le hai, dillo alla sessione: ti mostra un modulo sicuro dove
  incollarle (mai in chat, mai nel repository).
- ~~Il conto vero a gennaio: 300% o 200%~~ **deciso il 15 dicembre: 300%**.
- Nessuna spesa per ora (4 dicembre): niente servizi a pagamento.
- **Canale della macchina per le azioni** (11 dicembre): il blocco di comandi sulla macchina (cartella `/etc/trading-ops`, utente `azioni`,
  chiavi leggibili solo da root). Sblocca i comandi della sessione azioni sulla macchina.

## Il conto vero di gennaio: quale strategia (18 dicembre 2026)
Confronto in `allocazione/CONFRONTO_GENNAIO_RISULTATI.md`, proposta dell'allocatore in `allocazione/reports/2026-12-18.md` (tenere F5 al 300%).
1. Confermare F5 al 300% per gennaio (sul passato lo stop del conto vero scatta 3 volte in 6 anni, nel primo anno in circa una partenza su quattro).
2. F5 e G11 metà e metà: decide la regola delle compagne (no) o l'esame in vigore (sì, 0,84)? Se l'esame, serve codice nuovo per un conto solo con due parti,
   il revisore degli ordini e il suo ok (non pronto per l'apertura).
3. Le due regole dell'allocatore ancora proposte (la sostituzione e la miscela sopra i 500 USDT).
Sblocca: la scelta per l'apertura di gennaio.
**Aggiornamento del 18 dicembre, sera**: scelto F5 per gennaio e preparata la miscela (codice pronto e spento, approvato dal revisore;
`docs/conto_vero.md`). Per accenderla, quando vorrai: la regola del punto 2; dopo un «riparti» a mano, ricomprare alla mezzanotte dopo o il
lunedì (C392/C394); dopo uno stop di sabato o domenica, ripartire il lunedì subito dopo (C352); poi il commit che cambia la strategia, la
sua revisione, la tua versione approvata dalla dashboard e il riavvio con il tuo ok.
