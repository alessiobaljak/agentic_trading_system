# Prova 102: verifica delle regole (scritta PRIMA di ogni rendimento, 18 dicembre 2026)

Regole: `REGOLE.md` (nessuna modifica in sospeso nel repo; la storia di git non si apre: il controllo delle aree la blocca, come nelle prove 88 e 96).
Prima di questo file ho guardato solo date, righe, valori vuoti e positivi dei dati: nessun rendimento di strategia calcolato.

## Dati (nessun rendimento)
* `SPY.csv` fino al 31/12/2024: 2.264 giorni di borsa dal 4/1/2016 (più dicembre 2015, non usato per i rendimenti). Settori Alpaca `_all` (XLY, XLI, XLB, XLP, XLV, XLU): 2.264 righe ciascuno dal 4/1/2016 al 31/12/2024, stesse date dello SPY, nessun vuoto, nessun prezzo <= 0, nessun doppione. IEF (`p28_yahoo_IEF.csv`): tutti i giorni dello SPY presenti. Contanti: `contanti_giornalieri` (DTB3). Nessun dato dal 2025, niente scaricato (Yahoo non è stato chiamato).
* I settori cominciano il 4/1/2016: nessun dato prima, quindi nessuna stagione parte prima.

## Ambiguità e come le ho chiuse (lettura più prudente)
1. **Partenza**: il 4/1/2016 si è in inverno; la posizione di prima è contanti, quindi si entra all'apertura del 4/1/2016 pagando i costi (la prima stagione d'inverno è gennaio-aprile 2016). Il 31/12/2024 si resta in posizione, nessuna uscita (nessun ordine dopo il 31/12/2024).
2. **Primo giorno di borsa del mese** = prima riga del mese in `SPY.csv`. Cambio: notte con la posizione vecchia (chiusura aggiustata di ieri → apertura aggiustata), giorno con la nuova (apertura → chiusura); apertura corretta = `Open` × AdjClose/Close per Yahoo; per Alpaca `_all` apertura e chiusura sono già sulla stessa base.
3. **Pesi uguali dentro il gruppo**: 1/3 per settore al momento del cambio, poi nessun ribilanciamento durante la stagione (le quote si spostano con i prezzi).
4. **V4 «in pari di dollari»**: 50% del conto lungo e 50% corto (esposizione totale 100%, nessuna leva); i contanti rendono sul conto intero (come una gamba finanziata); il prestito 0,3% l'anno sul valore corto, ogni giorno su 252. Ai due cambi si scambiano tutte e quattro le gambe (scambiato 2,0 del conto). Tipo E: la serie passata all'esame è spread + contanti, così l'esame toglie i contanti e giudica lo spread già netto di costi e prestito (nessuno sconto ulteriore dei contanti). Beta = regressione dei giorni dello spread sullo SPY oltre i contanti.
5. **Costi**: commissione 0,05% a mercato (lettura prudente, non limite) + scarto 0,01% su SPY e 0,02% su IEF e settori, per lato sul valore scambiato, solo ai cambi.
6. **Tipi**: V1, V2, V3, V5 e il controllo (lunghe, o fuori a contanti) = C0 (contanti tolti ogni giorno); V4 (in pari) = E, come sopra. Esame: `E.esame(x, spy_tenuto, contanti=c)`; SPY tenuto = AdjClose su AdjClose senza costi, stessi giorni.
7. **Sconto**: N = 9 (6 + le 3 famiglie vicine 20, 85, 86, una per famiglia); accanto N = 6 e N = 101 (tutte le prove fino alla 101). V = Sharpe oltre i contanti delle varianti 1-5 con `v_simmetrica`, giorni = min(giorni efficaci, giorni), come nella 96.
8. **«Ogni anno solare positivo»** = `anni_non_positivi` vuoto (somma oltre i contanti) per il 2016-2024.
9. **V6**: i 924 = tutte le scelte di 6 mesi su 12; ogni calendario: SPY nei mesi scelti, contanti negli altri; stesso motore, stessi costi, entrata/uscita all'apertura del primo giorno di borsa del mese in cui cambia lo stato, partenza da contanti il 4/1/2016. Rango della V1 = quota di calendari con Sharpe oltre i contanti strettamente più basso (pari = metà), accanto la posizione in classifica (1 = migliore). Nel 5% più alto = rango almeno 0,95. Il calendario della V1 è uno dei 924. Nessun seme.
10. **Stagioni una per una**: 4/1/2016-30/4/2016 (inverno parziale), 9 inverni interi o parziali dal 2016/17 al 2023/24 più novembre-dicembre 2024 parziale; le estati 2016-2024. Si riporta il composto oltre i contanti di ogni stagione per ogni variante e lo SPY; si dice quanti inverni sono completi.
11. **Prova 20 (correlazione)**: colonna `CAL|calendario=vigilia di festa|entrata=-5|uscita=5|strumento=SPY|segno=lungo` di `prova_020/risultati/serie_nette.csv.gz` (la lettura «5 giorni prima, 5 dopo le feste» dell'elenco); se manca, n.d. È solo un numero accanto.
12. **Registro**: `varianti.csv` con 6 righe (anche se fallite), in sola aggiunta, copia in `risultati/`; commit = HEAD con la nota «codice non ancora committato».
13. Il test sul 2025 in poi non si fa: tutti i caricamenti passano da `vault.controlla_serie`/`taglia`.
