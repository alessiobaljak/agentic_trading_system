# Prova 51: dopo una scossa della borsa americana, yen e franco si muovono in ritardo

Scritte il 2 gennaio 2027, prima di ogni calcolo. Nessun rendimento di valute guardato.

## Perché dovrebbe funzionare
Quando la borsa americana crolla di colpo, chi ha debiti in yen o franchi (comprati titoli e valute più rischiose con quei soldi) e chi deve coprirsi ricompra yen e franco; quando scatta in su fa il contrario. Non tutti lo fanno nello stesso minuto: comitati, limiti di rischio, coperture calcolate a fine periodo. Chi entra appena la scossa è nota vende a chi si copre tardi.
**Fonti**: Ranaldo e Söderlind, «Safe Haven Currencies», Review of Finance 2010 (documento di lavoro della Banca nazionale svizzera 2007-17, dati ad alta frequenza 1993-2006): yen e franco salgono quando la borsa americana scende, su orizzonti da poche ore a giorni. Lo studio mostra il legame, **non** il ritardo in minuti: il ritardo sfruttabile è l'idea da provare.
**Dato mai usato**: i minuti dell'indice americano di HistData (`SPXUSD`).

## Dati (controllati)
* Indice: `scarica_indice.py` di questa cartella (`minuti_indice(anno)`), file in `ricerca/dati/p051/tmp/`, ora corretta con `scarica.ora_vera`. Tutti gli anni 2016-2024 ci sono; il minuto più agitato della mattina è 9:30-9:40 di New York dal 2016 al 2021 e le 8:30 o le 10:00 dal 2022 (dati economici): orologio giusto (`controllo_indice.csv`). Giorni con la seduta quasi piena (almeno 300 minuti su 390): 248-251 l'anno, 229 nel 2017, **140 nel 2023** (buchi noti della fonte). Non confrontato con una seconda fonte.
* Valute: minuti HistData 2016-2024, prezzo di vendita.

## Gruppo di coppie (deciso prima)
* **Gruppo che decide**, 12 coppie: USDJPY, EURJPY, GBPJPY, AUDJPY, NZDJPY, CADJPY, USDCHF, EURCHF, GBPCHF, AUDCHF, NZDCHF, CADCHF.
* Altre letture, che non decidono: SGDJPY, ZARJPY, CHFJPY (in CHFJPY si tratta lo yen come il rifugio più forte: scelta nostra); tutte le 15; ogni coppia da sola (passa solo contando nella probabilità gli Sharpe di tutte le 15).
* Le altre 33 coppie non hanno né yen né franco: la regola non dà un verso e non si calcolano.

## Il segnale (solo dall'indice)
1. Blocchi di 15 minuti dalle 9:30 alle 15:00 di New York (22 blocchi: 9:30-9:45 ... 14:45-15:00). Un blocco vale con almeno 12 minuti presenti.
2. Mossa del blocco: chiusura dell'ultimo minuto diviso apertura del primo, meno 1.
3. Tipico: mediana del valore assoluto della mossa dello **stesso** blocco nei 20 giorni di borsa precedenti (almeno 15 presenti).
4. **Scossa**: valore assoluto almeno **4 volte** il tipico. Conta solo la prima scossa del giorno. I numeri 15 minuti, 20 giorni e 4 volte sono scelte nostre, fissate prima.
5. L'ora del segnale è la fine del blocco, T.

## Entrata e uscita
* Indice giù: si **vende** la coppia (si compra yen o franco). Indice su: si **compra** la coppia.
* Entrata a mercato all'apertura del minuto che comincia a T; se manca, al primo prezzo entro 5 minuti, altrimenti la coppia si salta.
* **Nessuna protezione e nessun obiettivo** (la fonte non ne ha): uscita solo a tempo. La perdita peggiore dentro l'operazione si misura minuto per minuto e si scrive.
* **A (fissata)**: tutte le coppie del gruppo, uscita a T + 60 minuti.
* **B**: come A, uscita alle 16:00 di New York.
* **C (solo le coppie in ritardo)**: entra solo la coppia che nel blocco della scossa si è mossa nel verso atteso **meno della mediana** del valore assoluto delle sue mosse nello stesso blocco nei 20 giorni precedenti (anche se si è mossa al contrario). Servono almeno 12 minuti della coppia nel blocco. Uscita a T + 60 minuti.
* Uscita mancante: primo prezzo dopo; se si passano le 17:00 di New York si conta la notte.

## Quote, leva, spese
* Ogni posizione vale **0,25 volte il conto**: 12 coppie, leva massima 3. È in pratica una scommessa sola: fino a 1,5 volte il conto sullo yen e 1,5 sul franco. Lettura delle 15: 0,2 ciascuna; coppia da sola: 1 volta.
* Conto 10.000 $.
* Spese: `spese.differenza` una volta per giro, all'ora in cui si compra; `spese.scarto` a ogni ordine; differenza del mercato e scarto **per 3** nei 5 minuti dalle 10:00 e dalle 14:00 di New York (ci cadono le entrate dopo i blocchi che finiscono lì) e attorno alle riunioni di `banche_centrali.csv`. Interessi: nessuna notte, salvo buchi.

## Conteggi (2016-2024, `conta.py`, `conteggio_scosse.csv`)
Giorni con una scossa: 103, 103, 120, 109, 125, 126, 139, 72 (2023), 148; in giù fra il 46% e il 65%. Mossa mediana dell'indice nel blocco: da 0,18% a 0,45%. Spesa media di un giro nel gruppo, alle 12 di New York circa: 0,024%.

## Il conto a mente
Circa 115 giorni l'anno, 12 coppie, 3 volte il conto per giorno: le spese valgono circa **8% del conto l'anno**. La fonte non misura il guadagno in ritardo. Ipotesi nostra: se dopo la scossa le coppie fanno ancora un decimo della mossa dell'indice (circa 0,03%), restano circa +2% l'anno; con 0,05% circa +9%.
**Come può chiudere in guadagno ogni anno**: ci sono più di 100 casi l'anno, nei due versi; serve che il ritardo esista sia quando la borsa scende sia quando sale, e superi 0,024% in media. Probabilità che passi: bassa, circa 10% (giudizio nostro).

## L'esame
Sul 2016-2024, versione A, gruppo delle 12, serie giornaliera su `calendario()` (`ricerca/esame.py`): guadagno netto positivo dopo tutte le spese; **nessun anno in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando solo le tre versioni di questa prova.
Accanto, senza decidere: mesi in guadagno su 100; risultato per verso (borsa giù, borsa su) e per yen e franco; perdita peggiore dentro il giorno; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024, e il 15 gennaio 2015 a parte (spese di gennaio 2016); conto con la differenza doppia; scosse e operazioni saltate per anno.

## Cosa deve succedere nel 2025-2026
Stesso codice, versione A (indice scaricato solo dopo l'apertura): guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte. Tutti e tre.

## Cosa la farebbe fallire
Le valute si muovono insieme all'indice e dopo T non resta niente; guadagno sotto la spesa; funziona solo in un anno di crisi; guadagno solo dal verso in giù con perdita nell'altro che porta un anno in rosso.
