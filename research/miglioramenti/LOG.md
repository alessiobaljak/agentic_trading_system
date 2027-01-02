# Registro di strategy-improver (voci aperte e ultime 10; il resto in ARCHIVE.md)

Il miglioramento delle strategie già in corso (paper e demo). I passi su G1 fino all'8 novembre 2026 li ha fatti la sessione
principale e stanno nel diario di `research/programma7/MIGLIORARE_G1.md`.

## Voci aperte
- G1: il ribilancio del 9 novembre, la prima misura vera dei minimi di Binance sul demo a 1.000 USDT (voce 8 del piano).

## Ultime voci
- 8 novembre 2026: agente creato (richiesta del proprietario dell'8 novembre).
- 12 novembre 2026: voce 13, scritte le regole della prova 152 (research/programma7/NOVANTESIMA.md), 3 varianti, da committare; nessun calcolo.
- 12 novembre 2026: voce 12 misurata (lato venduto 2026 -13,4: prezzo -20,4, funding +9,4; piccole -14,5, 10 giornate peggiori -19,7): difetto concentrato; `research/programma7/misure_g1/voce12_rapporto.md`; nessuna variante.
- 13 novembre 2026: voce 9 misurata (scarto del demo = sotto il minimo + monete mancanti; demo meno paper 9-13 nov -0,23, tutto funding; ricalcolo 8-11 nov: funding di novembre assente dal pannello, corretto con la stima, ricerca -4,28% contro paper -2,08%, ancora lontano): `research/programma7/misure_g1/voce9_rapporto.md`; nessuna variante.
- 13 novembre 2026: voce 11 misurata (demo meno paper: 8 nov +0,84 per un caso, JCTUSDT +303% sotto il minimo del demo; 9-13 nov -0,22, tutto funding; il paper a regime sopravvaluta di ~0,045 punti al giorno): `research/programma7/misure_g1/voce11_rapporto.md`; nessuna variante.
- 13 novembre 2026: voce 10 misurata (il «30 ott» è l'etichetta della tabella; la differenza vera è nella finestra del 29: paper +4,40 contro ricerca +2,75, TRX al 34,7%; altre finestre entro 0,14; causa non chiusa, mancano i prezzi per moneta del paper e del demo): `research/programma7/misure_g1/voce10_rapporto.md`; nessuna variante.
- 14 novembre 2026: voce 12, regole scritte, non calcolate (prova 156, `research/programma7/NOVANTAQUATTRESIMA.md`: uscita dal lato venduto per 3 o 7 ribilanci dopo +20% in un giorno, esame con 4 anni su 5 meglio di G1); da committare e far verificare.
- 15 novembre 2026: voce nuova (leva più alta), regole scritte, non calcolate (prova 158, research/programma7/NOVANTASEIESIMA.md, varianti ×1,5 e ×2 con lo stop del conto vero); da committare e far verificare.
- 23 novembre 2026: voce 12 misurata (G1 dopo crollo Bitcoin, 26 eventi: venduto +2,6 a 7 giorni, comprato -2,8, nessun effetto netto; research/programma7/misure_g1/voce12_rimbalzi.md).
- 2026-11-25 misura F5 pesi (P36/180): max moneta 44,9% in settimana, somma max 397%; vedi misure_g1/f5_peso_massimo.md
- 5 dicembre 2026: prova 173 (idea del proprietario, volatilità a bersaglio di G1, 20 giorni, bersaglio 25% e 20%): non passa (probabilità 0,68 e 0,65; Sharpe 1,88 e 1,86 contro 1,98 di G1; discesa −27,8% e −25,7% contro −30,1%); research/programma7/RISULTATI_G1_VOL_BERSAGLIO.md; da committare.
- 6 dicembre 2026: prova 178 (richiesta del proprietario: esposizione dinamica 200/300/400% per G1 e F5, strategia separata), regole scritte, non calcolate (research/programma7/CENTOSETTANTOTTESIMA.md: livello dal funding atteso + freno sulla discesa del conto, 4 serie); da committare e far verificare.
- 7 dicembre 2026: richiesta del proprietario sulle perdite di G1 e F5: misurate (research/programma7/misure_g1/PERDITE_G1_F5.md: B 64% e D 27% delle perdite di G1, funding e spese 0%; moneta venduta che corre 35-42%); regole della prova 179 scritte, non calcolate (research/programma7/CENTOSETTANTANOVESIMA.md, 3 varianti); da committare.
- 15 dicembre 2026: piano di F5 scritto (research/programma7/MIGLIORARE_F5.md, 7 voci); voce 1 misurata (paper F5 +15,63% contro ricerca 200% +17,41% in 5 settimane 26 ott-30 nov; spese paper 0,084 contro 0,208 punti: A19 non si vede; la differenza è nel prezzo; research/miglioramenti/misure_f5/f5_paper_contro_ricerca.csv); nessuna variante; voce 1 da rileggere dopo il lunedì 21 dicembre.
- 15 dicembre 2026: voce 3 misurata (sviluppo 2021-2024, F5 300% contro F5 neutra x1,5: discesa -38,5% contro -27,1%, 2 stop evitati, composto -8%; misure_f5/voce3_settimane_stop.py); nessuna variante scritta.
- 30 dicembre 2026: prova 338 calcolata (F5 con la tendenza, vendute che salgono passate a Bitcoin ed Ether, 3 varianti): non passa nessuna (Sharpe 2,21 / 1,94 / 2,15 contro 2,29 di F5TB e 2,46 di F5TL; discesa più profonda); `research/programma7/RISULTATI_TRECENTOTRENTOTTESIMA.md`. Da mettere nel registro e committare.
- 31 dicembre 2026: P74 misurata (dati freschi): 302 decisioni, 300 entro 25 minuti, le 2 tardi sono prime accensioni, 0 decisioni con dati vecchi su 430 letture, costo zero; buco silenzioso: funding non scaricato = segnale 0 (mai visto) in bot/portafoglio/f5.py; research/miglioramenti/misure_f5/dati_freschi.py; nessuna variante (la 340 non si usa).
- 1 gennaio 2027: voce 6 di G1 misurata in avanti: dal 23 ottobre G1 +13,78% e G11 +13,95%; G11 paga +55% di costi (0,75 punti) e incassa 0,72 punti di funding in più; differenza giorno per giorno t -0,08 (57 intervalli); G1 neutra -2,76 punti su G1 (t -0,76), discesa -10,5% contro -7,3%; non distinguibili, nessuna variante (la 349 non si usa); research/miglioramenti/misure_g1/g1_g11_g1n_avanti.py.
- 2 gennaio 2027: prova 381 (freno alla leva che cresce dentro la settimana, F5 e F5 con tendenza e tetto 50%), regole scritte, non calcolate (research/programma7/TRECENTOTTANTUNESIMA.md); da committare, riga nel registro e verifica.
- 2 gennaio 2027: prova 381 calcolata sul 2021-2024: A e B passano i sei punti su F5 e F5TB (C solo su F5); si manda al revisore (research/programma7/risultati_trecentottantunesima/tabella.txt); niente paper.
