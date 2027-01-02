# Prova 078. Prima di una decisione sui tassi che il mercato si aspetta: si compra la valuta che sta per alzare, si vende quella che sta per tagliare

Scritta il 2 gennaio 2027, prima di ogni calcolo dei rendimenti. Finora contati solo i casi, nel calendario, senza prezzi.

## Perché dovrebbe funzionare
* Studio: Borisenko e Pozdeev, «Monetary Policy and Currency Returns: the Foresight Saga», Università di San Gallo, documento di lavoro 2017/08 ([pagina](https://ideas.repec.org/p/usg/sfwpfi/201708.html)). Riassunto letto: nei dieci giorni prima di un taglio dei tassi la valuta perde in media circa 0,7%, prima di un rialzo guadagna circa 0,5%; prima delle riunioni senza cambio la deriva non c'è. Letto solo il riassunto: campione, costi e regola di scambio dello studio non sono verificati. Il campione è precedente al 2018: quasi tutto il 2016-2024 è fuori campione.
* Chi paga: chi aggiusta coperture e portafogli solo quando la decisione è uscita (fondi e imprese con calendari fissi), pur sapendo che cosa è atteso; e chi tiene la valuta venduta per incassare interessi e chiude tardi.
* Differenza dallo studio: lo studio divide i casi secondo la decisione poi presa; noi possiamo usare solo quello che il mercato **si aspettava**. Il guadagno atteso è quindi più basso di quello dello studio.
* Parenti nel registro (solo i nomi): «Dopo la decisione di una banca centrale la valuta continua nella stessa direzione», «Contro il dollaro nel giorno della decisione americana». Domanda diversa: i giorni **prima**, solo quando è atteso un cambio, nella direzione del cambio.

## Dati (tutti gratuiti, raggiunti il 2 gennaio 2027)
* Calendario con previsto, precedente e pubblicato: `https://huggingface.co/datasets/Ehsanrs2/Forex_Factory_Calendar/resolve/main/forex_factory_cache.csv` (colonne DateTime, Currency, Impact, Event, Actual, Forecast, Previous, Detail; 68 MB; copia locale in `forex/ricerca/dati/p078/tmp/ff.csv`). Finisce il 7 aprile 2025: leggendolo si tagliano subito le righe dopo il 31 dicembre 2024.
* Date di controllo: `forex/ricerca/banche_centrali.csv`.
* Prezzi a un minuto, differenze, interessi: `ricerca/dati.py`, `ricerca/spese.py`.

## Le decisioni e il segnale
* Otto valute: USD, EUR, GBP, JPY, AUD, NZD, CAD, CHF. Norvegia e Svezia restano fuori perché il calendario non ha le loro attese.
* Righe del calendario, per nome esatto in `Event`: USD «Federal Funds Rate»; EUR «Main Refinancing Rate»; GBP «Official Bank Rate»; JPY «BOJ Policy Rate»; AUD «Cash Rate»; NZD «Official Cash Rate»; CAD «Overnight Rate»; CHF «SNB Policy Rate» o «Libor Rate». Una sola riga per valuta e giorno.
* Numero: il testo senza `%` e `<`, la parte prima di `|`.
* Giorno D della decisione: la data di `DateTime` presa così come è scritta (primi 19 caratteri) più 1 ora.
* **Atteso un cambio** se previsto meno precedente è diverso da zero (soglia 0,001 punti). Verso +1 (rialzo) o −1 (taglio). Senza previsto: si salta.
* Quando è noto: le attese degli economisti escono di norma circa una settimana prima. Il file dà l'ultima attesa prima della decisione: per questo la versione fissata entra solo 5 giorni prima. Il rischio che un'attesa cambiata negli ultimi giorni dia un vantaggio finto resta e si misura con la versione C.
* Casi contati: 124 decisioni con cambio atteso nel 2016-2024 (2016: 8; 2017: 5; 2018: 8; 2019: 9; 2020: 3; 2021: 3; 2022: 43; 2023: 27; 2024: 18). Al massimo 4 insieme con l'entrata a 5 giorni, 6 con l'entrata a 10.

## Operazioni
* Per ogni caso: la valuta della banca contro ognuna delle altre 7, sulle 7 coppie corrispondenti fra le 28 principali e incroci. Verso +1: si compra la valuta della banca. Verso −1: si vende.
* Entrata: alle 11:00 di New York (con la sua ora legale) del quinto giorno feriale prima di D.
* Uscita: alle 11:00 di New York dell'ultimo giorno feriale **prima** di D. Nessuna posizione passa sopra l'annuncio (vale anche per Sydney, Wellington e Tokyo, il cui giorno D comincia la sera di D−1 a New York, dopo le 11).
* Prezzo mancante: si entra solo se c'è entro 5 minuti; altrimenti quella coppia si salta per quel caso. Si esce al primo prezzo dopo le 11:00; se intanto passano le 17:00 di New York si conta la notte. Uscite slittate contate a parte.
* Nessuna protezione e nessun obiettivo.
* Quote: ogni caso vale **2 volte il conto**, divise in parti uguali fra le 7 coppie. Ogni caso è un insieme di operazioni a sé (nessuna compensazione fra casi, spese prudenti). Somma delle posizioni aperte al massimo 5 volte il conto: un caso nuovo prende al massimo lo spazio rimasto; se più casi entrano lo stesso giorno lo spazio si divide in parti uguali.
* Conto: 10.000 $.
* Spese: `spese.differenza` all'ora in cui si compra, per 3 se l'entrata o l'uscita cade entro 5 minuti da un dato forte o da una riunione; `spese.scarto` a ogni ordine; `spese.notte` per ogni notte con il lato giusto; guadagno convertito in dollari come da scheda del mercato.

## Versioni (tre, la A è fissata)
* **A (fissata)**: cambio atteso, entrata 5 giorni feriali prima.
* **B**: cambio atteso, entrata 10 giorni feriali prima (la finestra dello studio).
* **C** (senza attese, pulita da ogni sguardo avanti): entrata 10 giorni feriali prima; verso = quello dell'ultima decisione **già presa** dalla stessa banca nella riunione precedente (pubblicato meno precedente di quella riga); se allora non cambiò niente, non si entra. La storia parte dal 2015. Casi contati: 136 (2016: 8; 2017: 7; 2018: 8; 2019: 9; 2020: 11; 2021: 1; 2022: 39; 2023: 35; 2024: 18).

## Letture accanto (non decidono)
Ognuna delle 28 coppie da sola (1 volta il conto, con i casi di tutte e due le sue banche, probabilità contata su tutte le 28); gruppo dei 7 principali e gruppo dei 21 incroci; ogni banca da sola; con e senza il 2022-2023; spese doppie; mesi in guadagno su 100; quota di guadagno per valuta; 15 gennaio 2015 (informa: le tabelle non coprono il 2015, basta dire che posizione sul franco sarebbe stata aperta), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; perdita peggiore dentro il giorno.

## Controlli sui dati, prima di ogni rendimento
1. Il numero dei casi della versione A per anno deve coincidere con quello scritto sopra, con scarto totale di al massimo 4 casi; oltre, ci si ferma.
2. Per USD, EUR, GBP, JPY, AUD e CHF il giorno D deve coincidere con una data della stessa banca in `banche_centrali.csv` in almeno il 95% dei casi di A. Sotto, ci si ferma. Dove non coincide si usa la data di `banche_centrali.csv` se ne ha una entro 2 giorni, altrimenti quella del calendario; elenco dei casi in `AMBIGUITA.md`. NZD e CAD non hanno un secondo elenco.
3. Tre operazioni a mano (un acquisto, una vendita, una con notti): ora, prezzi, spese, interessi.

## L'esame (2016-2024)
Guadagno netto positivo dopo tutte le spese; nessun anno in perdita; t robusto da 3; probabilità che non sia fortuna da 0,80 sulla sola serie della versione A, contando solo le tre versioni. Con `ricerca/esame.py`.

## 2025-2026
Solo se passa, una volta sola, stesso codice: guadagno netto positivo, media per caso positiva, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte. **Attenzione**: il calendario finisce il 7 aprile 2025. Prima di chiedere l'apertura serve una fonte gratuita delle attese fino al 30 ottobre 2026; se non c'è, la sessione principale lo dice al proprietario e non si apre a metà.

## Cosa la fa fallire
Un anno in perdita (i più esposti: 2017, 2020 e 2021, con pochi casi); A positiva ma C negativa (il guadagno di A verrebbe allora da attese cambiate all'ultimo, e non si considera vero anche se l'esame passa: lo si scrive in cima e decide il revisore); tutto il guadagno da una sola banca o dal solo 2022.

## Conto a mente
124 casi in 9 anni, circa 14 l'anno (da 3 a 43). Se di quel che dice lo studio resta fra 0,15% e 0,30% per caso in 4 giorni, con 2 volte il conto fa da 4% a 8% l'anno. Spesa di un giro sulle 28 coppie alle 11 di New York: in media 0,022% più 0,004% di scarto, cioè circa 0,05% del conto a caso e 0,7% l'anno. Interessi di 4 notti: pochi centesimi di punto a caso. **Netto atteso se lo studio ha ragione: 3-7% l'anno.** Come può chiudere ogni anno: solo se anche i pochi casi degli anni fermi (3 nel 2020 e 2021) vanno dalla parte giusta; è la parte fragile. Probabilità di passare l'esame, stima prudente: 1 su 10.
