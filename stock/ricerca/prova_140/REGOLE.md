# Prova 140: la 13 rifatta con l'elenco completo dei titoli (regole scritte il 22 dicembre 2026, prima del calcolo)

## Perché
La 13 (notte fra azioni, nel paper a tavolino dal 18 dicembre) sceglie ogni mese le 500 azioni con più scambi in dollari da
`dati_comuni.universo_mensile(500)`, che parte dall'elenco dei titoli di Alpaca (`dati_comuni.elenco_titoli`). La prova 134 ha trovato che
quell'elenco non è completo. Mancano società uscite dalla borsa (TWTR, FRC, SIVB, ATVI, MRO, PXD...) e anche società ancora quotate che
l'elenco di Alpaca non restituisce (ROKU, AVB, EQR, QRVO...; chieste una per una, Alpaca le dà come «inactive»).

Misura della sessione principale il 22/12, sulle 500 più scambiate costruite con i dati completi della 134: mancano dall'elenco comune
13,6% nel 2016, 11,2% nel 2017, 8,2% nel 2018, 7,2% nel 2019, 7,6% nel 2020, 7,1% nel 2021, 6,7% nel 2022, 6,1% nel 2023 e 3,9% nel 2024
(328 simboli distinti su 1.652). La domanda: il risultato della 13 regge con l'universo giusto?

## Cosa cambia, e solo questo
* **Universo del mese**: le 500 azioni con più scambi in dollari nel mese prima, prezzo di chiusura del mese prima almeno 5 $, fondi
  esclusi, costruite dall'elenco completo della 134 (`stock/ricerca/prova_134/dati/entita.csv`, scelta vera, e i giornalieri della 134).
  Ogni simbolo va legato alla società giusta nel tempo (colonne `asof`, `alias`, `primo`, `ultimo`): due società sullo stesso simbolo non
  si uniscono.
* **Tutto il resto identico** alla versione fissata della 13 («serie_1 · netto», 1 C_posizioni, costi d'asta misurati 2016-2024):
  segnale, pesi, lunghi e corti, entrata e uscita, prestito, tassa, costi. Si usa il codice della 13 (`prova_013/prova.py`,
  `prova_013/chiuso_2025_2026.py`, `prova_006`), cambiando solo la funzione che dà l'universo e le barre dei titoli aggiunti.
* Le barre dei titoli aggiunti si scaricano da Alpaca come quelle della 13 (stessa rettifica, stesso feed). Si controllano le trappole 36
  e seguenti di `stock/revisioni/KNOWN_PITFALLS.md`: scorpori registrati come raggruppamenti, fattori a rovescio, volume zero, simboli di
  collaudo.

## Periodi
* Sviluppo 2016-2024.
* 2025 - 11/12/2026: è già aperto per la 13 dal 17 dicembre. Il controllo si fa con `vault.controlla_serie(serie, prova=13)`. **Non**
  si chiama `segna_apertura`. Per il 2025-2026 l'elenco completo va esteso con lo stesso metodo della 134 (`prova_134/completa.py`: tutti
  i simboli da 1 a 4 lettere).

## Varianti (dichiarate ora)
* **V1 (la sola che decide)**: la 13 fissata con l'universo completo.
* Due letture di diagnosi, che non decidono: **D1**, con l'aggiunta delle sole società uscite; **D2**, con l'aggiunta delle sole società
  ancora quotate che l'elenco non dava.
* Riferimento: la 13 rifatta con l'universo vecchio, con lo stesso codice di oggi. Deve tornare uguale ai numeri registrati
  (`prova_013/RISULTATI.md`, `prova_013/CHIUSO_2025_2026.md`); se non torna, si scrive di quanto e perché prima di tutto il resto.

## Come si giudica (scritto prima)
* Si riportano, per V1 e per il riferimento, in entrambi i periodi:
  * rendimento sul conto e discesa massima;
  * Sharpe oltre i contanti;
  * t robusto;
  * gli anni;
  * lo SPY sugli stessi giorni.
* **La 13 regge** se V1 rispetta ancora la regola del 17 dicembre: Sharpe oltre i contanti più alto di quello dello SPY in entrambi i
  periodi e rendimento positivo. Altrimenti **non regge**, e la sessione principale lo dice al proprietario.
* Si riporta anche quanti titoli cambiano ogni mese fra l'universo vecchio e quello completo, e quanto del risultato viene dai titoli
  aggiunti.

## Consegne
`prova.py` (o il codice che serve, solo in questa cartella), `varianti.csv` (tutte le righe, anche fallite),
`risultati/rendimenti_giornalieri.csv`, `RISULTATI.md`, `VERIFICA.md`, `verifiche_prova140.py`, `AMBIGUITA.md` (chiusa prima del calcolo).
