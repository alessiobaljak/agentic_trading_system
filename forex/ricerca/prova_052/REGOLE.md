# Prova 52: il cambio fissato ogni mattina dalla Cina guida dollaro australiano e neozelandese

Scritte il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento di valute guardato.

## Perché dovrebbe funzionare
Alle **9:15 di Pechino** la banca centrale cinese pubblica il cambio di riferimento dollaro-yuan del giorno, attorno al quale lo yuan può muoversi solo entro una fascia. Australia e Nuova Zelanda vendono soprattutto alla Cina. Un cambio fissato più debole del previsto è un avviso (domanda cinese più fiacca, o autorità che lasciano scendere lo yuan): chi lo legge tardi vende dollaro australiano e neozelandese nelle ore dopo. Il contrario quando è più forte del previsto.
**Fonti**: Cheung, Hui, Tsang, «The Renminbi central parity: an empirical investigation» (documento di lavoro, City University di Hong Kong, 2018): il cambio fissato dipende dal dollaro e dalla chiusura del giorno prima; McCauley e Shu, Banca dei regolamenti internazionali, documento 727 (legame fra il cambio fissato e le altre valute); bollettino della banca centrale australiana, dicembre 2016 (il dollaro australiano reagisce alle notizie cinesi). **Nessuno studio trovato** misura il ritardo dopo le 9:15: è l'idea da provare.

## Dati (controllati)
* `scarica_fixing.py` di questa cartella (`fixing()`): ente dei cambi cinese, `safe.gov.cn/AppStructured/hlw/RMBQuery.do`, gratuito, senza chiave; yuan per 100 dollari, diviso 100. Scaricato 2015-2024 (il 2015 solo come storia): 242-244 giorni l'anno; i buchi oltre 5 giorni sono le feste cinesi (`conteggio_fixing.csv`). I primi giorni del 2016 coincidono con `chinamoney.com.cn`, che poi ha risposto 403 e non si usa.
* Valute: minuti HistData, prezzo di vendita; per il 2015 (solo storia del segnale) i file 2013-2015 già scaricati.

## Gruppo di coppie (deciso prima)
* **Gruppo che decide**: AUDUSD e NZDUSD.
* Altre letture, che non decidono: le altre 10 con una sola fra AUD e NZD (AUDCAD, AUDCHF, AUDJPY, EURAUD, GBPAUD, EURNZD, GBPNZD, NZDCAD, NZDCHF, NZDJPY), nel verso che compra o vende il dollaro australiano o neozelandese; tutte le 12; ogni coppia da sola (passa solo contando nella probabilità gli Sharpe di tutte le 12).
* AUDNZD e le altre coppie non hanno un verso e non si calcolano.

## Il segnale
Per ogni giorno cinese t con cambio fissato:
* variazione `v = fixing(t) / fixing(t precedente) − 1`;
* movimento del dollaro `D` = media di: −ln EURUSD, −ln GBPUSD, ln USDJPY, ln USDCHF, ciascuno calcolato dalle **9:00 di Pechino (01:00 di Greenwich)** del giorno del fixing precedente alle 9:00 di Pechino di oggi (ultimo prezzo entro i 30 minuti prima; se manca a una valuta, media delle altre, almeno 3). Tutto è noto prima delle 9:15;
* **sorpresa** `s = v − (a + b × D)`, con `a` e `b` stimati ai minimi quadrati sui 250 giorni di fixing **precedenti** (almeno 120).
La variazione grezza ripete in gran parte il dollaro della notte, che le altre valute hanno già fatto: per questo la versione fissata usa la sorpresa (scelta nostra).
* `s > 0` o `v > 0` = yuan più debole: si **vende** il dollaro australiano o neozelandese. Negativo: si **compra**.

## Le versioni
* **A (fissata)**: si entra se `|s|` supera la mediana dei `|s|` dei 250 giorni precedenti (almeno 60). Entrata alle **9:20 di Pechino** (01:20 di Greenwich, la Cina non ha ora legale), uscita alle **16:30 di Pechino** (08:30 di Greenwich).
* **B (variazione grezza)**: come A con `v` al posto di `s` (soglia: mediana dei `|v|` dei 250 precedenti).
* **C (un'ora sola)**: segnale di A, uscita alle 10:20 di Pechino.

Entrata all'apertura del minuto delle 9:20; se manca, primo prezzo entro 5 minuti, altrimenti si salta. Uscita: primo prezzo dall'ora fissata; se si passano le 17:00 di New York si conta la notte. **Nessuna protezione e nessun obiettivo** (nessuna fonte ne dà): la perdita peggiore dentro l'operazione si misura minuto per minuto. Feste cinesi: niente fixing, niente operazione; al rientro `v` e `D` coprono tutti i giorni dall'ultimo fixing. In ora di New York l'entrata è la sera del giorno prima (20:20 o 21:20): fa parte del giorno di scambio t e non paga notte.

## Quote, leva, spese
* Gruppo: ogni posizione **1,5 volte il conto** (leva massima 3). Sono in pratica una scommessa sola. Lettura delle 12: 5/12 ciascuna; coppia da sola: 1 volta. Conto 10.000 $.
* Spese: `spese.differenza` una volta per giro, all'ora in cui si compra (le ore di Asia costano di più: la tabella lo contiene); `spese.scarto` a ogni ordine; per 3 attorno alle riunioni di `banche_centrali.csv` (Australia e Giappone cadono in queste ore). Interessi: nessuna notte, salvo buchi.

## Conteggi
Giorni con fixing nel 2016-2024: 2.188. `v` diversa da zero quasi sempre. Sopra la mediana (versione B), dal 2016 al 2024: 162, 93, 140, 85, 160, 109, 148, 79, 105 per anno. Versione A: circa 120 l'anno per costruzione (metà dei giorni); il numero vero va nei risultati. Spesa di un giro alle 9:20 di Pechino: AUDUSD 0,024%, NZDUSD 0,027%.

## Il conto a mente
Circa 120 giorni l'anno, 3 volte il conto per giorno, spesa 0,026%: le spese valgono circa **9% del conto l'anno**. Le fonti non danno un guadagno. Ipotesi nostra: con 0,05% medio nel verso atteso resterebbero circa +9% l'anno; con 0,02% si perde.
**Come può chiudere in guadagno ogni anno**: serve che ogni anno la sorpresa cinese continui a pesare dopo le 9:20, anche negli anni in cui le autorità tengono il cambio quasi fermo. Probabilità che passi: bassa, circa 5% (giudizio nostro).

## L'esame
Sul 2016-2024, versione A, AUDUSD e NZDUSD, serie giornaliera su `calendario()` (`ricerca/esame.py`): guadagno netto positivo dopo tutte le spese; **nessun anno in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando solo le tre versioni di questa prova.
Accanto, senza decidere: mesi in guadagno su 100; i due versi separati; perdita peggiore dentro il giorno; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è prima dell'inizio del segnale); conto con la differenza doppia.

## Cosa deve succedere nel 2025-2026
Stesso codice, versione A (cambio fissato 2025-2026 scaricato solo dopo l'apertura): guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte. Tutti e tre.

## Cosa la farebbe fallire
Dopo le 9:20 il prezzo ha già tutto; guadagno sotto la spesa delle ore di Asia; un anno in perdita; guadagno che viene solo da pochi giorni di agosto 2019 o di crisi.
