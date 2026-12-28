# Il periodo chiuso delle azioni (fissato l'11 dicembre 2026)

Come per le crypto (`research/VAULT.md`) e come ha deciso il proprietario per le azioni l'11 dicembre 2026 («ogni nuova idea deve vedere
solo i propri dati chiusi»):

* **Periodo di sviluppo**: dall'inizio dei dati al **31 dicembre 2024** compreso. Qui si scrivono, si calcolano e si giudicano le prove.
* **Periodo chiuso**: dal **1° gennaio 2025** a oggi. Si apre **una volta sola**, per la prova che ha passato l'esame e la revisione di
  backtest-auditor, con lo stesso codice salvato, prima del paper o del demo. Le altre prove non lo vedono.
* Se le regole di una prova non dicono cosa serve nel periodo chiuso, vale la regola di base: rendimento netto positivo, Sharpe almeno la
  metà di quello del periodo di sviluppo, discesa più grande non oltre 1,5 volte quella del periodo di sviluppo.
* Il confronto con lo SPY (decisione dell'11 dicembre 2026 in `CLAUDE.md`): la prova deve battere lo SPY con probabilità almeno 0,80 nel
  periodo di sviluppo e batterlo anche nel periodo chiuso. Una strategia fuori mercato per gran parte del tempo si giudica anche sul
  guadagno per unità di rischio, accanto allo SPY: lo dicono le sue regole, scritte prima.
* Il controllo nel codice: `stock/ricerca/vault.py` (scritto con la prima prova) rifiuta di salvare una serie che passa il 31 dicembre
  2024, salvo per la prova aperta, registrata in `stock/ricerca/aperture.json`.

## 17 dicembre 2026: periodo chiuso aperto per tutte le prove
Il proprietario: «aprilo per tutte una alla volta e poi aggiorna la tabella». Le versioni da calcolare sono fissate prima in
`ricerca/CHIUSO_TUTTE.md`. Da questo momento il 2025-2026 non è più un periodo mai visto per nessuna delle prove 1-85: un'idea nuova che
somiglia a una di queste non ha più un periodo pulito; lo si scrive nel registro.

## 23 dicembre 2026: la regola in uso per le prove nuove (dalla 159), una sola
Dal 17 dicembre si apriva con la regola «promuovi in auto» (Sharpe sopra lo SPY) senza passare dal revisore: 86 aperture su 87 riguardano prove che
non avevano passato l'esame, 11 delle 13 senza un sì esplicito del proprietario non avevano visto il revisore (`revisioni/2026-12-23-controllo-intento.md`).
Il proprietario il 21 dicembre ha detto l'obiettivo: rendere più dello SPY. Quindi, in ordine:
1. la versione fissata passa la lettura scritta prima, che contiene sempre il **criterio del proprietario**: rende più dello SPY degli stessi giorni con
   una discesa peggiore non superiore;
2. backtest-auditor scrive PASS (`vault.segna_apertura` lo controlla nel codice), oppure il proprietario chiede l'apertura con parole sue;
3. si apre una volta, con la lettura scritta prima in `ricerca/CHIUSO_TUTTE.md`;
4. va nel paper solo se anche nel 2025-2026 rende più dello SPY con una discesa non superiore. Lo Sharpe più alto da solo non basta più.
L'esame intero (anni, t, probabilità con lo sconto) si riporta sempre accanto: dice quanto è probabile che sia fortuna. Le strategie già in paper e in demo
restano dove sono: si spengono solo con l'ok del proprietario.

**28 dicembre 2026**: dalla prova 210 il codice (`ricerca/vault.py`) rifiuta l'apertura anche con il PASS del revisore se nel registro la prova «non passa» la sua lettura; serve la decisione del proprietario.
