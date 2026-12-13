# Prova 30: verifica delle regole (13 dicembre 2026, PRIMA di calcolare)

Ho letto `REGOLE.md` e `griglia.py` (commit 3e71c65: il log di git per questa cartella è bloccato dal controllo dell'area, quindi il commit lo
prendo dalla riga 30 di `stock/REGISTRO.md`). `griglia.py` gira: 114 giorni 2016-2024, 0 dal 2025 (il calendario di `SPY.csv` finisce
il 31/12/2024: lo dicono le regole stesse). Prove tecniche fatte prima di scrivere questo file: SIP risponde (200, 1.221 quotazioni di
AAPL in 10 secondi); limite del piano **200 richieste al minuto** (intestazione `X-Ratelimit-Limit`); un inventario dei codici di
condizione su 6 titoli × 5 giorni × 2 finestre (solo codici, nessuno scarto misurato).

Nessuna ambiguità cambia l'esito (cioè il verdetto sulla sostituzione), quindi non mi fermo. Come chiudo ognuna:

1. **Codici di condizione.** Prima del 2020 circa Alpaca restituisce `?` su tutte le quotazioni (visto nel 2016 e nel 2019); dal 2024
   `R`. Quindi il filtro non può escludere «tutto tranne R». Scarto le quotazioni con almeno un codice in {O apertura, C chiusura, L
   chiuse, N non vincolante, D/J/K/P notizie, I squilibrio, S/V/X, Z sospensione, T ripresa}; tengo `R`, `?` e i codici di quotazione
   lenta (A, B, E, F, H, U, W). Dichiarato: la lettura dei codici è mia (documentazione CTA/UTP), non delle regole.
2. **Cella valida.** Una cella (giorno, finestra, titolo) è valida con **almeno 1 quotazione valida**. Il numero di quotazioni valide
   resta salvato e nel rapporto scrivo anche quante celle ne hanno meno di 5 (solo descrizione, nessuna seconda variante).
3. **Ordine degli scarti.** Ogni quotazione scartata è contata una volta, nella prima causa: zero, lettera sotto denaro, condizioni, scarto
   relativo sopra 5% ((lettera − denaro) / prezzo di mezzo). Denaro = lettera (scarto 0) è valido.
4. **Quotazioni salvate come riassunti.** Le quotazioni grezze sarebbero oltre 100 milioni di righe: per ogni cella salvo il riassunto
   (conti degli scarti, mediana del mezzo scarto, dimensioni medie, mezzo prezzo mediano, ultimo mezzo prezzo valido, codici visti).
   Un file compresso per giorno in `stock/ricerca/dati/p30_*`. Se si vuole cambiare un filtro bisogna riscaricare.
5. **Quota non coperta.** Dimensioni in lotti da 100 (come dice la regola). Acquisto: dimensione alla lettera × 100 × mezzo prezzo contro
   l'importo; vendita: dimensione al denaro. Quota = max(0, 1 − mostrato/importo); per lato si prende la media di acquisto e vendita; costo
   aggiunto = quota × scarto intero (2 × mezzo scarto). Nota: dal novembre 2025 il lotto delle azioni care non è più 100 azioni (regola SEC
   dei lotti): nel 2025-2026 il costo di dimensione può essere sovrastimato; lo scrivo nel rapporto.
6. **Ultima quotazione prima delle 16:00.** È l'ultima quotazione valida della finestra 15:59:50-16:00:00; senza quotazioni in finestra la
   cella d'asta resta vuota. Chiusura giornaliera = barra giornaliera SIP **non aggiustata** (`adjustment=raw`) dello stesso giorno.
7. **Fasce per rango.** Il rango è la posizione nell'elenco di `universo_mensile(500)` (già ordinato per scambi in dollari decrescenti,
   mese prima). **Fasce per prezzo**: serve il prezzo non aggiustato del mese prima; `mensili_tutti` è aggiustato, quindi scarico barre
   mensili `raw` dei soli titoli dell'universo (stessa fonte, stessa finestra) e uso la chiusura di fine mese prima.
8. **4 gennaio 2016.** L'universo del mese di gennaio 2016 non esiste (servirebbe dicembre 2015, che `mensili_tutti` non ha): la cella
   resta vuota e si conta come «senza universo» (1 giorno su 114). Nessun ripiego.
9. **Mezze sedute.** Non sostituite, come dicono le regole: alle 15:30, 15:55 e 15:59:50 restano vuote e si contano.
10. **2025-2026.** Il calendario viene dalle barre giornaliere SIP di SPY (Alpaca), stesso conteggio: il giorno n. 1, 21, 41... continua dal
    conto del calendario di `SPY.csv`. L'universo di ogni mese del 2025-2026 si ricostruisce con la stessa regola (500 per scambi in
    dollari nel mese prima, prezzo ≥ 5 $, stesso filtro dei fondi sul nome) da barre mensili scaricate a parte in
    `dati/p30_chiuso_*`; nessuna modifica a `dati_comuni.py`. Il file è scaricato e salvato **dopo** la tabella 2016-2024 e letto una volta
    in una sezione a parte. Non scrivo in `aperture.json` (non è mio): la regola della prova (scritta e committata) prevale sul
    paragrafo generico di `VAULT.md`; lo segnalo in «Domande aperte».
11. **Pagine.** Gruppi di 50 simboli, massimo 20 pagine; poi gruppi da 10; se ancora troppo la cella è «troncata», non valida, contata.
    L'ordine delle risposte multi-simbolo non conta: aggrego per simbolo.
12. **Tassa SEC.** Uso lo 0,00206% sulle vendite come le prove 18-29 (costante `TASSA_SEC` di `prova_018/fabbrica.py`); la tabella dei costi la
    tiene in una colonna a parte, non dentro il costo per lato. Commissione broker = 0 (dichiarata).
13. **Costo per lato nel file `costi_per_fascia.csv`.** Colonne: fascia, anno, finestra, mezzo scarto medio, costo di dimensione a 1.000 /
    10.000 / 100.000 $, costo per lato (mezzo scarto + costo di dimensione a 10.000 $, l'importo tipico delle prove: dichiarato), tassa
    SEC separata, origine (misura o fascia più larga). **Regola di sostituzione**: una fascia vale per una finestra se in ≥7 anni su 9 ha
    ≥200 celle valide; altrimenti si unisce alla fascia vicina verso i titoli meno scambiati (l'ultima verso i più scambiati) e si ripete; se
    nemmeno 1-500 basta, resta la stima 0,02%/0,05%.
14. **Confronto con la stima.** Rapporto = costo per lato misurato (fasce 1-100 contro 0,02%, fasce 101-500 contro 0,05%); la stima delle prove
    comprendeva tutto (scarto, scivolamento, commissioni), quindi guardo sia il solo mezzo scarto sia il costo per lato con dimensione.
15. **Varianti della prova 18 che cambiano segno.** Serve il giro d'affari di ogni variante: se `prova_018/varianti.csv` non basta per
    ricalcolare il segno senza rifare i conti, lo dico e non lo calcolo (non rifaccio le prove).
