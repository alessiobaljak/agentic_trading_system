# Il periodo chiuso della ricerca (dall'11 dicembre 2026)

Decisione del proprietario, 11 dicembre 2026: «devi fare in modo che ogni idea non veda i dati delle altre strategie il periodo iniziale e
anche il periodo che apriamo deve rimanere vincolato per ogni idea che passa al backtest e poi quando apriamo il vault prima del paper o
demo». Supera la decisione del 7 novembre «nessun vault per data».

## I due periodi
* **Periodo di sviluppo**: dall'inizio dei dati al **31 dicembre 2024** compreso. Qui si scrivono, si calcolano e si giudicano le prove.
* **Periodo chiuso**: dal **1° gennaio 2025** all'ultimo giorno dei dati. Nessuna prova lo vede finché non ha passato l'esame e la
  revisione sul periodo di sviluppo. Dopo la data di oggi, il giudizio è il paper in avanti, come sempre.

## Le regole (prove dalla 184 in poi)
1. Calcolo, varianti, esame (`research/programma6/asticella.py`), controlli e revisione di backtest-auditor si fanno **solo sul periodo di
   sviluppo**. I dati si leggono con `research/src/vault.py`: `pannello_sviluppo()`, `ore_sviluppo(simbolo)`; prima di salvare una serie,
   `controlla_serie`. Le serie che l'esame legge (`settimane_*`, `giorni_*`, ...) restano sempre nel periodo di sviluppo
   (`tests/test_vault.py`).
2. Anche i confronti con le altre strategie (la correlazione con G1 o F5, la miscela) si fanno solo sui giorni del periodo di sviluppo.
3. Le regole di ogni prova scrivono **prima del calcolo** cosa deve succedere nel periodo chiuso per passare. Se non lo scrivono, vale la
   regola di base: rendimento netto positivo, Sharpe almeno **la metà** di quello del periodo di sviluppo e discesa più grande non oltre
   **1,5 volte** quella del periodo di sviluppo.
4. **L'apertura**: quando una prova passa l'esame sul periodo di sviluppo e backtest-auditor dà PASS, la sessione principale scrive
   l'apertura per quella prova (`vault.segna_apertura(prova, motivo)`, in `research/vault/aperture.json`, una volta sola) e
   strategy-researcher esegue **lo stesso codice già committato, senza nessun cambiamento**, sul periodo chiuso (`pannello_aperto`,
   `ore_aperte`); i risultati vanno in file che cominciano con `vault_`. Passa → paper (lo decide la sessione principale) → demo (il
   proprietario). Non passa → bocciata; un ritocco è una prova nuova, e il periodo chiuso già visto per quella idea non vale più: si giudica
   solo in avanti.
   **Nessuna eccezione all'ordine (29 dicembre 2026)**: sviluppo → esame e revisione → periodo chiuso → paper. Se le regole della prova o il revisore dicono di non aprire,
   la strategia **non entra nel paper**: si chiede al proprietario. Il 28 dicembre la sessione ha messo nel paper le prove 302 e 305 senza questo passo, e il proprietario l'ha
   chiamato «errore gravissimo di processo»: da allora lo controlla `tests/test_paper_dopo_il_periodo_chiuso.py`.
5. **L'apertura vale per una prova sola.** Le altre prove continuano a non vedere il periodo chiuso, e i suoi risultati di una prova non si
   usano per scrivere le regole di altre (strategy-scout e strategy-researcher non leggono i file `vault_` e `aperture.json` per le idee).
6. Un'idea che ha dati solo dal 2025 (per esempio le notizie o le posizioni di Hyperliquid raccolte dal 30 ottobre 2026) non ha periodo di
   sviluppo: si giudica solo in avanti, a tavolino, con le regole scritte prima.

## Detto onestamente
Il 2025 e il 2026 sono già stati visti da tutte le prove fino alla 183 e da G1 ed F5 (sappiamo, per esempio, che G1 ha guadagnato in quegli
anni). Il periodo chiuso non cancella quello che sappiamo: impedisce che le prove nuove siano tarate su quegli anni. La prova più pulita
resta il paper in avanti, sui giorni che nessuno ha ancora visto. Le strategie in corso (G1, G1 neutra, G11, F5, eventi) non cambiano.
