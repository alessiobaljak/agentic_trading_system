# Prova 304 (CM): comprare il crollo di tutto il mercato mentre il Bitcoin è in rialzo, come compagna di F5

Regole scritte da strategy-scout il 26 dicembre 2026 (giro delle 20:17), rilette e adottate dalla sessione principale **prima di ogni calcolo della prova**. Idea 324.

**Da dichiarare**
* La stima è bassa (circa 5 USDT l'anno su 1.000). Lo scout la mette prima perché ha il precedente migliore fra le idee rimaste.
* **Numeri già visti** (la scelta ne è influenzata): la prova 4 (`programma6/RISULTATI_QUARTA.md`), long dopo il crollo di 4 ore di una moneta, 2021 - ottobre 2026: con il mercato in crollo il rimbalzo c'è, con la moneta che crolla da sola no (-2,0% a
  operazione, 1.326 operazioni); i 5 giorni migliori fanno il 56% del guadagno dei crolli di mercato. Prima ancora I-017c4 del programma 5 (+2,2% a operazione, p 0,0037 contro 0,0017).
* **Il periodo chiuso non è pulito** per questa famiglia: la prova 4 e I-017 hanno già visto il 2025-2026. Non si apre come conferma: chi passa si conferma solo in avanti.
* Nuovo rispetto ad allora: il filtro del rialzo, le monete grandi, i costi confermati, il giudizio come compagna di F5. La prova 112 (crollo di un'ora con posizioni in calo) rende +0,15% a operazione, p 0,33.

## 1. Il perché
In un rialzo molti comprano con la leva. Quando il prezzo scende di colpo vengono chiusi a forza e vendono a qualunque prezzo (Brunnermeier e Pedersen, RFS 2009, sulle spirali di liquidità). Perde chi è liquidato; continua perché in ogni rialzo la leva torna. Chi compra in quelle ore è pagato
per prendere il rischio che la discesa continui.
**Contro**: pochi giorni fanno il risultato; nel 2022 il precedente è quasi a zero; il 10 ottobre 2025 (visto nella prova 4) è andato al contrario; non è detto che guadagni nelle settimane di forte rialzo.

## 2. Dati e periodo
Solo sviluppo, 4 gennaio 2021 - 29 dicembre 2024 (`research/VAULT.md`): candele a 1 ora (`vault.ore_sviluppo`), pannello giornaliero (`vault.pannello_sviluppo`), funding vero.

## 3. Il segnale (uguale per tutte le varianti)
* Ora t = candela che si apre in t; tutto si conosce alla sua chiusura. `lc` = logaritmo della chiusura; sigma = scarto tipo dei rendimenti orari di `lc` nelle 720 ore fino a t compresa (almeno 500);
  `z4(t) = (lc(t) - lc(t-4)) / (sigma(t-4) * 2)`. È la formula della prova 4. Buchi: griglia delle ore intera, senza riempire.
* **Crollo di mercato**: `z4` del perpetuo BTCUSDT <= -3 (la soglia con cui la prova 4 chiamava il mercato in crollo, non ritoccata).
* **Rialzo**: la chiusura giornaliera di BTCUSDT del giorno prima di quello di t è sopra la media delle ultime 100 chiusure giornaliere, quella compresa (l'interruttore delle prove 205-207).
* Dopo un segnale, quelli delle 12 ore dopo si saltano (si conta dall'ora del segnale accettato).

## 4. Esecuzione e costi
Acquisto all'apertura dell'ora t+1, vendita alla chiusura dell'ora t+12. Esposizione 100% del conto dentro, zero fuori; capitale composto evento dopo evento.
Commissioni 0,05% a mercato in entrata e in uscita; scarto 0,01% su BTC, ETH e SOL e 0,02% sulle altre; funding di ogni pagamento dopo l'entrata fino all'uscita compresa. Una moneta senza la candela t+1 si salta; se le candele finiscono prima di t+12, si esce all'ultima chiusura.

## 5. Varianti (3, nessuna scelta dopo)
* **CM-A**: Bitcoin ed Ether, metà ciascuno.
* **CM-B**: il paniere delle 20 più scambiate, definito e costruito come nella prova 295 (stesso codice, con almeno 15 monete su 20 con le ore), parti uguali.
* **CM-C**: le monete fra le 100 di F5 della settimana con il proprio `z4(t) <= -5`, stessa formula; a ognuna il minore fra il 10% e 100%/numero; il resto in contanti.

## 6. Controlli (scritti prima; si leggono in quest'ordine)
* **Cancello 0** (prima di ogni rendimento): almeno 40 giorni diversi con un acquisto e almeno 5 in tre anni su quattro; sotto, «inconcludente». Contati dallo scout senza rendimenti (A e B): 78 eventi in 76 giorni; 2021: 23, 2022: 2, 2023: 26, 2024: 27. C si conta in verifica.
* **Ore a caso**: per ogni evento un'ora d'entrata dello stesso anno, con il rialzo acceso e senza segnale nelle 12 ore prima (compresa quella), stessa durata e stesse monete (in C le monete dell'evento); 1.000 estrazioni, seme 304. La media netta per evento deve superare il 95° percentile.
* **Scarto largo**: rifare con scarto 0,15% a lato (quello della prova 4). Per passare la media netta per evento resta sopra zero.
* **F5 con altro nome**: solo acquisto e ore contate, la quota di monete in comune non si usa; si riportano le correlazioni settimanali con F5, F5 con la tendenza, Bitcoin e F5 + 20% Bitcoin.

## 7. Esame e lettura (settimane lunedì-domenica; l'evento conta nella settimana dell'uscita)
1. **Da sola**: `asticella.esame(nuove, candidate)["candidate"][nome]["in_vigore"]` con le 3 varianti nel conto (famiglia nuova «crollo di mercato nel rialzo»), ogni anno positivo, t robusto da 3.
2. **Come compagna** (regola del 15 dicembre, prova 224): **80% F5 + 20% variante**, quota fissa, riportata ogni lunedì; base `risultati_duecentocinquantasettesima/base_F5.csv.gz`. Passa solo con tutte: (a) Sharpe a 52 settimane almeno 0,10 sopra F5 da sola; (b) discesa più grande non più profonda;
   (c) anni negativi non più di F5; (d) Sharpe sopra **F5 + 20% Bitcoin** e discesa non più profonda della sua (stessa base); (e) il guadagno di Sharpe sopra il 95° percentile di quello con le settimane della variante mescolate (200 giri, seme 304).
   Scritto accanto, senza cambiare il verdetto: gli stessi criteri con la base F5 con la tendenza (`risultati_duecentottantanovesima/confronto_T1s_F5.csv.gz`) e la miscela 70/30.
3. **Promettente** = controllo delle ore a caso e scarto largo passati, e poi il punto 1 o il punto 2. Chi è promettente va dal revisore; la conferma è solo in avanti.

## 8. Si riporta (descrittivo)
Per variante e per anno: eventi, media e mediana lorde e nette, quota in guadagno, composto, discesa oraria, evento peggiore, i 5 giorni migliori e il risultato senza; rendimento della variante e della miscela nelle settimane con il Bitcoin sopra +5% e sotto -5%; spese e funding.
Senza verdetto e da non adottare: la stessa serie senza il filtro del rialzo.

## 9. Consegna
`trecentoquattresima.py`, `RISULTATI_TRECENTOQUATTRESIMA.md`, `risultati_trecentoquattresima/`, `research/trials/trecentoquattresima.csv`. A schermo al massimo 20 righe. Prima del calcolo la verifica di strategy-researcher chiude le ambiguità.

## Chiuso prima del calcolo (26 dicembre 2026; verifica in `verifica_trecentoquattresima.md`, nessun rendimento guardato)
* **Cancello 0**: CM-A e CM-B passano, 77 eventi in 75 giorni (21, 2, 25, 27 per anno; il 78° contato dallo scout è del 2 gennaio 2021, prima del periodo). **CM-C non passa** (31 giorni, ne servono 40): **inconcludente**, nessun rendimento
  calcolato nemmeno come descrizione; l'esame si fa con le sole serie di A e B, la riga di C resta nel registro delle varianti.
* **Tempi**: nuovo segnale da t+12; prima il filtro del rialzo, poi la pausa. Il rialzo si legge sul giorno prima di quello in cui si apre la candela t; il paniere delle 20 nel giorno di t. Uscita alla chiusura di t+12. Settimana e anno sono
  quelli dell'uscita; segnali dal 4 gennaio 2021, uscite entro il 29 dicembre 2024.
* **Costi e funding** come nella prova 295. Scarto largo: 0,15% di scarto più 0,05% di commissione a lato.
* **Ore a caso**: nessun segnale da t'-12 a t' comprese, stesse monete e pesi dell'evento, seme 304.
* **Compagna**: solo i criteri (a)-(e); Bitcoin al 20% calcolato come nella 295; la funzione delle settimane mescolate è una copia di quella della 295 con seme 304 e senza il limite di correlazione. Esame: `asticella.esame` com'è, la famiglia la decide la correlazione.
