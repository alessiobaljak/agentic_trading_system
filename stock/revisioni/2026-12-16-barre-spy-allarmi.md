# Revisione 2026-12-16: barre dello SPY senza «oggi» e allarme della regola VIX che non si cancella da solo

## Riepilogo e verdetto
**APPROVE.** Nessun problema Bloccante né Alto. Le due modifiche non cambiano il segnale, gli ordini né i limiti: la prima toglie dalla
richiesta delle barre il giorno di oggi (che il piano gratuito di Alpaca rifiuta con 403), la seconda smette di cancellare l'allarme
della finestra degli ordini. Se la barra di ieri dovesse mancare, `decidi()` ferma ancora la regola con un allarme e nessun ordine.
Restano cinque punti Bassi (al backlog, non fermano). Test: `cd stock/servizio && python3 -m pytest -q -p no:cacheprovider` → **25 passed**.
Il riavvio del servizio con questa modifica tocca il percorso degli ordini: serve l'ok del proprietario.

## Oggetto
* Area: azioni (`stock/servizio/`). Commit di partenza `79971f5` (HEAD, nessun branch: testa staccata); modifiche **non committate**.
  La storia di git dell'area è bloccata dalla regola dell'11 dicembre: il diff si legge solo rispetto a HEAD.
* File: `strategia_vix.py:109-117` (fine della richiesta = `fino_a`), `servizio_azioni.py:249-254` (giro senza decisione: solo la nota),
  `test_strategia_vix.py:174-183`, `test_servizio_azioni.py:99-120`.
* Compresa nel gruppo la modifica di solo resoconto già nel codice (`servizio_azioni.py:249-252`: la decisione del giorno resta in
  `strategie/vix_premio`, i giri senza decisione scrivono `strategie/vix_premio_nota`), mai rivista prima.
* Invarianti coinvolti: «niente ordini se i dati non sono di ieri» (`strategia_vix.py:124-125`), «ogni problema è un allarme, mai un
  ordine» (`servizio_azioni.py:232,255-260`), un solo ordine al giorno (`strategia_vix.py:144-146,188-190`).

## Checklist A–F (adattata al servizio delle azioni)
### A. Limiti fissi e interruttori
* Limiti della regola (`QUOTA_MASSIMA` 1,0, `MARGINE` 0,02, finestra 20-12 minuti, solo SPY, `strategia_vix.py:26-31`): invariati. OK.
* Interruttore `/var/lib/trading-stock/FERMA` (`strategia_vix.py:147-148`, `61-69`): invariato. OK.
* Accensione solo con `STRATEGIA_VIX=accesa` (`servizio_azioni.py:309`): invariata. OK.
* Limiti in configurazione o in Firebase: nessuno spostato. OK.
### B. Ordini
* Unico ordine possibile «cls» a mercato su SPY, quantità intera (`servizio_azioni.py:97-107`): invariato. OK.
* Identificativo `vix-premio-<giorno>` riusato nei tentativi (`strategia_vix.py:188`): invariato. OK.
* Quantità: `quote_da_comprare` sul prezzo più alto fra la chiusura di ieri e l'ultimo scambio (`strategia_vix.py:161-166,178-181`):
  invariata. La nuova richiesta restituisce le stesse barre di prima (il filtro `x[0] <= fino_a`, riga 117, c'era già e resta), quindi
  `spy[-1][1]` e il premio non cambiano. OK.
* Stop per posizione: non previsto dalla regola (lungo o fuori, conto demo): NON APPLICABILE, già noto dalla revisione del 13 dicembre.
### C. Stato e resilienza
* La barra di ieri:
  * la fine `fino_a` in data senza ora: osservato dalla sessione il 16/12 alle 05:19 UTC che Alpaca risponde 200 e include la barra di ieri
    (ora 05:00 UTC, mezzanotte di New York). Al giro delle 15:40 di New York la fine di ieri è sempre più vecchia di 15 minuti, quindi il
    limite «dati SIP recenti» non si applica. OK, con il Basso 1 (una sola osservazione, d'inverno).
  * lunedì dopo un venerdì e dopo una festa: `ieri` è l'ultimo giorno del calendario di borsa prima di oggi (`strategia_vix.py:149-153`),
    quindi la fine è il venerdì o il giorno prima della festa; la partenza è 40 giorni di calendario prima (circa 27 sedute, ne servono 11). OK.
  * giorni a orario ridotto: la barra giornaliera esiste con la stessa ora di mezzanotte; se oggi è a orario ridotto, `next_close` alle
    13:00 sposta la finestra e il controllo del giorno di chiusura (riga 141) resta valido. OK.
  * ora legale: d'estate la barra ha ora 04:00 UTC, sempre mezzanotte di New York; il giorno si ricava in ora di New York (riga 116). OK.
* `decidi()` ferma ancora se l'ultima barra non è di ieri (`strategia_vix.py:124-125`, test `test_decidi_rifiuta_dati_vecchi`). Se
  Alpaca un giorno escludesse la barra di ieri, la regola si ferma con un allarme e nessun ordine. OK.
* Un 403 di Alpaca:
  * barre (`servizio_azioni.py:122-123`) → `RuntimeError` → `giro_vix` lo trasforma in allarme (`servizio_azioni.py:257-260`); la
    lettura delle barre (`strategia_vix.py:155`) viene prima di ogni ordine (riga 188). OK (Basso 3: manca un test).
  * ultimo prezzo: l'errore si ignora e si usa la chiusura di ieri (righe 162-166). OK.
  * ordine rifiutato: allarme, il giorno non entra fra i fatti, il tentativo dopo usa lo stesso identificativo. OK.
* L'allarme:
  * prima: ogni giro fuori dalla finestra scriveva `allarmi/vix: None` e cancellava 5 minuti dopo l'allarme della finestra (il 15 dicembre
    il proprietario non ha visto nulla). Ora un giro senza decisione scrive solo `strategie/vix_premio_nota` (`servizio_azioni.py:254`).
  * l'allarme si azzera solo con una decisione vera (`servizio_azioni.py:251-252`) e un giro fermo il giorno dopo lo riscrive con l'ora nuova.
  * non resta in modo fuorviante: la scheda delle azioni mostra accanto al testo da quanto tempo c'è
    (`dashboard/app/components/stock/ContoDemo.tsx:61-63`, `durataFa`). OK, con i Bassi 2, 4 e 5.
* Scrittura su Firebase: le chiavi `strategie/vix_premio`, `strategie/vix_premio_nota`, `allarmi/vix` non sono antenate né discendenti di
  quelle del giro del conto (`servizio_azioni.py:180-204,302`): l'aggiornamento unico resta valido. OK.
* La modifica di solo resoconto: cambia solo le chiavi restituite; il file dei giorni fatti si scrive prima e allo stesso modo in ogni caso
  (righe 244-248). Nessun effetto sugli ordini. La scheda legge solo `strategie/vix_premio` (`ContoDemo.tsx:109`), quindi la decisione del
  giorno resta visibile; la nota dei giri dopo non è mostrata (va bene così, è solo resoconto). OK.
### D. Separazione fra demo e conto vero
* Solo `https://paper-api.alpaca.markets` (`servizio_azioni.py:60-68`): invariato. OK.
### E. Segreti
* Nessun segreto nel diff; il testo dell'allarme non include il corpo della risposta di Alpaca e passa da `oscura` (righe 258). OK.
### F. Test
* `test_chiusure_spy_non_chiede_oggi` verifica che la fine chiesta sia `fino_a`; `test_giro_vix_senza_decisione_non_cancella_l_allarme`
  verifica i tre casi (fuori finestra non tocca, fermo scrive, decisione azzera). Comando ed esito: 25 passed in 0,29 s. OK, con i Bassi 1 e 3.

## Problemi
1. **Basso** — `strategia_vix.py:114`, `test_strategia_vix.py:80-83,174-183`. Che la barra di ieri sia inclusa con la fine in data senza ora
   poggia su una sola osservazione di dicembre (ora solare); il finto `_dati` dei test ignora `fine`, quindi i test provano solo il
   parametro. Scenario: Alpaca legge la data come 00:00 UTC e la barra di ieri resta fuori → ogni giorno «l'ultima chiusura dello SPY non
   è di ieri», regola ferma (nessun ordine sbagliato, ma nessun ordine). Correzione: al primo giro della finestra dopo il riavvio
   controllare che `strategie/vix_premio.giorno_segnale` sia il giorno di borsa prima; facoltativo, una fine con ora esplicita in ora di New
   York (per esempio `fino_a` + `T23:59:59-05:00`/`-04:00`), che resta lontana più di 15 minuti dal giro delle 15:40.
2. **Basso** — `servizio_azioni.py:254,257-260`. Un errore passeggero fuori dalla finestra (per esempio `/v2/clock` che risponde 500 di
   notte) scrive un allarme che ora resta fino alla decisione dopo: fino a circa 3 giorni in un fine settimana lungo. Non è fuorviante
   (la scheda mostra da quanto c'è) ma è rumore. Correzione possibile: allarmi dei giri fuori finestra sotto una chiave a parte
   (`allarmi/vix_giro`) che i giri senza errore azzerano.
3. **Basso** — manca un test che un 403 delle barre (o un `RuntimeError` qualsiasi in `giro_strategia`) diventi `allarmi/vix` e nessun
   ordine. Il codice lo fa (`servizio_azioni.py:257-260`, ordine dopo le barre), ma il caso del 15 dicembre non è fissato da un test.
4. **Basso (già prima)** — `servizio_azioni.py:309`. Con la regola spenta (`STRATEGIA_VIX` diverso da «accesa») l'ultimo allarme della regola
   resta per sempre. Con l'età mostrata in scheda non inganna; si può azzerare `allarmi/vix` quando la regola è spenta.
5. **Basso** — se la scrittura su Firebase del giro che decide fallisce (righe 311-315) ma il file dei giorni fatti è scritto, i giri dopo
   dicono «ordine di oggi già deciso» e non toccano più l'allarme: in scheda resta l'allarme del giorno prima mentre oggi un ordine è
   partito. L'ordine si vede comunque in `demo/ordini_oggi`. Prima la nota del giro dopo azzerava l'allarme.

## Invarianti modificati
Nessuno. Cambiano solo la fine della richiesta delle barre (stesse barre restituite) e le chiavi di resoconto su Firebase.

## Decisioni per Alessio
* Ok al riavvio del servizio delle azioni con questa modifica (tocca il percorso degli ordini del demo Alpaca).

## Domande aperte
* Dopo il riavvio, il primo giro della finestra (15:40 di New York) scrive in `strategie/vix_premio` un `giorno_segnale` uguale al giorno di
  borsa prima? È la verifica che la barra di ieri arriva davvero con la fine senza ora; va ripetuta al primo giorno dopo il cambio
  dell'ora legale (8 marzo 2027).
