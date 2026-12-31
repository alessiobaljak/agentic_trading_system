# Prova 280: fermata al controllo dei dati (31/12/2026). Nessun rendimento calcolato.

## Riepilogo
La prova **non è stata calcolata**: il numero di azioni, denominatore del segnale, è sbagliato in troppi dei casi che deciderebbero le vendite allo scoperto. Non c'è esito (né «passa» né «no»).

## La prova come è scritta e scala di tempo
`REGOLE.md` (sha256 238955a764cb...), due ribilanciamenti al mese, 2016-2024, versioni A (10 corti al 3%), B (20 all'1,5%), C (A con due metà mese), coperte con IWM sopra lo SPY.

## Implementazione
`scarica.py`, `descrizioni.py`, `lega.py`, `comune.py`, `nomi.py`, `conta_azioni.py`, `universo.py`, `guarda_casi.py`, `controllo_rapporti.py`. `conta_legami.py` è il primo conto (tutti i tipi). Nessun codice del conto. Niente salvato in git. Dati in `stock/ricerca/dati/p280/` (134 MB, nessun archivio grezzo tenuto).

## Varianti provate
Zero calcolate. A, B, C registrate come non calcolate in `varianti.csv`.

## Controlli dei dati
* File SEC: 214 su 214 (2016 - novembre 2024). CUSIP legati a una serie di prezzi: 7.548 su 35.527; serie con un legame: 5.969 su 6.312.
* Simboli non legati (coppie simbolo e metà mese, prezzo da 5 $, almeno 1 milione non consegnato): **4,25%** fra le sole azioni. Ma: 47% contando tutti i tipi, 9,3% e 7,0% con elenchi di fondi più stretti. La soglia del 5% è superata o no a seconda della definizione, affinata guardando questi numeri (`AMBIGUITA.md`, lettura 19).
* Universo: 1.500 titoli in 210 ribilanciamenti (aprile 2016 - dicembre 2024). Titoli sopra lo 0,2% per metà mese: minimo 0, mediana 8, massimo 29 (`conteggi.csv`). Meno di 10 in 133 ribilanciamenti su 210, meno di 20 in 191: la versione A avrebbe posti vuoti nel 63% dei ribilanciamenti.
* Fra i sopra soglia, il 21,3% è di serie uscite dalla borsa. Universo senza righe SEC: 0,5%. Numero di azioni: 91,8% dal frontespizio, 6,4% dalla media ponderata, 1,8% da `CommonStockSharesOutstanding`.
* Scartate 16 serie legate a una società con nome diverso (`societa_scartate.csv`); esclusi 419 titoli esteri, 52 non ordinari, 32 fondi (`fondi_esclusi.csv`).

## I 20 rapporti più alti
| Giro | Errori | Causa |
|---|---|---|
| 1 | 20 su 20 | numeri finti (da 1 a qualche migliaio di azioni) prima di quotazioni, scorpori, fusioni (Fox, TechnipFMC, UWM, Switch) |
| 2, dopo «sotto un milione non vale» | più di 2 (BRC, AMC letta come American Shared Hospital, QuantumScape, ESS Tech, Rumble, Nikola, Indaptus) | numeri di prima della fusione; società sbagliata |
| 3, dopo la lettura 21 (non ammessa dal mandato) | più di 2 | vedi sotto |

Terzo giro (`controllo_20.csv`; «dopo» è il primo frontespizio successivo, usato solo per controllare):
* sbagliati con prova nei dati di casa: Nikola 7,1 milioni contro 379 (2 righe), QuantumScape 6,2 e 23 contro 95 (4 righe), Indaptus 1,9 contro 8,2, Basic Energy 0,08 contro 26 (frazionamento applicato alle vecchie azioni di prima del fallimento);
* probabilmente sbagliati, a memoria e non verificati: C3.ai 3,5 milioni (2 righe), Blue Owl 6,9, Astra 7,9;
* dubbi (numero vecchio dopo forti emissioni): Inspire Veterinary, ToughBuilt, Cingulate, MicroCloud (2 righe);
* corretto: AeroCentury (MPU); Redbox (2 righe) conta solo una classe.

## Risultati, variante migliore, sensibilità
Nessuno.

## Anomalie e possibili errori di dato
* `azioni_frontespizio.parquet` e `conti/` contengono numeri da 1 a poche migliaia di azioni e numeri della società scatola o privata sotto il CIK della società quotata.
* `legame_serie.parquet` lega la serie AMC (giugno 2020) al CIK di American Shared Hospital Services; altre 15 serie scartate per nome diverso (non verificate una per una: qualcuna può essere un cambio di nome).
* Lista delle soglie, aste, prestito: non toccati.

## Varianti non previste che proporrei (non eseguite)
Nessuna versione nuova. Per rifare la prova servirebbe prima un numero di azioni affidabile (per esempio solo frontespizi di 10-K e 10-Q depositati dopo la fusione, con un controllo contro la media ponderata) scritto in regole nuove prima di ogni rendimento.

## Domande aperte
1. Si vuole riaprire la prova con una regola sul numero di azioni scritta prima, e con quale?
2. La soglia «oltre il 5% di simboli non legati» su quale popolazione si conta?
3. Con una mediana di 8 titoli sopra lo 0,2%, la soglia e il numero di posti restano quelli?

## Letture delle regole
Tutte in `AMBIGUITA.md` (1-22).

## Non verificato
Nessun rendimento, nessun esame, nessun giro a caso, nessuna asta, nessuna lista delle soglie. La storia di git non è stata letta (le regole risultano senza modifiche con `git status`). Lo script `guarda_casi.py` e gli errori «a memoria» non sono stati confrontati con i documenti della SEC.
