# Prova 224: apertura del 2025-2026, scelte scritte il 31 dicembre 2026 alle 00:44 UTC, prima di ogni rendimento del conto insieme

Apertura decisa dal proprietario (`ricerca/aperture.json`, voce 224). Regola: `REGOLE_224.md`, sezione 8. Versione A, più U (serve alla condizione), la migliore da sola del 2016-2024 (la regola sul VIX) e lo SPY. B e C non si calcolano.

Già visto a questo punto: tutto il 2016-2024 (`RISULTATI_224.md`); il 2025-2026 di alcune strategie da sole, incontrato leggendo `ricerca/CHIUSO_TUTTE.md` (in particolare la 153). Nessun rendimento 2025-2026 di A o di U. Nessun dato scaricato per questa apertura.

## Scelte
1. **Codice**: `apertura_224.py` importa `calcolo_224.py` e `posizioni.py` senza modificarli. Cambiano la data di fine e i file letti.
2. **File**: `ricerca/dati/p224/`. Fino al 31/12/2024 le righe sono quelle degli originali, copiate come testo. Dal 2025 quelle dei file del periodo chiuso già scaricati dalle singole prove (Yahoo, Cboe e FRED, fino all'11/12/2026): `chiuso_gb_alias/SPY`, `chiuso_g1_yahoo_{QQQ,IEF,VIX,VIX3M}`,
   `p6c_yahoo_{TLT,GLD,DBC,UUP}`, `chiuso_gb_alias/p50_cboe_VIX9D`, `p6c_fred_{DFF,DTB3}`, `chiuso_gb_alias/p56_*`. Per la 116: `prova_116/dati/DIX_raw.csv` e, solo per il calendario, `prova_116/dati_chiuso/`.
   I prezzi corretti nuovi si moltiplicano per il rapporto al 31/12/2024 (distante da 1 meno di 0,0000002): i rendimenti del 2025-2026 sono quelli del file nuovo.
3. **Primo e ultimo giorno**: il conto parte con 10.000 $ dall'ingresso alla chiusura del 31/12/2024 e si calcola dal 2/1/2025 al **30/11/2026**. Le posizioni si costruiscono con i dati fino all'11/12/2026, così le finestre a cavallo di fine novembre (vigilia del Ringraziamento della 20) ci sono.
   Il moltiplicatore usa il passato come storia. SPY negli stessi giorni, senza spese.
4. **Dividendi**: sono dentro i prezzi corretti di Yahoo; fra gennaio 2025 e novembre 2026 ci sono 7 stacchi di SPY e 7 di QQQ, 22 di IEF e TLT, 1 di DBC e UUP, nessuno di GLD: non ne manca nessuno nel conto degli attesi. I tre dividendi che mancano ad Alpaca non pesano (Alpaca dà solo date).
5. **Indice corretto dopo la pubblicazione** (56): si usa la serie di oggi (file del periodo chiuso, scaricato il 17/12/2026), come ha fatto la prova 56 nel suo 2025-2026. Non è il dato com'era allora, e la 56 è bocciata per questo. Non si toglie e non si sostituisce (la quota è fissata). Le righe dei pesi fino al 2024 restano quelle salvate (ricalcolate: 0 diverse su 469).
6. **DIX e GEX** (116): file del 20/12/2026; non si sa se il fornitore corregga il passato.
7. **Contanti**: DTB3 con la formula di `contanti.py`. Debito, spese, prestito, tetto, quote: invariati.
8. **Sharpe della condizione 3**: oltre i contanti, sul periodo 2/1/2025-30/11/2026, soglia = metà di quello di A sul 2016-2024 (1,103: soglia 0,55). «Più dello SPY» e «più di U» = rendimento annuo composto; discesa massima contata dal valore iniziale.
9. **Controlli**: (a) con la fine al 31/12/2024 i file prolungati devono rifare identiche le serie salvate; (b) con le posizioni costruite fino all'11/12/2026 si riporta lo scarto sul 2016-2024; differenze sono attese solo a fine dicembre 2024, perché nel calcolo originale le finestre a cavallo dell'anno (vigilia di Natale della 20) venivano scartate per mancanza di dati, mentre nella realtà la strategia le ha avute;
   (c) ogni strategia da sola, posizioni ricostruite contro la sua serie del 2025-2026 salvata (correlazione almeno 0,998 e scarto annuo entro 0,5 punti, come nella sezione 2). Il conto insieme si calcola una volta sola (il programma rifiuta la seconda).

## Esito dei controlli (31 dicembre, 00:46 UTC, ancora prima di A e U sul 2025-2026)
* (a) Fine al 31/12/2024: A, U, VIX e SPY identiche alle salvate (scarto massimo 1e-16, 2.182 giorni).
* (b) Posizioni dai file prolungati: differiscono solo 10 giorni di A e U, dal 17 al 31/12/2024, scarto massimo 0,95 punti di A il 18/12/2024; diverse solo le posizioni della 20 (dal 18/12). È la finestra di Natale attesa. Annuo 2016-2024 di A 20,70% invece di 20,84%, discesa uguale. SPY e VIX identiche.
* (c) **Non fatto come scritto.** `apertura_224 posizioni` si ferma (la funzione di parità cerca ordini della 56 di dicembre 2026 nel calendario tagliato); la correzione di una riga è stata fermata dal blocco delle aree (`[aree]`, sul comando con `sed`) e non è stata rifatta in altro modo.
  Controllo sostituto, in sola lettura: ogni strategia da sola dal motore del conto (spese e contanti del conto, non quelli della sua prova) contro la serie salvata 2025-2026, 479 giorni: correlazione 0,9996 o più per 20, 35, 50, 56, 61, 96, 116, 153, VIX; 0,9951 per la 88.
  La 60 (rendimenti da apertura ad apertura) con la formula della sezione di parità: correlazione 1,000, quote uguali entro 0,000013. Nessun giorno con scarto sopra 0,5% fra le prime dieci. La soglia dello scarto annuo non è applicabile con spese diverse: 20 +3,1 punti, 35 +3,8, 61 -3,5, 88 -1,0, le altre entro 0,9 (60: -0,5).
