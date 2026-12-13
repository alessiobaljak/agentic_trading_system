# Prova 40: apertura del periodo chiuso (scritta prima di aprirlo, 13 dicembre 2026)

Decisione del proprietario (13 dicembre 2026): «sì, provala sul 2025-2026 con lo 0,05%». La prova non ha passato l'esame
(2022 negativo, −9,2%); il periodo chiuso si apre per sua scelta, come per la prova 205 delle crypto. Revisione: PASS tecnico
(`stock/revisioni/2026-12-13-prova-040.md`).

## Cosa si apre
* **Una sola variante, scelta prima di aprire: X2** (peso della V1 della prova 36 su SPY, il resto `1−w` in **TLT**). Le altre tre
  varianti (IEF, oro, IEF+oro) non si calcolano sul periodo chiuso.
* **Stesso codice** di `prova.py` (nessuna modifica al segnale, alle finestre, agli orari); cambia solo il costo.
* **Costo**: 0,05% per lato su ogni compravendita (SPY e TLT), più la tassa SEC come nella prova. Lo stesso costo si applica anche al
  periodo di sviluppo, per avere il riferimento (il revisore: Sharpe 0,98).
* **Periodo chiuso**: dal 2 gennaio 2025 all'ultima chiusura disponibile nei dati (Yahoo/Alpaca) al giorno del calcolo.

## Come si giudica (stock/VAULT.md, regola di base, più il confronto con lo SPY)
La variante passa il periodo chiuso solo se tutte e quattro sono vere:
1. rendimento netto positivo sul periodo chiuso;
2. Sharpe netto almeno la metà di quello del periodo di sviluppo con lo stesso costo dello 0,05%;
3. discesa massima non oltre 1,5 volte quella del periodo di sviluppo con lo stesso costo;
4. batte lo SPY: Sharpe netto più alto di quello dello SPY (comprato e tenuto) negli stessi giorni. Il rendimento totale contro lo SPY
   si scrive accanto, senza giudicare.

Si scrivono anche, senza giudicare: rendimento per anno (2025 e 2026 a oggi), giorni fuori dallo SPY, i giorni di peggior perdita.
Nessun ritocco dopo l'apertura: qualunque sia l'esito, la variante resta com'è. Il periodo chiuso non si riapre per questa prova.
