# Prova 274: letture scelte

## Chiuse il 31 dicembre 2026 alle 02:51 UTC, prima di ogni rendimento (nessun prezzo di portafoglio calcolato)

### Segnale
1. Bilancio annuale = moduli 10-K, 10-K405, 10-KT, 20-F, 40-F (non le correzioni «/A»); per ogni società e data di bilancio conta il primo di questi depositi.
2. Valore = primo deposito di ogni (società, voce, data, durata), solo se depositato entro il giorno del bilancio che dà il segnale; solo dollari, solo consolidato; durata annuale = 4 trimestri, attivo = 0 trimestri.
3. Anno prima = data di bilancio meno un anno, tolleranza 20 giorni (come nella prova 273).
4. Spesa di ricerca: `ResearchAndDevelopmentExpense`, in mancanza la voce «escluse le ricerche comprate». Se una delle due voci c'è per tutti e due gli anni si usa quella (prima la principale), per non confrontare definizioni diverse.
5. Attivo = attivo alla data di bilancio (non la media). Ricavi nell'ordine scritto. «Cresciuta del 5% in proporzione» = (spesa/attivo)/(spesa/attivo dell'anno prima) >= 1,05.
6. «Ricavi almeno 25 milioni» = quelli del bilancio che dà il segnale. «Depositato prima» = giorno `filed` strettamente prima dell'ultima seduta del mese.

### Universo e portafoglio
7. Universo controllato a ogni fine mese (come nella prova 273): fondi esclusi per nome (la regola di `dati_comuni.py`), poi le 2.500 serie con la media in dollari più alta sulle ultime 63 sedute (63 barre richieste), chiusura grezza almeno 5 $.
8. Tenuta: il primo acquisto di un segnale è il primo fine mese di calendario dopo il deposito (anche prima del 2016: così i bilanci dal 2013 contano per V2, come scritto); dura 12 fine mese (36 per V2), quello compreso. A ogni fine mese la società si tiene solo se è nell'universo quel mese. Un segnale nuovo ha la sua tenuta: la società resta se almeno un segnale è vivo. Un bilancio successivo non «in aumento» non fa uscire. (Corretta alle 03:05 UTC, prima di ogni rendimento: la prima stesura contava dal primo mese nell'universo e lasciava vuoti i bilanci 2013-2014 di V2.)
9. Nome vecchio e nuovo e classi di azioni: una sola volta per società (numero SEC di `legame.attacca()`), la serie più scambiata quel mese. Serie senza società: fuori (si conta quante).
10. Periodo: primo fine mese con 63 barre = aprile 2016, primo acquisto il 2 maggio 2016; ultimo ribilancio a fine novembre 2024; serie fino al 31 dicembre 2024. V1 usa i bilanci depositati dal 2015, V2 dal 2013.
11. Meno di 30 società: ognuna pesa 1/30, il resto in SPY.
12. Segnale rimescolato: ogni fine mese, a caso (semi 0-99) lo stesso numero di società di V1 fra quelle dell'universo il cui ultimo bilancio annuale (depositato da non più di 456 giorni) ha spesa di ricerca sopra zero e ricavi almeno 25 milioni. Estrazione nuova ogni mese, alla lettera.
13. Passa il criterio 1 = rendimento composto sopra lo SPY e discesa peggiore non superiore.

### Prezzi
14. Barre di `dati/p176d_barre.parquet` (senza volume zero), buchi da `dati/p272/giorni_mancanti.parquet` e, per le società con bilanci il cui simbolo del legame non è nel pannello, scarico da Alpaca (grezze e corrette).
15. Correzioni di `rettifiche.py` applicate solo dove il salto è ancora nella serie (nel pannello alcune sono già fatte: applicarle due volte sarebbe un errore).
16. Prezzo di acquisto e vendita: asta d'apertura di Alpaca, portata sulla serie corretta con il fattore corretta/grezza della barra del giorno; se manca o sta oltre il 5% dall'apertura della barra, si usa l'apertura della barra con scarto 0,05%.
17. Dividendi: prezzi corretti (reinvestiti nello stesso titolo, poi il peso si ribilancia a fine mese). SPY: `SPY.csv` (Yahoo, con dividendi).
18. Titolo che smette di avere barre: esce all'ultima chiusura, scarto 0,05%, soldi in contanti al tasso dei buoni fino al ribilancio.

### Controllo dei 20 segnali a caso (seme 274, prima di ogni rendimento; casi in `controllo_274.txt`)
Ricontrollati a mano sulle quattro soglie fra i segnali usati da V1. **Errori di dato: 1 su 20** (sotto il limite di 2, nessuna regola cambiata).
* Beam Therapeutics, bilancio 2021: la spesa di ricerca (387,1 milioni) contiene 155,0 milioni di ricerca comprata con un'acquisizione (conto economico del deposito, pagina R4: nessuna riga a parte). Senza, il rapporto spesa/attivo sarebbe sceso e il segnale non ci sarebbe. Resta dentro: le regole dicono di usare quella voce.
* Gli altri 19: valori uguali a quelli scritti nello stesso bilancio per i due anni (Meridian: 17,9 nel primo deposito contro 17,8 riscritto), nessun trimestre preso per anno, nessuna unità sbagliata.

### Dove sta ogni costo di `stock/README.md`
| Voce | Dove |
|---|---|
| Commissione Alpaca 0 | niente da togliere |
| Tassa SEC 20,60 $ per milione venduto | `prova.py`, su ogni vendita |
| FINRA 0,000166 $ per azione venduta, massimo 8,30 $ per ordine | `prova.py`, su ogni vendita (azioni vere: soldi/prezzo grezzo) |
| Registro degli scambi 0,000003 $ per azione, comprata o venduta | `prova.py` |
| 0,0043 $ per azione per lato (aste) | `prova.py`, ogni acquisto e vendita |
| Scarto | 0 nelle aste; 0,05% fuori asta (punti 16 e 18); 0,02% per lato sullo SPY usato come riempitivo |
| Contanti all'interesse dei buoni del Tesoro | `contanti.py` (FRED DTB3) |
| Vendite allo scoperto, prestito, margine, debito | non ci sono: solo comprato, pesi a somma 1 |
| Operazioni volontarie 100 $ | non si aderisce mai (il titolo si vende o esce al suo prezzo): non dovuta |
| Frazioni | ammesse (tutto comprato) |
