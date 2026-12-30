# Prova 237: le «tartarughe» (rottura a 20 giorni, uscita a 10) fra le azioni più scambiate
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Idea del proprietario: provare le strategie dei video di Irimi Labs (`stock/fonti/video_irimi_labs.md`, riga A).

## Regola del video, parola per parola
«Si compra quando il prezzo supera il massimo degli ultimi 20 giorni, si vende quando scende sotto il minimo degli ultimi 10.»

## Perché dovrebbe funzionare, e fonte
Le tendenze durano perché l'informazione entra piano nei prezzi e chi vende presto lascia il resto del movimento a chi compra la rottura. Fonti: regole di Richard Dennis e William Eckhardt in Curtis Faith, «Way of the Turtle» (2007); canali di Donchian.
L'originale ha anche stop sull'oscillazione, dimensione sul rischio, vendite allo scoperto e futures: il video non li mostra e qui non ci sono.
Parenti (solo nomi): azioni 38 (rottura a 20 giorni con un'altra catena di uscita) e 134 (nuovo massimo con stop che sale). Domanda diversa: uscita al minimo di 10 giorni, elenco fisso di anno in anno.

## Dati e universo
Barre giornaliere di Alpaca (corrette `all` e grezze `raw`) già in `stock/ricerca/dati/`, passate da `rettifiche.correggi()`; si buttano le barre a volume zero. Simboli di partenza da `simboli.simboli_noti()` (comprese le società uscite dalla borsa).
Ogni anno dal 2017 al 2024: **le 30 azioni con più dollari scambiati nell'anno prima** (somma di prezzo grezzo per volume, almeno 200 giorni di barre). Niente fondi quotati né fondi chiusi: l'elenco dei 30 di ogni anno si controlla a mano sul nome e si salva in `AMBIGUITA.md` prima di ogni rendimento. Non si usa l'elenco del video (AMD e «28 famose»): è scelto sapendo come è andata. AMD da sola si riporta solo come informazione, fuori dall'esame.
Il 2016 serve a fare l'elenco: la prova va dal 1° gennaio 2017 al 31 dicembre 2024. Niente dati dopo. I casi non sono ancora contati: si contano prima dei rendimenti.

## Segnale, entrata, uscita, quote, spese
* Il livello è noto la sera prima: massimo dei massimi dei 20 giorni precedenti (per uscire: minimo dei minimi dei 10 precedenti).
* Entrata con ordine stop in seduta: se il massimo del giorno supera il livello, prezzo = il più alto fra apertura e livello. Uscita uguale al contrario: se il minimo del giorno va sotto il livello, prezzo = il più basso fra apertura e livello. Niente entrata e uscita nello stesso giorno sullo stesso titolo.
* Ogni titolo dell'elenco ha 1/30 del conto (10.000 $ di partenza, quota sul valore del conto al momento dell'entrata); il resto in contanti che rendono gli interessi (`stock/ricerca/contanti.py`). Niente debito, niente scoperto, frazioni ammesse (da verificare sul demo che lo stop valga sulle frazioni).
* Un titolo che esce dall'elenco a fine anno segue la sua regola di uscita; se sparisce dai dati si chiude all'ultimo prezzo.
* Spese: 0,02% per lato, commissione 0, tasse SEC e FINRA sulle vendite (`stock/README.md`).

## Versioni (tre, tutte riportate)
* **V1, fissata**: quella sopra (20 e 10).
* V2: segnale sulla chiusura (chiusura sopra il massimo delle 20 chiusure prima, sotto il minimo delle 10), ordine all'apertura del giorno dopo.
* V3: il secondo sistema di Faith, 55 giorni per entrare e 20 per uscire, stessa esecuzione di V1.

## Lettura scritta prima (decide solo V1)
Passa se valgono **tutte**:
1. criterio del proprietario: guadagno composto più alto di quello dello SPY con dividendi (`dati/SPY.csv`) negli stessi giorni, e discesa più grande non peggiore;
2. le due probabilità almeno 0,80: (a) `esame(x, confronto=spy, contanti=c, sharpe_versioni=S, n_versioni=3)` di `prova_001/esame.py`, voce `confronto_spy.probabilita_di_battere_lo_spy` (con Sharpe sopra lo SPY); (b) `esame(x - spy, sharpe_versioni=D, n_versioni=3)`, voce `esame.sconto.probabilita`. S e D sono gli Sharpe delle tre versioni di questa prova (strategia; differenza con lo SPY);
3. segnale rimescolato: 100 giri (seme 237) in cui la serie dentro/fuori di ogni titolo è spostata in cerchio di un numero di giorni a caso; il criterio 1 passa in al massimo 5;
4. **esame intero** con `giudizio.giudizio()`: al massimo un anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.

## 2025-2026 e bocciatura
Si apre una volta sola, con lo stesso codice, solo se passa tutto e il revisore scrive PASS. Passa se rende più dello SPY con discesa non superiore.
Fallisce se una condizione sopra manca, se il risultato dipende da un solo titolo (togliendo il migliore il criterio 1 non passa più) o se un controllo dei dati non torna.

## Cosa si consegna
`RISULTATI.md`, `AMBIGUITA.md`, `varianti.csv` (tre righe), codice; tabella delle versioni contro lo SPY, anni, numero di operazioni, quota di vinte.
