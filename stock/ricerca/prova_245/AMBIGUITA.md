# Prova 245: ambiguità chiuse e costi (scritte il 2026-12-30 17:53 UTC, prima di ogni rendimento; i gruppi erano già stati costruiti con le stesse letture, già nel codice di gruppi.py)

## Letture scelte
1. Elenco dei fondi: `simboli_noti()` non ha quasi i fondi di NYSE Arca e Cboe (l'elenco in casa è di NYSE, Nasdaq, AMEX). Si usa l'elenco intero di Alpaca (attivi e non attivi, anche ARCA e BATS), sola lettura. Fondo = nome da fondo quotato o fondo d'oro/metalli; fuori le note (ETN), azioni, privilegiate. I chiusi senza nome in Alpaca restano fuori (quanti: non verificabile).
2. Leva e inversi: riconosciuti dal nome (`universo.py`); controllo sulla volatilità dentro i gruppi, prima dei rendimenti.
3. Finestra di un anno: le 252 sedute che finiscono l'ultimo giorno di borsa dell'anno. Il fondo deve avere barra in almeno 240 di esse, con barre nelle prime 5 e nelle ultime 5. Controvalore = volume grezzo x prezzo medio grezzo.
4. Gruppi: coppie in ordine di correlazione; dalla coppia più alta non ancora assegnata si aggiunge ogni volta il fondo libero con la correlazione minima più alta, finché resta >= 0,98; con meno di 3 il gruppo non si forma. Doppioni della stessa serie (simbolo rinominato) tolti.
5. Barre a volume zero buttate. Un buco di 20 o più sedute spezza la serie (simbolo riusato): dopo il buco il fondo non conta fino alla formazione successiva.
6. Scarto: log del prezzo meno media dei log degli altri, calcolato come somma progressiva delle differenze di rendimento (identico a gruppo fisso, senza salti se un fondo chiude o manca un giorno: ultimo prezzo). Mediana: 20 sedute prima (t esclusa). Variabilità: deviazione standard dello scarto (mediana già tolta) nelle 60 sedute prima (almeno 40 valori). Il segnale chiede una barra vera del fondo in t. Prezzo = chiusura della barra «all». Si applica `rettifiche.correggi`.
7. Un gruppo vale per i segnali dell'anno dopo; la coppia aperta a dicembre si chiude con il suo gruppo.
8. «Il più scambiato del gruppo»: controvalore mediano più alto nelle 252 sedute di formazione fra gli altri fondi (se il rimasto indietro è lui, il secondo).
9. «Più lontano»: scarto più negativo (in valore, non in multipli della variabilità).
10. Al massimo 2 coppie aperte; il posto di una coppia che esce all'apertura è libero per un'entrata alla stessa apertura. Non si riapre lo stesso fondo se la sua coppia non esce in quell'apertura.
11. Uscita: prima chiusura, dal giorno d'entrata, con scarto >= 0; ordine all'apertura dopo; al più tardi apertura di t+6 (cinque sedute t+1..t+5).
12. Aste: scambio più grande con codice O o Q (`scarica_aste.scegli`). Se in t+1 manca l'asta di una delle due gambe, la coppia non si apre (ordine d'asta non eseguito) e si conta. In uscita senza asta si riprova all'apertura dopo; se il fondo non ha più barre si chiude all'ultima chiusura con 0,05%.
13. Azioni intere per tutte e due le gambe (gli ordini d'asta non ammettono frazioni): 25% del conto della sera prima / chiusura grezza della sera prima, arrotondato in giù; con zero azioni la coppia non si apre.
14. «aste 0 di scarto più 0,0043 $ ... e accanto (nel criterio) 0,05% per lato»: nel criterio i fondi con controvalore mediano sotto 10 milioni pagano 0,05% per lato oltre alla commissione; la versione senza si riporta a parte, fuori dal criterio.
15. «Sopra il 100% SPY»: il 100% del conto sta sempre nello SPY (rendimento totale Yahoo), le coppie si aggiungono.
16. Corto «difficile»: se il fondo da vendere è oggi attivo e Alpaca non lo dà facile da prestare, la coppia non si apre; per i chiusi non c'è il segno (si tiene). È il segno di oggi, non del giorno.
17. Segnale rimescolato: l'elenco dei segnali veri di V1 (giorno, gruppo, ordine), il fondo estratto a caso fra tutti quelli del gruppo; stesse regole di posti e uscita (con lo scarto del fondo estratto); seme 245. «Passa il punto 1» = rendimento sopra lo SPY e discesa non peggiore.
18. Punto 1: rendimento composto 2017-2024 e discesa più grande del conto contro lo SPY degli stessi giorni.
19. V3: tutti i fondi del gruppo hanno titoli esteri (elenco in `esteri.csv`, deciso dal nome, scritto prima dei rendimenti); i fondi mondiali contano come esteri.
20. Dividendi: il rendimento di una gamba viene dai prezzi d'asta grezzi moltiplicati per il fattore corretto/grezzo delle barre (dividendi e frazionamenti di Alpaca).

## Dove sta ogni costo di stock/README.md (file `motore.py`)
| Voce | Dove |
|---|---|
| Commissione Alpaca 0 | nessuna voce |
| Tassa SEC 20,60 $ per milione venduto | `costi()`, ogni vendita, tutti gli anni |
| Tassa FINRA 0,000166 $ per azione venduta, max 8,30 | `costi()` |
| Aste 0 di scarto, più 0,0043 $ per azione per lato | `costi()` |
| 0,05% per lato sotto 10 milioni (regole) | `costi()` |
| Scarto 0,02% sullo SPY | una volta, all'acquisto iniziale |
| Prestito 3% sui corti (360 giorni, a giorni di calendario) | `simula()`, voce prestito |
| Dividendi (incassati e pagati) | fattore corretto/grezzo nelle gambe; SPY totale |
| Debito 6,75% su 360 giorni sui lunghi oltre il 100%, corti non compensano | `simula()`, voce debito; accanto il compensato |
| Margini (lunghi fondi 30%; corti 5 $ o 30% / 2,50 $ o 100%) | `simula()`, controllo a ogni chiusura, chiusura forzata |
| Corti difficili | punto 16 |
| Interessi sui contanti | esame con `contanti=` |
