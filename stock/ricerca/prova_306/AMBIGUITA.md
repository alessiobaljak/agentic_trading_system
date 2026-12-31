# Prova 306, ambiguità chiuse prima di ogni rendimento (31 dicembre 2026, ore 17:35 UTC)

Il conteggio delle banche (fatto prima, `conteggio.py`): 139, 152, 156, 153, 147, 148, 141, 133, 129 nelle formazioni 2016-2024. La soglia di 120 c'è.

1. **Universo**: serie di `barre_complete.parquet`, società con `attacca_serie()`, settore dai bilanci trimestrali in casa (`dati/conti/`) con un deposito precedente alla formazione. Una serie per società (la più scambiata). Prezzo grezzo e mediana degli scambi dalle 20 sedute PRIMA del giorno di formazione (la chiusura del giorno non si conosce all'ordine), almeno 15 presenti e presente l'ultima.
2. **Anno fiscale t**: l'ultimo chiuso con un bilancio annuale (10-K, 10-KT, 10-K/A) depositato prima del giorno di formazione; fine anno non oltre 15 mesi prima della formazione.
3. **Primo valore depositato**: per ogni fine anno vale il primo bilancio annuale che la porta come anno corrente.
4. **Crescita a tre anni**: prodotto di tre variazioni annue, ognuna calcolata dentro il proprio bilancio (anno corrente e anno prima, stessa voce). Il bilancio non riporta t−3, quindi la «concatenazione» è la regola normale. La voce si sceglie bilancio per bilancio: la prima dell'elenco che ha tutti e due i valori (anno prima: fine 350-380 giorni prima). Se manca, la banca salta l'anno.
5. **Riserva FDIC**: «la voce manca» = la banca non ha il segnale di V1. Scatta se manca a più del 30% delle banche in un anno.
6. **Scelta**: le 30 con la crescita più bassa e le 30 con la più alta fra le banche col segnale (servono almeno 60); parità risolte col numero SEC. V3 compra le stesse 30 di V1 e vende KRE.
7. **Quote**: valore del conto alla chiusura di formazione diviso 30 per posto; comprati con frazioni, venduti a quote intere (per difetto, al prezzo grezzo); posizione più cara della quota = non aperta. Fra due formazioni non si ribilancia. Chi resta in elenco paga le spese solo sulla differenza.
8. **Spese, dove stanno** (`prova.py`): commissioni 0; tassa SEC 20,60 $ per milione venduto; tassa FINRA 0,000166 $ per azione venduta (massimo 8,30 $ per ordine); registro 0,000003 $ per azione; 0,0043 $ per azione per lato; scarto 0 (asta); prestito dei corti 3% l'anno su 360, ogni giorno di calendario, sul valore dei corti; debito 6,75% su 360 sui comprati oltre il valore del conto, senza compenso dal ricavato dei corti; dividendi dentro i prezzi corretti (chi è venduto li paga); margine controllato ogni giorno con chiusura forzata. L'adesione da 100 $ non c'entra (nessuna operazione volontaria).
9. **Interessi sui contanti**: la strategia non ne riceve (il conto Alpaca non paga sul ricavato dei corti e i comprati occupano tutto il conto). L'esame toglie comunque i contanti, come scritto.
10. **Difficili da prestare**: il segno storico non c'è (l'elenco di Alpaca è quello di oggi: usarlo guarderebbe il futuro). Non si scarta nessuno; 3% a tutti; accanto lo zero.
11. **Inizio e SPY**: primo acquisto alla chiusura del 1° aprile 2016, stessa cosa per lo SPY (nota della sessione). SPY con dividendi da `dati/SPY.csv` (Yahoo), senza spese.
12. **Prezzo d'asta**: asta di chiusura ufficiale di Alpaca nei giorni di formazione; se manca o dista oltre il 5% dalla chiusura della barra, si usa la barra (si conta).
13. **Uscita dalla borsa**: la serie finisce, oppure ha un buco di oltre 20 sedute: si esce all'ultimo prezzo, con le spese, e il posto resta in contanti fino alla formazione dopo.
14. **Prezzi**: `o_a`, `c_a` passati a `correggi()`.
15. **Segnale rimescolato**: 100 giri, seme 306; in ogni formazione le crescite di V1 scambiate a caso fra le banche col segnale.

Aggiunte prima di ogni rendimento (31 dicembre 2026, ore 17:50 UTC). Nessuna riserva FDIC: il segnale di V1 manca al massimo al 18,7% delle banche (2016).
16. **Tetto del 200%**: le quote si calcolano sul 99,9% del conto, così con le spese dell'apertura non si supera il 200%.
17. **Margine**: se il conto scende sotto il minimo, tutte le posizioni si riducono insieme, alla chiusura, fino al minimo (25% comprati, 30% KRE comprato o venduto e corti da 5 $ in su o 5 $ a quota; sotto 5 $ il più alto fra 2,50 $ a quota e il 100%).
18. **Voce `NotesReceivableNet`**: in alcune banche è una parte piccola dei prestiti (crescite finte, fino a 45 volte). Si applica come è scritta; si conta quante posizioni scelte ne dipendono e si segnala.
