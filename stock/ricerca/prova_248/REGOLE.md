# Prova 248: comprare le società appena uscite dal fallimento, al posto di una parte dello SPY

Scritte il 30 dicembre 2026, prima di ogni calcolo di rendimento. Sono stati contati solo i depositi (`conta.py`, nessun prezzo).
Parenti per nome: azioni 72 (scorpori), 79 (avvisi di cancellazione). Domanda diversa: le azioni **nuove** che escono da una procedura di fallimento.

## Perché dovrebbe funzionare
Chi riceve le azioni nuove sono i creditori (banche, fondi di prestiti e di obbligazioni): non possono o non vogliono tenere azioni e vendono senza guardare il prezzo.
La società è fuori dagli indici e quasi senza analisti: pochi comprano. Chi compra dopo le prime vendite incassa lo sconto.
* Eberhart, Altman, Aggarwal, «The equity performance of firms emerging from bankruptcy», Journal of Finance 54(5), 1999: 131 società (1980-1993), rendimenti sopra l'atteso.
* Studi successivi non tutti concordi (Jory e Madura 2010, non letto per intero; CFA Institute 2026 sulle uscite 2002-2016): può non reggere più.

## Dati
Tutti gratuiti. EDGAR: moduli 8-K con la voce 1.03 (fallimento), moduli 8-A12B (ammissione a NYSE o Nasdaq), ricerca nel testo `efts.sec.gov` (provata: risponde).
Prezzi: barre giornaliere di Alpaca dal 2016 (anche società uscite), con `correggi()` di `rettifiche.py`, società legata alla serie con `attacca()` di `legame.py`, barre a volume zero buttate. SPY totale da `dati/SPY.csv`.
Conteggio indicativo (testo «plan of reorganization» nei soli 8-A12B): circa 70 società nel 2016-2024; il metodo sotto, che unisce la voce 1.03, ne dovrebbe trovare di più [stima].

## Universo ed evento
Evento = un 8-A12B per azioni ordinarie di una società (a) il cui testo cita il piano di riorganizzazione o il Chapter 11, oppure (b) che ha depositato un 8-K voce 1.03 nei 36 mesi prima.
Condizioni, tutte note il giorno dell'entrata: la prima barra della serie arriva entro 126 sedute dal deposito; nelle 20 sedute prima di quella barra la stessa società non ha barre
(sono azioni nuove, non le vecchie); prezzo di almeno 5 $; mediana degli scambi delle sedute già viste di almeno 1 milione di dollari; esclusi fondi e società veicolo.
L'elenco degli eventi si chiude e si salva **prima** di calcolare un rendimento, con un controllo a mano di 20 casi presi a caso.

## Entrata, uscita, quote, spese
* Conto di partenza 10.000 $. Base: 100% SPY. Ogni evento prende il **10%** del conto tolto dallo SPY; al massimo 10 posizioni insieme (se piene, l'evento nuovo si salta). Nessun debito, nessuno scoperto.
* Entrata all'asta di chiusura, uscita all'asta di chiusura (ordini «cls»). Spese: 0,05% per lato sul titolo, 0,02% sullo SPY, più tasse SEC e FINRA e 0,0043 $ per azione sulle aste (`stock/README.md`).
  Se la serie finisce prima dell'uscita: ultimo prezzo; se la società fallisce di nuovo o esce dalla borsa senza un prezzo d'uscita verificabile, **-100%** sulla posizione (e accanto, per informazione, l'ultimo prezzo).

## Versioni (tre, tutte riportate)
| Versione | Entrata (sedute dalla prima barra) | Tenuta |
|---|---|---|
| **V1 (fissata)** | chiusura della 21ª | 126 sedute |
| V2 | chiusura della 5ª | 252 sedute |
| V3 | chiusura della 63ª | 126 sedute |

## Lettura scritta prima (2016-2024, sulla V1)
1. Rende più dello SPY degli stessi giorni con una discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: 100 giri; ogni evento sostituito, nelle stesse date, da un titolo a caso di `simboli_noti()` con scambi e prezzo simili. Il criterio 1 passa al massimo in 5 giri.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

**Nel 2025-2026** (solo dopo esame e revisione, stesso codice): più dello SPY degli stessi giorni con discesa non peggiore; con meno di 5 eventi la prova non passa (non misurabile).
**La fa fallire**: meno di 40 eventi buoni nel 2016-2024 (non misurabile, si scrive e si ferma); guadagno dovuto a uno o due titoli (si riporta il risultato senza i 3 migliori, per informazione);
troppi titoli scartati dal legame con i prezzi (riportare la quota persa e in che direzione pesa).

## Si consegna
Elenco degli eventi, `varianti.csv`, tabella delle tre versioni contro lo SPY per anno, rimescolamento, esame.
