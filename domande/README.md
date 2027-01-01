# Le domande per il proprietario

Il proprietario, 30 dicembre 2026: «se hai delle domande per me mettile da qualche parte nella Dashboard, altrimenti con tutte queste conversazioni rischio di perderle».

* Un file per area: `crypto.json` (sessione crypto), `azioni.json` (sessione «trading stock»), `forex.json` (sessione «trading forex»). Ogni sessione scrive solo il suo. La dashboard li legge dal repository entro pochi minuti, senza
  pubblicazioni: la pagina è «Domande» (`dashboard/app/components/domande/`).
* **La pagina mostra solo le domande aperte** (il proprietario, 31 dicembre 2026: «io voglio vedere solo le domande aperte e per ogni domanda devi poter anche prevedere un campo libero di testo di risposta»). Il numero nel menu, accanto al nome dell'area e in alto conta esattamente quelle
  dell'area che si guarda. Se ha già risposto, anche «aspettiamo» o «più avanti», la domanda **esce da `domande`** e va in `risposte`; si rimette quando serve davvero. Le risposte passate e i passi `daFare` si vedono in Archivio.
* **Ogni domanda che aspetta una risposta va qui, anche se è già scritta in chat.** Quando il proprietario risponde (in chat o altrove), la sessione la sposta in `risposte` con quello che ha detto e quello
  che è stato fatto; in `risposte` restano le ultime dieci.
* Poche e corte, in parole semplici, senza sigle: `titolo` (la domanda), `testo` (perché, due frasi), `consiglio`, `seNo` (cosa succede se non risponde), `opzioni` (frasi intere; quelle che finiscono con uno spazio non si mostrano più: c'è
  il campo libero), `del` (la data), `punti` (facoltativo), `quandoVuoi` (vero se non c'è fretta).
* Non si mettono qui: le cose che la sessione può decidere da sola, le richieste di cercare o provare idee (non si chiedono mai), segreti, dati personali. Il repository è pubblico.
* **Le risposte si danno con un tocco in dashboard** (il proprietario, stesso giorno: «venga salvata e tu la leggi da qualche parte senza che la copio»): la pagina le scrive su Firebase (`/risposte`, solo lui può), il lavoro di GitHub `snapshot.yml` le porta in `risposte.json` ogni due ore o a richiesta
  (`gh api -X POST .../workflows/snapshot.yml/dispatches`), e a ogni giro, e ogni volta che lui scrive in chat, la sessione guarda `python3 -m scripts.leggi_risposte --nuove`. Una risposta nuova si mette in pratica nello stesso giro, poi la domanda passa in `risposte`. Vale per quello che la domanda chiede; **soldi veri,
  riavvii e spegnimenti si confermano sempre anche in chat** prima di farli. `risposte.json` lo scrive solo il lavoro di GitHub.
* **Ogni voce in `risposte` porta l'`id` della sua domanda** (31 dicembre 2026): così `--nuove` segnala anche una risposta data a una domanda tolta o sostituita prima che qualcuno la leggesse. Prima di togliere o cambiare una domanda si lancia `snapshot.yml` e si guarda `--nuove`.
* **Una risposta può essere scritta a mano** (fino a 960 lettere): `--nuove` la segnala; si legge intera e si fa quello che chiede, se non è chiara si chiede. Lo script toglie da solo chiavi e indirizzi, perché il file è pubblico.
* `daFare`: i passi che può fare solo lui (siti, chiavi, macchina), con dove, quanto tempo e cosa sblocca.
* **Forex** (1° gennaio 2027): le sue risposte stanno su Firebase fra quelle delle crypto con `forex-` davanti, perché le regole pubblicate conoscono solo crypto e azioni; `scripts/leggi_risposte.py` le rimette in `forex`. Per questo l'`id` di una domanda del forex ha al massimo 36 lettere, e nessuna domanda delle crypto comincia con `forex-`.
