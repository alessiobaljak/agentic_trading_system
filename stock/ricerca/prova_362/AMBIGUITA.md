# Prova 362: ambiguità chiuse (prima di ogni rendimento)

Chiuse il 2 gennaio 2027 fra le 07:40 e le 08:00 (ora universale). Nessun rendimento calcolato. Le regole non citano risultati di altre prove né del 2025-2026.

## Lettura a mano dei 10 casi del 2019 (prima di scaricare gli altri anni)
Copertine in `stock/ricerca/dati/p362/tmp/copertine.txt`. **Sbagliati 0 su 10** (soglia: più di 2), filtro invariato. Controllati: azioni ordinarie nuove, banche che comprano, giorno del prezzo, chiusure della serie uguali a quelle scritte in copertina.

| # | caso | nota |
|---|---|---|
| 1 | URGN gennaio | giusto |
| 2 | NSTG marzo | vende la società (2,5 milioni) e anche un socio (2 milioni): giusto, sono i casi del controllo 3 |
| 3 | CTRE aprile | giusto |
| 4 | RGEN aprile | giusto (stessa chiusura il 26 e il 29 aprile nella serie: non tocca il caso) |
| 5 | SIEN giugno | giusto |
| 6 | EFC luglio | giusto |
| 7 | VER settembre | giusto (le banche comprano e rivendono al mercato) |
| 8 | QTNT novembre | giusto |
| 9 | ABR dicembre | giusto (le banche comprano e rivendono al mercato) |
| 10 | AXSM dicembre | giusto |

## Coppie e filtri
1. **Indici**: dal primo trimestre 2015, non dal quarto: serve a contare i 150 prospetti nei 365 giorni prima anche per le coppie di inizio 2016.
2. **Oltre 150 prospetti**: si conta nei 365 giorni prima del primo prospetto, coppia per coppia (come dice la regola). Il conteggio del 2019 contava su sei trimestri interi: i casi del 2019 possono cambiare di poco.
3. **Società**: solo quelle con una serie in `legame_tutte.parquet` (periodo del legame che contiene il giorno del primo prospetto).
4. **Anno di un caso**: quello dell'entrata; contano le entrate dal 2016 al 2024.
5. **Scarico**: il primo prospetto si scarica solo se il secondo passa tutte le condizioni che riguardano il secondo (stesso risultato, meno richieste; il conteggio usava un filtro più largo e diverso).
6. **«Primi 40.000 caratteri»**: del documento principale ripulito; si tiene solo quella parte.
7. **Fondi quotati**: si tolgono fondi indicizzati, titoli di debito quotati e fondi chiusi. Le società di prestito alle imprese («business development company»: depositano bilanci da società) restano; si scrive quante sono.
8. **Due casi della stessa società con la stessa entrata**: resta quello con l'annuncio più vecchio.
9. **s1**: annuncio prima delle 16:00 di una seduta = quella seduta; altrimenti la seduta dopo. «Più di 10 sedute fra s1 e P» = sedute da s1 compresa a P esclusa.
10. **Entro le 15:30**: nelle mezze sedute (chiusura alle 13:00) entro le 12:30.
11. **Versione B**: chiusura corretta (frazionamenti, cedole, `correggi()`) dell'ultima barra fino a P contro quella dell'ultima seduta prima di s1.
12. **Inizio**: le barre cominciano il 4 gennaio 2016, quindi con 15 sedute richieste i primi casi possibili sono di fine gennaio 2016.

## Esecuzione
13. **Prezzi**: asta di chiusura di Alpaca (`/v2/stocks/auctions`, chiesta col simbolo di oggi; se non torna con la barra, con `asof`; se manca, la chiusura della barra, e si conta quante). Rendimento totale con il rapporto fra chiusura corretta e grezza della stessa barra.
14. **Quote intere** decise sulla chiusura grezza della seduta prima. Vendite e acquisti della stessa asta: chi esce libera il posto per chi entra.
15. **200%**: se la nuova coppia di gambe porterebbe comprato più venduto oltre il 200%, si apre più piccola quanto serve.
16. **Una volta al mese**: alla prima chiusura del mese ogni posizione già aperta (non in entrata né in uscita) torna al 20% e la sua IWM allo stesso importo.
17. **Titolo che sparisce o senza barra il giorno d'uscita**: ultima barra disponibile; si conta quanti. Senza barra il giorno d'entrata il caso si salta.
18. **Fine dei dati**: le posizioni ancora aperte si chiudono alla chiusura del 31 dicembre 2024.
19. **Contanti**: rendono il tasso dei buoni a 3 mesi (`contanti.py`) solo sulla parte del conto non spesa in azioni (conto meno valore comprato, se positivo). Il ricavato della vendita di IWM non rende e non riduce il debito.
20. **SPY**: rendimento totale di Yahoo (`ricerca/dati/SPY.csv`), stessi giorni dal 4 gennaio 2016 al 31 dicembre 2024.
21. **Segnale rimescolato**: la società a caso si sceglie fra le serie con una società, chiusura di almeno 5 $ e mediana di almeno 2 milioni con le sedute prima dello stesso giorno del primo prospetto; entrata e uscita uguali. Per le società a caso non ci sono le aste: nei 1.000 giri si usano le chiusure delle barre, e si scrive accanto la versione vera calcolata allo stesso modo.

## Dopo lo scarico, 2 gennaio 2027 ore 11:52 (ora universale), prima di ogni rendimento
22. **Casi** (solo conteggi): 1.416, di 795 società; per anno 2016-2024: 129, 178, 171, 151, 239, 225, 78, 114, 131 (media 157, minimo 78): i minimi ci sono.
23. **Controllo della serie di prezzi** (prezzo scritto in copertina contro le chiusure della serie, 3% di scarto): torna in 1.372 casi, non trovato in 38, non torna in 6. Di questi 6, due sono errori di lettura del controllo (REKR, AQST); **4 hanno la serie di un'altra società o di un altro titolo**: CADE tre volte nel 2018 (il legame dà alla vecchia Cadence Bancorporation la serie oggi chiamata CADE, che allora era BancorpSouth) e CUK 2022 (l'offerta è di Carnival, simbolo CCL). Questi 4 casi si tolgono (serie di prezzi sbagliata, restano 1.412); accanto, come informazione, il risultato tenendoli. Il legame comune non è corretto da questa prova: va segnalato.
24. **Secondo controllo a mano**: 10 casi presi a caso da tutti gli anni (seme 362, `dati/p362/tmp/dieci_tutti.txt`): sbagliati 0 su 10.
25. **Le due probabilità**: la prima è quella dello Sharpe sopra lo SPY (`esame`, `probabilita_di_battere_lo_spy`); la seconda è la serie differenza (strategia meno SPY) con lo sconto per le 2 versioni (`esame` sulla differenza). Tutte e due anche con i giorni efficaci mai sopra i giorni veri.
26. **Quote di IWM**: parte intera di (quote dell'azione × chiusura prima) / chiusura prima di IWM.

## Dove sta ogni costo di `stock/README.md` (nel calcolo `conto.py`)
| costo | valore | dove |
|---|---|---|
| commissione Alpaca | 0 | nessuna |
| asta: scarto | 0; accanto 0,05% per lato sulle azioni | funzione delle spese |
| asta: per azione | 0,0043 $ per lato, azioni e IWM | funzione delle spese |
| tassa SEC sulle vendite | 20,60 $ per milione venduto | funzione delle spese |
| tassa FINRA sulle vendite | 0,000166 $ per azione, massimo 8,30 $ per ordine | funzione delle spese |
| prestito di IWM venduto | 3% l'anno sul valore vero, giorni di calendario su 365 | conto giornaliero |
| cedole | dentro il rendimento totale: incassate sulle azioni, pagate su IWM | prezzi corretti |
| debito oltre il 100% | 6,75% l'anno su 360 giorni | conto giornaliero |
| margine minimo | 25% azioni, 30% IWM venduto (o 5 $ a quota): si controlla ogni giorno | conto giornaliero |
| adesioni volontarie, regola sui ribassi (201) | non si applicano: si vende solo IWM e non si aderisce a offerte | - |
