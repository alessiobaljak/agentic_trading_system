# Prova 63: verifica delle regole (scritta prima di ogni rendimento, 15 dicembre 2026)

Stato: nessun rendimento calcolato quando e' scritto questo file. Calcolati solo conteggi di segnali (`risultati/controllo_dati.md`: nessuna serie di prezzi usata
per un guadagno). **Esito: la prova puo' partire; nessuna ambiguita' cambia il segno del risultato, ma tre scelte lo possono cambiare (punti 1, 2, 7): le scrivo e le riporto.**

## Controlli fatti
* Commit delle regole (386da2f, dal brief): `git log` sulla storia e' bloccato dalla regola dell'area («la storia di prima non si apre»); `git status` sul file
  non e' stato rilevante. Non verificato da me: lo scrivo.
* Dati: scaricati con `scarica.py` solo da data.sec.gov (companyfacts, User-Agent «ricerca-azioni/1.0», al massimo 3 richieste al secondo; una prima corsa a 4,5 al secondo
  ha preso 429 dopo circa 2.700 societa' e si e' fermata da sola; ripresa piu' lenta, nessun dato perso). 3.681 CIK per 3.723 simboli; 3 con 404. Prezzi: Alpaca, file
  esistenti (`giornalieri_universo_500.csv.gz` 1.472 simboli + `p21_giornalieri_nuove.csv.gz` 2.909 = 4.381 simboli), non aggiustati: `p20_raw_universo.csv.gz` (1.472)
  piu' 863 scaricati con il caricatore ufficiale (`dati_comuni.barre_alpaca`, `raw`; nessuno senza barre, nessun errore). Nessun dato dal 2025 (`vault.taglia`).
* **Titoli usciti dalla borsa (richiesta del brief)**: l'elenco di Alpaca ha 2.125 usciti; **651 hanno prezzi** nei nostri file (1.474 no). Ma l'elenco simbolo→CIK della SEC
  (`sec_company_tickers.json`, e' l'elenco di OGGI) ha solo **2 dei 651** usciti; gli altri 649 non hanno CIK e quindi non hanno bilanci. Senza un'altra fonte per il CIK
  (non scritta nelle regole: non l'ho cercata) gli usciti non entrano. **Risultato: zombie usciti dalla borsa che entrano davvero = 0 in ogni anno** (i 2 con CIK non
  sono mai zombie con i filtri). Quindi il campione e' di soli sopravvissuti: per un corto e' prudente (le zombie fallite, il guadagno migliore, mancano); lo scrivo come limite grande.

## Ambiguita' e come le chiudo (sempre la scelta piu' prudente o la lettura alla lettera)
1. **Giorno di entrata e di uscita.** «Ordini all'apertura del primo giorno di borsa dopo la decisione (1° maggio)», «chiusura all'apertura del primo giorno di borsa dopo il 30 aprile dell'anno dopo».
   Letto alla lettera: entrata = primo giorno di borsa **strettamente dopo** il 1° maggio; uscita = primo giorno di borsa strettamente dopo il 30 aprile dell'anno dopo (quindi dal 1° maggio compreso).
   Se il 1° maggio e' giorno di borsa si esce il 1° maggio e si rientra il 2: un giorno in contanti. Il 2024 e' troncato al 31 dicembre 2024 (periodo chiuso): ultima chiusura, con i costi di chiusura pagati.
   Prima rotazione: 2 maggio 2016; la serie comincia li' (nessun giorno prima).
2. **Societa' fallite senza prezzi**: «ultimo prezzo disponibile»: il titolo resta fermo all'ultimo prezzo fino all'uscita, il prestito si ferma all'ultima barra, i costi di chiusura si pagano lo stesso.
   Non rilevante nei fatti (nessun uscito entra, vedi sopra).
3. **Quale prezzo per i rendimenti**: prezzi **aggiustati** di Alpaca (include i dividendi: il corto li paga, come scritto); prezzi **non aggiustati** solo per capitalizzazione e per la soglia di 2 $.
   Il volume medio 60 giorni e' volume × prezzo medio del file aggiustato (come le prove 21 e 31): i dollari possono differire di pochi punti dai non aggiustati.
4. **Anni fiscali e «ultimi tre»**: solo periodi di 350-380 giorni del modulo 10-K, primo deposito di ogni periodo; gli «ultimi tre» sono i tre piu' recenti con utile operativo, di fila (fine periodo a 335-395 giorni
   l'una dall'altra), e per ognuno servono gli interessi (`InterestExpense`, solo questa voce; `InterestExpenseDebt` non si usa). L'ultimo bilancio deve finire al massimo 460 giorni prima del 30 aprile
   (altrimenti «bilancio mancante»: escluso). Interessi **minori o uguali a zero** o mancanti: esclusa. Utile operativo mancante: esclusa. Moduli 10-K/A e 10-KT non entrano.
5. **Eta'**: periodo piu' antico (inizio, o fine se manca l'inizio) fra tutti i fatti XBRL depositati entro il 30 aprile (primo fatto presente in EDGAR). Conseguenza: per le decisioni 2016-2018 pochissime societa' hanno 10 anni
   di fatti (EDGAR/XBRL parte nel 2009): i numeri per anno sono nel controllo dati. «Se le zombie sono meno di 15, quell'anno vale per quel che c'e'»: 2016 (12 zombie) e 2017 (14).
6. **Capitalizzazione**: prezzo non aggiustato dell'ultima chiusura al 30 aprile (al piu' 10 giorni di borsa vecchia) × azioni dell'ultima copertina depositata entro il 30 aprile
   (`EntityCommonStockSharesOutstanding`, il valore piu' grande se piu' classi lo stesso giorno, al massimo 460 giorni vecchia). Piu' simboli della stessa societa' (stesso CIK): resta quello piu' scambiato.
7. **Pesi e contanti**: peso di ogni zombie = minimo fra 1/n e 3% del capitale; il totale venduto e' n × peso; il resto in contanti a `DTB3` (giorni di calendario, anche nei giorni senza posizioni). La gamba lunga
   (SPY, titoli sani) vale lo stesso valore (o la somma dei beta × pesi) ed e' **a leva** (nessun costo di finanziamento della gamba lunga; il ricavato del corto non rende, prudente). Il rendimento e' sul capitale 1 non
   composto (numero di azioni fisso per 12 mesi, nessun ribilancio, come le prove 18-21). **Confronto «paniere comprato e tenuto»**: stessi titoli, stessi pesi, stessi giorni, con costi di acquisto e vendita,
   resto in contanti a DTB3; serie netta. La probabilita' di batterlo e' quella di `esame.prob_non_fortuna` con Sharpe del paniere come soglia (stessa funzione del confronto con lo SPY).
8. **Prestito**: 5% l'anno (colonna accanto 10%) sul **valore venduto** (peso all'entrata, non il valore di mercato che cambia), ogni giorno di calendario, fino all'ultima barra del titolo.
   Costi: 0,05% + 0,10% = 0,15% per lato sulle azioni (0,30% a giro come dicono le regole); SPY 0,01% per lato; tassa SEC 0,00206% sul valore venduto (entrata dei corti, uscita dei lunghi). Prova 30: ha misurato
   solo le prime 500; il suo scarto all'apertura (fino a 6,9 punti base per lato) e' sotto 0,10%: nessuna misura piu' alta, resta 0,10%.
9. **Variante 2 (beta)**: beta su 252 giorni di rendimenti giornalieri aggiustati fino al 30 aprile, tagliato 0,5-2; con meno di 60 giorni in comune beta = 1 (nel 2016 i prezzi partono il 4 gennaio: pochi giorni).
10. **Variante 3 (titoli sani)**: sani = rapporto > 5 in tutti e tre gli anni (interessi > 0), stessa fascia di capitalizzazione, prezzo >= 2 e 1 milione di dollari (sono condizioni per poter comprare; **eta' non richiesta**),
    una sola classe per societa', mai una zombie. Decili di capitalizzazione = quelli dei sani; ogni zombie prende un sano a caso (seme 63 × 10000 + anno) del suo decile, senza ripetizioni, o del decile piu' vicino;
    stesso peso della zombie. Se i sani sono meno delle zombie, meno titoli (lo scrivo).
11. **Variante 4**: flusso di cassa operativo dell'ultimo anno fiscale (lo stesso dell'ultimo utile operativo) minore di zero; mancante = esclusa. **Variante 5**: ultimi due anni con rapporto sotto 1 (il terzo non serve), eta' 10 anni. **Variante 6**: sotto 1,5 in tutti e tre.
12. **Esame**: `prova_001/esame.py` non modificato sulla serie giornaliera netta (5%) dal 2 maggio 2016 al 31 dicembre 2024 (i giorni senza posizioni sono contanti a DTB3: la volatilita' e' bassa nei primi mesi). Anno solare 2016 = 8 mesi.
    Sconto: `prova_018/conto.sharpe_corretto` con V = dispersione degli Sharpe delle 6 varianti e **N = 6 + 146 = 152** (146 = conteggio grezzo delle famiglie di `REGISTRO.md` righe 1-62: «da confermare dalla sessione principale»);
    accanto N = 6 e N = 8 (6 + due famiglie vicine, le prove 22 e 46, come la prova 62). Il verdetto usa N = 152 (il piu' severo, scritto nelle regole).
13. **Correlazioni con le prove 46 e 22**: solo se esistono serie salvate di quelle prove (`serie_nette.csv.gz`); altrimenti scritto «non calcolata». Si leggono solo le serie, non i giudizi.
14. **Test**: `test_prova063_motore.py` (8 prove: depositi entro il 30 aprile, interessi nulli, eta', ordine il giorno dopo, 12 mesi, beta 0,5-2, prestito sul valore venduto, peso 3%).
