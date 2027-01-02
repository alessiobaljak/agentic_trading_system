# Prova 074: ambiguità chiuse prima di ogni rendimento

Scritto il 2 gennaio 2027, alle 10:56 UTC (regole: commit 188c3d24). Nessuna cambia la domanda. In ogni caso vale la lettura più ovvia e più prudente.

## Letture
1. **Ore**: le 8:00, 10:00 e 15:00 di Tokyo del giorno T sono le 23:00 UTC di T-1, le 01:00 e le 06:00 UTC di T.
2. **Giorni di scambio di una coppia**: quelli di `dati.giorni` (lun-ven, almeno 60 minuti presenti). "Già finiti prima delle 8:00 di Tokyo di T" = data del giorno di scambio non oltre T-1. Il riferimento è il penultimo. Se la coppia ha un buco di giorni, il riferimento resta il penultimo giorno valido presente (i casi vecchi si contano).
3. **Chiusura**: ultimo minuto del giorno di scambio che non comincia fra le 16:55 e le 16:59 di New York; mezzo = prezzo x (1 + differenza/2) con `spese.differenza` com'è (commissione compresa).
4. **Sigma**: 20 rendimenti fra 21 chiusure consecutive, l'ultima è il riferimento. Solo dati 2016-2024: i primi segnali arrivano a fine gennaio 2016.
5. **Prezzo di adesso**: l'ultimo minuto cominciato fra le 22:54 e le 22:59 UTC.
6. **Entrata**: apertura del primo minuto fra le 23:00 e le 23:05 UTC compresi. **Uscita**: apertura del primo minuto dalle 01:00 UTC (B: 06:00). Le uscite slittate (oltre 5 minuti) si contano a parte.
7. **Numero di segnali del controllo 2**: si contano i segnali (crollo vero), e accanto le operazioni (segnale con entrata trovata).
8. **Conto**: il rendimento di ogni operazione è 0,5 x (guadagno in frazione, convertito in dollari con il cambio all'entrata e all'uscita); i rendimenti delle operazioni dello stesso giorno si sommano e il conto si compone di giorno in giorno. Cambio: ultimo prezzo di vendita noto a quell'istante (apertura del minuto) della coppia col dollaro.
9. **"Prima delle spese"**: uscita / entrata - 1 sui prezzi di vendita, senza differenza, scarto e interessi (convertito in dollari). Accanto, sul prezzo di mezzo, perché la differenza delle 8:00 è più larga di quella delle 10:00.
10. **Coppie di controllo e coppia da sola**: tutte le 48 con la stessa regola; da sole con quota 1 volta il conto (`forex/README.md`), probabilità contando 48.
11. **Differenza doppia**: 2 x `spese.differenza` all'entrata. **Per 3 solo sull'entrata**: `spese.differenza(forti=True)` (commissione non triplicata) e scarto dell'entrata per 3.
12. **Ore forti**: le 8:00 e le 10:00 di Tokyo non sono nella lista. Le 15:00 di Tokyo (versione B) sono le 7:00 di Londra d'estate: dal 2020 lì lo scarto dell'uscita va per 3 (`forex/README.md`). La differenza si paga una sola volta, all'entrata. Si controllano anche le riunioni di `forex/ricerca/banche_centrali.csv`: se una cade entro 5 minuti da entrata o uscita si applica il per 3 e si scrive quante volte.
13. **Feste giapponesi**: non c'è un calendario nei dati; elenco scritto a mano nel programma (feste nazionali più 2-3 gennaio e 31 dicembre), non verificato. "Giorno dopo una festa" = primo giorno lun-ven, non festivo, il cui giorno lun-ven precedente è festivo. La mattina della festa stessa si riporta a parte. Solo informativo.
14. **Perdita dentro la mattina**: per ogni mattina, minuto per minuto, somma sulle posizioni aperte di 0,5 x (minimo del minuto meno lo scarto, sul prezzo pagato, - 1); un minuto mancante tiene l'ultimo valore noto. Riferita al conto a inizio mattina.
15. **Giorno della serie**: giorno di scambio dell'uscita; se non è in `dati.calendario()` va al giorno dopo.

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove nel calcolo |
|---|---|
| Differenza fra acquisto e vendita (tabella per ora) | `spese.differenza` all'ora dell'entrata, moltiplica il prezzo pagato |
| Fascia 16:55-17:00 di New York | già dentro `spese.differenza`; entrate e uscite non ci cadono (solo le chiusure la escludono) |
| Commissione 0,007% a giro | già dentro `spese.differenza` |
| Scarto di ogni ordine a mercato | `spese.scarto` all'entrata e all'uscita |
| Notizie forti per 3 | letture 11 e 12 |
| Interessi della notte (notte tripla, margini, lira) | `spese.notte` per ogni giorno di scambio attraversato da un'uscita slittata; lira: conto con 20 punti in più se si vendono lire di notte |
| Guadagno in dollari | lettura 8 |
| Protezione, obiettivo, ordini in attesa | non ci sono |
