# Prova 237: le «tartarughe» fra le 30 azioni più scambiate, risultati (2017-2024)

## Riepilogo
**Non passa.** Su quattro condizioni ne regge una sola (il segnale rimescolato). **Esame intero: no** (t robusto 2,20 sotto 3; due anni in perdita oltre gli interessi, 2018 e 2022). Da 10.000 $ la versione fissata arriva a 20.252 $, lo SPY a 29.934 $. La discesa è però circa la metà di quella dello SPY. Nessun dato dopo il 31 dicembre 2024.

## La prova come è scritta
Testo intero in `REGOLE.md`. Regola: «Si compra quando il prezzo supera il massimo degli ultimi 20 giorni, si vende quando scende sotto il minimo degli ultimi 10.» Scala: barre di un giorno. Universo: ogni anno le 30 azioni con più dollari scambiati l'anno prima. 1/30 del conto per titolo, niente debito, niente scoperto.

## Implementazione
`scarica.py` (dati, sola lettura da Alpaca), `fondi.py`, `universo.py`, `prova.py`, `minuti.py` e `verifica.py` (controlli). Commit: nessuno (l'incarico vieta di salvare in git e di leggere la storia). Impronta di `prova.py`: `d8ddee78bb37`. Seme 237. Dati di passaggio in `stock/ricerca/dati/p237/` (82 MB, servono per rifare il calcolo).

## Versioni provate
Tre, quelle scritte, registrate in `varianti.csv`. Nessun'altra.

## Risultati
| | V1 fissata (20/10) | V2 chiusura, apertura dopo | V3 (55/20) | SPY con dividendi |
|---|---|---|---|---|
| Guadagno composto 2017-2024 | +102,5% | +87,2% | +104,4% | +199,3% |
| 10.000 $ diventano | 20.252 | 18.722 | 20.438 | 29.934 |
| All'anno | 9,2% | 8,2% | 9,4% | 14,7% |
| Discesa più grande | -16,4% | -17,4% | -15,0% | -33,7% |
| Sharpe oltre gli interessi (252 giorni) | 0,71 | 0,61 | 0,77 | 0,72 |
| Operazioni (ancora aperte a fine 2024) | 1457 (6) | 1456 (7) | 646 (11) | |
| Quota di vinte (chiuse) | 44% | 43% | 47% | |
| Media per operazione chiusa | +1,30% | +1,15% | +2,86% | |
| Parte del conto investita, media | 45% | 45% | 44% | 100% |
| t robusto | 2,20 | 1,86 | 2,16 | |
| Probabilità di battere lo SPY (2a) | 0,48 | 0,37 | 0,55 | |
| Probabilità con lo sconto, differenza con lo SPY (2b) | 0,12 | 0,08 | 0,12 | |

Costo per operazione completa: 0,04% di scarto più le tasse sulla vendita; in V2 anche 0,0043 $ per azione per lato. I costi sono già dentro tutti i numeri.

## Lettura scritta prima (decide solo V1)
| Condizione | Numero | Esito |
|---|---|---|
| 1. Più dello SPY e discesa non peggiore | +102,5% contro +199,3%; discesa -16,4% contro -33,7% | **no** (la discesa sì, il guadagno no) |
| 2a. Probabilità di battere lo SPY, con Sharpe sopra | 0,48; Sharpe 0,71 contro 0,72 | **no** |
| 2b. Differenza con lo SPY, con lo sconto | 0,12 | **no** |
| 3. Rimescolato: criterio 1 in al massimo 5 giri su 100 | 0 su 100 | sì |
| 4. Esame intero | t 2,20; anni in perdita 2018 e 2022; probabilità con lo sconto 0,96 | **no** |

**La condizione 3 non dice che il segnale funziona.** Nessun giro passa il criterio 1 perché lo SPY è molto sopra. Il guadagno mediano dei giri a caso è +111,9%, sopra il +102,5% di V1, e 64 giri su 100 fanno più di V1. I giri a caso comprano e vendono alla chiusura; V1 con la stessa esecuzione fa +83,4%. La discesa mediana dei giri è però -20,7%, peggiore del -16,4% di V1.

**Dipendenza da un titolo.** Il migliore è TSLA (2.065 $ su 8.834 $ di guadagno delle operazioni). Senza, V1 fa +76,1% con discesa -15,8%. Il criterio 1 non passava nemmeno prima.

**AMD da sola** (solo informazione, fuori dall'esame, scelta sapendo il futuro): +545%, discesa -33,2%, 43 operazioni.

## Anni (V1)
| Anno | Conto | Interessi | Oltre gli interessi, composto | SPY |
|---|---|---|---|---|
| 2017 | +11,0% | 0,9% | +10,1% | +21,7% |
| 2018 | -2,5% | 1,9% | **-4,4%** | -4,6% |
| 2019 | +13,1% | 2,1% | +11,0% | +31,2% |
| 2020 | +20,3% | 0,4% | +20,0% | +18,3% |
| 2021 | +10,3% | 0,0% | +10,2% | +28,7% |
| 2022 | -11,7% | 2,0% | **-13,7%** | -18,2% |
| 2023 | +22,1% | 5,2% | +17,0% | +26,2% |
| 2024 | +15,6% | 5,1% | +10,5% | +24,9% |

Col guadagno composto gli anni in perdita restano gli stessi due, per tutte e tre le versioni. Tutte e tre in `risultati/anni.csv`.

## Variante migliore e sensibilità
Decide solo V1. V3 è la più alta per guadagno e Sharpe, di poco, ma non passa nessuna delle condizioni 1, 2a per soglia, 2b o 4. Le tre versioni sono vicine fra loro (+87% / +104%) e tutte molto sotto lo SPY.

## Controlli e anomalie
* Due massimi giornalieri di Alpaca sbagliati, confermati al minuto: TSLA 4/3/2021 (291,31 contro 222,82) e NVDA 10/6/2024 (195,08 contro 122,55). Correggendoli le operazioni delle tre versioni non cambiano. Il difetto può toccare altre prove che usano i massimi giornalieri.
* V1 rifatta a parte, con un ciclo semplice titolo per titolo: stesse date di entrata e uscita (0 differenze). Non è una revisione indipendente: stessi dati e stesso autore, e quote e costi non sono ricontrollati.
* 100 entrate e 100 uscite di V1 a caso sulle barre al minuto in seduta: `verifica_minuti.csv` ne conferma 196, con 4 eccezioni. Tre sono PCLN, per un errore di simbolo nel mio controllo (il blocco delle aree ha fermato la correzione del file); ricontrollate a mano con BKNG, il livello è superato in tutte e tre. Resta TSLA 28/11/2023: al minuto il massimo è 0,19% sotto il livello. In totale 199 su 200 confermate. `risultati/verifica_minuti.csv` contiene ancora le quattro eccezioni.
* Il prezzo di esecuzione dello stop (il livello, o l'apertura) non è verificabile su barre di un giorno: nei giorni veloci il vero prezzo può essere peggiore.
* Il controllo delle aree ha fermato tre comandi (due scritture di `AMBIGUITA.md`, una modifica di `verifica.py`), tutti dentro `stock/`: il controllo ha letto male la destinazione. `AMBIGUITA.md` è stato scritto con lo stesso strumento e il percorso intero; la modifica di `verifica.py` non è stata rifatta.

## Non verificato
Regole salvate in git; stop su frazioni di azione sul demo; BRK.A comprabile a frazioni e il suo volume del 2024; dividendi dentro le barre «all» di Alpaca per i singoli titoli; tasse SEC e FINRA ai valori di oggi su tutti gli anni.

## Varianti non previste che proporrei (non eseguite)
Nessuna.

## Domande aperte
Nessuna. Secondo le regole il 2025-2026 non si apre.

## Letture delle regole
Tutte in `AMBIGUITA.md`, scritte prima dei rendimenti.
