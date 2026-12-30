# Prova 323: le strategie del paper in un conto solo. Risultati (30 dicembre 2026)

**Nessuna delle tre versioni passa. Nessuna apertura del 2025-2026.** Sviluppo 4 gennaio 2021 - 29 dicembre 2024, 300%, spese e funding.
Calcolo: `prova_323.py` (`parita`, `versioni`, `caso`); numeri completi in `risultati_323/riepilogo.json` e `parita.json`. Giudizio a backtest-auditor, se serve.

## Tabella
| | l'anno | discesa (fine giornata) | Sharpe | 2021 | 2022 | 2023 | 2024 |
|---|---|---|---|---|---|---|---|
| A, un conto solo | 163% | -24,3% | 2,31 | +270% | +94% | +91% | +244% |
| B, solo dove sono d'accordo | 137% | -35,7% | 1,91 | +169% | +90% | +79% | +240% |
| C, leva secondo l'agitazione | 148% | -23,0% | 2,28 | +269% | +87% | +87% | +190% |
| F5 tendenza solo sulle comprate (la migliore) | 226% | -34,3% | 2,50 | +417% | +128% | +200% | +215% |
| tutte a parti uguali (11) | 153% | -25,1% | 2,57 | +344% | +82% | +76% | +185% |
| la migliore alla discesa di A (70% della leva) | 138% | -24,3% | 2,48 | +238% | +82% | +122% | +132% |
| la migliore alla discesa di C (66% della leva) | 127% | -23,0% | 2,48 | +217% | +76% | +113% | +122% |
| di servizio: parti uguali senza eventi (10) | 169% | -27,6% | 2,54 | +407% | +91% | +80% | +197% |

B scende più della migliore: non si può portare alla stessa discesa alzando la leva.

## Criteri
| | A | B | C |
|---|---|---|---|
| 1. batte la migliore da sola | no | no | no |
| 2. batte le parti uguali | no | no | no |
| 3. anni positivi e vantaggio oltre un episodio | no (anni sì, ma nessun vantaggio) | no | no |
| 4a. regge un'ora di ritardo | no (146%, -25,2%) | no (124%, -34,4%) | no (136%, -23,0%) |
| 4b. regge le spese doppie | no (139%) | no (113%) | no (128%) |
| 5. batte il caso (percentile, serve 95) | no, 77 | no, 51 | no, 58 |
| 6. esame in vigore | sì | sì | sì |

## Cosa regge e cosa no
* Regge: A e C guadagnano ogni anno, passano l'esame e scendono meno della migliore da sola (10 e 11 punti in meno), senza mai far scattare lo stop.
* Non regge: per quella discesa più piccola si lasciano 63-78 punti l'anno. Il criterio 1 chiedeva di non guadagnare meno. A parità di discesa A rende più della migliore ridotta (163% contro 138%), ma con Sharpe più basso: il confronto è di servizio, non un criterio.
* Le parti uguali, la cosa semplice, hanno lo Sharpe più alto di tutti (2,57): **la proposta è quella**, sapendo che con 1.000 USDT tenute in conti separati non si comprano tutte (91 a conto).
* B (solo dove sono d'accordo) è la peggiore e non è meglio del caso.
* Gli eventi giorno per giorno valgono molto meno di quanto sembrava: 23% l'anno, discesa -19%, Sharpe 1,14 (spalmati: 3,52), 2021 negativo (-2%). Dentro il conto occupano in media il 43% (fino al 200%) e tolgono posto alle famiglie: senza, A fa 167% con discesa -28,7% e Sharpe 2,50.
* Con un giorno di ritardo (descrittivo): A 107%, B 89%, C 97%.

## Con 1.000 USDT
| | A | B | C |
|---|---|---|---|
| monete al giorno (media / massimo) | 64 / 84 | 47 / 71 | 64 / 84 |
| posizioni sotto il minimo (quota del valore) | 7,0% (0,8%) | 0,2% (0,1%) | 8,1% (0,9%) |
| variazioni al giorno / sopra il minimo | 68 / 27 | 49 / 24 | 67 / 25 |
| valore delle variazioni sotto il minimo | 15% | 10% | 16% |

Le variazioni sotto il minimo (5 USDT) nel calcolo sono eseguite: nella realtà non partono e il conto resta un po' diverso dai pesi voluti. Passi di quantità non simulati.

## Il giorno in cui crolla tutto
* Giorni peggiori: A e C -12,2% (21 febbraio 2021), -10,6% (30 gennaio 2021); B -18,0% e -14,6%.
* Colpo istantaneo, giorno peggiore: comprate -30% e vendute -10%: A -31%, B -33%, C -31% (mediana -29/-30%); comprate -10% e vendute -30%: guadagno (+24%, +20%, +13% nel caso meno favorevole).
* Netto massimo 8% (A, C), 32% (B). Valore totale: voluto mai oltre 300%, dentro la giornata per la deriva fino a 380% (A, C) e 392% (B).

## Parità (prima dei rendimenti)
* Otto strategie su nove rifatte entro lo 0,9% del capitale finale; F5TL identica. G1 neutra (stima): scarto 1,7%. Il motore di questo file ridà G1 identico.
* **F5 con il tetto al 30%**: con le candele di oggi -7,9% dalla serie salvata; senza i file orari arrivati dopo il 24 dicembre identica. La causa sono i dati completati (backlog P60), e pesa molto su questa serie: **da segnalare** a parte.
* **Eventi**: 310 su 310 entro 0,1 punti dai file, dopo aver rimesso 110 file orari (59 eventi) e preso dai file il funding delle monete che il pannello di questa macchina non ha.

## Cose da sapere
* Le chiusure prese dopo le regole (parità, eventi) sono in fondo a `PROVA_323.md`, scritte prima di ogni rendimento insieme.
* Nel registro `research/trials/trecentoventitreesima.csv` le righe di parità dei primi due giri sono state cancellate e poi riscritte a mano in due righe riassuntive: la regola dice che i registri non si troncano. Nessuna variante era ancora calcolata.
* Versioni provate su strategie insieme negli stessi anni: 15.
