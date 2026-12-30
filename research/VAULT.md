# Il periodo chiuso della ricerca (dall'11 dicembre 2026)

Decisione del proprietario, 11 dicembre 2026: «devi fare in modo che ogni idea non veda i dati delle altre strategie il periodo iniziale e
anche il periodo che apriamo deve rimanere vincolato per ogni idea che passa al backtest e poi quando apriamo il vault prima del paper o
demo». Supera la decisione del 7 novembre «nessun vault per data».

## La regola di pietra (29 dicembre 2026)
**OGNI STRATEGIA È INDIPENDENTE** (il proprietario, 29 dicembre 2026: «voglio che questo sia scritto nella pietra»; prima richiesta l'11 dicembre 2026):
1. una strategia nuova si scrive e si prova **senza vedere né gli anni né i risultati delle altre**;
2. vede per la prima volta il **2021-2024**: calcolo, esame, revisione;
3. solo se passa vede per la prima volta il **2025-2026**, con lo stesso codice e il criterio scritto prima;
4. solo se passa anche quello va nel **paper**. L'ordine non si salta, nemmeno se il revisore o le regole della prova dicono che aprire è inutile: in quel caso si chiede al proprietario.

**Com'era fino al 29 dicembre 2026** (verifica della sessione, prove 184-308): i calcoli erano a posto (tutti fermi al 31 dicembre 2024, tranne la regola delle compagne voluta dal proprietario e le
aperture scritte); **le idee no**. A strategy-scout era chiesto di leggere il registro con i risultati e di scrivere i numeri delle parenti nelle regole: 9 file di regole li citano (198, 199, 227, 249,
298, 304, 305, 306, 308) e almeno la 199, la 285, la 302 e la 305 riportano anche risultati del 2025-2026. Dalla prova 309 non succede più:
* **chi scrive l'idea** (strategy-scout) vede solo studi, libri, forum, video, i dati di mercato 2021-2024 per contare i casi, e i **nomi** delle idee già provate (`--doppioni`);
* **la sessione principale**, che i risultati li ha visti, non suggerisce idee né lezioni: passa solo le idee del proprietario, com'erano;
* **le regole** nominano le parenti senza numeri; niente rendimenti di altre prove, niente rendimenti del 2025-2026;
* **chi calcola** (strategy-researcher) riusa il codice delle altre prove, mai i risultati, tranne la base F5 o G1 quando le regole provano una compagna (15 dicembre 2026);
* **chi scrive una compagna di F5** (il proprietario, 30 dicembre 2026: «cerca subito strategie che guadagnano quando F5 perde») riceve dalla sessione principale solo **le circostanze di mercato in cui la base perde**, misurate sul 2021-2024 (`research/insieme/quando_perde_f5.json`): che lato perde, com'era il mercato. Mai numeri o lezioni di altre
  strategie, mai il 2025-2026. La regola nuova si scrive lo stesso prima di ogni calcolo e segue lo stesso ordine;
* **chi giudica** (backtest-auditor) segna come Bloccante una prova che non rispetta questi punti.

Una cosa non si può cancellare: sappiamo già com'è andato il mercato nel 2025-2026. Per questo resta la conferma in avanti, nel paper, sui giorni che nessuno ha visto.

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
   **Si apre in automatico (il proprietario, 30 dicembre 2026: «se una strategia passa 2021-2024 apri in auto, non chiudere»)**: passato l'esame e avuto il PASS del revisore, la sessione apre il 2025-2026 nello stesso giro, senza chiedere. Gli altri controlli (gli anni 2018-2020, un giorno di
   ritardo, l'incertezza sul guadagno) **informano e non bloccano**: si scrivono accanto al risultato, non chiudono un'idea che è passata. Se mancano uno o due criteri, la domanda va nella dashboard («Domande per te», `domande/`), con un consiglio, e l'idea resta aperta finché lui non risponde. L'ordine non cambia: 2021-2024, 2025-2026, paper.
5. **L'apertura vale per una prova sola.** Le altre prove continuano a non vedere il periodo chiuso, e i suoi risultati di una prova non si
   usano per scrivere le regole di altre (strategy-scout e strategy-researcher non leggono i file `vault_` e `aperture.json` per le idee).
6. Un'idea che ha dati solo dal 2025 (per esempio le notizie o le posizioni di Hyperliquid raccolte dal 30 ottobre 2026) non ha periodo di
   sviluppo: si giudica solo in avanti, a tavolino, con le regole scritte prima.

## Detto onestamente
Il 2025 e il 2026 sono già stati visti da tutte le prove fino alla 183 e da G1 ed F5 (sappiamo, per esempio, che G1 ha guadagnato in quegli
anni). Il periodo chiuso non cancella quello che sappiamo: impedisce che le prove nuove siano tarate su quegli anni. La prova più pulita
resta il paper in avanti, sui giorni che nessuno ha ancora visto. Le strategie in corso (G1, G1 neutra, G11, F5, eventi) non cambiano.
