# Il conto paper «comprare le monete che crollano da sole», prova 348 (1° gennaio 2027)

Prima passata, ore 11:45-12:15 UTC. Sonde in `scratchpad/crolli348/` (elenco in fondo).

### Riepilogo e verdetto
**REQUEST CHANGES** (nessun Bloccante, un Alto: C543). Nessuna strada porta a un ordine, a una chiave, al demo o al conto vero, e un errore del conto nuovo non ferma gli altri. La parità con la ricerca è vera, ma
**non copre due pezzi**: gli scambi singoli e la scelta delle 50 monete. Proprio lì ci sono i difetti. Nei giorni affollati, che decidono questa strategia, in 3 candele vere su 7 il conto compra le monete sbagliate,
aspetta un quarto d'ora e in quel tempo occupa fino a 2.293 dei 2.400 punti al minuto che Binance concede a tutta la macchina.
La cura è piccola (una sessantina di righe, quasi tutte in `_scambi`), **già scritta e provata** su una copia: stesso file dei test, parità 637 su 637, scelte giuste 7 su 7, peso massimo 1.159. È in fondo al rapporto.
Con C543, C545, C546 e C547 nello stesso commit basta un controllo breve.

### Oggetto
* Branch `claude/brave-albattani-1b12fv`, copia di lavoro non committata sopra `f0b915bc`. Impronte md5: `paper_crolli.py` a5b64495 (nuovo), `main.py` ddb110fb, `borsa_finta.py` 3fd51452, `state_snapshot.py` 1ec8fd72,
  `parita_crolli.py` b780ef1c, `test_paper_crolli.py` 04efb956. Invariati: `hard_limits.py` 841f04e6, `demo_binance.py` 29e9b700, `demo_binance_2.py` c4fa354c, `conto_vero.py` 87103879, `f5.py` 4ecdf21b, `paper_rete.py` a554399f, `firebase/`.
* Durante la revisione la sessione ha modificato anche la dashboard e un programma di misura: fuori da questa revisione.
* Invarianti coinvolti: nessun limite di rischio. Toccati: «solo letture pubbliche senza chiave» (un percorso in più), «un conto paper non rallenta e non ferma gli altri», «il limite di Binance è uno solo per la macchina».

### Le sei domande
**1. Può disturbare il resto del bot?** Nei giorni normali no. Nei crolli sì (C543, C544).
| Situazione | Misura |
|---|---|
| Giro con una candela nuova | 51-64 letture, 1,1-2,8 secondi (dati veri di Binance) |
| Giro senza candela nuova | zero letture |
| Cambio di mese | cinque giri da 120 letture, 2,5-2,8 secondi l'uno, 120 punti di peso l'uno |
| Candela affollata vera (22 agosto 2026, 35 ordini), risposte da 0,1 secondi | 24 giri, **2.293 punti nel minuto peggiore**, 22.644 in tutto, per 15 minuti |
| La stessa con risposte da 4 secondi | un giro dura **290 secondi** (con la cura 30) |
| Binance risponde 429 o 418 | le letture si fermano subito; la pausa (almeno 120 o 600 secondi) vale per **tutti** i conti paper sui prezzi veri, perché l'oggetto è lo stesso; i due demo hanno un altro indirizzo e non si fermano |
| `paper_crolli.py` rotto o mancante | `bot.main` si carica lo stesso; creazione e giro stanno in due `try` (`main.py:550-555`, `:2883-2887`) |

**2. Chiavi, ordini, scritture fuori posto.** Nessuna. Letture solo con `GET` verso l'elenco chiuso `PERCORSI_PUBBLICI`; `aggTrades` è un dato pubblico e risponde senza chiave (provato). Scrive solo in `data/paper_mercato/crolli.json` (escluso da git) e sotto `/paper_mercato/crolli`.

**3. Interruzioni.** Processo fermato a ognuna delle 194 chiamate esterne (letture, scritture, salvataggi), in uno scenario con 16 ordini insieme: conto e casi finali sono identici, tranne quando muore prima ancora di nascere (il conto parte un giro dopo). Restano i buchi C545, C547, C549-C551.
| Caso | Esito |
|---|---|
| File illeggibile | errore ogni minuto, mai un conto nuovo: bene |
| Firebase giù | i casi restano nel file e si scrivono dopo: bene |
| Un giorno di fermo | recuperato intero, due operazioni uguali: bene |
| Oltre due giorni di fermo | Binance non dà più gli scambi singoli («Search window is restricted to recent 2 days only»): ogni candela con un'entrata aspetta 15 minuti e poi usa l'ordine severo (C549) |
| Una moneta che non risponde mai | tutto il conto fermo, senza limite di tempo (C550) |
| Moneta tolta dal listino | Binance continua a dare candele piatte senza scambi (provato su OMG, WAVES, MKR): si esce a 24 ore al prezzo congelato. Il ramo «sparita» in pratica non serve |
| Cambio di mese | bene; se manca l'ultima candela di Bitcoin del mese il conto resta fermo per sempre (C550) |
| Orologio avanti e poi a posto | nessuna candela persa; la valutazione si ferma finché l'ora non raggiunge quella sbagliata (C551) |

**4. Parità.** Rifatta: 637 su 637, 2.069,35 USDT, 15 secondi. È vera ma non passa da `_scegli` con i 5 secondi, da `_scambi`, da `_universo` né dalla lettura vera delle candele.
In più ho fatto girare **il conto intero, da zero, contro i dati veri di Binance degli ultimi due giorni**: AGT 0,0392066, BULLA 0,00395104 e BTW 0,293744 comprate agli stessi livelli della ricerca, uscite uguali, funding letto, cinque casi su cinque con gli scambi singoli.

**5. Nomi e valori su Firebase.** Bene: nomi dei casi senza segni vietati, cause dei «non fatti» fisse (non vengono dai testi di Binance), nessun numero non finito. Un caso pesa circa 350 byte, uno al giorno: circa 130 KB l'anno.

**6. Crescita.** `_funding` guarda al massimo le aperte più 60 chiuse nelle ultime tre ore: non cresce nei mesi. Il file con 400 chiuse pesa 589 KB e si rilegge e riscrive a ogni giro in 16 millesimi di secondo: accettabile (C553).

### Checklist A–F
| Punto | Esito | Evidenza |
|---|---|---|
| A. Limiti fissi e interruttori | OK | `hard_limits.py` 841f04e6 invariato; nessun parametro dalla dashboard; interruttore `ops/paper_crolli_acceso` |
| A. Pulsante che chiude tutto | NON APPLICABILE | nessuna posizione in borsa; quello dei demo è invariato ma può aspettare il giro lento (C544) |
| B. Passi, minimi | OK | letti dal simbolo (`:164`, `:282-292`) |
| B. Identificativi, sola riduzione, leva, margine | NON APPLICABILE | nessun ordine |
| B. Prezzi al passo | NON APPLICABILE ora | il livello non è arrotondato, come nella prova: da fare prima del demo |
| B. Stop | NON APPLICABILE | nessuno stop per regola scritta; liquidazione solo a fine candela (`:213`), dichiarata |
| C. Ricostruzione dello stato | OK | tutto nel file, a posteriori |
| C. Candele chiuse | **PROBLEMA** | C545 (`:112`) |
| C. Errori di Binance | **PROBLEMA** | C543, C544 |
| C. Firebase che non risponde | OK | `:77-86`, `:115-118` |
| D. Separazione fra paper, demo e vero | OK | nessun cliente con firma; `_url` con elenco chiuso |
| E. Segreti | OK | nessuno; gli errori passano da `senza_firma` |
| F. Test | **PROBLEMA** | ci sono e passano, ma nessuno copre più di 1.000 scambi, l'universo della ricerca o la candela appena finita |

Test eseguiti: `tests/` 3845 passati in 211 secondi (11:51 UTC, prima delle modifiche alla dashboard); `tests/test_paper_crolli.py` 17 passati; `research/src/tests` 3146 passati e 9 saltati in 366 secondi; `tests/` rifatti alle 12:10 UTC, con le modifiche della sessione alla dashboard: 3845 passati in 219 secondi.

### Problemi
**C543 — Alto. Nei crolli veri il conto non applica la regola dei 5 secondi: compra altre monete, aspetta 15 minuti e quasi esaurisce il limite di Binance** (`paper_crolli.py:232`, `:258-279`, `:238-241`).
`_scambi` legge al massimo 6 pagine da 1.000 scambi **dall'inizio del minuto**. Se il prezzo passa sotto il livello dopo il seimillesimo scambio, rende «non letto» e al giro dopo ricomincia da capo, sempre dalle stesse monete (l'elenco è per
volume: prima le più scambiate, cioè quelle con più scambi). Dopo 15 minuti si usa l'ordine severo della ricerca. Provato con il numero vero di scambi dell'archivio di Binance nelle 7 candele con almeno 10 ordini e posti liberi del 2025-2026:
| Candela | Ordini, posti | Monete con il passaggio oltre i 6.000 scambi | Codice: entrate giuste | Minuto più pesante | Con la cura |
|---|---|---|---|---|---|
| 10 ott 2025 21:10 | 22, 3 | XRP, SUI, 1000PEPE | **0 su 3**, dopo 15 minuti | 2.207 | 3 su 3 in 2 minuti, 1.057 |
| 19 gen 2026 00:00 | 21, 10 | ZEC, ASTER | **6 su 12**, dopo 15 minuti | 1.905 | 12 su 12 in 2 minuti, 1.055 |
| 22 ago 2026 05:10 | 35, 8 | ZEC, HYPE, XRP, DOGE, 1000PEPE, ENA, TRUMP | **2 su 9**, dopo 15 minuti | 2.293 | 9 su 9 in 4 minuti, 1.159 |
| le altre quattro | 10-30, 2-10 | nessuna | tutte giuste | 792-1.707 | tutte giuste, 412-978 |

Scenario: un crollo come il 10 ottobre 2025. Il punto 1 delle regole («gli altri ordini si tolgono 5 secondi dopo la decima») non si applica proprio dove serve, e le posizioni in più, che sono **il rischio della strategia**, non compaiono: il conto
sembra più sicuro del vero. Intanto restano circa 100 punti al minuto per i dati di G1, di F5 e degli altri conti: un rifiuto di Binance ferma tutti i conti paper sui prezzi veri per almeno due minuti, nel mezzo del crollo.
Correzione (provata): ricordare la pagina a cui si è arrivati; un tetto **a giro** di 30 letture e 25 secondi; smettere quando sotto il livello è passato dieci volte l'ordine; il quarto d'ora si conta da quando non arriva più niente. Test da aggiungere: una moneta con 8.000 scambi prima del passaggio.

**C544 — Medio (stessa cura di C543). Con Binance lento un giro può durare quasi cinque minuti.** Le letture degli scambi sono una dopo l'altra, fino a 70 a giro e fino a 8 secondi l'una, senza tetto (`:232-235`): 290 secondi con risposte da 4 secondi. In quel tempo i due demo non guardano il loro stop né il pulsante che chiude tutto. È lo stesso difetto di C516. Con la cura: 30-36 secondi.

**C545 — Medio, da fare nello stesso commit. La candela appena finita non è ancora definitiva** (`:112`, tre secondi). Misurato su Binance alle 12:00 UTC di oggi, in un mattino calmo: lette fra 3 e 4,7 secondi dopo la fine, **11 candele su 51 sono cambiate dopo** (MAGMA: chiusura 2,93704, poi 2,94024); riletti a 20 secondi, nessuna differenza. Alle 12:10: 5 su 51, di nuovo nessuna a 20 secondi. (Letto da `www.binance.com`: da qui `fapi.binance.com` non l'ho provato; sono gli stessi dati, il ritardo potrebbe essere un po' diverso.)
Il conto guarda ogni candela una volta sola, quindi minimo, chiusura e prezzo del Bitcoin di copertura restano quelli provvisori: la parità con la ricerca si rompe, e in un crollo si possono perdere i passaggi degli ultimi secondi. Cura: 30 secondi invece di 3 (non costa niente, il conto è a posteriori). Nei test l'ora finta passa da 10 a 40 secondi.

**C546 — Medio, da fare nello stesso commit. Le 50 monete non sono quelle della prova** (`:38`). La ricerca toglie anche PAXG e XAUT (oro, `research/programma6/esclusi.py`), il conto no: PAXG è al 45° posto di gennaio 2027 e toglie il posto alla cinquantesima moneta. Confronto sui dati veri: dicembre 49 in comune su 50, ottobre 47, agosto 48; PAXG in più in tutti e tre. Cura: due nomi in `FUORI` e un test che confronti `FUORI` con `ESCLUSI`.
Restano due differenze piccole: le monete con il nome in caratteri cinesi e T mancano nell'archivio della ricerca e qui ci sono. Basta scriverlo nelle regole.

**C547 — Medio, da fare nello stesso commit (una riga). Il conto si salva solo dopo la valutazione** (`:113-123`). Se il prezzo mark non si legge, o il funding manca a tre monete (e allora la pausa fa fallire il mark), tutto il lavoro del giro si butta e al giro dopo gli scambi si rileggono da capo: 80 letture in 10 giri. I casi però sono già su Firebase: se poi la scelta cambia ne restano di orfani (provato: **6 casi su 16 che il conto non ha**, aperti per sempre in dashboard). Cura: `self.salva(st)` subito dopo `_candele`.

**C548 — Basso. Il punto 3 delle regole chiede anche «in quanti secondi»**: si scrive quanto è passato sotto il livello, non in quanto tempo. È la misura che dice se l'ordine si sarebbe riempito davvero. Cura: il secondo in cui la somma supera il nostro ordine.
**C549 — Basso. Il quarto d'ora di attesa corre anche a bot fermo o con Binance in pausa** (`:238`): un riavvio dopo 20 minuti usa subito l'ordine severo anche se gli scambi ci sono. Con la cura resta solo il fermo di oltre due giorni.
**C550 — Basso. Attese senza fine**: una moneta muta ferma tutto il conto (provato: 24 ore), e così la mancanza dell'ultima candela di Bitcoin del mese o di un blocco da recuperare (`:150`, `:162`). In dashboard si vede «indietro di … minuti». Cura: dopo sei ore avanti senza quella moneta; per Bitcoin basta che ci sia una candela più recente.
**C551 — Basso. Dopo la liquidazione** i casi aperti restano «aperti» su Firebase (40 su 40) e il funding arrivato tardi cambia il conto già chiuso (da 0 a 2,03 USDT). Stessa famiglia: con l'orologio avanti di un giorno la valutazione tace per un giorno.
**C552 — Basso. Il file del conto cancellato fa nascere un conto nuovo senza avviso** (`:107-111`); gli altri conti finti lo trattano come errore (C471).
**C553 — Basso. `ore` non serve più tre ore dopo l'uscita** e occupa un terzo del file (178 KB su 589).

### Cosa regge
La contabilità (quantità, minimi, spese, funding, base della mezzanotte, riposo, uscite) è quella della ricerca, candela per candela. Il disegno a posteriori è giusto: non c'è modo di comprare due volte o di perdere una candela con un riavvio. L'isolamento dal bot è completo per gli errori. I due `try` ci sono. Il recupero dopo un fermo è a pezzi e funziona.

### Invarianti modificati
Nessun limite di rischio. `PERCORSI_PUBBLICI` ha una lettura pubblica in più (`borsa_finta.py:52`). Entra un nuovo consumatore del limite di Binance, da tenere sotto metà (1.200 punti al minuto): con la cura ci sta.

### Decisioni per Alessio
1. L'ok al riavvio, dopo la correzione: il riavvio ferma per qualche secondo anche i due demo. In `bot/` dopo il riavvio del 31 dicembre (`aee73a66`) non c'è altro codice da caricare.
2. Prima di un demo o dei soldi veri (già nelle regole della prova): quota per posizione, e chi toglie gli altri ordini in pochi secondi. Il giro del bot (30 secondi più il lavoro) non può farlo: servono gli avvisi in tempo reale della borsa.

### Domande aperte
1. Le monete con il nome in caratteri cinesi e T, che nell'archivio della ricerca non ci sono, restano nel conto? (Proposta: sì, scritto nelle regole.)

### La cura provata (differenza rispetto al file rivisto)
Con questa copia: 17 test su 17 (ora finta a 40 secondi), parità 637 su 637 e 2.069,35 USDT, nessun caso orfano, interruzioni come prima, conto vero di due giorni identico con 12 letture di scambi invece di 21. Non corregge C548, C550-C553.
(Differenza tolta: la cura è entrata uguale nel file della seconda passata.)

### Sonde
`entrate.py` (le candele con entrate dall'archivio della parità), `folla.py` e `folla_esito.py` (scambi veri nel minuto), `peso.py` (peso, secondi e scelte, codice e cura), `vivo.py` (il conto da zero sui dati veri), `finale.py` (candele definitive), `universo.py`, `interruzioni.py`, `orfani.py`, `casi_storti.py`, `liquidato.py`, `tolte.py`, `cura.py`.

## Seconda passata (1° gennaio 2027, 12:15-12:30 UTC)

### Riepilogo e verdetto
**APPROVE** per il commit e il riavvio. C543-C549 e C551-C553 chiusi. La correzione di C550 apre un buco nuovo, **C554 Medio**: con Binance giù o il bot fermo per più di sei ore il conto può saltare quelle ore, o restare con zero monete per un mese.
Non tocca ordini, demo né altri conti, quindi non ferma il commit; la cura è scritta e provata e conviene prenderla subito.
* **Versione consigliata: `paper_crolli.py` d4220cc2 con `test_paper_crolli.py` 024ac0bb** (in `/tmp/claude-0/-home-user-agentic-trading-system/9da12ffe-13c5-5904-8f7e-5ce576103042/scratchpad/crolli348/cura2/`).
* Approvato anche `paper_crolli.py` ffb5a9c0 com'è, con C554 aperto nel backlog.

### Oggetto
Non committato sopra `f0b915bc`: `paper_crolli.py` ffb5a9c0 (da a5b64495), `test_paper_crolli.py` d038438c, `parita_crolli.py` 75690bcc. Invariati `main.py` ddb110fb, `borsa_finta.py` 3fd51452, `state_snapshot.py` 1ec8fd72, `paper_rete.py` a554399f, `f5.py` 4ecdf21b, i due demo, `conto_vero.py` e `hard_limits.py`. La dashboard non è parte di questa revisione.

### Problemi della prima passata
| Problema | Esito |
|---|---|
| C543, C544 | chiusi: sulle 7 candele vere le scelte sono giuste 7 su 7, peso massimo 1.006 punti al minuto (erano 2.293), giro più lungo 32 secondi con risposte da 4 secondi (erano 290). Con Binance così lento la candela del 22 agosto 2026 chiede più di un'ora: aspetta, non sbaglia |
| C545 | chiuso: 30 secondi |
| C546 | chiuso: PAXG e XAUT fuori, test contro `ESCLUSI`; i nomi cinesi e T scritti nelle regole (punto 6) |
| C547 | chiuso: conto salvato dopo le candele, nessun caso orfano |
| C548 | chiuso: `pieno_in`; letto sui dati veri (BULLA 0,001 secondi) |
| C549 | chiuso: resta solo il fermo oltre due giorni, limite di Binance |
| C550 | chiuso per la moneta muta, ma apre C554 |
| C551 | chiuso: 40 casi su 40 «liquidata», conto fermo a zero |
| C552 | chiuso: `crolli.nato` |
| C553 | chiuso: `ore` tolto dopo tre ore |

### Problema nuovo
**C554 — Medio. Le sei ore contano il tempo, non i tentativi** (ffb5a9c0 `:151-156`, `:178-184`). L'orologio parte alla prima lettura mancata e corre anche con Binance giù o il bot fermo. Al ritorno basta che una lettura sola manchi per un attimo:
| Caso provato (`sei_ore.py`) | ffb5a9c0 | Con la cura |
|---|---|---|
| Binance giù 8 ore, al ritorno due monete mancano a una lettura | **l'operazione di quelle ore è persa** | c'è |
| Una moneta manca a un giro, bot fermo 8 ore, rimanca a un giro | **persa** | c'è |
| Binance non dà le candele per 6 ore e mezza dal primo giro del mese | **zero monete per tutto il mese**, e in dashboard «acceso» | 50 monete |
| Bot fermo sette ore mentre legge i volumi, prima lettura al ritorno a vuoto | **zero monete per tutto il mese** | 50 monete |
| Una moneta muta davvero per 15 ore | si va avanti ogni sei ore | uguale |

Cura: le sei ore valgono solo se tacciono al massimo tre monete, Binance risponde alle altre e il bot sta guardando (mai più di mezz'ora fra un tentativo e l'altro); altrimenti ripartono.

### Prove di questa passata
* ffb5a9c0: 23 test su 23; suite `tests/` 3851 passati in 248 secondi; parità 637 su 637, 2.069,35 USDT; sette candele vere; 219 interruzioni, conto e casi uguali (salvo la morte prima di nascere).
* d4220cc2: 26 test su 26 (i 3 nuovi falliscono su ffb5a9c0, come devono); parità uguale; sette candele vere e interruzioni uguali; conto da zero sui dati veri di Binance di due giorni, stessi livelli della ricerca; suite `tests/` su una copia del repository: 3850 passati, 2 saltati e 2 falliti solo perché la copia non ha la cartella di git (`test_il_commit_in_esecuzione_e_head_con_data_e_titolo`, `test_54_nessun_codice_del_repository_scrive_i_comandi_del_conto_vero`; nel repository passano).

### Checklist A–F
Come nella prima passata; C (candele chiuse, errori di Binance) e F (test) ora **OK**, con C554.

### Invarianti modificati
Nessuno oltre a quelli della prima passata. Peso massimo misurato del conto: 1.006 punti al minuto su 2.400.

### Decisioni per Alessio
Nessuna nuova. L'ok al riavvio è riferito dalla sessione principale («Riavvia il bot quando il revisore approva», 12:00 UTC).

### Domande aperte
Nessuna.

### La cura di C554 (differenza rispetto a ffb5a9c0)
```diff
--- paper_crolli.py (ffb5a9c0)
+++ paper_crolli.py con la cura di C554 (d4220cc2)
@@ -42,7 +42,7 @@
 PAGINE_A_GIRO, SECONDI_A_GIRO = 30, 25.0    # letture degli scambi singoli a giro (ogni pagina pesa 20 sul limite di Binance) e quanto possono durare: il resto al giro dopo, da dove si era
 VOLTE_L_ORDINE = 10                        # si smette di contare quando sotto il livello è passato dieci volte il nostro ordine
 SENZA_SCAMBI_S = 900                       # se gli scambi singoli non arrivano per un quarto d'ora si entra nell'ordine della ricerca, e si scrive
-SENZA_DATI_S = 6 * 3600                    # una moneta che non risponde non ferma il conto per sempre
+SENZA_DATI_S, POCHE, BUCO_S = 6 * 3600, 3, 1800        # fino a tre monete mute per sei ore di fila non fermano il conto; se tacciono in tante, o il bot non guardava da mezz'ora, le sei ore ripartono (C554)
 FUNDING_ANCORA_S = 3 * 3600                # per quanto si rilegge il funding dopo l'uscita
 CHIUSE_TENUTE = 400
 OGNI_VALUTAZIONE_S = 900
@@ -148,10 +148,9 @@
             for s, k in arrivate.items():
                 q = [float(x[7]) for x in k]
                 v[s] = sum(q) / 30 if len(q) == 30 and min(q) > 0 else 0.0
-            if any(s not in v for s in tutte):             # il resto al giro dopo: le candele aspettano, ma non per sempre (C550)
-                if arrivate or "senza_volumi" not in st:
-                    st["senza_volumi"] = now
-                if now - st["senza_volumi"] < SENZA_DATI_S:
+            mute = sum(s not in v for s in tutte)
+            if mute:                                       # il resto al giro dopo: le candele aspettano, ma non per sempre (C550)
+                if not self._da_troppo(st, "senza_volumi", now, mute <= POCHE):
                     return None
                 v.update({s: 0.0 for s in tutte if s not in v})
         st.pop("senza_volumi", None)
@@ -160,6 +159,13 @@
         print(f"[{self.NOME}] le {len(st['universo'][mese])} monete di {mese}: {', '.join(s[:-4] for s in st['universo'][mese][:12])}…")
         return st["universo"][mese]
 
+    @staticmethod
+    def _da_troppo(st: dict, nome: str, now: float, poche: bool) -> bool:
+        """Vero se poche monete tacciono da sei ore di fila mentre Binance risponde alle altre e il bot guarda. Se tace Binance, o il bot era fermo, si aspetta: al ritorno i dati ci sono tutti."""
+        da, visto = st.get(nome) or (now, now)
+        st[nome] = [da if poche and 0 <= now - visto <= BUCO_S else now, now]
+        return now - st[nome][0] >= SENZA_DATI_S
+
     # ---- le candele ----
     def _leggi(self, monete: set, da: int, a: int) -> dict:
         """{moneta: {candela: (apertura, massimo, minimo, chiusura)}} delle monete che hanno risposto."""
@@ -176,8 +182,7 @@
         tutte = {BTC, *monete, *(p["s"] for p in st["aperte"])}
         x = self._leggi(tutte, st["ultima"] + 1 - ORA - 1, fine)
         if len(x) < len(tutte) or fine not in x[BTC]:      # il conto è a posteriori: aspettare non costa, ma non per sempre (C550)
-            st.setdefault("senza_dati", now)
-            if BTC not in x or now - st["senza_dati"] < SENZA_DATI_S:
+            if not self._da_troppo(st, "senza_dati", now, BTC in x and len(tutte) - len(x) <= POCHE):
                 return
             self._conta(st, "candele mancanti")
             print(f"[{self.NOME}] avanti senza {', '.join(sorted(tutte - set(x))) or 'l ultima candela di Bitcoin'}")
```
