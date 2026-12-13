# Prova 217 (AU) — gli aggiornamenti di rete annunciati da Binance: la moneta contro il Bitcoin nelle 72 ore dopo l'annuncio

Regole di strategy-scout del 13 dicembre 2026 (giro delle 08:17), scritte prima di ogni calcolo; numero confermato e committate dalla sessione principale lo stesso giorno (bozza in `bozze/regole_aggiornamenti_di_rete_2026-12-13.md`).

Bozza dello scout del 13 dicembre 2026 (giro delle 08:17), **scritta prima di ogni calcolo**. La esegue strategy-researcher (prima in modalità verifica); giudizio di
backtest-auditor se promettente. Evento, non è F5 (nessun cancello 0 contro F5: non c'è un segnale per rango, vedi sotto).

## Il perché
* **Dato mai usato**: la sezione «Maintenance Updates» (numero 157) dell'elenco pubblico degli annunci di Binance (stesso indirizzo di `research/programma6/scarico_annunci.py`,
  che oggi scarica solo le sezioni 48, 49 e 161): 628 annunci dal 15 febbraio 2022 al 10 dicembre 2026, gratis, senza chiave (letto oggi, solo titoli e date). Fra questi gli
  annunci «Binance Will Support the <Nome> (<SIGLA>) Network Upgrade [& Hard Fork]»: 2022 59, 2023 96, 2024 76 (titoli con «Network Upgrade» o «Hard Fork», tolti quelli su azioni,
  margine e future; conteggio di oggi dai titoli, non ancora filtrato per «ha il perpetuo»). `--cerca` su upgrade, fork, swap, manutenzione, rete, migrazione, nome: **0 prove**;
  la prova 126 (gare di trading) e la 103 (leva) usano altre sezioni.
* **Chi perde dall'altra parte, e perché**: un aggiornamento di rete con la sospensione di depositi e prelievi (che è ciò che Binance annuncia) taglia per ore l'arbitraggio fra
  borse e porta attenzione al gettone; chi compra l'attenzione prima dell'aggiornamento («compra la voce») lo fa con ordini piccoli e sparsi. Letteratura: «The forking effect»
  (arXiv 2307.11718, 2023): dopo un fork la volatilità resta alta per tre giorni; una tesi dell'Università Carlo (22 monete, annunci di fork e airdrop): nessun rendimento anomalo
  significativo nel giorno dell'annuncio; studio sui rendimenti il giorno dopo il fork (MDPI JRFM 16(12) 510, 2023). **Letti solo i riassunti del motore di ricerca del 13 dicembre,
  non i testi**: i numeri non sono verificati. Gli studi usano pochi eventi e dati fino al 2022: per questo si prova sul nostro periodo.
* **Il rischio detto prima**: gli studi dicono «niente di anomalo nel giorno dell'annuncio»; qui si guarda la finestra di 72 ore dopo, non il giorno, e solo le monete con perpetuo.
  Se l'effetto c'è e viene dalla volatilità e non dalla direzione, la media sarà zero: è una prova a eventi, costa poco.
* **Stima onesta su 1.000 USDT**: se riesce, +1,2% a evento contro il Bitcoin, circa 25-35 eventi l'anno con perpetuo, 10% del conto per gamba = +30-40 USDT l'anno; probabilità 0,04;
  **atteso circa 2 USDT l'anno**. Non è una strategia da punti percentuali al giorno: serve se, per caso, è un vantaggio pulito da affiancare.

## Dati
Titoli e date della sezione 157 (scaricare con lo stesso codice di `scarico_annunci.py` aggiungendo la sezione 157; file fuori da git in `research/data/annunci/`), candele a 1 ora dei perpetui
(`programma6.esecuzione.ore_di`). Nessun altro dato nuovo.

## Gli eventi (fissi)
* Titoli della sezione 157 con «Network Upgrade» o «Hard Fork» (qualsiasi maiuscola), esclusi i titoli con «Stock», «Margin», «Futures», «Trading Services», «System».
* Le sigle sono quelle fra parentesi del titolo (più monete nello stesso annuncio = un evento per moneta). Una sigla senza perpetuo USDT già attivo all'ora dell'annuncio non entra;
  idem sigle che non sono monete (per esempio «BEP20»; elenco ufficiale `programma6/tipi_contratto`).
* Un evento per moneta ogni 7 giorni al massimo (il primo annuncio); eventi della stessa moneta più vicini si saltano e si contano.
* Ora dell'evento = campo `releaseDate` dell'annuncio (UTC).

## Posizione (una sola variante: nessuna ricerca)
**A**: long il perpetuo della moneta e short il perpetuo del Bitcoin, stesso valore (10% del conto per gamba), entrata all'apertura della prima candela a 1 ora piena **dopo** l'ora
dell'annuncio, uscita all'apertura della candela 72 ore dopo; ordini a mercato 0,05%, scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero per le ore in posizione.
Più eventi aperti insieme: ognuno al suo 10%, il Bitcoin si somma; massimo 5 eventi aperti insieme (gli altri si saltano e si contano).

## Periodo
Sviluppo: dalla prima data della sezione (15 febbraio 2022) al 31 dicembre 2024 (annunci ancora aperti a fine anno: chiusi alla fine dei dati di sviluppo, 31 dicembre 2024 23:00). Dal 1° gennaio 2025:
**periodo chiuso** (`research/VAULT.md`), nessun uso. Per passare lì: media a evento positiva e almeno la metà di quella dello sviluppo, stesso codice.
**Cancello 0 sui casi** (prima di ogni rendimento): quanti eventi con perpetuo nello sviluppo; **sotto 50: «inconcludente»** (il conto sale di 1, nessun giudizio).

## Cosa si misura e come si giudica
Media a evento dopo i costi (intervallo con 10.000 ricampionamenti, p), mediana, quota vinti, per anno (2022, 2023, 2024), senza i 3 eventi migliori, a metà campione; stessa misura
per «solo la moneta» (senza la gamba del Bitcoin, riportata e non giudicata); **controllo**: le stesse monete e la stessa finestra di 72 ore ma in 5 ore di partenza a caso fra i 30
giorni prima e i 30 dopo l'annuncio (controllo che c'è, come nelle prove 105 e 126); differenza e p. Riporto anche la divisione «Hard Fork» contro «solo Upgrade» (non giudicata).
**Condizione per dire promettente** (tutte, scritta prima): almeno 50 eventi; media a evento ≥ +0,8% dopo i costi con intervallo di confidenza sopra zero e p ≤ 0,02 (un solo test);
mediana positiva; ogni anno 2022-2024 con media positiva; senza i 3 migliori ancora positiva; differenza dal controllo ≥ +0,6% (p ≤ 0,05). Se la media è **negativa** con p ≤ 0,02 si
scrive e basta: il verso opposto, deciso dopo il risultato, sarebbe una prova nuova da scrivere prima (lezione della prova 11, dove il verso opposto di P2 usciva a +0,94 senza averlo
ipotizzato).

## Conto delle prove
Famiglia nuova (eventi di rete, nessun parente nel registro), 1 variante: conto +1, N sale di 1 (la sessione principale conferma). Probabilità 0,04.

## Cosa si consegna
`research/programma7/duecentodiciassettesima.py` (nome provvisorio), `RISULTATI_...md`, `risultati_.../` (eventi con moneta, ora, rendimento della gamba e del Bitcoin, costi), la riga in `research/trials/`.
A schermo al massimo 20 righe. Nessun dato dopo il 31 dicembre 2024 letto né stampato.

## Riga del registro proposta
`217: AU: gli aggiornamenti di rete annunciati da Binance (sezione Maintenance Updates, 628 annunci dal febbraio 2022; «The forking effect», arXiv 2307.11718): long la moneta e short il Bitcoin per 72 ore dall'ora piena dopo l'annuncio, controllo in ore a caso, sviluppo fino al 31 dicembre 2024, periodo chiuso dal 2025; inconcludente se sotto 50 eventi.`
