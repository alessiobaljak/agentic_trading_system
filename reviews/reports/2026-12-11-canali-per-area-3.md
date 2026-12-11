# Revisione: canali per area dell'agente della macchina, terzo giro (11 dic 2026)

## Riepilogo e verdetto

**APPROVE** per il commit. Nessun problema Bloccante, nessun problema Alto.

L'Alto del secondo giro, **C342**, è chiuso. La lista delle crypto committata come collegamento non vale più: R03h, R03s, N07 e N03,
con git vero, finiscono con un rifiuto e niente eseguito. Col codice di oggi (HEAD) R03h esegue ancora il programma del commit come
root con le chiavi (N07, «vecchio»). Committare questa modifica chiude quindi un Alto che oggi è aperto sulla macchina.

Chiusi anche:
- C333 (resto): con il codice 128 o un processo ucciso il canale si salta, senza risposta e senza esecuzione (R03y, R18).
- C343: con l'agente non root i comandi delle aree si rifiutano (R11).
- C344: il battito e le risposte non seguono più un collegamento (R13). Resta una parte Bassa, C349.
- C345: `root` e un utente che non esiste non valgono (R12, N06).
- C336 (resto): una riga nel giornale per ogni nome d'area scartato.

Nuovi, tutti Bassi e preesistenti (il codice di oggi fa lo stesso):
- **C348**: il battito collegato a un file che cambia spesso non si scrive mai (N01).
- **C349**: con tutta la cartella `ops/` collegata, root crea o riscrive un `heartbeat.md` nella cartella bersaglio (N02).

Restano nel backlog (P40), come concordato: C339, C346, C347, C340 e C341 in parte.

Prima di scrivere la lista delle azioni sulla macchina servono, come nel secondo giro, i permessi dei file delle chiavi (C346,
decisione 1).

Test: `python3 -m pytest tests/test_ops_agent.py tests/test_hook_aree.py -q` → **186 passed** in 1,98 s. Suite intera: vedi la
sezione F: 3210 passed, nessun fallimento.

## Oggetto

- Branch `claude/brave-albattani-1b12fv`, HEAD `8a83a12`. Modifica **non committata** nel working tree, uguale alla patch
  `reviews/in_attesa/2026-12-11-canali-per-area.patch` (md5 a64c6644; confrontata riga per riga con `git diff HEAD`, a parte le righe
  `index`).
- File di partenza invariati: blob in HEAD `1ee8bba` (`ops_agent.py`, md5 c8d9f508), `c00a4e0` (`.gitignore`), `d333238`
  (`test_ops_agent.py`).
- Impronte dopo la patch:
  - `scripts/ops_agent.py`: e08d882d, 785 righe.
  - `tests/test_ops_agent.py`: 4480a21c, 716 righe.
  - `.gitignore`: cd538211 (uguale al secondo giro).
- Differenza dal secondo giro (`ops_agent.py` 1eb6506d → e08d882d): `carica_lista` `:338-369`, `_scrivi` nuova `:372-379`,
  `_utente_area` `:382-396`, `canali` `:330-332`, `write_heartbeat` `:554`, `elabora` `:704-706` e `:713`, commento `:44-48`, `import
  stat` `:36`. Sei test nuovi in coda, `tests/test_ops_agent.py:642-716`.
- Invarianti coinvolti: nessuno del percorso degli ordini. Limiti fissi, demo, conto vero e Firebase invariati. Toccate le proprietà
  del canale `ops/`: chi decide la lista bianca e cosa può scrivere l'agente come root.
- Righe citate: del file dopo la patch.

## Stato dei problemi del secondo giro

| Problema | Esito | Evidenza |
|---|---|---|
| **C342** (Alto) lista collegata | **chiuso** | `:343` `lexists`; `:347-348` un collegamento si rifiuta sempre; `:349-355` percorso così com'è e cartella vera fino a `ops/`; `:356` git sul percorso non risolto; `:362-368` `O_NOFOLLOW` e `S_ISREG`. Sonde: R03h (→ `.git/HEAD`), R03s (→ lista delle azioni), N07 (R03h contro HEAD e contro il terzo giro: HEAD esegue, il terzo rifiuta), N03 (lista come cartella). Test `:664-690` con git vero. |
| C333 (resto) git con 128 o ucciso | **chiuso** | `:360-361`: solo il codice 1 vuol dire «non tracciata»; ogni altro salta il canale senza risposta (`elabora` `:682-684`). R03y: indice rovinato, `ls-files` 128, nessuna risposta, niente eseguito. R18: -9, lista non valida. Test `:693-699` (128, -9, 2). N04: con git in italiano il codice resta 1 e la lista vale. |
| C343 agente non root | **chiuso** | `elabora` `:704-706`: se l'agente non è root i comandi delle aree si rifiutano, con un motivo scritto. R11. Test `:652-661`. Più severo del suggerito (nessuna eccezione per l'utente dell'area): va bene. |
| C344 battito collegato | **chiuso per il file collegato**; resto in C349 | `_scrivi` `:372-379`: toglie il collegamento e scrive un file normale con `O_NOFOLLOW`; usata per il battito `:554` e le risposte `:713`. R13: il file della macchina resta intatto, `heartbeat.md` torna un file e il cambio si committa. Test `:702-716`. Manca il controllo della cartella `ops/` (C349). |
| C345 `root` come utente | **chiuso** | `_utente_area` `:390-396`: uid 0 e utente inesistente → vuoto. L'uid dell'agente è coperto da C343: un agente non root non esegue comandi delle aree, quindi l'uid dell'agente è sempre 0. R12, N06. Test `:642-649`. Il motivo scritto dice «non ha ancora un utente», non «root rifiutato» (testo, in C341). |
| C336 (resto) nomi scartati | **chiuso** | `canali` `:330-332`: una riga nel giornale per nome. Oggi `ops/aree/` contiene solo `stock/`: niente righe ogni minuto. |
| C339, C346, C347 | backlog P40 | Non riesaminati. R10b (l'utente separato legge un file 644 dalla cartella di lavoro) dà lo stesso esito del secondo giro. |
| C340 test | **in parte** (backlog) | Coperti ora: lista collegata, 128 e -9, agente non root, utente root, battito collegato. Mancano ancora: isolamento in `main` (M10), riserva in `main` (M14), `results` collegata in `elabora` (M13), crypto da capo a fondo (R09), battito con `ops/aree` file (R04). |
| C341 testi | **in parte** (backlog) | Commento `:44-48` corretto. `ops/README.md` e `scripts/install_ops_agent.sh` ancora senza canali per area, 4096 byte, «lista tracciata o collegata non vale», salto con git muto. In più: il motivo di C345 (sopra). |

## Checklist A-F

### A. Limiti fissi e interruttori
- Limiti fissi (`bot/risk/hard_limits.py`): **OK**, non toccati. La modifica tocca solo `scripts/ops_agent.py`,
  `tests/test_ops_agent.py` e `.gitignore`.
- Limiti spostati in configurazione o Firebase: **NON APPLICABILE**.
- Parametri della dashboard: **NON APPLICABILE**.
- Limiti propri di G1 sul demo: **NON APPLICABILE**.
- Pulsante che chiude tutto senza Firebase: **OK**. Il file `ops/demo_binance_chiudi_tutto` arriva con `fetch` e `merge --ff-only`
  (`main`, prima di ogni lettura dei canali), non dipende dalla lista e non passa da `carica_lista`.

### B. Ordini
- Tutti i punti: **NON APPLICABILE**. L'agente non manda ordini.

### C. Stato e resilienza
- Ricostruzione da Binance, flussi, candele chiuse: **NON APPLICABILE**.
- Errori di git: **OK**. Ogni codice diverso da 0 e 1 salta il canale senza rispondere (`:360-361`, `:682-684`); la richiesta resta in
  attesa e il battito ne conta il numero.
- Canale fermo ma non segnalato: **PROBLEMA**, Basso, preesistente (C348).
- Ripetizione delle richieste vecchie: **PROBLEMA**, preesistente, nel backlog (C347).
- Scrittura su Firebase che fallisce: **OK**. `battito_firebase` non è cambiato.
- Orologio: **NON APPLICABILE**.

### D. Separazione fra paper, demo e conto vero
- **OK nel codice** per le aree:
  - comandi solo con un utente separato, non root, e solo da un agente root (`:700-708`, `:390-396`);
  - nessuna chiave nell'ambiente (R10).
- La lista delle azioni non è più usabile dal canale delle crypto (R03s chiuso).
- **PROBLEMA**, nel backlog: C346 (permessi dei file sulla macchina, R10b). Da sistemare prima di scrivere la lista delle azioni.

### E. Segreti e sicurezza
- Esecuzione di un programma del commit come root con le chiavi: **OK**, chiuso (C342).
- Pubblicazione di file della macchina attraverso richieste o cartelle collegate: **OK** (R01, R01b, R02, R16, R17 come nel secondo
  giro).
- Riscrittura di file della macchina da root:
  - **OK** per il battito collegato (R13);
  - **PROBLEMA**, Basso, per la cartella `ops/` collegata (C349).
- Chiavi senza prelievo e limitate all'indirizzo: **da confermare con Alessio**. Invariato: quelle vere non sono limitate.
- Regole di Firebase: **NON APPLICABILE**.

### F. Test
- `python3 -m pytest tests/test_ops_agent.py tests/test_hook_aree.py -q` → **186 passed in 1,98 s**.
- Suite intera (`python3 -m pytest tests/ -q`, nel repository con la modifica): **3210 passed in 183,6 s**, nessun fallimento (lanciata con `-p no:cacheprovider -x`).
- Mutazioni, nella copia `/tmp/claude-0/s/070003159586/scratchpad/sonde_canali2/mut/`: ogni protezione nuova tolta da sola e
  `tests/test_ops_agent.py` lanciato contro la copia. Script: `/tmp/claude-0/s/070003159586/scratchpad/sonde_canali3/mutazioni3.py`.
  - **Prese (8)**:
    - K3: `islink` e `O_NOFOLLOW` della lista tolti insieme;
    - K5: solo 124 e 127 saltano, come prima;
    - K6: cartella della lista non controllata;
    - K8: `_scrivi` che segue i collegamenti;
    - K9: `_scrivi` senza togliere il collegamento;
    - K10: `root` accettato;
    - K11: agente non root che esegue;
    - K12: utente inesistente accettato.
  - **Non prese (4)**, tutte equivalenti, cioè senza danno con le altre protezioni al loro posto:
    - K1 (`islink` tolto) e K2 (`O_NOFOLLOW` tolto): si coprono a vicenda; tolte insieme (K3) il test cade;
    - K4 (git sul percorso risolto, come prima): con i collegamenti già rifiutati da `:347` e `:354` il percorso risolto è uguale a
      quello così com'è;
    - K7 (`S_ISREG` tolto): una lista che è una cartella fa sollevare `read`, il canale si salta per l'errore e niente viene eseguito.

### Le prove eseguite (git 2.43 vero: remoto nudo, copia della «macchina», copia di chi committa; nessun segreto vero)
Script: `/tmp/claude-0/s/070003159586/scratchpad/sonde_canali3/sonde3.py`. Rilancia le sonde del secondo giro con il codice del
terzo giro (`/tmp/claude-0/s/070003159586/scratchpad/sonde_canali/ops_agent_terzo.py`, md5 e08d882d, copia del working tree) al
posto di quello del secondo, più i casi nuovi N01-N07. Lancio: `python3 sonde3.py <nome della sonda>`.

| Sonda | Caso | Esito col terzo giro |
|---|---|---|
| **R03h** | `ops/allowlist` → `../.git/HEAD` + eseguibile nel commit | **rifiutata** («la lista bianca di questo canale è un collegamento…»), niente eseguito |
| **R03s** | `ops/allowlist` → lista delle azioni (indice: modo 120000) | **rifiutata**, niente eseguito |
| **N07** | R03h contro HEAD e contro il terzo giro | HEAD: `CODICE-DEL-COMMIT uid=0 chiave=chiave-vera-finta`; terzo giro: rifiutata |
| R03 | `git add -f ops/allowlist` con un file normale | rifiutata («nel repository») |
| N03 | `ops/allowlist` committata come cartella | rifiutata («nel repository»), niente eseguito |
| **R03y** | lista tracciata, indice rovinato, `ls-files` 128 | **nessuna risposta, niente eseguito**; riga «git non risponde» nel giornale |
| R03x | indice rovinato a metà (`ls-files` 0) | rifiutata («nel repository») |
| **R18** | `ls-files` con -9 | lista non valida, canale saltato |
| N04 | git con la lingua italiana, lista non tracciata | codice 1, lista valida (voce `eco` disponibile) |
| **R11** | agente non root con `utente.stock` | **rifiutata** («l'agente della macchina non gira come root…»), niente eseguito |
| **R12**, N06 | `utente.stock` = `root` | **rifiutata**, niente eseguito; il motivo dice «non ha ancora un utente di sistema separato» |
| N05 | lista dell'area in `/etc` che è un collegamento (scelta della macchina) | rifiutata con il motivo «collegamento» |
| **R13** | `ops/heartbeat.md` collegato a un file della macchina | **file della macchina intatto**; `heartbeat.md` torna un file normale e si committa. HEAD lo riscrive |
| N01 | `ops/heartbeat.md` → `../.git/FETCH_HEAD` | battito mai scritto, Firebase mai chiamato, due giri, HEAD e terzo giro uguali (C348) |
| N02 | tutta `ops/` collegata a una cartella della macchina con un suo `heartbeat.md` | **riscritto col battito**, HEAD e terzo giro uguali (C349) |
| R01, R01b, R02, R02b, R04-R08, R14-R17 | casi del primo e del secondo giro | esiti uguali al secondo giro |
| R09 | crypto con la lista, codice di oggi contro il terzo giro | identici: risposte, commit, autore, niente sporco |
| R10 / R10b | area con `nobody` | `runuser`, niente chiavi; R10b legge ancora un file 644 (C346, backlog) |

## Problemi

Nessun Bloccante, nessun Alto, nessun Medio nuovo.

### C348 — Basso, preesistente — Il battito collegato a un file che cambia a ogni giro non si scrive mai: canale vivo che sembra fermo
- **Dove.** `main` `:756-757`: `os.path.exists` e `os.path.getmtime` seguono il collegamento. `_scrivi` toglie il collegamento solo se
  il battito è «dovuto».
- **Scenario (N01, git vero, codice di oggi e terzo giro).**
  1. Un commit sostituisce `ops/heartbeat.md` con un collegamento a `../.git/FETCH_HEAD`.
  2. Ogni `fetch` aggiorna l'ora di quel file. Per l'agente il battito sembra sempre appena scritto.
  3. Il battito non si scrive più, né nel repository né su Firebase (`battito_firebase` si chiama solo da `write_heartbeat`).
  4. Dopo 3 ore il controllo orario segnala il canale fermo, ma il canale risponde.
  Nessun file della macchina viene toccato e nessun comando gira. Falso allarme e battito perso.
- **Correzione suggerita** (backlog): in `main`, `os.lstat` al posto di `getmtime`, e un collegamento al posto del battito è sempre
  «dovuto». Test: battito collegato a un file appena toccato → scritto come file normale.

### C349 — Basso, preesistente — Con tutta `ops/` collegata, root crea o riscrive `heartbeat.md` nella cartella bersaglio (resto di C344)
- **Dove.** `write_heartbeat` `:554` e `_scrivi` `:375-377`. `_scrivi` guarda solo l'ultimo pezzo del percorso. Il secondo giro
  suggeriva anche `_cartella_sicura` sulla cartella `ops/` prima di scrivere: non c'è.
- **Scenario (N02, git vero, codice di oggi e terzo giro).** Un commit toglie `ops/` e mette al suo posto un collegamento a una
  cartella della macchina. Al giro dopo l'agente, come root, crea o tronca `<cartella>/heartbeat.md` e ci scrive il battito.
- **Perché Basso.** Il nome del file è fisso e il testo non lo sceglie chi committa. Nessun comando gira, niente viene pubblicato
  (R17). Con quel commit il demo e il canale sono comunque già fuori uso: la cartella `ops/` è sparita.
- **Correzione suggerita** (backlog): in `write_heartbeat`, se `_cartella_sicura(os.path.dirname(HEARTBEAT))` è falso, nessuna
  scrittura e una riga nel giornale. Test con `ops/` collegata.

## Invarianti modificati
- **Del percorso degli ordini: nessuno.**
- **Del canale `ops/`**, così com'è ora nel working tree, non committato. Entra in funzione al primo giro dopo il commit, senza
  riavvio. Rispetto al secondo giro:
  - **Cambiato**: una lista bianca, delle crypto o di un'area, che è un collegamento, una cartella o un file in una cartella collegata
    non vale. Ogni richiesta si rifiuta con il motivo scritto.
  - **Cambiato**: il controllo «tracciata da git» si fa sul percorso così com'è. Solo il codice 1 vuol dire «non tracciata»; ogni
    altro codice salta il canale senza risposta.
  - **Nuovo**: l'agente non segue mai un collegamento quando scrive il battito o una risposta. Lo toglie e scrive un file normale.
  - **Nuovo**: i comandi di un'area girano solo se l'agente è root e l'utente dell'area esiste e non è root.
  - **Nuovo**: una riga nel giornale per ogni nome d'area scartato.
- Con la lista presente e normale il canale delle crypto risponde come oggi (R09).
- Effetto sulla macchina: se oggi `ops/allowlist` sulla macchina fosse un collegamento, dal commit ogni richiesta delle crypto verrebbe
  rifiutata, anche `riavvia-bot`. Le istruzioni (`ops/README.md:50`, `scripts/install_ops_agent.sh:14`) dicono di copiarla, quindi
  dovrebbe essere un file normale. Domanda 1.

## Decisioni per Alessio
1. **Prima di scrivere `/etc/trading-ops/allowlist.stock`** (C346, invariata dal secondo giro). L'utente delle azioni non deve
   leggere `.env`, `tuning.env`, il file di servizio di Firebase, la chiave privata del demo, `data/` e `.git/config`. Servono i
   permessi dei file (`chmod 600`): quelli della cartella `/root` non bastano. Controllo, dalla cartella del repository:
   `runuser -u <utente> -- cat .env` deve fallire.
2. **La lista delle crypto fuori dal repository?** (invariata) Spostarla in `/etc/trading-ops/allowlist` chiuderebbe anche la
   cancellazione della lista con un commit (S15b). Oggi quel commit fa solo rifiutare tutto: non è più pericoloso, solo fastidioso.
3. Restano da confermare, immutati: chiavi del conto vero non limitate all'indirizzo della macchina, permesso di prelievo non detto.

## Domande aperte
1. Sulla macchina `ops/allowlist` è un file normale, non un collegamento? Se fosse un collegamento, dopo il commit il canale delle
   crypto rifiuterebbe ogni richiesta, anche `riavvia-bot`. Si vede dalla prima risposta dopo il commit: rifiuto con «è un
   collegamento».
2. (dal primo giro, ancora senza risposta) Il servizio `trading-ops.service` sulla macchina è quello di
   `scripts/install_ops_agent.sh`, cioè root, con il file delle chiavi nell'ambiente? Con questa modifica un agente non root non esegue
   più i comandi delle aree, ma le crypto girano comunque come lui.
3. (dal primo giro) Sulla macchina `data/` è esclusa da git in locale? Se no, `riconcilia` non può pulire (C339, backlog).
4. (dal secondo giro) Che permessi hanno sulla macchina `.env`, `tuning.env`, il file di Firebase e `.git/config`? Il remoto ha il
   token nell'indirizzo? Ne dipende C346.
5. (dal secondo giro) Cosa ha spostato l'archivio `ops/results/archivio_20261018/`, e se ne è previsto un altro? Uno spostamento delle
   risposte senza le richieste fa rieseguire tutto (C347).
