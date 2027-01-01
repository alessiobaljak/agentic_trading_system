# Prova 334 — Letture delle regole, chiuse prima di ogni rendimento

Scritto il 1° gennaio 2027 alle 09:19 (ora universale), prima di ogni rendimento.

## Letture
1. **Universo**: a fine mese, per ogni serie con almeno 10 barre nel mese e una barra nell'ultima seduta: mediana degli scambi in dollari del mese, prezzo grezzo di fine mese almeno 5 $, società dal legame a quella data. Una sola serie per società (la più scambiata). Vale per il mese dopo; conta il mese del giorno di decisione (P−2).
2. **Fondi**: fuori dall'universo le serie con nome da fondo la cui società non ha mai pubblicato un 2.02. Fuori CBX, IGZ, ZBZX sempre e IBO fino al 2018. Fuori le barre con scambi zero.
3. **R**: accettato prima delle 16:00 di New York in un giorno di borsa = quel giorno, altrimenti la seduta dopo. Dopo un annuncio contato, quelli nei 40 giorni di calendario seguenti non contano.
4. **P**: ogni annuncio contato dà una previsione, prima seduta da R + 364 giorni (la finestra 320-410 è così rispettata da sé).
5. **Annullamento**: un 2.02 qualunque accettato dopo P − 45 giorni e prima delle 09:28 di New York di P−1 (quando si manda l'ordine).
6. **Soglie**: al giorno t = P−2 del candidato, i casi previsti e non annullati dell'universo con P−2 nelle 63 sedute precedenti (da t−63 a t−1). Servono almeno 200 casi.
7. **Segnale**: chiusure corrette (`correggi()` con le aperture); meno lo SPY totale da `SPY.csv` negli stessi giorni. Senza barra a P−5 o P−2 il caso non c'è.
8. **Regola 201**: «sceso di almeno il 10%» = chiusura di P−2 contro chiusura di P−3 (nel file non ci sono i minimi).
9. **Quota**: 5% del valore del conto alla chiusura di P−2... di fatto della chiusura precedente l'ordine (P−2). Azioni dal prezzo grezzo di P−2. Comprati: frazioni ammesse. Venduti: azioni intere per difetto; se zero, non si apre e il posto va al candidato dopo.
10. **Tetto 200%**: a ogni entrata il lato (comprato o venduto) non supera il 100% del conto; la posizione si riduce allo spazio che resta, e sotto l'1% del conto non si apre. Le uscite dello stesso giorno avvengono in chiusura, quindi alle 09:30 contano ancora.
11. **Priorità**: comprati dal segnale più basso, venduti dal più alto, giorno per giorno.
12. **Prezzi di entrata e uscita**: aste di Alpaca (grezze), portate al corretto con il rapporto chiusura corretta / grezza dello stesso giorno (così i dividendi si incassano o si pagano). Asta mancante o lontana più del 5% dalla barra: si riprova con il nome alla data del caso; se resta così si usa la barra con 0,05% di scarto, e si conta. Titolo senza barra il giorno dell'uscita: ultimo prezzo noto.
13. **Copertura**: dopo le entrate all'asta d'apertura e dopo le uscite all'asta di chiusura di SPY, solo nei giorni in cui qualcosa entra o esce.
14. **Interessi sui contanti**: buoni a 3 mesi (`contanti.py`) sul conto meno i comprati (SPY comprato compreso); il ricavato dei corti non rende. Debito 6,75%/360 sui comprati oltre il 100%.
15. **Prestito**: 3%/360 per notte di calendario sul valore venduto, SPY venduto compreso.
16. **Nessuna entrata** se P+2 è dopo il 31/12/2024.
17. **V2**: posti 501-2.000 con le stesse regole, soglie sui suoi casi, 0,05% di scarto per lato sui titoli (non sullo SPY).
18. **V3**: R al posto di P in tutto (segnale R−5..R−2, entrata R−1, uscita R+2), senza annullamento.
19. **Rimescolato**: per ogni giorno, fra i titoli oltre le soglie, si rimescola chi è comprato e chi venduto con gli stessi numeri; poi stesso conto (tetti, 201, priorità dal segnale più lontano da zero). 100 giri, seme 334.
20. **Probabilità**: la prima = Sharpe sopra quello dello SPY (`probabilita_di_battere_lo_spy`); la seconda = serie differenza (strategia meno SPY) con lo sconto per 3 versioni. Tutto oltre i contanti.
21. **«Senza i titoli non facili»**: non si vendono i simboli che in `titoli_alpaca.csv` non hanno `facile_prestito`, compresi quelli che non ci sono più.

## Dove sta ogni costo di `stock/README.md` (file `conto.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| 0,0043 $ per azione per lato (aste) | `commissione`, titoli e SPY, entrata e uscita |
| Tassa SEC 20,60 $ per milione venduto | `commissione`, sulle vendite |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | `commissione`, sulle vendite |
| Scarto nelle aste 0; 0,05% quando si usa la barra; V2 0,05% | `scarto` |
| Prestito 3% | ciclo dei giorni, voce `prestito` |
| Dividendi | dentro i prezzi corretti |
| Interessi sui contanti | voce `interessi` |
| Debito 6,75%/360, non compensato dai corti | voce `debito` |
| Margine dei corti e dei comprati | controllo a ogni chiusura, voce `sotto_margine` |
| Adesione a operazioni volontarie 100 $ | non applicabile: tenute di 4 sedute, nessuna adesione |
| Tetto 200% di notte | lettura 10 |
| Regola 201 | lettura 8 |
| Quote intere allo scoperto | lettura 9 |
