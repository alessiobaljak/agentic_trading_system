# Risultati della prova 270 (GB1): G1, G11 e G1 neutra su Bybit

### Riepilogo
Esito secondo l'esame scritto prima: **non promettente**, tutte e tre. Sul 2022-2024 (giudicato dal 3 gennaio 2022, perché nel 2021 l'universo di Bybit ha
meno di 60 monete in tutti i 52 lunedì) nessuna ha ogni anno positivo (il 2022 è negativo per tutte), il t robusto è sotto 1 e la probabilità che non
sia fortuna è sotto 0,02. Le stesse regole su Binance, sugli stessi giorni e con lo stesso codice, danno Sharpe 1,45-1,51. Il codice con i dati di Binance
ridà le tre prove originali nel lordo e nel funding al giorno (differenza 1e-16) una volta uniti i rilanci BNX e TLM; le spese a limite differiscono un po'
(vedi sotto). Il verdetto di credibilità non è mio.

### La prova come è scritta e scala di tempo
Regole: `research/programma7/DUECENTOSETTANTESIMA.md` (b1f1707, corretta in c0e3015). Universo di ogni giorno, segnale, banda e pesi come nelle prove 57, 69, 88,
con le 100 monete di Bybit più scambiate nei 30 giorni prima (storia minima 200 giorni = `terza.STORIA_MIN`, volume minimo 2 milioni), fuori le monete stabili;
esposizione 300% (pesi x 1,5), niente stop del conto, costi di Bybit (0,055% a mercato più scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre), funding di Bybit
sommato per giorno UTC. Scala di tempo: decisione e conto ogni giorno alle 00:00 UTC, conti sommati per settimana (lunedì-domenica) per l'esame; Sharpe su 365 giorni
dai rendimenti giornalieri. Dati: solo i file Bybit 2020-2024 (nessun file 2025 o 2026 aperto). Ultimo giorno: domenica 29 dicembre 2024 (ultima settimana intera).

### Implementazione (file, commit)
`research/programma7/duecentosettantesima.py` (non ancora committato; usa HEAD al momento dell'esecuzione, scritto nel registro). Riusa il codice delle prove originali:
`prima.universo_del_giorno`, `ventiquattresima.pesi_banda`, `tredicesima.segnale_fresco`, `programma7.ventiquattresima.beta_delle_monete` e `scala_neutra`, `terza.conto`,
`cinquantaseiesima.spese_a_limite`. Il pannello di Bybit è una copia del `pannello_bybit` della 269 (senza leggerlo dal suo file in modifica) con in più le monete stabili
fuori (USDC, BUSD, FDUSD, USDE, TUSD, DAI, USDP, USD1, PYUSD). Risultati: `risultati_duecentosettantesima/` (`giorni_G1.csv.gz`, `giorni_G11.csv.gz`, `giorni_G1N.csv.gz` con
`giorno`, `rendimento`, `capitale_fine_giorno` composto da 1 dal 4 gennaio 2021; `risultati.json`, `esame.json`).

### Varianti provate
3 varianti (G1, G11, G1N su Bybit), più 6 controlli di parità con Binance. Registro: `research/trials/duecentosettantesima.csv`. Il programma è stato lanciato due volte
(la prima con un controllo meno dettagliato): le righe della prima corsa restano, con gli stessi numeri delle tre varianti.

### Risultati
Controllo (Binance, 200%, a limite, lunedì-domenica 2021-2024):
* Pannello com'è oggi (rilanci separati): il lordo differisce in 104 giorni del 2023 (BNX e TLM, come trovato dalla 269), fino a 0,4 punti in un giorno.
* Con il vecchio BNX e il vecchio TLM uniti ai nuovi (in memoria): lordo, funding e giri identici su tutti i 1456 giorni (differenza max 1e-16); anche G1 tutto a mercato
  identico a `settimane_G1_mercato` (208 settimane, 1e-16). G11 e G1N identici nel lordo e nel funding sulle 208 settimane.
* Le spese a limite no: differiscono in 1284 giorni su 1456 (G1), fino a 0,5 punti nel giorno 1 (XMR: oggi il limite non si esegue perché il minimo è uguale all'apertura; allora sì).
  Somma delle spese 0,2517 contro 0,2627 (G1), 0,3854 contro 0,4014 (G11), 0,2472 contro 0,2586 (G1N); netto somma 2,186 contro 2,175 (G1), correlazione 0,99995. Causa probabile
  (non verificata): le candele a 1 ora lette oggi non sono quelle di ottobre. Non tocca Bybit, che è tutto a mercato.

Monete nell'universo di Bybit (media per anno, lunedì): 2020 0,3; 2021 4,4; 2022 43,7 (11-79); 2023 89,1 (57-100); 2024 100.

Tre su Bybit, dal 3 gennaio 2022 (1092 giorni, 300%, tutto a mercato), conto composto giorno per giorno:

| | guadagno l'anno | Sharpe 365 | discesa a fine giorno | 2022 | 2023 | 2024 | t robusto | probabilità | spese l'anno | esame |
|---|---|---|---|---|---|---|---|---|---|---|
| G1 | +20,3% | 0,66 | -47,5% | -20% | -5% | +129% | 0,98 | 0,02 | 15,2% | non promettente |
| G11 | +13,6% | 0,52 | -43,1% | -23% | +18% | +62% | 0,89 | 0,01 | 21,4% | non promettente |
| G1N | +17,3% | 0,61 | -47,6% | -32% | +4% | +129% | 0,78 | 0,02 | 15,0% | non promettente |

Le stesse su Binance, stessi giorni (con le ordini a limite come le prove; a mercato fra parentesi, la stessa esecuzione di Bybit):

| | guadagno l'anno | Sharpe 365 | discesa | 2022 | 2023 | 2024 | spese l'anno |
|---|---|---|---|---|---|---|---|
| G1 | +61,1% (54,4%) | 1,51 (1,39) | -42,2% | +51% | +7% | +158% | 9,8% |
| G11 | +59,1% (47,9%) | 1,50 (1,29) | -40,9% | +85% | +8% | +100% | 14,7% |
| G1N | +53,0% (46,6%) | 1,45 (1,32) | -34,9% | +22% | +15% | +154% | 9,6% |

Correlazione fra Bybit e Binance a limite (giorni; settimane): G1 0,50; 0,46, G11 0,49; 0,51, G1N 0,47; 0,48 (a mercato quasi uguali).
Miscela metà e metà (un conto per borsa, ribilanciata ogni giorno), con Binance a limite: G1 +41,8%, Sharpe 1,21, discesa -38,5%; G11 +36,9%, 1,13, -35,3%; G1N +36,1%, 1,17, -30,6%.
Con Binance a mercato: G1 +38,8%, 1,15; G11 +32,0%, 1,01; G1N +33,3%, 1,10. La miscela ha Sharpe più basso della sola Binance in tutti e tre i casi.
Monete scelte almeno una volta (273 per ognuna delle tre) senza il perpetuo su Binance per nome: 24, circa il 4,8% del peso assoluto di G1 (4,6% G11, 4,8% G1N); elenco in `risultati.json`
(per esempio 10000SATS, 1000BTT, MNT, CRO, BEAM, CTC; alcune sono solo nomi diversi: 10000SATS contro 1000SATS di Binance, SHIB1000 contro 1000SHIB, DOG, TURBO).

### Variante migliore e sua sensibilità
Fra le tre su Bybit la migliore per Sharpe è G1 (0,66), ma nessuna passa: la differenza fra le tre è dentro il rumore (t sotto 1). La sensibilità alle varianti vicine non si è
provata: non sono previste dalle regole.

### Anomalie e possibili errori di motore o dati
* Bybit nel 2022 ha in media 43,7 monete contro le 100 di Binance (storia minima di 200 giorni su dati che cominciano nel 2020-2021): il 2022 negativo può dipendere dall'universo piccolo, non solo dalla borsa. Il 2024 (100 monete) è positivo per tutte.
* Il controllo delle spese a limite non è identico (sopra). Non ha effetto su Bybit, ma Binance a limite oggi non coincide con i file originali nelle spese (-4% di spese).
* Per Bybit il motore della 56 (ordini a limite con le candele a 1 ora) non si poteva eseguire; fatto tutto a mercato, come dicono le regole. Il confronto più giusto con Binance è quindi la colonna a mercato.

### Varianti non previste che proporrei (non eseguite)
Rifare con la storia minima di Bybit più corta (30 giorni come nella 269) per vedere quanto del 2022 dipende dall'universo piccolo; Binance e Bybit insieme in un solo universo.

### Domande aperte
1. Lettura scelta: il beta di G1 neutra è calcolato come nella prova 88 (verso la media dell'universo del giorno, non verso Bitcoin di Bybit come dice la riga dei dati delle regole): la prova 88 e la sua frase «verso la media dell'universo» sono più vicine all'originale.
2. Lettura scelta: i giorni vanno dal 4 gennaio 2021 al 29 dicembre 2024 (ultima settimana intera), non fino al 31 dicembre.
3. Lettura scelta: «G1 su Binance sugli stessi giorni» è calcolata con il mio codice sul pannello di Binance (a limite, e a mercato), perché il file originale dà solo G1 al 200% e G11 e G1N solo per settimana; il controllo mostra che coincidono nel lordo e nel funding.
4. Lettura scelta: stabili escluse con un elenco di nove nomi (in Bybit esistono solo BUSD, FDUSD, USDC, USDE).
5. Il controllo non è identico nelle spese a limite (causa probabile le candele a 1 ora cambiate dopo ottobre): da confermare dalla sessione principale se serve.
