# Prova 65: verifica delle regole (15 dicembre 2026, PRIMA di calcolare i rendimenti)

Letti: `REGOLE.md` (commit 386da2f dato dal brief; il log di git per questa cartella e' bloccato dal controllo dell'area, quindi non l'ho verificato io), `vault.py`, `dati_comuni.py`,
`prova_001/esame.py`, `prova_018/conto.py`, la prova 61 (`prova.py`, `VERIFICA.md`) come modello e la 62 per il numero N. Dati scaricati con `scarica.py` (Yahoo con agente «Mozilla/5.0»,
una richiesta per fondo, prezzi con `AdjClose` corretto per i dividendi; FRED DFF e DTB3) e controllati in `risultati/controllo_dati.md`: solo date, conti di righe e salti di prezzo; nessun rendimento della strategia.
Conti di righe: SPLV e SPHB dal 2011-05-05 (3.437 giorni; le regole dicevano giugno 2011 perche' guardavano il grafico mensile), USMV dal 2011-10-20, MTUM e VLUE dal 2013-04-18, QUAL dal 2013-07-18.
Nessun giorno mancante rispetto al calendario dello SPY, nessun prezzo vuoto o non positivo. DTB3 ha 151 giorni vuoti (feste): si porta avanti l'ultimo valore.

## Letture mie (dichiarate)
1. **Tempi.** Per il fine mese `t` (ultima seduta del mese nel calendario dello SPY) si usano solo righe fino a `t` compreso (chiusura di `t`), cioe' fino al giorno prima dell'ordine; l'ordine e' eseguito all'apertura della seduta dopo `t`.
   Il beta e' la covarianza fratto la varianza dei 252 rendimenti giornalieri corretti che finiscono in `t` (nessuna riga dopo `t`; se manca un rendimento nella finestra il segnale manca), tagliato fra 0,3 e 2,0.
2. **Rendimento mensile `x_i`.** «su `L` mesi» = dalla chiusura dell'ultimo giorno di borsa di `t-L` mesi alla chiusura di `t`, prezzi corretti: `R_i - β_i(t) · R_SPY` sugli stessi due estremi (non apertura-apertura: e' solo il segnale).
3. **Pesi come frazioni del capitale 1.** Gamba A: lungo SPLV +1, corto SPHB `-β_SPLV/β_SPHB` (variante 1) o `-1` (variante 2). Gamba B, variante 3 e 4: ogni fondo `±0,2` (somma lorda dei fondi 1,0); `x_i = 0` esatto = nessuna posizione. Variante 5: i 2 con `x` piu' alto `+0,5`,
   i 2 piu' basso `-0,5`, il quinto 0 (parita' risolte in ordine stabile). **Copertura:** peso SPY `= -Σ w_i β_i` (il «per la somma» delle regole, segno opposto all'esposizione): tutta la gamba ha beta zero per costruzione. La copertura e' in piu' dei fondi
   (il «100% lordo» e' dei fondi).
4. **Quando partono le varianti.** La 1 e la 2 con 252 rendimenti di SPLV e SPHB (dal 4 maggio 2012; la 2 parte con la 1 per avere lo stesso inizio). Le 3, 4 e 5 solo quando **tutti e 5 i fondi** hanno beta e `x` (il piu' tardi e' QUAL, dal luglio 2014
   + `L` mesi), cosi' il paniere e' sempre completo. La 6 parte quando partono sia la 1 sia la 3. Il giudizio e' sul **2016-2024** (primo ordine: il 31/12/2015, effettivo il 4/1/2016); prima del 2016 il conto serve solo per portare le posizioni (la banda dipende dal percorso).
5. **Banda.** Per ogni strumento (fondi e SPY), a ogni fine mese il peso cambia al nuovo obiettivo solo se `|obiettivo - peso tenuto| >= 0,05`; altrimenti resta (cosi' anche un corto di SPHB per un piccolo cambio di beta non si tocca). Il peso tenuto e' trattato come frazione
   costante del capitale fra un ordine e l'altro (come nella prova 61: nessun costo per il «riallineamento» del giorno). Quindi la parita' di beta e' esatta solo agli ordini: fra un ordine e l'altro e nelle bande si allontana di poco; lo dico, non lo correggo.
6. **Costi.** Fondi: 0,05% per lato su `|Δpeso|`; SPY: 0,01% per lato; tassa SEC `0,00206%` (lo stesso valore della prova 62) sul **venduto** di ogni strumento (riduzione del peso, comprese le vendite allo scoperto nuove): le regole la scrivono accanto allo SPY,
   la applico a tutti per prudenza. **Prestito:** 0,5% l'anno sul valore dei corti tenuti (`p_prima` della chiusura precedente), fondi e anche SPY corto, per i giorni di calendario fra le due chiusure; non sui lunghi. Nessun interesse sul ricavato dei corti.
   Dividendi: lunghi incassati e corti pagati dal prezzo corretto. **Contanti** = 1 meno la somma dei lunghi (se positiva), a DTB3 del giorno di calendario prima, dentro la serie netta. Se la somma dei lunghi supera 1 (puo' succedere se la copertura SPY e' lunga),
   la parte sopra 1 costa DFF (non scritto nelle regole: lo dichiaro e riporto quanti giorni e quanto). Lo Sharpe e' sui rendimenti netti senza sottrarre il tasso privo di rischio (come le prove 54-62).
7. **Il confronto «gamba lunga comprata e tenuta».** Varianti 1 e 2: SPLV tenuto (rendimento corretto giornaliero). Varianti 3, 4 e 6 (per la 6: meta' SPLV, meta' paniere): il paniere dei 5 fondi, 20% ciascuno a quota costante, senza costi. Variante 5: i due fondi lunghi
   cosi' come li tiene il conto della variante 5 (50% ciascuno, nello stesso calendario e con la stessa banda, nessuna copertura e nessun costo). Confronto con probabilita' >= 0,80 **e** Sharpe piu' alto, calcolato con la stessa formula che `esame.py` usa per lo SPY.
   Accanto, senza giudicare: la probabilita' di battere lo SPY e i rendimenti di gamba lunga e SPY per anno.
8. **Esame.** `esame.py` sulla serie netta della variante (2016-2024): netto positivo, t robusto >= 3 (ritardi 20), **ogni anno solare con media netta positiva** (qui la serie non contiene lo SPY: l'esame e' applicabile per intero, a differenza della 61), probabilita'
   con sconto N >= 0,80, batte la gamba lunga come sopra. «Promettente» = tutte queste insieme. Accanto: 2018, 2020, 2022 composto, rotazione e costo per anno, quota di mesi con almeno una posizione, correlazione con lo SPY e con le varianti 1-3 della prova 11
   (serie `prova_011/risultati/serie_variante_*.csv`, sui giorni in comune).
9. **N dello sconto = 10.** «N = 6 + famiglie gia' contate»: le regole dicono che la famiglia e' nuova. Conto come famiglie vicine quelle che le regole stesse citano come vicine: prove 46 e 47 (segnali per titolo, tra cui beta e volatilita': due famiglie),
   11 (tendenza fra settori) e 28 (la griglia fra paesi e classi, contata come **una** famiglia): 6 + 4 = **10** come numero principale. Accanto, senza giudicare: N = 6 (solo questa prova) e N = 16 (le 10 famiglie della 28 al posto di una). Non c'e' un `asticella` per le azioni:
   lo sconto e' `prova_018/conto.py` (`sharpe_corretto`), con V = dispersione degli Sharpe netti dei gruppi per correlazione (`conto.gruppi`) delle 6 varianti senza i gruppi con |t semplice| sopra 3 (se ne restano meno di 2 uso i 6 Sharpe e lo scrivo).
10. **Variante 6** = media 50/50 giorno per giorno dei rendimenti netti delle varianti 1 e 3 (pesi fissi); rotazione e costo sono le medie degli stessi.
11. **Registro** `risultati/varianti.csv` in sola aggiunta, una riga per variante anche se fallita; colonne in `prova.py`. Nessun seme (nessun caso). Nessuna variante nuova eseguita.

Nessuna ambiguita' cambia un rendimento in modo ovvio; le due da vedere (N e tassa/prestito sullo SPY di copertura) sono dichiarate sopra.
