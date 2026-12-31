# Prova 258: letture scelte prima di ogni rendimento (30 dicembre 2026, 21:31 UTC)
Nessuna cambia la domanda. REGOLE.md risulta salvata e senza modifiche (`git status`, senza leggere la storia).

## Modello e dati
1. **Modello di un periodo**: notti = giorni diversi di `insieme.leggi("sviluppo")` prima dell'inizio del periodo; si allena su quelle con giorno <= gt[-6] e rendimento noto. Stesse righe, stesso ordine, stessi 25 dati, stesso bersaglio e parametri.
2. **Modelli uguali non si rifanno**: il modello che parte dal giorno s per il gruppo di semi G è uno solo, qualunque versione lo usi (l'originale di un anno usa quello del 1° gennaio; V1 usa quelli di gennaio e luglio). Per G2-G5 l'originale è il modello del 1° gennaio scritto dal codice nuovo (i controlli 2 e 3 dimostrano che è lo stesso calcolo). L'originale G1 nel conto è la colonna `V2` salvata.
3. **Controllo 3**: si fa su tutti i sette primi trimestri 2018-2024, non su uno solo, contro i modelli annuali salvati.
4. **Controllo 4**: «almeno 5 sedute» = fra l'ultima notte usata e il primo giorno del periodo ci sono almeno 5 sedute del calendario dello SPY (l'ultima usata esclusa, il primo giorno escluso).
5. **Dati scritti dopo la 176** (barre a volume zero da buttare, `rettifiche.correggi`, README del 25 e 28 dicembre): non si applicano ai dati d'ingresso né alla tavola, perché le regole dicono «tutto il resto è identico» e i controlli 1 e 2 chiedono di rifare la tavola salvata. Si conta, come informazione, quante posizioni scelte cadono su un giorno a volume zero.

## Conto
6. **31/12/2024**: la notte del 31/12/2024 finisce il 2/1/2025 (rendimento assente nei dati di sviluppo): il giorno si toglie dal conto di tutte le serie e dello SPY. L'ultima notte contata parte il 30/12/2024.
7. **Base fissa**: `conto()` usa posizioni sempre su 10.000 $ e i rendimenti si compongono (come nella 176 e 193). Si tiene, le regole nominano quel codice.
8. **Contanti**: come `conto()` a leva 1, il buono del Tesoro sulla metà del conto (l'altra metà è nei titoli comprati); il ricavato dei corti non rende.
9. **SPY del confronto**: rendimento totale di Yahoo (`dati/SPY.csv`, colonna Adj Close), come chiede il README dal 30 dicembre; da chiusura a chiusura, stessi giorni della strategia. Accanto, come informazione, lo SPY di Alpaca (`p172_sviluppo`, `spy_cc`).
10. **Dove sta ogni costo di `stock/README.md`**: commissione Alpaca 0 (niente da contare); commissione d'asta 0,0043 $ per azione per lato (`con_commissione` di 193, rifatta in `conto.py` con l'uguaglianza controllata); tassa SEC `Q.SEC` = 0,0000206 sul valore della posizione, una volta (ogni posizione ha una vendita); tassa FINRA 0,000166 $ per azione, massimo 8,30 $, una vendita per posizione (`conto.py`); scarto 0,01% per lato (`EXTRA`, `2*EXTRA` sul valore; accanto 0,02%); prestito 3% l'anno su 360 giorni di calendario sui venduti (`Q.PRESTITO`; accanto, solo informazione, zero); titoli non facili da prestare: mai venduti (`giu = -1` nella tavola); dividendi: dentro il rendimento della notte rettificato (comprato incassa, venduto paga); adesioni volontarie 100 $: non capitano (in mano solo di notte, nessuna scelta da esercitare); debito 6,75%: non c'è (comprati 50% del conto); margine dei corti: a leva 1 (25% sui comprati su 50%, al più 100% sui venduti su 50%) il minimo resta sotto il conto di 10.000 $; contanti: punto 8.
11. **Commissione d'asta e FINRA in dollari**: su azioni intere (`q` del conto).

## Lettura
12. **Condizioni 1, 2, 3a, 3b, 7**: «rende l'anno» = composto `(1+x).prod() ** (252/giorni) - 1`; discesa come `riga()` di 176. Condizione 2: discesa di V0 >= discesa dell'originale meno 1 punto.
13. **Condizione 3c**: serie = media dei cinque gruppi di (V0 - originale) giorno per giorno; t = media / radice(varianza lunga a 20 ritardi / n) (`esame.varianza_lunga`). Accanto il t semplice.
14. **Condizione 4**: primo numero `confronto_spy.probabilita_di_battere_lo_spy` di `esame(V0, confronto=SPY, contanti=, sharpe_versioni=[V0,V1,V2], n_versioni=3)`; secondo la serie V0 - SPY con `esame(..., sharpe_versioni=` le tre differenze, `n_versioni=3)`, probabilità con lo sconto.
15. **Condizione 5**: punteggio a caso uniforme per riga (`default_rng(258)`, 100 giri) al posto di `V2`, poi `pulita` e conto identici (anche la scelta del prezzo peggiore segue il punteggio a caso). Si contano i giri con rendimento annuo >= V0.
16. **Condizione 6**: `giudizio(esame(...))`; guadagno composto oltre gli interessi contato in due modi (composto di x - contanti; composto di x meno composto dei contanti): un anno è in perdita se lo è in uno dei due.
17. **Condizione 7**: si tolgono i giorni con anno 2020 o 2021 da tutte e due le serie (G1) e si confronta l'annuo composto del resto.
18. **Nomi diversi**: per giorno, quanti dei titoli scelti dalla V0 G1 (con il loro lato) non sono scelti dall'originale G1.
