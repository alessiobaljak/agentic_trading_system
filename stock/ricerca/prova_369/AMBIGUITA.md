# Prova 369: letture scelte, chiuse prima di ogni rendimento

Scritto il 2 gennaio 2027 alle 10:50 (ora universale). Nessun rendimento di regole, conto o titoli era stato calcolato: guardati solo i formati dei file, i nomi e le date.

## Dati
1. **Le azioni cominciano il 4 gennaio 2016** e la regola chiede 252 sedute di storia: nessun titolo è ammesso nel 2016. Si applica alla lettera: nel 2016 non si comprano azioni (nella A e nella C restano SPY o contanti) e nel 2017 la scelta con i due blocchi non trova niente in S (il blocco S 2016 è vuoto: nessuna regola ha 300 casi), quindi A e B non comprano neanche nel 2017. Non si allenta la regola.
2. "252 sedute di storia" = barre a volume sopra zero dello stesso spezzone di serie, quella del giorno compresa. Serie = colonna `col` del file (simbolo e spezzone).
3. Mediana degli scambi: le 60 barre prima del giorno del segnale (come `conta2.py`). Ordine dei 1.000 e delle prime 100 (per lo scarto): quella mediana.
4. I 31 titoli di `p272/giorni_mancanti.parquet` si aggiungono come serie a parte. Non hanno massimo e minimo: i mattoni che li usano sono falsi per loro. Volume corretto = volume grezzo per prezzo grezzo diviso corretto; scambi in dollari = volume grezzo per prezzo medio.
5. Elenco dei fondi tolti (in casa c'erano quasi solo società): SPCK, BST, KYN, ADX, TYG. Titoli di prova tolti: CBX, IGZ, ZBZX sempre, IBO fino al 2018. Gli altri nomi da fondo sono simboli riusati da società.
6. `correggi()` di `rettifiche.py` si applica alle serie dei simboli in elenco, con apertura, massimo, minimo e chiusura.
7. SPY da `SPY.csv` (apertura per chiusura corretta diviso chiusura); interessi da `contanti.contanti_giornalieri` (tasso del giorno prima diviso 252), lo stesso usato nell'esame. Le formule dei mattoni sono quelle di `conta2.py`, SPY compreso (ma preso da `SPY.csv`, che parte dal 1993).
8. Fondi prima del 2016: 30 serie; le barre prima del 1999 (paesi) servono solo a scaldare gli indicatori. Segnali dal 1999, uscite entro il 31/12/2015.

## Casi e scelta
9. Uscita h = chiusura della h-esima seduta di borsa contando quella d'entrata. Senza barra il giorno d'entrata il caso non esiste (ordine non eseguito). Senza barra il giorno d'uscita (sospeso o uscito dalla borsa) si esce all'ultima chiusura nota, con lo SPY al giorno previsto; nessun taglio in più.
10. "Casi chiusi prima di Y": segnale al più tardi h sedute prima della fine di Y-1.
11. "Eccesso netto medio positivo", "100 casi", "300 casi": media e conteggio sui casi. "100 giorni diversi" = giorni di segnale, solo in S.
12. Voto: media dei giorni (media dei casi di ogni giorno) divisa per l'errore di Newey-West con h ritardi, sui soli giorni con almeno un caso. Si prende in ordine di voto anche se il voto è negativo.
13. Jaccard: sui casi (titolo, giorno) del blocco del voto; si scarta se oltre 0,50. La stessa combinazione con due uscite ha gli stessi casi: ne resta una.
14. Stesso numero di regole vere: prima il titolo con mediana degli scambi più alta. Uscita = quella della regola vera col voto più alto.
15. C: le 20 regole scelte su F valgono per tutti gli anni (sono anche quelle di A e B nel 2016).

## Il conto
16. Posto = 5% del conto alla chiusura prima; mai azioni oltre il 100% del conto all'apertura. Un posto si libera alla chiusura e si riempie la mattina dopo.
17. Regime dello SPY: chiusura di t, si agisce dall'apertura di t+1. Lo SPY si sistema all'apertura (acquisti e cambio di regime) e alla chiusura (vendite di titoli in programma), con il regime della sera prima. Se non c'è niente da comprare, vendere o cambiare, non si tocca.
18. Copertura = valore delle azioni in mano diviso prezzo grezzo dello SPY, arrotondato alla quota intera più vicina. È anche la regola del riporto al peso: si rifà a ogni apertura e chiusura con movimenti.
19. Gli interessi si contano solo sui soldi liberi (conto meno azioni), mai sul ricavato dello scoperto.
20. Regola 201: se lo SPY ha chiuso a -10% o peggio, per il resto di quel giorno e il giorno dopo non si aumenta lo scoperto (ricoprire si può).

## Lettura ed esame
21. Segnale rimescolato: stessi giorni, stesso numero di entrate e stesse uscite della A; titoli a caso dall'universo di quel giorno, non già in mano, con barra il giorno dopo; seme 369.
22. "Serie differenza con lo sconto" = esame sulla differenza giornaliera fra versione e SPY, con gli Sharpe delle differenze delle tre versioni.

## Aggiunte delle 11:36, dopo i controlli e prima di leggere i risultati delle versioni
23. **Correzione di `correggi()` riferita all'inizio della serie.** Il primo controllo dello sguardo in avanti è fallito: lo strumento riscala i prezzi prima del giorno corretto, e l'arrotondamento cambiava qualche pareggio dei mattoni (al massimo 47 righe dell'universo, con regole diverse in alcuni anni). Lo strumento non è stato toccato: in `mattoni.py` la stessa correzione si esprime riscalando i prezzi da quel giorno in poi. I rapporti fra prezzi sono gli stessi. Dopo la modifica il controllo dà zero differenze in tutti i 10 tagli; le 20 regole di ogni anno sono le stesse, con l'ordine cambiato nel 2019, 2020 e 2022.
24. Per la memoria (richiesta di chi coordina): un programma alla volta, limite di 3 GB scritto in `mattoni.py`, blocchi costruiti da `prepara.py` in un processo a parte. Non cambia nessun conto.
25. Visto prima dei risultati, per forza: il controllo 2 stampa il valore del conto in due giornate (15/2/2022 e 17/1/2023). Nessuna scelta è cambiata dopo averlo visto.

26. Aggiunta delle 11:39, dopo il primo calcolo: mancava l'interesse del 6,75% (su 360 giorni) sul comprato oltre il 100% del conto, quando le azioni salgono sopra il conto. Messo in `conto.py` (`simula`, inizio di ogni giorno). Cambia circa 1 $ per versione, nessun esito.

## Dove sta ogni costo di `stock/README.md` (file `conto.py`)
| Costo | Dove |
|---|---|
| Commissione zero | nessuna riga |
| Scarto 0,02% (SPY e prime 100) e 0,05% | `conto.py`, funzione `simula`, prezzo d'acquisto e di vendita |
| Tassa SEC 20,60 $ per milione, tassa FINRA 0,000166 per azione (max 8,30), registro 0,000003 | `simula`, funzione `tasse` |
| Prestito SPY 3% l'anno (giorni di calendario / 360) | `simula`, inizio di ogni giorno; accanto 0 e 15% |
| Dividendi pagati sullo scoperto e incassati sul comprato | dentro i prezzi corretti (rendimento totale) |
| Quote intere allo scoperto | `simula`, funzione `copri` |
| Debito oltre il 100% (6,75%) | mai: acquisti limitati al 100% |
| Margine | comprati al più 100% e scoperto pari: margine minimo 55% del conto, chiusure forzate impossibili; si scrive il massimo toccato |
| Adesioni a operazioni volontarie (100 $) | nessuna adesione |
| Regola 201 | punto 20 |
| Barre a volume zero, `correggi()`, titoli di prova | `mattoni.py` |
