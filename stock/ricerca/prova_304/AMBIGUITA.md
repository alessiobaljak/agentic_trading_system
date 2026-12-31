# Prova 304: ambiguità chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 15:42 UTC, prima di aver scaricato o letto un prezzo e prima di ogni rendimento.

## Letture scelte (la più ovvia)
1. **Trimestri solari** (coincidono con quelli del bilancio dello Stato). Un trimestre è usabile se la sua fine più 6 mesi cade prima del giorno del segnale. Servono 2013T3-2024T1.
2. **Impegni** = importo netto delle operazioni del trimestre (può essere negativo), contratti di tipo A, B, C, D.
3. Una società che in un trimestre non è fra i primi 2.000 destinatari conta **zero** per quel trimestre (limite: l'importo sotto la soglia non si vede).
4. **Ricavi degli ultimi quattro trimestri**: dai bilanci accettati prima del giorno del segnale: ultimo esercizio intero, più l'anno in corso fino all'ultimo bilancio, meno lo stesso pezzo dell'anno prima; se manca un pezzo, l'ultimo esercizio intero. Scartati se la fine del periodo ha più di 18 mesi o i ricavi non sono positivi.
5. **Fra le 2.000 più scambiate**: media dei dollari scambiati nelle 63 sedute fino al giorno prima del segnale (almeno 20 sedute); prezzo grezzo almeno 5 $ alla chiusura del giorno prima (l'ordine d'asta va mandato prima della chiusura). Fondi, quote e azioni privilegiate esclusi.
6. **Società quotata** per la soglia delle 100: ha una serie di prezzi (`legame_serie.parquet`) nel giorno in cui il trimestre diventa usabile, e impegni positivi nel trimestre. La soglia vale per **ogni** trimestre.
7. **Legame per nome**: maiuscole, senza punteggiatura, «&» uguale ad «AND», senza «THE» iniziale, senza i soli suffissi legali in fondo (INC, CORP, CO, LLC, LP, LTD, PLC e simili; «HOLDINGS» e «GROUP» restano) e senza le sigle di Stato della SEC. Nomi della SEC: tutti quelli con cui la società ha depositato un bilancio (`dati/conti/`, 2009-2024).
8. Se lo stesso nome è di due società, vale quella con la serie di prezzi nel giorno del segnale; se sono due, quella che ha usato il nome più di recente.
9. **Corrispondenze scritte a mano** (controllate e società acquisite): valgono dalla data dell'acquisizione e finiscono alla data della cessione, per data del segnale.
10. **Ultimo giro** (dicembre 2024): l'uscita del giro dopo cade nel 2025, quindi si chiude all'asta del 31 dicembre 2024.
11. **Primo giro**: primo giorno di borsa di marzo 2016 (i prezzi partono da gennaio 2016).
12. Più serie della stessa società: conta una sola, la più scambiata.
13. **Controllo dei 40 legami**: 40 coppie (destinatario, società) distinte prese a caso con seme 304 fra quelle di `legami.csv`; le giudico io leggendo nomi e settore. Più di 2 sbagliate: ci si ferma.

## Aggiunte delle 17:20 UTC del 31 dicembre 2026: legami chiusi e scelte di esecuzione, prima di ogni rendimento
14. **legami.csv chiuso** alle 17:14 (impronta sha256 f3342f12...b7c), prima di leggere un prezzo per questa prova. 449 legami, 279 società; per trimestre da 104 a 129 società legate.
15. L'elenco a mano è stato scritto in due tempi (nomi senza legame del 2013-2018, poi del 2019-2024), tutti e due prima dei prezzi. Con la sola prima stesura sei trimestri fra 2021 e 2024 stavano fra 93 e 99, cioè sotto la soglia.
16. **Controllo dei 40**: 2 sbagliati (ENSCO INC privata legata a Ensco plc; Integrated Security Technologies legata a Oramed). Non sono più di 2: si continua. I due sono stati tolti (`legami_tolti.csv`).
17. **Azioni ordinarie**: esclusi fondi, note, privilegiate, warrant e unità (nome del titolo) e le società con codice di settore dei fondi (6722, 6726, 6221). Le ricevute di società estere restano. Senza società nel legame un titolo non entra nella classifica delle 2.000.
18. **Universo piccolo** (27-45 società per giro): V1 ne compra 25. V2 compra le 25 più alte e vende le 25 più basse come è scritto; un titolo che sta in tutte e due **si annulla** (un conto vero non può tenerlo lungo e corto insieme): le gambe effettive sono più piccole del 100%.
19. **Aste**: entrata e uscita al prezzo dell'asta di chiusura (Alpaca); se manca o è lontano oltre il 5% dalla chiusura grezza della barra, si usa la barra (3 casi). Fra un'asta e l'altra i giorni si valutano alle chiusure corrette (dividendi compresi). Titolo sparito: chiuso all'ultimo prezzo, contanti fino al giro dopo.
20. **Quote**: la quantità si calcola sul prezzo d'asta stesso (nella pratica si userebbe l'ultimo prezzo prima della chiusura: differenza trascurabile). Ogni giro si chiude tutto e si riapre (spese sull'intero giro).
21. **IWM e SPY**: chiusure corrette di Yahoo (`SPY.csv`, `yahoo_IWM.csv`); IWM venduto a quote intere.
22. **Margine**: controllo ogni giorno alla chiusura col margine di mantenimento di `stock/README.md`; sotto il minimo si chiude tutto a quella chiusura e si resta in contanti fino al giro dopo. Il margine iniziale delle regole americane (50% per notte) non è nella scheda: la V3 (300% di posizioni) lo supera; si calcola lo stesso e si segnala.
23. **Contanti**: il tasso dei buoni del Tesoro (`contanti.py`) si incassa solo sul conto non investito in azioni comprate, mai sul ricavato dei corti.
24. **Probabilità**: (a) Sharpe della strategia sopra quello dello SPY; (b) serie strategia meno SPY con lo sconto per 3 versioni. Per il confronto col criterio 1 conta il rendimento composto e la discesa del conto, senza togliere i contanti.
25. **Segnale rimescolato**: a ogni giro i valori del segnale si scambiano a caso fra le società dell'universo (V1: 25 a caso), 100 giri, seme 304.

## Dove sta ciascun costo (`conto.py`)
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna riga |
| Tassa SEC 20,60 $ per milione venduto | `spese()` sulle vendite |
| Tassa FINRA 0,000166 $ per azione, al massimo 8,30 $ | `spese()` sulle vendite |
| 0,0043 $ per azione per lato alle aste | `spese()` su ogni lato |
| Scarto di prezzo | zero: tutto passa dalle aste |
| Prestito dei corti 3% l'anno (e accanto zero) | ciclo giornaliero, giorni di calendario su 360 |
| Dividendi | dentro le chiusure corrette (chi è venduto li paga) |
| Interesse 6,75% su 360 giorni sui lunghi oltre il 100% | ciclo giornaliero; il ricavato dei corti non riduce il debito (accanto, compensato) |
| Margine e chiusura forzata | ciclo giornaliero |
| Adesione a operazioni volontarie (100 $) | non si aderisce a nessuna: zero |
| Corti difficili da prestare a lotti di 100 | non si sa quali fossero difficili sul passato: resta il 3% per tutti (limite) |
