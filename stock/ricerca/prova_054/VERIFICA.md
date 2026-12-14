# Prova 54: verifica delle regole (14 dicembre 2026, PRIMA di calcolare i rendimenti)

Ho letto `REGOLE.md` (commit d18befc dato dal brief; il log di git è bloccato dal controllo dell'area, non verificato da me), `prova_001/esame.py`,
`prova_018/conto.py`, `vault.py`, `dati_comuni.py` e, come modello, la prova 53. Dati scaricati con `scarica.py` (Yahoo `BTC-USD`, solo righe fino
al 31/12/2024). Prima di scrivere questo file ho guardato solo la struttura del dato Bitcoin (date, buchi, scarto fra Close di un giorno e Open del
giorno dopo), mai un rendimento di SPY né di una variante.

Fatti sul dato: 3.288 giorni dal 01/01/2016 al 31/12/2024, nessun buco, nessun duplicato, nessun vuoto, ogni giorno della settimana 469-470 volte
(le regole dicono 3.289: la differenza è una riga in più dello scarico di prova, il 1° gennaio 2025, che il periodo chiuso taglia). Il Close del
giorno D coincide con l'Open del giorno D+1 (scarto mediano 0,02%, medio 0,06%): conferma che il Close è il prezzo alle 00:00 UTC del giorno dopo.

## Le letture che ho scelto (tutte dichiarate)
1. **Ora esatta del prezzo del Bitcoin (punto chiave).** `Close_BTC(giorno D)` = prezzo alle **00:00 UTC del giorno D+1**.
   - Close del venerdì = sabato 00:00 UTC = venerdì 19:00 New York (20:00 con l'ora legale): **dopo** la chiusura dello SPY (16:00), niente informazione futura.
   - Close della domenica = lunedì 00:00 UTC = domenica 19:00 New York (20:00 con ora legale): **dopo la domenica sera, prima dell'asta d'apertura del
     lunedì** (09:30 New York = 14:30 o 13:30 UTC). Fra le 00:00 UTC e l'apertura passano 13,5-14,5 ore: nessun prezzo di quelle ore si usa. Nessun dato
     posteriore all'istante dell'ordine (l'ordine è all'asta d'apertura, prezzo `Open` del lunedì).
   - Close del sabato (per RD) = domenica 00:00 UTC = sabato 19:00 New York.
   - Nella riga indicizzata col giorno D (UTC) il Close è dunque già il valore di D+1 a mezzanotte: per il lunedì M, domenica = riga del giorno M−1,
     sabato = riga M−2, venerdì = riga M−3 (venerdì di calendario). Testato.
2. **Venerdì festa**: la base è la riga di calendario M−3 anche se la borsa era chiusa (lo dice la regola); **lunedì festa**: si salta, l'R di quel fine settimana
   resta però nella storia per lo z (il fine settimana è accaduto ed è noto).
3. **Serie di R per lo z**: un valore per ogni fine settimana di calendario (venerdì→domenica) dal 01/01/2016, compresi quelli dei lunedì festa. `z(M)` = `R(M)` diviso
   la deviazione standard (ddof 1) degli ultimi 52 valori di R **che finiscono in M, M compreso** (R(M) è già noto all'ordine; come la 156 settimane della prova 53).
   Servono tutti i 52 valori, altrimenti non si decide (prima decisione con z: dicembre 2016/gennaio 2017).
4. **Uguaglianze e zeri**: `R > 0` stretto, il resto (anche R = 0) va nel ramo «altrimenti». Variante 3: `z > +1` e `z < −1` stretti. Variante 7: R e RD
   dello stesso segno stretto, altrimenti 0. Variante 4: `p = −1` se `R > 0` altrimenti `+1` (R = 0 → +1).
5. **Rendimento del lunedì** (varianti 1-5, 7-8): `Close / Open − 1` dello SPY nello stesso giorno (uguale a quello aggiustato, perché l'aggiustamento di un giorno
   moltiplica Open e Close per lo stesso fattore). Variante 6: `AdjOpen(giorno dopo) / AdjOpen(lunedì) − 1`, con `AdjOpen = Open × AdjClose/Close` (regola
   della prova 1), dove «giorno dopo» è il primo giorno di borsa dopo il lunedì (martedì; mercoledì se il martedì è chiuso). Il guadagno è assegnato alla data del lunedì (giorno
   dell'ordine). Unico caso con tenuta oltre le 24 ore; non si può contare due volte il martedì perché ogni lunedì ha la sua posizione e quelle non si sovrappongono.
6. **Costi**: 0,01% per lato (`0,0001 × |p|` all'ingresso e all'uscita) più tassa SEC `0,0000206 × |p|` sul lato che vende (uscita se lungo, ingresso se corto); prestito 0;
   `|p| ≤ 1`. La variante 5 (p frazionario) scala i costi con `|p|`: entra e esce ogni lunedì con quel peso. Costo e rendimento sono assegnati alla data del lunedì.
7. **Serie giornaliera**: tutti i giorni di borsa dello SPY dal primo lunedì con segnale al 31/12/2024; zero ovunque senza posizione. Le varianti senza z cominciano il 04/01/2016;
   quelle con z (3, 5) dal primo lunedì con 52 valori. Il confronto con lo SPY (comprato e tenuto, rendimento aggiustato close-close) è sugli stessi giorni, come la prova 53.
   «Anno non positivo» = media giornaliera netta dell'anno non maggiore di zero; un anno senza nessuna posizione si elenca a parte e non conta come negativo (come la 53).
8. **Esame**: `prova_001/esame.py` per Sharpe, t robusto, probabilità; sconto di `prova_018/conto.py` con **N = 8**, V = dispersione degli Sharpe delle 8 varianti senza quelle con |t| > 3
   (`v_simmetrica`, come 49 e 53). «Batte lo SPY» = probabilità almeno 0,80, oppure (varianti con corto o fuori, cioè tutte salvo nessuna) Sharpe più alto dello SPY (lettura della 53).
   La variante 4 (contrario) si giudica come le altre, senza trattamento speciale.
9. **Accanto, senza giudicare**: lordo e netto per anno; 2016-2019 contro 2020-2024; beta sullo SPY; rendimento medio dei lunedì dopo R < −5% (SPY apertura→chiusura, e della variante
   corrispondente); correlazione con la prova 36 (serie salvate) e con la prova 1 (la notte: per la 1 non c'è serie salvata, la ricalcolo come rendimento lordo chiusura→apertura
   `AdjOpen(t+1)/AdjClose(t) − 1` dello SPY, tenuto ogni notte, senza costi, e la correlazione è sulla serie netta di ogni variante).
10. Nessun seme (nessun caso casuale). Dati e periodi: SPY e Bitcoin solo fino al 31/12/2024.

Nessuna ambiguità cambia l'esito in modo ovvio. Non ho potuto verificare la differenza 3.288/3.289 nelle regole oltre a quanto scritto sopra.
