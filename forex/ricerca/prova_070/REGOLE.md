# Prova 070: il tono dei discorsi dei banchieri centrali

Scritta il 2 gennaio 2027 (giro delle 10:20 UTC), prima di ogni calcolo. Nessun rendimento guardato. Nome nel registro: «Il tono dei discorsi dei banchieri centrali: ogni lunedì si comprano le tre valute la cui banca centrale è diventata più dura e si vendono le tre diventata più morbida, dieci valute, 32 coppie» (a settimana; chi aspetta la decisione per muoversi; fonti: Apel e Blix Grimaldi, studio GMO).

## Perché dovrebbe funzionare
* Dato mai usato: il **testo dei discorsi** dei banchieri centrali. Chi guarda solo prezzi e tassi non lo vede.
* I banchieri cambiano tono prima di cambiare i tassi. Apel e Blix Grimaldi, «How informative are central bank minutes?», Review of Economics 2014 (il tono misurato con parole fisse aiuta a prevedere le decisioni). GMO, «What can AI tell us about central bank policy?», oltre 3.500 discorsi dei paesi principali: dopo discorsi duri i tassi tendono a salire (studio di un gestore, non rivisto da altri).
* Chi paga: chi deve convertire e non legge i discorsi (imprese, fondi che coprono a date fisse) e chi aspetta la decisione ufficiale.
* Onestà: **non ho trovato uno studio che misuri il guadagno sul cambio** di questa regola. Il salto dalle decisioni al cambio è un ragionamento nostro.

## Dati
* `https://huggingface.co/datasets/tpark-bis/central_bank_speeches` (file parquet unico, 556 MB, gratis e senza registrazione, licenza non commerciale cc-by-nc-4.0; scaricato il 2 gennaio 2027). Colonne usate: `url`, `date`, `affiliation`, `full_text`. Da non usare: `summary`, `embeddings`, `topic_vector` (fatti da modelli, dopo i fatti).
* Copia già scaricata: `forex/ricerca/dati/p070/tmp/discorsi_bis.parquet`. Copre fino al 25 dicembre 2024. Si legge a pezzi, sotto 2 GB.
* **Quando il discorso è noto**: l'indirizzo contiene la data di pubblicazione sul sito della Banca dei regolamenti (`/review/rAAMMGG...`). Giorno di disponibilità = il più tardi fra quella data e `date`. Se l'indirizzo non ha data (circa 1 su 1.000): `date` + 14 giorni.
* Per il 2025-2026: l'archivio intero della Banca dei regolamenti (`https://www.bis.org/speeches/central-bank/download`), **non controllato da qui** (il blocco ha fermato il comando). Se all'apertura non si scarica, la prova non si apre finché non c'è una fonte.

## Universo
Dieci valute, scelte solo perché la loro banca centrale ha discorsi in tutti gli anni: USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD, SEK, NOK.
Banche (ricerca nel campo `affiliation`, senza maiuscole): USD «Board of Governors» o «Federal Reserve»; EUR «European Central Bank» (non le banche nazionali); GBP «Bank of England»; JPY «Bank of Japan»; CHF «Swiss National»; AUD «Reserve Bank of Australia»; NZD «Reserve Bank of New Zealand»; CAD «Bank of Canada»; SEK «Riksbank»; NOK «Norges» o «Bank of Norway».
Discorsi per anno 2016-2024: USD 61-110, EUR 63-172, GBP 16-50, JPY 20-42, CHF 7-18, AUD 17-38, NZD 7-13, CAD 14-28, SEK 5-11, NOK 4-14.

## Il tono di un discorso (parole fisse, nessun addestramento)
Testo in minuscolo, diviso in frasi su `. ; ! ?`, parole = sequenze di lettere a-z. I testi del file sono tagliati a 32.767 lettere: si usa quello che c'è.
* **Nomi** (segno +1): inflation, price, prices, wage, wages, costs, demand, growth, activity, economy, employment, rate, rates. (segno −1): unemployment, slack. Si salta «rate/rates» se la parola prima è «exchange» o «unemployment».
* **Su**: increase, increases, increased, increasing, rise, rises, rose, risen, rising, higher, high, stronger, strong, strengthen, strengthened, strengthening, accelerate, accelerated, accelerating, elevated, upward, tighten, tightened, tightening, tighter, raise, raised, raising, hike, hikes, pickup, firm, firmer.
* **Giù**: decrease, decreases, decreased, decreasing, decline, declines, declined, declining, fall, falls, fell, fallen, falling, lower, lowered, lowering, low, weak, weaker, weaken, weakened, weakening, slow, slower, slowed, slowing, slowdown, subdued, downward, moderate, moderated, moderating, soft, softer, ease, eased, easing, cut, cuts, reduce, reduced, reducing, reduction.
* Per ogni nome si cerca la parola «su» o «giù» più vicina, entro 4 parole prima o dopo, nella stessa frase (a pari distanza vale quella prima). Punto = +1 (su) o −1 (giù), moltiplicato per il segno del nome. Le negazioni si ignorano.
* Tono del discorso = somma dei punti / numero dei punti. Vale solo con almeno 3 punti.

## Il segnale
Ogni lunedì, con i discorsi disponibili entro il **venerdì precedente** compreso (data di New York).
Per ogni valuta: S = media dei toni degli ultimi 91 giorni (da 0 a 90 giorni prima di quel venerdì) meno media dei toni dei giorni da 91 a 364 prima. Valida con almeno 1 discorso valido recente e 4 vecchi. La valuta si muove sul **cambiamento**, non sul livello (ogni banca ha il suo modo di parlare).

## Entrata, uscita, quote
* Ordini a mercato il **lunedì alle 11:00 di New York** (con l'ora legale di New York): dopo i dati americani e prima del cambio di Londra delle 16:00. Si tiene fino al lunedì dopo; si scambia solo la parte che cambia.
* Manca il prezzo entro 30 minuti: quella coppia resta com'era. Lunedì senza mercato: il giorno di scambio dopo, stessa ora. Meno di 6 valute valide: tutto chiuso quella settimana.
* **A (fissata)**: si ordinano le valute valide per S. Le prime 3 comprate, le ultime 3 vendute. Ogni valuta diversa dal dollaro ha peso +0,5 o −0,5 del conto, eseguito contro il dollaro (USDJPY, USDCHF, USDCAD, USDSEK, USDNOK al rovescio); il dollaro prende da solo il resto. Somma massima 3 volte il conto. A pari S: ordine alfabetico.
* **B**: come A, con S = media dei giorni 0-27 meno media dei giorni 28-118 (bastano 1 recente e 2 vecchi).
* **C**: S di A, su **32 coppie** (le 28 fra USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD più USDSEK, USDNOK, EURSEK, EURNOK): ogni coppia comprata se S della prima valuta supera S della seconda, venduta se è sotto, chiusa se una delle due non è valida; peso 3/32 del conto ciascuna.
* Accanto, senza decidere: ognuna delle 48 coppie da sola a 1 volta il conto con il verso di C (anche NOKSEK non c'è nell'elenco: si usano solo le 48). Le coppie senza dati per una delle due valute (emergenti, Singapore, Hong Kong, corona danese) restano a zero: quelle banche hanno troppo pochi discorsi. Una coppia da sola passa solo contando tutte le coppie provate nella probabilità.
* Scritta quanta esposizione resta su ogni valuta, media per anno.

## Spese
`spese.differenza` (una per giro, all'ora in cui si compra), `spese.scarto` su ogni ordine, `spese.notte` per ogni notte (mercoledì tripla, giovedì per USDCAD). Lunedì alle 11:00 di New York non è un'ora con la spesa per 3. Accanto: lo stesso conto con la differenza doppia.

## Controlli sui dati (prima di ogni rendimento; se uno fallisce ci si ferma)
1. Data nell'indirizzo presente in almeno il 99% dei discorsi 2015-2024 delle dieci banche.
2. Discorsi con almeno 3 punti: almeno il 65% di quelli 2015-2024 delle dieci banche.
3. Lunedì 2016-2024 con almeno 6 valute valide in A: almeno il 95%.
4. Il tono misura qualcosa: per USD, EUR e GBP il tono medio dei discorsi del 2022 supera quello del 2020 (tutte e tre).
5. 20 punti presi a caso (seme 70), letti a mano: almeno 14 con il verso giusto.

## L'esame
Quello del forex, sul 2016-2024: guadagno netto positivo dopo tutte le spese, nessun anno in perdita, t robusto da 3, probabilità che non sia fortuna da 0,80 sulla sola serie della fissata contando le tre versioni (`esame.esame`). Accanto: mesi in guadagno su 100; 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024 (il 15 gennaio 2015 è prima del periodo e i tassi di `spese.notte` non ci sono: si dà solo il movimento sulle posizioni che la regola avrebbe avuto); quota di guadagno da una sola valuta.

## Nel 2025-2026 per passare
Stesso codice e stessa versione A: guadagno netto positivo, Sharpe almeno la metà di quello del 2016-2024, discesa non oltre 1,5 volte, e il 2025 in guadagno.

## Cosa la fa fallire
Il mercato legge i discorsi lo stesso giorno e noi arriviamo giorni dopo; le parole fisse sbagliano il verso; le banche che parlano poco danno un segnale rumoroso; un anno in cui tutte le banche cambiano tono insieme.

## Il conto a mente
Conteggio fatto sui soli testi, senza prezzi (le soglie qui sopra sono state scelte così): circa 72 discorsi su 100 hanno almeno 3 punti; in A circa **90 cambi di posizione l'anno** e 48 volte il conto scambiato; somma media delle posizioni 2,7 volte il conto; in B circa 118 cambi, 70 volte il conto, e 6 valute valide solo in 66 lunedì su 100. Spesa di scambio circa 48 × 0,02% = **1,0% l'anno**; margine sugli interessi di notte 0,75% × 2,7 = **2,0% l'anno**. Serve quindi un lordo di oltre il 3% l'anno solo per pareggiare. Ipotesi mia (non c'è uno studio sul cambio): lordo 3-7% l'anno; netto 0-4%.
**Come può chiudere in guadagno ogni anno**: sei valute alla volta, decisioni ogni settimana, cambi di tono che arrivano sia quando i tassi salgono sia quando scendono. È possibile ma poco probabile: stimo **4 su 100** che passi l'esame.

## Parenti (solo il nome e la domanda diversa)
La 7 (rendimenti a due anni) e la 21 (dopo le decisioni): lì si guardano prezzi di mercato e giorni di decisione; qui il testo dei discorsi fra una decisione e l'altra.
