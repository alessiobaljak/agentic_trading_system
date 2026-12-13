# Prova 36: il premio della volatilità come famiglia, non come punto (regole scritte prima del calcolo, 13 dicembre 2026)

## Perché, detto onestamente
Nasce **dopo** la prova 34 e la sua revisione (`revisioni/2026-12-13-prova034.md`): la variante migliore («premio della varianza
positivo → comprati SPY, altrimenti fuori», finestra R=10) ha Sharpe 0,89, ma è un picco: con R vicini scende a 0,70. Il revisore chiede
di giudicare **la famiglia dei vicini, non il punto migliore**. Questa prova lo fa con una regola sola, fissata ora, che non sceglie R: la
media dei voti di tutte le finestre. È la stessa famiglia della 34 (premio della varianza): nel conto delle prove vale N = 18 + 2.
Fonti: Bollerslev, Tauchen e Zhou 2009 (*Review of Financial Studies*), Carr e Wu 2009 (premio della varianza).

## Dati
Come la prova 34 (`stock/ricerca/dati/p34_yahoo_VIX.csv`, SPY da Yahoo aggiustato per i dividendi), dal 2 gennaio 2008 al 31 dicembre
2024; la storia dei segnali prima del 2008 come nella `VERIFICA.md` della 34. `vault.py`: niente dopo il 31 dicembre 2024.

## Il segnale
Per ogni R in {5, 6, 7, ..., 21} (17 finestre): premio_R(t) = (VIX(t)/100)² − varianza realizzata annualizzata dello SPY sugli ultimi R
giorni fino a t (rendimenti logaritmici di chiusura, × 252). Voto_R(t) = 1 se premio_R(t) > 0, altrimenti 0. **Peso(t) = media dei 17
voti** (fra 0 e 1).

## Come si opera (stessi tempi della prova 34)
Il peso di SPY deciso con i dati della chiusura di t vale dal rendimento del giorno t+2 (il ritardo di due giorni della 34, controllato
dal revisore). Il resto in contanti a zero. Costi: **0,02% per lato** sul valore cambiato (quello di `stock/README.md`, più prudente
dello 0,01% della 34), tassa SEC sulle vendite.

## Varianti (tutte e sole queste, 2)
1. Peso = media dei 17 voti (continuo).
2. Peso = 1 se almeno 9 voti su 17 sono positivi, altrimenti 0 (maggioranza).

## L'esame
`ricerca/prova_001/esame.py` (con il confronto con lo SPY a 0,80) e sconto con N = 20 (18 della 34 + 2). Accanto, solo per capire:
N = 100; i giorni efficaci con il tetto ai giorni veri; i singoli R da 5 a 21 (per vedere che nessun punto domina). Regola degli anni:
**quella in vigore oggi** (ogni anno positivo); se il proprietario cambia la regola dopo, vale per le prove scritte dopo, non per questa.

## Il periodo chiuso (scritto prima)
Se passa esame e revisione: nel 2025-2026 rendimento netto positivo, Sharpe almeno metà di quello del periodo di sviluppo, discesa più
grande non oltre 1,5 volte, e Sharpe non sotto quello dello SPY tenuto meno 0,2.
