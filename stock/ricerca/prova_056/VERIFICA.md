# Prova 56: verifica delle regole (14 dicembre 2026, PRIMA di calcolare i rendimenti)

Letti: `REGOLE.md` (commit d18befc dato dal brief; il log di git per questa cartella è bloccato dal controllo dell'area, quindi non l'ho verificato io),
`dati_comuni.py`, `vault.py`, `prova_001/esame.py`, `prova_018/conto.py` e, come modello di calendario e di conto, la prova 53.
Dati scaricati con `scarica.py`: indice FRED USEPUINDXD (4.383 giorni di calendario, 01/01/2013-31/12/2024, nessun vuoto, passo sempre 1 giorno) e VIX
(Yahoo ^VIX, 3.040 giorni di borsa dal 03/12/2012 al 31/12/2024). Prima di scrivere questo file ho guardato solo date e conti di righe, mai rendimenti.
Nessun valore dopo il 31/12/2024.

Nessuna ambiguità cambia l'esito in modo ovvio. Le scelte che pesano, tutte letture mie dichiarate:

1. **Ritardo di pubblicazione (punto chiave).** Giorno di decisione D = venerdì; se il venerdì non è di borsa (date di `SPY.csv`), l'ultimo giorno di borsa prima.
   Il segnale usa solo giorni di calendario **fino al giorno prima di D** (il giovedì per il venerdì, il mercoledì per un giovedì di decisione): mai il dato
   del giorno D. Ordine all'asta di chiusura di D; il peso nuovo guadagna dal giorno di borsa dopo D; il rendimento del giorno D usa il peso vecchio.
   Posizione tenuta fino all'asta di chiusura del giorno di decisione seguente (cioè «venerdì dopo, o ultimo giorno aperto prima»): di fatto si cambia peso
   a ogni decisione, nessuna uscita fuori ordine (il peso nuovo prende il posto del vecchio nello stesso scambio).
2. **Media dell'indice `E5`**: media dei 5 giorni di calendario che finiscono nel giorno `c` = D − 1 (c compreso). Nessun valore mancante.
3. **`z`**: per un giorno `c`, i 156 valori di `log E5` negli stessi giorni della settimana, `c, c−7, ..., c−1.085` giorni (156 punti, `c` compreso, media e
   deviazione con ddof 1, solo giorni già noti). Così `z` è definito per ogni giorno di calendario (serve per la variante 5, dove il massimo degli ultimi
   20 giorni ha il suo `z` del giorno del massimo) e coincide con «ultime 156 settimane» per le decisioni del venerdì. `DZ4(c) = z(c) − z(c−28 giorni)`.
   Il primo `z` valido cade nel gennaio 2016 (storia da 2013): nessun peso mancante dal primo ordine.
4. **Variante 5**: `c` = D−1; massimo di `E5` sui 20 giorni di calendario `c−19..c`, preso nel giorno `s*` (se più giorni uguali, il più recente);
   `p = +1` se `E5(c) < 0,7 × massimo` e `z(s*) > +1`, altrimenti 0. Soglie `>`/`<` strette.
5. **Variante 8**: per ogni giorno `s` in uno dei 156 punti settimanali (come al punto 3) `V5(s)` = media delle chiusure del VIX negli stessi 5 giorni di
   calendario che finiscono in `s` (solo giorni di borsa; la media è delle chiusure presenti); retta `log E5 = a + b·log V5` per minimi quadrati sui 156
   punti che finiscono in `c`; `r(c)` = residuo di oggi; `zr = r(c) / (deviazione dei 156 residui, ddof 1)` (la media dei residui è 0). `p = 0` se `zr > +1` stretto.
   «Media sul giovedì» letta come la stessa finestra dei 5 giorni di `E5`. Il VIX del giorno c è noto alla chiusura di c, prima dell'ordine del giorno D.
6. **Soglie**: `z > +1` stretto per 1 e 2, `z < 0` stretto per 3 (z = 0 va nel ramo «altrimenti»), `DZ4 > +1` stretto per 4. Varianti 6 e 7 continue con clip.
7. **Costi**: 0,01% per lato (1 punto base) sul valore scambiato = |peso nuovo − peso derivato|, peso derivato = w(1+R)/(1+wR) come nelle prove 49 e 53;
   tassa SEC 0,00206% sul valore venduto (peso che scende, compreso il corto che aumenta); prestito del corto 0 (regola); nessun interesse sul contante.
   Nota: nella prova 53 il costo era 1,5 punti base; qui vale 1 punto base come scritto nelle regole.
8. **Rendimenti**: SPY `Adj Close` (dividendi compresi) chiusura-chiusura da `SPY.csv`. Periodo: primo ordine = primo venerdì dal 04/01/2016 (08/01/2016); la serie
   giornaliera comincia quel giorno; ultimo ordine il 27/12/2024, ultima posizione tenuta fino al 31/12/2024 senza uscita.
9. **Esame**: `prova_001/esame.py` (N = 1, 252 giorni, ritardi 20) con SPY sugli stessi giorni; probabilità con sconto N = 8 via `conto.sharpe_corretto` con
   giorni efficaci del t robusto e V = dispersione degli Sharpe delle 8 varianti senza quelle con |t| sopra 3 (se ne restano meno di 2, uso tutte e lo scrivo);
   il numero con N = 1 accanto, non ufficiale. «Ogni anno solare positivo»: media annua dei rendimenti giornalieri > 0 (accanto anche il composto).
   Battere lo SPY: probabilità ≥ 0,80 oppure (varianti con tratti fuori o corto, tutte) Sharpe più alto dello SPY; riporto le due cose separate.
10. **Accanto, senza giudicare**: beta sullo SPY, composto 2018, 2020, 2022, rendimento senza il 2020 e il 2022, numero di cambi, correlazione giornaliera con le prove 34,
    36, 49, 53 (tutte le loro serie nette) e con la serie «via quando il VIX9D supera il VIX» della prova 50 (colonna B3). Uso i file di risultati di quelle prove
    solo per le correlazioni, come chiedono le regole.
11. **VIX per la variante 8**: scaricato da Yahoo (`scarica.py`); `Close` (non corretto, per l'indice non ci sono dividendi).
12. **Limite del dato** (già dichiarato nelle regole): FRED serve il valore di oggi, non la prima pubblicazione; l'indice può essere stato ricalcolato dopo.
    Non verificabile qui. Il ritardo di un giorno scelto (dato fino al giorno prima) copre solo il ritardo di pubblicazione normale, non le revisioni.
13. **Registro**: `risultati/varianti.csv` in sola aggiunta, una riga per variante anche fallita, come la prova 53.

14. **Storia troppo corta all'inizio (trovata provando il codice, prima di ogni rendimento).** I dati partono dal 01/01/2013 come scritto nelle regole: il primo `z`
    c'è dal 7 gennaio 2016, ma `DZ4` (serve `z` quattro settimane prima) e `z` del giorno del massimo (variante 5) mancano per le prime 3 decisioni (8, 15 e 22
    gennaio 2016). Non cambio il dato scaricato (regole). Scelta: segnale non calcolabile = ramo «altrimenti» (variante 4: p = +1; variante 5: p = 0);
    le altre varianti non sono toccate. Dichiarato nei risultati con il numero di settimane.

Nessuna variante nuova proposta in questa fase.
