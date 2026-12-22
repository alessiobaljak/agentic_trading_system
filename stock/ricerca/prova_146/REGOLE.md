# Prova 146: mettersi davanti al ribilanciamento dei fondi pensione, segnale «a soglia» più segnale di fine mese, regole scritte prima, 22 dicembre 2026

## Perché
Fondi con pesi fissi (60% azioni, 40% titoli di Stato) vendono ciò che è salito: il rendimento del giorno dopo è prevedibile. Harvey, Mazzoleni e Melone, «The Unintended Consequences of Rebalancing» (NBER 33554 / SSRN 5122748, 2025; copia: edhec.edu/sites/default/files/2026-03/Scientific paper. ssrn-5122748.pdf): rapporto guadagno/rischio sopra 1 nel 1997-marzo 2023, posizioni più grandi nelle turbolenze. La 45 ha provato solo finestre di fine mese con il segno: **il segnale a soglia, che può scattare ogni giorno, non è mai stato provato**.
**Pubblicata nel 2025**: 2016-marzo 2023 è già visto dagli autori; di nuovo restano aprile 2023-2024 e il periodo chiuso.

## Dati
`ricerca/dati/SPY.csv`, `p28_yahoo_IEF.csv` (rendimento totale, dal 2003; il future a 10 anni dello studio è sostituito da IEF). Controllo lungo, solo informazione: 2003-2015.

## Segnali (formule B.1 e B.2 dello studio)
* Per ogni δ da 0,0% a 2,5% a passi di 0,1%: un portafoglio finto 60/40 SPY/IEF i cui pesi si muovono coi prezzi e tornano a 60/40 alla chiusura di un giorno in cui lo scarto è almeno δ. S(t) = media sui 26 δ dello scarto del peso azioni da 60% alla chiusura di t (dopo il movimento di t, prima del ritorno).
* Peso soglia = −S(t) / 1,5%. Peso calendario: C(t) = scarto dal 60% di un portafoglio che torna a posto l'ultimo giorno del mese; negli ultimi 5 giorni di borsa del mese = −segno(C(t)); il primo giorno del mese nuovo = segno di C al quart'ultimo giorno; se no 0.
* w = media dei due pesi, tagliata fra −1 e +1, per il rendimento del giorno dopo.
* Esecuzione: segnale con il prezzo delle 15:45 di t (barre Alpaca da 15 minuti) e ordine in asta di chiusura di t. Dal 2016; per 2003-2015 e per V4 ordine all'apertura di t+1.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | SPY 100% + 50%·w, IEF −50%·w (IEF anche corto, prestito 3%) |
| V2 | come V1 senza corti di IEF (la gamba IEF solo quando w < 0) |
| V3 | solo la coppia, contanti sotto: SPY +100%·w, IEF −100%·w |
| V4 | V1 con ordine all'apertura di t+1 |
| V5 | V1 con il solo peso soglia |
| V6 | controllo: V1 con w spostato di 63 giorni indietro |

Versione **fissata ora** per il periodo chiuso: **V1**. Accanto: 4/2023-2024 da solo; correlazione con le 45 e 88; interessi e costi l'anno.

## Periodo, esame, costi, consegne (come le prove 134-143)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`: nessuna serie dal 2025 salvata). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80, giudizio dal 2016 o dal primo anno con dati.
* Accanto, sempre (fuori dall'esame): **criterio del proprietario** = rendimento annuo composto sul conto (interessi compresi) sopra lo SPY negli stessi giorni E discesa massima non peggiore. Si scrivono anche anni, beta, 2018, 2020, 2022, giorni con SPY sotto -2%, correlazione con le promosse (13, 20, 50, 56, 88, 96, 116).
* Costi (`stock/README.md`): 0,02% per lato su SPY, QQQ, IWM e le 100 più scambiate, 0,05% sulle altre, salvo dove le regole sopra dicono di più; tassa SEC sulle vendite; debito oltre il 100% del conto 6,75% l'anno su 360 giorni, non ridotto dal ricavato dei corti; corti: prestito 3%, dividendi pagati, margine ogni giorno con chiusura forzata, conto mai sotto zero; somma di lunghi e corti mai oltre 2 volte il conto.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md` (controllo dei dati), test sui conti. Ambiguità in `AMBIGUITA.md`, chiuse **prima** del calcolo.
