# Prova 70 — le azioni lotteria: comprate le azioni dell'S&P 500 senza salti nel mese, vendute allo scoperto quelle con i salti più grandi

Regole scritte il 6 dicembre 2026 **prima di qualsiasi calcolo** su questa idea, committate prima del programma. Nasce dalla domanda del
proprietario del 6 dicembre: «hai mai usato la volatilità come valore per capire se un'azione sale o scende e decidere che trade
aprire? Se no provala». È l'idea I113 di `REGISTRO.md`. Conta come **2 prove**: la strategia da sola e la miscela con lei. Valgono le
regole di `METODO.md`.

## Perché potrebbe funzionare

**Gli studi.**
* Bali, Cakici e Whitelaw, «Maxing out: stocks as lotteries and the cross-section of expected returns», *Journal of Financial
  Economics* 99 (2011). Le azioni con il **salto in su più grande del mese** (il miglior rendimento di un giorno) rendono meno nel mese
  dopo: dal 1962 al 2005, circa l'1% al mese fra le più e le meno «lotteria».
* Il motivo: molti comprano queste azioni come un biglietto della lotteria, per la piccola probabilità di un guadagno enorme, e le
  pagano troppo.
* Lo stesso studio mostra che il salto più grande spiega anche l'effetto della volatilità di ogni azione (Ang, Hodrick, Xing e Zhang,
  *Journal of Finance* 2006).

**Cosa porta di nuovo.** È la volatilità della singola azione usata per dire la direzione: chi ha saltato tanto scende, chi è stato
tranquillo sale. Tiene un lato comprato e uno venduto, quindi non scommette sul mercato.

## Sospetti, scritti prima

* **La prova 12 era bocciata.** Le 50 azioni meno nervose, solo comprate, hanno perso contro lo SPY: nel 2016-2024 hanno vinto le grandi
  aziende tecnologiche, che sono nervose.
* **Il lato venduto.** Qui le azioni nervose si vendono allo scoperto, ma sono anche quelle che si muovono di più con il mercato: in un
  decennio in salita il lato venduto perde più di quanto guadagna il comprato. Lo si legge con il beta.
* **Le grandi aziende.** Negli studi l'effetto è più forte nelle piccole aziende, poco scambiate. Nell'S&P 500 è più debole, come hanno
  mostrato le prove 24 (le vendite allo scoperto) e 31 (la redditività).
* **Famiglia vicina alla prova 12**: «la volatilità del singolo titolo». La prova 12 non ha mai aperto il periodo chiuso: si può usare.

## La regola (i numeri sono quelli dello studio e della prova 31, nessuno provato)

* **Titoli.** L'S&P 500 del giorno della decisione, come le prove 11, 12 e 31: composizione storica, cambi di simbolo, nessun
  sopravvissuto scelto dopo.
* **Il salto più grande (MAX).** Alla chiusura dell'ultimo giorno di borsa di ogni mese, per ogni titolo: il **più grande rendimento
  di un giorno** del mese che finisce.
  * I rendimenti sono quelli delle chiusure rettificate per dividendi, frazionamenti e scissioni, come la prova 12.
  * Servono almeno **15 rendimenti nel mese** e la barra del giorno della decisione; chi non li ha resta fuori.
* **La scelta.** Fra i titoli con il salto calcolabile:
  * **comprato il 20% con il salto più piccolo**, al massimo 50 (i più piccoli);
  * **venduto allo scoperto il 20% con il salto più grande**, al massimo 50 (i più grandi);
  * a pari valore, in ordine alfabetico;
  * con meno di 100 titoli calcolabili, quel mese si resta fuori.
* **Posizioni.**
  * 50% del conto nei comprati e 50% nei venduti, a pesi uguali.
  * Ordini a mercato all'apertura del primo giorno di borsa del mese dopo. Si tiene un mese, senza ribilanciare in mezzo.
  * Il limite di un conto con margine (2 volte il valore), come le prove 29 e 31: il simulatore esegue le vendite prima degli
    acquisti.
* **I titoli che spariscono** (fusioni, uscite dalla borsa) si chiudono come nella prova 31.
* **Periodo.** Decisioni dalla fine di gennaio 2016 alla fine di novembre 2024; rendimenti dal febbraio 2016 al 31 dicembre 2024,
  quando si chiude tutto pagando i costi d'uscita.

## I costi (fissati prima, come le prove 11, 24 e 31 sulle azioni dell'S&P 500)

* Metà dello scarto misurato dove c'è; altrimenti 5 punti base, più 2 di slittamento.
* Commissioni di Interactive Brokers «fisso».
* Prestito dei titoli venduti allo scoperto: **0,5% l'anno**, come la prova 31 (grandi aziende, facili da prendere a prestito).
* I contanti al tasso dei buoni del Tesoro, come le prove dalla 54.
* Versione con **tutti i costi raddoppiati**: il prestito all'1%.

## L'esame (uguale alle ultime prove, oltre i contanti)

**Da sola**, devono essere vere tutte:
1. Sharpe oltre i contanti, con i costi, più alto del tenere lo SPY sugli stessi giorni;
2. Sharpe corretto ≥ 0,80, con tutte le serie del conto;
3. Sharpe oltre i contanti con i costi doppi sopra zero;
4. almeno il 60% dei trimestri in guadagno oltre i contanti.

**Per entrare nella miscela**, devono essere vere tutte:
1. costi doppi sopra zero;
2. correlazione con la miscela della prova 25 sotto 0,3;
3. miscela nuova (tre quarti la miscela, un quarto lei) più alta della miscela e dello SPY;
4. t della parte almeno 1,3, anche senza marzo 2020;
5. 80% dei 2000 campionamenti.

Le funzioni sono quelle delle prove 59-67.

**Da leggere accanto (non cambiano l'esito):**
* le tre letture di `confronti.righe`;
* l'alfa contro lo SPY con il suo t, e il beta;
* il lato comprato e il lato venduto, ciascuno da solo, contro lo SPY;
* la differenza di guadagno del mese dopo fra il quinto con il salto più piccolo e quello con il salto più grande: tutti e cinque i
  quinti, ordinati, con il t;
* lo stesso con la media dei 5 salti più grandi del mese invece del salto più grande (lettura dello studio, non decide);
* anno per anno, il 2020 e il 2022 a parte;
* i settori più presenti in ciascun lato, se la composizione storica li ha;
* i costi pagati, il prestito compreso.

**Se passa uno dei due esami:** revisore separato, poi il periodo chiuso, dal 2 gennaio 2025 al 30 settembre 2026, una volta. È la
prima apertura della famiglia «la volatilità del singolo titolo».
