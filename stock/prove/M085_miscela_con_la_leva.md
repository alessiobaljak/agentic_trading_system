# Misura 85 — la miscela con la leva: quanto guadagnerebbe e quanto perderebbe con 1,25 e 1,5 volte il capitale

Regole scritte il 4 dicembre 2026 **prima di qualsiasi calcolo** (idea I85 di `REGISTRO.md`; l'autocritica del 4 dicembre approvata dal
proprietario: «la leva sulla miscela non l'ho mai provata»). È una **misura**, non una prova: la leva non cambia il segnale né lo
Sharpe (lo moltiplica e lo divide per lo stesso numero, meno il costo del prestito), quindi non aggiunge prove al conto e non rifà
l'esame. Serve a una decisione del proprietario: quanto capitale mettere dietro la miscela del demo.

## Perché

La miscela (prova 25, sul demo dal 12 novembre) sul 2016-2024 ha avuto lo Sharpe più alto del tenere lo SPY (1,08 contro 0,89) e meno
della metà della perdita massima (−14,6% contro −33,8%), ma ha guadagnato meno (+139% contro +219%) perché una parte del capitale sta
spesso in contanti (la regola prima della banca centrale è dentro solo pochi giorni l'anno). Con la leva si mette al lavoro più capitale:
se lo Sharpe regge, il guadagno sale e la perdita massima sale in proporzione.

**Sospetti scritti prima.**
* La leva moltiplica anche gli errori: lo Sharpe corretto della miscela è 0,05 (prova 25): non si sa se il vantaggio sia vero. La leva non
  lo rende più vero; rende più grande il risultato, nel bene e nel male.
* Il prestito costa: con il broker vero il tasso è più alto di quello dei buoni del Tesoro.
* La serie della prova 25 ha i contanti a zero (le prove prima della 54): la miscela vera, con i contanti al tasso, guadagnerebbe un po' di
  più; qui non si corregge (a sfavore).

## I dati

* La serie giornaliera della miscela con i costi: `prove/serie/P025_miscela.csv` (dal novembre 2016 al dicembre 2024).
* Lo SPY rettificato da Yahoo sugli stessi giorni (come la prova 54); il DTB3 di FRED. Nessun prezzo nel repository.

## La misura

* **La leva L**: 1 (la miscela com'è, per controllo), 1,25 e 1,5.
* **Il rendimento con la leva** di ogni giorno: L volte il rendimento della miscela, meno il prestito di (L − 1) volte il capitale per i
  giorni di calendario dalla chiusura prima, al tasso DTB3 del giorno prima più l'**1,5%** l'anno, diviso 360. Il prestito si paga ogni
  giorno su tutto (L − 1), anche quando la miscela non è tutta investita e il prestito non servirebbe: a sfavore.
* **Si calcola**, per ogni L e per lo SPY sugli stessi giorni: il guadagno totale e all'anno, la volatilità, lo Sharpe oltre i contanti,
  la perdita massima dal picco e quanto è durata, l'anno peggiore e il mese peggiore, gli anni in cui batte lo SPY, il 2020 e il 2022 a
  parte; e il valore di 100'000 dollari alla fine.
* **Da leggere accanto**: lo stesso con il prestito al 6% fisso (il tasso del demo di Alpaca è di questo ordine) e con la leva 2.
* Nessuna decisione qui: la scelta della leva e del capitale del demo è del proprietario (e ogni cambio al demo passa dal revisore).
