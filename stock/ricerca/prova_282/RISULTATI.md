# Prova 282: comprare alla riapertura dopo la pausa al ribasso. Risultati

**Fermata prima di ogni rendimento: il controllo delle pause non passa.** Nessun rendimento è stato calcolato, né prima né dopo la regola nuova sugli anni (letta alle 07:58 UTC del 31/12/2026).

## Riepilogo
* Controllo delle pause: **non passa**. Ritrovate 171 delle 237 pause al ribasso dell'elenco di NYSE, **72,2%** (minimo 80%). Riconosciute presenti nell'elenco 183 su 208, 88,0%.
* Il controllo sui 20 giorni scritti nelle regole era vuoto (0 casi su 0 nei due versi): il numero sopra viene da tutte le sedute 2020-2024 (AMBIGUITA 22).
* Eventi: 243 (il minimo era 100: passa), di cui 60 di società poi uscite dalla borsa.
* Lettura (quattro condizioni) ed esame intero: **non calcolati**. Non è né «passa» né «no»; la prova non è promettente perché non è arrivata ai rendimenti.

## La prova come è scritta, e scala di tempo
`REGOLE.md` di questa cartella, con la nota e la regola nuova in fondo. Barre da un minuto, operazioni chiuse in giornata.
«Controllo obbligatorio prima dei rendimenti: su 20 giorni del 2020-2024 presi a caso, quota delle pause riconosciute presenti nell'elenco NYSE e quota delle pause al ribasso dell'elenco (nell'universo)
ritrovate. Se una delle due è sotto l'80%, fermarsi e scriverlo.»

## Implementazione
Cartella `stock/ricerca/prova_282/`: `universo.py`, `scarica.py`, `pause.py`, `eventi.py`, `elenco.py`, `diagnosi.py`; `conto.py` è scritto ma **mai eseguito** (e quindi non provato). Dati in `stock/ricerca/dati/p282/`
(476 MB). Niente salvato in git; che le regole fossero già salvate in git non è stato controllato (storia di git vietata).

## Varianti provate
Nessuna eseguita. A, B e C sono in `varianti.csv` come «non eseguita».

## Controlli
| Anno | Eventi | di società uscite | Riconosciute in elenco | Pause dell'elenco ritrovate |
|---|---|---|---|---|
| 2016 | 15 | 5 | | |
| 2017 | 4 | 3 | | |
| 2018 | 7 | 2 | | |
| 2019 | 9 | 2 | | |
| 2020 | 131 | 24 | 116/131 = 88,5% | 114/171 = 66,7% |
| 2021 | 19 | 6 | 16/19 = 84,2% | 15/15 = 100% |
| 2022 | 17 | 6 | 16/17 = 94,1% | 13/14 = 92,9% |
| 2023 | 23 | 11 | 17/23 = 73,9% | 13/20 = 65,0% |
| 2024 | 18 | 1 | 18/18 = 100% | 16/17 = 94,1% |
| Totale | 243 | 60 | 183/208 = 88,0% | 171/237 = 72,2% |

* Marzo 2020: 117 eventi su 243 (48%).
* Titoli-giorno candidati: 59.089; senza barre al minuto 498 (0,8%). Pause riconosciute prima delle condizioni di orario e di -8%: 400. Circa 4.000 richieste ad Alpaca, circa 3 ore e mezza.
* **Perché si perdono le pause**: su 66 non ritrovate, 61 non hanno sulle barre la discesa del 5% chiesta dalla regola (mediana -3,3% dall'apertura di 5 minuti prima), 4 hanno prima un'altra pausa
  riconosciuta, 1 si sovrappone a una pausa dello SPY. Nessuna per mancanza del buco.
* La definizione di «al ribasso» per l'elenco è mia (AMBIGUITA 8). Togliendo dal conto le 19 perse con ultima chiusura sopra o entro l'1% dalla media dei 5 minuti si avrebbe 171/218 = 78,4%: non passerebbe
  comunque.
* Lettura stretta del buco (5 minuti vuoti): riconosciute in elenco 80/95 = 84%, ritrovate 58/237 = 24%.

## Guadagno per operazione, tabella contro lo SPY, variante migliore
Non calcolati.

## Anomalie e possibili errori nei dati
* `barre_complete.parquet` non ha SIVB (SVB Financial) né il simbolo FRC (c'è FRCB, legata a mano perché senza società).
* 25 serie aggiunte («~x») non hanno il minimo giornaliero: scaricato a parte.
* L'elenco di NYSE usa il simbolo di allora, il pannello quello di oggi (FB e META): i cambi di nome abbassano un poco le due quote; non misurato.
* L'elenco degli esclusi (`fondi_esclusi.csv`) è fatto da regole sui nomi e sul settore, rivedute a mano solo per le serie più scambiate.
* Le serie senza società (812, fra cui i fondi) restano fuori: può mancare qualche azione vera piccola.

## Varianti non previste che proporrei (non eseguite)
* Riconoscimento senza la soglia del 5% (basta il buco e il verso al ribasso), oppure con le bande vere della borsa (media dei 5 minuti, soglia per fascia del titolo). Sarebbe una regola nuova, scritta
  avendo ormai visto il controllo 2020-2024 (nessun rendimento).
* In alternativa usare l'elenco di NYSE come segnale per il 2020-2024; per il 2016-2019 non risponde, quindi la prova coprirebbe solo cinque anni.

## Domande aperte
1. Il controllo sui 20 giorni era vuoto: la sessione principale accetta il censimento su tutte le sedute al suo posto? (Con o senza, i rendimenti non si calcolano: il censimento non passa e il campione è vuoto.)
2. Si vuole riscrivere il riconoscimento delle pause come prova nuova o versione nuova delle regole? Lo deve scrivere chi scrive le regole, non chi le esegue.

## Letture scelte
Tutte in `AMBIGUITA.md` (punti 1-22 e l'ora di lettura della regola nuova), con dove sta ogni costo di `stock/README.md` (punti 12-15).
