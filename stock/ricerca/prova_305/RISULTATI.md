# Prova 305: comprare alla ripresa dopo una pausa al ribasso. Rapporto PARZIALE (31 dicembre 2026, 19:00 UTC)

## Riepilogo
**Nessun risultato: nessun rendimento calcolato, `varianti.csv` non esiste, controllo dei dati ed esame non fatti.** Preparati i dati 2019-2024 (e 46 sedute del 2016); scarico di Nasdaq in corso.

## La prova come è scritta
`REGOLE.md` con le due note della sessione. Letture in `AMBIGUITA.md`. `SCELTA_PAUSE.txt` = `LUDP+M`.

## Conteggi (nessun rendimento)
* Titoli-giorno con pausa 16.928; azioni ordinarie 12.445; con serie 7.720; ammessi dal filtro del giorno prima 2.014.
* Eventi al ribasso 629: 2016 4 (solo 46 sedute), 2019 19, 2020 206, 2021 128, 2022 95, 2023 79, 2024 98. Nel 2019-2024 nessun anno sotto 15. 2016-2018 da contare.
* Senza asta di chiusura 4, senza asta d'apertura dopo 6. Titoli a caso: 382 sedute, tutte con 20.

## Problemi
1. **Bloccante, da decidere prima che lo scarico finisca e prima del controllo.** L'elenco della borsa di New York non ha pause «LULD» prima del 23 agosto 2019 (162 sedute del 2019). Sei delle 30 sedute del controllo stanno lì (24/1, 5/3, 2/5, 6/5, 14/6, 29/7/2019): il verso Nasdaq verso New York con ogni probabilità non passa, e la seconda nota non ammette un terzo tentativo. Mancano anche gli eventi di gennaio-agosto 2019.
   Proposta: quelle 162 sedute da Nasdaq, e il controllo (b) solo su sedute dal 23/8/2019.
2. **Alto.** Nasdaq rifiuta spesso: ultimo elenco preso alle 18:06 UTC; 46 sedute su 754 del 2016-2018, 22 su 30 del controllo. Tempo per finire non prevedibile (giorni).
3. **Medio.** `barre_complete.parquet` non ha molte società con pause (21% dei titoli-giorno con almeno 3 $ e 2 milioni scambiati quel giorno; per esempio SAVA). Su 100 presi a caso solo 3 avrebbero passato il filtro del giorno prima, 28 non avevano 20 sedute: effetto stimato circa 2% degli ammessi.
4. **Basso.** Un evento (TLSA, 30/7/2020) ha un fattore di correzione notturno di 2,5: da controllare prima del calcolo (tocca solo la V3).

## Implementazione (`stock/ricerca/prova_305/`, niente salvato in git)
`scarica_pause.py`, `controllo.py`, `comune.py`, `eventi.py`, `motore.py`, `test_motore.py` (7 controlli su dati inventati, passati). Lettura dei dati del motore provata sui dati veri senza rendimenti: 2,8 GB.

## Versioni provate, risultati per versione e per anno, sensibilità
Nessuna.

## Versioni non previste che proporrei
Nessuna.

## Domande aperte
Gennaio-agosto 2019: si scarica da Nasdaq e si sposta il controllo dal 23/8/2019?

## Come riprendere
Da `/home/user/agentic_trading_system`, quando il diario (`stock/ricerca/dati/p305/diario.txt`) dice «SCARICO COMPLETO»: `python3 -m stock.ricerca.prova_305.controllo`; poi `eventi giorni`, `minuti`, `scegli`, `caso`, `aste`; poi `python3 -m stock.ricerca.prova_305.motore`.
Se lo scarico non gira (`pgrep -af prova_305.scarica_pause`): `PYTHONDONTWRITEBYTECODE=1 setsid nohup python3 -m stock.ricerca.prova_305.scarica_pause >/dev/null 2>&1 &`.

## Non verificato
Controllo dei dati; eventi 2016-2018; conto, esame e rimescolato provati solo con prezzi inventati.
