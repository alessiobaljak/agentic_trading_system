# Le domande per il proprietario

Il proprietario, 30 dicembre 2026: «se hai delle domande per me mettile da qualche parte nella Dashboard, altrimenti con tutte queste conversazioni rischio di perderle».

* Un file per area: `crypto.json` (sessione crypto), `azioni.json` (sessione «trading stock»). Ogni sessione scrive solo il suo. La dashboard li legge dal repository entro pochi minuti, senza
  pubblicazioni: in alto compare quante domande aspettano, la pagina è «Domande per te» (`dashboard/app/components/domande/`).
* **Ogni domanda che aspetta una risposta va qui, anche se è già scritta in chat.** Quando il proprietario risponde (in chat o altrove), la sessione la sposta in `risposte` con quello che ha detto e quello
  che è stato fatto; in `risposte` restano le ultime dieci.
* Poche e corte, in parole semplici, senza sigle: `titolo` (la domanda), `testo` (perché, due frasi), `consiglio`, `seNo` (cosa succede se non risponde), `opzioni` (frasi intere, che si copiano e si
  incollano in chat), `del` (la data), `punti` (facoltativo), `quandoVuoi` (vero se non c'è fretta).
* Non si mettono qui: le cose che la sessione può decidere da sola, le richieste di cercare o provare idee (non si chiedono mai), segreti, dati personali. Il repository è pubblico.
* `daFare`: i passi che può fare solo lui (siti, chiavi, macchina), con dove, quanto tempo e cosa sblocca.
