# Idee crypto, 1° gennaio 2027, giro delle 08:17

Nessun risultato di altre strategie aperto. Nessun rendimento delle idee guardato: solo conteggi e controlli che i dati esistano. Doppioni controllati per nome con
`python3 -m research.src.registro --doppioni`. In ordine di guadagno atteso.

## Con le regole scritte
| idea | prova | cosa | perché | probabilità / se riesce | file |
|---|---|---|---|---|---|
| 402 | 347 | Fra le 100 monete, comprare dove gli acquisti a mercato sono forti a pronti e deboli sul perpetuo, vendere il contrario; a settimana | chi paga in contanti tiene, chi compra a leva deve richiudere | 10% / 10-25 punti l'anno | `research/programma7/TRECENTOQUARANTASETTESIMA.md` |
| 403 | 348 | Ordine d'acquisto lontano che segue il Bitcoin, coperto vendendo Bitcoin: si riempie solo se la moneta crolla da sola | pagati per comprare da chi deve vendere subito (Brunnermeier e Pedersen 2009) | 12% / 5-20 punti l'anno | `research/programma7/TRECENTOQUARANTOTTESIMA.md` |

Dati: per la 347 le candele giornaliere a pronti 2020-12/2024; per la 348 le candele a 5 minuti dei soli mesi che servono. Tutto gratuito e raggiungibile; da scaricare.

## In coda, senza regole
| idea | cosa | perché e fonte | stima e motivo |
|---|---|---|---|
| 404 | Fra le monete, comprare quelle il cui possessore medio è in perdita e vendere quelle in grande guadagno (valore di mercato diviso valore al costo sulla catena) | dato mai usato; Grinblatt e Han 2005. Gratuito e controllato (community-api.coinmetrics.io) | 7% / 5-15 punti: solo circa 45-55 monete vecchie hanno il dato; parente per nome: idea 280 |
| 405 | Quota del volume su Coinbase rispetto a Binance, e come cambia, fra le monete | chi compra su Coinbase è la domanda americana a pronti. Dati gratuiti (candele di Coinbase, controllate) | 7% / 5-15 punti: manca uno studio; parenti per nome: prove 72, 87, 105 (lì prezzo e quotazione, qui quantità) |
| 406 | Annunci di Binance che tolgono coppie a margine (chi ha preso in prestito è chiuso a forza a un'ora nota) | venditori e compratori costretti; elenco annunci raggiungibile | 5% / 2-6 punti: il verso dipende da chi è più indebitato, capienza piccola; da contare gli annunci |
| 407 | Variabilità del funding fra le monete (vendere quelle con funding instabile) | folla che entra ed esce di fretta; idea nostra | 4% / pochi punti: rischio di essere F5 con un altro nome |
| 408 | Binance rimpicciolisce il passo di prezzo di un perpetuo (annunci con data e ora) | cambia chi offre liquidità; nessuno studio crypto trovato | 3% / 1-4 punti: verso incerto |
| 409 | Robinhood aggiunge una moneta: vendere dopo la salita | nuovi piccoli compratori americani | 3% / 1-2 punti: pochi casi 2021-2024 |
| 410 | Avvisi di cautela di Upbit: vendere il perpetuo | i coreani sono costretti a uscire prima della cancellazione | non provabile oggi: la pagina degli annunci di Upbit è chiusa ai programmi (blocco Cloudflare, provato); serve un archivio degli avvisi |

## Fonti lette nel giro
Studi: Kim e Hansen 2026 (già provato, prova 133); Szemerey e Szulyovszky 2026 (SSRN 7780918); ricerca sugli indirizzi pubblici di Hyperliquid (arXiv 2608.04373, non proposto:
già idee 132 e 135 vicine). Video (due ricerche su youtube.com, https://www.youtube.com/watch?v=sV_B03EfZLw e https://www.youtube.com/watch?v=Dr3sE_6K4Dw visti solo nei
titoli): nessuno spiega regole precise nuove, nessuna idea presa da lì.

## Righe per `research/idee/LOG.md` (le scrive la sessione principale)
* 1 gennaio 2027: 402 (prova 347, contanti contro leva) e 403 (prova 348, ordine che segue il Bitcoin) con le regole scritte; 404-409 in coda; 410 senza dato (Upbit).
