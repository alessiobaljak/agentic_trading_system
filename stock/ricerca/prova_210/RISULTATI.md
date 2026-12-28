# Prova 210: gli scambi di azioni con lo sconto, comprati negli ultimi giorni, al posto dello SPY

Calcolata il 28 dicembre 2026, solo su giorni fino al 31 dicembre 2024. Il periodo chiuso non è stato aperto.

## Riepilogo
**La versione fissata (V0) non passa**: sono soddisfatte 4 condizioni su 7 (la 1, la 3, la 5 e la 6), non le condizioni 2, 4 e 7. Rende più dello SPY in tutti e due i periodi (8,98% contro 7,29% l'anno nel 2006-2015; 23,57% contro 14,41% nel 2016-2024), ma nel 2016-2024 la discesa peggiore è del 40,7% contro 33,7% e uno dei due numeri di probabilità è 0,71 invece di almeno 0,80.

La discesa in più viene dall'offerta McKesson (marzo 2020): senza di lei è del 33,7%, come lo SPY. La frase delle regole sul «solo la discesa e solo McKesson» **non si applica**, perché falliscono anche le condizioni 4 e 7.

## La prova come è scritta, e scala di tempo
Da `REGOLE.md`: «**Entrata** (V0): alla chiusura dell'ottava seduta prima della scadenza prevista quel giorno»; «**Si entra solo se conviene ai prezzi di quella chiusura** [...] deve superare il prezzo della madre di almeno il 3%»; «azioni intere della madre, al massimo 99 e al massimo la quota della versione; i soldi vengono dallo SPY»; «**Uscita**: rapporto finale × azioni; le azioni ricevute si vendono alla chiusura della quinta seduta dopo la scadenza»; «Resto del tempo: SPY al 100%».
Scala: un giorno, prezzi di chiusura. Conto da 10.000 $ all'inizio di ogni periodo.

## Implementazione
File in `stock/ricerca/prova_210/` (codice non salvato in git): `scarica.py` e `cerca.py` (documenti SEC), `eventi.py` ed `eventi.csv` (valori e frasi copiate), `prezzi.py`, `motore.py`, `prova.py`, `test_prova210.py` (5 controlli superati, fra cui McDonald's rifatto a parte), `AMBIGUITA.md`. Dati in `stock/ricerca/dati/p210/` (41 MB, fuori da git).

### Controlli fatti prima dei rendimenti
1. Offerte 2006-2015: scadenza, rapporto finale, tetto, precedenza e sconto con due frasi da due documenti diversi: superato.
2. Prezzi rimessi al valore di allora: 12 prezzi citati nei documenti coincidono al centesimo: superato.
3. Offerte utili nel 2006-2015: 6, il minimo richiesto era 6: superato al limite.

### Offerte escluse (nessuna stima)
Mancano i prezzi gratis di una delle due: Viacom/Blockbuster 2004, Weyerhaeuser/Domtar 2007, Loews/Lorillard 2008, Kraft/Ralcorp 2008, Bristol-Myers/Mead Johnson 2009, PPG/Axiall 2013, CBS/Outfront 2014, Dow/Olin 2015, IMS Health/Cognizant 2003, Sara Lee/Coach 2001, **MetLife/RGA 2008** (Yahoo ha RGA solo dal 12 settembre 2008), **Weyerhaeuser/Tri Pointe 2014** (Tri Pointe non c'è più).

## Varianti provate
Versioni: **4** (V0-V3), nessun'altra. Registro `stock/ricerca/prova_210/varianti.csv`: 4 righe delle versioni, più 9 righe di solo conto accanto e la riga del controllo a caso.

## Risultati

### Versioni contro SPY
| Versione | Offerte | 2006-2015 rendimento annuo / discesa | 2016-2024 rendimento annuo / discesa | Costo medio per offerta | Probabilità (Sharpe / differenza) |
|---|---|---|---|---|---|
| SPY | | 7,29% / -55,2% | 14,41% / -33,7% | | |
| **V0** (8 sedute, 100%) | 17 | 8,98% / -52,2% | 23,57% / -40,7% | 113 $ (1,65% dell'impegnato) | 0,708 / 0,997 |
| V1 (8 sedute, 50%) | 17 | 8,67% / -53,4% | 20,64% / -39,6% | 110 $ (1,85%) | 0,651 / 0,996 |
| V2 (dopo il primo modulo) | 19 | 9,59% / -51,7% | 25,17% / -39,5% | 112 $ (1,65%) | 0,787 / 1,000 |
| V3 (4 sedute, 100%) | 17 | 9,31% / -51,1% | 23,62% / -39,4% | 113 $ (1,64%) | 0,726 / 0,999 |

Guadagno medio per offerta oltre lo SPY: V0 9,45% (t 3,19, 14 su 17 sopra), V1 9,24% (3,15, 14 su 17), V2 11,68% (4,23, 17 su 19), V3 9,53% (3,51, 15 su 17). Nessuna versione rispetta la discesa del 2016-2024 né la probabilità; le altre non sostituiscono la V0.

### Le 7 condizioni (V0)
| n. | Condizione | Numeri | Esito |
|---|---|---|---|
| 1 | Rende più dello SPY nei due periodi | 8,98 > 7,29; 23,57 > 14,41 | sì |
| 2 | Discesa non peggiore | -52,2 contro -55,2; **-40,7 contro -33,7** | **no** |
| 3 | t almeno 2,5 e due terzi sopra lo SPY | t 3,19; 14 su 17 | sì |
| 4 | Due probabilità almeno 0,80 (N = 10) | **Sharpe 0,708** (senza sconto 0,794); differenza 0,997 | **no** |
| 5 | Senza le 2 migliori di ogni periodo | 8,16 > 7,29; 17,96 > 14,41 (tolte McDonald's, General Electric, Ecolab, Lockheed) | sì |
| 6 | Sopra il 95° centile di 200 date a caso | 8,98 contro 7,98; 23,57 contro 16,48 (sopra tutti i 200 giri) | sì |
| 7 | Consegna alla 3ª o 10ª seduta: condizioni 1 e 2 | 3ª: 8,71 / -52,8 e 25,51 / -37,6; 10ª: 9,16 / -49,9 e 22,97 / -44,1 | **no** (discesa 2016-2024) |

### Offerte di V0
Guadagno = resa netta sull'impegnato, dopo tutte le spese. L'ultima colonna è quel guadagno meno lo SPY degli stessi giorni.

| Offerta | Entrata | Uscita | Azioni | Quota del conto | Guadagno | Oltre lo SPY |
|---|---|---|---|---|---|---|
| McDonald's → Chipotle | 25/09/2006 | 12/10/2006 | 99 | 37% | 21,5% | +18,7% |
| Halliburton → KBR | 19/03/2007 | 10/04/2007 | 99 | 27% | 1,3% | -1,8% |
| Procter & Gamble → Smucker | 24/10/2008 | 12/11/2008 | 99 | 77% | 7,3% | +8,7% |
| Pfizer → Zoetis | 07/06/2013 | 28/06/2013 | 99 | 17% | 4,5% | +6,6% |
| General Electric → Synchrony | 04/11/2015 | 23/11/2015 | 99 | 13% | 8,7% | +9,3% |
| Baxter → Baxalta | 06/05/2016 | 25/05/2016 | 99 | 44% | 15,2% | +13,5% |
| Lockheed → Leidos | 04/08/2016 | 23/08/2016 | 44 | 100% | 26,7% | +25,5% |
| Procter & Gamble → Coty | 19/09/2016 | 06/10/2016 | 99 | 62% | 8,1% | +7,0% |
| CBS → Entercom | 06/11/2017 | 24/11/2017 | 99 | 31% | 17,8% | +17,2% |
| Fortive → Altra | 14/09/2018 | 03/10/2018 | 99 | 40% | 6,8% | +6,0% |
| Eli Lilly → Elanco | 26/02/2019 | 15/03/2019 | 99 | 57% | 10,0% | +8,8% |
| Danaher → Envista | 03/12/2019 | 20/12/2019 | 99 | 57% | 6,8% | +2,7% |
| McKesson → Change Healthcare | 26/02/2020 | 16/03/2020 | 99 | 60% | -36,4% | -13,4% |
| Ecolab → ChampionX | 21/05/2020 | 10/06/2020 | 99 | 89% | 43,7% | +35,6% |
| 3M → Neogen | 19/08/2022 | 08/09/2022 | 99 | 34% | -16,8% | -11,7% |
| Johnson & Johnson → Kenvue | 08/08/2023 | 25/08/2023 | 99 | 39% | 5,8% | +7,8% |
| Cummins → Atmus | 01/03/2024 | 20/03/2024 | 99 | 51% | 22,1% | +20,3% |

Non prese perché sotto la soglia del 3% alla chiusura dell'entrata: Danaher → NetScout (26/06/2015, 2,7%) e DuPont → IFF (19/01/2021, 2,3%).

### Conti accanto (senza peso)
| Conto | 2006-2015 annuo / discesa | 2016-2024 annuo / discesa |
|---|---|---|
| Senza i 100 $ | 9,41% / -51,6% | 24,12% / -40,1% |
| Conto da 30.000 $ | 7,88% / -54,1% | 19,22% / -36,5% |
| Senza McDonald's (classe B) | 8,30% / -52,0% | 23,57% / -40,7% |
| Senza McKesson | 8,98% / -52,2% | 24,67% / -33,7% |
| Senza le 2 migliori in tutto | 8,98% / -52,2% | 17,96% / -42,1% |
| CBS con 5,7466 (come nella 143) | 8,98% / -52,2% | 23,61% / -40,6% |

* Tetto toccato (7 offerte): guadagno medio 7,8%, oltre lo SPY 8,9%. Non toccato (10): 9,8% e 9,9%.
* Sconto: premio scritto medio 8,6%; alla chiusura dell'entrata 7,6%; rimasto alla scadenza (rapporto finale × prezzo ricevuto / prezzo di entrata) 8,2% in media, ma da -15,6% (McKesson) a +27,3% (Ecolab).
* Esame intero: non passa (anni non positivi oltre i contanti 2008, 2018, 2022; t robusto dei due periodi insieme 3,35). 2006-2015: t 1,80, probabilità con lo sconto 0,91; 2016-2024: t 2,85, probabilità 0,998 (contro lo zero, non contro lo SPY).
* Anni: V0 sotto lo SPY nel 2007 (4,6 contro 5,1) e nel 2022 (-21,6 contro -18,2).

## Versione migliore e sensibilità
Per probabilità e guadagno per offerta la migliore è la V2 (0,787, ancora sotto 0,80). Le quattro versioni sono vicine: il risultato non dipende dal giorno di entrata né dalla quota. Tutte hanno lo stesso difetto, la discesa del marzo 2020.

## Anomalie e possibili errori di motore o dati
1. **Alto** (file di una prova già pubblicata): `prova_143/scambi.csv` ha per CBS 2017 il rapporto finale 5,7466, che è il tetto; i documenti dicono 5,6796. L'effetto qui è piccolo (23,61% invece di 23,57%). La 210 usa 5,6796.
2. Medio: nello stesso file lo sconto di Lockheed 2016 e di Ecolab 2020 è 7%, nei documenti è 10%.
3. Medio: la serie Alpaca di Lockheed chiesta con `asof=2016-07-11` si ferma al 15/8/2016; con `asof=2017-06-30` è intera e identica nella parte comune.
4. Medio: le offerte 2006-2015 sono solo quelle con prezzi ancora disponibili; la scelta non guarda il guadagno, ma l'elenco non è completo e la sua completezza non è stata ricontrollata.
5. Limiti: pochi casi (17); adesione, taglio dei pacchetti piccoli e data di consegna non si possono provare sul conto demo.

## Varianti non previste che proporrei (non eseguite)
* Entrare anche senza vendere tutto lo SPY quando il mercato è in forte caduta: **non la propongo come prova**, sarebbe scelta guardando McKesson.
* Misurare solo il guadagno dell'offerta coprendo il rischio di mercato nei giorni di possesso: richiede vendite allo scoperto, che le regole escludono; va deciso come idea nuova.

## Domande aperte
1. La correzione di `prova_143/scambi.csv` (CBS 5,6796; sconti di Lockheed ed Ecolab 10%) va fatta e la 143 ricontata?
2. La condizione 5 è stata letta «2 migliori di ciascun periodo»; con «2 in tutto» l'esito è lo stesso.

## Letture delle regole scelte
Sono tutte in `AMBIGUITA.md` (25 punti), scritte prima dei rendimenti. Le principali: ottava seduta contata con la scadenza esclusa; proroga nota dalla chiusura del giorno dell'annuncio; valgono sconto, tetto e rapporto dei documenti; dividendo straordinario di Leidos (13,64 $) tolto dal valore finché non staccato; nel controllo a caso non si pagano i 100 $; MetLife e Weyerhaeuser escluse per mancanza di prezzi.

## Non verificato
Che l'intermediario accetti l'adesione con 8, 4 o la sola seduta di margine; la data vera di consegna delle azioni; i 100 $ di Alpaca; la completezza dell'elenco delle offerte 2006-2015; una seconda lettura di persona diversa; il revisore non è passato.
