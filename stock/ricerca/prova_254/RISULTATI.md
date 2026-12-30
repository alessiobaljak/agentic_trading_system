# Prova 254: comprare prima del fondo «momentum», risultati (30 dicembre 2026)

## Riepilogo
**Non passa.** La versione fissata V1 passa solo il punto 1 (di poco), fallisce i punti 2, 3 e 4. Quasi tutto il guadagno sopra lo SPY viene da un solo evento (novembre 2020).
**Esame intero: no** (t robusto sotto 3; 2 anni in perdita: 2018 e 2022). Il verdetto di credibilità spetta al revisore. Il 2025-2026 non è stato guardato.

Da sapere prima di leggere i numeri:
* Con i giorni efficaci mai sopra quelli veri (2.264) il t di V1 è 2,24 (l'esame ne conta 2.860 e scrive 2,52). Non cambia l'esito.
* **Alto**: alcune capitalizzazioni sono sbagliate e la correzione non è stata applicata (vedi Anomalie).
* **Alto**: il controllo con le azioni a caso è debole, perché in 10 eventi su 15 il gruppo da cui pescare è più piccolo del numero di entranti.
* **Corretto dopo il primo giro**: la tolleranza sulla discesa (AMBIGUITA 30).

## La prova come è scritta, e scala di tempo
Da `REGOLE.md`: «Entrata all'asta di apertura della decima seduta prima del giorno di ribilanciamento; uscita all'asta di chiusura di quel giorno»; «V1 (**fissata**): sopra, 40% nelle entranti a pesi uguali e 40% di SPY venduto allo scoperto (cioè 40% dello SPY passa sulle entranti). V2: 40% lungo entranti e 40% corto uscenti, sopra lo SPY»; «V3: come V1 con in più i cambi dell'indice S&P 500 Momentum». Scala: giorni, 4 gennaio 2016 - 31 dicembre 2024.

## Implementazione
In `stock/ricerca/prova_254/`: `liste.py` (pannello, capitalizzazione, liste), `classi.py` (azioni delle società con più classi), `controllo.py` (controllo dei dati), `nport.py` (elenco vero del fondo), `prova.py` (conto, lettura, registro). Dati in `stock/ricerca/dati/p254/`. Niente salvato in git. Il pannello di passaggio è cancellato: lo rifà `liste.py`.

## Versioni provate
Tre (V1, V2, V3), registrate in `varianti.csv`: sei righe, perché ci sono due giri (prima e dopo la correzione della tolleranza). In più, solo come informazione: V2 con prestito zero e V2 con debito compensato dal ricavato.

## Risultati (2016-2024, conto da 10.000 $, netti dei costi)
| Versione | Annuo | SPY | Discesa | Discesa SPY | Sharpe (oltre gli interessi) | SPY | Finale | SPY finale |
|---|---|---|---|---|---|---|---|---|
| V1 (fissata) | 14,66% | 14,41% | -33,72% | -33,72% | 0,747 | 0,734 | 34.170 $ | 33.525 $ |
| V2 | 14,23% | 14,41% | -33,72% | -33,72% | 0,729 | 0,734 | 33.048 $ | 33.525 $ |
| V3 | 13,66% | 14,41% | -35,85% | -33,72% | 0,695 | 0,734 | 31.586 $ | 33.525 $ |
| V2 prestito zero | 14,26% | 14,41% | -33,72% | | | | | |
| V2 debito compensato | 14,23% | 14,41% | -33,72% | | | | | |

Sharpe semplice (senza togliere gli interessi): V1 0,857, V2 0,840, V3 0,805. Operazioni (acquisti di entranti, più vendite allo scoperto in V2, per evento): sono contate in `varianti.csv`. V1 con prestito zero è identica a V1 (non ha corti).

### La lettura scritta prima, per V1
| Punto | Richiesta | Numero | Esito |
|---|---|---|---|
| 1 | rende più dello SPY con discesa non peggiore | 14,66% contro 14,41%, discesa uguale | passa |
| 2a | probabilità di battere lo SPY almeno 0,80 (Sharpe contro Sharpe) | 0,52 | no |
| 2b | probabilità con lo sconto sulla serie differenza | 0,45 | no |
| 3 | con le azioni a caso il punto 1 passa al massimo in 5 giri su 100 | 99 su 100 | no |
| 4 | esame intero | t 2,52 (2,24 sui giorni veri); 2 anni in perdita; probabilità 0,98 | no |

Azioni a caso: annuo mediano 14,47% (da 14,40% a 14,51%), sempre sotto V1 (14,66%). Battono quasi sempre lo SPY anche loro.

### Cosa la fa fallire (scritto prima)
* Guadagno che resta con le azioni a caso: **sì** secondo la regola scritta (99 su 100).
* Effetto di un solo evento: **sì**. Somma delle differenze sulle 15 finestre +1,89 punti; novembre 2020 da solo +1,88; le altre 14 insieme +0,01.
* Meno di 40 entranti giuste su 100: **no**. Sono 65 su 100.

### Elenco vero del fondo (N-PORT, 10 eventi da novembre 2019 a maggio 2024)
545 entranti previste su 840 sono nel fondo dopo il ribilanciamento (64,9%); 421 (50,1%) erano assenti prima e presenti dopo; il 66,7% degli ingressi veri era previsto; il 70,9% della lista prevista è nel fondo. Dettaglio in `nport.csv`. Novembre 2024 non è controllato: il suo elenco è del 2025.

### Evento per evento (conto meno SPY, punti percentuali; V1 e V2)
| Ribilanciamento | Entranti | SPY nella finestra | V1 | V2 |
|---|---|---|---|---|
| 2017-11 | 82 | +2,82 | -0,32 | -1,06 |
| 2018-05 | 75 | -0,06 | +0,15 | +0,17 |
| 2018-11 | 76 | +2,02 | +0,04 | -0,29 |
| 2019-05 | 90 | -3,43 | +1,18 | +1,63 |
| 2019-11 | 75 | +1,69 | +0,15 | -0,13 |
| 2020-05 | 91 | +8,07 | -1,21 | -3,40 |
| 2020-11 | 85 | +2,51 | +1,88 | +1,90 |
| 2021-05 | 96 | +2,38 | +0,69 | +0,17 |
| 2021-11 | 83 | -2,51 | -0,47 | +1,07 |
| 2022-05 | 86 | +2,79 | -0,21 | -0,50 |
| 2022-11 | 69 | +3,18 | +0,43 | -0,37 |
| 2023-05 | 101 | +1,17 | -0,74 | -0,41 |
| 2023-11 | 79 | +1,71 | -0,21 | -0,37 |
| 2024-05 | 75 | -0,45 | -0,27 | -0,12 |
| 2024-11 | 80 | +0,90 | +0,80 | -0,00 |

V1: 8 finestre positive su 15, media +0,13 punti, mediana +0,04, t fra eventi 0,62. Le finestre della V3 sono in `finestre.csv`.

### Anni
Anni in perdita oltre gli interessi, contati sia con la somma sia col composto: 2018 e 2022, per tutte e tre le versioni (nessuna differenza fra i due conti).

## Variante migliore e sensibilità
V1. V2 e V3 sono sotto lo SPY. Aggiungere i corti (V2) o gli eventi S&P (V3) peggiora.

## Dove sta ogni costo
In `prova.py`: commissione 0,0043 $ per azione per lato, tassa SEC e tassa FINRA sulle vendite (`costo`); scarto 0 nelle aste e 0,02% o 0,05% quando manca l'asta (`Mercato.prezzo`; successo 2 volte in V1); prestito 3% e debito 6,75% (inizio del giorno in `simula`, solo V2); dividendi nei prezzi corretti; margine controllato ogni giorno (0 violazioni); commissione Alpaca 0. Lo 0,10% fuori seduta non serve.

## Anomalie e possibili errori
* **Alto**: errori di unità nei bilanci (TWST, FRHC, RPAY, LSXMA), ADS di BeiGene non convertite, BRK.A accanto a BRK.B nella lista S&P. La correzione in `liste.py` è stata bloccata: «PreToolUse:Bash hook error: [aree] bloccato: «controllo.py» e' dell'area «crypto»» (percorso corto in un comando mio). Per l'incarico non è stata rifatta con un altro strumento. Peso sulle entranti previste: 5 su 1.243 (lista MSCI) e 5 su 954 (lista S&P). Il controllo delle capitalizzazioni sospette non è stato eseguito: possono essercene altri.
* **Alto**: punto 3 debole. Il gruppo «fra le prime 250 e già in lista» ha 55-86 nomi contro 69-101 entranti; in 10 eventi su 15 si prende tutto il gruppo, quindi i 100 giri sono quasi uguali fra loro. Contiene anche uscenti (vendute per forza dal fondo).
* **Alto (non verificato)**: le entranti sono comprate a frazioni di azione nelle aste. Gli ordini frazionati di Alpaca potrebbero non essere ammessi nelle aste.
* V2: 722 posizioni corte su 1.219 (59%) non si aprono con 10.000 $ e quote intere. 24 titoli senza barra il giorno dell'entrata.
* Società che non depositano alla SEC (per esempio First Republic) restano fuori. Fra le 700 più scambiate di novembre 2020, 9 non hanno un numero SEC.
* Il pannello dei prezzi viene da dati già in casa (`p176d_barre.parquet`), di cui non ho rifatto lo scarico. Controllo eseguito: SPY senza buchi; 2.231 giorni mancanti dentro la vita di serie grandi; 78 salti oltre il 60% (quelli letti sono fatti di mercato noti; non tutti verificati).

## Varianti non previste che proporrei (non eseguite)
* Rifare la stessa prova con le capitalizzazioni corrette.
* Controllo a caso con un gruppo almeno grande quanto le entranti (per esempio solo titoli presenti in entrambe le liste, con ripetizione, o le prime 300).

## Domande aperte
* La correzione delle capitalizzazioni va autorizzata e il calcolo rifatto?
* Il punto 3, quando il gruppo è più piccolo delle entranti, come va letto?

## Letture delle regole scelte
Tutte in `AMBIGUITA.md` (30 punti). Le regole risultano tracciate e senza modifiche con `git status`; la storia di git non è stata letta. Le regole non citano risultati di altre prove né del 2025-2026.
