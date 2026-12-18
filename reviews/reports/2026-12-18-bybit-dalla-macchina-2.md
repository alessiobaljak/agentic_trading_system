# Revisione del 18 dicembre 2026, seconda tornata: lo scaricatore di Bybit come è nel branch

Prima tornata: `reports/2026-12-18-bybit-dalla-macchina.md` (APPROVE, condizione C377 per il lancio).

## Riepilogo e verdetto

**APPROVE** per il codice committato e per il lancio. Ho riletto per intero i tre file, nella versione committata in `dce72a7` e
arrivata nel branch con il merge `b6f21bf`:

- `research/bybit/scarica_bybit.py` (md5 be65f787, 527 righe);
- `tests/test_bybit_scarica.py` (md5 5851d86e);
- le righe di Bybit di `ops/allowlist.example` (`:162-169`, md5 del file 3ac2577c).

Le correzioni chieste stamattina ci sono: C377 nel codice, C378, C379, C380, C381, C383 e il pacchetto di C384 chiusi; C382 e il testo di
C384 in parte. Il percorso degli ordini non è toccato. Restano cinque Bassi (C396-C400) e C386 da guardare dopo il lancio.

Una nota sul processo, non sul codice: il commit è partito senza la revisione delle correzioni. Questa volta va bene. Per i file che
la macchina esegue come root, la regola resta «prima la revisione, poi il commit».

## Oggetto

- Cosa fa: uno scaricatore di dati pubblici lanciato dalla macchina come root, con tre voci della lista bianca:
  - `bybit-prova`: in primo piano, entro i 900 s dell'agente;
  - `bybit-scarica`: in sottofondo con `systemd-run`, nice 15, disco in priorità minima, ambiente pulito di systemd;
  - `bybit-esito`.
- Nessun invariante del percorso degli ordini coinvolto. Tocca la macchina: disco, memoria, la rete in uscita e la spedizione con git
  dell'agente.

## Checklist A–F

- **A**: **NON APPLICABILE** per limiti e interruttori, che non sono toccati.
  - Disco: **OK**. Ci si ferma sotto i 2 GB liberi prima dell'elenco, prima di ogni moneta e prima di comporre
    (`:55`, `:318-322`, `:376-382`, `:395`, `:422`, `:446`; test `test_disco_quasi_pieno_si_ferma`). Così C377 è soddisfatto dal codice.
    `disco` prima del lancio resta un consiglio, perché sulla macchina gira il codice senza C360.
- **B, C, D**: **NON APPLICABILE**. Nessun ordine, nessuna chiave, solo richieste GET pubbliche a `api.bybit.com` e `public.bybit.com`.
  Il programma non legge variabili d'ambiente (nessuna lettura di `os.environ`). L'unità di systemd non eredita l'ambiente dell'agente.
- **E**: **OK**.
  - Nessun segreto.
  - I nomi delle monete passano un controllo prima di diventare nomi di file (`:56`, `:130`, `:153`): `../`, `/` e i nomi assoluti sono
    scartati (test `test_nomi_strani_non_diventano_file`). Resta il caso del ritorno a capo, C396.
  - La cache è ignorata da git (`.gitignore:65`).
- **F**: **OK**.
  - `tests/test_bybit_scarica.py` e `tests/test_ops_agent.py`: 135 passati.
  - Suite intera: 3319 passati in 214,5 s.
  - Sonde `scratchpad/mis/sonde_bybit2.py` B1-B6: tutte girate.

## Correzioni di stamattina, una per una

- **C377 chiuso** nel codice (sopra).
- **C378 chiuso.** La composizione scrive riga per riga, un file compresso aperto per anno (`:271-315`), quindi la memoria resta piccola.
  `MemoryMax` e `RuntimeMaxSec` non servono più: i cicli hanno tutti un tetto (`:176`, `:197`, `:222`, `:138`).
- **C379 chiuso.** Il blocco usa `flock` (`:361-373`) e il sistema lo libera alla morte del processo. `--esito` usa lo stesso blocco
  (`:495-498`). Test: secondo lancio che non parte, blocco libero alla fine.
- **C380 chiuso**, salvo il ritorno a capo (C396).
- **C381 chiuso.** I file provvisori nascono nella cache: `LEGGIMI.md.tmp` (`:354`) e i file compressi (`:297`). I file per anno passano
  in `ops/results/bybit/` uno alla volta e `LEGGIMI.md` arriva per ultimo, come concordato.
- **C382 in parte.** I codici 10000 e 10018 ora si riprovano (`:117`). Ogni altro errore dell'interfaccia dà ancora un file vuoto che non
  si riprova (C398).
- **C383 chiuso.** Si leggono fino a 4.000 byte (`:98`); la sonda B2, con «country» dopo 900 byte di HTML, dà «bloccato». L'errore di
  rete nell'elenco ora è preso (`:399`). Manca un test con un corpo lungo (C399).
- **C384 in parte.** `research/bybit/__init__.py` c'è, le ore sono giuste («2-4 ore»). «BTC ed ETH» resta in `:460` e `:516` (C399).
- **C385 chiuso.** Test nuovi per il blocco, i nomi, «niente in uscita se si ferma a metà», «la prova non scrive niente» e il disco.
- **C386 aperto**, da guardare dopo il lancio: con 50-85 MB in una spedizione, il battito su GitHub deve continuare ad avanzare.

## Problemi

Nessun Bloccante, Alto o Medio.

- **C396, Basso: un nome con il ritorno a capo in fondo passa il controllo.** `re.match` con `$` accetta il ritorno a capo finale, e
  l'archivio può restituire `"AAAUSDT\n"` (sonda B1). Il file diventa `AAAUSDT\n.csv` nella cache e il nome con il ritorno a capo finisce
  nei dati. Non esce dalla cartella. Correzione: `SIMBOLO.fullmatch`.
- **C397, Basso: una risposta non prevista ferma tutto il lancio.** Un JSON che non è un oggetto (`[1,2]`) dà `AttributeError` a `:114`
  e non è preso (sonda B3). Lo stesso fa un campo che manca o una data non numerica in una riga (`KeyError`, `ValueError` negli
  scaricatori, e nella composizione `:295`, sonda B5). Il lancio finisce con un errore, senza scrivere il motivo nello stato. Si riprende
  rilanciando. Correzione:
  1. in `prendi_http` una risposta che non è un oggetto si tratta come errore passeggero;
  2. per ogni moneta, ogni altro errore diventa `ErroreRete`, scritto nello stato.
- **C398, Basso** (resto di C382, qualità dei dati, compito del backtest-auditor): ogni `ErroreApi` che non è «moneta sconosciuta» dà un
  file vuoto che non si riprova (`:431-434`). Si vede solo nel conteggio e negli ultimi 20 errori di `LEGGIMI.md`.
- **C399, Basso: resti di testo e un test.** «BTC ed ETH» resta in `:460` e `:516`, ma la prova fa solo BTCUSDT. Manca un test con un 403
  in HTML lungo (la sonda B2 mostra che il codice è giusto).
- **C400, Basso: la prova può tenere l'agente fermo circa 6 minuti** (resto di C383). Con un 403 senza «country» (un limite o un filtro
  di CloudFront) ogni richiesta aspetta 6 volte 60 s, cioè 360 s (sonda B4), poi si ferma con un errore. Resta sotto i 900 s dell'agente,
  ma intanto l'agente non scarica il branch, e il pulsante a file del demo arriva dopo; quello della dashboard non è toccato.
  Correzione: in `--solo-prova` due tentativi, o attese brevi.
- **Nota:** `--esito` prende il blocco per un istante. Se `bybit-scarica` parte proprio in quell'istante, esce con «già in corso» (codice
  0) senza fare niente. Sonda B6: l'esito dice bene «fermo prima della fine». Si rilancia.

## Invarianti modificati

Nessuno: percorso degli ordini, limiti fissi, demo, conto vero e Firebase invariati. Sulla macchina c'è un lavoro di root in sottofondo
che si ferma da solo sotto i 2 GB liberi.

## Decisioni per Alessio

1. Copiare a mano le tre voci in `ops/allowlist` sulla macchina. Consigliato `disco` prima di `bybit-scarica`.
2. Dopo il lancio: il battito su GitHub deve continuare ad avanzare (C386).

## Domande aperte

Nessuna.
