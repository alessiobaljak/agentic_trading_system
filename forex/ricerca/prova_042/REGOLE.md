# Prova 042: i giorni delle scadenze giapponesi attorno al cambio di Tokyo, verificati sul 2000-2015

Scritta il 2 gennaio 2027 dalla sessione principale, prima di ogni calcolo su quegli anni. **Detto subito**: è la stessa strategia della prova 001 (versione B, con il ritorno dopo le 9:55), senza ritocchi. Si è deciso di verificarla dopo averne visto il 2016-2024, e dopo che il proprietario ha chiesto se le spese fossero gonfiate: con la commissione vera la versione B migliora. La B non era la versione fissata, quindi il 2016-2024 da solo non la può promuovere. Qui la si prova su anni che nessuna prova del forex ha guardato a queste ore. Attenzione: il 2000-2013 è dentro i dati dello studio da cui viene l'idea (1999-2013), quindi passare qui è il **minimo**; fuori dallo studio ci sono solo il 2014 e il 2015.

## Perché dovrebbe funzionare
Gli importatori giapponesi devono comprare dollari al cambio di riferimento delle 9:55 di Tokyo nei giorni multipli di 5 e a fine mese, qualunque sia il prezzo; le banche comprano prima e dopo il cambio di riferimento la spinta finisce. Paga chi compra a quell'ora. Fonti: Ito e Yamada, «Puzzles in the Tokyo fixing in the forex market», Journal of International Economics, 2017; Bessho, Sugimoto, Suzuki, arXiv 2301.13204, 2023.

## Dati
* USDJPY a un minuto, HistData, dal 30 maggio 2000 al 31 dicembre 2015, già scaricati (`dati.minuti("USDJPY", anni)`). Il 2000 comincia quando comincia la fonte.
* **Lato del prezzo**: fino ad aprile 2009 i minuti sono il prezzo di acquisto, da giugno 2009 quello di vendita (`forex/README.md`). Per ordini a mercato si paga comunque una differenza a giro; un'operazione aperta e chiusa nello stesso giorno non cambia lato. Maggio 2009 si calcola e si segnala.
* Feste giapponesi: file del governo `https://www8.cao.go.jp/chosei/shukujitsu/syukujitsu.csv` (dal 1955), salvato in `forex/ricerca/dati/p042/`. Chiusure delle banche aggiunte: 31 dicembre, 1, 2 e 3 gennaio.
* **Differenza fra i prezzi di quegli anni, misurata prima dei rendimenti**: archivi degli scambi di HistData per USDJPY, **un mese per anno, marzo** (giugno per il 2000), con `scarica.differenze`; media per ora di New York e giorno della settimana. Per ogni operazione vale la media dell'anno a quell'ora, mai sotto la mediana dei 16 anni. Se un mese manca, il mese dopo.
* Prima del calcolo: l'ampiezza media del minuto (non il verso) fra le 9:45 e le 10:05 di Tokyo deve avere il picco alle 9:54-9:56, per periodi di quattro anni, d'estate e d'inverno di New York. Se non c'è, ci si ferma.

## La regola (identica alla versione B della 001)
**Giorni**: il 5, 10, 15, 20, 25 di ogni mese e l'ultimo giorno lavorativo del mese; se il 5, 10, 15, 20 o 25 non è lavorativo in Giappone (sabato, domenica, festa, chiusura delle banche), il giorno lavorativo precedente. Due date sullo stesso giorno contano una volta.
**Ore di Tokyo (Greenwich + 9, senza ora legale)**:
1. compra USDJPY all'apertura del minuto delle **8:00**, chiude all'apertura del minuto delle **9:55**;
2. alle 9:55 vende USDJPY, chiude all'apertura del minuto delle **11:00**.
Entrata: primo minuto fra l'ora prevista e 5 minuti dopo, altrimenti quel giorno non si entra (e non si fa nemmeno la vendita); uscita: primo prezzo dall'ora prevista in poi. Posizione **5 volte il conto**, ricalcolata a ogni entrata. Nessuno stop, nessun obiettivo, nessuna notte.

## Spese (le stesse di oggi, perché è oggi che si scambierebbe)
Differenza misurata di quegli anni, commissione 0,007% per giro (`spese.RICARICO`), scarto 0,002% per ordine. Nell'ultimo giorno di calendario del mese, per il dato cinese delle 10:00, differenza del mercato e scarto dell'ordine delle 9:55 per 3; la commissione mai.
Accanto, senza decidere: senza scarto; con la differenza del mercato doppia; con la vecchia spesa (0,010% per giro, per 3 a fine mese).

## Cosa deve succedere (scritto prima)
È **confermata** solo se, sul 2000-2015 e con le spese qui sopra, tutte e quattro:
1. guadagno netto positivo;
2. guadagno medio **prima** delle spese almeno **0,020%** per operazione **in ognuno dei due tratti** (compra e vendi);
3. nei giorni di scadenza il guadagno prima delle spese, due tratti insieme, è più alto che negli altri giorni lavorativi giapponesi alle stesse ore, con un t semplice della differenza da **2,0** in su;
4. al massimo **3 anni in perdita su 16**.
Se ne manca anche una sola: **non confermata**, l'idea si chiude, niente ritocchi.
Se è confermata va dal revisore insieme alla 001; poi si mettono in fila tutti gli anni 2000-2024 con le stesse spese e decide il proprietario, perché la B non era la versione fissata.

## Accanto, senza decidere
Ogni anno; la sola compra (versione A); le due metà 2000-2007 e 2008-2015; il 2014-2015 da soli (fuori dallo studio); mesi in guadagno su 100; discesa; quanto pesano i dieci giorni migliori; il giorno della settimana; il lunedì di Tokyo; 15 gennaio 2015; la perdita peggiore dentro l'operazione; quante entrate mancano.

## Cosa la fa fallire
L'orologio sbagliato di un anno; il guadagno tutto in pochi giorni; l'effetto solo nei primi anni; una differenza vera di quegli anni più larga del movimento.

## Aggiunta del 2 gennaio 2027, 06:55 UTC, prima di ogni rendimento
Chi calcola si è fermato: fino ad aprile 2009 gli archivi degli scambi hanno le due colonne invertite e la differenza usciva negativa. Nessun rendimento era stato calcolato.
1. **Differenza di quegli anni**: larghezza senza segno, scambio per scambio, fino al 2009 (corretto in `scarica.differenze`). Le tabelle già pronte senza segno vanno bene se coincidono con lo strumento corretto.
2. **Le quattro condizioni restano com'erano, con la differenza vera di quegli anni**, anche se ora si sa che era larga (da 2 a 4,7 punti base, contro 0,5-1,25 di oggi) e che per questo la 1 e la 4 sono difficili. Non si ammorbidiscono: le regole dicono già che una differenza di allora più larga del movimento la fa fallire.
3. **Una lettura in più, dichiarata adesso, che non decide**: le stesse quattro condizioni con la differenza di oggi **raddoppiata** per prudenza (media 2016-2024 di `spese.differenza` senza commissione, per giorno della settimana e ora di New York, per 2), commissione 0,007% e scarto come sopra. Serve a separare due domande: «la spinta c'era anche allora?» e «si poteva guadagnare con le spese di allora?».
4. Se le condizioni valgono con le spese di oggi raddoppiate ma non con quelle di allora, l'esito resta **non confermata**; al proprietario si mostrano tutte e due le letture, e decide lui.
