# Revisione separata: la ripartenza del demo delle azioni su un conto Alpaca nuovo (soldi finti)

Revisore del percorso degli ordini, 6 dicembre 2026 (domenica). Area azioni (`stock/`), non le crypto. Unico file scritto: questo; niente
commit. La memoria del revisore (`reviews/INDEX.md`, `reviews/REVIEW_LOG.md`) non è aggiornata: è dell'area crypto e il blocco delle aree
(`AREE.md`, `AREE.json`: questa sessione è «stock») non la lascia scrivere. Conto di Alpaca non chiamato (niente chiavi).

## Riepilogo e verdetto

**REQUEST CHANGES.** Il conto della formula regge (con 30'000 di conto e tre capitali da 10'000 le tre strategie partono da 10'000 e la
somma è sempre il valore del conto, provato), ma il piano così com'è rompe il salvataggio della prima candela dal primo giorno e la modifica
del codice non è neutra con lo stato vecchio. Tre **Bloccanti** (AZ6 il valore del capitale da confermare, AZ7 il salvataggio del lavoro
della prima candela, AZ8 un solo commit), un **Alto** (AZ9: la miscela vende allo scoperto se il suo valore è negativo), quattro **Medi**
(AZ10-AZ13), sei **Bassi** (AZ14-AZ19). Con AZ7, AZ8 e AZ9 corretti e AZ6 confermato dal proprietario il piano si può fare (sotto, «Il
piano corretto»). Test: `python3 -m pytest stock/tests -q` **592 passed, 4 avvisi, 212 s**, nessun fallimento.

## Oggetto

* Branch `claude/brave-albattani-1b12fv`, modifica **non committata** sopra `004b32d2` (in `stock/avanti` uguale a `b91d61a3`).
  Impronte (md5, 8 cifre): `conto.py` e5b1b818, `gamma.py` e885244c, `plancia.py` c94d1526, `resoconto.py` f52c579c, `test_avanti.py`
  8017dd46, `test_correzioni_audit.py` f5988fb6, `test_gamma.py` 00339a4a, `test_resoconto.py` 2e8c2d92, `test_revisione_secondo_giro.py`
  de0353ae. Letti e non cambiati: `miscela.py` 7aee8e1f, `avanti.py` d3340496, `azioni_avanti.yml` bc4edb0b.
* Cosa cambia: `CAPITALE_STRATEGIA = 10_000` e i tre capitali uguali (`conto.py:28-31`); senza stato la prima candela vale il capitale fisso
  (`:127-128`); `parti` scrive `candela_alla_partenza = CAPITALE_CANDELA` (`:268`); Plancia e resoconto prendono il capitale da `conto.py`
  (`plancia.py:24,28`, `resoconto.py:24,31`); quattro file di test con una fixture che rimette 100'000.
* Il piano (non ancora fatto) e i lavori: `azioni_avanti.yml` (ogni mezz'ora nei giorni feriali UTC, `:17`), `azioni_miscela.yml`
  (`:13-14`), `azioni_gamma.yml` (`:13-15`), il server dal lunedì al venerdì (`vps/installa.sh:73-77`), le routine della sessione.
* Invarianti coinvolti: il capitale virtuale delle tre strategie (100'000 → 10'000); il valore della prima candela prima della partenza
  (prima il valore del conto, ora fisso); il conto (circa 96'190 → 30'000).

## Cosa ho eseguito davvero

* `python3 -m pytest stock/tests -q`: 592 passed in 212 s (compresi i file non tracciati della prova 68, fuori da questa modifica).
* `prove_ripartenza.py` (funzioni del repository, niente Alpaca, niente file scritti nel repository) nella cartella di lavoro
  `/tmp/claude-0/-home-user-agentic-trading-system/55688ced-bd2e-59dc-8673-d3e30f31b49e/scratchpad/revripartenza/`:
  S1 partenza con lo stato scritto a mano: candela 10'000, miscela 10'000, prova 45 10'000. S2 lunedì con candela +120, prova 45 −30,
  miscela +50 non realizzati: 10'119,98 + 10'050,00 + 9'969,80 = 30'139,78 = il conto (le tasse sulle vendite stimate tolte a chi vende).
  S3 stato vecchio, conto nuovo, codice nuovo: candela 98'396,57, **miscela −58'396,57**, ordini della sera **SPY −28, QQQ −27**, della
  vigilia **−47, −48**. S4 stesso caso col codice di prima: miscela 31'603,43; S4b conto vecchio e stato vecchio: miscela 97'793,10 col
  codice di prima, **7'793,10** col nuovo. S5-S7 quantità (sotto). S8 quando parte il primo giro della miscela. S9 il diario della candela
  non salvato. S10 Plancia e resoconto con i file vuoti. S11 la prima riga dei valori dopo il commit. S12 valori senza stato.
* `prova_git_add.py` nella stessa cartella: il passo «Salva il diario» di `azioni_avanti.yml` su un repository finto dopo lo spostamento.
* Diari vecchi: nessuna riga «aperta» o «parziale» nella prima candela; la prova 45 non è mai entrata (copertura sempre sopra zero).

**Non verificato** (conto non chiamato): l'equity esatta del conto nuovo («controlla» arrotonda al dollaro); se lo scoperto è attivo sul
conto nuovo; come il demo di Alpaca applica la regola dei 25'000 dollari; i prezzi di lunedì (uso gli ultimi del diario e stime per SPY 750,
QQQ 690, VOO 690).

## Checklist A–F (adattata all'area azioni)

### A. Limiti fissi e interruttori
* Limiti fissi delle crypto: NON APPLICABILE (diff solo in `stock/`).
* Limiti dell'area: `LEVA` e `ESPOSIZIONE_MASSIMA` (`miscela.py:36-37`), `QUOTA`, `POSTI` (`avanti.py:29-30`), `QUOTA` (`gamma.py:34`)
  invariati; i capitali sono costanti nel codice (`conto.py:28-31`), non configurazione, ambiente o Firebase: **OK**. Il capitale cambia:
  invariante modificato (sotto), valore da confermare (AZ6).
* Interruttori `acceso_su_github`, `miscela_accesa`, `gamma_accesa`: non sono nell'elenco da spostare, restano: **OK** (vanno lasciati).
* Il capitale nel codice mentre lo stato della partenza sta nel file: **PROBLEMA** Medio, AZ12 (causa di AZ8).

### B. Ordini
* Quantità intere (`avanti.py:137`, `miscela.py:85`, `gamma.py:75`), prezzi al centesimo nella forchetta (`avanti.py:140`): **OK**,
  invariati; con 10'000 la granularità pesa (AZ11).
* Nomi unici per giorno (`candela15-{giorno}-{titolo}` `avanti.py:393`, `miscela-sera-{giorno}-g-{titolo}` `miscela.py:217,230`,
  `gamma-{giorno}-in` `gamma.py:293`): sul conto nuovo nessun nome vecchio, nessuna collisione: **OK**.
* Stop della prima candela registrato su Alpaca (forchetta, `avanti.py:394-396`): **OK**, invariato. Miscela e prova 45 senza stop per
  posizione: invariato, già deciso.
* Niente scoperto nella miscela: garantito solo se il valore è positivo: **PROBLEMA** Alto, AZ9.
* Margine e regola dei 25'000 dollari non controllati: **PROBLEMA** Medio, AZ13.

### C. Stato e resilienza
* Posizioni e ordini letti da Alpaca a ogni giro (`conto.py:163-170`): **OK**.
* Salvataggio dello stato della prima candela dopo lo spostamento: **PROBLEMA** Bloccante, AZ7.
* Ordine dei passi rispetto agli avvii automatici: **PROBLEMA** Bloccante, AZ8; il primo giro della miscela: AZ10.
* La Plancia che non risponde non ferma gli ordini (`avanti.py:924-930`, `miscela.py:427-428`, `gamma.py:738-739`): **OK**.
* Decisioni su chiusure di giornata e controllo della data dell'ultima barra (`miscela.py:268-270`): **OK**, invariato.

### D. Separazione fra demo e conto vero
* Un solo indirizzo, quello del demo (`alpaca.py:22` `paper-api`, `avanti.py:28`): **OK**. Chiavi nuove nei segreti di GitHub: da
  confermare con Alessio (non verificabile dal codice).

### E. Segreti
* Nessuna chiave nel diff né nel file di stato da scrivere a mano: **OK**.

### F. Test
* 592 passed. La modifica ha un solo controllo nuovo (`test_avanti.py`, stato None); mancano i controlli della formula con lo stato nuovo,
  di `parti` e del valore negativo: **PROBLEMA** Basso, AZ18.

## Problemi

### AZ6 — Bloccante (decisione del proprietario): il valore del capitale
* `conto.py:28` mette **10'000** per strategia. L'unico messaggio del proprietario che mi arriva con questa richiesta dice: «Anzi fai in
  modo che phi strategia usi 1000 anche se su alpaca abbiamo 30k» (cioè **1'000** per strategia). Il brief dice che il proprietario ha
  scartato 1'000, ma il testo di una sua decisione per 10'000 non c'è (il commento a `conto.py:25-27` cita solo «ho messo 30k per essere
  più reali»).
* I numeri (S5-S7): con **1'000** la prima candela non manda nessun ordine (tutti e dieci i titoli di dicembre sopra 98 dollari, il più
  economico SNDK a 98,74), la miscela nessun ordine salvo banca centrale e calma al massimo insieme (1 azione), la prova 45 una VOO. Con
  1'000 due strategie sono di fatto spente: per la regola dell'8 novembre serve il suo ok. Con **10'000**: prima candela 7, 1, 2, 2, 1, 2,
  9, 2, 3, 3 azioni (8'207 dollari su 9'800), miscela 4 SPY e 4 QQQ (8 e 8 alla vigilia), prova 45 14 VOO.
* Correzione: prima del commit la sessione principale mette la scelta davanti al proprietario con questi numeri e scrive la sua risposta
  testuale in `stock/STATO.md`. Il codice è lo stesso con l'uno o l'altro valore (una costante, più il file di stato).

### AZ7 — Bloccante: dopo lo spostamento il lavoro della prima candela non salva più niente
* `.github/workflows/azioni_avanti.yml:82`: `git add stock/avanti/giorni stock/avanti/diario.csv stock/avanti/riepilogo.md
  stock/avanti/elenco_*.csv stock/avanti/valori.csv 2>/dev/null || true`. Git rifiuta tutta l'aggiunta se un solo percorso non esiste
  (provato: «fatal: pathspec 'stock/avanti/diario.csv' did not match any files», nessun file aggiunto, il lavoro scrive «niente da
  salvare» ed esce bene).
* Scenario: dopo lo spostamento `giorni/`, `diario.csv`, `riepilogo.md` e `valori.csv` non esistono, e nessun lavoro li crea tutti insieme
  (quello delle 9:45 crea il file del giorno; quello delle 15:55 crea diario e riepilogo ma non i valori, che si scrivono 20 minuti dopo la
  chiusura, da un lavoro dopo che non ha gli altri). Da lunedì il file del giorno, il diario, il riepilogo e i valori di fine giornata delle
  tre strategie non arrivano mai nel repository; ogni lavoro riparte dal repository vuoto. Il capitale della prima candela resta 10'000 e da
  martedì i suoi guadagni e le sue perdite finiscono nella miscela (S9: candela +120 → candela 10'000,00, miscela 10'169,98): quantità della
  miscela sbagliate, misura persa, Plancia senza storia. In silenzio: il lavoro è verde.
* Correzione (nello stesso commit dello spostamento): in `azioni_avanti.yml:82` un percorso alla volta, solo se esiste, come
  `azioni_gamma.yml:79`: `for f in stock/avanti/giorni stock/avanti/diario.csv stock/avanti/riepilogo.md stock/avanti/valori.csv; do if [ -e
  "$f" ]; then git add "$f"; fi; done; git add stock/avanti/elenco_*.csv 2>/dev/null || true` (provato: aggiunge quelli che ci sono). Lo
  stesso in `azioni_miscela.yml:78` (`miscela_stato.json` e `miscela_diario.csv` non esistono fino alla prima sera).

### AZ8 — Bloccante: la modifica del codice non è neutra con lo stato vecchio; serve un solo commit
* Il brief dice che la modifica «non cambia niente finché esiste il conto_condiviso.json vecchio»: **non è così**. `CAPITALE_MISCELA` e
  `CAPITALE_GAMMA` entrano subito nella formula (`conto.py:104`, `:147-149`), mentre `conto_alla_partenza` e `candela_alla_partenza`
  vengono dal file. Con il file vecchio e il conto nuovo da 30'000 la miscela vale −58'396,57 e alla prima sera vende allo scoperto 28 SPY
  e 27 QQQ (circa 40'000 dollari su un conto da 30'000), alla vigilia 47 e 48 (S3; con il codice di prima varrebbe 31'603,43, S4). Con il
  file vecchio la prima candela calcola i posti su 98'396 (9'643 dollari a posto): circa 6 ordini su 10 passano sul potere d'acquisto di
  60'000.
* Correzione: codice, spostamento, `conto_condiviso.json` nuovo, correzione di AZ7 e AZ9 e testi in **un solo commit**, spinto **domenica
  prima delle 23:30 UTC** (il primo lavoro automatico è la miscela lunedì alle 00:05 UTC, `azioni_miscela.yml:13`; il server parte lunedì
  alle 8:22 di New York), dopo aver guardato che nessun lavoro delle azioni sia in corso. Oggi, fino al commit, con il codice di `HEAD` e lo
  stato vecchio un avvio farebbe niente (miscela «la sera è già fatta», S8; prima candela «borsa chiusa»; prova 45 nessuna riga da
  completare); il pericolo nasce solo con il codice nuovo senza lo stato nuovo.

### AZ9 — Alto: la miscela vende allo scoperto se il suo valore è negativo
* `miscela.py:81-89` (`ordini`) e chi lo chiama (`sera` `:290-297`, `fed` `:319-325`) non controllano che `valore` sia positivo e
  plausibile; `esposizione` (`:76`) controlla solo le frazioni. La revisione della leva (`REVISIONE_LEVA.md`, B «Niente scoperto») copriva
  solo l'esposizione negativa. Un valore negativo (lo stato vecchio di AZ8, un errore di battitura nel file scritto a mano, per esempio
  3000 invece di 30000, o un errore della contabilità) diventa una vendita allo scoperto di SPY e QQQ, moltiplicata dalla leva (S3).
* Correzione: in `sera` e `fed`, prima degli ordini, fermarsi con errore e allarme sulla Plancia se `valore <= 0` o `valore > 3 *
  conto.CAPITALE_MISCELA` (o sopra l'equity del conto); in `ordini` `voluto = max(0, ...)`; lo stesso controllo per la prima candela in
  `apri` (`avanti.py:367-368`, valore sopra l'equity o sopra 3 volte `CAPITALE_CANDELA`) e per `gamma.capitale` (`gamma.py:290`). Un test
  con un valore negativo che deve fermarsi senza mandare ordini. È codice del percorso degli ordini: va riguardato (solo quelle righe)
  prima del commit.

### AZ10 — Medio: il primo giro della miscela non è lunedì sera
* Il punto 3 del piano è sbagliato (S8). Senza `miscela_stato.json` lo stato vuoto (`miscela.py:130-133`) fa dire a `cosa_fare` (`:112-125`)
  «sera» per venerdì 4 dicembre a ogni avvio da venerdì 19:01 a lunedì 9:15 di New York. Con il commit di domenica il primo lavoro di
  GitHub (lunedì 00:05 UTC, domenica 19:05 di New York) fa il primo giro con le chiusure di venerdì e manda gli ordini per l'apertura di
  **lunedì 7** (`miscela-sera-2026-12-04-g-…`); martedì 8 alle 14:00 la vigilia della banca centrale del 9 (`fomc.py:33`) aggiunge. Non è
  pericoloso (lunedì circa 24'000 dollari esposti su 30'000), ma `MISCELA.md` e `STATO.md` devono dirlo. Rimandare a martedì chiederebbe
  uno stato scritto a mano: sconsigliato.

### AZ11 — Medio: la misura cambia con le azioni intere a 10'000
* Prima candela (S5): 8'207 dollari investiti su 9'800; MU e META 1 azione (65-73% del posto), NVDA il 99%: pesi diversi fra titoli. La
  commissione di Interactive Brokers stimata (`avanti.py:144-145`, minimo 1 dollaro) fa 20 dollari al giorno, lo 0,24% dell'investito al
  giorno (prima circa lo 0,02%): la media netta della prima candela non sarà confrontabile con il periodo vecchio né con la prova.
* Miscela (S6): il troncamento (`miscela.py:85`) lascia in media mezza azione per fondo (circa il 7% del capitale); la soglia del 10% di un
  sesto (167 dollari) è sotto il prezzo di un'azione, quindi non frena più niente: vicino a un numero intero la miscela può comprare e
  vendere 1 azione in sere vicine.
* Un titolo sopra il posto si salta con la nota «candela mancante o piatta» (`avanti.py:383-385`): motivo sbagliato nel diario.
* Correzione: niente nel codice adesso; va detto a gate2-reconciler e al proprietario, e nel backlog.

### AZ12 — Medio: i capitali stanno nel codice, non nello stato della partenza
* `conto.py:148` usa `CAPITALE_MISCELA`, `:104` e `:147` `CAPITALE_GAMMA`; `miscela_alla_partenza`, scritto nel file (`:269`), non lo
  legge nessuno. Cambiare la costante rivaluta di colpo una strategia già partita: è la causa di AZ8.
* Correzione: la formula legge `stato["miscela_alla_partenza"]` e un nuovo `gamma_alla_partenza` (la costante solo per un file nuovo).

### AZ13 — Medio: margine e regola dei 25'000 dollari senza controllo
* Margine: con 10'000 a strategia lunedì al massimo circa 24'000 esposti, martedì (vigilia, calma al massimo) circa 34'000 (miscela 16'500,
  prima candela 8'200, prova 45 9'700) su un potere d'acquisto di 60'000: nessun rifiuto atteso; AZ1 a questa scala è chiuso nei fatti.
  «In giornata 0» e moltiplicatore 2 sono di un conto non ancora segnato come chi compra e vende in giornata: gli ordini si controllano sul
  potere d'acquisto di 60'000.
* La regola: con equity sopra 25'000 si compra e vende in giornata senza limiti; dopo i 10 ingressi di lunedì Alpaca probabilmente segna il
  conto (moltiplicatore 4). Il conto ha solo 5'000 dollari di margine (−16,7%). Sotto 25'000, secondo le regole pubblicate da Alpaca (non
  verificabile senza chiamare il conto), le uscite nella stessa giornata (le 15:55 della prima candela, l'asta della prova 45) possono
  essere rifiutate: posizioni tenute la notte, le due strategie ferme per «posizioni rimaste». Nessun codice legge l'equity contro 25'000
  (`conto.py:179` legge moltiplicatore e potere d'acquisto, nessuno li usa).
* Correzione: in `apri` ed `entra`, sotto 26'000 dollari di `last_equity` nessun ingresso e un allarme; decide il proprietario.

### Bassi
* **AZ14** `resoconto.py:245` si ferma senza `diario.csv` (FileNotFoundError) e `:91` con un diario vuoto (ValueError, S10): sola lettura,
  lanciato a mano il lunedì; serve una guardia.
* **AZ15** Il primo lavoro della prima candela dopo il commit scrive una riga dei valori del **2026-12-04** con il conto nuovo (S11: a
  domenica 19:15 la seduta da registrare è venerdì): 10'000 per tutte, prova 45 vuota. È una base prima di «dal», innocua; va saputo.
* **AZ16** `conto_alla_partenza` scritto a mano: ogni differenza dall'equity vera va alla miscela per sempre; «controlla» arrotonda al
  dollaro (`avanti.py:962`). Scrivere il valore esatto.
* **AZ17** Senza stato la prima candela vale sempre 10'000 anche con il suo diario (`conto.py:127-128`, S12): se il file si perde o la
  miscela è spenta il suo valore non si muove più.
* **AZ18** Test: mancano la formula con lo stato nuovo (S1, S2), `parti` che scrive `CAPITALE_CANDELA`, il valore negativo (AZ9); la fixture
  è copiata in quattro file; `plancia.CAPITALE` è fissato all'importazione e la fixture non lo rimette.
* **AZ19** Lo scoperto sul conto nuovo non è verificato (`shorting_enabled` non è nella risposta di «controlla»): se è spento tutte le
  vendite d'ingresso di prima candela e prova 45 sono rifiutate (si vedrebbe nel diario di lunedì sera).

## Invarianti modificati
* Capitale virtuale per strategia: 100'000 → 10'000 (`conto.py:28-31`), da confermare (AZ6).
* La prima candela: prima della partenza valeva il conto, ora il capitale fisso (`conto.py:128`); alla partenza il capitale fisso, non il
  conto (`:268`).
* Conto: da circa 96'190 a 30'000; esposizione possibile da circa 3 volte il conto (300'000 virtuali su 96'000) a circa 1,1 volte.
* Invariati: leva 1,5 e tetto della miscela, quote, posti, nomi degli ordini, interruttori.

## Il piano corretto, passo per passo
0. Il proprietario sceglie il capitale (10'000 o 1'000, AZ6); la risposta testuale in `stock/STATO.md`.
1. Correzioni nella cartella di lavoro: AZ7 (`azioni_avanti.yml:82`, `azioni_miscela.yml:78`), AZ9 (guardie e test); consigliato AZ12.
2. `python -m pytest stock/tests -q`; revisione separata delle sole righe di AZ7 e AZ9.
3. `git mv` in `stock/avanti/archivio/2026-12-04/`: `diario.csv`, `valori.csv`, `miscela_diario.csv`, `miscela_stato.json`,
   `gamma_diario.csv`, `conto_condiviso.json`, `riepilogo.md`, `resoconto.md`, `giorni/`, `gamma_giorni/`. Restano: `elenco_2026-12.csv`
   (l'elenco del mese; senza si ricalcolerebbe a metà mese), `elenco_2026-11.csv`, `sp500_membri*`, `acceso_su_github`, `miscela_accesa`,
   `gamma_accesa`. Lo script di ricerca `stock/prove/m079.py` legge i diari: dopo legge quelli nuovi.
4. `conto_condiviso.json` nuovo con `dal` 2026-12-06, l'equity esatta (AZ16) e i tre capitali scelti (con AZ12 anche
   `gamma_alla_partenza`).
5. Testi: `MISCELA.md` (primo giro al primo avvio dopo il commit con le chiusure di venerdì, ordini all'apertura di lunedì 7: AZ10),
   `REGOLE.md`, `GAMMA.md`, `STATO.md`.
6. **Un solo commit** con tutto, controllato con `git show --stat`; push **domenica prima delle 23:30 UTC**, con nessun lavoro delle azioni
   in corso (AZ8).
7. Controlli dopo: lunedì 00:05-00:30 UTC nel repository `miscela_stato.json` e `miscela_diario.csv` con gli ordini per lunedì (circa 4 SPY
   e 4 QQQ con 10'000) e `valori.csv` con la riga del 4 dicembre a 10'000 (AZ15); lunedì dopo le 9:45 di New York
   `giorni/2026-12-07.json`; lunedì sera `diario.csv`; martedì mattina un «controlla» per moltiplicatore e giornate contate.

## Decisioni per Alessio
1. Il capitale per strategia: 10'000 o 1'000 (con 1'000 prima candela e miscela non operano: AZ6).
2. La miscela parte all'apertura di lunedì 7 (decisa domenica sera sulle chiusure di venerdì), non martedì (AZ10).
3. Sotto 25'000 dollari di conto: fermare le strategie in giornata, o rimettere soldi finti nel demo (AZ13).
4. La misura con le azioni intere (AZ11): accettare le differenze dalla prova o pensare a un capitale più grande.

## Domande aperte
1. Il capitale: il messaggio del proprietario che ho dice 1'000 per strategia; il brief dice che ha scartato 1'000 per 10'000. Qual è la
   sua decisione, con il testo?
2. Va bene che la miscela entri lunedì all'apertura invece che martedì?
3. L'equity esatta del conto nuovo (30'000,00?) e lo scoperto attivo? (sul sito di Alpaca o con un «controlla» che lo stampi)
4. Le routine della sessione girano anche la domenica? Con il codice di oggi e lo stato vecchio non fanno niente; dopo un commit del solo
   codice farebbero gli ordini di AZ8.

## Secondo giro (6 dicembre 2026, sera)

Stesso revisore, stessa area (azioni). Unico file scritto: questo; niente commit; Alpaca non chiamato (niente chiavi). La memoria del
revisore in `reviews/` resta dell'area crypto (blocco delle aree), come al primo giro.

### Verdetto

**APPROVE, con le condizioni sul commit qui sotto** (riguardano come si committa, non il codice). Nessun Bloccante, nessun Alto.
AZ6, AZ7, AZ9 e AZ10 chiusi; AZ8 diventa una condizione del commit, e il suo pericolo (le vendite allo scoperto) ora lo ferma anche il
controllo di AZ9. Nuovi: un **Medio** (AZ20) e quattro **Bassi** (AZ21-AZ24). Restano aperti i Medi AZ11, AZ12, AZ13 e i Bassi AZ14-AZ17,
AZ19 del primo giro (AZ18 in parte chiuso). Test: `python3 -m pytest stock/tests -q` **593 passed, 4 avvisi, 188 s**; dopo i test la
cartella di lavoro è identica (stato di git e `conto_condiviso.json` con la stessa impronta).

### Oggetto

* Modifica non committata sopra `004b32d2`. Impronte (md5, 8 cifre): `avanti.py` edeb845b, `conto.py` fd8ac427, `gamma.py` 60980539,
  `miscela.py` 54f754c7, `plancia.py` c94d1526, `resoconto.py` f52c579c, `conto_condiviso.json` e6ef33f5, `azioni_avanti.yml` e6613bd9,
  `azioni_miscela.yml` c2c5dbdb, `m079.py` 18a55fc1, `test_avanti.py` 3b18b9f2 (gli altri quattro test come al primo giro), `STATO.md`
  7f5c98d8, `REGOLE.md` 09946537, `GAMMA.md` 29abd037, `MISCELA.md` 996ffaa8, `archivio/2026-12-04/LEGGIMI.md` 5c1ecb02.
* Spostamento: 34 file con `git mv`, tutti **identici** (rinomina al 100%), già nell'indice. Non tracciati (vanno aggiunti a mano):
  `conto_condiviso.json` nuovo, `archivio/2026-12-04/LEGGIMI.md`, questo file. Le modifiche al codice, ai lavori e ai testi non sono
  ancora nell'indice.

### Cosa ho eseguito davvero (cartella `/tmp/claude-0/-home-user-agentic-trading-system/55688ced-bd2e-59dc-8673-d3e30f31b49e/scratchpad/revripartenza2/`)

* `prova_salvataggi.py`: il passo «Salva» dei due lavori preso **testuale** dai file YAML, con `bash -e` come su GitHub, su repository
  finti con il `stock/.gitignore` vero. Prima candela: niente → «niente da salvare»; solo `giorni/` col file del giorno → aggiunto; `giorni/`
  vuota → niente; tutti i file più due elenchi del mese → tutti aggiunti; solo `valori.csv` (il lavoro della sera) → aggiunto. Miscela:
  niente → niente; stato e diario della prima sera → aggiunti; solo `conto_condiviso.json` → aggiunto. Nessun errore, uscita 0.
* `prova_primi_giri.py`, `prova_gamma_auto.py`, `prova_candela_auto.py`: le funzioni vere del repository con un Alpaca finto e tutti i
  percorsi dei moduli in una cartella temporanea (nessun file del repository scritto). Esiti nella sezione «I primi giri».
* Ricerca dei lettori dei file spostati in `stock/`, `.github/`, `dashboard/`, `scripts/`, `bot/`: fuori dai programmi del demo (che
  leggono i file nuovi, per costruzione) l'unico lettore era `stock/prove/m079.py`, ora sull'archivio; i test usano cartelle temporanee;
  nessun programma scorre `archivio/` (le sole letture di cartelle sono `giorni/` e `gamma_giorni/`, `avanti.py:212`, `gamma.py:488,523,588`).

**Non verificato:** che i segreti di GitHub siano le chiavi del conto nuovo (non so dove è girato il «controlla» di oggi); l'equity esatta
(«controlla» arrotonda al dollaro); lo scoperto attivo sul conto nuovo; i prezzi veri di lunedì.

### I punti del primo giro

* **AZ6 — chiuso** (come riferito dalla sessione: il proprietario ha scelto «10'000 a strategia (Consigliato)»). Non vedo il suo
  messaggio; il testo letterale va tra virgolette in `STATO.md` (AZ23).
* **AZ7 — chiuso.** `azioni_avanti.yml:83` e `azioni_miscela.yml:79` aggiungono un percorso alla volta solo se esiste, come
  `azioni_gamma.yml:79`; il modello `elenco_*.csv` senza corrispondenze resta letterale e `[ -e ]` lo salta; con più elenchi li aggiunge
  tutti (provato sopra).
* **AZ8 — condizione del commit.** Con AZ9 un commit spezzato ora si ferma invece di vendere allo scoperto (stato vecchio sul conto
  nuovo: miscela −58'396,57 → fermo; prima candela 98'396 > 30'000 → fermo). Resta un caso brutto: le sole rinomine committate (sono già
  nell'indice) senza il codice nuovo: il codice di `HEAD` riscriverebbe la fotografia con la prima candela a 30'000 e darebbe 100'000
  virtuali alla miscela e alla prova 45 su un conto da 30'000 (ordini rifiutati per il margine, quantità sbagliate). Da qui le condizioni.
* **AZ9 — chiuso.** `conto.controlla_capitale` (`conto.py:42-54`) ferma con ValueError un valore non numerico, None, infinito, zero o
  negativo, o sopra 3 volte il capitale. È chiamata in tutte e quattro le strade che fanno quantità d'ingresso: `miscela.py:290` (la
  sera), `:322` (la banca centrale), `avanti.py:368` (la prima candela), `gamma.py:290` (la prova 45); le altre richieste d'ordine sono
  chiusure calcolate dalle posizioni. Prima del controllo non parte nessun ordine e non si scrive lo stato della strategia: nella sera solo
  `conto.parti`, che scrive la fotografia solo se manca (e qui c'è); nella banca centrale lo stato cambia solo in memoria; nella prima
  candela solo l'elenco del mese e il completamento di righe vecchie del diario; nella prova 45 il file del giorno non si scrive. Il
  valore None nella sera finisce in «valore virtuale non valido (None)» senza ordini. `miscela.ordini` con `voluto = max(0, …)`
  (`miscela.py:85`): con un valore negativo passato a mano chiude e basta. Test nuovo `test_avanti.py:224`.
* **AZ10 — chiuso.** `MISCELA.md:105` dice la prima sera (domenica dopo le 19:00 di New York, chiusure di venerdì) e gli ordini
  all'apertura di lunedì 7: confermato dalla simulazione (M1).

### I primi giri, simulati con un Alpaca finto (conto 30'000, nessuna posizione)

* **M1 la miscela, domenica 6 alle 19:05 di New York** (il lavoro di lunedì 00:05 UTC), stato vuoto: «sera» sulle chiusure del 4
  dicembre; ordini «day» `miscela-sera-2026-12-04-g-SPY` e `-QQQ` (con i miei prezzi finti 6 e 6; con quote di calma più basse 4 e 4, primo
  giro); `miscela_stato.json` con `ultima_sera` 2026-12-04; `conto_condiviso.json` non toccato. Gli avvii dopo (domenica 19:35, lunedì
  8:22 e 9:12 dal server) dicono «la sera è già fatta».
* **M2-M6, F2, C2, G2 i valori rovinati**: fotografia con 3'000 (miscela 37'000), con 300'000 (−260'000), chiavi del conto vecchio (equity
  96'190: miscela 76'190), stato vecchio sul conto nuovo (−58'396,57), miscela None, vigilia con conto 3'000 (−17'000), prima candela con
  −5'000, prova 45 con un diario a −12'000 (−2'000,17): **sempre fermo, nessun ordine, nessuno stato scritto** (nella vigilia `fed` resta 0).
* **F1 la vigilia della banca centrale**, martedì 8 alle 14:00: ordini `miscela-fed-vigilia-2026-12-08-SPY` e `-QQQ`, `fed` 1 nello stato.
* **C1 e CA la prima candela, lunedì 7 alle 9:45** (diretta e dal comando «auto»): 10 ordini «bracket» `candela15-2026-12-07-…` con
  7, 1, 2, 2, 1, 2, 9, 2, 3, 3 azioni (980 dollari per posto); il file del giorno con `valore_conto` 10'000.
* **R1 il primo avvio della prima candela dopo il commit** (domenica 19:15): «oggi la borsa è chiusa», e la riga dei valori del
  **2026-12-04** con conto 30'000, prima candela 10'000, miscela 10'000, prova 45 vuota (AZ15, innocua).
* **G1 e GA la prova 45, lunedì 7**: alle 2:10 «troppo presto»; alle 15:30 con la copertura sotto zero `capitale()` 10'000 e l'ordine
  `gamma-2026-12-07-in` di **14 VOO** a 690 (cartelle mancanti: nessun errore).
* **V1 i valori di lunedì sera** (funzione pura): conto 30'000,26 = prima candela 10'024,46 + miscela 10'004,00 + prova 45 9'971,80;
  la somma torna perché la fotografia (30'000) è la somma dei tre capitali.

### Problemi nuovi

* **AZ20 — Medio: il fermo di AZ9 non lascia traccia dove la si guarda.** `conto.controlla_capitale` alza l'errore e basta: il lavoro
  diventa rosso, ma niente sulla Plancia e niente nei diari. Scenario: la fotografia scritta male o un versamento nel demo (la miscela
  prende tutto il resto: più di 20'000 di differenza la ferma); la miscela resta ferma ogni sera, la Plancia mostra l'ultimo valore, il
  proprietario non lo vede; la prova 45, dopo i tentativi falliti, scrive «saltato: avvio in ritardo» (`gamma.py:642`), un motivo falso;
  la prima candela non scrive niente del giorno. Correzione (sessione principale, non ferma il commit): alle quattro chiamate, come per le
  righe aperte in `avanti.py:360-365`, l'allarme sulla Plancia (per esempio `allarmi/contabilita`) prima di rialzare l'errore; nel backlog.
* **AZ21 — Basso: il test prova la funzione, non il suo posto.** `test_avanti.py:224-238` prova `controlla_capitale` e `ordini`, non che
  `sera`, `fed`, `apri` ed `entra` la chiamino prima di mandare ordini: spostarla dopo `manda` non farebbe fallire nessun test. Correzione:
  un test per strada con un Alpaca finto, un valore negativo, nessuna richiesta POST (come M2, F2, C2, G2 di `prova_primi_giri.py`).
* **AZ22 — Basso: testi da allineare.** Le regole dicono ancora 100'000 (`MISCELA.md:12`, `GAMMA.md:45`; `REGOLE.md:87` «il valore che
  aveva il conto alla partenza»): vale la deviazione in fondo, ma una nota «(10'000 dal 7 dicembre, deviazioni)» evita errori;
  `MISCELA.md:13` «fino a circa 3,8 volte» il conto: ora circa 1,1 volte; `MISCELA.md:105` «da 0 a 17'150»: dopo la prima sera il minimo
  è circa 2'450 (l'ampiezza non scende sotto 0,49); la descrizione sulla Plancia (`miscela.py:411`) «Dalla sera del 7 dicembre» (la prima
  sera con la leva ora è domenica 6, ordini il 7); `REGOLE.md:130` «il messaggio della sera avvisa sotto 26'000»: è una routine della
  sessione fuori dal repository, nessun codice confronta il conto con 25'000 (AZ13 resta aperto); `conto.py:25-27` cita «ho messo 30k» e
  non la scelta dei 10'000.
* **AZ23 — Basso: cosa deve contenere il commit.** `conto_condiviso.json` e `LEGGIMI.md` non sono tracciati e il codice non è
  nell'indice: un `git commit -a` o un commit del solo indice li lascia fuori (senza il file nuovo la prima sera lo scrive da sola con `dal`
  2026-12-04 e il conto letto: innocuo, ma diverso dai testi; senza il codice, il caso brutto di AZ8). In `STATO.md` la risposta del
  proprietario va tra virgolette («10'000 a strategia (Consigliato)»).
* **AZ24 — Basso: i Medi e i Bassi aperti non sono scritti in nessun elenco delle cose aperte** (AZ11-AZ17, AZ19-AZ22): solo qui.
  Correzione: una riga ciascuno nelle cose aperte di `STATO.md` (o nel backlog dell'area).

### Condizioni per il commit (verificabili solo dopo)

1. **Un solo commit** con: le 34 rinomine, `conto_condiviso.json` nuovo (A), `archivio/2026-12-04/LEGGIMI.md` (A), `conto.py`, `miscela.py`,
   `avanti.py`, `gamma.py`, `plancia.py`, `resoconto.py`, i due lavori, `m079.py`, i cinque file di test, `STATO.md`, `REGOLE.md`,
   `GAMMA.md`, `MISCELA.md` (questo file a scelta). Controllo con `git show --stat HEAD` e con le impronte qui sopra (devono essere le
   stesse: se il codice cambia ancora, va riguardato).
2. Push **domenica prima delle 23:30 UTC**, senza lavori delle azioni in corso (`gh run list` sui tre lavori).
3. Consigliato prima del push: il lavoro `azioni_avanti` avviato a mano con il comando «controlla» **su GitHub** (usa i segreti): deve dire
   «valore 30,000». Se dice 96'190 i segreti sono ancora quelli del conto vecchio: la miscela si fermerebbe (M4), la prima candela e la
   prova 45 opererebbero sul conto vecchio.
4. I controlli dopo, come al punto 7 del piano del primo giro: lunedì 00:05-00:40 UTC `miscela_stato.json`, `miscela_diario.csv` e la riga
   del 4 dicembre in `valori.csv` nel repository; lunedì dopo le 9:45 `giorni/2026-12-07.json`; lunedì sera i diari e la riga del 7.

### Decisioni per Alessio (invariate)
1. Sotto 25'000 dollari di conto: fermare le strategie in giornata nel codice, o rimettere soldi finti nel demo (AZ13; un versamento
   richiede di aggiornare `conto_alla_partenza`, se no la miscela si ferma: AZ20).
2. La misura con le azioni intere a 10'000 (AZ11): accettare le differenze dalla prova.

### Domande aperte
1. Il «controlla» di oggi che ha detto «valore 30,000» è girato su GitHub con i segreti o sulla macchina della sessione con le sue chiavi?
2. L'equity esatta del conto nuovo è 30'000,00, e lo scoperto è attivo? (AZ16, AZ19)
