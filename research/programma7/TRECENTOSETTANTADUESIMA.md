# Prova 372 — il contagio: dopo un'ora di crollo del Bitcoin, vendere le altre monete grandi (idea 381)

Regole scritte da strategy-scout il 2 gennaio 2027, **prima di ogni calcolo di rendimento**. La esegue strategy-researcher, il giudizio su ciò che passa lo dà backtest-auditor. Strategia indipendente: chi la calcola non apre risultati di altre. Dove non è scritto altro vale `METODO_PROVE.md`.

## Fonte e perché
Brunnermeier e Pedersen, «Market Liquidity and Funding Liquidity», Review of Financial Studies 22(6), 2009: chi perde su un'attività usata come garanzia deve ridurre anche le altre, e le vendite si allargano.
Con il margine comune su Binance un crollo del Bitcoin intacca la garanzia di chi tiene altre monete, che vengono chiuse o liquidate **dopo**. Dall'altra parte: chi è costretto a vendere. Rischio dichiarato: il rimbalzo.

## Parenti (solo nomi) e domanda diversa
Scheda I-007 (le altre monete dopo BTC, al minuto), scheda J-009 (acquisti nelle code dei crolli), scheda I-014 (dopo uno strappo in su), prova 112 (comprare dopo le cascate), prova 348 (ordine lontano che segue il Bitcoin).
Qui si **vende**, dopo un'ora di calo del Bitcoin, per le ore seguenti.

## Dati e disponibilità
In casa: `lettori.ore()` (Bitcoin e monete), `lettori.giornaliere()` (universo), `lettori.funding()`.

## Universo
Le 10 monete più scambiate fra le 100 del metodo (fino a d−1), senza Bitcoin; Ether compreso.

## Segnale
Candela a 1 ora del Bitcoin con chiusura diviso apertura, meno 1, al massimo −2% (B: −3%). Noto alla chiusura della candela. Segnali mentre si è in posizione: ignorati (punto 36).

## Ordini: entrata, uscita, tipo di ordine, spese
Vendita a mercato all'apertura dell'ora dopo; ricompra a mercato 6 ore dopo l'entrata (punto 35). Spese e funding come da metodo.

## Quote, posti, copertura
Un decimo del conto per moneta. A e B senza copertura.

## Versioni (fisse; la principale è A)
* **A**: soglia −2%, 6 ore.
* **B**: soglia −3%, 6 ore.
* **C**: come A, ma metà del conto sulle vendute (un ventesimo ciascuna) e acquisto di Bitcoin per lo stesso valore: dice se le altre cadono **più** del Bitcoin.

## Casi contati (eventi, 2021 / 2022 / 2023 / 2024)
A e C 137 / 83 / 25 / 47; B 50 / 30 / 7 / 13. Gli anni sotto 30 si scrivono «pochi casi».

## Esame
Come da metodo. La serie è giornaliera e poi settimanale, come da metodo.

## Controlli scritti prima (informano, non bloccano)
Ritardo di un'ora (punto 46); conto severo (l'entrata avviene in un'ora agitata); senza i cinque giorni migliori.

## Il periodo chiuso: che cosa deve succedere per passare
Come da metodo, regola 12.

## Che cosa la farebbe fallire
Le altre monete scendono nella stessa ora del Bitcoin e dopo rimbalzano; spese e riempimenti in un'ora agitata.

## Adottata dalla sessione principale (2 gennaio 2027, prima di ogni calcolo)
Regole com'erano, nessun cambio.

## Chiuso prima del calcolo
Lo riempie la sessione principale dopo la verifica.
