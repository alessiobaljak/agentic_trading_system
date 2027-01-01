# Prova 340: comprare dopo l'annuncio di una cedola straordinaria, coperti con l'IWM

Scritta il 1° gennaio 2027 dallo scout delle azioni, prima di ogni calcolo. Nessun rendimento guardato: solo contati i depositi.
**In fila dopo la 339**: anche se lo studio ha ragione, la versione coperta batte lo SPY a fatica.

## Perché dovrebbe funzionare
Una cedola pagata una volta sola dice che ci sono soldi in più e che chi comanda li restituisce. Gli studi vedono il rialzo nel giorno dell'annuncio;
chi è distratto arriva dopo, e chi vuole incassarla compra fino allo stacco.
Fonti (solo riassunti della ricerca web; le pagine SSRN rispondono 403, numeri NON verificati):
* Hyun Ahn, «The Special-Dividend Drift: Six Decades of Unmeasured Post-Announcement Returns», papers.ssrn.com/sol3/papers.cfm?abstract_id=7249419:
  circa +1,2% oltre il normale dalla seconda alla ventesima seduta dopo l'annuncio. Una seconda ricerca per titolo non l'ha ritrovato: il ricercatore
  lo cita come non verificato.
* «Ex-dividend day abnormal returns for special dividends», Journal of Economics and Finance (link.springer.com/article/10.1007/s12197-015-9317-7).

## Doppioni
Parenti per nome: 87 (cambi della cedola ordinaria), 159 (comprare il giorno prima del pagamento), 296 (la notte dello stacco).
Domanda diversa: la cedola una tantum, dal suo annuncio.

## Dati
* Eventi: ricerca a testo intero della SEC (efts.sec.gov/LATEST/search-index), 8-K con allegati, frasi «special cash dividend» e «special dividend» con
  «per share» e «declared». Provata il 1/1/2027: con la sola prima frase 142 (2016), 138, 163, 139, 124, 182 (2021), errore 500 (2022), 127, 124 (2024)
  documenti. Massimo 1 richiesta ogni 2 secondi.
* Prezzi: `dati/barre_tutte.parquet`, `legame_tutte.parquet` (`serie_complete.py`, `correggi()`, via le barre a volume zero); SPY da `dati/SPY.csv`.

## Regola del caso
1. Primo 8-K che annuncia quella cedola: importo per azione letto nel paragrafo della frase. Stessa società e stesso importo entro 120 giorni = stesso caso.
2. Importo almeno l'1% e al massimo il 40% della chiusura della seduta prima.
3. Fuori: fondi, cedole che sono parte di una fusione o di uno scorporo (stesso 8-K con «merger agreement» o «spin-off»), pagate in azioni.
4. Prezzo almeno 5 $, mediana degli scambi delle 20 sedute prima almeno 2 milioni di $.
5. Prima dei rendimenti: 40 casi a caso controllati sul testo; se meno di 34 sono annunci veri, ci si ferma. Meno di 500 casi in tutto = non misurabile.

## Entrata, uscita, quote
* t = prima seduta in cui il deposito è noto (accettato prima delle 16:00 = quel giorno, altrimenti la seduta dopo). Entrata alla chiusura di t+1,
  uscita alla chiusura di t+20.
* 10% del conto per caso, al massimo 10 insieme; se in un giorno ci sono più casi che posti, prima quelli con importo/prezzo più alto; gli altri si saltano.
* Spese (`stock/README.md`): 0,02% per lato su IWM e le 100 più scambiate, 0,05% sulle altre; tasse SEC e FINRA; cedole incassate se lo stacco cade
  nella tenuta (l'importo straordinario deve esserci: controllare che la serie dei prezzi non lo perda né lo conti due volte); prestito IWM 3%;
  comprato più venduto mai oltre il 200%; gambe riportate al peso ogni fine mese; contanti come in `prova_001/esame.py`.
* Conto da 10.000 $: 1.000 $ a posizione, la parte venduta è solo IWM; si dice quanto è venduta davvero.

## Versioni (3)
* **V1 (fissata)**: IWM venduto per il 100% del comprato.
* V2: senza copertura.
* V3: come V1, uscita alla chiusura dell'ultima seduta prima dello stacco (al massimo t+20).

## Anno di borsa che scende
La V1 è coperta per intero: conta solo lo scarto fra questi titoli e l'IWM.

## Il conto a mente
Circa 120 casi usati l'anno x 10% del conto x 1,2% = circa 14%; spese circa 1,7%, prestito circa 1,5%, interessi circa +1,5%: circa 12% l'anno, forse meno
perché a dicembre i casi si ammucchiano e i posti finiscono. Vicino alla media dello SPY, non sopra con margine. Probabilità di passare: circa 10%.

## Lettura, scritta prima (2016-2024, V1)
1. Rende più dello SPY degli stessi giorni con discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. Segnale rimescolato: stesse date e durate, società a caso dello stesso universo e con scambi simili, stessa copertura; 100 giri, il criterio 1 passa
   al massimo in 5.

**Esame intero, obbligatorio** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi), t robusto almeno 3,
probabilità almeno 0,80.

## 2025-2026
Stesso codice, una volta, solo dopo esame e revisione: più dello SPY degli stessi giorni con discesa non superiore.

## Cosa la fa fallire
La salita è tutta nel giorno dell'annuncio; i casi piccoli e poco scambiati fanno tutto il guadagno; dicembre concentra il rischio.
