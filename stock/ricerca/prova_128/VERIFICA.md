# Verifica della prova 128 (22 dicembre 2026)
Letture: `AMBIGUITA.md`; decisioni: `REGOLE.md`, «Chiarimenti». Comando:
`PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_128.verifiche_prova128` (esiti in `risultati/verifiche.json`): **tutti ok**.

| Controllo | Esito |
|---|---|
| Niente dopo il 31/12/2024; periodo chiuso non aperto | ok |
| Nessuna colonna 1d, 1w, 1m, 6m salvata | ok |
| Ogni ingresso ha un deposito di un giorno precedente | ok |
| Mai più di 30 posizioni; chi entra resta almeno H giorni (salvo spariti e fine periodo) | ok |
| Eventi e posizioni fino al 30/6/2020 non cambiano togliendo i depositi successivi | ok |
| Filtro dell'universo invariato togliendo i prezzi dopo il 28/6/2019 | ok |
| V1 senza costi rifatta a parte dalle posizioni e dai file dei prezzi: 7,63% contro 7,63% | ok |
| Debito e prestito di V3 a posti pieni; solo costo il primo giorno; V3 senza titoli uguale allo SPY | ok |
| Registro completo (25 righe, nessun errore) | ok |

Limiti: il taglio dei dati non prova la scelta della serie di ogni titolo (usa il prezzo del giorno dell'operazione, noto al deposito) né
l'identità del simbolo (`asof` a metà anno, serve solo a riconoscere il titolo).

## Quadratura a mano di 3 casi veri (`risultati/quadratura_3_casi.txt`, con le righe dei moduli)
| Caso | Titolo | Segnale | Ingresso e uscita | Rendimento a mano / nel conto |
|---|---|---|---|---|
| normale | IRET | 7 persone, 271.170 $; ultima chiusura 50,82 $, mediana 4,4 milioni | 4/1/2019 - 5/4/2019, 63 giorni | +18,50% / +18,50% |
| allungata | BRG | 2 persone, 156.353 $; chiusura 11,08 $, mediana 3,8 milioni | 23/3/2021 - 23/6/2021, 64 giorni (deposito nuovo il 23/3) | -8,55% / -8,55% |
| serie interrotta | XL | 2 persone, 763.161 $; chiusura 32,50 $, mediana 66,3 milioni | 4/5/2016 - 22/7/2016, 55 giorni | +1,88% / +1,88% |

IRET mostra anche il raggruppamento di azioni 1 a 10 di fine 2018: i primi prezzi dei moduli (circa 5 $) sono quelli di prima.
XL è una riorganizzazione (la serie finisce, la società continua): uscita all'ultimo prezzo.
