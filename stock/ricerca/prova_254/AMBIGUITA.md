# Prova 254: ambiguità chiuse prima di ogni rendimento

Scritto il 30 dicembre 2026 alle 20:55 UTC, prima di calcolare qualunque rendimento. Lettura più ovvia per ogni punto.
Le regole sono tracciate in git e senza modifiche (`git status`); la storia di git non è stata letta (vincolo dell'incarico).

## Calendario e periodo
1. Giorno di ribilanciamento = ultima seduta di maggio e di novembre. Segnale = chiusura dell'11a seduta prima; entrata = apertura della 10a seduta prima; uscita = chiusura del giorno di ribilanciamento (11 sedute tenute). Nessun ribilanciamento straordinario dell'indice.
2. Prima lista calcolabile: maggio 2017; primo evento: novembre 2017; 15 eventi fino a novembre 2024.
3. «Sul 2016-2024»: la serie va dal 4 gennaio 2016 al 31 dicembre 2024; fuori dagli eventi il conto è solo SPY. Accanto, solo come informazione, i numeri dal primo evento.
4. V3, S&P 500 Momentum: ribilanciamento = terzo venerdì di marzo e settembre (se festa, la seduta prima); prima lista marzo 2017, primo evento settembre 2017. La lista ha 100 titoli (il quinto dei 500, come l'indice pubblicato); nessuna fascia di tolleranza. Punteggio: prezzo a un mese fa / prezzo a 13 mesi fa - 1, diviso la deviazione dei rendimenti giornalieri dello stesso periodo, senza tasso; poi standardizzato (il taglio a ±3 non cambia l'ordine).
5. V3, sovrapposizioni: le finestre di marzo/settembre e maggio/novembre non si toccano mai.

## Universo e segnale
6. Prezzi: pannello giornaliero `dati/p176d_barre.parquet` (Alpaca, una serie per società, comprese le uscite dalla borsa), con `correggi()` e senza i giorni a volume zero. È l'universo dei simboli conosciuti in casa.
7. «Società americane»: chi deposita 10-K o 10-Q (chi deposita 20-F o 40-F è straniera ed esce). Fondi esclusi con un elenco mio (`fondi_esclusi.csv`): codice di settore SEC 6221 o 6726, o nome con ETF, ETN, FUND.
8. Una società = un numero SEC: fra più serie (classi di azioni, nome vecchio e nuovo) si tiene quella con più scambi in dollari negli ultimi 63 giorni. La capitalizzazione è quella di tutta la società.
9. Società di una serie: `legame.attacca()`. Il pannello tiene il simbolo di allora e il legame quello di oggi: la serie si riconosce anche dalle chiusure grezze identiche a una serie di `dati/p196/barre_CR.parquet`; per ultimo l'elenco simboli-società della SEC.
10. Numero di azioni: dall'ultimo 10-K o 10-Q accettato entro il giorno del segnale (media pesata di base; poi diluita; poi azioni in circolazione; poi utile / utile per azione), moltiplicato per i frazionamenti avvenuti dopo il deposito (letti dal salto fra chiusura grezza e corretta). Errori di unità: se il valore è 30 volte sopra o sotto la mediana degli ultimi 8 depositi, si usa la mediana.
11. Prime 600 per capitalizzazione fra chi ha una barra nel giorno del segnale; le 125 si scelgono fra quelle con il punteggio calcolabile (almeno 13 mesi di prezzi e 52 settimane).
12. «Saltando l'ultimo mese»: P(s - 1 mese) / P(s - 7 mesi) - 1 e P(s - 1 mese) / P(s - 13 mesi) - 1, mesi di calendario. Meno il tasso dei buoni a 3 mesi (FRED DTB3) del giorno, per la durata (mezzo anno, un anno). Volatilità = deviazione dei rendimenti settimanali (venerdì) degli ultimi 156 venerdì, annualizzata, almeno 52. Prezzi corretti (con dividendi), come li dà il caricatore.
13. Standardizzazione: media e deviazione semplici fra le 600; nessun taglio e nessuna fascia di tolleranza.

## Conto
14. V1: il 40% del conto si vende dallo SPY tenuto e passa sulle entranti (60% SPY + 40% entranti): nessuna vendita allo scoperto, nessun debito, nessun prestito, quindi V1 con prestito zero è identica. Pesi fissati all'entrata, nessun ritocco durante i giorni.
15. V2: 100% SPY + 40% entranti lunghe + 40% uscenti corte: il 40% oltre il conto si paga al 6,75% su 360 giorni (il ricavato dei corti non lo riduce); prestito 3% l'anno su 365 giorni sul valore corto di ogni giorno di calendario. Accanto, solo informazione: prestito zero; debito compensato dal ricavato.
16. Quote intere allo scoperto: quantità = parte intera di (40% del conto / numero uscenti / chiusura del giorno prima dell'entrata); se è zero la posizione non si apre e il peso non si ridistribuisce. Le entranti (lunghe) si prendono a frazioni.
17. Un'entrante o uscente senza barra il giorno dell'entrata non si compra o vende e il peso si divide fra le altre. Se la serie finisce durante la finestra, resta all'ultimo prezzo fino all'uscita.
18. Si presume che tutte le azioni siano prestabili (le difficili non si conoscono sul passato).

## Costi (dove sta ciascuno, in `prova.py`)
19. Aste: scarto zero; 0,0043 $ per azione per lato su ogni compravendita, SPY compreso. Se il prezzo d'asta manca si usa la barra con 0,02% (SPY e le 100 più scambiate) o 0,05%. Fuori seduta (0,10%): non si usa mai.
20. Commissione Alpaca 0. Tassa SEC 20,60 $ per milione venduto (applicata a tutti gli anni). Tassa FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ per ordine.
21. Dividendi: nei prezzi corretti (lunghi li incassano, corti li pagano); SPY a rendimento totale di Yahoo (`dati/SPY.csv`).
22. Prestito 3% e debito 6,75%: solo V2 (punto 15). Margine: controllo ogni giorno (SPY 30%, azioni lunghe 25%, corti il più alto fra 5 $ a quota e 30%, sotto 5 $ fra 2,50 $ e 100%).
23. Contanti per l'esame: `contanti.py` (DTB3). Il conto non tiene contanti fermi.

## Lettura
24. Criterio 1: rendimento annuo composto sopra lo SPY e discesa peggiore non più profonda, sul 2016-2024, netto dei costi, senza togliere gli interessi.
25. Criterio 2: tutti e due almeno 0,80: (a) `probabilita_di_battere_lo_spy` di `esame` (Sharpe oltre i contanti contro quello dello SPY); (b) probabilità con lo sconto per 3 versioni della serie differenza (strategia meno SPY).
26. Criterio 3: le azioni a caso si pescano fra le prime 250 del punteggio di oggi che erano nella lista del ribilanciamento precedente (lettura alla lettera), tante quante le entranti, senza ripetizioni; se sono meno, tutte. Seme 254. Vale per V1.
27. Criterio 4: `giudizio.py` sul risultato di `esame(x, spy, contanti=, sharpe_versioni=, n_versioni=3)`.
28. N-PORT: un'entrante prevista è «giusta» se è nel primo elenco del fondo con data dopo il ribilanciamento (31 luglio o 31 gennaio). Si conta anche quante erano assenti nell'elenco prima. La soglia di 40 su 100 si applica al primo numero. Le posizioni si riconoscono dal prezzo (valore / quote = chiusura grezza di quel giorno) e dal nome.

## Difetto noto e NON corretto (scritto il 30 dicembre 2026, prima di ogni rendimento)
29. Alcune capitalizzazioni sono sbagliate: errori di unità nei bilanci (TWST, FRHC, RPAY, LSXMA), ADS non convertite (BGNE, cinese), e BRK.A accanto a BRK.B nella lista S&P. La correzione in `liste.py` è stata **bloccata dal controllo delle aree** (il comando usava un percorso corto) e, per l'incarico, non è stata rifatta con un altro strumento. Effetto sulle entranti previste (contato sui nomi noti): lista tipo MSCI 5 su 1.243 (TWST 1, FRHC 1, BGNE 3), lista S&P 5 su 954. Possono esserci altri errori non visti: il controllo delle capitalizzazioni sospette stava nello stesso comando e non è stato eseguito.

## Corretto DOPO aver visto il primo giro (30 dicembre 2026, circa 21:30 UTC)
30. «Discesa peggiore non superiore»: il primo giro confrontava le due discese con una tolleranza di 0,000000000001, mai dichiarata. La discesa del conto (marzo 2020, fuori da ogni evento) è identica a quella dello SPY salvo un residuo di arrotondamento di 0,00000000006 (meno di un centesimo), che faceva fallire il criterio 1 di V1 e di tutti i 100 giri a caso. Tolleranza portata a 0,000001. Nessun rendimento cambia. Cambia l'esito dei punti 1 e 3. Le righe del primo giro restano in `varianti.csv`.
