# Prova 235: comprare l'assicurazione sul VIX quando costa meno del previsto (solo 2016-2024)

**Nota della sessione principale dopo la revisione (30 dicembre 2026)**: i conti sono giusti, ma `esame.py` conta 3.258 giorni efficaci su 2.264 veri. Con il tetto ai giorni veri il t è **2,95** (serve 3) e la probabilità 2a è **0,765** (serve 0,80):
«esame intero: passa» qui sotto vale solo con il conteggio attuale. Intendendo «il criterio» del rimescolamento come la sola condizione 1 (`stock/VAULT.md`) passano 14 giri su 100, e anche la condizione 3 cade.

## Riepilogo
**Lettura scritta prima: non superata** (manca la condizione 2, secondo numero 0,759 sotto 0,80). Condizioni 1, 3 e 4 superate. **Esame intero: passa** (un anno in perdita, il 2022). Il periodo chiuso 2025-2026 non si apre.

| Versione (10.000 $, 2.264 sedute) | Guadagno totale | Annuo composto | Discesa massima | Sharpe | Ordini | Costi totali | Conto finale |
|---|---|---|---|---|---|---|---|
| SPY comprato e tenuto | 240,8% | 14,62% | -33,7% | 0,85 | 1 | circa 0 | |
| **V1 (fissata)** | 332,0% | 17,69% | -21,9% | 1,11 | 317 | 93,7 $ | 43.198 $ |
| V2 | 430,6% | 20,41% | -19,5% | 1,26 | 324 | 216,0 $ | 53.060 $ |
| V3 | 363,5% | 18,61% | -18,8% | 1,07 | 374 | 435,9 $ | 46.350 $ |

Sharpe su 252 giorni, senza togliere gli interessi (la borsa americana non ha 365 giorni). Gli ordini sono i singoli acquisti e vendite (V1: 166 giorni con ordini).

## La lettura, condizione per condizione (V1)
| Condizione scritta prima | Numero | Esito |
|---|---|---|
| 1. Più dello SPY con discesa non peggiore | 332,0% contro 240,8%; discesa -21,9% contro -33,7% | superata |
| 2a. Probabilità di battere lo SPY (Sharpe oltre gli interessi), almeno 0,80 | 0,807 | superata di poco |
| 2b. Serie differenza V1 meno SPY, con lo sconto per 3 versioni, almeno 0,80 | **0,759** (0,855 senza sconto) | **non superata** |
| 3. Segnale rimescolato: il criterio passa al massimo in 5 giri su 100 | 0 | superata |
| 4. Esame intero | un anno in perdita (2022), t robusto 3,54, probabilità con lo sconto 0,998 | **passa** |

Anni in perdita contati col guadagno composto del conto oltre gli interessi: V1 solo 2022, V2 solo 2022, V3 solo 2019. Sono gli stessi contati dall'esame.

Segnale rimescolato, in più: 14 giri su 100 soddisfano la sola condizione 1; il migliore guadagna 323,0% (V1 vera 332,0%), il mediano 201,3%; 0 giri hanno 2a sopra 0,80, 1 giro ha 2b sopra 0,80.

| Versione | 2a | 2b | t robusto | Probabilità dell'esame | Esame intero |
|---|---|---|---|---|---|
| V1 | 0,807 | 0,759 | 3,54 | 0,998 | passa |
| V2 | 0,911 | 0,765 | 3,81 | 1,000 | passa |
| V3 | 0,725 | 0,500 | 2,50 | 0,996 | no (t robusto 2,50 sotto 3) |

## Giorni di forte discesa e marzo 2020
* 82 giorni con lo SPY sotto -2%: somma dei rendimenti giornalieri V1 -191,8%, SPY -255,7%, differenza **+63,9 punti** (somma, non composto). Di questa: 25 giorni con VIXY tenuto tutto il giorno +42,2; 4 giorni di uscita all'apertura +14,0; 6 di entrata +6,4; 47 senza VIXY +1,3.
* Marzo 2020: V1 -0,7%, SPY -12,5%. **Senza marzo 2020**: V1 334,9% contro SPY 289,5%. Il vantaggio scende da 91 a 45 punti di guadagno totale.

## Anno per anno: guadagno composto di V1 meno SPY (punti)
| 2016 | 2017 | 2018 | 2019 | 2020 | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|---|
| -0,7 | -2,0 | +11,4 | -5,7 | +20,0 | -1,2 | +2,9 | -2,7 | +3,9 |

V1 sta sotto lo SPY in 5 anni su 9; il vantaggio viene soprattutto da 2018 e 2020.

## Accanto, solo per informazione
* V1 con scarto 0,05% per lato: 326,1%, discesa -21,9%.
* V1 valutata alle chiusure delle barre invece che all'asta: 332,0%, discesa -21,9%.

## La prova come è scritta e scala di tempo
Scala giornaliera. Regole in `REGOLE.md`: «F = prezzo di regolamento del primo contratto mensile con almeno 10 sedute alla scadenza»; «modello autoregressivo a media mobile di ordine (2,2) sul logaritmo del VIX, stimato ogni primo giorno del mese»; «p = F − previsione. Assicurazione a sconto se p < 0»; «V1 (fissata): SPY 100%; quando p < 0, SPY 90% e VIXY 10%»; V2 80/20; V3 «p ≥ 0 SVXY 30%; p < 0 VIXY 30%». Ordini all'asta d'apertura del giorno dopo, quote rimesse a posto al cambio di stato e il primo del mese.

Segnale: 396 giorni con p < 0 su 2.264, **69 episodi** (minimo richiesto 20). Per anno: 2016 20, 2017 22, 2018 136, 2019 33, 2020 36, 2021 2, 2022 7, 2023 25, 2024 115.

## Implementazione
In `stock/ricerca/prova_235/`: `dati.py`, `segnale.py`, `prova.py`; dati in `stock/ricerca/dati/p235/` (1 MB). Risultati: `segnale.csv`, `stime.csv`, `serie_giornaliere.csv`, `rimescolati.csv`, `risultati.json`, `varianti.csv`. Niente salvato in git; l'impronta del codice è nelle righe di `varianti.csv`. Seme 235. Serve la libreria `statsmodels` (versione 0.15.0), da aggiungere all'elenco delle librerie della ricerca.
Riproduzione: `python3 -m stock.ricerca.prova_235.dati`, poi `.segnale` (con `OMP_NUM_THREADS=1`, circa mezz'ora), poi `.prova`.

## Varianti provate
Tre, quelle scritte: V1, V2, V3. In `varianti.csv` ci sono anche le due righe di informazione e il riepilogo dei 100 rimescolamenti. Nessuna altra variante dei pesi o delle soglie.

## Variante migliore e varianti vicine
V2 ha guadagno, discesa e Sharpe migliori, ma la versione fissata è V1. Anche V2 non supera la condizione 2b (0,765). V1 e V2 vanno nella stessa direzione (più VIXY, più guadagno e meno discesa); V3 guadagna ma non supera t da 3.

## Controlli fatti
* Segnale ricalcolato in 40 giorni a caso usando solo i dati fino a quel giorno: identico (differenza massima 1e-12).
* V1 rifatta per altra via (quote frazionarie, prezzi corretti per i frazionamenti, senza costi): 337,4% contro 332,0%.
* Previsione a mano uguale a quella di statsmodels.

## Anomalie e possibili errori
* **Alto**: il segnale dipende da come si stima il modello. Da un solo punto di partenza: 378 giorni con p < 0 e 58 episodi; da sei: 392 e 65; versione fissata (otto partenze più rifinitura): 396 e 69, con 50 giorni diversi rispetto a quella da sei. Effetto sui rendimenti non misurato (sarebbe stata una variante in più). La condizione 2a passa per 0,007.
* **Medio**: le quote si calcolano al prezzo d'asta del giorno dell'ordine; un conto vero le deve decidere prima.
* **Medio**: le aste di VIXY sono a volte di poche centinaia di azioni, e 77 giorni non hanno asta di chiusura (usata la barra).
* **Basso**: le regole chiedono il controllo delle regole salvate in git; non letto lo storico (vietato dall'incarico).
* **Basso**: due comandi bloccati dal controllo delle aree per un percorso relativo, ripetuti col percorso assoluto.

## Non verificato
Lo studio di Cheng (non riletto); il valore attuale delle tasse SEC e FINRA; l'eseguibilità degli ordini d'asta su VIXY; la tenuta del risultato a un altro modo di stimare; il periodo 2025-2026 (non aperto).

## Varianti non previste che proporrei (non eseguite)
Nessuna da eseguire su questi dati: aggiustare il segnale dopo aver visto il risultato sarebbe un adattamento.

## Domande aperte
1. Il calcolo del segnale deve avere una regola di stima fissata nel testo (punti di partenza, o un altro metodo)? Le regole non la dicevano.
2. Per le prove future: i contanti fermi vanno contati senza interessi, come qui, o con gli interessi?

## Letture delle regole che ho dovuto scegliere
Tutte, con l'ora, in `AMBIGUITA.md` (15 scelte più l'aggiunta sulla stima).
