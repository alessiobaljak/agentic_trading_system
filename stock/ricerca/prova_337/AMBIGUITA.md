# Prova 337: ambiguità chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 10:20 UTC, prima di scaricare i prezzi e prima di ogni rendimento. Per ognuna: la lettura più ovvia.

## Dati e segnale
1. **Prezzo delle 15:45**: chiusura della barra al minuto delle 15:44 (copre 15:44:00-15:44:59), grezza. La barra etichettata 15:45 contiene scambi non ancora noti. Nei giorni di chiusura anticipata (calendario di Alpaca) la barra delle 12:44.
2. **Barra mancante**: conta come mancante nel controllo al 95%. Se manca la barra di quel minuto, quella sera per quel fondo non c'è caso (nessun prezzo più vecchio al suo posto). Se manca quella dello SPY non c'è nessun caso.
3. **Controllo al 95%**: per fondo e anno, quota dei giorni di borsa con, tutte insieme, barra delle 15:45, asta di chiusura e asta di apertura dello stesso giorno. Anche per lo SPY (sotto il 95% la prova si ferma).
4. **Chiusura rettificata del giorno prima**: asta di chiusura grezza del giorno prima, meno il dividendo con stacco oggi, divisa per il rapporto del frazionamento di oggi. Se l'asta manca, la chiusura grezza di Yahoo dello stesso giorno (anche per il 31/12/2015, prima delle barre di Alpaca).
5. **Frazionamenti e dividendi**: da Yahoo. Yahoo scrive dividendi e chiusure già corretti per tutti i frazionamenti successivi: il fattore di ogni giorno si ricava dal rapporto fra asta di chiusura grezza (Alpaca) e chiusura di Yahoo, arrotondato a un rapporto semplice; il dividendo grezzo è quello di Yahoo per il fattore del giorno di stacco. I frazionamenti nel periodo si confrontano con l'elenco di Yahoo.
6. **Soglia**: `|d| >= soglia`, sui numeri non arrotondati.

## Entrata, uscita, quote
7. **Aste**: apertura = lo scambio più grande con codice d'apertura, chiusura = il più grande con codice di chiusura (`scarica_aste.scegli`). Se l'asta di chiusura del giorno d'entrata o quella d'apertura dopo manca, si usa il prezzo grezzo della barra giornaliera e si conta quante volte.
8. **Ultima sera**: il 31/12/2024 non si entra (l'uscita sarebbe nel periodo chiuso). La notte g→g+1 è contata nel giorno g+1.
9. **Quote intere per tutte le gambe**, comprate e vendute (gli ordini «opg» e «cls» di Alpaca non ammettono frazioni [da verificare sul demo]). Numero = parte intera di quota × conto / prezzo delle 15:45 (l'unico noto quando si manda l'ordine).
10. **Conto**: parte da 10.000 $ e si compone. Quota per caso: 50% con uno o due casi, 100%/n con più di due.
11. **Copertura**: SPY = meno il netto, in dollari, delle posizioni di settore effettivamente aperte. Se il netto è zero, niente SPY. Comprati più venduti al massimo 200% ai prezzi dell'ordine. Ogni posizione dura una notte sola: le due gambe tornano al peso scritto ogni volta.
12. **Regola SEC 201**: un fondo (anche lo SPY) non si vende allo scoperto se oggi (fino alle 15:45) o nella seduta prima è sceso del 10% sulla chiusura del giorno precedente (minimo dalle barre giornaliere per il giorno prima, prezzo delle 15:45 per oggi). La vendita si salta, le altre gambe restano com'erano. Se si salta la copertura SPY si riporta quante sere succede.
13. **Contanti**: interessi (`contanti.py`) solo nei giorni in cui non c'era una posizione nella notte che finisce quel giorno (la regola dice «fuori dai casi»). Nessun interesse sul ricavato dei corti.

## Spese (dove sta ogni costo di `stock/README.md`, file `prova.py`)
| Costo | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `simula`: su ogni vendita (entrata dei corti, uscita dei comprati), tutto il periodo |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ per ordine | `simula`, sulle stesse vendite |
| 0,0043 $ per azione per lato (aste) | `simula`, entrata e uscita di ogni gamba |
| Scarto 0 nelle aste | base; accanto 0,02% per lato su tutte le gambe |
| Prestito 3% l'anno sui venduti | `simula`: valore venduto all'entrata × 3% × giorni di calendario / 360; accanto 0% e 15% |
| Dividendi | `simula`: stacco il giorno d'uscita, chi è comprato incassa, chi è venduto paga |
| Debito oltre il 100% al 6,75% | i comprati non superano mai il 100% del conto: si controlla e si riporta il massimo |
| Margine dei corti (25-30%) | con al massimo il 200% fra le due gambe non si tocca: si riporta il massimo |
| Adesione a operazioni volontarie 100 $ | non pertinente (fondi tenuti una notte) |
| Corti: escludere fondi a leva, inversi, chiusi | non pertinente (nove fondi normali più SPY); si controlla il segno «facile da prestare» di oggi e, se qualcuno non lo è, accanto la versione senza |
| Vendere dopo un calo forte (SEC 201) | punto 12 |

## Lettura ed esame
14. **SPY degli stessi giorni**: `dati/SPY.csv` (Yahoo, con dividendi), tutti i giorni di borsa 2016-2024 (dal primo giorno della serie, rendimenti chiusura su chiusura).
15. **Le due probabilità**: (a) `confronto_spy.probabilita_di_battere_lo_spy` di `esame(x, confronto=SPY, contanti=, sharpe_versioni=, n_versioni=3)`; (b) la probabilità con lo sconto di `esame` sulla serie differenza strategia meno SPY, con gli Sharpe delle tre serie differenza e `n_versioni=3`.
16. **Discesa non peggiore**: discesa massima del conto (interessi compresi) non più profonda di quella dello SPY. «Rende di più»: rendimento composto l'anno.
17. **Segnale rimescolato** (solo V1): 100 giri, seme 337; per ogni fondo e anno lo stesso numero di sere per verso, sorteggiato senza ripetizione fra tutte le sere in cui quel fondo può avere un caso (fondo non tolto, barra delle 15:45 presente, non l'ultima sera); quote, copertura, SEC 201 e spese come nel vero.

## Correzione di un errore mio, dopo il primo calcolo (1° gennaio 2027, 10:50 UTC)
Il primo calcolo arrotondava il rapporto del frazionamento di XLF del 19/9/2016 (in realtà la distribuzione delle azioni del fondo immobiliare, 1,231 secondo Yahoo) a 1,333. La lettura 5 non cambia: il programma ora ammette anche i rapporti scritti da Yahoo. Rifatto tutto. In `varianti.csv` restano le tre righe del primo calcolo («calcolata») e si aggiungono le tre buone («calcolata (rapporto XLF 2016 corretto)»). V1 e V3 identiche al centesimo di punto nel rendimento l'anno, V2 da -10,55% a -10,53%; nessun esito cambia.
