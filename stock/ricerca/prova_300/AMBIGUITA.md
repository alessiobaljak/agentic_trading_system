# Prova 300: letture scelte, chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 14:57 UTC. Nessun rendimento calcolato a quell'ora; scaricati solo gli elenchi (in corso) e 30 lettere di controllo.

## Condizione zero (passata)
30 lettere a caso (seme 300, 15 `UPLOAD` e 15 `CORRESP`, `condizione_zero.csv`): in 0 casi su 30 la data dell'elenco giornaliero è uguale a quella scritta sul modulo (ritardo minimo 28 giorni); la data nella prima riga
del file della lettera coincide con quella dell'elenco 30 volte su 30. La data di pubblicazione si ricava: è il giorno dell'elenco giornaliero.

## Letture delle regole
1. **Scambio**: tutte le lettere `UPLOAD` e `CORRESP` della stessa società diffuse lo stesso giorno. Se la lettera più vecchia di un gruppo nuovo ha data non successiva alla lettera più recente di uno scambio già uscito della stessa società, è lo stesso scambio (nessun evento nuovo).
2. **Bilancio annuale o trimestrale**: nell'oggetto della lettera (da «Re:» a «Dear», altrimenti i primi 3.000 caratteri) compare «10-K» o «10-Q». I moduli 20-F e 40-F restano fuori (società non americane).
3. **Tema dei ricavi**: in almeno una lettera dello scambio compare «revenue recognition», «ASC 605» o «ASC 606» (anche scritto «ASC Topic 606»). Si leggono le risposte `CORRESP`; la lettera in PDF solo se lo scambio non ha risposte.
4. **V2**: almeno due lettere `UPLOAD` nello scambio, compresa quella di chiusura.
5. **V3**: moduli 4, dirigenti e consiglieri (non i soli soci oltre il 10%), operazioni P e S su azioni con data nelle 60 sedute prima della pubblicazione e depositate prima del giorno di pubblicazione; conta il numero di azioni: vendute più di comprate.
6. **Universo**, calcolato al giorno di pubblicazione: serie di `barre_complete.parquet` legata alla società (`legame_serie.parquet`), con più classi la più scambiata; almeno 60 barre con volume; chiusura non corretta almeno 5 $; mediana del valore scambiato delle 60 sedute almeno 5 milioni. Fuori fondi (per nome) e società veicolo (codice di settore 6770 nella testata o nome «Acquisition Corp»).
7. **Entrata**: asta di chiusura della prima seduta dopo il giorno dell'elenco. **Uscita**: chiusura della cinquantesima seduta dopo l'entrata. A fine 2024 le posizioni aperte sono valutate alla chiusura.
8. **Quote**: 5% del valore del conto di quel giorno, azioni intere sulla chiusura non corretta, al massimo 20 posizioni; una sola per società. Con il conto pieno il segnale si salta; stesso giorno: prima le più scambiate.
9. **IWM**: nei giorni in cui si apre o si chiude una posizione la quantità di IWM torna uguale al valore dei corti (quote intere, sul prezzo corretto: non c'è in casa quello non corretto); fra un movimento e l'altro resta ferma.
10. **Rimescolato**: stesse date di entrata e stesso numero di segnali per giorno, società a caso fra quelle che quel giorno passano il punto 6 (legate a una società della SEC; fuori le estere riconoscibili dal nome).
11. **Periodo**: il conto va dal 4 gennaio 2016 al 31 dicembre 2024; prima dei primi segnali sta in contanti. Le barre partono dal 2016, quindi nessun segnale prima di 60 sedute (circa fine marzo 2016).

## Dove sta ciascun costo di `stock/README.md`
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto (tutto il periodo) | `conto.py`, su ogni vendita (apertura del corto, vendita di IWM) |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ | `conto.py`, idem |
| Registro degli scambi 0,000003 $ per azione | `conto.py`, ogni operazione |
| Asta: 0,0043 $ per azione per lato | `conto.py`, ogni operazione |
| Scarto | 0 nelle aste; 0,05% per lato solo come informazione |
| Prestito 3% l'anno (365 giorni) sul valore dei corti; per i titoli oggi difficili da prestare, a lotti interi di 100 azioni | `conto.py`, ogni giorno; prestito zero solo come informazione. Il segno di Alpaca non esclude nessuno (le regole dicono di riportarlo) |
| Dividendi pagati sui corti | dentro i prezzi corretti (tipo «all») |
| Debito 6,75% su 360 giorni, ricavato dei corti non compensato | `conto.py`, quando IWM supera il valore del conto |
| Interessi sui contanti | `contanti.py`, solo su valore del conto meno IWM (il ricavato dei corti non rende) |
| Margine: corti 30% (minimo 5 $ a azione; sotto 5 $: il più alto fra 2,50 $ e il 100%), IWM 30%, chiusura forzata | `conto.py`, ogni giorno alla chiusura |
| Adesione a operazioni volontarie (100 $) | non si applica: nessuna adesione |

## Aggiunta (scritta il 1° gennaio 2027 alle 00:32 UTC, dopo il conto; i due metodi erano nel programma prima di ogni rendimento)
* **Tema, come si cerca**: oltre al testo delle risposte lette, si usa la ricerca a testo intero della SEC (cinque frasi) su tutte le lettere dello scambio; vale l'unione. Sulle 8.752 lettere lette: tema nel testo in 644, la ricerca ne ritrova 643, e ne segna 1 che il testo letto non ha.
* **Titoli difficili da prestare**: restano nella prova (le regole dicono di riportare il segno) e pagano a lotti da 100 (incarico). `stock/README.md` dice invece che i difficili si scartano: il segno è quello di oggi, non del giorno.
