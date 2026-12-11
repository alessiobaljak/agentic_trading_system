# Indice della ricerca (massimo 40 righe; lo aggiorna solo la sessione principale)

Leggi questo file per primo; poi solo i file che servono al tuo compito, mai «tutto all'inizio».

## Dove siamo (12 novembre 2026)
- Metodo in vigore: `programma7/METODO.md` (in giornata ed eventi; dal 27 novembre il verdetto con `programma6/asticella.esame`, `programma6/ASTICELLA.md` sezione 7: V simmetrica e settimane efficaci), `programma6/METODO.md` (portafogli giornalieri e settimanali),
  `programma5/REGOLE.md` (a eventi, con la prova in avanti). Decisione del proprietario del 5 novembre: si migliora G1
  (`programma7/MIGLIORARE_G1.md`, voci 9-13 aperte, le porta avanti strategy-improver); dall'11 novembre la ricerca nuova va avanti
  a ogni giro: strategy-scout propone (`idee/LOG.md`), strategy-researcher esegue (prima in modalità verifica), backtest-auditor
  giudica. Riesame delle prove bocciate di poco: `riesame/ELENCO.md` (fatte la 28 e la 113; restano la 55 e la 96).
- Strategia principale: **G1** (regole `programma7/PRIMA.md`; ricalcolo indipendente `programma7/revisione_g1n/nucleo.py`); nel paper
  del bot con G11, G1N, F5 ed eventi; sul conto demo di Binance a 1.000 USDT dall'8 novembre.
- Vecchio sistema (gate, `bot/strategies/`, `backtesting/`): fermo dal 13 ottobre 2026. Protocolli 1-4 e campagne: chiusi; il vault
  di BTC dal 2024 è stato aperto il 17 ottobre (`vault/APERTURA_3.md`).

- **Periodo chiuso (11 dicembre 2026)**: le prove dalla 184 solo fino al 31 dicembre 2024; apertura una volta per prova (`VAULT.md`, `src/vault.py`).
## Il registro delle prove
- `REGISTRO.md` (181 KB: non leggerlo tutto): una riga per prova, il conto delle prove, la coda delle idee (sezione 5).
  Interrogalo con `python3 -m research.src.registro --riepilogo` (oppure `--prova N`, `--cerca TESTO`).
- Ogni prova: file di regole committato **prima** del calcolo (`programma7/<NOME>.md`), codice (`<nome>.py`), risultati
  (`RISULTATI_<NOME>.md`, `risultati_<nome>/`).
- Varianti di ogni prova: `trials/<id_prova>.csv`, in sola aggiunta, scritte con `research/src/prove.py` (`registra`); riepilogo con
  `python3 -m research.src.prove --riepilogo`. Mai troncati, archiviati o riassunti.
- Esame approvato dal proprietario (9 e 11 novembre): Sharpe corretto da 0,80 contando le **famiglie di prove simili**
  (`programma6/asticella.py`, `gruppi`), ogni anno positivo, t da 3. Esempio di calcolo: `audits/repro/prova28_2026-11-11.py`.

## Dati (`data/`, 17 GB, fuori da git: mai con Read, solo con script)
- Pannello giornaliero con funding di tutti i perpetui in USDT: `programma6.seconda.pannello()`.
  **Funding recente (dal 27 novembre 2026)**: dopo l'ultimo file mensile il pannello ha il funding vero dell'interfaccia pubblica di Binance (`programma6/funding_api.py`,
  scaricato ogni mattina da `paper/aggiorna.py`; dove ci sono tutti e due vince l'archivio). I giorni ancora senza il dato vero sono in `pan["funding_stimato"]` (media dei 90 giorni);
  `paper/aggiorna.applica_stima(pan)` stima dal premio solo quelli e su un pannello salvato prima rifà il funding vero. Prima (13 novembre) si stimava tutto dopo l'archivio.
- Candele da 1 minuto delle 100 monete: `programma5.strumenti.motore5.minuti()`; a 1 ora: `programma6.esecuzione.ore_di()`.
- Il pannello toglie i giorni in coda pubblicati a metà (`seconda.giorni_parziali_in_coda`, `pan["giorni_in_coda_tolti"]`) e i contratti che non sono monete per tipo ufficiale
  (`programma6/tipi_contratto.e_moneta_ricerca`, `pan["non_monete"]`). Rilanci (LIT e altri 9, `pan["rilanci"]`): parte di prima `<SIMBOLO>_prima_del_<giorno>`, file con `seconda.simbolo_base` (SECONDA.md, sez. 9).
- Giorni mancanti nell'archivio di Binance (il 28 ottobre 2026): `programma6/buchi_archivio.py`, `programma5/strumenti/buchi_archivio_minuti.py`.
- Paper del programma 6: `programma6/paper/funding_medio.py` misura ogni settimana dal 30 novembre l'idea 45 (REGOLE.md del paper, sezione 18).
- Notizie dal 30 ottobre 2026 (`notizie/`, regole `notizie/REGOLE.md`); la prova in avanti `notizie/prova_avanti.py` gira il lunedì dopo il conto a tavolino (primo numero il 7 dicembre).
## Rapporti degli agenti
- Il rapporto di strategy-researcher è il file dei risultati della prova (`RISULTATI_<NOME>.md`). Audit in `audits/`, revisioni del codice in `reviews/`, confronti paper e
  ricerca in `gate2/` (alla radice del repo).
