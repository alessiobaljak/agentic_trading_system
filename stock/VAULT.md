# Il periodo chiuso delle azioni (fissato l'11 dicembre 2026)

## La regola di pietra (29 dicembre 2026, vince su tutto quello che segue)
**OGNI STRATEGIA È INDIPENDENTE** (testo intero: `REGOLE_COMUNI.md`, sezione 4; il proprietario, 29 dicembre 2026: «voglio che questo sia scritto nella pietra»). Per le azioni:
1. una strategia nuova si scrive e si prova **senza vedere né gli anni né i risultati delle altre** (incarichi fissi in `INCARICHI.md`, doppioni solo per nome);
2. vede per la prima volta il **2016-2024**: calcolo, esame, revisione;
3. solo se passa vede per la prima volta il **2025-2026**, con lo stesso codice e il criterio scritto prima;
4. solo se passa anche quello va nel **paper**. L'ordine non si salta, nemmeno per una «misura»: nel dubbio si chiede al proprietario.

**Chi passa si apre da solo** (il proprietario, 30 dicembre 2026: «se una strategia passa 2021 2024 apri in auto non chiudere»): passati lettura ed esame sul 2016-2024 e avuto il PASS del revisore, il 2025-2026 si apre nello stesso giro, una
volta sola, senza chiedere. Se mancano uno o due criteri (ma nessun anno è in perdita), la domanda va in `domande/azioni.json` con un consiglio e il periodo resta chiuso finché non risponde.

«Passa» vuol dire **tutte e due** le cose: la lettura scritta prima (criterio del proprietario più le due probabilità) e l'esame della sezione 4, punto 4 (probabilità 0,80, gli anni in guadagno, t robusto da 3). **Nessun anno in
perdita** (il proprietario, 31 dicembre 2026: «per quanto riguarda gli anni metti per ora nessuno in perdita», come per le crypto; supera, per ora, l'anno accettato il 29 dicembre sera): sul 2016-2024, contando il guadagno
oltre gli interessi sui contanti (sua decisione del 15 dicembre), ogni anno dev'essere in guadagno. Con un anno in perdita la prova è bocciata: il 2025-2026 **non si apre** e non si chiedono eccezioni. Vale dalle prove
non ancora calcolate il 31 dicembre 2026; le strategie già nel paper, compreso il conto insieme, restano. Lo dice `ricerca/giudizio.py`.

**La base di partenza, dal 2 gennaio 2027** (il proprietario, nella chat delle azioni: «ti ho detto di non perdere negli ultimi 6 anni meglio ancora se dal 2018 , per cui se dal 2021 ad oggi zero anni in rosso di porta in paper demo che mi sembra già un buon campione ... questa è la base di partenza»). Supera, per le azioni, il 2016-2024 tutto in guadagno: **nessun anno in perdita dal 2021 a oggi**. Un anno in perdita fra il 2016 e il 2020 si scrive sempre accanto al risultato, non boccia; a parità di tutto il resto vale di più chi non perde nemmeno dal 2018. Il resto non cambia: più dello SPY con discesa non peggiore, probabilità, t robusto da 3, revisore, poi il 2025-2026 una volta sola (e anche lì nessun anno in perdita), poi il paper; il demo lo decide lui. Le prove già fatte, bocciate solo per un anno prima del 2021 o per condizioni aggiunte da noi, si rileggono con questa base e ripartono dal revisore.

Controlli nel codice: `ricerca/vault.py` (l'apertura), `paper/ordine.py` (il paper rifiuta una linea nuova senza il 2025-2026 passato), `test_regola_di_pietra.py`, `tests/test_prove_indipendenti.py` (le regole dalla 212).

**La ricerca nei dati** (2 gennaio 2027, `REGOLE_COMUNI.md` sezione 4 «Trovare, non indovinare»; il proprietario: «l'obiettivo è trovare, non andare a indovinare ma a trovare»). Dentro il periodo di sviluppo ci sono due pezzi: **anni di ricerca 2016-2020**, dove chi cerca guarda tutto e prova quanto vuole
(`ricerca/anni_di_ricerca.py`), e **anni di giudizio 2021-2024**, che chi cerca non legge mai: le ricette congelate e salvate le calcola un altro ricercatore, una volta sola (`ricerca/dati_di_giudizio.py`, che si apre solo se le ricette sono in git). Per passare: l'esame di sempre su tutto il 2016-2024 e, sul 2021-2024 da solo, ogni anno in
guadagno e probabilità da 0,95. Poi revisore, 2025-2026 una volta sola, paper, come per tutte. Controllo: `test_anni_di_ricerca.py`.

**Com'era fino al 29 dicembre 2026, detto onestamente**: gli incarichi della sessione allo scout e ai ricercatori contenevano lezioni e risultati di altre prove (l'ultimo il 28 dicembre, prove 206-209); la 210 è nata
guardando i risultati della 143; sul 2025-2026 il 17 dicembre si è aperto per tutte le prove fino alla 85, anche bocciate; dal 26 al 28 dicembre sono entrate nel paper, come «misure», le linee 197 e 208, che non avevano
fatto questo percorso: il proprietario le ha fatte togliere il 29 dicembre («Si rimuovile»). Le altre strategie già nel paper restano finché il proprietario non decide.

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
L'esame intero (anni, t, probabilità con lo sconto) si riportava accanto; **dal 29 dicembre è obbligatorio** (sopra, la regola di pietra). Le strategie già in paper e in demo
restano dove sono: si spengono solo con l'ok del proprietario.

**28 dicembre 2026**: dalla prova 210 il codice (`ricerca/vault.py`) rifiuta l'apertura anche con il PASS del revisore se nel registro la prova «non passa» la sua lettura; serve la decisione del proprietario.
