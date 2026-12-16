# Conto vero: le correzioni della revisione del 15 dicembre (16 dicembre 2026)

Per live-path-reviewer. Revisione di partenza: `reviews/reports/2026-12-15-conto-vero-gennaio.md`, sezione «Problemi». Niente
committato, niente riavviato, niente scritto in `ops/`. `DRY_RUN`, limiti fissi, `bot/config.py`, `bot/main.py` e strategie non toccati.

## Oggetto

- Base: branch `claude/brave-albattani-1b12fv`, partito da `dc71024`; intanto la sessione principale ha committato fino a `0d7da4a`
  senza toccare `bot/` né `tests/` (`git diff --stat dc71024 0d7da4a -- bot/ tests/` vuoto). Modifica non committata.
- `bot/portafoglio/demo_binance.py`: 90723b3a → f01ba524.
- `bot/portafoglio/conto_vero.py`: 38556db9 → b919a600.
- Test: `tests/test_conto_vero_correzioni.py` (nuovo, 17 test, md5 89795dde); `tests/test_conto_vero.py` (→ 17cd1831) e
  `tests/test_conto_vero_f5.py` (→ eca87e6f), un test ciascuno adattato (vedi sotto).
- Prova «fallisce prima»: il file nuovo copiato in un `git worktree` del codice di prima (commit `75f2392`, stessi md5 90723b3a e
  38556db9 dei due file; la copia è stata tolta dopo): **16 falliti, 1 passato** (quello segnato «non regressione»). Sul codice nuovo:
  17 passati.
- Le sonde G1-G9 e G2b del revisore sul codice nuovo: passano G2, G3, G4, G6, G8, G9; restano G1 (C365, non fatto), G5 (C367, non
  fatto), G7 (decisione 2) e G2b (vedi i dubbi).

## Cosa è stato fatto, punto per punto

**C360 (Alto) — disco pieno o Firebase che solleva non fermano le chiusure (demo e conto vero).**
- `demo_binance.py:1054-1063` `carica`: se un salvataggio è fallito, dà lo stato in memoria (`_non_salvato`, `:721`), non il file vecchio.
- `demo_binance.py:1065-1082` `salva`: se il file temporaneo non si scrive o non si sostituisce, lo stato resta in memoria, l'allarme
  `stato_non_salvato` si accende (`_allarme_del_file`, `:1092-1121`: scritto diretto su Firebase, al telefono quando si accende, spento
  al primo salvataggio riuscito) e l'errore risale come prima (il giro non manda ordini nuovi finché il file non si scrive).
- `demo_binance.py:1084-1090` `_salva_senza_fermare`: il salvataggio che non ferma; usato in `chiudi_tutto` (`:1201` prima delle
  chiusure, `:1212` nel ramo dell'errore), in `_da_fermo` (`:1544`, `:1559`: risale il limite di Binance, non l'errore del file), nel
  pulsante da fermo del conto vero (`conto_vero.py:1118`, C350) e nella ripresa dello stato perso (`conto_vero.py:891`, `:913`, `:952`).
- `demo_binance.py:1123-1131` `_scrivi` e `conto_vero.py:666-670` `_scrivi`: non sollevano mai (come il client vero, che dice False);
  per il fermo del conto vero vale come scrittura non arrivata (`_fermo_da_riscrivere`).
- `demo_binance.py:1477-1480`: il pulsante rimesso a falso su Firebase in un `try` (prima un errore lì saltava le chiusure del fermo).
- `conto_vero.py:734-743` `salva`: la memoria del conto vero (`_in_memoria`) si aggiorna anche quando il file non si scrive.
- Test: `test_c360_demo_disco_pieno_lo_stop_chiude_lo_stesso_e_il_fermo_resta_in_memoria[write_text]` e `[replace]` (stop con una
  chiusura rifiutata: chiude, il fermo resta in memoria, il giro dopo richiude il resto con lo stesso fermo, l'allarme c'è, liberato il
  disco il file prende il fermo e l'allarme si spegne); `test_c360_demo_firebase_che_solleva_lo_stop_chiude_lo_stesso`;
  `test_c360_conto_vero_disco_pieno_lo_stop_e_il_pulsante_da_fermo_chiudono`; `test_c360_conto_vero_firebase_che_solleva_lo_stop_chiude_lo_stesso`.

**C361 (Medio) — il prelievo di tutto il saldo.**
- `conto_vero.py:1071-1083` `_applica_prelievo`: se dopo il prelievo resta non più della tolleranza (`max(1 USDT, 0,5%)`), capitale,
  massimo e capitale di partenza NON vanno a zero: vale la regola di prima, il segno `prelievo` con `tutto` e la fase nuova alla
  decisione dopo (che rilegge il saldo; con il saldo a zero niente ordini, motivo duro di sempre). Un versamento che riporta il saldo al
  valore del bot toglie il segno come sempre. Idempotente: il segno si scrive una volta.
- `conto_vero.py:1463-1466` `motivo_niente_ordini`: il testo del prelievo di tutto.
- `demo_binance.py:312-320` `motivo_dello_stop`: nessuna divisione per zero.
- Test: `test_c361_il_motivo_dello_stop_senza_divisione_per_zero`;
  `test_c361_prelievo_di_tutto_da_fermo_poi_versamento_e_riparti_compra_di_nuovo` (sonda G2);
  `test_c361_dopo_lo_stop_prelievo_di_tutto_niente_errori_e_con_il_versamento_compra` (sonda G2b).

**C362 (Medio) — il massimo di prima del prelievo che torna al riavvio.**
- `conto_vero.py:1094-1096` (`_applica_prelievo`) e `:1375-1377` (`_porta_avanti_lo_stop`): `_fissa_massimo(..., nuova_serie=True)`, cioè
  `massimo_dal` = adesso; `_unisci_massimo` non riprende più un valore di Firebase della serie di prima.
- Test: `test_c362_il_massimo_di_prima_del_prelievo_non_torna_dopo_il_riavvio` (sonda G9: prima, al riavvio, stop a −36% dal massimo
  di 1.000). Adattato `tests/test_conto_vero_f5.py::test_prelievo_piccolo_capitale_massimo_e_pavimento_scendono_della_stessa_cifra_subito`:
  controllava «stessa serie», ora controlla la serie nuova (`massimo_dal` = ora del prelievo, in file e su Firebase).

**C363 (Medio) — la ripresa dello stato perso che solleva prima del pulsante e dello stop.**
- `conto_vero.py:793-806` `_stato_perso`: la ripresa (`_riprendi_lo_stato`, `:822`) in un `try`. Un dato che non va (copia malformata,
  riga USDT che manca o a zero: ora `ValueError`, `:926-928`) → il fermo dello stato perso di prima (problema 57: chiusure fino al conto
  vuoto, «riparti» in due passi). `LimiteBinance`, `requests.RequestException` e `RuntimeError` (Binance che risponde con un errore)
  risalgono come prima: si riprova al giro dopo.
- `conto_vero.py:809-820` `_controlla_la_copia`, chiamato a `:852`: tipi (oggetti) e numeri della copia che il giro usa subito
  (`massimo`, `capitale_iniziale`, `ultimo_giorno`, `redditi.somma`, `conto_ridotto.capitale` e `valore_vero_all_avvio`).
- Test: `test_c363_stato_perso_senza_la_riga_usdt_vale_il_fermo_e_le_chiusure` (sonda G6);
  `test_c363_copia_malformata_vale_il_fermo_e_le_chiusure[ora|capitale|valore_vero_all_avvio]`;
  `test_c363_non_regressione_binance_che_non_risponde_alla_ripresa_si_riprova_senza_fermo` (passa anche prima: prova che un guasto di
  rete non diventa il fermo).

**C364 (Medio) — la copia su Firebase prima delle chiusure dello stop.**
- `conto_vero.py:734-743` `salva`: solo il file e la memoria. `:745-756` `_copia_su_firebase`: la copia quando cambia e finché non
  arriva. `:503-508` `tick`: la chiama una volta, alla fine del giro (in un `finally`, anche da spento), dopo le chiusure.
- Test: `test_c364_la_copia_dello_stato_va_su_firebase_dopo_le_chiusure_dello_stop` (sonda G3: una sola scrittura della copia, dopo il
  primo ordine di chiusura). Adattato `tests/test_conto_vero.py::test_9_la_copia_dello_stato_va_su_firebase_dopo_l_accensione_e_quando_cambia`:
  chiamava `salva` e guardava la copia subito; ora chiama `_copia_su_firebase` (la fine del giro) e prova che `salva` da solo non la scrive.

**C366 (Medio) — gli ordini di una copia (vecchia o falsa) che diventano ordini veri.**
- `conto_vero.py:871-884`: alla ripresa dalla copia di Firebase (non dalla memoria) il ribilancio in corso della copia (`ordini`) si
  toglie e gli ordini aperti su Binance si annullano (lettura di `openOrders`, `DELETE allOpenOrders` per moneta); segno
  `ripreso_dalla_copia.ordini_tolti` e testo nell'allarme `stato_perso`. Gli obiettivi della copia restano solo per il confronto di ogni
  ora: il conto vero rifiuta gli eventi (`ribilancia` con `solo`), quindi nessun ordine parte da loro; il ribilancio vero li rifà.
- Test: `test_c366_gli_ordini_e_gli_obiettivi_di_una_copia_non_mandano_ordini` (prima: un acquisto a mercato di 498,601 AUSDT verso gli
  obiettivi falsi).

**C368 (Basso, una riga) — il fermo ripreso non torna su Firebase.**
- `conto_vero.py:885-886`: dopo ogni ripresa con un fermo, `_fermo_da_riscrivere = True` (il giro lo riscrive come per il problema 76).
- Test: `test_c368_dopo_la_ripresa_con_un_fermo_il_fermo_torna_su_firebase_e_il_riparti_si_puo_fare`. Solo la prima parte del C368: la
  memoria che non si aggiorna senza accensione né fermo (seconda parte) non è toccata.

## Cosa NON è stato fatto, e perché

- **C365** (il prelievo vicino allo stop): aspetta la decisione 1 del proprietario; comportamento invariato (sonda G1 ancora «chiude tutto»).
- **C367** (il massimo di Firebase sopravvissuto nella ricostruzione): non è una riga (serve una lettura di Firebase) e va contro la
  regola scritta dal proprietario («il saldo di Binance come nuovo massimo»): da decidere con lui.
- **C369** (test per le mutazioni N1 e N3): non è una riga; i test di C361 e C362 ci sono ora, quello di C365 aspetta la decisione.
- **C370**: niente nel codice (lista dell'accensione, con il 70).
- **C366, il resto**: una copia senza il fermo insieme a `/conto_vero/fermo` cancellato, o `ultimo_giorno`/`conto_ridotto` falsi, si
  chiudono solo con la decisione 1 del 13 dicembre (la chiave di sola lettura per i lavori di GitHub): è del proprietario.

## Dubbi per il revisore

1. **C360, tre guasti insieme**: con il disco pieno il fermo resta in memoria; se in quel tempo il processo si riavvia, il file è quello di
   prima (senza il fermo) e vale lui: per il conto vero la copia su Firebase (che ha il fermo) non si guarda, perché il file c'è e si
   legge. Servono disco pieno, fermo e riavvio insieme.
2. **C360, due allarmi**: con il disco pieno ogni giro finisce in «errore nelle protezioni» (il salvataggio di fine protezioni risolleva,
   così niente ordini nuovi): arrivano `stato_non_salvato` subito ed `errori_ripetuti` dopo 3 giri, due messaggi al telefono.
3. **C360, `_scrivi` che non solleva più** (demo e conto vero): stesso comportamento del client vero, ma vale per ogni scrittura, non solo
   per le chiusure.
4. **C363, `RuntimeError` che risale**: una risposta d'errore di Binance alla lettura del conto (non un dato mancante) resta come prima,
   errore e riprova al giro dopo; se durasse, il pulsante non si leggerebbe, ma nemmeno le chiusure potrebbero partire.
5. **C363, controllo severo**: una copia con un oggetto del tipo sbagliato (per esempio `obiettivi` come lista) vale il fermo anche se il
   giro di prima reggeva quel campo; la copia la scrive il bot come JSON del suo stato, quindi succede solo con una copia rotta o falsa.
6. **C366, il costo**: un ribilancio in corso quando il file si perde e il bot riparte resta a metà fino alla decisione dopo (come il
   problema 56): niente resto a mercato.
7. **C361, sonda G2b**: dopo lo stop e il prelievo di tutto, il conto ora riparte da solo il giorno dopo (il valore del bot non conta i
   prelievi, quindi resta sopra il pavimento); con il saldo a zero non compra, dopo un versamento compra il lunedì. La sonda si aspettava il
   conto fermo: va bene così, o il prelievo di tutto deve tenere fermo il conto (o bloccare la ripartenza da sola)?
8. **C362**: `/conto_vero/massimo.dal` cambia a ogni prelievo (serie nuova): la dashboard mostra «dal» l'ora del prelievo.
9. **C364**: la copia si riscrive ancora circa una volta al minuto (`ultimo_controllo_stop` cambia a ogni lettura), ma una volta sola per
   giro e dopo le chiusure.

## Test eseguiti

- `python -m pytest tests/ -q`: **3265 passed in 206,25 s**, nessun fallimento.
- I cinque file del conto vero e del demo (`test_demo_binance.py`, `test_conto_vero.py`, `test_conto_vero_f5.py`,
  `test_conto_vero_g1.py`, `test_conto_vero_correzioni.py`): **296 passed**.
- `python -m pytest research/src/tests -q`: **3142 passed, 9 skipped in 491,59 s**, nessun fallimento.
- Dopo la suite completa: chiusi i 4 processi orfani `scripts.timeframe_probe` (genitore 1, partiti alle 08:46 durante la suite).
