# Prova 133: verifica (22 dicembre 2026)

Lancio: `PYTHONDONTWRITEBYTECODE=1 python3 -m stock.ricerca.prova_133.verifiche_prova133`. Esito: **35 verifiche su 35 passate**.

* Dati: niente dopo il 31/12/2024; stessi giorni di borsa in Yahoo e Alpaca; frazionamenti inversi controllati uno per uno (UNG 4:1 il 5/1/2018 e il 24/1/2024, USO 8:1 il 29/4/2020, UNL e USL nessuno), senza salti nel prezzo aggiustato.
* Segnali: le 108 pendenze rifatte a parte; ordine sempre il giorno di borsa dopo l'ultimo del mese.
* Nessuno sguardo avanti: cambiando i prezzi dopo il 15/6/2020 le serie fino a quel giorno restano uguali (6 varianti).
* Seconda ricostruzione a quantità e cassa: scarto massimo sotto 1e-15 su tutti i giorni (V5 fino alla prima chiusura forzata, 1.068 giorni).
* Registro: 28 righe, tutte riuscite; annuo del registro uguale alle serie salvate.

## Quadratura a mano su giorni veri (V2)
Rendimento = pesi della sera prima per rendimenti aggiustati, meno debito (lunghi oltre 100% x 6,75% x giorni/360), meno prestito (corti x 3% x giorni/360), meno ordini.

| Giorno | SPY peso x rendimento | UNG | UNL | Debito | Prestito | Ordini | A mano | Serie |
|---|---|---|---|---|---|---|---|---|
| 14/3/2018 | +1,0036 x -0,5131% | -0,3012 x -1,8072% | +0,2989 x -0,8475% | 0,00567% | 0,00251% | 0 | -0,23214% | -0,23214% |
| 2/1/2019 (il segno cambia) | +1,0805 x +0,1040% | +0,2533 x -0,8903% | -0,3307 x -2,5169% | 0,01251% | 0,00551% | 0,21776% | +0,48352% | +0,48371% |
| 29/4/2020 | +1,0000 x +2,6178% | -0,2894 x -3,4175% | +0,2917 x -1,1628% | 0,00547% | 0,00241% | 0 | +3,25987% | +3,25987% |
| 5/7/2022 (4 giorni di calendario) | +1,0000 x +0,1889% | -0,2998 x -3,3661% | +0,3000 x -3,7726% | 0,02250% | 0,00999% | 0 | +0,03384% | +0,03384% |

Il 2/1/2019 la differenza di 0,0002 punti viene dal calcolo a mano del costo degli ordini (approssimato sul valore del conto prima del costo).
