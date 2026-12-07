# Prova 181 — TX: le monete che si somigliano per quello che sono, letto dal testo (idea 176)

Regole scritte il 7 dicembre 2026 da strategy-scout, **prima di ogni calcolo**. Non toccano il registro.

## Il perché forte
* **Dato mai usato**: il testo che descrive ogni moneta (descrizione del progetto, CoinGecko `/coins/{id}`, gratuito, campi `description` e `categories`) letto da un modello
  che trasforma le parole in numeri, per dire **quali monete fanno la stessa cosa**. Le prove sui settori (120 e 121) usano le etichette di categoria già fatte e
  tutte e due sono bocciate; qui il raggruppamento nasce dal testo, non dalle etichette, e la regola non è «il settore sale» ma **«chi del gruppo è rimasto indietro recupera»**.
* Studi: Hoberg e Phillips, «Text-Based Network Industries and Endogenous Product Differentiation», Journal of Political Economy 2016 (le imprese si raggruppano meglio dal
  testo che dalle etichette); Cohen e Frazzini, «Economic Links and Predictable Returns», Journal of Finance 2008 (le notizie arrivano in ritardo alle imprese collegate);
  Hoberg e Phillips (2018) mostrano che i rendimenti dei gruppi di testo si trasmettono con ritardo. In crypto nessuno l'ha provato. Un ricercatore classico non legge 100
  descrizioni: un modello sì.
* **Perché in giorni diversi da G1**: la regola è neutra dentro ogni gruppo (long e short della stessa storia), quindi non porta il rimbalzo del mercato che fa male a G1
  (beta del lato venduto contro il comprato, `misure_g1/PERDITE_G1_F5.md`); il segnale non usa il funding. Da misurare (criterio sotto).

## Dati e universo
* Le 100 monete del pannello di G1 (`research/data/p6g_pannello.pkl`), candele giornaliere e funding veri dei perpetui di Binance. Descrizioni scaricate una volta, il 7 dicembre
  2026, da CoinGecko.
* **Limite di onestà**: le descrizioni sono quelle di oggi, valgono per monete ancora vive; le monete ritirate prima non hanno descrizione e restano fuori (fuori anche i
  gruppi che non si possono formare). Il guadagno dalla sopravvivenza si misura riportando il risultato 2021-2023 e 2024-2026 separati. Le descrizioni sono testo statico: nessuna
  data di addestramento del modello da rispettare per le parole, perché non c'è domanda sui prezzi al modello.
* **Il modello**: un modello gratuito di parole in numeri che gira in locale (`sentence-transformers`, all-MiniLM-L6-v2, da mettere in `requirements-ricerca.txt`; nessun servizio a pagamento).
  Se non si installa, si usa TF-IDF sul testo (stesso uso). Scelta fatta ora e scritta: **primo il modello, TF-IDF solo se l'installazione fallisce**.

## Il gruppo e il segnale
1. Per ogni moneta, vettore del testo; somiglianza = coseno. Gruppi = le 5 monete più simili a ciascuna moneta (vicini), fissati una volta sola con il testo di oggi.
2. **Ritardo relativo di i al giorno t** = (rendimento medio dei suoi vicini negli ultimi 5 giorni) meno (il rendimento di i negli stessi 5 giorni), dopo aver tolto la media delle 100 monete.
3. Ogni lunedì (come F5): **long il quinto con il ritardo più alto** (i vicini sono saliti, lei no), **short il quinto con il ritardo più basso**, pesi uguali, tetto 10% per moneta,
   metà capitale per gamba, tenuta fino al lunedì dopo, esecuzione all'apertura della candela di lunedì.

## Le 2 varianti (fisse)
* **A**: come sopra, 5 vicini, 5 giorni.
* **B (placebo)**: gli stessi vicini scelti **a caso** (stessa dimensione dei gruppi, 20 estrazioni, media). Se A non batte B di almeno metà del suo rendimento, il testo non conta e
  il risultato di A è solo ritorno a breve: la prova si dichiara negativa anche se A passa l'esame. B non entra nel conto come famiglia (è un controllo), ma ogni estrazione si registra.

## Costi
0,05% a mercato per lato (0,02% a limite non provato), scarto 0,01% su BTC, ETH, SOL e 0,02% sulle altre, funding vero (confermati il 7 novembre).

## Periodo e conto
Dal 4 gennaio 2021 al 30 novembre 2026 (circa 310 settimane). **1 famiglia nuova, 2 varianti (A, B): 344 → 346**. Probabilità di riuscita detta onestamente: circa 4% (il ritorno a
cinque giorni delle monete piccole è già in prove 4, 40, 85 e finisce spesso sotto i costi).

## Esame e criteri
Esame in vigore (`research/programma6/ASTICELLA.md`, sezione 7, `asticella.esame`). **In più:**
* **Correlazione con G1 sugli stessi giorni**: la strategia è settimanale; si porta il rendimento di G1 alle stesse settimane (somma composta dei giorni da lunedì a domenica, da
  `risultati_capitale_finale/giorni_G1_G1.csv.gz`, colonna `capitale_inizio_giorno_senza_stop`) e si riporta la correlazione (Pearson e Spearman) su tutte le settimane, sulle
  settimane in cui G1 perde e sulle settimane con la media delle 100 monete sopra +5%. **Serve correlazione sotto 0,3**.
* Sharpe dopo G1 e dopo F5 (intercetta con t da 2), miscela 50/50 con G1.
* Il guadagno del lato lungo e del lato corto riportati separatamente.

## Cosa si consegna
`research/programma7/centottantunesima.py`, `RISULTATI_CENTOTTANTUNESIMA.md` (gruppi: 10 esempi con i vicini, per controllo di senso; tabella A e B con rendimento l'anno, Sharpe,
anni positivi, t, Sharpe corretto, correlazioni), ogni variante in `research/trials/`. A schermo al massimo 20 righe; descrizioni in `research/data/` (fuori da git).

## Riga del registro proposta
`181: TX: le monete che si somigliano per il testo (descrizioni di CoinGecko lette da un modello di parole in numeri, mai usate): long il quinto in ritardo sui 5 vicini più simili, short il quinto in anticipo, ogni lunedì, 100 monete, con controllo a vicini casuali; criterio: correlazione con G1 sotto 0,3 (Hoberg-Phillips 2016, Cohen-Frazzini 2008).`

## Letture chiuse dalla verifica (7 dicembre 2026, prima di ogni calcolo)
La verifica di strategy-researcher trova le regole eseguibili; le sei letture qui sotto si fissano prima del calcolo e non si cambiano dopo.
1. **Dal simbolo di Binance all'id di CoinGecko**: il simbolo senza `USDT` e senza il prefisso `1000`/`1000000`; fra gli id con quel simbolo
   quello con il rango di capitalizzazione migliore; se nessuno ha un rango la moneta resta fuori; i contratti `_prima_del_` restano fuori.
2. **Le 100 monete**: l'universo cambia ogni lunedì (le 100 per volume). I 5 vicini si fissano una volta sola dentro tutte le monete mai
   entrate con un id (430 su 463), escludendo le monete con lo stesso id; ogni lunedì si opera solo sulle monete dell'universo di quel lunedì.
3. **Ultima settimana**: l'ultimo lunedì con la settimana intera nei dati (che arrivano al 5 dicembre) è il 23 novembre 2026; settimane dal 4
   gennaio 2021 al 23 novembre 2026 (circa 308).
4. **Il testo**: la descrizione in inglese senza i tag, più `Categories: ...` con le categorie.
5. **Rendimento a 5 giorni**: chiusura della domenica sulla chiusura di 5 giorni prima; un vicino senza dato si salta (media dei vicini che
   ce l'hanno).
6. **Controllo B**: per ogni estrazione n (1-20) 5 vicini a caso fissi per moneta (esclusi quelli con lo stesso id), seme 18100+n; ogni
   estrazione ha il suo risultato nel registro delle varianti e il controllo è la media delle 20.

Le descrizioni si scaricano dall'interfaccia gratuita senza chiave, come scritto sopra (circa 9 ore per i limiti di CoinGecko); non si usa un
canale con chiave.
