# Il periodo chiuso del forex

**La regola di pietra** (il proprietario, 29 dicembre 2026; testo intero in `REGOLE_COMUNI.md`, sezione 4): **OGNI STRATEGIA È INDIPENDENTE**. Per il forex: una strategia nuova si scrive e si prova senza vedere né gli anni né i
risultati delle altre, nemmeno di crypto e azioni; vede prima il **2016-2024** (calcolo, esame, revisore); solo se passa vede il **2025-2026**, una volta sola, con lo stesso codice e il criterio scritto prima; solo se passa anche quello va nel **paper**. L'ordine non si salta.

* **Sviluppo**: dal 1° gennaio 2016 al **31 dicembre 2024**. Qui si calcola e si giudica.
* **Chiuso**: dal **1° gennaio 2025** al **30 ottobre 2026** (`vault.FINE_CHIUSO`, scritto il 1° gennaio 2027 prima di ogni apertura); i giorni dopo li vede solo il paper. I prezzi del 2025-2026 **non si scaricano nemmeno**: `ricerca/scarica.py chiuso NNN` funziona solo per una prova aperta, e lo stesso controllo sta dentro ogni funzione che scarica. Il comando prende anche tassi e differenze del 2025-2026 (mesi a campione scritti il 1° gennaio 2027 in `scarica.CAMPIONI_CHIUSI`: febbraio, aprile e agosto 2025, maggio e ottobre 2026; la lira tutti i mesi) e ricontrolla l'orologio della fonte.
1. Le regole di ogni prova scrivono prima del calcolo cosa deve succedere nel 2025-2026. Se non lo scrivono vale la regola di base di crypto: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.
2. **Si apre da sola** (il proprietario, 30 dicembre 2026): con «esame intero: passa» nel registro e PASS del revisore, la sessione chiama `vault.segna_apertura(prova, motivo, revisione)` nello stesso giro. Il codice rifiuta se manca una delle due cose o se è già stata aperta.
3. L'apertura vale per quella prova sola. Chi scrive o calcola altre prove non legge `ricerca/aperture.json` né i file che cominciano con `chiuso_`.
4. Nel registro si scrive «2025-2026: passa» oppure «2025-2026: non passa». Solo con il primo `vault.puo_entrare_nel_paper` dice sì.
5. Un ritocco dopo l'apertura è una prova nuova, e per quell'idea il 2025-2026 non vale più: si giudica solo in avanti.

6. **Senza il PASS del revisore sugli strumenti comuni nessuna prova si apre** (dato il 1° gennaio 2027 al secondo passaggio): il codice controlla `revisioni/2027-01-01-strumenti-comuni.md`.

7. **L'eccezione** (il proprietario, 2 gennaio 2027): se a una prova manca un criterio dell'esame, solo lui può farla aprire, una prova alla volta. Il codice (`vault.eccezione`) vuole la sua risposta con le sue parole in `domande/forex.json`, «eccezione del proprietario» nella riga del registro e il PASS del revisore.

Una cosa non si cancella: chi scrive sa a grandi linee com'è andato il mondo nel 2016-2026. La conferma più pulita resta il paper, sui giorni che nessuno ha visto.

**La ricerca nei dati** (2 gennaio 2027, `REGOLE_COMUNI.md` sezione 4): chi cerca legge solo il 2016-2020 (`ricerca/anni_di_ricerca.py`); il 2021-2024 si apre una volta sola, per un altro ricercatore, quando le ricette sono congelate e salvate e la sessione principale ha scritto la prova in `ricerca/giudizi.json`. Poi revisore e 2025-2026 come per tutte.
