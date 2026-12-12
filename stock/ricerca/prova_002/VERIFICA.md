# Prova 2: verifica delle regole (scritta prima del calcolo, 12 dicembre 2026)

Le scelte sono le stesse di `prova_001/VERIFICA.md` (esame importato da `prova_001/esame.py`, non modificato). Ambiguità nuove e come le chiudo
(scelta più prudente); nessuna cambia in modo evidente il verdetto, ma le scrivo tutte:

1. **Ultimo giro (dicembre 2024)**: l'uscita cadrebbe nel gennaio 2025, periodo chiuso. Il giro non si fa: contano solo giri completi entro il
   31 dicembre 2024. Primo giro: serve la chiusura prima (la serie comincia il 29 gennaio 1993), quindi il primo giro è quello di fine febbraio 1993
   (variante 3: serve T−4 dentro la serie; il giro di gennaio 1993 non esiste per nessuna variante).
2. **Serie giornaliera per l'esame**: serie su tutti i giorni di borsa dal primo giro in poi, con 0 nei giorni fuori mercato (contanti a
   zero, come dicono le regole). Giorno a mercato = rendimento chiusura su chiusura aggiustata; il giorno di entrata vale 0 meno il costo
   d'entrata (0,01%); il giorno d'uscita porta il rendimento meno 0,01% e meno 0,00206% (tassa sulla vendita). Totale 0,02206% per giro, come
   le regole.
3. **Mese e giorno T**: il mese è il mese di calendario della data; T = ultimo giorno presente nella serie in quel mese; «terzo giorno di borsa
   del mese dopo» = terza riga della serie nel mese successivo. Buchi di date nella serie: si controllano (salti oltre 4 giorni); se ce ne fossero
   vicino a un cambio mese mi fermo.
4. **Anni solari**: gli anni positivi si giudicano sulla media giornaliera x252 della serie intera (con i giorni a zero), come la prova 1;
   accanto scrivo l'anno composto. 1993 è un anno parziale ma contato.
5. **Probabilità e t robusto**: calcolati sulla serie giornaliera intera (con gli zeri), 20 ritardi, controllo a 65, famiglie = 1 (soglia zero);
   probabilità di battere lo SPY con soglia = Sharpe dello SPY tenuto sugli stessi giorni. Per un'idea quasi sempre fuori mercato questo
   è quanto dicono le regole; lo Sharpe sui soli giorni a mercato si scrive solo per capire.
6. **Sharpe**: senza tasso senza rischio; 252 giorni; SPY tenuto con lo stesso metodo, senza costi.
7. **Guadagno medio per giro e giri in guadagno**: sul guadagno netto del giro (rapporto delle chiusure aggiustate meno il costo del giro).
8. **Registro delle varianti**: `varianti.csv` in prova_002, in sola aggiunta; ogni esecuzione di ogni variante si registra (anche se fallisce).
9. **Anni 2020-2024 a parte**: esame sugli stessi giorni, a parte, solo come misura.
10. **Senza costi**: lo scrivo accanto, solo informativo, non è una variante in più.
