# Prova 327: comprare le società andate male prima della loro assemblea annuale dei soci

Scritta il 1° gennaio 2027 (scout delle azioni), prima di ogni calcolo. Nessun rendimento guardato. **In fondo alla fila**: il conto a mente non arriva allo SPY.

## Perché dovrebbe funzionare, e la fonte
Prima dell'assemblea i dirigenti rispondono ai soci scontenti: concentrano lì le notizie buone. La data è nota con settimane di anticipo.
Dimitrov e Jain, «It's Showtime: Do Managers Report Better News Before Annual Shareholder Meetings?», Journal of Accounting Research 49(5), 2011, pp. 1193-1221: rendimenti in eccesso positivi nei 40 giorni prima, più alti dove lo scontento è maggiore. https://ideas.repec.org/a/bla/joares/v49y2011i5p1193-1221.html (la misura esatta non è stata letta).
Nessuna parente per nome (cercati «assemblea», «voto», «Dimitrov», «Jain»).

## Dato e disponibilità
- Avviso di convocazione (modulo DEF 14A) da EDGAR: elenco da `data.sec.gov/submissions/` o dagli indici trimestrali; la data dell'assemblea è nel testo. Verificato il 1° gennaio 2027 con una richiesta (Apple: depositato il 6 gennaio 2017, assemblea il 28 febbraio 2017).
- Richieste alla SEC: 1 ogni 2 secondi, nome generico del codice. Si scaricano solo i documenti dei casi che passano il filtro (circa 4.500, circa 3 ore). File in `ricerca/dati/p327/`, documenti cancellati dopo l'estrazione.
- Prezzi: `ricerca/dati/barre_tutte.parquet`, `legame_tutte.parquet`, `rettifiche.correggi()`.

## Universo e segnale
- Le 1.500 società più scambiate (media 60 giorni) alla data di deposito, prezzo almeno 5 $, senza fondi quotati e chiusi.
- Filtro: rendimento dei 12 mesi fino al giorno del deposito nel terzo peggiore dell'universo.
- Data dell'assemblea: estratta da «to be held on» e simili; si accetta solo se è fra 20 e 70 giorni di calendario dopo il deposito; se non si trova o sono due diverse, il caso si salta e si conta. Nota quando il documento è depositato.
- Assemblee straordinarie (DEFM14A e simili) non contano.

## Entrata, uscita, quote, spese
- Entrata: acquisto all'asta di chiusura della seconda seduta dopo il deposito (o 40 sedute prima dell'assemblea, se più tardi). Uscita: asta di chiusura dell'ultima seduta prima dell'assemblea.
- Posizioni del 5%, al massimo 20; nell'affollamento di primavera entrano prima quelle col rendimento a 12 mesi peggiore.
- Copertura: IWM venduto allo scoperto per lo stesso valore (quote intere); comprato più venduto al massimo 200%; tutte e due le gambe riportate al peso ogni mese.
- Spese di `stock/README.md`: 0,05% per lato (0,02% le 100 più scambiate e IWM), aste più 0,0043 $ per azione, prestito 3% su IWM (accanto zero e cinque volte), dividendi, tasse di vendita, margine, debito 6,75% se serve.

## Versioni (2), fissata la V1
- **V1 (fissata)**: sopra, neutra rispetto alla borsa.
- V2: SPY al 100% sempre, più V1 a metà (posizioni 2,5%, IWM 50%).

Coerenza con l'esame: V1 è coperta, quindi un anno di borsa in calo può chiudere in guadagno se i titoli scelti tengono meglio dell'IWM; nei mesi senza assemblee restano i contanti che rendono.
Conto a mente: circa 500 casi l'anno ma affollati in primavera: 20 posti riempiti circa 3-4 volte l'anno × 1,5% netto per posto × conto intero = circa +5%, più circa 2% di interessi: **sotto lo SPY di un anno medio**. L'1,5% è un'ipotesi.

## Lettura scritta prima (2016-2024)
1. Criterio del proprietario: V1 più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=2`).
3. Segnale rimescolato (stessi titoli, date di assemblea spostate a caso di 60-300 giorni): il criterio passa al massimo 5 giri su 100.
4. Esame intero (`giudizio.py`): nessun anno in perdita oltre gli interessi, t robusto da 3, probabilità da 0,80.
Accanto, solo informazione: la stessa V1 con le date spostate, per separare l'effetto assemblea dall'effetto «perdenti».

## Nel 2025-2026 e cosa la fa fallire
Passa se, con lo stesso codice, rende più dello SPY degli stessi giorni con discesa non peggiore. Fallisce se l'effetto era degli anni vecchi, se è tutto nelle trimestrali di primavera (che capitano nella stessa finestra), o se le perdenti continuano a perdere.
