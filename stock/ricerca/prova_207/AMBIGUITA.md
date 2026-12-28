# Prova 207: punti non chiari e lettura scelta (scritti il 28/12/2026, prima di ogni rendimento)

Quando ci sono due letture si prende la più prudente.

1. **Conteggio degli eventi.** Il fallimento (voce 1.03) deve essere stato depositato nei 1.095 giorni prima, o nello stesso deposito o comunque non dopo l'8-K dell'uscita. Così tornano i numeri delle regole (106; 16, 13, 6, 15, 16, 15, 4, 7, 14). Ora di New York. La regola dei 730 giorni parte dall'ultimo evento tenuto.
2. **Simbolo nuovo.** Nei moduli da 5 giorni prima a 120 dopo si scartano i non simboli (NONE, NA) e i simboli di cinque lettere che finiscono per Q (fallita) o F (fuori borsa estera); fra gli altri il più frequente, a parità il più recente. I moduli depositati dopo l'ingresso servono solo a riconoscere il titolo, mai a sceglierlo. Il controllo 2 verifica.
3. **Quale serie di prezzi.** Alpaca, senza altre opzioni, legge il simbolo «a oggi»: un simbolo poi riusato darebbe la società sbagliata. Prima di ogni rendimento si confrontano la serie normale e quella letta alla data dell'evento, e se differiscono si usa quella che corrisponde al documento. Si scarica solo dal giorno dell'8-K al 31/12/2024.
4. **Seduta n.** La seduta 1 è la prima con data successiva al giorno di accettazione dell'8-K (New York). Si compra alla chiusura della seduta n.
5. **Operabile.** «Le sedute dopo l'uscita» sono le sedute da 1 a n−1 (il giorno d'ingresso non si usa: al momento dell'ordine non è finito). Le sedute senza scambi valgono zero nella mediana. Servono scambi in almeno tre quarti di quelle sedute, una barra il giorno d'ingresso e chiusura grezza del giorno d'ingresso di almeno 5 $ (quante cambierebbero con la chiusura del giorno prima si riporta).
6. **Titolo sparito.** Sparito = nessuna barra per almeno 10 sedute di fila (o fino alla fine). Si vende all'ultimo prezzo nella seduta dell'ultima barra; quello che il simbolo scambia dopo non si usa (può essere un'altra società). Accanto: meno 30% su quella vendita se la società non risulta comprata.
7. **Pesi.** Con n titoli aperti il peso voluto di ognuno è il minore fra 10% e 1/n; il resto in SPY. Nei giorni in cui entra o esce qualcuno si riportano al peso voluto i titoli che se ne scostano di oltre un quarto (del peso voluto); se i soldi non bastano per i nuovi, si riportano tutti. Niente debito. Fra un movimento e l'altro i pesi si muovono coi prezzi.
8. **Periodo dell'esame.** Comune a tutte le versioni: dalla seduta del primo ingresso di una qualsiasi versione al 31/12/2024. Gli anni della condizione 2 sono tutti quelli toccati, anche il primo parziale; «tre quarti» arrotondati per eccesso.
9. **Condizione 1 e 4.** «Battere lo SPY» = rendimento annuo più alto e discesa peggiore non superiore, per tutte e due.
10. **Condizione 3.** I due numeri come in `prova_190/prova.py`.
11. **Condizione 5.** «I 3 titoli migliori»: le 3 operazioni col guadagno più alto oltre lo SPY in percentuale, e anche le 3 col guadagno più alto in dollari; si tolgono, si rifà il conto, e devono restare positivi tutti e due.
12. **Rimescolati.** «Controvalore quel giorno»: per il titolo vero la mediana del punto 5; per i candidati la mediana delle 20 sedute prima del giorno d'ingresso (stessa grandezza, stesso giorno). Candidati: i titoli con i prezzi in casa (società dei moduli 3/4/5), prezzo di almeno 5 $ e mediana di almeno 1 milione, con una barra quel giorno; esclusi i titoli degli eventi. «Passare al massimo 10 volte» = tutte e 5 le condizioni; in ogni giro le 4 versioni si rifanno (servono allo sconto). Il 95° centile è sul rendimento annuo.
13. **IWM accanto.** Il resto del conto va in IWM e il confronto è IWM (stesse spese dello SPY).
14. **XOP.** Per le società di petrolio e gas (codice di settore SEC 1311, 1381, 1382, 1389, 2911): guadagno per operazione meno XOP sugli stessi giorni.
15. **Spese a 0,40%.** Cambiano solo le spese dei titoli.

## Aggiunte dopo aver scaricato i prezzi (ancora prima di ogni rendimento)

16. **Barre a volume zero.** Alpaca ripete l'ultimo prezzo con volume zero (anche per mesi, anche delle azioni vecchie). Una barra a volume zero vale come «nessuno scambio».
17. **Serie scelta (chiude il punto 3).** Si usa la lettura del simbolo a 120 giorni dall'evento (mai oltre il 31/12/2024); solo se è vuota, quella «a oggi». La lettura «a oggi» in vari casi non dà nulla o parte da un'altra società.
