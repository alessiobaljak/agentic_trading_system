# Prova 166: letture scelte prima del calcolo (24/12/2026)
* **Prezzo d'entrata e d'uscita**: prezzo medio pesato della barra da 5 minuti che comincia all'ora della decisione (non la sua apertura): l'apertura può essere lo stesso scambio usato nei dati d'ingresso e
  creerebbe un finto rimbalzo. Uscita B30: prezzo medio della barra che comincia 30 minuti dopo; BF e l'ultima B30: barra 15:55.
* **Pesi**: fra i fondi attivi a quell'ora, in proporzione inversa all'oscillazione (21 sedute), somma 2, al massimo 0,5 per fondo. Per BF ogni ora di decisione usa un dodicesimo della somma.
* **Soglia q = 0,8**: quantile delle previsioni assolute sui dati di allenamento. **Standardizzazione**: medie e scarti solo dai dati di allenamento.
* **Il calcolo del rendimento del giorno**: somma dei 12 momenti, su un conto di 1; interessi a parte (contanti).
