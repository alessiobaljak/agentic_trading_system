# Il funding non letto non vale più zero (31 dicembre 2026)

**Due passate. Vale la seconda, in fondo: APPROVE per il commit, con C509 da mettere nello stesso commit.** La prima parte resta com'era.

### Riepilogo e verdetto
**APPROVE per il commit** (nessun Bloccante, nessun Alto). Il riavvio che carica la modifica tocca le decisioni eseguite dai due demo: serve l'ok di Alessio.
Due Medi: **C502**, della modifica (con tutto il funding giù ogni tentativo dura il doppio; due righe, meglio nello stesso commit), e **C503**, di prima (le candele non lette
hanno lo stesso buco, senza rinvio). Bassi C504-C508.

### Oggetto
Branch `claude/brave-albattani-1b12fv`, modifica non committata sopra `eaa43db7` (alla fine `a25c3023`, file rivisti uguali). `git diff -- bot/portafoglio/f5.py tests/test_paper_f5.py` md5 2b50eb6a.
- `bot/portafoglio/f5.py` 85b3aa56 (prima 0e7c51c4): `RINVII_PER_FUNDING` `:70`, `_funding_giorni` `:405-417`, chiamata `:583-584`, `_manca_il_funding` `:604-618`.
- `tests/test_paper_f5.py` 2715c2be.
Invariati: `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879, `paper_come_demo.py` 2a79ac77, `borsa_finta.py` 021d95dc, `paper_rete.py` a554399f, `main.py` 114485dd, `hard_limits.py` 841f04e6.
Invarianti coinvolti: a che ora e con quali dati nasce la decisione che i due demo, i conti finti e (spento) il conto vero eseguono.

Sonde in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/funding31/sonde/` (`mondo.py`: mercato finto da 130 monete; `giro.py`: il giro di `main.py` con
l'orologio che avanza a ogni richiesta e sette conti finti veri; `test_a_uguale`, `test_b_rinvio`, `test_c_guasti`, `test_d_candele_conti`, `test_e_lunedi`) e `funding31/muta/` (alterazioni). Il mercato finto non è Binance.

### Le sette domande
**1. Scarico riuscito: nessun effetto. Provato.** Codice di prima e di adesso affiancati: 12 mercati casuali, dieci strategie (F5, le quattro con la tendenza, G1, le due con la tendenza, G11, G1 neutra), nove giorni,
tre orari di funding (1, 4 e 8 ore), monete con storia corta e regolamenti in ritardo: stati, richieste e righe del log identici, uno per uno.

**2. Il rinvio. Provato nel giro intero.** Con una moneta muta fino alle 00:40 di martedì: G1 decide alle 01:10 (tentativi 00:05, 00:35, 01:05); G1 con la tendenza e a metà aspettano e decidono nello stesso giro, dopo pochi
secondi, dalla decisione di G1; G11 e G1 neutra hanno rinvii propri (00:44 e 00:49). Il lunedì, con la moneta muta per sempre, F5 decide
alle 01:10 e le sue quattro versioni nello stesso minuto, G1 alle 01:31, G1 con la tendenza e a metà alle 01:41 (possono restare indietro di circa dieci minuti, perché i loro 30 minuti partono dal proprio tentativo). Intanto tutti tengono le posizioni di prima, e valutazione, funding,
protezioni e stop girano.
- Ognuno decide ed esegue **una volta sola**; il giorno dopo si torna alle 00:05. Due decisioni non si sovrappongono: il giro è uno solo e la decisione porta il giorno (`ultimo_lunedi`).
- **Nessuna ora oltre la quale una decisione di un'ora dopo si perde o si esegue male**: i conti scartano oltre 26 ore (G1, `demo_binance.py:124`) o 8 giorni e 2 ore (lunedì, `demo_binance_2.py:67`, `conto_vero.py:202`);
  `_settimana_persa` (`:1436`) riguarda solo la settimana già finita; gli eventi del demo aspettano G1 fino alle 02:00 (`:108`) e sono spenti. I prezzi sono quelli del momento della decisione; il funding delle 01:00 cade nel giorno
  nuovo e non entra nel segnale.
- Conto vero (spento, F5): stessa strada, letta e non simulata.
- Unica eccezione, innocua: un paper **nuovo** di tipo G1 parte solo entro l'una (`f5.py:810`); con due rinvii la prima decisione slitta al giorno dopo.

**3. Una moneta tenuta che non arriva mai: chiusa. Accettabile.** È la regola che ricerca e bot hanno già per ogni segnale mancante (`ventiquattresima.pesi_banda:30-37`), è prudente (senza funding non si sa se tenerla paga o costa) e
costa solo le commissioni di uscita; tenerla vorrebbe dire una regola mai provata. Per F5 resta fuori la settimana. Servono 18 letture fallite di fila in un'ora (o sei risposte vuote) per quella moneta con almeno il 90% delle altre lette: in pratica solo
una moneta con un problema vero. Quante volte sia successo finora non si sa (C506).

**4. Risposta vuota legittima.** Una moneta appena quotata non entra (servono 200 giorni e 20 rendimenti), una sospesa nemmeno (`status` TRADING, `:234-240`, e la candela del giorno): non dovrebbe capitare. **Non verificato su Binance**:
da qui rifiuta le letture (451). Se capitasse, sì: ogni notte un'ora di ritardo (provato per quattro giorni di fila, C505).

**5. Riavvio a metà. Provato** (alle 00:50, dopo due rinvii): il conto dei rinvii riparte da zero, si riprova subito e si decide alle 01:55. Una decisione sola per strategia, nessuna persa. Caso peggiore: un'ora in più per ogni riavvio.

**6. La prova a secco** usa la stessa strada (provato): due rinvii, poi riesce; non opera e non consuma i rinvii del giorno dopo. Il suo messaggio è sbagliato (C504).

**7. Altri dati assenti trattati come zero o come «niente», tutti di prima:**
- candele non lette (`:398-403`, `:575-578`): moneta fuori senza ritentativi né rinvio: **C503**;
- giorni mancanti in una risposta non vuota: `funding_7` `:162` e l'ultimo giorno di G11 `:872` contano zero; protegge solo la soglia del 10% sul regolamento delle 00:00 (`:595`, scelta del 23 ottobre);
- prezzo mark mancante: conto valutato e posizione ribilanciata al prezzo vecchio (`:422-423`, `:504`); una moneta nuova senza prezzo si salta e quel lato resta più piccolo, senza una riga;
- candele dell'ora vuote: l'ordine limite conta «a mercato» senza movimento (`esito_limite` `:101`): solo il costo simulato;
- regolamenti in sospeso non letti per due ore: persi (`FUNDING_IN_SOSPESO_MS`): solo il conto simulato;
- eventi: volume non letto uguale zero (`eventi.py:141`, `:273`, `:280`), l'operazione si perde per sempre senza una riga.

### Checklist A-F
**A.** Limiti fissi invariati: OK (`hard_limits.py` 841f04e6). Nessun limite spostato in configurazione, ambiente o Firebase: OK (`:70` è una costante). Parametri della dashboard: NON APPLICABILE. Limiti del demo: OK, invariati.
Pulsante che chiude tutto: OK, non toccato e attivo durante il rinvio; PROBLEMA C502 mentre dura uno scarico con tutto il funding giù.
**B.** Arrotondamenti, identificativi, «solo riduzione», tipo di prezzo, leva e margine: NON APPLICABILE (nessun codice che manda ordini è toccato). Protezione: OK, lo stop sul conto resta come prima; gli stop per posizione non ci sono, scelta già nota.
**C.** Stato da Binance: NON APPLICABILE. Flussi in tempo reale: NON APPLICABILE. Solo candele chiuse: OK (segnale e volatilità sui giorni prima di m). Errori delle interfacce: OK, nessun tentativo infinito per una moneta sola; PROBLEMA C502, C503.
Firebase che non risponde: OK, il rinvio non lo usa. Orologio: NON APPLICABILE.
**D.** OK: `f5.py` non ha chiavi né indirizzi degli ordini; `DRY_RUN`, chiavi e client dei demo non toccati; conto vero spento.
**E.** Nessuna chiave in codice o log: OK (il log stampa solo nomi di monete). Chiavi di Binance e regole pubblicate: da confermare con Alessio, come prima.
**F.** `python3 -m pytest tests/ -q`: **3714 passed** in 249 s (limiti fissi compresi: `test_risk`, `test_sizing`, `test_demo_binance`, `test_conto_vero`). `python3 -m pytest research/src/tests -q`: **3146 passed, 9 skipped** in 485 s.
Il test nuovo si accorge di otto alterazioni su nove (codice di prima, vuoto uguale zero, senza ritentativo, uno o tre rinvii, rinvii mai azzerati, mai rinviare, rinviare sempre); non della nona (C508).

### Problemi
**C502, Medio (della modifica). Con tutto il funding giù ogni tentativo dura il doppio, e intanto le protezioni dei demo sono ferme.** `f5.py:607-608` richiede subito di nuovo **tutte** le monete mancanti, anche quando sono tutte, cioè quando la
decisione si rinvia comunque per la soglia del 10% (`:595`). Provato con 94 monete: se Binance non risponde, da 82 a 164 minuti per tentativo; con il limite di richieste (429), da 143 a 286; con errori immediati, da 12 a 23. Il giro è uno
solo: per quel tempo pulsante e stop sul conto dei due demo non girano (il conto vero solo fra un paper e l'altro). Il blocco lungo c'era già (C482, C493, «tetto di tempo unico prima del conto vero»), la modifica lo raddoppia.
Correzione, in `_manca_il_funding`: contare prima le monete mute; se sono più del 10% di `funding`, scrivere la riga e `return True` senza richiederle e senza contare il rinvio; il ritentativo subito solo per poche. Chiude anche metà di C504.

**C503, Medio (di prima; da chiudere prima del conto vero). Le candele non lette tolgono la moneta senza ritentativi né rinvio.** `_giornaliere` `:398-403` dà un elenco vuoto, `universo` `:142-145` la scarta. Provato: una moneta tenuta con le
candele non lette è chiusa al primo tentativo e sostituita, F5 per tutta la settimana; con 25 tenute su 37 non lette si decide lo stesso su 70 monete e le 25 si chiudono, e i conti eseguono; con tutte non lette (ma l'elenco dei contratti sì) il paper **chiude tutto**
e segna la decisione come presa: nessun nuovo tentativo fino al giorno dopo, o al lunedì dopo per F5. In quest'ultimo caso demo e conto vero rifiutano i pesi vuoti con l'allarme e tengono le posizioni (provato su sette conti finti).
È più probabile del buco appena chiuso: una richiesta per ogni contratto (circa 500) invece di 100. Correzione, in una modifica a parte: `_giornaliere` dà None se la richiesta non riesce, una seconda richiesta alla fine per le mancanti, rinvio come per il funding se manca una moneta tenuta o più di
qualche moneta; mai decidere con meno di `MIN_MONETE`.

**C504, Basso. Due messaggi sbagliati.** Oltre la soglia del 10%, dal terzo tentativo il log dice «si decide senza di loro» e subito dopo «regolamento non ancora pubblicato»: non si decide affatto (provato). E la prova a secco rinviata dice «exchangeInfo non disponibile» (`:630`).

**C505, Basso. Una moneta sempre vuota ritarda ogni notte.** Provato: G1, G11 e G1 neutra decidono ogni notte fra le 01:10 e le 01:20 e riscaricano tutto due volte in più a testa (circa 4 minuti l'una sulla macchina, 24 in tutto). Correzione: non rinviare per una moneta già
esclusa alla decisione prima (basta ricordarla in memoria), solo il ritentativo subito.

**C506, Basso. «In 302 decisioni non era mai successo» non si può dire.** `f5.py:407`. La misura (`dati_freschi.py`) cerca «GET ... fallito», ma `_chiedi_http` dopo tre 429 o 418 torna None **senza scrivere niente** (`:204-206`, provato), e una risposta vuota
non lasciava traccia. Proprio il 429 è la causa più plausibile: il funding ha un limite suo (500 richieste in 5 minuti, secondo la documentazione di Binance). Correzione: «non se n'è vista traccia nei registri», e una riga di log anche dopo tre 429 o 418.

**C507, Basso. L'esclusione resta solo nel log.** Se una moneta tenuta viene chiusa perché il funding non si legge, su Firebase non c'è scritto. Correzione: `senza_funding` (elenco) e numero di rinvii nel nodo `ribilanciamenti/<data>` (`:529-540`), così il confronto del lunedì lo spiega.

**C508, Basso. Il test non prova il caso per cui è nato.** Con F5, se dopo i rinvii la moneta valesse di nuovo zero, il test passerebbe: nel suo mercato lo zero sta in mezzo alla classifica, non fra le comprate. Correzione: tassi tutti positivi (come il funding di base), e uguaglianza con i pesi
calcolati senza quella moneta. Manca anche un test del giro (30 minuti fra i tentativi, G1 con la tendenza che aspetta): lo coprono le mie sonde, non la suite.

### Cosa regge
Il buco era vero e grave nel verso giusto: con il funding di base positivo, lo zero metteva la moneta fra le comprate. Il ritentativo a fine elenco è la cura adatta al limite di richieste (la finestra nel frattempo è passata). Nessun effetto nei giorni normali.
Il rinvio non duplica, non perde e non fa invecchiare nessuna decisione.

### Invarianti modificati
- **Nuovo**: una moneta senza funding non vale mai zero; al massimo due rinvii da 30 minuti, poi resta fuori (e si chiude se era tenuta).
- **Cambiato**: per una moneta sola la decisione può arrivare fra le 01:10 e le 01:20 (il lunedì fino alle 01:45) invece che alle 00:09-00:25. Limiti fissi, stop, età massima delle decisioni e ordini: invariati.

### Decisioni per Alessio
1. L'ok al riavvio che carica la modifica (i due demo eseguono queste decisioni).
2. Da sapere: se il funding di una moneta in portafoglio non si legge per un'ora, quella moneta si chiude. Consiglio di lasciarlo così.

### Domande aperte
1. Binance può dare una risposta vuota per una moneta in scambio da più di 200 giorni? Da qui non si legge (451); lo può dire la macchina con tre letture pubbliche.
2. È mai successo finora? I registri non possono dirlo (C506); dal riavvio in poi sì, perché ogni caso scrive «funding non letto».

---

# Seconda passata: candele e funding con la stessa regola

### Riepilogo e verdetto
**APPROVE per il commit** (nessun Bloccante, nessun Alto finché ci sono solo soldi finti). Un Medio della modifica, **C509**: con le candele giù a lungo le protezioni dei demo girano una volta ogni tre ore; cura di poche righe, provata, da mettere
nello stesso commit. **Per il conto vero C509 vale Alto**: senza, non si accende. Bassi C510, C511 e quel che resta di C508. Riavvio: ok di Alessio, come prima.

### Oggetto
Non committata sopra `254e4611`: `f5.py` 7aad53a6 (da 0e7c51c4), `test_paper_f5.py` 2725db59; tutto il resto di `bot/` ha le impronte della prima passata. `_mancano_letture` `:625-650`, chiamate `:586-589` e `:599-602`, nessun peso con posizioni `:617-619`,
`_giornaliere` `:407-413`, costanti `:70-71`, 429 e 418 nel log `:206-207`, nodo `senza_dati` `:545`. Sonde nuove: `test_f_uguale_fb`, `test_g_tempi`, `test_h_strade`, `test_i_protezioni`, `test_l_presto_*`; alterazioni `muta/muta2.py`.

### Cosa è stato chiesto
**Letture riuscite: nessun effetto. Provato.** Vecchio e nuovo affiancati, dieci strategie: 12 mercati per nove giorni (stati, richieste e log identici) e altri tre per otto giorni con Firebase finto: ogni scrittura identica, in più solo `senza_dati` vuoto.

**`_ultime_giornaliere`.** Identiche a prima per tutte e dieci; G1 neutra ha ancora 100 candele, le altre 40. Durante un rinvio le candele in memoria possono essere già quelle nuove e la decisione ancora quella di ieri: le versioni con la tendenza guardano il giorno della
decisione (`_dalla_fonte`) e aspettano. Una moneta muta resta come elenco vuoto, mai None.

**Chiudere tutto per dati mancanti: non è più possibile per le letture mute. Provato.** 40 guasti casuali (1-100% delle monete, candele, funding o tutti e due, nessuna risposta o risposta vuota) su dieci strategie e sei tentativi: mai un portafoglio vuoto. Restano i rifiuti dei pesi vuoti nei demo.
Il caso di prima (tutte le candele mute) ora tiene le posizioni e riprova. Resta C511.

**Rinvii e regolamento delle 00:00.** Si sommano senza disturbarsi: due rinvii in tutto fra candele e funding, l'attesa del regolamento non li consuma e non ha limite, come prima. Provato con tre cause di fila: decisione unica alle 03:05. Una conseguenza voluta: finiti i due rinvii per una moneta,
un'altra moneta tenuta che diventa muta dopo si chiude al primo tentativo.

**Tempi peggiori.** Una moneta sola: come nella prima passata (01:10-01:20, il lunedì 01:45); la notte dopo si torna alle 00:05 (provato, C505 chiuso). Minuti per tentativo, con 500 contratti e le richieste vere di `_chiedi_http`:

| Guasto | Binance non risponde | errore immediato | troppe richieste (429) |
|---|---|---|---|
| tutte le candele, prima e adesso | 433 | 58 | 758 |
| tutte le candele, con la cura di C509 | 44 | 6 | 77 |
| tutto il funding, prima e adesso | 90 | 15 | 155 |
| tutto il funding, con la cura di C509 | 13 | 5 | 20 |
| 49 candele su 500, prima e adesso | 46 e 88 | 9 e 14 | 78 e 152 |

Con anche l'elenco dei contratti giù (Binance tutto fermo) il tentativo finisce in meno di un minuto: il caso lungo è solo «elenco sì, candele no».

### Problemi
**C509, Medio oggi; Alto per il conto vero. Il rinvio senza limite lascia i conti senza protezioni per ore.** `f5.py:586`: `pesi_del_lunedi` chiede le candele di tutti i 500 contratti anche quando le prime 51 mute hanno già deciso il rinvio. Prima, con tutte le candele mute, il paper segnava la decisione come presa (male) e per quel giorno non
scaricava più; ora riprova sempre, e poiché un tentativo dura più di mezz'ora ricomincia al giro dopo. Provato nel giro intero, candele giù otto ore con errori immediati: le protezioni del primo demo (stop sul conto e pulsante) girano **quattro volte in otto ore**, ogni 118-177 minuti; prima l'attesa durava tre ore e poi finiva. Con Binance che non
risponde ogni attesa è molto più lunga. Il conto vero gira fra un paper e l'altro, quindi circa ogni ora.
Correzione, provata in `vecchio/f5_presto.py` (attesa massima da 177 a 13 minuti sul primo demo e 19 sul secondo; quattro mercati affiancati identici a prima; i test di `test_paper_f5.py` e `test_paper_g1t.py` passano):
```python
    @staticmethod
    def _leggi(monete, leggi: Callable) -> dict:
        """{moneta: dati o None}; ci si ferma appena le mute superano il 10% (la decisione si rinvia comunque, `_mancano_letture`)."""
        letti, mute = {}, 0
        for s in monete:
            letti[s] = leggi(s)
            mute += letti[s] is None
            if mute > 0.1 * len(monete):
                break
        return letti
```
e in `pesi_del_lunedi`: `giornaliere = self._leggi(contratti, self._giornaliere)`; poi `sigma = {s: sigma_30({d: v[1] for d, v in giornaliere[s].items()}, m) for s in uni}`,
`con_sigma = self._leggi([s for s in uni if np.isfinite(sigma[s])], lambda s: self._funding_giorni(s, (m - 8) * GIORNO_MS))` e, dopo il controllo, `funding = {s: con_sigma.get(s) for s in uni}`. Più un test: con tutte le candele mute le richieste si fermano poco oltre il 10%.
Con la cura restano possibili 44-88 minuti se Binance non risponde o ne mancano 49: quello è il tetto di tempo unico già chiesto prima del conto vero (C482, C493).

**C510, Basso. `senza_dati` delle versioni con la tendenza è vuoto o vecchio.** `:584` lo azzera solo in `PaperF5.pesi_del_lunedi`, che F5 e G1 con la tendenza non chiamano quando partono dalla decisione della base. Provato: un nome rimasto da una decisione fatta da sole dopo un riavvio si riscrive ogni notte, e la moneta esclusa davvero dalla base non compare.
Correzione, in `_ConTendenza.pesi_del_lunedi` quando `d is not None`: `self._senza_dati = dict(getattr(self.fonte, "_senza_dati", {}))`.

**C511, Basso (di prima). Una risposta non vuota ma vecchia vale ancora «moneta fuori» subito.** Se Binance dà le candele senza quella di ieri o di oggi, `universo` `:142-145` scarta la moneta senza rinvio. Provato: 15 tenute su 39 così, tutte e 15 chiuse al primo tentativo; con tutte così si rinvia. Mai visto.
Correzione: contare come muta una moneta **tenuta** senza la candela del giorno prima o del giorno della settimana.

**C508, Basso, resta in parte.** Il test si accorge di 11 alterazioni su 17. Non si accorge di: moneta esclusa che per F5 torna a valere zero (è il buco da cui è partito tutto: nel mercato finto lo zero sta in mezzo alla classifica; servono tassi tutti positivi), rinvii mai azzerati fra una decisione e l'altra, soglia delle cinque
candele, funding riletto ma non usato, G1 neutra con 40 candele, nodo `senza_dati` tolto. Il codice di oggi in tutti e sei i casi è giusto (sonde).

### Problemi della prima passata
C502 chiuso (con un guasto largo nessuna seconda richiesta, tempi uguali a prima). C503 chiuso (resta C511). C504, C505 e C506 chiusi. C507 chiuso per F5, G1, G11 e G1 neutra; per le tendenze C510. C508 in parte.

### Checklist A-F, solo ciò che cambia
**A.** Limiti fissi e limiti del demo invariati: OK. Pulsante e stop sul conto durante i rinvii: OK fra un tentativo e l'altro; PROBLEMA C509 durante un tentativo lungo. **B.** NON APPLICABILE: nessun codice che manda ordini.
**C.** Nessun tentativo infinito per poche monete: OK; per un guasto largo il rinvio è senza limite, giusto per la decisione, PROBLEMA C509 per il tempo. **D, E.** OK, come nella prima passata.
**F.** `python3 -m pytest tests/ -q`: **3731 passed**, 4 avvisi innocui (media di un elenco vuoto nel beta di G1 neutra, mercato finto) in 273 s. Test della ricerca non rilanciati: passati sulla prima versione (3146), la modifica dopo non tocca niente che usano.

### Invarianti modificati (in tutto)
- **Nuovo**: candele o funding non letti non valgono mai zero e non chiudono mai tutto; al massimo due rinvii da 30 minuti per poche monete, senza limite oltre il 10%.
- **Nuovo**: con posizioni aperte e nessun peso non si chiude, si rinvia.
- **Cambiato**: l'ora massima della decisione, come nella prima passata. Limiti fissi, stop, ordini, età massima delle decisioni: invariati.

### Decisioni per Alessio
Le due della prima passata (ok al riavvio; una moneta tenuta e illeggibile per un'ora si chiude), ora valide anche per le candele.

### Domande aperte
Le due della prima passata. Per la seconda («è mai successo?»): dal riavvio in poi lo dicono il log e il nodo `senza_dati`.
