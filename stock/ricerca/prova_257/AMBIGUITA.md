# Prova 257: ambiguità chiuse prima di ogni rendimento

Ora di scrittura: 30 dicembre 2026, 21:29 UTC. A quest'ora non è stato calcolato nessun rendimento e non è stata contata nessuna società col segnale.
Per ogni punto è presa la lettura più ovvia. Il file di regole non è toccato.

## Controlli di partenza
* `conta.py` in questa cartella non è letto né usato.
* La storia di git non è letta (vincolo dell'incarico): che le regole siano state salvate in git prima del calcolo non è verificato da me.
  `git status` non segnala come non salvato `REGOLE.md` (segnala solo `conta.py`).
* Le regole non citano risultati di altre prove (solo nomi) né del 2025-2026.

## Dove sta ogni costo di `stock/README.md`
| Costo | Dove è nel calcolo (`prova.py`) |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | su ogni vendita (anche l'apertura di un corto), stesso valore per tutti gli anni |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ per ordine | su ogni vendita |
| Aste 0,0043 $ per azione per lato | su ogni ordine (copre anche i 0,000003 $ del registro degli scambi) |
| Scarto 0,05% paniere, 0,02% SPY e IWM | per lato sul controvalore scambiato (le regole lo vogliono anche in asta) |
| Prestito 3% l'anno | ogni giorno di calendario sul valore dei corti, diviso 360; accanto 0% e 25% solo come informazione |
| Dividendi | prezzi corretti di tipo «all» (paniere) e AdjClose di Yahoo (SPY, IWM): il comprato li incassa, il venduto li paga |
| Adesione volontaria 100 $ | zero: la prova non aderisce a nessuna operazione volontaria |
| Debito 6,75% l'anno (su 360) | ogni giorno sulla parte dei lunghi oltre il 100% del conto; il ricavato dei corti non lo riduce; accanto, solo come informazione, compensato |
| Margine dei corti | ogni giorno alla chiusura: da 5 $ il più alto fra 5 $ a quota e 30%, sotto 5 $ fra 2,50 $ e 100%, fondi lunghi 30%; sotto il minimo si riducono in proporzione tutte le posizioni alla chiusura di quel giorno |
| Interessi sulla cassa ferma e sul ricavato dei corti | nessuno |
| Base 10.000 $, quote intere allo scoperto | numero di azioni per difetto; i fondi lunghi a frazioni |

## Universo e segnale
1. T = ultimo giorno di borsa del mese. Segnali da fine gennaio 2016 a fine novembre 2024 usati per gli ordini (quello di fine dicembre 2024 si eseguirebbe nel 2025: contato, non usato).
2. «10-Q o 10-K»: solo questi due moduli, niente correzioni (/A) né moduli di transizione. «Data di deposito» = campo `filed`. Si prende il modulo col periodo più recente fra quelli depositati entro il giorno di borsa prima di T.
3. Cassa: valore al giorno di chiusura del periodo, dallo stesso modulo. Se manca la voce di cassa o il flusso, la società non è valutabile (non dà segnale) ma resta nell'universo dei nomi a caso.
4. Investimenti a breve: la prima voce presente fra le tre, nello stesso modulo e alla stessa data; altrimenti 0.
5. Flusso 12 mesi: nel 10-K è il flusso dell'anno; nel 10-Q è anno intero (dall'ultimo 10-K depositato, periodo che finisce dove comincia l'anno in corso, con 40 giorni di tolleranza) + cumulato di quest'anno − cumulato dell'anno prima (colonna di confronto dello stesso 10-Q). Si usa la voce totale, se manca quella «ContinuingOperations».
6. Azioni per il valore di borsa: dall'ultimo modulo, nell'ordine `EntityCommonStockSharesOutstanding`, `CommonStockSharesOutstanding`, media base, media base e diluita, media diluita. Se fra il periodo e T il rapporto fra prezzo grezzo e corretto cambia di oltre il 30% (frazionamento), il numero si riporta alla scala di T.
7. Prezzo almeno 5 $ e valore di borsa: chiusura grezza di T. Controvalore: mediana di chiusura grezza × volume sui 20 giorni di borsa fino a T, con almeno 15 barre (gennaio 2016 ha 19 giorni e le barre partono dal 2016).
8. Settore `sic` dell'ultimo modulo. `sic` mancante: la società resta.
9. Fondi: oltre al settore, si escludono i simboli di un elenco mio di fondi e i nomi che contengono ETF, ETN, Fund, iShares, SPDR, ProShares, Direxion; fuori anche diritti, unità, warrant e privilegiate.
10. Una società una volta sola: per numero SEC si tiene la serie con il controvalore mediano più alto a T (vale per FB e META e per le classi di azioni). Il valore di borsa usa il prezzo di quella serie.
11. Legame società-serie con `attacca()` al giorno T. Le società senza serie di prezzi legata restano fuori (limite, misurato nel rapporto).
12. Prezzi: barre di Alpaca già in casa; quelle mancanti chieste a gruppi di 100 con la richiesta normale (senza `asof`, come il legame e i file in casa). `correggi()` sulle corrette; volume zero buttato. Un buco di oltre 10 giorni di borsa vale come uscita.
13. Ordine delle candidate a pari autonomia: per numero SEC.
14. V2: autonomia sotto 24 mesi, le più corte fino a 50 nomi, 0,6% a nome. V3: stessa scelta della V1, 2% a nome.

## Ordini e conto
15. Il numero di azioni si decide la sera di T (quota × conto alla chiusura di T ÷ chiusura grezza di T, per difetto); si esegue all'apertura grezza del giorno dopo. Il prezzo alto può dare zero azioni: nome non aperto, la sua parte resta vuota.
16. Ogni mese si scambia solo la differenza fra la posizione che c'è e quella voluta.
17. IWM = valore del paniere davvero aperto, SPY = 100% del conto − IWM (in V3: paniere pieno 50% dà IWM 50% e SPY 50%), sul conto all'apertura.
18. Nome senza apertura il giorno del ricambio: se è nuovo non si apre; se c'è già e va chiuso, si chiude all'ultimo prezzo disponibile. Uscita dalla borsa nel mese: chiusura all'ultima chiusura, niente rimpiazzo fino al mese dopo.
19. Partenza: 10.000 $ all'apertura del 4 gennaio 2016. Ultimo giorno: 31 dicembre 2024, valutato alla chiusura senza liquidare.
20. SPY di confronto: rendimento totale di Yahoo sugli stessi giorni (il primo giorno dall'apertura alla chiusura), senza spese.

## Lettura
21. Condizione 1: rendimento composto totale sopra lo SPY e discesa peggiore non superiore, sui rendimenti pieni (interessi compresi).
22. Condizione 2: primo numero = `probabilita_di_battere_lo_spy` di `esame(strategia, spy, contanti=...)`; secondo = `esame(strategia − spy, sharpe_versioni = gli Sharpe delle tre serie differenza, n_versioni=3)`, probabilità con lo sconto. Alla differenza non si tolgono i contanti (si annullano).
23. Condizione 3: nei 100 giri si prende a caso, ogni mese, lo stesso numero di nomi scelti dalla V1 quel mese, da tutto l'universo (anche quelli col segnale); seme 257.
24. Condizione 4: `giudizio(esame(strategia, spy, contanti=..., sharpe_versioni=tre, n_versioni=3))`; accanto t e probabilità con i giorni efficaci limitati ai giorni veri, e gli anni col composto della strategia meno il composto dei contanti.

## Aggiunta del 30 dicembre 2026, 22:05 UTC (sempre prima di ogni rendimento)
25. Il punto 8 era sbagliato: le 22 società senza `sic` nell'universo sono tutte società di credito quotate (fondi chiusi, per esempio Ares Capital), che le regole escludono. Ora chi non ha `sic` è escluso (`dati.py`, universo e conteggio rifatti).
26. Il controllo a mano è fallito (`CONTROLLO_MANO.md`): la prova si ferma qui. Cambiare l'elenco delle voci degli investimenti cambierebbe le regole scritte: non è una lettura che spetta a chi esegue.

## Seconda ripresa, 30 dicembre 2026, 22:07 UTC (dopo la correzione del dato nelle regole, sempre prima di ogni rendimento)
27. `REGOLE.md`, sezione «Correzione del dato», risulta salvata in git (`git status` non la segnala). Sostituisce i punti 4 e 26.
28. «La voce c'è» = c'è un valore (anche zero) nello stesso bilancio, alla data di chiusura, in dollari. Si prende il più alto delle sei a breve; senza nessuna, il più alto delle due senza divisione.
29. Numero di azioni: da `azioni_frontespizio.parquet`, ultima data fra quelle depositate entro il giorno di borsa prima di T (senza data di deposito: data di almeno 75 giorni prima di T), non più vecchia di 250 giorni; dove manca, dalle voci di `dati/conti/` dello stesso bilancio, nell'ordine del punto 6.
30. Controllo dei 20 casi: presi dal paniere V1 nuovo, un bilancio una volta, esclusi i 10 bilanci già visti. «Sbagliato» = autonomia vera da 12 mesi in su con i soldi scritti nel bilancio (cassa e titoli negoziabili) e il flusso vero.
31. Società col segnale senza prezzi: a ogni fine mese, fra i bilanci validi (non finanziari, con `sic`, autonomia sotto 12 mesi), quelle senza nessuna serie legata con un prezzo quel giorno. Senza prezzo non si sa se avrebbero passato i filtri di prezzo e valore.

## Blocco, 30 dicembre 2026 (nessun rendimento calcolato)
32. Un comando che ritoccava e lanciava lo script per leggere il bilancio di Flex (caso 9) è stato fermato dal controllo delle aree (messaggio: «[aree] bloccato: «or» e' dell'area «crypto»»). Secondo l'incarico il passo non è stato rifatto per altra strada: il caso 9 resta non letto e nessun rendimento è stato calcolato.
33. `conto.py` è scritto e provato solo su prezzi inventati. Si ferma da solo se manca `CONTROLLO_SUPERATO.txt`.

## Terza ripresa, 31 dicembre 2026, circa 08:00 UTC (nessun rendimento calcolato)
34. Letto il bilancio di Flex (`controllo_flex.py`, `controllo20_flex.txt`). Il punto 32 è superato.
35. «Flusso vero» del punto 30 = il flusso che la società ha in realtà, non la sola riga operativa quando gli incassi dei suoi crediti sono scritti fra gli investimenti (le regole: «la società in realtà ha 12 mesi o più di autonomia»).
    Flex è sbagliato: 3 su 20, la prova si ferma. È una lettura scelta da chi esegue dopo aver visto il documento (nessun rendimento visto); l'altra lettura darebbe 2 su 20 (`CONTROLLO_MANO_20.md`).
36. La tabella dei costi in alto nomina `prova.py`: il file del calcolo è `conto.py`. Le voci sono lì (scarto, aste, tasse SEC e FINRA, prestito 3% con 0% e 25% accanto, debito 6,75%, margine); non lanciato sui dati veri.
