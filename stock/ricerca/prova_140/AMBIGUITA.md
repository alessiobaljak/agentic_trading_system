# Prova 140: letture delle regole, chiuse PRIMA di V1, D1 e D2 (22 dicembre 2026)
Prima di questo file si e' calcolato solo il riferimento (la 13 con l'universo vecchio: torna uguale) e si sono confrontati volumi, chiusure e
controvalori fra le societa' della 134 e le barre mensili vecchie. Nessun rendimento di portafoglio con l'universo completo.

1. **Si aggiunge, non si sostituisce.** I titoli dell'universo vecchio restano con le loro barre (quelle della 13, senza pulizie nuove) e la loro
   classifica mensile. V1 = candidati vecchi + candidati aggiunti; poi le 500 con piu' dollari, chiusura almeno 5 $. Con zero aggiunti V1 = riferimento.
2. **Che cosa e' «aggiunto».** Un mese di una societa' della 134 (scelta vera) e' gia' coperto se, sotto uno dei suoi simboli (o un nome successivo con lo stesso CUSIP: SQ e XYZ),
   la barra mensile
   vecchia di quel mese ha volume uguale entro il 2%, oppure chiusura entro lo 0,5%, oppure controvalore entro il 3%. Coperto anche se sotto quel simbolo almeno il 60% delle rese
   giornaliere del mese (almeno 8 giorni mossi) e' identico (CENN 2021, rettifica diversa: unico doppione trovato). Altrimenti il mese e' un
   candidato aggiunto. Due societa' sullo stesso simbolo restano due colonne («SIMBOLO~numero»); la serie si spezza dopo oltre 10 giorni di borsa
   senza scambi (regola della 134).
3. **Classifica degli aggiunti.** Dalle barre giornaliere (rettificate «all») del mese: controvalore = somma di volume x prezzo medio, chiusura =
   l'ultima del mese, almeno 5 $. E' la stessa grandezza della barra mensile vecchia (rapporto mediano 1,000; fra 1° e 99° percentile 0,987-1,011).
4. **Barre degli aggiunti e trappole 36 e seguenti.** 2016-2024: le barre Alpaca della 134 gia' pulite (`prova_134/dati/pulito.pkl`: volume zero,
   simboli di collaudo, serie doppie, scorpori registrati come raggruppamenti, fattori non applicati o a rovescio). Periodo chiuso: barre nuove
   2016 - 11/12/2026 pulite con lo stesso programma (`prova_134/pulizia.py`, importato, che scrive solo qui). La pulizia tocca solo gli aggiunti:
   i titoli vecchi restano identici alla 13. Quanto pesano le correzioni si riporta come scomposizione, non come variante.
5. **Fondi fra gli aggiunti.** Vale il filtro della 134 (`sc.esclusa` sui nomi); per gli aggiunti senza nome si chiede il nome ad Alpaca uno per uno
   e si applica lo stesso filtro.
   Controllo a occhio di tutti i nomi aggiunti (`nomi.py`): tolti a mano due ETN senza nome (UWTI, DWTI), tre ETF nati dopo il 2024 su un simbolo
   riusato (DRAM, ETH, SSPC) e un simbolo di collaudo (ZZK).
6. **Uscite e ancora quotate (D1, D2).** Ancora quotata: la serie della stessa societa' ha scambi fra il 27/11/2026 e l'11/12/2026 (barre
   dell'estensione, stesso simbolo o il suo successore). Altrimenti uscita. D1 = vecchi + aggiunti uscite; D2 = vecchi + aggiunti ancora quotate.
7. **Estensione 2025-2026.** Barre mensili non rettificate di tutti i simboli di 1-4 lettere, dell'elenco della 134, dell'elenco Alpaca di oggi e delle
   operazioni societarie 2025-2026; asof di oggi per tutti, e per i simboli noti anche 2024-12-31, 2025-06-30, 2026-06-30. Soglia 200 milioni nel mese,
   come la 134. Serve solo per i mesi da dicembre 2024 a novembre 2026 (quelli che decidono l'universo 2025-2026).
8. **Sharpe oltre i contanti e conto.** La serie della 13 e' gia' oltre i contanti: conto = serie + contanti (come `chiuso_gruppo1`). SPY: chiusura su
   chiusura meno i contanti, sugli stessi giorni. Sviluppo: i 2036 giorni della 13 (dal 28 novembre 2016 al 2024). «Rendimento positivo»: annuo sul conto e oltre i
   contanti entrambi sopra zero.
9. **Quanto viene dai titoli aggiunti**: somma dei rendimenti delle posizioni su colonne aggiunte (al netto dei loro costi), accanto alla differenza
   V1 meno riferimento.
10. **Costi**: la tabella d'asta della 13 non si rimisura.

## Controllo dei titoli aggiunti (prima dei rendimenti di portafoglio)
* Quota di posti dell'universo presa da simboli che NON sono nell'elenco comune: 13,4% (2016), 11,7%, 8,2%, 6,6%, 6,9%, 6,7%, 6,4%, 5,6%,
  3,5% (2024): vicina alla misura scritta nelle regole (13,6 ... 3,9). A questi si aggiungono i simboli che l'elenco ha ma per un'altra societa'
  (simbolo riusato: PARA, STI, GRUB, CZR, S, ANDV, WP, AABA...): da 1,7% (2016) a 0,2% (2024).
* Periodo chiuso: quota di posti presa dagli aggiunti fuori elenco 2,7% (2025) e 1,8% (2026). Il controllo dei doppioni ha trovato SQ/XYZ (chiuso
  nel punto 2 prima dei rendimenti); le altre coppie nello stesso mese sono fusioni in corso, con due titoli diversi che si muovono insieme.
* Doppioni: `doppioni.py` (stesso mese) e `doppioni_tutti.py` (tutta la storia, `risultati/doppioni_storia_*.csv`). Le altre somiglianze sono
  storie che l'elenco vecchio ha solo da una data in poi: non stanno mai nell'universo nello stesso mese.
