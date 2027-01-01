# Prova 322: i titoli nominati nelle stesse notizie

## Riepilogo
**Esame intero: no.** V1 (fissata) rende -14.0% l'anno contro +14.4% dello SPY, con discesa -77.1% contro -33.7%; anni in perdita 2017, 2018, 2020, 2021, 2022, 2023, 2024.
Anche senza spese il comprato meno il venduto perde in V1 e V2 e rende quasi zero in V3. Nessuna informazione accanto cambia l'esito. Il periodo dal 2025 non è stato toccato.

## La prova come è scritta
`REGOLE.md`, con la «Nota della sessione» (legami solo dagli articoli di nasdaq.com).

## Implementazione
`dati.py`, `controlli.py`, `controlli_bis.py` (controlli sui soli nasdaq.com), `motore.py` (segnale e conto), `scarica_aste.py`, `calcolo.py` (aste, conti, rimescolato), `verifica.py`. Numeri completi in `risultati.json`, `serie.csv.gz`, `rimescolato.csv`, `aste.json`.
Dati in `ricerca/dati/p322/` (77 MB). Salvataggio in git: non fatto, quindi nessun numero di salvataggio. Seme del rimescolato 322, coppie del controllo 2: 3222.

## Controlli dei dati (rifatti)
| Controllo | Soglia | Numero | Esito |
| --- | --- | --- | --- |
| 1. Titoli dell'universo con un collegato, mese peggiore | almeno 300 | 680 (gennaio 2016) | passa |
| 2. Coppie a caso davvero insieme nell'articolo | almeno 40 su 50 | 45 su 50 | passa |
| 3. Titoli dell'universo poi usciti, con collegati | si dice | 67 su 928 (prima del filtro 534) | detto |

Esiti di prima in `controllo*_prima.*`. Aste: 66.181 coppie giorno e titolo richieste, 65.775 prezzi d'asta usati, 406 con l'apertura della barra (0,6%).

## Versioni provate
Tre (V1, V2, V3), in `varianti.csv` insieme alle righe di sola informazione. Le tre righe «non eseguita» delle 02:25 restano.

## Risultati per versione
| Versione | Operazioni | Rendimento l'anno | Discesa | Sharpe oltre i contanti | Sharpe grezzo | Spese $ | Conto finale $ |
| --- | --- | --- | --- | --- | --- | --- | --- |
| V1 | 30675 | -14.0% | -77.1% | -0.74 | -0.64 | 2688 | 2593 |
| V2 | 29878 | -14.2% | -80.6% | -1.03 | -0.90 | 2677 | 2529 |
| V3 | 7176 | -2.4% | -47.1% | -0.11 | -0.02 | 2191 | 8032 |
| SPY stessi giorni | - | +14.4% | -33.7% | 0.73 | - | - | 33525 |

### Esame
| Condizione | Soglia | V1 | V2 | V3 |
| --- | --- | --- | --- | --- |
| Più dello SPY con discesa non peggiore | sì | no | no | no |
| Probabilità di battere lo Sharpe dello SPY (giorni efficaci mai sopra i veri) | 0,80 | 0.000 (0.000) | 0.000 (0.000) | 0.005 (0.006) |
| Serie differenza con lo sconto, 3 versioni | 0,80 | 0.000 | 0.000 | 0.008 |
| Anni in perdita oltre gli interessi (somma e composto: uguali) | nessuno | 7 | 7 | 5 |
| t robusto (con giorni efficaci mai sopra i veri) | 3 | -2.35 (-2.20) | -3.07 (-3.07) | -0.34 (-0.34) |
| Probabilità della serie con lo sconto | 0,80 | 0.000 | 0.000 | 0.072 |
| Segnale rimescolato (solo V1): giri su 200 che passano il criterio | al massimo 10 | 0 (passa) | - | - |

Rimescolato: mediana -4.2% l'anno, massimo +3.8%; V1 agli stessi prezzi (apertura delle barre) -14.3%, superata da 199 giri su 200. Il segnale vero va quindi **peggio** del caso.

### Per anno
| Anno | V1 | V1 oltre interessi | V2 | V2 oltre | V3 | V3 oltre | SPY | Interessi |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2016 | +6.5% | +6.2% | +22.5% | +22.2% | -10.3% | -10.6% | +12.0% | +0.3% |
| 2017 | -27.4% | -28.3% | -25.6% | -26.6% | -13.1% | -14.1% | +21.7% | +0.9% |
| 2018 | -19.4% | -21.4% | -21.7% | -23.6% | -11.1% | -13.1% | -4.6% | +1.9% |
| 2019 | +7.0% | +4.9% | +13.2% | +11.1% | +12.9% | +10.8% | +31.2% | +2.1% |
| 2020 | -22.0% | -22.4% | -42.9% | -43.2% | +16.9% | +16.5% | +18.3% | +0.4% |
| 2021 | -31.7% | -31.7% | -17.2% | -17.3% | -29.9% | -30.0% | +28.7% | +0.0% |
| 2022 | -3.6% | -5.6% | -14.2% | -16.3% | +20.2% | +18.1% | -18.2% | +2.0% |
| 2023 | -9.8% | -14.9% | -9.2% | -14.3% | -2.0% | -7.2% | +26.2% | +5.2% |
| 2024 | -16.2% | -21.3% | -15.0% | -20.1% | +6.4% | +1.3% | +24.9% | +5.1% |

2016-2019 a parte: V1 -9.6% (discesa -49.8%); V2 -5.2% (discesa -47.9%); V3 -6.0% (discesa -40.8%); SPY +14.3%.

## Sensibilità alle versioni vicine e informazioni
| Informazione (non sono versioni) | V1 | V2 | V3 |
| --- | --- | --- | --- |
| Prestito zero | -12.5%, discesa -73.9% | -12.3%, discesa -77.3% | +0.6%, discesa -44.5% |
| Prestito 15% | -21.4%, discesa -89.2% | -22.9%, discesa -91.6% | -11.4%, discesa -72.6% |
| Corti senza i titoli oggi non facili | -17.0%, discesa -82.6% | -14.5%, discesa -80.2% | -6.4%, discesa -57.2% |
| Comprato meno venduto senza spese né interessi | -9.8%, discesa -67.2% | -11.0%, discesa -74.8% | +0.7%, discesa -44.0% |

## Posizioni ed esecuzione
| Posizioni | V1 | V2 | V3 |
| --- | --- | --- | --- |
| Gamba comprata media dopo gli ordini | 80.6% | 80.5% | 82.9% |
| Gamba venduta davvero, media | 80.7% | 80.1% | 83.4% |
| Gamba venduta, minimo | 22.5% | 32.9% | 76.0% |
| Titoli venduti, media | 19.96 | 19.96 | 19.98 |
| Lordo massimo alla chiusura | 230.5% | 222.9% | 252.1% |
| Giorni con lordo oltre 200% | 10 | 5 | 52 |
| Vendite saltate per la regola SEC 201 | 125 | 89 | 15 |
| Titoli saltati perché troppo cari | 1148 | 1284 | 69 |
| Uscite senza prezzo (ultima chiusura) | 3 | 2 | 2 |
| Chiusure per margine | 0 | 0 | 0 |

## Anomalie e possibili errori
* **Alto**: con i soli articoli di nasdaq.com i legami delle società poi uscite quasi spariscono (67 su 928). L'universo dei legami pende verso chi è sopravvissuto; di quanto cambi i rendimenti non è misurato.
* **Alto** (regola del 200%): il lordo supera il 200% durante la tenuta in 10, 5 e 52 giorni (massimo 252% in V3): le regole riportano al peso a calendario, non c'è un controllo giornaliero. Non cambia l'esito.
* **Alto** (processo, già detto): nella prima parte è stato stampato per errore l'inizio di `prova_316/varianti.csv`. Non aperto in questa ripresa.
* Segno controllato senza il motore (`verifica.py`): 467 settimane, comprato meno venduto per 0,9 circa -11.4% l'anno senza spese (t semplice -1,5), -4.6% senza le cinque settimane peggiori; correlazione media fra segnale e rendimento dopo -0,012; fra segnale e rendimento proprio delle stesse 5 sedute 0,38.
* Il prestito al 3% e le spese pesano, ma non sono la causa: a prestito zero V1 e V2 restano negative.
* I giorni efficaci dell'esame superano i veri in V1 e V3: con il tetto il t cambia poco (tabella).
* Il settore per V2 manca per il 12,6% dei titoli con legami: quelle coppie sono escluse.

## Versioni non previste che proporrei (non eseguite)
Nessuna. Rovesciare il segno dopo aver visto il risultato sarebbe adattare.

## Domande aperte
Nessuna.

## Non verificato
Revisione indipendente del codice; le 45 coppie confermate non rilette a mano (controllo automatico su simbolo o nome); vendibilità allo scoperto nel passato (nota solo quella di oggi); ordini d'asta sul conto demo; i test comuni non sono stati lanciati (nessuno strumento comune toccato).

## Letture delle regole scelte
In `AMBIGUITA.md`, comprese quelle chiuse alla ripresa e il posto di ogni spesa.
