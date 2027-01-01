# Prova 340: letture delle regole, chiuse prima di ogni rendimento

## 1 gennaio 2027, ore 12:55 UTC (durante lo scarico, nessun rendimento calcolato)

### Casi
1. **Ricerca**: due ricerche separate, `"special cash dividend" "per share" "declared"` e `"special dividend" "per share" "declared"` (la prima riproduce i conteggi delle regole: 142 nel 2016), solo 8-K, dal 1 settembre 2015 (per riconoscere i primi annunci dei casi di inizio 2016) al 31 dicembre 2024. Di ogni deposito si legge il file intero.
2. **Importo**: «$ X per share» (o «X cents per share», o «dividendo speciale di $ X» con i centesimi) nella stessa frase di «special ... dividend», nel testo dell'8-K e degli allegati 99. Si scarta: privilegiate, dividendo in azioni, frase senza un verbo di annuncio, date tutte passate (oltre 3 giorni prima del deposito), «fu pagato», «include il dividendo speciale», anno passato. Se nel deposito ci sono più importi, vale il primo che supera questi scarti. Le valute diverse dal dollaro non contano.
3. **Stesso caso**: stessa società (numero SEC) e stesso importo entro 120 giorni dal primo deposito del caso; vale il primo, e i filtri si guardano solo su quello.
4. **Fusione e scorporo**: letterale, fuori se in un qualunque documento di testo del primo deposito compare «merger agreement» o «spin-off» (anche «spin off», «spinoff»), anche solo nelle avvertenze.
5. **Fondi**: fuori chi ha «Fund» o «ETF» nel nome del deposito. Le società di investimento in imprese (BDC) restano: depositano 8-K come le società e le regole dei corti delle azioni parlano di fondi quotati a leva, inversi e chiusi. Si dice quante sono circa.
6. **Società e prezzi**: `legame_tutte.parquet` per numero SEC (mai il simbolo dei moduli), `barre_tutte.parquet`; con più classi di azioni la più scambiata. Fuori i titoli di prova della borsa.
7. **Ora**: l'ora di accettazione scritta nel deposito (ora di New York). Prima delle 16:00 di un giorno di borsa t è quel giorno, altrimenti la seduta dopo.
8. **Prezzo, resa, scambi**: alla seduta t-1 (la «seduta prima» dell'annuncio): chiusura senza rettifiche almeno 5 $, importo fra 1% e 40% di quella chiusura, mediana degli scambi delle 20 sedute fino a t-1 (almeno 15 con scambi) almeno 2 milioni di $.
9. **Controllo dei 40**: 40 casi a caso (seme 340) fra quelli che passano tutti i filtri, letti a mano dal ricercatore sul paragrafo, dopo aver fissato il programma. Il conto dei 500 casi è sui casi che passano tutti i filtri, dal 2016 al 2024.

### Conto
10. **Entrata** alla chiusura di t+1, **uscita** alla chiusura di t+20 (20 sedute dopo t). Casi di fine 2024: restano aperti, valutati all'ultimo giorno. Titolo che smette di scambiare: ultimo prezzo. Titolo senza barra il giorno di entrata: non si compra.
11. **Posti**: al massimo 10 insieme, dopo le uscite della stessa chiusura; ordine per importo/prezzo; il 10% è sul valore del conto a quella chiusura. Con la copertura il comprato non supera il 100% del conto (comprato più venduto 200%); se resta meno del 2% del conto di spazio, il caso si salta.
12. **Copertura**: IWM venduto per lo stesso valore di ogni posizione, quote intere sulla somma (per difetto); cambia solo a entrate, uscite e fine mese. A ogni fine mese ogni posizione torna al 10% del conto e l'IWM al suo pari. Se a una chiusura comprato più venduto supera il 200%, tutte e due le gambe si riducono in proporzione.
13. **Comprato frazionato** ammesso (sole quote intere per il venduto).
14. **V2** stessa regola senza IWM. **V3** esce alla chiusura dell'ultima seduta prima dello stacco, al massimo t+20; stacco entro l'entrata: non si compra; stacco non trovato: t+20. La data di stacco è quella di Alpaca (annunciata insieme alla cedola), altrimenti il salto fra prezzo corretto e grezzo.
15. **Cedola nei prezzi**: i prezzi corretti di Alpaca comprendono le cedole. Il giorno dello stacco si confronta il rendimento con (chiusura grezza + cedole di quel giorno) / chiusura prima: se differisce oltre il 30% della cedola straordinaria (e oltre l'1%), il giorno si rifà con la cedola contata una volta.
16. **SPY e IWM**: rendimento totale di Yahoo (`SPY.csv`, `yahoo_IWM.csv`). «Più dello SPY con discesa non superiore» = rendimento composto l'anno più alto e discesa più grande non maggiore.
17. **Le due probabilità**: (a) lo Sharpe sopra quello dello SPY (`probabilita_di_battere_lo_spy`), (b) la serie differenza con lo SPY scontata per le 3 versioni (`stock/README.md`). Accanto, coi giorni efficaci mai sopra i giorni veri.
18. **Rimescolato**: solo V1; per ogni caso una società a caso fra le 50 con scambi più vicini, tra quelle legate a un numero SEC che quel giorno hanno prezzo almeno 5 $ e scambi almeno 2 milioni; stesse date, stessa uscita, stesso ordine dei posti; 100 giri, seme 340.

### Dove sta ogni costo di `stock/README.md` (in `prova.py`)
| Costo | Dove |
|---|---|
| commissione 0 | nessuna voce |
| scarto 0,02% IWM e le 100 più scambiate (del mese prima), 0,05% le altre | `costo_titolo`, `copri` (`BASSA`, `ALTA`) |
| tassa SEC 20,60 $ per milione sulle vendite | `SEC` in `costo_titolo` (vendite) e `copri` (vendita allo scoperto) |
| tassa FINRA 0,000166 $ per azione, massimo 8,30 $; registro scambi 0,000003 $ | `FINRA`, `REGISTRO_SCAMBI` |
| asta 0,0043 $ per azione per lato (entrate e uscite in chiusura) | `ASTA` |
| prestito IWM 3% l'anno | `fee` in `simula`; accanto 0% e 15% |
| debito 6,75% su 360 sopra il 100%, ricavato dei corti non compensato | `interessi`; accanto compensato |
| cedole: incassate sul comprato, pagate sul venduto | serie corrette (punto 15) e rendimento totale IWM |
| margine 25% lunghi, 30% IWM; chiusura forzata | fine di ogni giorno in `simula` |
| tetto 200% | punto 12 |
| interessi sui contanti | `contanti.py` sul conto meno il comprato (il ricavato dei corti non rende) |
| adesione a operazioni volontarie 100 $ | non applicabile (nessuna adesione) |
| regola SEC 201 | l'IWM è un fondo solo: non considerata (Non verificato che non sia mai scattata su IWM; in caso di calo di oltre il 10% in un giorno, 2020) |

## 1 gennaio 2027, ore 14:07 UTC (dopo lo scarico, ancora nessun rendimento calcolato)
19. **Programma di lettura cambiato dopo i primi conteggi** (solo sui testi, mai sui prezzi di dopo): si tolgono le frasi sul valore nominale («par value $ 0,01», che veniva letto come importo della cedola); aggiunte le forme «special dividend per share of $ X» e «$ X,XX special dividend»; spazio fra le parole e l'importo allargato; date scritte «30 march 2016»; scartato l'importo che segue «dividendo trimestrale di» e le frasi «pagato», «include il dividendo speciale». I casi sono passati da 320 a 328.
20. **Controllo dei 40** (esito in `campione40.csv`): «annuncio vero» = il deposito annuncia quella cedola di quella società. Dubbi (3): cedola già annunciata in un deposito precedente o solo citata nei risultati.
