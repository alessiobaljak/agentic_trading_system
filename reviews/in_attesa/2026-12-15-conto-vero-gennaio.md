# Conto vero per gennaio: le tre decisioni del proprietario del 13 dicembre nel codice (15 dicembre 2026)

Per live-path-reviewer. Modifica **non committata** (la committa la sessione principale dopo la revisione). Branch
`claude/brave-albattani-1b12fv`, HEAD `38f998c` (i commit dopo `cd979d9` non toccano `bot/`, `tests/`, `firebase/`, `dashboard/`).

Le decisioni: `docs/da_fare_proprietario.md`, punti 6 (prelievo), 8 (la settimana non si salta mai), 9 (la memoria non si perde).

## File toccati (md5 dei primi 8 caratteri)

| File | Prima (HEAD) | Dopo |
|---|---|---|
| `bot/portafoglio/conto_vero.py` | come in HEAD | 38556db9 |
| `tests/test_conto_vero.py` | come in HEAD | 2172fc80 |
| `tests/test_conto_vero_f5.py` | come in HEAD | 4afd2105 |
| `tests/test_conto_vero_g1.py` | come in HEAD | ac835069 |

**Invariati**: `bot/portafoglio/demo_binance.py` (90723b3a, il demo si comporta come prima), `bot/risk/`, `bot/main.py`,
`bot/config.py`, `firebase/`, `dashboard/`, `scripts/`. `DRY_RUN` non toccato. Nessun limite fisso cambiato.

## Esito dei test

- `python -m pytest tests/ -q`: **3248 passed** in 186 s, nessun fallimento, dopo la correzione del versamento (sotto); al primo giro
  3247. Chiusi i processi orfani di `scripts.timeframe_probe`.
- `python -m pytest research/src/tests -q`: **3142 passed, 9 skipped** in 439 s (al primo giro; la correzione del versamento non tocca
  la ricerca e non l'ho rilanciata).
- I quattro file del conto vero e del demo: **279 passed** (prima 265; 17 test di prima riscritti perché descrivevano le regole vecchie, sotto).
- Mutazioni a mano su `conto_vero.py` (script nello scratchpad, file rimesso uguale, md5 7a9bb16b prima e dopo; prima della correzione
  del versamento, che i due test riscritti prendono con il codice in proporzione): **12 su 12 prese**
  (copia non scritta; fermo di Firebase ignorato; niente attesa dopo la copia; C354 tolto; capitale senza i redditi; settimana
  saltata; prelievo in proporzione; senza copia si ferma; memoria ignorata; segno del file perso; fase del prelievo non tolta;
  prelievo non subito da fermo). Le ultime due erano vive al primo giro: aggiunti due test.

## 1. La settimana non si salta mai (punto 8)

**Prima**: alla fine di un blocco (`_ordini_nuovi_ammessi`, ramo `"blocco" in st`) `ultimo_giorno` saliva alla decisione nel file: la
decisione bloccata non si eseguiva più (per F5 una settimana intera ferma, test P5 di prima). Lo stesso nel ramo «tolto il motivo duro,
resta quello della fase» (`elif st.pop("blocco_duro")`).

**Dopo** (`ContoVeroG1._ordini_nuovi_ammessi`):
- con `acceso_dal` già nello stato (la fine di un blocco dopo l'accensione: versione non approvata, Firebase o Binance muti, dati
  mancanti, spento e riacceso) `ultimo_giorno` non si tocca: se la decisione nel file è più nuova di quella eseguita, il giro stesso la
  esegue (`_ordini_del_giro` del demo, invariato), in qualunque giorno, una volta sola; il log dice quale;
- tolto il motivo duro con un motivo «della fase» rimasto, `blocco_duro` si toglie senza alzare `ultimo_giorno`: la fase nuova parte
  al giro dopo, sulla decisione non ancora eseguita;
- **la prima accensione resta com'era** (7 novembre: si compra alla prima decisione dopo l'accensione, mai a metà settimana);
- il «riparti» del proprietario dopo un fermo resta com'era (aspetta la decisione dopo, decisione 3 dell'8 novembre): un fermo non è un blocco.

**Lo stop non è un blocco, ma C354 sì** (`_da_fermo`, `_dopo_la_ripartenza_da_sola`): la ripartenza da sola metteva `ultimo_giorno` =
la decisione nel file al momento della ripartenza; una ripartenza in ritardo il lunedì (Firebase che non scrive a mezzanotte) saltava la
settimana. Ora `ultimo_giorno` = il più alto fra la decisione eseguita **prima** dello stop (letta prima del giro del demo) e il giorno
dello stop: compra la prima decisione con data dopo il giorno dello stop, anche se la ripartenza arriva tardi. Con uno stop di
mercoledì e la ripartenza giovedì non cambia niente (compra il lunedì dopo).

## 2. Il prelievo (punto 6)

**Prima**: il saldo vero sotto il valore del bot in 3 letture (`motivo_niente_ordini`) fermava gli ordini nuovi e chiedeva una fase nuova:
alla decisione dopo si chiudeva tutto e si riapriva dal saldo, con massimo e capitale di partenza portati avanti **in proporzione**
(`_porta_avanti_lo_stop`). Fino al lunedì lo stop guardava il valore del bot senza il prelievo (C283).

**Dopo**:
- `protezioni` (conto vero) chiama a ogni giro, dopo le protezioni del demo, `_prelievo_subito`: anche da fermo e da spento con le
  protezioni, con la lettura del conto più recente. Il controllo del saldo sotto (`_saldo_sotto`, 3 letture, tolleranza) è uscito da
  `motivo_niente_ordini`.
- Se le righe dei movimenti lo spiegano (`_prelevato`, invariato: movimenti non contati meno quelli già aggiunti, al massimo la
  differenza; zero con i redditi in errore), `_applica_prelievo` **subito, senza chiudere niente**:
  - capitale della fase = valore del bot (capitale + redditi) meno il prelevato, cioè il saldo nuovo. I redditi della fase entrano nel
    capitale (`redditi.somma` a zero, traccia in `conto_ridotto.redditi_nel_capitale`): così un prelievo degli utili non porta il
    capitale sotto zero (con 1.000 di capitale e 300 di utile, prelevare 1.100 lascia 200, non −100);
  - `massimo` e `capitale_iniziale` **meno il prelevato** (non sotto zero), stessa serie del massimo, `/conto_vero/massimo` riscritto
    subito (`_fissa_massimo` non scrive un valore più basso);
  - `movimenti_aggiunti` −= prelevato (come il versamento, in negativo), `prelievi` nella fase, `saldo_usdt_letto` e
    `valore_vero_all_avvio` meno il prelevato; tolti `prelievo` e `saldo_sotto`; `_fase_dal_saldo` toglie subito una fase nuova chiesta prima.
  - Le quantità restano fino alla decisione dopo (punto 7); lo stop guarda subito il valore nuovo.
  - **Sotto il minimo** (capitale nuovo < 500): resta il segno `prelievo` con `sotto_il_minimo`; `motivo_niente_ordini` lo tratta come
    motivo della fase (non il motivo duro «resta vuoto», che con le posizioni aperte le avrebbe tenute ferme per sempre); alla
    decisione dopo la fase nuova chiude tutto e il conto resta vuoto finché non si versa (la regola del minimo).
- Se i movimenti non lo spiegano (nessuna riga, o redditi in errore): **la regola di prima** (segno `prelievo`, niente ordini nuovi,
  fase nuova alla decisione). Quando i movimenti arrivano, il prelievo vale e il segno si toglie. Il saldo tornato al valore del bot
  toglie il segno e, adesso, anche la fase nuova nello stesso giro (`_fase_dal_saldo`; prima restava per un giro).
- `_porta_avanti_lo_stop` (la fase nuova di quel caso): meno il prelevato rimasto (di solito zero), non più in proporzione.
- **Il versamento** (`_aggiungi_versamento`, correzione chiesta dalla sessione principale il 15 dicembre: decide il punto 4 del
  proprietario, «il riferimento dello stop sale della stessa cifra»): sempre alla decisione del lunedì dopo, senza chiudere niente, ma
  il massimo dello stop e il capitale di partenza salgono **del versato**, non più in proporzione (C300). Simmetrico al prelievo:
  versare e poi riprendere la stessa somma riporta massimo e capitale di partenza dov'erano (test nuovo). Lo stop resta −35% dal
  massimo più il versato.

## 3. La memoria non si perde (punto 9)

- `ContoVeroG1.salva` (nuovo, sopra quello del demo): dopo l'accensione (`acceso_dal` o `fermo` nello stato) lo stato resta in memoria
  (`_in_memoria`) e va in `/conto_vero/stato_copia` = `{ora, stato}` con lo stato come **testo JSON** (Firebase non accetta chiavi come
  quelle di `redditi.visti` con il punto e perde liste e oggetti vuoti), solo quando cambia e finché la scrittura non arriva. **Prima
  dell'accensione niente copia**: uno stato perso e non ancora ripreso (quasi vuoto) non cancella la copia buona.
- `_stato_perso` (riscritto). «Perso» vuol dire ora: file mancante o illeggibile (`carica` dà `{}`), o il segno `stato_da_riprendere`
  nel file. Uno stato che c'è, anche senza `acceso_dal` né `fermo`, non è più perso (prima con la traccia su Firebase diventava un
  fermo nuovo: per esempio fra il «riparti» di uno stato perso e l'accensione). In ordine:
  1. l'ultimo stato salvato da **questo processo** (il file cancellato a bot acceso, anche con Firebase muto);
  2. la **copia su Firebase**, solo con risposte vere (`_letto_davvero`) di copia e `/conto_vero/fermo`. Se su Firebase c'è un fermo
     che non è quello della copia (un fermo arrivato dopo l'ultima copia), il conto resta fermo con il fermo dello stato perso
     (problema 57) sopra lo stato della copia (capitale, massimo, pavimento restano; `ordini` tolti). Se il saldo letto adesso è
     **sotto** il valore del bot della copia oltre la tolleranza (una copia vecchia), niente ordini nuovi per
     `ATTESA_DOPO_LA_COPIA_S` = 300 s (`ripreso_dalla_copia.attesa_fino`, motivo duro in `motivo_niente_ordini`): intanto si rileggono
     redditi e movimenti, e un ribilancio non parte su un capitale vecchio. Poi, finito il blocco, vale la regola 1;
  3. **senza copia**: con un fermo su Firebase, il fermo dello stato perso come prima; senza fermo, `_stato_ricostruito`: **niente si
     chiude**, una fase dal saldo USDT letto adesso (al massimo il tetto e il file del capitale), con quello come massimo e capitale di
     partenza (lo stop resta attivo), `acceso_dal` da Firebase, `ultimo_giorno` = la decisione nel file (la dopo procede normalmente),
     redditi da adesso. Saldo non letto: errore, si riprova al giro dopo;
  4. il file illeggibile ma per Firebase **mai acceso** (nessuna traccia né copia): la prima accensione di sempre (problema 59, il
     conto da trovare vuoto). Prima diventava un fermo che chiudeva tutto, anche le posizioni del proprietario.
  - Firebase muto mentre si cerca la copia: segno `stato_da_riprendere` con il motivo nel file (vale anche dopo un riavvio), niente
    ordini nuovi, si riprova a ogni giro. Con la traccia dell'accensione non ancora letta vale il blocco del problema 66 di prima.
- L'allarme `stato_perso` dice da dove è ripreso; si toglie alla prima decisione eseguita (`ribilancia`, con i segni
  `ripreso_dalla_copia` e `stato_ricostruito`), o al «riparti» nel caso del fermo (come prima).
- `_ambiente` (`/conto_vero/avvio`): tre righe nuove con le tre regole. Costanti nuove `RAMO_COPIA`, `ATTESA_DOPO_LA_COPIA_S`, nel test
  di guardia con `RIPARTENZA_DA_SOLA` (C355 c).

## Test riscritti (descrivevano le regole di prima) e nuovi

- `test_conto_vero.py`: `test_dopo_un_blocco_si_riparte_alla_decisione_di_g1_dopo` → `..._la_decisione_non_eseguita_si_esegue_appena_finisce`;
  `test_un_prelievo_non_fa_scattare_lo_stop_ma_ferma_gli_ordini_nuovi` → `..._e_vale_subito_senza_chiudere`;
  `test_stato_perso_dopo_un_fermo_si_riparte_solo_con_un_riparti_nuovo` → `..._si_riprende_e_resta_fermo_fino_al_riparti` (lo stesso
  fermo ripreso: vale la conferma di quel fermo); `test_66_...` (ripreso dalla copia: il fermo del pulsante); `test_firebase_muto_...`
  (la decisione bloccata si esegue quando Firebase torna). Nuovi: `test_stato_illeggibile_e_firebase_senza_tracce_vale_la_prima_accensione`,
  sette `test_9_*` (copia scritta e quando; ripresa dalla copia; dalla memoria; senza copia niente chiusure e stop col saldo; copia più
  vecchia del fermo; Firebase muto; copia vecchia con l'attesa).
- `test_conto_vero_f5.py`: P5 → `test_p5_blocco_sopra_il_lunedi_la_decisione_si_esegue_appena_finisce` (lunedì e giovedì); i due
  prelievi e quello con i redditi in errore con la regola nuova; `test_versamento_piccolo_il_massimo_cresce_in_proporzione` →
  `..._sale_della_stessa_cifra` (1.310, non 1.314,44) e C305 → `test_versamento_con_utili_non_realizzati_sale_del_versato`; nuovo
  `test_versamento_e_poi_prelievo_della_stessa_somma_riporta_lo_stop_dov_era`. Nuovi: C354 (S2 del 12 dicembre), prelievo degli utili, stop sul valore
  nuovo dopo il prelievo (C283), prelievo durante il fermo.
- `test_conto_vero_g1.py`: il prelievo dopo l'accensione (riduce, non chiude); C299 con il prelievo già valso; le tre prove del 28
  novembre (M1, M3, M4, B) ora con un saldo sotto **senza** movimenti (il caso che tiene la regola di prima), e M1/M4 con la regola 1.

## Dubbi aperti (per intero)

1. ~~Versamento: proporzione o stessa cifra?~~ **Chiuso** (15 dicembre, la sessione principale: decide il punto 4, la stessa
   cifra): corretto nel codice, sopra. Nota per il revisore: con lo stop sotto il massimo la stessa cifra lascia lo stop più
   lontano in percentuale della proporzione (massimo 1.300, valore 900, versati 10: stop a 851,5 invece di 854,4).
2. **«Il pavimento del 65% scende dell'importo prelevato»**: ho abbassato del prelevato il capitale di partenza (il pavimento, che ne è
   il 65%, scende di 0,65 × prelevato), come il massimo (lo stop scende di 0,65 × prelevato). Se il proprietario intendeva il livello
   del pavimento giù di tutto il prelevato, il capitale di partenza dovrebbe scendere di prelevato / 0,65.
   **Confermato** dalla sessione principale il 15 dicembre: va bene così.
3. **Con la stessa cifra lo stop si avvicina in percentuale**: massimo 1.000, valore 900, prelievo 300 → margine fino allo stop da 250 a
   145 USDT (dal −10% al −14,3% dal massimo). E le quantità restano fino al lunedì (punto 7): con il 300% la leva vera sale (1.000 → 600
   con 3.000 di posizioni = 500%) finché il ribilancio non riduce. È la regola decisa; da dirgli.
4. **Il capitale della fase cambia significato dopo un prelievo**: diventa il saldo dopo l'ultimo prelievo (i redditi entrano nel
   capitale). Serve per i controlli del minimo e del limite tecnico; i numeri in `/conto_vero/conto_ridotto` cambiano di conseguenza.
5. **Spento e riacceso vale come blocco**: dopo l'accensione, togliere l'interruttore (o `DRY_RUN` vero) e riaccendere a metà settimana
   esegue subito la decisione non ancora eseguita (prima aspettava il lunedì dopo). La prima accensione no. Da confermare.
6. **Un ribilancio interrotto da un blocco a metà dell'ora** (problema 56: i limiti vivono la loro ora, il resto a mercato non parte)
   non si completa alla fine del blocco: la decisione conta come eseguita. È una settimana eseguita a metà; non l'ho cambiato.
7. **C354 con un ritardo di giorni**: uno stop di domenica e la ripartenza bloccata fino a giovedì (conto non vuoto, Firebase o Binance
   muti) compra giovedì la decisione del lunedì dopo lo stop. Coerente con il punto 8, ma è un acquisto a metà settimana dopo uno stop.
8. **Senza copia, conto vuoto, nessun fermo su Firebase**: il bot ricostruisce e compra alla decisione dopo, come chiede il punto 9.
   Se il file, la copia e `/conto_vero/fermo` si perdono tutti mentre il conto era fermo dal pulsante, l'intenzione del pulsante si perde
   (con `/conto_vero/fermo` presente invece resta fermo). Serve la perdita di tre cose insieme; da accettare o no.
9. **Firebase muto all'avvio con il file perso**: niente ordini finché non risponde, ma lo stop non c'è fino ad allora (lo stato non ha
   `acceso_dal`): il problema 70 resta in questo caso stretto. La memoria del processo copre il file perso a bot acceso.
10. **Sicurezza della copia**: chi ha la chiave di amministratore di Firebase (il bot, `scripts/ops_agent.py`, i flussi di GitHub) può
    scrivere una copia falsa, usata solo se il file locale si perde. Gli stessi possono già scrivere l'approvazione della versione (54
    parte ii, Alto aperto, decisione 1 del 13 dicembre: chiave di sola lettura per GitHub): non è un potere nuovo, ma è una strada nuova.
    Una copia falsa con un fermo «stop sul conto» potrebbe far ripartire da sola (prima il fermo viveva solo nel file locale); un
    capitale falso più alto del saldo è frenato dall'attesa di 5 minuti e dalla regola del prelievo. Da guardare con la decisione 54.
11. **Traffico**: una scrittura di qualche KB per minuto su `/conto_vero/stato_copia` (solo quando lo stato cambia). La dashboard non
    ascolta la radice di `/conto_vero` (`dashboard/app/lib/strategie.ts:263-270`, `:313-314`) e lo stato di GitHub legge rami singoli:
    nessuno scarica la copia. Da confermare che non serve una regola di Firebase in più (la radice si legge solo col suo utente).
12. **Da aggiornare dalla sessione principale** (non toccati qui): `docs/conto_vero.md` (C281: dice ancora «riparti» in due passi e
    nient'altro), i testi che il proprietario legge (C353), `docs/backlog.md` P41 (C354 ora nel codice), `REVIEW_LOG.md`.
