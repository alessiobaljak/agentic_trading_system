# Prova 265: letture scelte prima di ogni rendimento

Scritto il 31 dicembre 2026 alle 00:14 UTC, prima di calcolare qualunque rendimento (visti solo regole, scheda del mercato, codice, intestazioni dei file).
La verifica con la storia di git che le regole siano salvate non è stata fatta: l'incarico la vieta.

## Letture delle regole
1. **Controllo dell'originale.** Con quote intere su 10.000 $ non si può rifare la serie salvata a 1e-12. Il controllo è in due parti: (a) il motore del conto, leva 1, quote frazionarie, zero spese e contanti a zero,
   deve dare il rendimento "posizione per rendimento SPY" (differenza massima 1e-12); (b) sulle posizioni tenute dal motore, con la formula delle spese della prova 50 (`simula_b`: 0,015% per lato e tassa SEC), si deve
   rifare la colonna B3 salvata (differenza massima 1e-12, ultimo giorno escluso, stessi giorni). Se una delle due fallisce ci si ferma. La differenza fra il conto composto con le spese della prova 50 e la serie salvata
   (effetto di secondo ordine) si riporta soltanto.
2. **Giorni.** Segnale alla chiusura t, ordine alla chiusura t+1, primo rendimento t+2 (come la prova 50). Se il segnale manca si tiene la posizione di prima (si conta quante volte).
3. **Partenza del conto.** 10.000 $ alla chiusura dell'ultimo giorno prima del periodo (31/12/2015), con la posizione dovuta; le spese d'ingresso cadono sul primo giorno. Il periodo informativo è un conto separato.
4. **Quote intere.** Numero di quote = parte intera di (leva per conto / chiusura non corretta, colonna `Close`); il valore della posizione poi segue la chiusura corretta (dividendi reinvestiti nel fondo). SPY, IEF, TLT non hanno frazionamenti.
5. **Contanti.** Il saldo positivo (fuori dallo SPY per l'originale, o i resti) rende il buono del Tesoro (`contanti_giornalieri`, per giorno di borsa). Il saldo negativo paga 6,75% su 360 giorni di calendario.
6. **SPY di confronto**: rendimento totale (`Adj Close`), comprato e tenuto, senza spese. La discesa conta anche il capitale iniziale come massimo.
7. **Lettura 2**: "al massimo 1 punto peggiore" = discesa V0 non oltre quella dell'originale meno 0,01.
8. **Lettura 3**: differenza per anno = rendimento composto dell'anno di V0 meno quello dell'originale a 1,5; si toglie l'anno con la differenza più grande e si ricalcola la differenza del composto annuo sugli altri giorni.
9. **Lettura 4**, secondo `stock/README.md`: (a) probabilità che lo Sharpe della versione superi quello dello SPY (`confronto_spy` di `esame`, oltre i contanti); (b) probabilità con lo sconto per 3 versioni della serie
   differenza versione meno SPY (`esame` sulla differenza, `sharpe_versioni` = Sharpe delle tre differenze, `n_versioni=3`; i contanti si annullano nella differenza).
10. **Lettura 5**: si sposta in tondo la serie dentro/fuori (posizione da avere a ogni chiusura, 2016-2024) di k giorni, k intero uniforme fra 63 e n-63, seme 265, 100 giri; "rendono quanto V0 o di più" = composto annuo netto.
11. **Lettura 6**: `giudizio(esame(..))`; in più, anni in cui il composto dell'anno del conto meno il composto dei contanti è zero o negativo: se sono più di uno non passa. Si riportano t e probabilità con giorni efficaci
    limitati ai giorni veri: se con il limite non passa, lo si scrive in cima.
12. **Margine**: se a una chiusura il conto è sotto il 30% del valore dei fondi si vende tutto a quella chiusura e si resta fuori fino al cambio di segnale dopo.

## Dove sta ogni costo di `stock/README.md` (file `prova.py`)
| Voce | Nel calcolo |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `SEC`, funzione `spese` |
| Tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ a ordine | `TAF`, `TAF_MAX`, funzione `spese` |
| Registro degli scambi 0,000003 $ per azione per lato | `CAT`, funzione `spese` (messo in più, prudente) |
| Aste: 0,0043 $ per azione per lato (misura 193) | `ASTA`, funzione `spese` (le regole non lo nominano; la scheda sì, quindi c'è) |
| Scarto 0,02% per lato su SPY, IEF, TLT | `SCARTO`, funzione `spese`; accanto zero. La scheda darebbe 0,05% "sulle altre" e 0 nelle aste: valgono le regole, 0,02% |
| Debito 6,75% l'anno su 360 giorni | `DEBITO`, funzione `conto` |
| Margine 30% sui fondi quotati | `MARGINE`, funzione `conto` |
| Dividendi incassati | chiusura corretta (`Adj Close` di Yahoo) |
| Allo scoperto, prestito, margine dei corti, debito con gamba corta, adesione a operazioni volontarie | non si applicano: solo acquisti di fondi quotati |
