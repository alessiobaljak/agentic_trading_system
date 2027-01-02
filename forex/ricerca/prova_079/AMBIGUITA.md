# Prova 079: ambiguità chiuse prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 11:29 UTC, prima di scaricare le merci e prima di ogni calcolo. Regole salvate: `forex/ricerca/prova_079/REGOLE.md` (commit 67ec8200). Per ciascuna si prende la lettura più ovvia e più prudente.

## Letture
1. **Quinto giorno feriale**: si contano tutti i giorni da lunedì a venerdì del mese, feste comprese (anche il 1° gennaio), come dice la parentesi delle regole.
2. **11:00 di New York e prezzo**: si usa l'apertura del primo minuto dalle 11:00 in poi. Si apre solo se quel minuto è entro le 11:05; altrimenti alle 11:00 del giorno feriale dopo (e così via). Si chiude al primo minuto dalle 11:00 in poi, qualunque sia il ritardo; se dopo non ci sono prezzi, all'ultimo prima. Quando il verso si gira, chiusura e apertura seguono ciascuna la sua regola.
3. **Chiusura finale**: il 31 dicembre 2024 alle 11:00 di New York, come le altre.
4. **Un terzo del conto**: il conto al momento dell'apertura, con le posizioni già aperte valutate al prezzo di quell'istante; prima si contano le chiusure di quell'istante, poi le aperture, tutte sullo stesso conto. Le posizioni che restano non si ribilanciano.
5. **Deviazione standard**: quella campionaria delle 60 variazioni fino a m compreso (non si toglie la media dal numeratore). Per il primo mese (dicembre 2015) sono le variazioni da gennaio 2011, quindi serve anche il prezzo di dicembre 2010.
6. **Oro**: chiusura del giorno di scambio (ultimo minuto prima delle 17:00 di New York, lunedì-venerdì, solo giorni con almeno 60 minuti), media per mese di calendario; dal 2010 al 2024 da HistData, con `scarica.ora_vera`, salvato solo in `forex/ricerca/dati/p079/` (non nella cartella comune).
7. **Merci**: ogni riga della tabella è una merce; il suo valore è la somma dei codici della riga. Merce senza valore = peso zero. I pesi si fanno sulla somma delle merci della tabella.
8. **Mese mancante di una serie**: si riempie con il precedente (variazione zero in quel mese, poi il salto nel mese dopo).
9. **Indice della paura (C)**: media dei valori giornalieri presenti nel mese; si scambia se la media di m è strettamente sopra la mediana delle 60 medie fino a m compreso. Negli altri mesi le posizioni si chiudono al quinto giorno feriale alle 11:00.
10. **B**: le 6 valute ordinate per z; 3 comprate e 3 vendute contro dollaro.
11. **Incroci**: fra le sei valute le 48 coppie hanno solo AUDCAD, AUDNZD, NZDCAD. Verso = segno di (z della prima valuta meno z della seconda).
12. **Coppie da sole**: 1 volta il conto; per la probabilità si contano tutte le 9 coppie provate (6 col dollaro e 3 incroci), versione A.
13. **Spese doppie**: lettura principale, differenza (commissione compresa) e scarto doppi, interessi invariati (la scheda del mercato dice «la differenza fra i prezzi doppia»). Accanto anche con il margine sugli interessi doppio.
14. **Latte e platino**: valore 2014 dei codici 04 e 7110, e del totale delle esportazioni, dalla stessa fonte, solo per Nuova Zelanda e Sudafrica; quanto pesano rispetto al paniere della tabella e al totale.
15. **Interessi**: sul valore in dollari della posizione in quella sera (unità per prezzo per cambio), una notte per ogni giorno di `calendario()` fra l'apertura e la chiusura (le notti del 25 dicembre e del 1° gennaio non si contano, come nella scheda).
16. **Perdita dentro il giorno**: conto minuto per minuto (prezzi di chiusura del minuto) contro il conto delle 17:00 del giorno prima.

## Dove sta ogni spesa della scheda del mercato
| Voce | Dove |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora | `spese.differenza` all'istante dell'acquisto (apertura per chi compra, chiusura per chi vende), in `prova.py` |
| Allargamento fra le 16:55 e le 17:00 | dentro `spese.differenza` |
| Commissione 0,007% a giro, mai triplicata | dentro `spese.differenza` |
| Per 3 entro 5 minuti da dato forte o riunione | argomento `forti` di `spese.differenza` e scarto per 3, in `prova.py`: orari fissi della scheda più `banche_centrali.csv` |
| Scarto di ogni ordine a mercato | `spese.scarto`, su apertura e chiusura |
| Interessi della notte, margine 2% (rand, peso) e 0,75% (altre) in tutti e due i versi | `spese.notte` |
| Notte tripla mercoledì, giovedì per USDCAD | dentro `spese.notte` |
| Guadagno in dollari al cambio del momento | `dati.guadagno` per le chiusure, cambio della sera per le posizioni aperte |
| Lira turca, Singapore | non toccano queste coppie |
| Interessi sui contanti fermi | non contati |
