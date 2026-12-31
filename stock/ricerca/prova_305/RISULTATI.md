# Prova 305: comprare alla ripresa dopo una pausa al ribasso. Rapporto PARZIALE (31 dicembre 2026, 17:10 UTC)

## Riepilogo
**Nessun risultato ancora: nessun rendimento vero calcolato, `varianti.csv` non esiste ancora, l'esame non è stato fatto.**
Lo scarico degli elenchi di Nasdaq è in corso e molto più lento del previsto (il sito rifiuta spesso): 46 sedute su 2.264. I programmi sono pronti e provati con prezzi inventati.

## La prova come è scritta
`REGOLE.md`, compresa la nota della sessione. Letture scelte in `AMBIGUITA.md`.

## Problemi
1. **Bloccante, da decidere prima del primo rendimento.** Sull'archivio di Nasdaq la causa `LUDP` c'è solo per i titoli del Nasdaq; le pause degli altri (New York, Arca, BATS, American) hanno causa `M` (12/3/2020: 769 righe `LUDP` tutte Nasdaq, 606 righe `M`). La regola «Pausa = causa `LUDP`» lascia fuori quei titoli.
   Proposta: `LUDP` più `M` con mercato diverso da `Q`. La scelta si scrive in `SCELTA_PAUSE.txt` (`LUDP` oppure `LUDP+M`); senza il file i programmi degli eventi e del conto non partono.
2. **Alto.** Il sito di Nasdaq rifiuta (403 o una pagina di protezione) anche con una richiesta ogni 30-47 secondi. In 72 minuti: 46 sedute. Al ritmo visto servono da 2 a 6 giorni di lavoro continuo, contro le 4 ore previste, e non è certo che si arrivi al 98%. Nessun trucco usato per passare.
   Fatto utile: l'elenco della borsa di New York, già scaricato per intero (2019-2024, 49.269 righe), contiene anche le pause dei titoli del Nasdaq e delle altre borse. Proposta (non eseguita, cambia le regole): 2019-2024 dalla borsa di New York, Nasdaq solo per il 2016-2018 (754 sedute).

## Implementazione (file in `stock/ricerca/prova_305/`, niente salvato in git)
* `scarica_pause.py`: scarico, riprende da dove era. `controllo.py`: i due controlli (98% e 95%).
* `comune.py`, `eventi.py` (passi `giorni`, `minuti`, `scegli`, `caso`, `aste`), `motore.py` (tre versioni, SPY, esame, anche con giorni efficaci veri, rimescolato, registro).
* `test_motore.py`: 5 controlli su dati inventati, passati. Giro completo dei programmi su pochi giorni del febbraio 2016 con prezzi inventati: arriva in fondo.

## Versioni provate
Nessuna.

## Risultati per versione e per anno; sensibilità alle versioni vicine
Non ci sono.

## Controllo dei dati
Provvisorio e non valido finché lo scarico non finisce: sedute con elenco 2% (serve il 98%); il confronto del 95% con New York non è ancora possibile (nessun giorno 2019-2024 di Nasdaq).

## Anomalie e possibili errori
* Nei giorni di febbraio 2016 provati, pochi titoli con pausa passano il filtro (4 titoli-giorno ammessi, nessun evento). I titoli senza serie in quei giorni erano tutti sotto 3 $ o sotto 2 milioni di scambi. La soglia di 300 eventi (15 l'anno) va contata: non è verificata.
* `barre_complete.parquet` comincia il 4/1/2016: eventi possibili da febbraio 2016.
* `dati/p305/pause_M/` tiene anche le righe `M` (l'incarico diceva di ridurre alle `LUDP`): servono per non rifare lo scarico se la scelta cambia; il segnale oggi non le legge.

## Versioni non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
1. Pausa = solo `LUDP`, o anche `M` sui titoli non Nasdaq?
2. Si aspetta lo scarico di Nasdaq per giorni, o si usa l'elenco di New York per il 2019-2024?

## Come riprendere
Da `/home/user/agentic_trading_system`:
1. Lo scarico: `pgrep -af prova_305.scarica_pause`; se non gira, `PYTHONDONTWRITEBYTECODE=1 setsid nohup python3 -m stock.ricerca.prova_305.scarica_pause >/dev/null 2>&1 &`. Diario: `stock/ricerca/dati/p305/diario.txt`. Si ferma da solo dopo tre giorni di borsa di fila senza elenco.
2. `python3 -m stock.ricerca.prova_305.controllo` (scrive `controllo.json` quando le sedute sono almeno il 98%; se non passa, la prova è non misurabile).
3. Scrivere `SCELTA_PAUSE.txt`, poi `python3 -m stock.ricerca.prova_305.eventi giorni`, `minuti`, `scegli`, `caso`, `aste`.
4. `python3 -m stock.ricerca.prova_305.motore`.

## Non verificato
Frequenza vera dei rifiuti nelle prossime ore; numero degli eventi; memoria e tempo dei passi sugli anni interi (le barre giornaliere arrivano a 2,7-3,1 GB); aste e barre al minuto provate solo su pochi titoli; il rimescolato e l'esame solo su prezzi inventati.
