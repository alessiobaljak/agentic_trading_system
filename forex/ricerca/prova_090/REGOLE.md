# Prova 90 (forex): il movimento che le opzioni pagano si segue, quello che non pagano si vende

Scritta il 2 gennaio 2027 da strategy-scout-forex, prima di ogni rendimento e senza vedere i risultati di altre prove.

## La domanda in una riga
Dopo una giornata forte di una coppia, il prezzo delle opzioni su quella coppia dice se il movimento continua o torna indietro nei tre giorni dopo?

## Perché dovrebbe funzionare
Un'opzione è un'assicurazione contro un movimento del cambio. Il suo prezzo, scritto come «volatilità attesa» in per cento l'anno, sale quando qualcuno ha davvero paura o ha davvero bisogno di coprirsi.
* **Il movimento pagato**: il cambio si muove forte e le assicurazioni diventano **più care di quanto succede di solito dopo un movimento così**. Vuol dire che chi deve coprirsi compra protezione anche a prezzo alto, e che le banche che gliel'hanno venduta sono scoperte: per non perdere devono comprare la valuta che sale e vendere quella che scende. Spingono ancora nella stessa direzione. Chi paga: chi si copre tardi e la banca che insegue.
* **Il movimento non pagato**: il cambio si muove forte ma le assicurazioni **non rincarano, o costano meno del solito**. Nessuno ha cambiato idea sul futuro: a muovere il prezzo è stato chi doveva convertire in fretta. Chi gli ha dato la controparte si fa pagare, e il prezzo torna in parte indietro. Chi paga: chi aveva fretta.

**Dato mai usato**: la tabella della volatilità attesa di sette coppie per sei scadenze che l'agenzia giapponese MINKABU PRESS pubblica gratis, in giapponese, due volte al giorno dal novembre 2015 (fx.minkabu.jp, articoli «通貨オプション ボラティリティー»). Le serie storiche della volatilità attesa di solito si comprano; qui sono sparse in migliaia di articoli.

**Fonti**
* José Renato Haas Ornelas e Roberto Baltieri Mauad, Banco Central do Brasil, documento di lavoro 492, 2019 (poi *International Journal of Forecasting*, 35, 4): la volatilità attesa nelle opzioni prevede i cambi. La loro classifica fra valute sviluppate rende poco: 2,3% l'anno con Sharpe 0,33 (tabella 3). Per questo qui non si rifà la classifica: si usa la reazione del giorno, che è una domanda diversa e che loro non provano.
* 上田晃裕 (Ueda), Università metropolitana di Tokyo, 2026 (letto il riassunto): a un giorno e a una settimana la volatilità attesa prevede l'ampiezza dei cambi meglio del passato. Le opzioni sanno qualcosa proprio alle durate di questa prova.
* Video: YEN蔵 (田代岳, ex operatore di banche estere), «NYオプションカットで勝つ！為替のオプション情報をトレードに活かす方法», canale FXトレードルーム, circa 2023 (data esatta non verificata), https://www.youtube.com/watch?v=Vgd4eF0nqy4: come le coperture di chi vende opzioni spingono il cambio. Spiega il meccanismo; non è una prova di guadagno.
* **Contro**: Kato, Fukunaga e Yamada, Banca del Giappone, rassegna 2012-J-14, scrivono che i prezzi delle opzioni non servono necessariamente a prevedere il cambio. Nessuno studio trovato misura questa regola: il guadagno atteso sotto è un ragionamento, non un numero pubblicato.

**Parenti** (solo nomi): la 56 (dopo una giornata molto forte di una valuta la si segue per cinque giorni) e la 26 (la candela estrema che torna indietro). La domanda qui è diversa: loro scelgono sempre lo stesso verso guardando solo il prezzo; qui il verso lo decide il prezzo delle opzioni.

## I dati
| Dato | Da dove | Quando è noto |
|---|---|---|
| Volatilità attesa, 7 coppie, 6 scadenze | fx.minkabu.jp, gratis, senza registrazione, lettura automatica permessa dal sito. Programma pronto e provato: `/home/user/agentic_trading_system/forex/ricerca/prova_090/scarica_notizie.py` (prima `elenco`, circa 8.500 pagine in 3 ore e mezza, poi `tabelle`, circa un'ora) | la tabella della sera è fotografata verso le 17:00 di Tokyo (l'ora è scritta nell'articolo) ed è pubblicata di solito alle 17:27, sempre fra le 15:45 e le 18:40 negli articoli guardati |
| Prezzi a un minuto | `forex/ricerca/dati.py` | subito |
| Spese | `forex/ricerca/spese.py` | |

Controllato il 2 gennaio 2027: in un campione di 3.000 notizie prese da ogni anno fra il 2016 e il 2024 gli articoli sulla volatilità attesa sono 77 e ce ne sono in tutti gli anni; il primo trovato è del 6 novembre 2015; nei 42 giorni lavorativi fra il 2 agosto e il 30 settembre 2019 la tabella della sera c'è tutti i giorni, completa. Il Giappone non ha l'ora legale: le 18:45 di Tokyo sono sempre le 9:45 di Greenwich (9:45 o 10:45 di Londra, 4:45 o 5:45 di New York), lontano dalle ore in cui la spesa va per 3. **I testi e i numeri dell'agenzia restano nella cartella dei dati, mai nel repository.**

## Le coppie
Le sette che hanno la tabella, decise dal dato e non da un risultato: **dollaro-yen, euro-dollaro, euro-yen, sterlina-dollaro, sterlina-yen, dollaro australiano-dollaro, dollaro-franco**. Per le altre 41 la volatilità attesa non è pubblicata e la regola non si può scrivere. Accanto, ognuna delle sette da sola (posizione 1 volta il conto), contando nella probabilità tutte e sette.

## La regola, giorno per giorno
Per ogni coppia e ogni giorno con la tabella della sera (`t`), con `t'` la tabella della sera precedente:
1. **Giorni fra le due tabelle** `n`: giorni da lunedì a venerdì passati da `t'` a `t`. Se `n` è più di 4 non si fa niente.
2. **Movimento** `r` = logaritmo del prezzo all'ora della fotografia di `t` diviso il prezzo all'ora della fotografia di `t'` (prezzi di HistData così come sono; se l'ora manca vale 17:00 di Tokyo; l'ultimo prezzo non più vecchio di 10 minuti, altrimenti si salta).
3. **Quanto è forte**: `z = r / (V' × radice(n/260))`, con `V'` la volatilità attesa a un mese di `t'` (per esempio 8% = 0,08).
4. **Quanto sono rincarate le opzioni**: `v` = logaritmo della volatilità attesa a un mese di `t` diviso quella di `t'`.
5. **Quanto rincarano di solito**: per quella coppia, sulle ultime 250 tabelle **prima** di `t` (almeno 40), la retta dei minimi quadrati di `v` su una costante, su `max(z, 0)` e su `max(−z, 0)`. La sorpresa è `u = (v − valore della retta) / (deviazione tipica dei residui nella stessa finestra)`. Le salite e le discese hanno pesi diversi perché per lo yen le opzioni rincarano soprattutto quando sale.
6. **Giornata forte**: valore assoluto di `z` da 1 in su. Poi:
   * `u` da **+0,5** in su: **si segue**, lato = segno di `r`;
   * `u` da **−0,5** in giù: **si va contro**, lato = segno opposto di `r`;
   * in mezzo: niente.
7. **Entrata**: a mercato al primo prezzo dalle **18:45 di Tokyo** dello stesso giorno (entro 5 minuti, altrimenti si salta). Se l'articolo è uscito dopo le 18:40 quel giorno non si entra.
8. **Uscita**: a mercato alle 18:45 di Tokyo del **terzo giorno lavorativo** dopo l'entrata; oppure prima, con un ordine a stop a 2,5 volte il movimento atteso di un giorno (`V × radice(1/260)`, con `V` la volatilità attesa a un mese di `t`).
9. **Segnale nuovo con la posizione aperta**: stesso verso, si allunga l'uscita a tre giorni dal nuovo segnale, senza aggiungere e con la protezione di prima; verso opposto, si chiude e si apre l'altro allo stesso istante (due spese).

Giorno lavorativo = da lunedì a venerdì, tolti il 25 dicembre e il 1° gennaio.
**Quote**: valore della posizione = conto × 0,6% diviso il movimento atteso di un giorno (con volatilità attesa 8% fa 1,2 volte il conto), al massimo 2 volte il conto per coppia. Somma di tutte le posizioni al massimo **5 volte il conto**: se non c'è posto, prima i segnali con `|z| × |u|` più grande e l'ultimo prende quello che resta. L'esposizione netta su ogni valuta si scrive nei risultati: cinque coppie su sette hanno il dollaro, tre hanno lo yen.
**Spese**: `spese.differenza` all'ora in cui si compra, `spese.scarto` a ogni ordine, `spese.notte` per ogni notte (tripla il mercoledì). Medie 2016-2024 alle 18:45 di Tokyo, scarto compreso, in punti base per giro: euro-dollaro 1,4; dollaro-yen 1,6; euro-yen 1,7; sterlina-dollaro 1,8; dollaro-franco 2,1; sterlina-yen 2,3; australiano 2,5.
**Cosa manca**: nelle feste giapponesi non c'è la tabella e non si entra; le posizioni aperte si chiudono lo stesso al loro giorno. Un'uscita senza prezzo si fa al primo prezzo dopo e si conta a parte.

## Le versioni
* **A (fissata)**: tutte e due le gambe.
* **B**: solo «si segue» (`u` da +0,5).
* **C**: solo «si va contro» (`u` da −0,5).

## I controlli prima di ogni rendimento
1. Giorni con la tabella per anno: almeno 220 su circa 243 giorni lavorativi giapponesi. Sotto i 200 in un anno ci si ferma e si dice.
2. Numeri possibili: ogni valore fra 1 e 60; una tabella identica alla precedente in tutti i 42 numeri è vecchia e quel giorno si salta; un solo numero che salta di oltre il 40% mentre le altre scadenze della stessa coppia si muovono meno del 10% è un errore di battitura e si salta la coppia quel giorno.
3. La tabella parla del cambio giusto. In media sulle sette coppie: il legame fra volatilità attesa a un mese e ampiezza vera dei 21 giorni prima è almeno 0,5; il legame fra `v` e il valore assoluto di `z` è più alto allo stesso giorno che spostando la tabella di un giorno avanti o indietro (prova dell'orologio).
4. Casi: quanti segnali per anno, per gamba e per coppia. Sotto **100 segnali l'anno** in media ci si ferma prima dei rendimenti.
5. Tre operazioni scelte a caso rifatte a mano: ora, prezzi, spese, interessi, protezione.
6. Niente futuro: il segnale di dieci giorni a caso rifatto con i dati tagliati a quel giorno è identico.

## L'esame
Serie giornaliera del conto sul 2016-2024, valutata ogni giorno alle 17:00 di New York. Passa se: guadagno positivo dopo tutte le spese, **nessun anno del 2016-2024 in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80 contando le tre versioni di questa prova (`esame.esame`).
Accanto, senza decidere: mesi in guadagno su 100; le due gambe separate; **la stessa regola senza opzioni** (tutte le giornate forti seguite, e tutte vendute: se una delle due fa come la A, il dato nuovo non serve); uscita dopo 1 e 5 giorni; spesa doppia; quota di guadagno per valuta ed esposizione massima su yen e dollaro; perdita peggiore dentro il giorno; i giorni 7 ottobre 2016, 3 gennaio 2019 e 5 agosto 2024 (il 15 gennaio 2015 viene prima dei dati: si dice solo quanto avrebbe perso una posizione piena contro il franco).

**Nel 2025-2026** (stesso codice, una volta sola) passa se: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte quella del 2016-2024.

## Il conto a mente
* **Quante**: contati il 2 gennaio 2027 su 42 giorni di agosto e settembre 2019, senza guardare nessun rendimento: 24 giornate forti ogni 100 e 44 segnali su 287 casi (22 da seguire, 22 contro), in proporzione **circa 258 l'anno**. È una stima: la retta era calcolata sugli stessi 42 giorni. Tolti quelli che allungano una posizione aperta restano circa **220 operazioni**.
* **Quanto costa una**: 2 punti base fra prezzi e scarto più quattro notti di margine dell'intermediario (0,9): **3 punti base**.
* **Quanto può dare**: in tre giorni queste coppie si muovono in media di circa 70 punti base. Se le opzioni spostano la bilancia di un settimo (10 punti base) ne restano 7 puliti: 7 × 1,2 volte il conto × 220 = **circa 18 punti l'anno**. Con metà dell'effetto **circa 5**. Con un terzo si va in pari.
* **Come può chiudere ogni anno in guadagno**: le due gambe guadagnano in anni diversi, quella che segue negli anni con una direzione, quella contraria negli anni fermi.
* **Probabilità che passi tutto l'esame: circa 7 su 100.** L'effetto non è mai stato misurato, e le sette coppie fanno in realtà tre o quattro scommesse diverse.

## Cosa la farebbe fallire
La volatilità attesa si muove insieme al prezzo e la sorpresa è solo rumore o arrotondamento; l'effetto c'è ma dura minuti e alle 18:45 è già passato; tutto il guadagno viene dal 2022 o da un solo lato dello yen; la regola senza opzioni va uguale.

## Ferma prima di cominciare (2 gennaio 2027, sessione principale)
Le condizioni d'uso di MINKABU (`https://info.minkabu.jp/terms/`, articolo 7, punti 18 e 19) vietano di prendere i contenuti con programmi in un modo non approvato dal sito e di accumularli oltre l'uso privato. Il file `robots.txt` lo permette, le condizioni no: valgono le condizioni. Nessuno scarico intero è stato fatto, i pochi campioni sono stati cancellati e il programma che scaricava non è nel repository. Si riprende solo con un permesso del sito o con un'altra fonte.
