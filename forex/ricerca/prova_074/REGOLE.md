# Prova 074: la mattina di Tokyo dopo un crollo delle coppie con lo yen, si compra quello che i risparmiatori giapponesi sono costretti a vendere

Regole scritte il 2 gennaio 2027, prima di ogni calcolo di rendimento. Finora sui prezzi 2016-2024 si sono solo contati i casi e lette le differenze fra acquisto e vendita.

## Perché dovrebbe funzionare
* Fonte: Tomohiro Niimi, Banca del Giappone, «Recent Trends in Foreign Exchange (FX) Margin Trading in Japan», Bank of Japan Review 2016-E-5, agosto 2016, https://www.boj.or.jp/en/research/wps_rev/rev_2016/data/rev16e05.pdf
* I risparmiatori giapponesi sono in maggioranza venduti di yen e comprati di valute estere. Quando lo yen sale in fretta, la regola di chiusura obbligatoria (garanzia insufficiente) li fa vendere le valute estere contro yen, e questo accelera il movimento. Il rischio è più alto la mattina presto del lunedì e delle feste giapponesi, quando c'è poco mercato, e sulle valute con interesse alto.
* Esempio della fonte, 11 gennaio 2016: il rand contro yen scende di circa il 13% fra le 7:00 e le 7:30 di Tokyo e verso le 10:00 è tornato quasi dov'era.
* Chi paga: chi è chiuso di forza vende a qualunque prezzo. Noi compriamo quando la vendita forzata dovrebbe essere finita.
* **Perché contro la spinta e non con**: per andare con la spinta bisogna vendere prima delle chiusure, cioè all'apertura delle 6:00 o 7:00 di Tokyo, con la differenza fra i prezzi più larga del giorno e senza sapere se le chiusure ci saranno. La fonte mostra il ritorno entro le 10:00.
* **Limiti detti prima**: è un caso solo descritto, non uno studio con un guadagno medio. Molti intermediari giapponesi chiedono anche un versamento deciso una volta al giorno alle 17:00 di New York, con scadenza più avanti nella giornata: una parte delle chiusure può arrivare dopo le nostre ore e spingere ancora giù.

## Dati
* Prezzi a un minuto 2016-2024 di HistData, già scaricati (`forex/ricerca/dati.py`, `dati.minuti`, ora di Greenwich, prezzo di vendita). Niente altri dati. Anni prima del 2016: non servono (le prime 20 chiusure del 2016 non danno segnali).
* Spese: `forex/ricerca/spese.py` (`differenza`, `scarto`, `notte`). Regole comuni di `forex/README.md`.

## Gruppo di coppie (deciso prima)
**AUDJPY, NZDJPY, ZARJPY, USDJPY, GBPJPY, CADJPY** (le valute estere che i risparmiatori giapponesi tengono comprate). L'euro è fuori perché la fonte dice che contro l'euro tendono a essere venduti.
Si calcolano anche, senza che decidano: le altre coppie con lo yen (EURJPY, CHFJPY, SGDJPY) e tutte le altre delle 48 con la stessa identica regola (controllo: senza lo yen non c'è il meccanismo). Una coppia da sola passa solo contando nella probabilità tutte le 48.

## Il segnale
Tutto per ogni coppia, per ogni mattina di Tokyo **T** dal lunedì al venerdì, 2016-2024.
* **Giorno di scambio**: dalle 17:00 alle 17:00 di New York, data del giorno in cui finisce; valido se lun-ven e con almeno 60 minuti presenti.
* **Chiusura** di un giorno di scambio: la chiusura dell'ultimo minuto presente **esclusa** la fascia 16:55-17:00 di New York, portata a prezzo di mezzo: `prezzo × (1 + differenza/2)`, differenza di quel minuto.
* **Riferimento**: la **penultima** chiusura di giorno di scambio già finita (alle 17:00 di New York) prima delle 8:00 di Tokyo di T. Per il lunedì di Tokyo è quindi la chiusura di giovedì: dentro ci sono il venerdì e le prime ore della nuova settimana.
* **Sigma**: deviazione standard (di campione) degli ultimi 20 rendimenti fra chiusure consecutive, l'ultimo dei quali finisce al riferimento.
* **Prezzo di adesso**: la chiusura dell'ultimo minuto che **comincia prima** delle 8:00 di Tokyo (noto alle 8:00), a prezzo di mezzo. Deve essere cominciato non più di 6 minuti prima delle 8:00, altrimenti quella mattina la coppia non si guarda.
* **Crollo**: `prezzo di adesso / riferimento − 1 ≤ −2 × sigma`.
Tokyo non ha ora legale (ora di Greenwich più 9): le 8:00 di Tokyo sono le 19:00 di New York d'estate e le 18:00 d'inverno, fuori dalla fascia 16:55-18:00.

## Entrata, uscita, quote
* **Entrata**: si compra a mercato al primo prezzo dalle 8:00 di Tokyo (apertura del minuto); se non c'è entro 5 minuti non si entra. Si paga `prezzo × (1 + differenza) × (1 + scarto)`.
* **Uscita**: si vende a mercato al primo prezzo dalle **10:00 di Tokyo** (dopo il cambio di riferimento delle 9:55), meno lo scarto. Se manca, al primo prezzo dopo; se passano le 17:00 di New York si conta la notte.
* Nessuna protezione e nessun obiettivo. Nessuna notte nel caso normale.
* **Quota**: 0,5 volte il conto per coppia, quindi al massimo 3 volte con tutte e sei. Conto 10.000 $.
* Guadagno in dollari: convertito al cambio del momento dell'uscita. La serie dell'esame ha un numero per ogni giorno di `dati.calendario()`, attribuito al giorno di scambio in cui cade l'uscita; 0 nei giorni senza operazioni.
* Niente spesa per 3: le 8:00 e le 10:00 di Tokyo non sono nella lista delle notizie forti.

## Versioni (tre, la A è fissata)
| Versione | Soglia | Uscita (ora di Tokyo) |
|---|---|---|
| **A (fissata)** | 2 sigma | 10:00 |
| B | 2 sigma | 15:00 |
| C | 1,5 sigma | 10:00 |

## Casi contati (solo conteggio, nessun rendimento)
A: 535 operazioni sulle sei coppie in 275 mattine; per anno 2016-2024: 46, 58, 69, 72, 75, 46, 44, 43, 82; 134 di lunedì. C: 1.083 operazioni in 507 mattine.

## Il conto a mente
* Circa 60 operazioni l'anno × 0,5 del conto. Differenza alle 8:00 di Tokyo: USDJPY 0,014%, AUDJPY 0,02%, GBPJPY, CADJPY e NZDJPY 0,02-0,035%, ZARJPY 0,2-0,4%; media sul gruppo circa 0,06%. Nessun interesse.
* La fonte non dà un guadagno medio. **Ipotesi nostra**: rimbalzo lordo medio dello 0,15-0,30% in due ore dopo un crollo. Netto 0,09-0,24% × 60 × 0,5 = **circa 3-7% l'anno**.
* Come può chiudere in guadagno ogni anno: solo se il rimbalzo batte la spesa in quasi tutti gli anni, con circa 30 mattine indipendenti l'anno (le sei coppie si muovono insieme: è una scommessa sullo yen, non sei). Probabilità che passi l'esame: **circa 6 su 100**.
* La spesa del rand contro yen è la parte più fragile: nei crolli veri la differenza può essere molto più larga della tabella.

## Controlli sui dati, prima dei rendimenti (se uno fallisce ci si ferma)
1. Per ogni coppia del gruppo il «prezzo di adesso» esiste in almeno il **94%** dei giorni lun-ven di `pandas.bdate_range("2016-01-01","2024-12-31")` (contati prima: da 95% a 99%).
2. Il numero di segnali della versione A sul gruppo sta fra **520 e 550**.
3. Controllo a mano di tre operazioni scelte a caso: ora di Tokyo e di New York, riferimento, sigma, prezzi, differenza, scarto. Una deve essere di lunedì.

## Da riportare accanto (informa, non decide)
* Per coppia; solo lunedì e giorni dopo una festa giapponese (lì la fonte si aspetta di più) contro gli altri giorni; con la differenza doppia e, solo sull'entrata, per 3.
* La perdita peggiore dentro la mattina, minuto per minuto, con la quota del conto. I giorni 24 giugno 2016, 3 gennaio 2019, 9 marzo 2020 e 5 agosto 2024 (il 15 gennaio 2015 è fuori dai dati del giudizio).
* Quante volte il prezzo delle 8:00 è in una mattina con meno di 30 minuti presenti nell'ora precedente.

## Esame (2016-2024)
Sulla serie della versione fissata, sul gruppo: guadagno netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto da 3; probabilità che non sia fortuna da 0,80 contando le tre versioni di questa prova (`forex/ricerca/esame.py`).

## Cosa deve succedere nel 2025-2026 (solo se passa esame e revisore)
Stesso codice, versione A, dal 1° gennaio 2025 al 30 ottobre 2026: guadagno netto positivo, almeno 50 operazioni, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte.

## Cosa la fa fallire
Un anno in perdita; t sotto 3; il guadagno che sparisce con la differenza doppia; il guadagno fatto per oltre metà da meno di 5 mattine (scritto nel rapporto come fragilità, anche se passa).
