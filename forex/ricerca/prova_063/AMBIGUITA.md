# Prova 63: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 09:43 UTC, prima di scaricare il segnale e di calcolare qualunque rendimento. Regole: `/home/user/agentic_trading_system/forex/ricerca/prova_063/REGOLE.md` (impronta b2b0d5d4). Nessuna cambia la domanda.

## Segnale
1. «Ultimo cambio del mese» = ultima data presente nel file della Banca centrale europea in quel mese. 60 movimenti = 61 cambi di fine mese.
2. Il primo segnale usato è quello di fine dicembre 2015 (scambio il 4 gennaio 2016), l'ultimo quello di fine novembre 2024.
3. La corona danese e il dollaro di Hong Kong non sono nei gruppi A, B e C: il loro valore di prospettiva si calcola con la stessa formula solo per le coppie da sole. Dollaro americano = 0 anche lì.
4. A parità esatta si ordina per (valore, sigla della valuta).

## Entrata, uscita, quote
5. «10:30 di New York» = apertura del primo minuto che comincia alle 10:30 o dopo, entro le 17:00 di New York dello stesso giorno. Se non c'è, quella sola coppia passa al giorno di calendario dopo, stessa ora.
6. A ogni ribilanciamento ogni posizione torna a (quota) x conto, con il conto valutato alle 10:30 di quel giorno. Si scambia solo la differenza fra quantità nuova e vecchia. La quantità si calcola sul prezzo di vendita.
7. Fine periodo: tutto si chiude il 31 dicembre 2024 alle 10:30 di New York, spese comprese; niente notte quel giorno.
8. Guadagno in dollari: prezzo medio di carico; il guadagno realizzato si converte al cambio del momento della chiusura, quello aperto al cambio della sera (17:00 di New York).
9. Prezzo della sera mancante: ultimo noto.
10. Serie dell'esame: variazione del conto alle 17:00 di New York, un numero per ogni giorno di `calendario()`. Conto di partenza 10.000 $.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, per ora, mese e giorno | `spese.differenza` all'istante dell'ordine, solo sugli ordini di acquisto della coppia (chi ha venduto la paga quando ricompra) |
| Commissione 0,007% a giro | dentro `spese.differenza` |
| Allargamento 16:55-17:00 | dentro `spese.differenza` (a quell'ora non si scambia) |
| Scarto di ogni ordine a mercato | `spese.scarto` su acquisti e vendite |
| Per 3 con notizie forti (5 minuti) | indicatore in `motore.py` (ore fisse del README e `banche_centrali.csv`), passato a `spese.differenza`; anche lo scarto per 3. Alle 10:30 di New York non dovrebbe scattare: il conto degli ordini in finestra è scritto nei risultati |
| Interessi della notte e margine 0,75% / 2% / 4% | `spese.notte` sul valore della posizione alle 17:00, per ogni giorno di calendario in cui è aperta; notte tripla il mercoledì (giovedì per USDCAD e USDTRY) |
| Lira, 20 punti in più per chi la vende | accanto, per B e per le coppie da sole USDTRY ed EURTRY: 0,20/360 per notte sul valore, quando si è comprati sulla coppia |
| Singapore senza tasso ufficiale | già in `tassi.csv` |
| Interessi sui contanti fermi | non contati |
| Ordini in attesa, protezioni, obiettivi | non ce ne sono |

## Cose accanto, che non decidono
11. Differenza doppia = `spese.differenza` (commissione compresa) per 2.
12. 15 gennaio 2015: segnale di fine dicembre 2014, apertura il 2 gennaio 2015 alle 10:30, fino al 15 gennaio, conto nuovo di 10.000 $, senza interessi; per prima del 2016 `spese.differenza` usa il gennaio 2016.
13. Perdita dentro il giorno: minuto per minuto sui prezzi di chiusura di ogni minuto di tutte le posizioni insieme, contro il conto della sera prima.
14. Coppie da sole: le 48, posizione 1 volta il proprio conto, stesso verso e stesso calendario di C, ritoccata ogni mese. Probabilità con gli Sharpe di tutte le 48.
15. `serie_coppie_A.csv.gz` = contributo di ognuna delle nove coppie al netto di A (la somma è la serie di A); le 48 da sole vanno in `serie_coppie_sole.csv.gz`.
16. Quota da una sola valuta: il risultato di ogni coppia va alla valuta diversa dal dollaro; negli incroci metà a ciascuna delle due.
17. Anche «prima di marzo 2018 / da marzo 2018» si riporta, perché le regole lo nominano fra i modi di fallire.
18. Versioni nella probabilità: solo A, B, C. Differenza doppia e lira sono prove di tenuta, segnate in `varianti.csv` come «accanto».
