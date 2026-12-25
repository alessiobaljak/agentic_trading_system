# Prova 187 bis: i 20 gemelli di testo più vicini, di qualunque settore (4 versioni)
Regole scritte il 25/12/2026, **dopo** aver visto la copertura della 187 e **prima** di qualunque rendimento: la 187 si è fermata ai controlli (`RISULTATI.md`), nessun segnale messo accanto a un prezzo.
Vale tutto `REGOLE.md` con le letture di `AMBIGUITA.md`, tranne i punti qui sotto.

## Cosa cambia, e perché
1. **Testi**: `ricerca/dati/bilanci2/pezzo_*.parquet`, estrazione rifatta (`ricerca/estrai_voci.py`). La prima scambiava i rimandi per titoli (11 voci sbagliate su 50).
2. **Gemelli**: per ogni società, all'ultima seduta del mese, le **20 società più simili** dell'universo del mese (coseno più alto, a pari merito il numero di società più basso), **di qualunque settore**. Niente soglia del 2%, niente filtro sul settore, niente minimo di 5 in lista. È la forma dello studio originale, che tiene tutti i vicini. 20 è circa quanti ne dà in media il 2% delle coppie su un migliaio di società: scelto per questo, non provato altri numeri.
   Il motivo: con una quota unica sulle coppie i gemelli si ammucchiano in pochi gruppi (banche, farmaceutiche) e due società su tre restano senza (27% delle righe col segnale). Togliere lo stesso settore lascia le società note senza nessuno di sensato (5 liste su 20).
3. **Quarta colonna di V0**: al posto del numero di gemelli (ora sempre 20), la **somiglianza media** coi 20 (0 se manca il segnale). Il segnale manca se la società non ha testo o se meno di 5 gemelli hanno il dato quel giorno.
4. **Controllo 3**: le stesse 20 società, con Intel e Nike al posto di Alphabet e Facebook (non legate a una società: difetto dichiarato del legame). Almeno 15 liste sensate su 20, stessa definizione.
5. **Controllo 4**: quota dei gemelli con lo stesso codice a due cifre, almeno 3 volte il caso.
6. **Controllo 2**: 50 documenti con seme **1872** (non quelli usati per correggere l'estrazione), letti da `dati/bilanci_testi`; almeno 45 giusti.

Restano uguali: le 4 versioni (V0 fissata, V1, V2, V3), le basi (176 V2; momento del settore a due cifre), le spese, le soglie di copertura (70% e 60%), l'esame, le cinque condizioni della V0, i rimescolati, il periodo chiuso, la fine al 31/12/2024.

## Una cosa da riportare in più
Con i gemelli di qualunque settore il segnale può essere solo il momento del settore. Si riporta la correlazione per rango fra il segnale e la media del settore a due cifre, e per V0 la stessa versione con le 4 colonne calcolate sul settore (**misura accanto, non una versione: non può passare e non sostituisce la V0**).

## Stima (non misura)
V0: +1 punto l'anno sopra la V2, probabilità di passare 0,10. Una mensile sopra SPY e base con discesa non peggiore: 0,12.
