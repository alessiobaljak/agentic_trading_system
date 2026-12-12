# Le cose che servono dal proprietario

Una lista sola, corta, con quello che sblocca ogni passo (4 dicembre 2026, punto 3 dell'autocritica: «aspetto invece di spingere»). La
sessione la tiene aggiornata e la mette davanti al proprietario quando blocca il lavoro e nel riepilogo del lunedì. Mai segreti qui:
chiavi e identificativi si mandano solo in chat o si mettono solo sulla macchina.

## Per accendere il conto vero (F5, tutto il saldo dei future di Binance)
Prima che il conto vero possa guadagnare servono queste cose sue, in quest'ordine; insieme circa 20 minuti.

| # | Cosa | Dove | Tempo | Sblocca |
|---|---|---|---|---|
| 1 | Mandare in chat l'identificativo utente di Firebase (Firebase, «Authentication», «Users», colonna «User UID») | console di Firebase | 2 minuti | le regole di Firebase che la sessione prepara e lui incolla: senza, chiunque abbia la chiave potrebbe scrivere comandi |
| 2 | Incollare e pubblicare le regole che la sessione gli manda | console di Firebase, «Rules» | 5 minuti | il pulsante «chiudi tutto» e l'approvazione della versione sicuri; anche la chiave di Firebase delle azioni (12 dicembre) potrà scrivere solo sotto `/azioni`, se il loro servizio la usa con il suo utente |
| 3 | Chiave del conto vero su Binance: togliere il permesso di prelievo e limitarla all'indirizzo della macchina (console di Hetzner, il server, «Networking», «Public IP») | Binance, «Gestione API» | 5 minuti | un furto della chiave non può portare via i soldi |
| 4 | Conto dei future: modalità a una posizione per moneta, margine solo in USDT (niente «multi-assets»), niente «portfolio margin», niente BNB per le commissioni, nessuna posizione aperta | Binance, impostazioni dei future | 5 minuti | il bot lavora sul conto come nelle prove |
| 5 | Mettere i soldi in USDT nel portafoglio dei future | Binance | 2 minuti | il capitale (il bot usa tutto il saldo) |
| 6 | Quando la sessione dice che il codice è finale: «Approva questa versione» nella scheda del conto vero | dashboard | 1 minuto | il bot accetta solo il codice approvato da lui |
| 7 | Scrivere in chat: «accendi il conto vero» | chat | — | l'accensione (interruttore, `DRY_RUN` spento solo per il conto vero, riavvio) |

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

**Le decisioni per l'accensione, tutte insieme** (revisione del 12 dicembre, `reviews/reports/2026-12-12-conto-vero-ripartenza-e-mancanti.md`,
sezione «Decisioni per Alessio»): basta un «ok» per prendere le proposte, o il numero da cambiare.
1. Chi ha la chiave di amministratore di Firebase può scrivere l'approvazione della versione. Proposta: per i soldi veri un'installazione
   che non esegue da sola il codice del branch, e la chiave di amministratore fuori da GitHub.
2. Dopo uno stop: si riparte solo sopra il 65% del capitale di partenza (com'è nel bot, più prudente della prova) e solo da 500 USDT in su.
3. Capitale minimo 500 USDT.
4. Versamenti e prelievi in proporzione, come le quote di un fondo.
5. Se Binance rifiuta una chiusura sotto il minimo: il bot si ferma e aspetta il «riparti».
6. Un prelievo con le posizioni aperte: il bot chiude subito tutto (poi riparte al lunedì).
7. I pesi restano fermi fino a 7 giorni: basta lo stop sul conto (la prova 187 dice che un tetto per moneta non toglie stop).
8. Se un blocco copre il lunedì, quella settimana si salta (con un allarme al telefono).
9. Prima della prima accensione, con stato e Firebase persi, nessuno stop finché il conto non riparte: accettato.
10. Si parte con circa 1.000 USDT e si misura prima di crescere (sopra 1.000 F5 non è misurata).
Da sapere: F5 non è mai passata da un conto demo (il demo esegue G1); nessuno stop per singola posizione; i premi di Binance entrano nel
saldo USDT come un versamento.

## Cosa fa la sessione nel frattempo (senza aspettare)
Le correzioni rimaste per l'accensione (la ripartenza da sola il lunedì dopo uno stop, decisa il 12 dicembre; backlog P36: il secondo prelievo nella stessa settimana, il file del capitale con un prelievo,
una regola sola per versamenti e prelievi, lo stop dopo un prelievo, il capitale minimo, i pesi fermi fino a 7 giorni), la proposta per
la chiave di amministratore di Firebase (problema 54), la prova della chiusura «solo riduzione» sul demo, una revisione sola alla fine.

## Altre cose aperte
- Nessuna spesa per ora (4 dicembre): niente servizi a pagamento.
- **Canale della macchina per le azioni** (11 dicembre): il blocco di comandi sulla macchina (cartella `/etc/trading-ops`, utente `azioni`,
  chiavi leggibili solo da root). Sblocca i comandi della sessione azioni sulla macchina.
