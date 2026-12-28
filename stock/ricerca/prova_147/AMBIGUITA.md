# Prova 147: ambiguità chiuse prima di ogni rendimento

Scritte il 28/12/2026 alle 20:00 UTC (orologio della macchina; l'aggiunta alle regole porta l'ora 20:15), prima di scaricare documenti e prezzi.

1. **Ricerca**: testo di EDGAR, le due frasi "rounded up" e "reverse stock split", moduli 8-K e 6-K (con le correzioni e gli allegati), file date 2016-2024, interrogata mese per mese.
2. **Che cos'è un evento**: una società (numero SEC) e un raggruppamento eseguito. Data di efficacia = primo giorno di scambio a prezzo raggruppato; data e rapporto si prendono dall'elenco delle operazioni di Alpaca (reverse_splits) e, se lì manca, dal testo. Proposte mai eseguite (nessuna riga di Alpaca e nessuna data nel testo) non sono eventi.
3. **Quali documenti valgono per un evento**: quelli con la clausola depositati nei 365 giorni di calendario prima dell'efficacia. Il primo raggruppamento dopo il deposito se li prende.
4. **«Almeno un giorno intero prima»**: data di deposito strettamente prima dell'ultimo giorno utile (depositato al più tardi la seduta prima). Si conta a parte quanti eventi cadrebbero con una seduta in più di anticipo, senza calcolarne il rendimento.
5. **Ultimo giorno utile** = la seduta (calendario dello SPY) prima dell'efficacia.
6. **«5ª seduta dopo»** = la 5ª seduta dopo il giorno di efficacia (efficacia = seduta 0); V4 la 10ª. Se quel giorno il titolo non scambia, prima apertura successiva con volume; se non scambia più nei dati, incasso zero.
7. **Periodo**: stessi eventi in tutte le versioni; entra solo chi ha la 10ª seduta entro il 31/12/2024.
8. **Gruppi**: si leggono solo i documenti depositati prima dell'ultimo giorno utile; fra documenti che si contraddicono vale il più recente. «Depositari» (participant level, DTC level) = scartato; «beneficial owner/holder» vicino alla clausola = gruppo «titolare effettivo»; altrimenti «non dice». «Cash in lieu» al posto dell'arrotondamento = scartato.
9. **Fuori borsa**: titolo senza barre di borsa all'ultimo giorno utile con testo o elenco Alpaca che lo danno fuori borsa = scartato, non conta fra i «senza prezzo». Il limite del 20% si applica a: senza prezzo / (tenuti dal testo meno fuori borsa).
10. **Costi**: 2% sul prezzo pagato e 2% sull'incassato. Nessuna tassa in più (inclusa nel 2%).
11. **V5**: numero SEC dispari = si riceve 1/N di azione venduta allo stesso prezzo della vendita (con lo stesso 2%).
12. **V3**: chiusura grezza dell'ultimo giorno utile × N almeno 5 $.
13. **Conto**: SPY (con dividendi) sempre al 100% del conto del giorno (V1, V3, V4, V5) pagando 0,02% solo all'ingresso; le quote degli eventi si comprano oltre, a debito al 6,75% su 360 giorni, e si valutano ogni giorno alla chiusura. V2: contanti al tasso dei buoni a 3 mesi più gli eventi.
14. **«Punti l'anno sopra lo SPY»** (la misura della lettura): media dei dollari l'anno guadagnati dagli eventi, netti, 2016-2024, divisa per il conto iniziale (100 $ su 10.000 $ = 1 punto). Accanto, la differenza di rendimento annuo composto.
15. **Esame**: sugli stessi 9 anni, n_versioni=5, confronto SPY, contanti di `ricerca/contanti.py`.
17. Secondo controllo (seme 1470), 50 casi nuovi: 4 o 5 errori su 50 (rapporto letto male e clausola di un raggruppamento precedente: 2; data presa dal giorno legale invece del primo di scambio: 1; clausola di fusione: 1; 1 dubbio), cioè 90-92% giusti: passa. Dopo il controllo un solo ritocco (altre parole delle fusioni), poi il lettore è fermo (28/12/2026 20:37 UTC, nessun rendimento).
18. **Controllo del salto nei prezzi** (scritto prima di leggere i prezzi): giorno vero del raggruppamento = primo giorno fra efficacia-5 ed efficacia+5 sedute in cui apertura o chiusura, divisa per la chiusura prima, è almeno il minore fra radice di N e 1+0,35·(N-1). Salto non visto, o visto prima o nell'ultimo giorno utile = dato sbagliato, conta fra i «senza prezzo». I prezzi si chiedono con asof = ultimo giorno utile; se non c'è barra quel giorno, senza asof.
