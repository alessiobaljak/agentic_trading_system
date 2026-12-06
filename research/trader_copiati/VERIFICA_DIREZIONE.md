# Prova 175 — La copia dei trader di Hyperliquid: bravura o solo direzione?

Regole scritte il 6 dicembre 2026 dalla sessione principale, **prima di ogni calcolo**. Richiesta del proprietario (6 dicembre): «fai quello
che serve per generare profitto, se vale la porti in paper altrimenti la bocci». Il dubbio scritto prima: il portafoglio copiato è in
media molto più venduto che comprato (somma dei pesi con il segno da −1,27 a −1,83 su 2, `HYPERLIQUID_CONTO.md`) in un mese in cui il
mercato è sceso molto; il guadagno potrebbe essere solo la scommessa sul ribasso.

## Cosa si confronta
* **La copia**: i tre gruppi di `HYPERLIQUID_CONTO.md` (migliori del mese; migliori del mese a esposizione uguale; balene), con il conto
  di `research/trader_copiati/conto_hyperliquid.py` com'è (stessi giri, stessi prezzi orari di Binance, stesse spese a mercato, stesso
  funding), dal loro inizio all'ultimo giro con i prezzi pubblicati.
* **Il confronto, per ogni gruppo e ogni giro**: la stessa esposizione netta del giro (somma dei pesi con il segno, `n`) messa tutta sul
  mercato, in due modi:
  * **A**: metà Bitcoin e metà Ether (`BTCUSDT`, `ETHUSDT`, pesi `n/2` ciascuno);
  * **B**: la media uguale delle monete con il perpetuo di Binance che la copia ha nel giro (peso `n/k` ciascuna, k monete).
  Stessi prezzi orari, stesse spese a mercato sui cambi di peso, stesso funding, stessi giri della copia.
* **La parte che non è direzione**: per ogni giro, rendimento della copia meno rendimento del confronto.

## Il giudizio (fissato qui)
* Per ogni gruppo: la somma della parte che non è direzione su tutti i giri, e il suo t con errori robusti (Newey-West, 6 ritardi = un
  giorno di giri da 4 ore).
* **Passa** un gruppo se, **contro A e contro B**, la somma è positiva e il t è sopra 2. Un gruppo che passa va proposto per il paper del
  bot (lo decide la sessione principale; il codice nel bot e il riavvio passano da live-path-reviewer e dall'ok del proprietario).
* **Bocciato** il gruppo che non passa: resta solo come informazione nel conto a tavolino (niente paper).
* Si scrivono anche, per informazione: il rendimento della copia e dei due confronti, la correlazione fra copia e confronto A, i giri in
  cui il mercato (A) sale, con la copia in quei giri.

## Uscite
`research/trader_copiati/risultati_verifica_direzione/` (serie per giro, `esito.json`) e `RISULTATI_VERIFICA_DIREZIONE.md` con il testo per
il proprietario in parole semplici. Vincoli: nessun dato inventato; `research/data/` solo con gli script; a schermo al massimo 20 righe.
