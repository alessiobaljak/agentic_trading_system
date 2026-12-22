# Prova 137: l'oro tenuto solo di notte, risultati (22 dicembre 2026, 2016-2024)

**Esito: nessuna variante passa, né l'esame né il criterio del proprietario. La V4 (fissata) non passa: il periodo chiuso NON è stato aperto.** (Non è un giudizio di credibilità.)

## Cosa può sbagliare
* Il prezzo di entrata e di uscita è la chiusura e l'apertura di Yahoo: un ordine vero non le ottiene per certo. Il costo di 0,02% per lato è un'ipotesi, mai misurata su GLD; le aste (costo quasi zero) sul demo oggi scadono.
* La misura della prova 122 (0,05% in entrata, 0,20% in uscita) è su azioni singole nei minuti vicini e conta anche il movimento del prezzo: per GLD è probabilmente troppo alta. È solo informazione.
* La notte lorda dipende dalla fonte: GLD 10,8% (Yahoo) e 11,2% (Alpaca), IAU 12,5% l'anno. Con due ordini ogni notte (circa 10,6 punti l'anno di costi) la differenza conta.
* Il debito al 6,75% è fisso per tutto il periodo, anche quando i tassi erano a zero: pesa sulla V4 per 6,9 punti l'anno (giorni di calendario). Contato su 252 notti sarebbe circa 4,7: la V4 resterebbe comunque sotto lo SPY.
* 2005-2015: i contanti del 2005 vengono dal tasso dei fondi federali (FRED non raggiungibile; il DTB3 in casa parte dal 2006). Solo informazione.
* Lo studio di partenza (2018) usa anni che in parte coincidono con questi.

## La prova come è scritta
`REGOLE.md` (committato, non toccato): «GLD dalla chiusura all'apertura»; 6 varianti e il controllo della sola gamba di giorno; «Costo base 0,02% per lato; accanto 0 ... e 0,005%»; «Giudizio 2016-2024; 2005-2015 solo informazione. Versione fissata ora per il periodo chiuso: V4». Scala di tempo: giorni di borsa (una notte e un giorno), conto su 252 giorni.

## Implementazione
`scarica.py`, `prova.py`, `verifiche_prova137.py` in questa cartella (non committati). Letture scelte: `AMBIGUITA.md` (scritto prima del calcolo). GLD e SPY da Yahoo (cartella comune, sola lettura), IAU scaricata in `dati/`, contanti di `ricerca/contanti.py`.

## Varianti provate
6 varianti e 1 controllo, più le righe accanto (costi 0 e 0,005%, 2005-2015, IAU, misura della 122, interesse pieno). Registro: `varianti.csv`, 66 righe: due giri di 33; nel primo le 7 righe 2005-2015 sono fallite (mancava il tasso dei contanti del 2005) e restano scritte come «errore»; le altre 26 sono identiche nei due giri.

## Risultati 2016-2024, costo 0,02% per lato
SPY negli stessi giorni: **14,4% l'anno, discesa -33,7%**. Contanti: 2,0% l'anno. «Sharpe» = oltre i contanti. «Batte SPY» = probabilità.

| V | Regola | Annuo | Discesa | Sharpe | t | Batte SPY | Beta | Anni negativi oltre i contanti | Costi/anno (punti) | Criterio | Esame |
|---|---|---|---|---|---|---|---|---|---|---|---|
| V1 | GLD di notte 100% | -0,1% | -30,2% | -0,15 | -0,52 | 0,00 | 0,02 | 2017, 18, 19, 21, 22, 23 | 10,6 | no | no |
| V2 | come V1 al 200% | -7,9% | -71,7% | -0,38 | -1,35 | 0,00 | 0,05 | 2017, 18, 19, 21, 22, 23 | 21,2 (+6,9 debito) | no | no |
| V3 | lungo notte, corto giorno | -12,1% | -73,0% | -1,00 | -3,32 | 0,00 | 0,00 | tutti tranne 2016 e 2020 | 21,2 (+2,1 prestito) | no | no |
| **V4** | SPY + GLD di notte | **+6,6%** | **-42,4%** | 0,31 | 1,11 | 0,07 | 1,02 | 2018, 2022 | 10,6 (+6,9 debito) | **no** | **no** |
| V5 | come V4 solo con SPY sotto la media | +13,2% | -40,3% | 0,64 | 2,17 | 0,37 | 1,04 | 2018, 2022 | 1,9 (+1,2) | no | no |
| V6 | SPY + 50% GLD sempre | +16,1% | -35,4% | 0,76 | 2,47 (con 65 ritardi 2,98) | 0,54 | 1,02 | 2018, 2022 | circa 0 (+3,4) | no (discesa) | no |
| controllo | sola gamba di giorno | -9,0% | -60,7% | -1,19 | -3,48 | 0,00 | 0,02 | tutti | 10,6 | no | no |

Rendimento sul conto per anno (%), dal 2016 al 2024:
* V1: 6,7 / -7,6 / -6,0 / 1,6 / 18,4 / -8,4 / -15,2 / -0,5 / 14,5
* V4: 12,2 / 5,2 / -16,3 / 24,8 / 29,3 / 10,0 / -35,4 / 17,3 / 33,2
* V5: 17,2 / 21,7 / -1,5 / 28,7 / 17,9 / 28,7 / -31,6 / 30,0 / 24,9
* V6: 13,4 / 25,0 / -8,4 / 37,8 / 27,3 / 21,9 / -21,4 / 29,2 / 36,0

Giorni con SPY sotto -2% (82, media SPY -3,12%), media della variante: V1 +0,01%, V3 +0,03%, V4 -3,13%, V5 -3,19%, V6 -3,12%. In quei giorni l'oro di notte in media non ha né guadagnato né perso: non ha compensato la borsa. Nessuna chiamata di margine.

## Il lordo di GLD (informazione)
| | Annuo | Media al giorno | Discesa |
|---|---|---|---|
| Notte | +11,0% | 0,044% | -15,3% |
| Giorno | -0,8% | -0,001% | -25,2% |
| Tenuto sempre | +10,2% | 0,042% | -22,0% |

Il fatto dello studio si vede (il guadagno dell'oro è tutto di notte), ma comprare e vendere costa circa 0,042%, quanto la media di una notte (0,044%).

## Costi accanto e costo di pareggio (per lato)
| V | Annuo / discesa a costo 0 | a 0,005% | Pareggio con zero | con i contanti | con lo SPY |
|---|---|---|---|---|---|
| V1 | 10,5% / -15,5% (t 2,88; 2022 negativo) | 7,7% / -18,2% | 0,0197% | 0,0158% | mai |
| V2 | 12,7% / -36,4% | 7,1% / -41,8% | 0,0118% | 0,0099% | mai |
| V3 | 7,5% / -26,2% | 2,2% / -34,0% | 0,0072% | 0,0053% | mai |
| V4 | 17,9% / -37,5% | 15,0% / -38,8% | 0,0326% | 0,0287% | 0,0059% |
| V5 | 15,2% / -36,5% | 14,7% / -37,4% | 0,160% | 0,138% | 0,0079% |
| V6 | 16,2% / -35,4% | 16,2% / -35,4% | sempre sopra | sempre sopra | nessun limite pratico |

Il pareggio riguarda il solo rendimento, non la discesa. **Anche a costo zero nessuna variante passa il criterio nel 2016-2024**: V4, V5 e V6 battono lo SPY nel rendimento ma hanno una discesa peggiore; V1, V2 e V3 rendono meno dello SPY. Nessuna passa l'esame neanche a costo 0.

## Altre informazioni accanto (fuori da esame e criterio)
* Misura della prova 122 (0,05% / 0,20%): V1 -41,2% l'anno, V4 -37,3%.
* V1 con interesse pieno ogni giorno: +1,8% l'anno (invece di -0,1%).
* IAU al posto di GLD: V1 +1,2% (discesa -28,1%), V4 +8,0% (-41,7%): stesso esito.
* 2005-2015 (SPY 7,0%, discesa -55,2%): V1 -3,3%, V2 -14,2%, V3 -16,7%, V4 -3,5% (-54,4%), V5 6,2% (-55,8%), V6 7,8% (-53,5%; qui passerebbe il criterio, non l'esame), sola gamba di giorno -8,6%.
* Debito compensato dal ricavato dei corti: per la V3 non cambia nulla (i lunghi non superano mai il 100%).

## Correlazione con le promosse (rendimenti giornalieri)
| V | 13 | 20 | 50 | 56 | 88 | 96 | 116 |
|---|---|---|---|---|---|---|---|
| V1, V2 | -0,02 | -0,02 | 0,01 | -0,01 | 0,10 | -0,02 | 0,03 |
| V3 | -0,03 | -0,03 | -0,02 | -0,06 | 0,04 | -0,06 | -0,01 |
| V4 | -0,02 | 0,40 | 0,55 | 0,68 | 0,06 | 0,53 | 0,80 |
| V5 | -0,04 | 0,45 | 0,59 | 0,76 | 0,03 | 0,60 | 0,88 |
| V6 | -0,01 | 0,44 | 0,59 | 0,75 | 0,05 | 0,59 | 0,86 |

Le correlazioni alte di V4-V6 vengono dallo SPY tenuto; tolto lo SPY stanno fra -0,20 e 0,00 (`risultati/correlazioni_promosse.csv`).

## Variante migliore e vicine
Migliore per rendimento e Sharpe: **V6** (16,1%, Sharpe 0,76), che non usa gli orari e quasi non paga costi di scambio. La V4, la versione con gli orari, rende 9,5 punti in meno; a costo zero renderebbe di più (17,9%), quindi la differenza è fatta dai costi dei due ordini al giorno. V5 sta in mezzo perché entra poco (396 notti).

## Anomalie
* GLD, Yahoo contro Alpaca 2016-2024: 5 aperture oltre 0,2% (la più grande -1,12% il 12/8/2016), 2 chiusure (-1,76% il 12/3/2020, +2,97% il 16/3/2020). Non spostano l'esito.
* 39 aperture uguali alla chiusura prima (10 dal 2016); IAU ne ha 200.
* Nessun errore di motore trovato.

## Periodo chiuso
Non aperto: la V4 non passa il criterio. Nessun dato dal 2025 usato.

## Varianti non previste (non eseguite)
Nessuna proposta: anche senza costi il criterio non passa.
