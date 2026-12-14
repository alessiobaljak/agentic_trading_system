# Prova 55: l'ampiezza del mercato (quante azioni salgono) per decidere lo SPY (regole scritte prima del calcolo, 14 dicembre 2026)

## Perché (idea di trader mai provata)
Nei forum e nei libri di chi opera si dice che un rialzo sano porta con sé molte azioni; quando lo SPY (pesato per valore, dominato da poche società) sale e la maggior parte delle azioni no,
la fine è vicina («ampiezza stretta»); quando quasi tutte le azioni sono in forte calo insieme (capitolazione) il rimbalzo è vicino. Cercato nel registro (`ampiezza`, `breadth`, `Zweig`):
nessuna prova ha usato la quota di azioni sopra la media o i nuovi massimi (la 19 e la 48 compaiono solo per la parola «ampiezza» in altro senso). Fonti, **non lette per intero**: Zweig
1986, libro «Winning on Wall Street» (la «spinta di ampiezza», breadth thrust); Pring, libro «Technical Analysis Explained» (linea avanzamenti-cali); Brown e Cliff 2004 (Journal of Business
77, «Investor Sentiment and the Near-Term Stock Market»: il sentimento predice un po' i rendimenti a breve). Idea e regole fisse mie. Chi perde dall'altra parte: chi compra l'indice
guardando solo il prezzo dello SPY quando il motore sono poche azioni. **Guadagna anche quando la borsa scende** nelle varianti con uscita o corto (2018, 2020, 2022).
**Avvertenza scritta**: gli indicatori tecnici sul prezzo da soli perdono dopo i costi (lezione del registro); qui il dato è la distribuzione di 500 azioni, non un solo prezzo.

## Dato (già nella cartella, nessun scarico nuovo)
`giornalieri_universo(500)` (Alpaca, barre giornaliere aggiustate 2016-2024 dei simboli entrati nell'universo delle 500 più scambiate) e `universo_mensile(500)` (chi è nell'universo ogni mese,
deciso con i dati del mese prima: nessun guardare avanti). L'ampiezza di un giorno t si calcola solo sulle azioni dell'universo di quel mese con almeno 252 giorni di storia. **Limite
dichiarato**: l'universo viene dalla lista Alpaca di oggi (società fallite o uscite possono mancare), quindi le azioni che salgono sono un po' più del vero; per questo la maggior parte
delle soglie è relativa (confronto con 63 giorni prima) o estrema, e le soglie assolute (0,5) sono nelle varianti 1-3 e 8, dichiarate fragili. SPY da `stock/ricerca/dati/SPY.csv`. Periodo 2016-2024.

## Misure (calcolate alla chiusura del giorno t con i dati fino a t)
* `B200(t)` = quota di azioni con Close sopra la media dei 200 giorni; `B50(t)` = lo stesso con 50 giorni.
* `NHL(t)` = (quota con Close al massimo dei 252 giorni − quota con Close al minimo dei 252 giorni).
* `A10(t)` = media sui 10 giorni della quota di azioni che chiudono in rialzo.
* `S(t)` = SPY chiude entro il 2% dal massimo dei 252 giorni.

## Segnale e tempi
Dati noti alla chiusura di t; ordine all'**asta di chiusura di t+1** (un giorno di ritardo); posizione `p` tenuta dalla chiusura di t+1 a quella di t+2, ricalcolata ogni giorno. Costi: 0,01% per lato
sulla variazione di `p`, più tassa SEC sulle vendite, prestito 0 (SPY); mai leva sopra 1.

## Varianti (8, tutte e sole queste)
1. `p = +1` se `B200 > 0,5`, altrimenti `0`.
2. `p = +1` se `B200 > 0,5`, altrimenti `−1` (con corto).
3. `p = +1` se `B50 > 0,5`, altrimenti `0`.
4. `p = +1` se `NHL > 0`, altrimenti `0`.
5. Ampiezza stretta: `p = 0` se `S` è vero e `B200(t) < B200(t−63) − 0,05`, altrimenti `+1`.
6. Spinta di Zweig: `p = +1` per i 63 giorni dopo che `A10` è passata da sotto 0,40 a sopra 0,615 entro 10 giorni, altrimenti `0`.
7. Capitolazione: `p = +1` per 5 giorni quando `B50 < 0,10`, altrimenti `0`.
8. `p = clip((B200 − 0,5) / 0,25, −1, +1)`.
Perché 8: tre misure di ampiezza × forma (comprato o fuori, con corto), una divergenza con il prezzo, due eventi rari (6 e 7: pochi segnali, esame con eventi efficaci), una posizione a rango. Nessun'altra variante.

## L'esame (2016-2024)
`ricerca/prova_001/esame.py`; Sharpe netto, t robusto da 3, probabilità almeno 0,80 con sconto **N = 8**, ogni anno solare positivo, batte lo SPY con probabilità almeno 0,80 oppure guadagno
per unità di rischio sopra lo SPY (`VAULT.md`). Per le varianti 6 e 7 il numero di eventi indipendenti è scritto accanto (sotto 10 eventi: non giudicabile, detto). Accanto, senza giudicare:
beta sullo SPY, rendimento nel 2018, 2020 e 2022 uno a uno, giorni in posizione, numero di cambi, correlazione con le prove 36, 49 e 53.
**Controllo sul dato**: la quota di azioni sopra la media dei 200 giorni a fine 2018 e a fine marzo 2020 si stampa come verifica (nessun rendimento), per vedere che il dato ha senso.

## Cosa si consegna
`prova.py`, `RISULTATI.md`, `varianti.csv` (8 righe), test (ritardo di un giorno, azioni senza 252 giorni escluse, universo del mese e non di oggi).
