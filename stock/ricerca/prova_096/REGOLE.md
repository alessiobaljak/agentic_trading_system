# Prova 96: cambio di regime con un modello statistico (regole scritte prima del calcolo, 17 dicembre 2026)

## Perché
Fonte: libreria del proprietario (n. 7 dell'immagine «20 strategie quant»); Hamilton, «A New Approach to the Economic Analysis of Nonstationary Time Series and the Business Cycle», Econometrica 1989; Ang e Bekaert, «International Asset Allocation with Regime Shifts», Review of Financial Studies 2002. Idea economica: volatilità e rendimenti vengono a gruppi (stato calmo e stato agitato); uscire nello stato agitato evita le perdite grandi. Chi perde dall'altra parte: chi tiene sempre la stessa quota di rischio. **Cercato nel registro** («regime», «Hamilton», «stati», «HMM», «soglia»): 34 e 36 (VIX), 75 (tassi della Fed) e 28 (tendenza) usano regole a soglia fisse o il VIX; **nessuna prova stima un modello a stati nascosti sui rendimenti**. Rischio principale: gli stati stimati arrivano in ritardo (si capisce di essere nello stato agitato quando le perdite sono già fatte); il 2020 è un solo evento. Stima nostra: guadagno atteso circa 0,10 (probabilità 0,08; più probabile meno rischio con meno rendimento, come la 75).

## Dati (già in casa)
SPY `dati/SPY.csv`; TLT `dati/p61_yahoo_TLT.csv`; contanti `dati/chiuso_fred_DTB3.csv`. **Libreria**: `hmmlearn` non è installata; si aggiunge a `requirements-ricerca.txt` come `hmmlearn==0.3.3  # modello a stati nascosti (stock/ricerca/prova_096)` (versione da verificare all'installazione; nessuna spesa; la scrive la sessione principale, io non tocco quel file). Se non si installa, V1-V3 e V5 si fanno con `sklearn.mixture.GaussianMixture` (già in `requirements-ricerca.txt`; senza memoria fra i giorni): i risultati dicono quale è stata usata. Da scaricare: niente.

## Segnale e tempi
Ultimo giorno di borsa del mese, dopo la chiusura: il modello si stima **solo sui giorni precedenti**, finestra che scorre di 1.000 giorni (circa 4 anni), rifatta ogni mese, 10 partenze casuali (seme 7). Variabili: rendimento giornaliero dello SPY e logaritmo del suo valore assoluto. Stato agitato = quello con la volatilità media più alta. Probabilità filtrata (solo dati fino al giorno, non lisciata) dello stato calmo: sopra 0,5 = SPY; altrimenti contanti (V1, V2, V5) o TLT (V3). Esecuzione all'apertura del giorno dopo; il cambio conta solo se la probabilità resta dall'altra parte 2 giorni di fila (scritto prima).

## Varianti (6, tutte e sole queste)
1. 2 stati, rendimento e volatilità, agitato = contanti.
2. 3 stati (il più agitato = contanti, il medio = SPY a metà).
3. Come la 1 con TLT nello stato agitato.
4. A soglia, senza modello: volatilità a 21 giorni dello SPY sopra l'80° percentile dei 1.000 giorni prima = agitato, contanti (confronto «semplice contro statistico»).
5. Come la 1 con finestra di 500 giorni.
6. **Controllo a caso**: come la 1 ma la sequenza degli stati è sfasata (placebo): 1.000 sfasamenti casuali di almeno 63 giorni, seme 7; la 1 si confronta con la distribuzione.
Accanto, senza giudicare: cambi di stato l'anno, perdita massima, 2018, 2020, 2022, correlazione con la 75.

## Costi e esame
Costi confermati dal proprietario: commissione 0,05% a mercato (0,02% con ordine limite), scarto 0,01% su SPY e 0,02% su TLT, solo quando la posizione cambia. Esame: `stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; 2016-2024 soltanto (periodo chiuso, `stock/VAULT.md`); t robusto da 3; probabilità con sconto (N = 6 + famiglie vicine 28, 34, 36, 75; accanto N = 6 e N = tutte) almeno 0,80; ogni anno solare positivo; batte lo SPY tenuto con probabilità almeno 0,80; la V1 sopra il 95° percentile del controllo (V6).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), test: il modello del mese usa solo i giorni fino alla chiusura del segnale; probabilità filtrate e non lisciate; la posizione entra all'apertura dopo; il seme è 7; nessun dato dal 2025.
