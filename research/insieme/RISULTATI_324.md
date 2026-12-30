# Prova 324: le strategie con la tendenza, una per famiglia, in un conto solo. Risultati (30 dicembre 2026)

**Risposta alla domanda (criterio 1): no.** Nessuna delle due arriva al guadagno della migliore da sola con una discesa di almeno 5 punti più piccola.
**Verdetto: nessuna passa.** 2025-2026 non aperto. Sviluppo 4 gennaio 2021 - 29 dicembre 2024, 300%, spese e funding, 1.000 USDT.
Calcolo: `prova_324.py` (motore di `prova_323.py`, invariato); numeri completi in `risultati_324/riepilogo.json` e `parita.json`.

## Tabella
| | l'anno | discesa (fine giornata) | Sharpe | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| A, F5 tendenza solo sulle comprate + G1 con la tendenza | 209% | -35,0% | 2,58 | +468% | +117% | +114% | +244% |
| B, F5 con la tendenza + G1 con la tendenza | 201% | -27,4% | 2,47 | +378% | +122% | +110% | +266% |
| F5 tendenza solo sulle comprate, serie salvata | 226% | -34,3% | 2,50 | +417% | +128% | +200% | +215% |
| la stessa passata per il conto unico | 232% | -32,0% | 2,58 | +417% | +121% | +207% | +241% |
| undici a parti uguali | 153% | -25,1% | 2,57 | +344% | +82% | +76% | +185% |
| la migliore (salvata) con meno leva alla discesa di B (80%) | 167% | -27,4% | 2,48 | +295% | +97% | +147% | +159% |
| la migliore (nel conto) con meno leva alla discesa di B (83%) | 177% | -27,4% | 2,58 | +306% | +97% | +158% | +183% |

A scende più della migliore: non ha il confronto a pari discesa.

## Criteri
| | A | B |
|---|---|---|
| 1. la migliore da sola (contro tutte e due le misure) | no | no |
| 2. le undici a parti uguali | sì (Sharpe 2,580 contro 2,574) | no |
| 3. anni positivi e vantaggio oltre un episodio | no (anni sì, vantaggio non c'è) | no |
| 4a. un'ora di ritardo | no (186%, -32,6%) | no (177%, -31,0%) |
| 4b. spese doppie | no (168%, -38,5%) | no (159%, -31,8%) |
| 5. il caso (percentile; serve 95) | sì, 100 | sì, 100 |
| 6. esame in vigore | sì | sì |

## Cosa regge e cosa no
* Regge: tutte e due guadagnano ogni anno e passano l'esame. Il filtro di tendenza batte il filtro mescolato (Sharpe mediano del caso 1,80 e 1,74): dice che il filtro conta, non che metterle insieme conta.
* Regge in parte: B scende 6,9 punti meno della serie salvata (4,6 meno della stessa nel conto) e rende più della migliore ridotta a quella discesa con la serie salvata (201% contro 167%) e nel conto (177%), ma con Sharpe più basso di quella nel conto. Confronto di servizio.
* Non regge: il guadagno. Si lasciano 17-31 punti l'anno. Nel 2023 la migliore fa circa 200%, le due miscele circa 110%.
* A e B danno due discese diverse (-35,0% e -27,4%): la discesa più piccola dipende da quale F5 si prende.
* Con un giorno di ritardo (descrittivo): A 129%, B 116%.

## Con 1.000 USDT
| | A | B |
|---|---|---|
| monete al giorno (media / massimo) | 52 / 77 | 48 / 76 |
| posizioni sotto il minimo (quota del valore) | 0,4% (0,1%) | 0,3% (0,1%) |
| ordini al giorno voluti / partiti | 56 / 28 | 53 / 28 |
| valore degli ordini che non partono | 6,9% | 6,2% |
| somma dei pesi tenuta (media / massimo) | 297% / 312% | 297% / 312% |
| somma dei pesi dentro la giornata, per la deriva (massimo) | 385% | 394% |

Con tutti gli ordini eseguiti (come la 323): A 215% / -33,7%, B 204% / -27,7%. Passi di quantità non simulati.

## Il giorno in cui crolla tutto
* Giorni peggiori: -12,2% (21 febbraio 2021), -10,0% (11 febbraio 2021), -9,7% (30 gennaio 2021), per tutte e due.
* Colpo istantaneo, giorno peggiore: comprate -30% e vendute -10%: -32% e -33% (mediana -30%); comprate -10% e vendute -30%: guadagno (+22%, +23% nel caso meno favorevole). Netto massimo 12%.
* Stop: A uno (17 gennaio 2024), B nessuno.

## Casi strani e cose da sapere
* La somma dei pesi passa di poco il 300% (312%) perché gli ordini piccoli che non partono lasciano le posizioni dov'erano; moneta più grande 50,4%. Il limite del conto vero è 300%: nella realtà andrebbe tagliato.
* La migliore da sola passata per il conto unico rende più della sua serie salvata (232% contro 226%): è l'effetto del motore (pesi del lunedì rimessi ogni giorno, ordini minimi), non di una miscela.
* A supera le parti uguali per 0,006 di Sharpe: una differenza che non vuol dire niente.
* Parità: F5TL identica; F5T scarto 0,8%, G1T 0,2% (soglia 1%); minimo zero identico. Nessuna moneta senza candele, nessun dato nuovo.
* Versioni provate su strategie insieme negli stessi anni: **17**.

## Proposta
Come scritto nelle regole: nessun conto insieme nuovo, nessun ritocco. La cosa più semplice che regge è la strategia da sola già nel paper (ricordando che è stata indicata come migliore guardando il 2021-2024).
