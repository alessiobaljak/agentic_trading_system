# Prova 92 (forex): ricerca nei dati sugli archivi giapponesi, le notizie minuto per minuto e le posizioni dei risparmiatori

Scritta il 2 gennaio 2027 da strategy-scout-forex. **Questo file è solo il terreno**: nessuna ricetta, nessun suggerimento su che cosa funziona. La regola la trova chi cerca, guardando i dati degli anni di ricerca (`REGOLE_COMUNI.md`, sezione 4, «Trovare, non indovinare»).

## Perché questo terreno
Il Giappone ha il mercato di piccoli risparmiatori sulle valute più grande del mondo (36 scambi a pronti su 100 fra i privati nel 2013, Banca dei regolamenti internazionali, citata da Iwatsubo, Università di Kobe, 2019), e per loro si pubblica tutto il giorno, in giapponese e gratis. Due archivi **mai usati** nella nostra ricerca:
1. **le notizie**: MINKABU PRESS scrive dal novembre 2015 da 70 a 100 notizie al giorno sui cambi, ognuna con il suo minuto: che cosa è successo, chi ha parlato, dove stanno gli ordini grossi e le opzioni, quanto costano le opzioni, quanto si è scambiato. Le raccolte di notizie con il minuto di solito si pagano;
2. **le posizioni**: la borsa finanziaria di Tokyo dice ogni mattina quante posizioni hanno aperte i suoi clienti, coppia per coppia.

Chi perde dall'altra parte: chi legge tardi, chi scambia per altri motivi, chi non legge il giapponese.
**Fonti** (lette solo nei riassunti): 和泉潔 (Izumi) e altri, 2011, metodo che ricava dai testi i movimenti dei mercati contando le parole che stanno insieme; 瀬川 e Ramamonjisoa, Università di Iwate, congresso giapponese di elaborazione del linguaggio, 2017 (notizie e dollaro-yen, al mese); 向山, 菊田 e 鷲見, Banca del Giappone, 2018-J-8 (che cosa fanno i risparmiatori). Nessuno misura un guadagno dopo le spese e nessuno lavora al minuto: è il motivo per cercare, non una prova.

## I dati, tutti gratuiti
Programma pronto e provato per i primi tre: `/home/user/agentic_trading_system/forex/ricerca/prova_092/archivio.py`.
| Dato | Come si legge | Quanto è |
|---|---|---|
| Ora e titolo di ogni notizia | prima `elenco ANNO`, poi `av.titoli()` | pagine da 4.159 a circa 9.900 dell'elenco pubblico, 25 notizie l'una: circa **140.000 titoli** fra novembre 2015 e dicembre 2020; circa 2 ore e mezza di scarico, una richiesta ogni 1,2 secondi |
| Testo degli articoli che servono | `testi ANNO 'parole'`, poi `av.testi('parole')` | una richiesta per articolo: si scelgono le famiglie, non si scarica tutto |
| Scambi, posizioni aperte, interessi di circa 30 coppie della borsa di Tokyo | `tokyo ANNO`, poi `av.tokyo()` | un file al giorno, dal luglio 2005 (il programma parte dal 2015); scritto fra le 5:10 e le 7:50 di Tokyo della mattina dopo in tutti i 2.406 giorni guardati: la colonna `noto` dice quando. Manca il 30 giugno 2020 |
| Prezzi a un minuto di tutte le 48 coppie, borsa americana, oro, petrolio, tassi, riunioni, calendario economico, posizioni dei grandi operatori, cambi dal 1999, titoli a due anni, borse dei paesi | `forex/ricerca/anni_di_ricerca.py` | già scaricati |
| Spese | `forex/ricerca/spese.py` | sempre accese |

Controllato il 2 gennaio 2027: i due siti permettono la lettura automatica (robots.txt); le notizie si sfogliano fino ai primi di novembre 2015; il programma rifiuta gli anni dal 2021.

**Famiglie di articoli che tornano ogni giorno** (viste nei titoli di un campione di 3.000 notizie fra il 2016 e il 2024; l'elenco serve a orientarsi, non a scegliere):
* «通貨オプション ボラティリティー»: volatilità attesa di 7 coppie per 6 scadenze, verso le 11:00 e le 17:27 di Tokyo;
* «通貨オプション リスクリバーサル»: quanto costa di più assicurarsi contro lo yen forte che contro lo yen debole, tre coppie con lo yen, verso le 12:30;
* «日本銀行 … 外為市場出来高»: quanto si è scambiato a Tokyo il giorno prima, a pronti e a termine, dollaro-yen ed euro-dollaro, verso le 18:15;
* «オプション» con un prezzo nel titolo: le opzioni grosse in scadenza, con livello e quantità (non tutti i giorni; più regolari dalla fine del 2019);
* «三菱UFJ銀 ドル円 公表仲値»: il cambio fissato alle 9:55, pubblicato verso le 10:05 (nel campione compare dal 2019);
* «中国人民銀行 人民元中心レート»: il cambio fissato dalla Cina, in certi periodi con la previsione mediana;
* le parole dei banchieri centrali e dei ministri, le indiscrezioni, le notizie improvvise, il racconto dei movimenti, le previsioni della mattina (【本日の見通し】), i dati economici annunciati e pubblicati;
* in fondo a molti articoli c'è il cambio del momento, per esempio «USD/JPY 119.08».

## Gli anni
* **Ricerca**: 2016-2020, più quello che c'è del 2015 come storia per i segnali. Tutto passa da `archivio.py` e `anni_di_ricerca.py`, che si fermano al 31 dicembre 2020.
* **Giudizio**: 2021-2024, mai letto da chi cerca: né prezzi, né titoli, né testi, nemmeno aprendo i siti a mano. Lo calcola **un altro** ricercatore, una volta sola, con `FOREX_GIUDIZIO=92`, dopo che la sessione principale ha salvato le ricette e scritto la prova in `giudizi.json`. Scarica lui quegli anni (circa 2.800 pagine dell'elenco, poco più di un'ora) con lo stesso programma.
* **Attenzione al sito delle notizie**: ogni pagina di articolo porta in fondo le notizie di oggi. Il programma butta tutto quello che viene dopo la parola «執筆者»: si usa solo quello.

## Che cosa si può far variare: tutto
* **Le coppie**: una, un gruppo o tutte le 48. Chi sceglie una coppia sola conta nella probabilità tutte quelle provate.
* **La durata**: da un minuto a un anno; anche solo dentro la giornata.
* **Il segnale**: che cosa dice una notizia, quante ne escono, quali mancano, quanto sono diverse dal solito, il tono, chi parla, a che ora, prima o dopo un movimento; i numeri delle famiglie qui sopra e quelli della borsa di Tokyo, da soli, fra loro o insieme ai prezzi e agli altri dati.
* **Il metodo**: regole scritte a mano, conteggi di parole o di gruppi di caratteri, temi trovati dal programma, modelli che imparano dagli anni passati, molti segnali deboli in un conto solo.
* **Ordini e quote**: a mercato, in attesa, con protezione o senza, vendite, leva fino a 5 volte il conto, posizioni poche e grosse o tante e piccole.

**Un solo divieto sul metodo**: niente modelli linguistici già addestrati, nemmeno per trasformare i titoli in numeri. Hanno letto il mondo dopo il 2016 e saprebbero già com'è finita. Si impara solo da quello che l'archivio aveva già pubblicato prima di quel giorno. Un programma che divide le parole giapponesi con un dizionario va bene.

## Le regole che non variano
1. **L'ora**: una notizia si conosce alla fine del minuto scritto sul sito. Si entra non prima dell'inizio del **secondo** minuto dopo (notizia delle 10:15, entrata dal prezzo delle 10:17). Accanto si scrive sempre il risultato entrando dopo 5 e dopo 15 minuti: se il guadagno esiste solo a 2 minuti si dice in cima. Il file della borsa di Tokyo si usa dalle **9:30 di Tokyo** della mattina dopo.
2. **Le spese** di `forex/README.md` tutte accese: differenza all'ora in cui si compra, scarto a ogni ordine, per 3 nelle ore e vicino alle notizie forti e alle riunioni, interessi di ogni notte.
3. **Niente futuro**: parole, pesi, medie e soglie calcolati solo su quello che era già pubblicato. Prova obbligatoria: rifare il segnale di dieci giorni a caso con i dati tagliati a quel momento e ritrovarlo identico.
4. Un prezzo che manca: si entra solo se c'è entro 5 minuti, si esce al primo prezzo dopo.
5. Conto di 10.000 $, un anno = 260 giorni, posizioni valutate ogni giorno alle 17:00 di New York.

## I controlli prima di cercare
1. **Completezza**: notizie per giorno e per anno; si elencano i giorni lavorativi giapponesi con meno di 30 notizie.
2. **L'orologio del sito**: il cambio scritto in fondo a 300 articoli a caso del 2016-2020 contro i nostri minuti, da 30 minuti prima a 30 dopo l'ora scritta. La distanza più piccola deve cadere all'ora del titolo o nei 5 minuti prima. Se cade dopo, l'ora del sito non è quella vera di pubblicazione e ci si ferma.
3. **Titoli cambiati dopo**: il numero dell'articolo deve crescere con l'ora; i casi in cui non cresce si contano e si tolgono.
4. Le notizie ripetute si contano una volta.

## Che cosa si consegna
* Da una a tre **ricette congelate**, o nessuna, con un programma `ricette.py` nella cartella della prova che va da solo su qualunque anno, e quante prove si sono fatte in tutto (anche circa).
* Per ogni ricetta: operazioni l'anno, guadagno medio per operazione prima e dopo le spese, risultato di ogni anno del 2016-2020, esposizione su ogni valuta, che cosa fa se l'archivio salta un giorno.
* **Nel repository niente titoli, testi, numeri dei siti o prezzi**: solo programmi, conteggi e guadagni in frazione.

## Come si giudica
* Sul 2016-2024 intero l'esame dell'area: guadagno netto positivo, **nessun anno in perdita**, t robusto da 3, probabilità che non sia fortuna da 0,80.
* Sul **2021-2024 da solo**: ogni anno in guadagno e probabilità da **0,95**, perché la ricetta è scelta fra tante (`esame.giudizio`).
* Ogni ricetta che passa va avanti da sola: revisore, poi 2025-2026 una volta sola con lo stesso codice (guadagno positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte), poi paper.

## Quanto può dare
Le spese di un giro sono da 1,4 a 2,9 punti base sulle coppie principali. Con 600 operazioni l'anno, 6 punti base puliti l'una e posizioni pari a metà del conto si fanno circa 18 punti l'anno. Nessuno studio trovato dice che quei 6 punti ci sono. Può chiudere in guadagno ogni anno solo se le operazioni sono tante e sparse su notizie diverse, non legate a un tema solo. Probabilità che una ricetta passi tutto: **circa 8 su 100**.

## Cosa la farebbe fallire
La notizia esce quando il prezzo si è già mosso (chi scrive racconta, non anticipa); quello che si impara nel 2016-2020 non vale più quando cambiano i temi (pandemia, rialzo dei tassi, interventi sullo yen); l'archivio ha buchi proprio nei giorni importanti.

## Ferma prima di cominciare (2 gennaio 2027, sessione principale)
Le condizioni d'uso di MINKABU (`https://info.minkabu.jp/terms/`, articolo 7, punti 18 e 19) vietano di prendere i contenuti con programmi in un modo non approvato dal sito e di accumularli oltre l'uso privato. Il file `robots.txt` lo permette, le condizioni no: valgono le condizioni. Nessuno scarico intero è stato fatto, i pochi campioni sono stati cancellati e il programma che scaricava non è nel repository. Si riprende solo con un permesso del sito o con un'altra fonte.
