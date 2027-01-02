# Prova 91 (forex): i risparmiatori giapponesi remano contro il movimento, e poi devono uscire

Scritta il 2 gennaio 2027 da strategy-scout-forex, prima di ogni rendimento e senza vedere i risultati di altre prove.

## La domanda in una riga
Dopo una giornata forte, il numero di posizioni aperte dai piccoli risparmiatori sulla borsa di Tokyo dice se il movimento continua (loro si sono messi contro) o torna indietro (loro sono stati buttati fuori)?

## Perché dovrebbe funzionare
La borsa finanziaria di Tokyo ha un mercato di valute per piccoli risparmiatori, Click365, e pubblica ogni mattina quante posizioni sono rimaste aperte il giorno prima, coppia per coppia.
1. **Remano contro.** Quando una coppia sale vendono, quando scende comprano. Chiudono presto i guadagni e tengono le perdite. Così assorbono una parte del movimento: il prezzo si ferma prima di dove andrebbe da solo. E chi è rimasto dalla parte sbagliata dovrà uscire più avanti, **nello stesso verso** del movimento. Quindi: giornata forte con la folla che si è messa contro → **si segue**.
2. **Vengono buttati fuori.** Quando la perdita supera la garanzia l'intermediario chiude da solo. Quel giorno le posizioni aperte calano di colpo e il prezzo va contro di loro più del dovuto; finite le chiusure, la spinta non c'è più. Quindi: giornata forte contro la folla con le posizioni che crollano → **si va contro il movimento**.

Chi paga: nel primo caso chi tiene una perdita sperando che torni; nel secondo chi è chiuso di forza.

**Dato mai usato**: le posizioni aperte giornaliere di Click365, gratis dal luglio 2005, in giapponese.

**Fonti**
* 向山由依, 菊田直也, 鷲見和昭 (Mukoyama, Kikuta, Washimi), Banca del Giappone, rassegna 2018-J-8, 20 novembre 2018 (in inglese 18-E-3): chi tiene la posizione un giorno o più **va contro il movimento**; chi sta dentro la giornata a volte lo segue. E i clienti della borsa di Tokyo sono proprio i primi: gli scambi di un mese valgono circa una volta le posizioni aperte, contro circa settanta volte presso gli intermediari privati.
* 岩壷健太郎 (Iwatsubo), Università di Kobe, 証券アナリストジャーナル, 54, 4, 2016, pagine 35-43, e progetto 25380396 (letto il riassunto): sui conti veri dei clienti giapponesi, chi tiene le perdite e chiude presto i guadagni è chi più spesso viene chiuso di forza.
* 新見朋広 (Niimi), Banca del Giappone, rassegna 2016-J-9, citata dalla 2018-J-8: le chiusure forzate allargano i movimenti bruschi.
* 池辺雪子 (Ikebe), operatrice privata, マネーポストWEB, 10 maggio 2018, https://www.moneypost.jp/276009/2/: legge le posizioni di Click365 proprio così. I compratori hanno incassato al rialzo, i venditori in perdita non escono, quindi il dollaro può ancora salire.
* **Contro, primo**: Maiko Koga, Banca del Giappone, *Economics Bulletin*, 36, 1, 2016: in un'altra raccolta di dati i privati giapponesi **seguono** il movimento, soprattutto quando vendono. Per questo il controllo 3 guarda da che parte va la folla di questa borsa prima di ogni rendimento.
* **Contro, secondo**: Kaniel, Saar e Titman (*Journal of Finance*, 2008): sulle azioni americane i privati che vanno contro il movimento vengono **premiati** nel mese dopo. Se vale anche qui, la gamba che segue perde.
* Nessuno studio trovato misura questa regola sulle valute: il guadagno atteso è un ragionamento, non un numero pubblicato.

**Parenti** (solo nomi): la 74 (la mattina di Tokyo dopo un crollo si compra quello che i giapponesi sono costretti a vendere), la 23, la 25 e la 65 (la folla degli speculatori americani), la 56 (dopo una giornata molto forte si segue). La domanda è diversa: la 74 immagina le chiusure dal solo prezzo, qui si contano; le americane guardano una volta a settimana un altro gruppo di persone; la 56 segue sempre, qui il verso lo decide quello che ha fatto la folla.

## I dati
| Dato | Da dove | Quando è noto |
|---|---|---|
| Posizioni aperte, scambi, prezzo di chiusura, interessi, per coppia e per giorno | borsa finanziaria di Tokyo, `tfx.co.jp`, un file al giorno, gratis, lettura automatica permessa. Programma pronto e provato: `/home/user/agentic_trading_system/forex/ricerca/prova_091/scarica_tokyo.py` (dal 1° luglio 2015, mezz'ora) | il giorno della borsa finisce alle **17:00 di New York**, come il nostro. Il file porta scritta la sua ora: fra le **5:10 e le 7:50 di Tokyo della mattina dopo** in tutti i 2.406 file guardati (ottobre 2015 - dicembre 2024). Il sito dice «di norma la mattina del giorno lavorativo dopo»: quando il file compare davvero sul sito non si può controllare all'indietro |
| Prezzi a un minuto | `forex/ricerca/dati.py` | subito |
| Spese | `forex/ricerca/spese.py` | |

La borsa pubblica il **totale** delle posizioni aperte (per ogni comprato c'è un venduto), non da che parte sta la folla: il verso si stima al punto 4. Manca un solo file, il 30 giugno 2020, oltre ai primi giorni di gennaio in cui la borsa è chiusa.

## Le coppie, decise prima
Coppie di Click365 presenti anche nelle nostre 48, con almeno 1.500 contratti aperti (mediana ottobre-dicembre 2015, cioè prima degli anni della prova) e una spesa sotto 5 punti base a quell'ora. Sono **dodici**: USDJPY, EURJPY, GBPJPY, AUDJPY, NZDJPY, CADJPY, CHFJPY, EURUSD, GBPUSD, AUDUSD, NZDUSD, EURAUD. Resta fuori ZARJPY (18 punti base a giro a quell'ora).
Accanto, **ognuna da sola** (posizione 1 volta il conto), contando nella probabilità tutte le 19 provate: le dodici più ZARJPY, USDCAD, GBPAUD, USDCHF, EURCHF, EURGBP e GBPCHF. Per le altre 29 delle 48 la borsa di Tokyo non ha il dato.
**Esposizione**: sette coppie su dodici hanno lo yen. Non sono sette scommesse diverse: c'è un limite apposta, sotto.

## La regola, giorno per giorno
Per ogni coppia, con il file del giorno di scambio `t`:
1. **Movimento** `r` = logaritmo della chiusura di `t` diviso quella del file prima (prezzi del file). **Forza** `z` = `r` diviso la deviazione tipica di `r` negli ultimi 60 file prima di `t` (almeno 40).
2. **Cambio delle posizioni** `o` = logaritmo delle posizioni aperte di `t` diviso quelle del file prima. Se supera 0,5 in più o in meno è un salto contabile: quel giorno la coppia non dà segnali.
3. **Quanto è insolito** `w` = (`o` − mediana) diviso (1,4826 × scarto mediano assoluto), sugli ultimi 120 file prima di `t` (almeno 40).
4. **Da che parte sta la folla** `F`, fra −1 (tutta venduta) e +1 (tutta comprata). Si tiene un conto dei contratti `N`, da zero il primo giorno. Ogni giorno: se le posizioni aperte calano, `N` cala nella stessa proporzione; se aumentano, le nuove si contano **contro** il movimento: `N = N − z × contratti nuovi`, con `z` tagliato fra −1 e +1. Poi `F = N / posizioni aperte`. Nei segnali si usa l'`F` del file **prima**.
5. **Giornata forte**: valore assoluto di `z` da 1 in su. Allora:
   * `w` da **+1** in su (la folla è entrata contro): **si segue**, lato = segno di `r`;
   * `w` da **−1** in giù e `F` dalla **stessa parte** di `r`, almeno 0,10 in valore assoluto (la folla ha incassato presto): **si segue**, lato = segno di `r`;
   * `w` da **−1** in giù e `F` dalla **parte opposta** a `r`, almeno 0,10 in valore assoluto (la folla è stata buttata fuori): **si va contro**, lato = segno opposto di `r`;
   * negli altri casi niente.
6. **Entrata**: a mercato al primo prezzo dalle **10:05 di Tokyo** del giorno lavorativo dopo (1:05 di Greenwich tutto l'anno, 20:05 o 21:05 di New York della sera prima), entro 5 minuti. È dopo il cambio fissato delle 9:55 e lontano dalle ore con la spesa per 3.
7. **Uscita**: a mercato alle 10:05 di Tokyo del **terzo giorno lavorativo** dopo l'entrata; oppure prima, con un ordine a stop a 2,5 volte la deviazione tipica del punto 1.
8. **Segnale nuovo con la posizione aperta**: stesso verso, si allunga l'uscita a tre giorni dal nuovo segnale senza aggiungere, con la protezione di prima; verso opposto, si chiude e si apre l'altro allo stesso istante (due spese).

Giorno lavorativo = da lunedì a venerdì, tolti il 25 dicembre e il 1° gennaio. Il Giappone non ha l'ora legale.
**Quote**: valore della posizione = conto × 0,4% diviso la deviazione tipica giornaliera (con 0,5% fa 0,8 volte il conto), al massimo 1,5 volte il conto per coppia. Somma di tutte al massimo **5 volte il conto**; esposizione netta sullo yen al massimo **3 volte il conto**. Se non c'è posto, prima i segnali con `|z| × |w|` più grande; l'ultimo prende quello che resta.
**Spese**: `spese.differenza` all'ora in cui si compra, `spese.scarto` a ogni ordine, `spese.notte` per ogni notte (tripla il mercoledì). Media 2016-2024 alle 10:05 di Tokyo, scarto compreso, in punti base per giro: EURUSD 1,5; USDJPY 1,6; EURJPY 1,9; GBPUSD 2,0; AUDJPY 2,2; GBPJPY, CADJPY, CHFJPY, EURAUD 2,5; AUDUSD 2,6; NZDJPY 2,7; NZDUSD 2,9.
**Cosa manca**: se il file di Tokyo manca, quel giorno non si entra. I prezzi per guadagni e protezioni sono sempre i nostri, mai quelli del file. Un'uscita senza prezzo si fa al primo prezzo dopo e si conta a parte.

## Le versioni
* **A (fissata)**: tutte e tre le righe del punto 5.
* **B**: solo «si segue» (le prime due).
* **C**: solo «si va contro» (la terza).

## I casi, contati il 2 gennaio 2027 senza guardare nessun rendimento
Le dodici coppie insieme, con i file dal 1° ottobre 2015:
| Anno | Giornate forti | Folla entrata contro | Folla che ha incassato | Folla buttata fuori | Salti scartati |
|---|---|---|---|---|---|
| 2016 | 874 | 203 | 137 | 50 | 32 |
| 2017 | 866 | 236 | 182 | 23 | 10 |
| 2018 | 990 | 287 | 211 | 34 | 1 |
| 2019 | 803 | 217 | 155 | 37 | 6 |
| 2020 | 896 | 296 | 211 | 33 | 8 |
| 2021 | 946 | 268 | 197 | 41 | 4 |
| 2022 | 1.022 | 262 | 212 | 61 | 9 |
| 2023 | 837 | 190 | 135 | 45 | 11 |
| 2024 | 874 | 229 | 99 | 52 | 9 |

In media **456 segnali l'anno** (414 da seguire, 42 contro), in 147-197 giorni diversi l'anno; 2,6 coppie insieme nello stesso giorno; 4,4 posizioni aperte in media, al massimo 12 prima dei limiti.

## I controlli prima di ogni rendimento
1. File presenti: almeno 250 giorni l'anno; l'ora scritta dentro ogni file è prima delle 9:30 di Tokyo del giorno dopo, altrimenti quel giorno si salta.
2. Chiusure del file contro i nostri prezzi alle 17:00 di New York: distanza mediana sotto 5 punti base per ogni coppia, e più piccola allo stesso giorno che spostando il file di un giorno avanti o indietro (prova dell'orologio).
3. La folla va davvero contro? Per ogni coppia e anno, il legame fra `o` e il valore assoluto di `z`, e la media di `F`: si scrive se le valute con interessi alti risultano comprate contro yen, come tutti raccontano. È una descrizione, non un permesso.
4. I conteggi della tabella si ritrovano entro il 5% (il programma che li ha fatti partiva da ottobre 2015 invece che da luglio).
5. Tre operazioni a caso rifatte a mano (una per riga del punto 5): ora, prezzi, spese, interessi, protezione.
6. Niente futuro: il segnale di dieci giorni a caso rifatto con i file tagliati a quel giorno è identico.

## L'esame
Serie giornaliera del conto sul 2016-2024, valutata ogni giorno alle 17:00 di New York. Passa se: guadagno positivo dopo tutte le spese, **nessun anno del 2016-2024 in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni di questa prova (`esame.esame`).
Accanto, senza decidere: mesi in guadagno su 100; le tre righe del punto 5 separate; **la stessa regola senza la folla** (tutte le giornate forti seguite: se fa come la A il dato nuovo non serve); entrata alle 16:30 di Tokyo, nel caso il file arrivi tardi sul sito; uscita dopo 1 e 5 giorni; spesa doppia; quota di guadagno che viene dallo yen; perdita peggiore dentro il giorno; i giorni 7 ottobre 2016, 3 gennaio 2019 e 5 agosto 2024. Per il 15 gennaio 2015 (franco), prima degli anni della prova: quanto avrebbe perso la posizione più grande ammessa su CHFJPY, a mano.

**Nel 2025-2026** (stesso codice, una volta sola) passa se: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte quella del 2016-2024.

## Il conto a mente
* **Quante**: 456 segnali l'anno; tolti quelli che allungano una posizione già aperta, circa **350 operazioni** (stima).
* **Quanto costa una**: 2,3 punti base fra prezzi e scarto più quattro notti di margine dell'intermediario (0,9): **3,2 punti base**. La differenza dei tassi si incassa o si paga secondo il lato: a zero in media.
* **Quanto può dare**: in tre giorni queste coppie si muovono in media di circa 80 punti base. Se la folla sposta la bilancia di un ottavo (10 punti base) ne restano 6,8 puliti: 6,8 × 0,73 volte il conto × 350 = **circa 17 punti l'anno**. Con metà dell'effetto **circa 5**. Con un terzo si va in pari.
* **Come può chiudere ogni anno in guadagno**: la folla va contro ogni anno, non solo quando c'è una direzione, e i segnali sono più di 350 in ogni anno; la terza riga aiuta negli anni degli scossoni.
* **Probabilità che passi tutto l'esame: circa 6 su 100.** L'effetto sulle valute non è mai stato misurato e sette coppie su dodici sono quasi la stessa scommessa sullo yen.

## Cosa la farebbe fallire
I clienti della borsa di Tokyo sono troppo pochi per spostare il prezzo e il dato non aggiunge niente alla giornata forte; i privati vengono premiati invece di pagare, come sulle azioni americane; il guadagno è tutto nello yen debole del 2021-2024; la stima del verso della folla è sbagliata proprio quando serve.
