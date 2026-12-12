# Prova 8: verifica delle regole (scritta PRIMA del calcolo, 12 dicembre 2026)

Letti: `REGOLE.md` della prova 8, `prova_001/VERIFICA.md`, `prova_001/esame.py`, `dati_comuni.py`, `vault.py`. Nessun risultato di altre prove letto.

1. **Prezzo d'uscita.** Le regole dicono «uscita alla chiusura della barra delle 15:59 (≈ asta di chiusura)». La sessione principale indicava come scelta
   prudente la chiusura ufficiale (barra giornaliera 1Day di Alpaca). Le regole sono esplicite, quindi: **uscita principale = chiusura della barra delle 15:59**
   (come scritto); **accanto, per ogni variante, l'uscita sulla chiusura ufficiale** (barra 1Day, stesso aggiustamento «all» delle barre al minuto).
   Le varianti restano 3; l'uscita ufficiale è una seconda lettura dello stesso calcolo, non una variante nuova. Costi identici. Se i due modi danno esiti
   diversi nell'esame lo scrivo in cima al rapporto. Non so prima del calcolo se cambia l'esito: lo riporto in ogni caso.
2. **Barre mancanti.** «Barre mancanti nella finestra 09:30-10:00 o 15:00-16:00» letto alla lettera: se manca anche una sola delle 30 barre al minuto
   (09:30-09:59 o 15:30... cioè 15:00-15:59 e 09:30-09:59) il giorno si salta. Serve inoltre la barra delle 15:59 del giorno prima (chiusura di ieri):
   se manca, si salta. I giorni di mezza seduta cadono da soli (manca la finestra 15:00-16:00). Conto i giorni saltati e il motivo.
3. **Giorno dopo una mezza seduta o dopo un giorno saltato.** «Ieri» = giorno di borsa precedente presente nei dati. Se la sua barra delle 15:59 manca
   (mezza seduta) il giorno si salta (lettura letterale, 3 giorni l'anno circa). Se fra ieri e oggi ci sono più di 4 giorni di calendario si salta
   (buco nei dati). Il giorno dopo un giorno saltato per barre mancanti nella finestra, ma con la 15:59 presente, è tenuto (ieri è comunque il giorno
   di borsa precedente e ha la sua 15:59).
4. **Calendario.** Giorni di borsa = giorni con barre nella seduta 09:30-15:59 ora di New York (filtro orario sulla seduta normale; ore fuori seduta scartate).
5. **Segno zero** (S = 0 esattamente): nessuna operazione, rendimento 0.
6. **Variante 3**: mediana di |r1| dei 252 giorni validi precedenti (giorni della serie dei giorni validi, oggi escluso); soglia stretta (|r1| > mediana).
   I primi 252 giorni validi sono fuori dalla serie (la variante 3 comincia più tardi). Nei giorni sotto soglia il rendimento è 0 e il giorno resta nella
   serie (contanti a zero), come detto da «fuori da quella mezz'ora: contanti a zero».
7. **Serie dell'esame**: tutti i giorni validi 2016-2024 (rendimento zero nei giorni senza operazione, per la variante 3). Per le varianti 1 e 2 coincide con
   i giorni validi; per la 3 con i giorni validi dopo i primi 252. Il «numero di operazioni» si scrive a parte.
8. **Costi**: 0,02% entrata + 0,01% uscita + 0,00206% (sulla vendita: all'uscita se lungo, all'entrata se corto) = 0,03206% per operazione, uguale lungo
   e corto; tolto dal rendimento del giorno. Nessun prestito, nessun costo sul resto della giornata. Non si usa la tabella delle 100 azioni (c'è solo SPY).
9. **«SPY tenuto negli stessi giorni»**: confronto principale con lo SPY tenuto da chiusura a chiusura (barra 1Day aggiustata, rendimento sul giorno
   precedente di borsa) negli stessi giorni (come prova 1, voce 11: senza costi). Accanto, per capire, lo SPY tenuto solo nella mezz'ora 15:30-15:59.
   Il beta e l'alfa si calcolano contro lo SPY da chiusura a chiusura (regressione dei rendimenti giornalieri; t dell'alfa con ritardi di 20 giorni).
   Giorni dove manca il rendimento chiusura-chiusura dello SPY (giorno precedente assente) sono fuori dal confronto.
10. **Probabilità di battere lo SPY**: come prova 1 (`esame.py`: soglia = Sharpe dello SPY tenuto sugli stessi giorni, giorni efficaci dell'esame). Accanto
    la stessa probabilità sulla serie delle differenze giornaliere (strategia meno SPY). Il verdetto tecnico usa la prima (come prova 1).
11. **Passa** = nessun motivo di `esame.py` (netto positivo, tutti gli anni positivi, t robusto ≥ 3, probabilità ≥ 0,80) **e** Sharpe sopra lo SPY **e**
    probabilità di battere lo SPY ≥ 0,80 **e** beta in [-0,3; +0,3]. Anni: tutti, anche parziali (2016 parte dal primo giorno valido).
12. **Probabilità «con tutte le famiglie» (10)**: solo accanto. La funzione delle crypto richiede la dispersione V degli Sharpe di tutte le prove, che qui non
    leggo (non guardo altre prove). Chiuso così: sconto di Bailey e López de Prado con N = 10 e V = varianza degli Sharpe giornalieri delle 3 varianti di
    questa prova. È una stima, non ufficiale, scritta come tale.
13. **Dati**: barre al minuto SPY e barre 1Day, adjustment «all», feed sip (valori già fissati in `dati_comuni.barre_alpaca`), a blocchi di 3 mesi dal
    2016-01-01 al 2024-12-31 (la funzione taglia già al 31 dicembre 2024). Controlli: barre per giorno, giorni con ore fuori seduta soltanto,
    salti di r1 sopra il 5%, differenza fra chiusura 15:59 e chiusura ufficiale (se oltre 0,5% in più di pochi giorni lo segnalo).
14. **Seme**: nessuna parte casuale. **Commit**: quello del file (scritto nel registro delle varianti).

Nessuna ambiguità qui sopra cambia le regole; quella del punto 1 può cambiare l'esito e per questo si calcolano e si riportano tutte e due le uscite.
