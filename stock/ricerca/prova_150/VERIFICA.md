# Prova 150: controllo dei dati (22 dicembre 2026, scritto prima di qualunque rendimento delle varianti)

**Esito: passato.** Si va avanti con Yahoo come fonte principale (regola A.3 di `AMBIGUITA.md`).

Confronto Yahoo contro Alpaca, XLU, SPY, SSO, 2016-2024 (2.264 giorni per simbolo, nessun giorno mancante in una delle due, nessun volume
a zero, nessun valore vuoto). Numeri completi in `risultati/controllo_dati*.csv`; codice `controllo_dati.py`.

| Cosa | XLU | SPY | SSO |
|---|---|---|---|
| Differenza massima di rendimento annuo (punti) | 0,90 (2016) | 0,58 (2016) | 0,34 (2021) |
| Differenza massima dei dividendi su prezzo (punti) | 0,75 (2016) | 0,51 (2016) | 0,23 (2016) |
| Giorni con chiusura diversa oltre 0,5% | 5 | 7 | 6 |
| Giorni con apertura (rispetto alla chiusura dello stesso giorno) diversa oltre 0,5% | 3 | 7 | 5 |
| Massimo scarto di apertura | 2,0% | 2,8% | 2,1% |
| Scarto medio dell'apertura (Alpaca meno Yahoo) | +0,000001 | -0,000013 | -0,000005 |

**Sopra la soglia di 0,5 punti: solo XLU 2016 e SPY 2016.** Tutti e due per la stessa causa: ad Alpaca manca la distribuzione del 18 marzo
2016 (XLU 0,75% del prezzo, SPY 0,51%). Yahoo ha 4 distribuzioni in ogni anno per XLU e SPY. È il buco noto di Alpaca (trappola 48), non
un errore di Yahoo.

Altri buchi di Alpaca sotto la soglia: SPY 15/6/2018 e 20/12/2024 (mancano dall'elenco delle operazioni, ma il rendimento annuo è uguale
entro la soglia).

SSO: a Yahoo manca (rispetto ad Alpaca) la distribuzione del 23 marzo 2016 (0,23% del prezzo): sotto la soglia, tocca solo V2 e la penalizza
di poco. Nel 2019, 2020, 2022 e 2023 tutte e due le fonti hanno meno di 4 distribuzioni (stesso numero): non è un buco. I frazionamenti del
2020 e del 2022 coincidono.

Gli scarti di un giorno stanno quasi tutti a marzo 2020 (chiusura ufficiale contro ultimo scambio, trappole 43 e 48).

Limiti: il 2015 (riscaldamento) è solo Yahoo; l'apertura di Yahoo e di Alpaca è il primo prezzo del giorno, non un'esecuzione provata sul demo.
