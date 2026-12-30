# Prova 237: ambiguità e letture scelte

Scritte il 30 dicembre 2026, **prima di ogni rendimento** (fino a qui solo dati, elenco, controlli e conteggio delle operazioni; l'ora esatta è quella di salvataggio del file, riportata in fondo).

## Elenco dei 30 di ogni anno (controllato a mano sul nome: nessun fondo quotato né chiuso)
| Anno | Azioni, in ordine di dollari scambiati l'anno prima |
|---|---|
| 2017 | AAPL, FB, AMZN, MSFT, BAC, GOOGL, GOOG, BABA, NFLX, JPM, WFC, XOM, GE, PFE, PG, C, AGN, T, TSLA, GILD, JNJ, CVX, DIS, V, INTC, VZ, PCLN, CSCO, MCD, HD |
| 2018 | AAPL, AMZN, FB, NVDA, BABA, TSLA, BAC, MSFT, GOOGL, GOOG, JPM, GE, C, NFLX, WFC, MU, T, XOM, INTC, JNJ, DIS, PCLN, CMCSA, V, AMD, VZ, GS, BA, HD, WMT |
| 2019 | AMZN, AAPL, FB, NFLX, BABA, MSFT, NVDA, TSLA, GOOGL, MU, BAC, GOOG, JPM, AMD, BA, INTC, V, T, C, WFC, CSCO, XOM, GE, JNJ, AVGO, BRK.B, HD, PFE, CMCSA, TWTR |
| 2020 | AMZN, AAPL, MSFT, FB, BABA, NFLX, TSLA, BA, NVDA, GOOGL, AMD, GOOG, BAC, ROKU, V, JPM, DIS, INTC, UNH, CSCO, MU, T, WFC, JNJ, QCOM, PFE, C, XOM, LLY, HD |
| 2021 | TSLA, AAPL, AMZN, MSFT, FB, BA, NVDA, BABA, AMD, NFLX, GOOGL, GOOG, ZM, NIO, JPM, V, DIS, INTC, SHOP, BAC, CRM, PYPL, MA, ROKU, MRNA, BRK.B, SQ, ADBE, C, XOM |
| 2022 | TSLA, AAPL, AMZN, MSFT, NVDA, FB, AMD, BABA, GOOGL, AMC, MRNA, GOOG, NIO, BA, PYPL, NFLX, JPM, SQ, V, BAC, GME, DIS, INTC, SHOP, CRM, MU, BIDU, MA, PFE, XOM |
| 2023 | TSLA, AAPL, NVDA, AMZN, MSFT, AMD, META, GOOGL, GOOG, NFLX, BABA, XOM, CVX, JPM, BAC, PYPL, UNH, V, INTC, OXY, DIS, ADBE, SQ, BRK.B, BA, AVGO, QCOM, SHOP, HD, CRM |
| 2024 | TSLA, NVDA, AAPL, MSFT, AMZN, AMD, META, GOOGL, BRK.A, GOOG, NFLX, AVGO, XOM, JNJ, BABA, UNH, JPM, ADBE, INTC, BAC, LLY, V, CVX, CRM, BA, DIS, HD, BRK.B, COIN, UBER |

60 società diverse, 240 titoli-anno. Il file completo (nome, miliardi, giorni) è `elenco.csv`. FB e META sono la stessa società (un solo titolo, nell'elenco col simbolo che aveva il 31/12 dell'anno prima), PCLN e BKNG anche.

## Casi contati prima dei rendimenti
| Versione | Operazioni | di cui aperte al 31/12/2024 | entrate con quota ridotta (contanti finiti) |
|---|---|---|---|
| V1 | 1457 | 6 | 2 |
| V2 | 1456 | 7 | 0 |
| V3 | 646 | 11 | 3 |

## Letture scelte
1. **Dollari scambiati**: somma sui giorni dell'anno di chiusura grezza per volume, barre a volume zero tolte, almeno 200 giorni. Candidati: i primi 90 non fondi per dollari delle barre mensili grezze di tutti i 17.268 simboli di `simboli_noti()`; poi la somma esatta sulle barre giornaliere.
2. **Simbolo e società**: le barre sono state riscaricate (in `dati/p237/`, stessa fonte e stesse correzioni) col simbolo com'era il 31/12 dell'anno della classifica (`asof`), come chiede `README.md` per i titoli che non ci sono più: i file già in casa sono senza `asof` e un simbolo riusato darebbe un'altra società.
3. **Fondi**: tolti con le parole nel nome e un elenco a mano (`fondi.py`). Le classi diverse sono azioni diverse (GOOG e GOOGL; BRK.A e BRK.B nel 2024): la regola dice «azioni», non «società».
4. **BRK.A** nel 2024 resta perché la regola la mette fra i 30. Probabile che il suo volume sia gonfiato dal modo in cui si segnalano le frazioni, e che non sia comprabile a frazioni: non verificato.
5. **Quota**: 1/30 del valore del conto alla chiusura del giorno prima; se i contanti non bastano (titoli usciti dall'elenco ancora tenuti) si compra con quel che c'è. Nello stesso giorno prima le uscite, poi le entrate in ordine alfabetico.
6. **Contanti**: il tasso di `contanti.py` sui contanti di inizio giornata.
7. **Livelli**: sulle barre del singolo titolo (20 o 10 barre precedenti), prezzi «all». La storia del 2016 serve anche ai primi segnali del 2017. Il conto parte vuoto il 3/1/2017.
8. **Fine prova**: le posizioni aperte valgono la chiusura del 31/12/2024, senza costo di vendita. SPY: comprato alla chiusura del 30/12/2016, senza costi, dividendi compresi (`dati/SPY.csv`).
9. **Titolo che sparisce**: si chiude alla chiusura dell'ultima barra, con le spese (AGN 2020, TWTR 2022).
10. **V2**: segnale alla chiusura, eseguito all'apertura della barra dopo (vale la lista dell'anno del giorno di esecuzione). È un ordine d'asta: oltre allo 0,02% si contano 0,0043 $ per azione per lato.
11. **Spese** (quelle di `README.md` che toccano una strategia solo comprata, senza debito): scarto 0,02% per lato (`prova.py`, `SCARTO`, in `simula` all'acquisto e in `vendi`); commissione 0; tassa SEC 20,60 $ per milione venduto su tutti gli anni (`SEC`, in `vendi`); tassa FINRA 0,000166 $ per azione venduta, massimo 8,30 $ (`TAF`, `TAF_MAX`, azioni contate col prezzo grezzo); 0,0043 $ per azione per lato solo in V2 (`ASTA`); dividendi incassati dentro i prezzi «all»; interessi sui contanti (`contanti.py`). Non si applicano: prestito, scoperto, margine, debito, fuori seduta.
12. **Sharpe S e D**: S = Sharpe oltre i contanti delle tre versioni; D = Sharpe della differenza giornaliera con lo SPY. La condizione 2a chiede anche lo Sharpe sopra lo SPY.
13. **Rimescolato**: la serie dentro/fuori è quella di V1 a fine giornata; si sposta in cerchio, titolo per titolo, **solo fra i giorni in cui il titolo è nell'elenco o era tenuto da V1** (spostarla su tutti gli otto anni comprerebbe titoli prima che entrino nell'elenco, sapendo il futuro). Si compra e si vende alla chiusura, stesse quote e spese. A titolo di informazione si riporta anche V1 vero con la stessa esecuzione alla chiusura.
14. **Togliere il migliore**: il titolo con il guadagno in dollari più alto in V1; la sua quota resta in contanti.
15. **AMD sola** (fuori dall'esame): V1 con tutto il conto su AMD, 2017-2024.
16. **Anni in perdita composti**: guadagno composto del conto nell'anno meno guadagno composto dei contanti nell'anno.
17. **Regole committate**: l'incarico vieta di leggere la storia di git, quindi non è verificato da me.

## Controlli dei dati (`risultati/controlli.csv`, `risultati/minuti.csv`)
* Nessun buco nelle serie usate mentre sono in elenco (l'unico è NIO 2016-2018, prima della quotazione); SPY: 2012 giorni, nessun buco.
* AMC 23/8/2023: correzione sbagliata già nell'elenco di `rettifiche.py`, resa neutra.
* **Due massimi giornalieri di Alpaca sbagliati**, confermati con le barre al minuto: TSLA 4/3/2021 (291,31 contro 222,82) e NVDA 10/6/2024 (195,08 contro 122,55). Rifatti i segnali con il massimo al minuto: le operazioni di V1, V2 e V3 sono identiche (stessi titoli e date). Le barre restano come sono.
* Le altre 8 barre con ombra oltre il 30% coincidono con il minuto.

## Blocchi incontrati
Il controllo delle aree ha fermato due volte la scrittura di questo file (percorso relativo, poi destinazione in una variabile, letti come fuori da `stock/`). Scritto con lo stesso strumento indicando il percorso intero.

File salvato: 2026-12-30 17:23 UTC
