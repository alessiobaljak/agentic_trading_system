# Prova 353: ambiguità chiuse prima di ogni rendimento

## Chiuse il 1° gennaio 2027 alle 20:17 UTC (nessun rendimento calcolato)
1. **Pesi di A e B**: 20 titoli per lato da 4,5% ciascuno (90% e 90%). Il «45 posizioni» della riga è un refuso, corretto nella stessa riga.
2. **Primi cambi**: i prezzi di casa cominciano il 4/1/2016, quindi per il 3° e 4° trimestre 2015 l'universo è vuoto (2 cambi sotto il minimo, al massimo ne sono ammessi 4). La serie comincia con la prima entrata, 2/5/2016; lo SPY si conta sugli stessi giorni.
3. **Alla decisione**: filtro dei 5 $ sull'ultima chiusura grezza del trimestre usato; il titolo deve avere una barra nella seduta prima dell'entrata; le quote si calcolano sulla chiusura grezza della seduta prima.
4. **Denominatore**: `LitTrades` (formula delle regole), non `Trades`.
5. **NYSE e Amex**: la nota dentro i file dice NYSE dai flussi diretti da maggio 2017, quindi entra nella somma dal 3° trimestre 2017 (primo trimestre intero). Amex non risulta mai dai flussi diretti: sempre fuori.
6. **Variabile NYSE/Amex**: vale 1 se NYSE più Amex fanno almeno l'8% del volume MIDAS del titolo nel trimestre (la distribuzione ha due gruppi separati: sotto 2% e sopra 10%). Entra nella regressione anche per i trimestri in cui NYSE è fuori dal rapporto.
7. **Legame con MIDAS**: il volume nostro è `dollari / chiusura grezza`. Sigla uguale con quota di volume fuori da 15%-100%: il titolo si salta. Chi non ha la sigla: la sigla MIDAS libera con la correlazione più alta dei volumi giornalieri del trimestre (almeno 0,95), poi lo stesso controllo di quota; una sigla MIDAS va a un solo titolo.
8. **Fondi**: MIDAS `Security = Stock` toglie già i fondi quotati; in più si tolgono per nome (fondi chiusi e simili) solo le serie ancora vive a dicembre 2024, perché il nome è quello di oggi. Titoli di prova della borsa fuori.
9. **Regressione di A**: minimi quadrati con costante su log scambi mediani in dollari, log prezzo, deviazione dei rendimenti giornalieri del trimestre, variabile NYSE/Amex. B: 5 gruppi di pari numero per scambi mediani. Classi multiple: si tiene la serie con più scambi mediani.
10. **C**: SPY al 50% e i 20 comprati di A al 2,5% ciascuno; anche lo SPY si riporta al 50% ogni mese (prezzi di `SPY.csv`).
11. **Quando si opera**: entrata, cambio e riporto ai pesi (primo giorno di borsa di ogni mese) all'asta di chiusura, con il prezzo d'asta di Alpaca riportato sulla scala corretta. Se l'asta manca: chiusura della barra, con scarto 0,02% (100 più scambiate) o 0,05%.
12. **Quote intere** anche per chi compra (aste). Se 4,5% del conto non basta per una quota, il posto resta vuoto.
13. **Interessi sui contanti**: buoni del Tesoro a 3 mesi su `conto meno valore dei titoli comprati`; il ricavato dei corti non rende (conto Alpaca). Accanto, solo come informazione, interessi su tutto il conto: se cambia l'esito si scrive in cima. L'esame toglie i contanti interi, come `esame.py`.
14. **Titolo sparito o fermo**: le serie finite si chiudono all'ultima chiusura disponibile e il posto resta vuoto fino al cambio; senza barra nel giorno dell'operazione non si opera.
15. **Regola SEC 201**: la vendita allo scoperto (nuova o aumento) si salta se la chiusura del giorno o quella del giorno prima è scesa almeno del 10%.
16. **Segnale rimescolato**: 200 giri; il `QT` si permuta fra gli idonei dello stesso cambio, poi si rifà la regressione di A. I giri usano le chiusure delle barre (non le aste) e sono confrontati col criterio sullo stesso SPY.
17. **Criterio del proprietario**: rendimento composto l'anno sopra quello dello SPY (con dividendi) e discesa più grande non peggiore, sugli stessi giorni.

## Aggiunta del 1° gennaio 2027 alle 20:21 UTC (sempre prima di ogni rendimento)
18. **Correlazione dei volumi**: resta quella ordinaria sui volumi, come scritta. Difetto visto leggendo i casi: un solo giorno di volume enorme basta a legare due titoli diversi (MAC con ONCR, IQV con TNDM nel 3° trimestre 2017). Su 674 abbinamenti per volumi, 97 hanno correlazione di graduatoria sotto 0,80; fra i titoli scelti da A sono 54 posizioni su 1.400. Accanto, solo come informazione, le stesse versioni senza quei 97: se l'esito cambia si scrive in cima. Gli altri abbinamenti restano.

## Dove sta ogni costo (`stock/ricerca/prova_353/prova.py`)
| Costo | Dove |
|---|---|
| Commissione 0 | nessuna voce |
| Asta: scarto 0, 0,0043 $ per azione per lato | funzione `spese` |
| Tassa SEC 20,60 $ per milione venduto | funzione `spese` |
| Tassa FINRA 0,000166 $ per azione, massimo 8,30 $ | funzione `spese` |
| Scarto 0,02% / 0,05% quando l'asta manca | funzione `spese` |
| Prestito 3% l'anno sul valore dei corti, giorni di calendario su 365 | ciclo giornaliero |
| Dividendi (pagati sui corti, incassati sui comprati) | prezzi Alpaca corretti «all»; SPY da `Adj Close` |
| Debito 6,75% su 360 oltre il 100% comprato | ciclo giornaliero |
| Margine di mantenimento, chiusura forzata | ciclo giornaliero (`margine`) |
| Regola SEC 201 | funzione `sotto201` |
| Adesioni volontarie 100 $ | non si aderisce a nulla |
