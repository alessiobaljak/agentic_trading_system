# Il piano di miglioramento delle strategie nel paper delle azioni (aperto il 30 dicembre 2026)

**Obiettivo**: più dello SPY degli stessi giorni con discesa non peggiore; al massimo un anno in perdita nel 2016-2024 oltre gli interessi; base 10.000 $. Ogni variante entra **accanto** all'originale; nessuna
strategia si spegne. Si guarda solo fino al 31/12/2024. Guadagni e probabilità qui sotto sono **stime del miglioratore, non misure**.

## Le voci, in ordine (guadagno se riesce × probabilità)
| # | Strategia | Cosa si cambia e perché | Dato | Cosa la fa fallire | Stima | Stato |
|---|---|---|---|---|---|---|
| 1 | Il rimbalzo del Nasdaq (35) | La stessa regola su 13 fondi (indici e settori), due posti, leva 1,5: l'originale sta quasi sempre in contanti e rende meno dello SPY con una discesa molto più piccola, quindi c'è spazio per usare di più il conto | Yahoo, giornaliere | i segnali arrivano tutti insieme nei crolli (discesa oltre quella dello SPY); i settori rimbalzano meno del Nasdaq; la serie differenza non arriva a 0,80 | +4-8 punti l'anno sull'originale; passa tutto: circa 15 su 100 | **chiusa, non passa** (`../ricerca/prova_256/RISULTATI.md`): 5,2% l'anno e discesa −53,9% contro 14,4% e −33,7% dello SPY; nessuna delle cinque condizioni; 2025-2026 non aperto |
| 2 | La notte con il modello (176) | Riaddestrare il modello ogni tre mesi invece di una volta l'anno, stesse impostazioni: impara da notti più recenti | già in casa | differenza con la versione annuale dentro il rumore dei semi (prova 189); nessun guadagno con la commissione per azione | +1-4 punti; circa 20 su 100 | regole in `../ricerca/prova_258/REGOLE.md`, da salvare prima del calcolo |
| 3 | La notte con il modello (176) | Il modello impara il guadagno al netto della commissione per azione. **Scesa di valore**: la commissione (0,0086 $ diviso il prezzo) si conosce già quando si decide, quindi impararla o toglierla dal punteggio (prova 194) è quasi la stessa cosa | già in casa | è quasi un doppione della 194 | quasi zero in più; circa 5 su 100 | non si scrive, se non dopo tutto il resto |
| 4 | La paura a breve (50) | Nei giorni fuori dallo SPY, titoli di Stato a 7-10 anni (IEF) invece dei contanti; fissata a leva 1,5, confronto alla stessa leva | già in casa | il 2022 (azioni e obbligazioni giù insieme); il rifugio rende poco sopra i contanti | +0,5-2 punti; passa tutto: circa 8 su 100 | doppioni controllati (non provata); regole in `../ricerca/prova_265/REGOLE.md`, da salvare prima del calcolo |
| 5 | Più borsa quando è calma (60) | La quota decisa dal VIX (quello che il mercato si aspetta) invece che dall'oscillazione già avvenuta | Yahoo | resta sempre nello SPY: perde nel 2018 e nel 2022, quasi certamente due anni in perdita | +1-2 punti; circa 5 su 100 | ultima |
| 6 | La notte con il modello (176) | **Verifica, non un guadagno**: rifare il conto del 2018-2024 con gli stessi modelli e le stesse regole aggiungendo le 31 società che mancavano dal file dei prezzi (`../ricerca/serie_complete.py`), accanto all'originale. Regole scritte prima: si dice solo di quanto cambiano guadagno, discesa e anni | barre in casa; le aste delle società nuove da scaricare | un cambio oltre il rumore dei semi vorrebbe dire che il risultato dipende da poche società: si scrive e si chiama il revisore | nessun guadagno atteso | aperta il 31/12 dalla sessione principale, **prima delle altre**; regole in `verifica_notte_prezzi_completi/REGOLE.md`, da salvare prima del calcolo |

## Fuori dall'elenco: cose già misurate o di altri
* La notte con il modello a leva 1,5 (prove 180 e 193): già misurata, non si ricalcola. Restano gli ostacoli veri (le aste chiedono 30.000 $, i 10.000 $ non bastano).
* Le strategie del paper **insieme**: è il lavoro del regista (`../insieme/`), non di questo piano.
* Leva sulle singole strategie (prove 118, 119, 121, 205), scelta al netto della commissione (194), uscita senza aste (199), pesi e numero di titoli (178, 197), stop e prese di profitto (182, 183): già provate.
* Il prestito dei corti facili che Alpaca non fa pagare (riga del `../backlog.md`): è un errore di conto del paper, non un guadagno di una regola.

## Diario delle voci
* **30/12/2026**: piano aperto. Scritte le regole della voce 1 (prova 256). Nessun rendimento calcolato.
* **30/12/2026, voce 1 chiusa** (`../ricerca/prova_256/RISULTATI.md`): il paniere fa 5,2% l'anno con discesa −53,9%; lo SPY 14,4% e −33,7%; l'originale sul solo Nasdaq, rifatto a leva 1,5, 18,1% e −19,0% (t 2,92 con i giorni efficaci limitati ai veri). Aggiungere indici e settori peggiora: l'originale resta com'è. Regole salvate prima del calcolo; la frase sulla prova 119 (leva dell'originale già vista da chi ha scritto) risulta da questo diario.
* **30/12/2026, voce 2**: scritte le regole (prova 258). Nessun rendimento calcolato.
* **31/12/2026, voce 4**: doppioni controllati per nome, scritte le regole (prova 265). Nessun rendimento calcolato.
* **31/12/2026, voce 6**: scritte le regole (`verifica_notte_prezzi_completi/REGOLE.md`). Contate le società senza rendimenti (`conta.py`): 24 delle 31 mancano in almeno un giorno, 1.814 giorni-società su 23.751, 156 mesi-società; modelli di oggi, riallenamento solo accanto; circa 2.520 richieste ad Alpaca. Nessun rendimento calcolato.
