# Prova 16: vicino al massimo dell'anno, lunghi e corti in pari (12 dicembre 2026)

## Riepilogo
Le tre varianti non passano l'esame scritto prima: nessuna ha tutti gli anni positivi (negativi 2017, 2019, 2020, 2023 in tutte e tre), il t
robusto è 0,1-0,4 (serve 3), la probabilità che lo Sharpe sia sopra zero è 0,54-0,65 (serve 0,80), e lo Sharpe (0,04-0,13) è molto sotto quello
dello SPY tenuto (0,84). Esito secondo l'esame scritto prima: **non promettente**. Non giudico la credibilità.

## La prova come è scritta e scala di tempo
Regole: `REGOLE.md` (non modificato). In breve: ogni fine mese, rapporto fra chiusura aggiustata e massimo delle ultime 252 chiusure; 50 lunghi
(rapporto più alto) e 50 corti (più basso), pesi 0,5/50, entrata all'apertura del giorno dopo il segnale, uscita all'apertura del giorno dopo
l'ultimo giorno del mese successivo; costi 0,02%/0,05% per lato, tassa SEC, prestito 3%. Scala di tempo: giorni di borsa (252 l'anno), esame con
ritardi di 20 giorni (controllo a 65). Periodo: 3 gennaio 2017 - 31 dicembre 2024 (2012 giorni). Scelte fatte: `VERIFICA.md` (scritto prima del calcolo).

## Implementazione
`prova.py` (esegue tutto, 13 secondi), esame importato da `prova_001/esame.py` senza modifiche. Commit del repository al momento della prova: `cde5c0b`
(il codice della prova non era ancora committato). Dati: solo `giornalieri_universo(500)` e `universo_mensile(500)`, SPY da `giornalieri_yahoo`;
`controlla_serie` prima di salvare. Nessuna copia dei prezzi. Seme: nessuna parte casuale (0).

## Varianti provate (3 in tutto, tutte e sole quelle scritte)
1. 50 lunghi / 50 corti, massimo 252 giorni. 2. 100 / 100, massimo 252 giorni. 3. 50 / 50, massimo 126 giorni.
Registro: `stock/ricerca/prova_016/varianti.csv` (3 righe, nessuna fallita). Serie giornaliere nette: `risultati/serie_<n>.csv`; tutto il resto:
`risultati/risultati.json`.

## Risultati (netto di costi, 2017-2024, 2012 giorni)
| Variante | Rendim. annuo (composto) | Discesa più grande | Sharpe | Senza costi: annuo / Sharpe | Beta | Alfa annuo (t) | Giorni in guadagno | t robusto (65 rit.) | Prob. Sharpe>0 |
|---|---|---|---|---|---|---|---|---|---|
| 1 | +0,64% | −37,4% | 0,13 | +2,8% / 0,24 | −0,38 | +8,2% (1,5) | 53,5% | 0,38 (0,41) | 0,65 |
| 2 | +0,37% | −28,2% | 0,10 | +2,4% / 0,24 | −0,29 | +5,8% (1,4) | 52,5% | 0,29 (0,31) | 0,61 |
| 3 | −0,99% | −39,5% | 0,04 | +1,2% / 0,16 | −0,38 | +6,5% (1,2) | 52,5% | 0,10 (0,11) | 0,54 |

SPY tenuto sugli stessi giorni: Sharpe 0,84. Probabilità di battere lo SPY: 0,0 per tutte. Beta dentro −0,3/+0,3 solo per la variante 2 (−0,29, al limite).
Anni (composto netto) variante 1: 2017 −2,2%, 2018 +4,3%, 2019 −9,2%, 2020 −7,9%, 2021 +12,2%, 2022 +27,9%, 2023 −22,0%, 2024 +10,1%.
Variante 2: −0,4, +2,2, −9,5, −4,4, +8,4, +20,7, −17,0, +7,8 (%). Variante 3: −2,0, +3,9, −14,4, −6,8, +13,7, +20,2, −19,4, +3,3 (%).
2020-2024 a parte: Sharpe 0,23 / 0,22 / 0,16. Cinque anni peggiori: 2023, 2019, 2020, 2017 (variante 1), poi 2018.
Mesi peggiori (variante 1): novembre 2020 −16,6%, aprile 2020 −13,5%, gennaio 2023 −12,3%, gennaio 2021 −11,8%, dicembre 2023 −8,1%.
Marzo-maggio 2020: +0,1% / +1,1% / +2,9%. Anno 2022: +27,9% / +20,7% / +20,2%.
Costo medio: movimento medio per mese 1,14 (var. 1), 0,92 (var. 2), 1,24 (var. 3) in peso (massimo 2,0); i costi tolgono circa 2,2 punti l'anno
alla variante 1 (da +2,8% senza costi a +0,6%). Conto delle famiglie: non calcolato (famiglie = 1, niente sconto, come scritto).

## Variante migliore e sensibilità
La migliore per Sharpe è la 1 (0,13), ma nessuna passa: le tre sono tutte sotto 0,15, quindi la scelta fra vicine non cambia il verdetto. La finestra
corta (126 giorni) peggiora; più titoli (100) abbassa la discesa e porta il beta nella fascia, ma non cura gli anni negativi.
Il segnale ha il comportamento «giusto» solo nei crolli (2022 +20/28%, aprile 2020 il peggiore: rimbalzo dei perdenti), come previsto dalle regole.

## Anomalie e possibili errori di motore o dati
- Titoli scomparsi durante la posizione (ultima chiusura usata, scritto in `VERIFICA.md` punto 6): variante 1: 26 lunghi e 2 corti su 96 mesi;
  senza barra all'uscita 30; senza apertura all'entrata 9. Sono pochi (meno dell'1% delle posizioni); non spostano un risultato così lontano dalla soglia.
- Nessun errore del motore, del caricatore o dei dati trovato. `giornalieri_universo` dà 1472 simboli, nessun duplicato, nessuna apertura zero.
- Non ho potuto guardare la storia di git (area bloccata): ho solo verificato che `REGOLE.md` non avesse modifiche in sospeso.

## Varianti non previste che proporrei (non eseguite)
Nessuna per la stessa idea. Se interessa il pattern dei crolli, una versione solo con i lunghi contro lo SPY sarebbe un'altra prova, non una variante.

## Domande aperte
1. «Entrata all'apertura del giorno di borsa dopo il segnale (si salta un giorno)»: ho letto «il primo giorno dopo il segnale», senza saltare
   altro. Se voleva dire due giorni dopo, la prova è da rifare (non cambia plausibilmente l'esito: i numeri sono lontanissimi dalle soglie).
2. «Almeno 252 giorni di storia» con un massimo calcolato ignorando i giorni senza barra: scelta mia (VERIFICA punto 3), non provata con altre letture.
3. Le 100 azioni più scambiate per il costo ridotto sono calcolate sui dollari scambiati nel mese del segnale, fra tutti i simboli dell'universo.
4. Il «conto delle famiglie» delle azioni non esiste ancora: non scritto.
