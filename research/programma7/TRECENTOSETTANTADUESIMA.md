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

## Chiuso prima del calcolo (sessione principale, 2 gennaio 2027, dopo la verifica di strategy-researcher; nessun rendimento calcolato)
1. **Un paniere alla volta**: finché è aperta una qualunque posizione ogni segnale si ignora.
2. **Segnale che coincide con l'uscita**: con segnale nella candela s si entra all'apertura di s+1 e si esce all'apertura di s+7; il segnale della candela s+6 si ignora; il primo valido è la candela s+7, con entrata a s+8.
3. **Le 10 monete**: si toglie prima il Bitcoin, poi le 10 con la mediana del volume dei 30 giorni fino a d−1 più alta; d è il giorno d'apertura della candela del segnale.
4. **Bordi**: il segnale delle 23:00 del 31 dicembre 2020 vale; nessuna entrata nel 2025; quello che è aperto si chiude all'ultima chiusura del 31 dicembre 2024; l'anno di un evento è quello dell'entrata.
5. **Minuti**: scarico autorizzato solo per i dieci giorni peggiori di una versione che passa, solo 2021-2024.
6. **Controllo a caso**, come da metodo (punto 47): 200 scorrimenti circolari diversi della serie delle ore con segnale, seme 372, stesse monete e stesse spese del giorno d'arrivo.
I casi contati si rifanno: eventi dopo le regole 1 e 2.
