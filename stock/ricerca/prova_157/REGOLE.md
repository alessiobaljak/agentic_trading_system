# Prova 157: le azioni che entrano negli indici S&P 400 e 600, comprate fino al giorno dell'ingresso, sopra uno SPY intero, regole scritte prima, 23 dicembre 2026

## Perché
I fondi che seguono l'indice devono comprare il titolo alla chiusura del giorno prima dell'ingresso, a qualunque prezzo; negli indici piccoli la loro quota sul titolo è più alta. Perde il fondo indicizzato. Contro:
Greenwood e Sammon (*Journal of Finance* 2025) trovano che l'effetto nell'S&P 500 è sparito, e la 67 da noi lo conferma; buona parte del salto avviene la notte dell'annuncio, che noi non prendiamo.
**Cercato**: 67 (cambi dell'S&P 500), 78 (solo le uscite di 400 e 600, vendute), 20 (entrate nel nostro universo, altra cosa). **Le entrate di 400 e 600 comprate non sono mai state provate**; dato e codice della 78 ci sono.
Famiglia «cambi di indice» (con 67 e 78). Nessun rendimento né segnale guardato. Stima nostra: 2 punti l'anno se regge, probabilità 0,10; guadagno atteso circa 0,2.

## Dati (contati il 23 dicembre 2026 su `prova_078/risultati/eventi.csv`, solo righe)
Righe con titolo entrato e data d'annuncio: 400, 2017-2024: 22, 32, 50, 44, 50, 41, 56, 41; 600, 2019-2024: 4, 51, 57, 60, 94, 75. Il 2016 non ha date d'annuncio a sufficienza; il 600 parte da fine 2019 (dichiarato).
Si riusano `prova_078/scarica.py`, `tabella.py`, `eventi.py` (date d'annuncio, classi, controlli sui simboli riusati, trappole 17-22, 51-53); prezzi Alpaca, controllo dei prezzi ripidi (trappola 49); IJH, IJR, SPY, contanti.

## Eventi
Come la 78 ma sul titolo **entrato**: entrata pura (non stava in 500, 400 o 600) o migrazione (compare fra i tolti di un altro indice S&P con `E` uguale ±1). Escluse le righe nate da scorpori o fusioni (motivo con `spin`)
quando il titolo entrato non aveva 20 sedute di prezzi prima di `A`. Chiusura non aggiustata ≥ 5 $, volume medio a 20 giorni ≥ 100.000. `E − A` fra 1 e 15 sedute. Gli scartati si elencano con il motivo.
Ordine all'apertura della prima seduta dopo `A`; vendita alla chiusura della seduta prima di `E`. Se `E` è la seduta dopo `A`, si compra all'apertura e si vende alla chiusura dello stesso giorno (contato a parte).

## Regola di base e varianti (6)
SPY sempre al 100%; per ogni evento 10% del conto sul titolo e 10% venduto allo scoperto sull'ETF dell'indice di arrivo (IJH o IJR), al massimo 5 eventi insieme (oltre si saltano i più recenti).
| V | Cosa cambia |
|---|---|
| V1 (**fissata ora**) | entrate pure di 400 e 600, coperte |
| V2 | come V1 senza copertura, al massimo 10 posizioni a debito |
| V3 | solo migrazioni verso il basso (500→400, 400→600), coperte |
| V4 | tutte le entrate (pure e migrazioni), coperte |
| V5 | come V1 con acquisto alla chiusura della prima seduta dopo `A` |
| V6 | controllo: gli stessi titoli e le stesse durate, 20 sedute dopo `E` |

## Costi
0,05% per lato più scarto 0,02% sui titoli (accanto scarto 0,10%), 0,01% sugli ETF; tassa SEC; debito 6,75% su 360 sul saldo di regolamento (T+1); l'incasso dello scoperto non riduce il debito; scoperto a quote intere.

## Periodo, esame, lettura, consegne
* Sviluppo 2017-2024, niente dal 2025. Esame `ricerca/prova_001/esame.py` con `contanti=`; accanto il criterio del proprietario sugli stessi giorni (discesa con tolleranza 1e-9); per anno, per indice, per classe;
  rendimento netto medio a evento e numero di eventi.
* **Caso**: 1.000 rimescolamenti (stessi titoli, date di ingresso spostate di un numero a caso fra 20 e 250 sedute prima o dopo, stesse durate) e quante volte la lettura intera passa lo stesso.
* **Lettura fissata ora**: interessante solo se V1 passa il criterio, la parte aggiunta è positiva nel 2017-2020 e nel 2021-2024 separatamente, sta sopra il 95° percentile dei rimescolamenti e V6 non guadagna.
* Consegne: `prova.py`, `varianti.csv`, `risultati/`, `RISULTATI.md`, `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo).
