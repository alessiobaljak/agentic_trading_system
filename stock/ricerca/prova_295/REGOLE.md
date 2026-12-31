# Prova 295: il primo dubbio del revisore sulla continuità aziendale (regole scritte il 31 dicembre 2026, prima di ogni calcolo)

## Perché dovrebbe funzionare, e la fonte
Quando il revisore scrive per la prima volta che c'è un «dubbio sostanziale» che la società possa andare avanti, il prezzo scende meno di quanto dovrebbe e continua a scendere per un anno. Chi perde dall'altra parte: chi compra
titoli da scommessa, a prezzo basso, senza leggere la relazione del revisore; chi potrebbe vendere allo scoperto spesso non trova i titoli o non vuole il rischio.
* Kausar, Taffler e Tan, «The Going-Concern Market Anomaly», Journal of Accounting Research, 2009, 47(1), 213-239: circa -14% nell'anno dopo il primo giudizio, 1993-2005; gli autori avvertono che i costi ne lasciano poco.
* Kausar, Kumar e Taffler (Journal of Financial Markets, 2025): il calo sta nelle società «da lotteria» (-17%/-32% in un anno).
* Contro: una replica sul 2001-2010 (convegno della sezione di revisione dell'associazione dei contabili americani) trova che il calo sparisce confrontando con società di uguale rischio.
* Parente: 257 (vendere chi ha poca cassa). Domanda diversa: qui il segnale è il **giudizio scritto del revisore, il giorno in cui esce**, non una stima dai numeri di cassa.

## Dati
* SEC, ricerca nel testo dei documenti (`https://efts.sec.gov/LATEST/search-index`, con `dateRange=custom`, `startdt`, `enddt`, `forms=10-K`, frase fra virgolette; gratuita, controllata il 31/12/2026: risponde, con errori 500
  passeggeri da ripetere). Si cerca "raise substantial doubt about" e "going concern", mese per mese, dal 2014.
* Il testo di ogni 10-K trovato: **vale solo** se la frase sta nella relazione del revisore indipendente e non è negata («does not raise», rischi generici e note della direzione non contano). La regola di lettura si scrive in
  codice e si controlla a mano su 100 documenti presi a caso prima di ogni rendimento: meno di 90 giusti su 100, ci si ferma.
* «Primo»: nessun giudizio con la stessa frase nei due 10-K precedenti della stessa società (almeno uno deve esistere).
* Prezzi e società: `stock/ricerca/serie_complete.py` e `rettifiche.correggi()`, barre a volume zero fuori; IWM e SPY da Alpaca o dai file già in casa (SPY: `ricerca/dati/SPY.csv`).
* Conteggio fatto (nessun rendimento), solo marzo, tutte le menzioni di "raise substantial doubt about" (compresi i falsi e i ripetuti, quindi un tetto): 2017, 764 società, 120 con chiusura da 3 $ e 1 milione di $ al giorno;
  2023, 866 società, 51. I primi giudizi veri saranno molti meno: se nel 2016-2024 sono meno di 150 eventi nell'universo, la prova si ferma e lo scrive.

## Universo
Azioni comuni americane, chiusura del giorno prima ad almeno 3 $, mediana degli scambi delle 60 sedute prima ad almeno 1 milione di $; niente fondi quotati e niente società veicolo (SIC 6770).

## Segnale, entrata, uscita
Il giorno di deposito del 10-K (noto in giornata o la sera). Vendita allo scoperto **in asta di chiusura della seconda seduta dopo il deposito**; si ricompra in asta di chiusura dopo **252 sedute**, o prima se la serie finisce
(ultimo prezzo disponibile; per le società che escono dalla borsa si conta anche, a parte, l'ipotesi peggiore di ricompra al doppio dell'ultimo prezzo). Niente stop. Stesso valore comprato su IWM, ribilanciato ogni mese.

| Versione | Quote |
|---|---|
| **V1 (fissata)** | ogni titolo 5% del conto, al massimo 20 insieme (100% corto, 100% IWM); con più di 20 aperti, pesi uguali che sommano a 100% |
| V2 | SPY 100% sempre, più la coppia a metà (ogni titolo 2,5%, corti fino al 50%, IWM fino al 50%) |
| V3 | come V1, solo i titoli «da lotteria»: fra gli eventi dei 12 mesi prima, chiusura sotto la mediana e variabilità dei giorni (60 sedute) sopra la mediana |

Con meno di 20 titoli aperti la parte non usata resta in contanti.

## Spese (`stock/README.md`)
Asta: scarto 0, 0,0043 $ per azione per lato; IWM con le stesse regole; tasse di vendita; prestito 3% l'anno, le difficili si scartano dove il segno c'è (accanto, solo come informazione: prestito zero, e prestito 15% perché
queste sono quasi sempre difficili); dividendi; margine dei corti (sotto 5 $: il più alto fra 2,50 $ a quota e il 100%; da 5 $: il più alto fra 5 $ e 30%) con chiusura forzata; debito 6,75% se i lunghi passano il 100%;
contanti con gli interessi. Conto 10.000 $, quote intere allo scoperto: dire quante posizioni non si aprono. Si riporta quanti dei titoli sono oggi prestabili su Alpaca.

## Lettura, scritta prima
1. **Criterio del proprietario**: V1 rende più dello SPY degli stessi giorni con una discesa peggiore non superiore.
2. Le due probabilità di battere lo SPY almeno 0,80 con lo sconto per le **sole 3 versioni di questa prova** (`stock/ricerca/prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
3. **Segnale rimescolato**: 200 giri, ogni evento passa a un titolo preso a caso dell'universo quello stesso giorno, con chiusura e scambi nello stesso quinto; il criterio 1 passa al massimo in 5 giri su 100.
4. **Esame intero** (`stock/ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita (oltre gli interessi), t robusto da 3, probabilità da 0,80.

## Nel 2025-2026 (solo se passa tutto e il revisore dice PASS)
Stesso codice, V1: più dello SPY degli stessi giorni con discesa peggiore non superiore e guadagno netto positivo; in più, almeno metà degli eventi su titoli prestabili su Alpaca, altrimenti si chiede al proprietario.

## Cosa la farebbe fallire
Le corse dei titoli da scommessa (2020-2021); i titoli non prestabili (il vantaggio resta sulla carta); il prestito vero molto sopra il 3%; pochi eventi; il calo che era solo rischio e piccole dimensioni.

## Stima onesta
Se riesce: 12-18% l'anno più gli interessi. Probabilità di passare tutto e di essere eseguibile: bassa, circa 2-3 su 100.

## Nota della sessione (31 dicembre 2026, prima di ogni calcolo)
* **Primi mesi del 2016**: i prezzi cominciano il 4 gennaio 2016. La mediana degli scambi usa le sedute che ci sono fra le 60 prima, almeno 20; con meno di 20 l'evento si scarta. Lo stesso per la variabilità di V3.
* **Ordine del lavoro**: prima i documenti trovati dalla ricerca si incrociano con l'universo (prezzo e scambi), poi si scaricano solo i testi che servono, per restare nel limite di richieste della SEC.
* **«Primo giudizio»**: si guarda la relazione del revisore nei due 10-K prima, non la sola presenza della frase; se il primo 10-K della società è questo, l'evento si scarta.
* **Fine 2024**: le posizioni aperte si valutano alla chiusura del 31 dicembre 2024; nessun prezzo dopo.
* **Prestito**: il criterio usa il 3%, ma se V1 passa solo al 3% e non al 15% si scrive in cima al rapporto.
* **Segnale rimescolato**: 5 giri su 100 vuol dire al massimo 10 su 200.
