# Prova 325: ambiguità chiuse prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 03:37 UTC, dopo il solo conteggio delle società e dei settori (`segnale.py`), prima di qualunque rendimento.

## Segnale e universo
1. Ricavi: basi comuni `dati/conti/` (Revenues, le due voci «RevenueFromContractWithCustomer», SalesRevenueNet), solo dollari, solo moduli 10-K e 10-Q (anche corretti). Chi usa solo altre voci (per esempio SalesRevenueGoodsNet) resta fuori: non si è scaricato altro.
2. Voce: si prova nell'ordine scritto al punto 1 e si prende la prima che dà tutti gli otto trimestri positivi. Mai voci mescolate.
3. «Depositato»: accettato dalla SEC entro le 16:00 del giorno di borsa prima dello scambio. Se un numero è stato corretto, vale l'ultimo depositato a quella data.
4. «Due anni fiscali completi già depositati»: gli ultimi due anni consecutivi (chiusure distanti 11-13 mesi), l'ultimo chiuso da non più di 470 giorni.
5. I primi tre trimestri: valori di tre mesi che finiscono 9, 6 e 3 mesi prima della chiusura dell'anno (un mese di tolleranza). Quarto = anno meno i primi tre.
6. Trimestre in corso: giorni passati dall'ultima chiusura di anno depositata, sull'anno di 365,25 giorni, divisi in quattro.
7. Settore: ultimo codice depositato a quella data. Senza codice: fuori.
8. Fondi e titoli non ordinari: fuori chi nel nome Alpaca ha ETF, ETN, ProShares, iShares, SPDR, Direxion, Index Fund, Preferred, Warrant, Unit, Depositary, ADR, ADS. I depositi 10-Q tengono fuori quasi tutte le estere.
9. Una classe per società: quella con gli scambi più alti. Mediana a 63 sedute con zero nei giorni senza barre; chiusura non corretta almeno 5 $ il giorno prima. Barre a volume zero buttate. Serve anche una barra il giorno dello scambio.
10. Società dal numero SEC attraverso `legame_tutte.parquet` e `attacca_serie`. Chi ha cambiato numero SEC (riorganizzazioni) perde la storia fino a due anni nuovi.
11. Pari indice: ordine di simbolo.
12. Inizio: le barre partono dal 2016, servono 63 sedute, il primo scambio è il 2 maggio 2016. Il 2016 è di otto mesi. SPY sugli stessi giorni.

## Conto
13. Prezzo di scambio: chiusura della barra giornaliera del primo giorno del mese (non sempre è quella d'asta).
14. Rendimenti dalle chiusure corrette di Alpaca dopo `correggi()`: dividendi dentro (i lunghi li incassano, i corti li pagano), reinvestiti nel titolo. SPY: Yahoo, prezzo corretto.
15. Ogni mese tutte le posizioni tornano al peso scritto, sul valore del conto a quella chiusura.
16. Regola SEC 201: se il titolo è sceso almeno del 10% quel giorno o il giorno prima, il corto non si apre e non si aumenta (si può ridurre o tenere). Nessun sostituto.
17. Corti a quote intere (numero di azioni = quota diviso il prezzo non corretto, arrotondato per difetto), anche lo SPY di V2. Chi costa più della quota non si apre e non si sostituisce. Lunghi a frazioni.
18. Titolo senza più prezzi: si chiude all'ultimo prezzo (con le spese) e i soldi restano fermi fino al mese dopo.
19. Interessi sui contanti. Il conto a mente delle regole conta 1-2 punti: per V1 e V2 vuol dire interessi su tutto il conto, ricavato dei corti compreso nel saldo: contanti = conto più valore dei corti meno valore dei lunghi, se positivi, al tasso dei buoni a 3 mesi (`contanti.py`). Alpaca però non paga il ricavato dei corti: accanto, come informazione, la versione prudente (solo conto meno lunghi). Se cambia l'esito si scrive in cima.
20. Non si è fatta la chiusura finale a fine 2024: le posizioni restano valutate.

## Dove sta ogni costo di `stock/README.md` (`conto.py`)
| Voce | Dove |
|---|---|
| Commissione Alpaca | zero, nessun addebito |
| Tassa SEC 20,60 $ per milione venduto | `scambia()`, sulle vendite |
| Tassa FINRA 0,000166 $ per azione venduta, al massimo 8,30 $ | `scambia()` |
| 0,0043 $ per azione per lato | `scambia()` (`PER_AZIONE`) |
| Scarto 0,02% (100 più scambiate e SPY), 0,05% le altre, per lato | `scambia()` |
| Prestito 3% l'anno sul valore vero dei corti (anche SPY) | ciclo giornaliero, giorni di calendario su 360 |
| Prestito 0%, 15%; senza i titoli oggi non facili | solo informazione (`--info`) |
| Dividendi | nei prezzi corretti (punto 14) |
| Adesione a operazioni volontarie 100 $ | non si aderisce a nessuna: zero |
| Debito oltre il 100% al 6,75% su 360, senza compensare col ricavato dei corti | ciclo giornaliero: lunghi meno conto, se positivo |
| Margine minimo e chiusura forzata | ciclo giornaliero: lunghi 25%, corti 30% o 5 $ a quota (sotto 5 $: 100% o 2,50 $), SPY venduto 30% |
| Tetto del 200% di notte | le tre versioni aprono al massimo al 180%; si riporta il massimo visto fra un mese e l'altro |
