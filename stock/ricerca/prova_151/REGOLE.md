# Prova 151: comprare i crolli d'apertura senza una notizia ufficiale (dal video mandato dal proprietario), regole scritte prima, 22 dicembre 2026

## Perché
Il proprietario ha mandato un video (un creatore che ha dato 10.000 euro veri a un sistema con l'intelligenza artificiale: 22 operazioni in quattro giorni, 10-13/11/2026, −89,36 €).
La sua idea: su 16 titoli e tre anni, chi apre sotto −4% recupera in media +0,4% nella giornata, chi apre sopra +4% perde 0,4%; e solo il motivo del crollo dice quale recupera.
Studi: Savor 2012 (*Journal of Financial Economics*: il movimento continua se c'è una notizia, rientra se non c'è); Chan 2003 (*Journal of Financial Economics*, lo stesso con i giornali);
Berkman e altri 2012 (prezzo d'apertura spinto dai piccoli compratori). Già provato: la 19 (salto d'apertura, 90 varianti su 30 titoli, soglie in movimenti medi: al
massimo Sharpe 0,35), la 100 (seguire il balzo dopo i conti: costi), la 97 (inversione in giornata: costi). **Mai provato**: separare i crolli con e senza notizia ufficiale, e
tenere l'operazione sopra uno SPY sempre investito. Pubblicazione: gli studi sono del 2003-2012, quindi il 2016-2024 è tutto dopo; i tre anni del video (circa 2023-2026) toccano la fine
dello sviluppo: si scrive a parte il 2016-2022. Dubbio dichiarato: +0,4% è la media di 16 titoli scelti oggi perché famosi e saliti molto.

## Dati e primo passo (prima di ogni rendimento)
* Universo del mese: le 500 azioni più scambiate, come la 13 rifatta con l'elenco completo (`prova_140/`, società uscite comprese). Barre giornaliere dallo stesso archivio.
* Eventi: apertura del giorno / chiusura del giorno prima − 1, prezzi aggiustati solo per frazionamenti e dividendi del giorno; prezzo della chiusura prima almeno 5 $. Per i soli giorni di evento,
  barre al minuto di Alpaca (9:30-16:00).
* Notizia ufficiale: modulo 8-K o 6-K accettato dalla SEC (`acceptanceDateTime` dei file `submissions`, ora di New York) fra le 16:00 del giorno di borsa prima e le 9:30 del giorno.
  User-Agent generico («ricerca-azioni contatto@example.com»).
* Controlli: 50 eventi a caso confrontati con Yahoo (salto entro 0,5 punti in almeno 48); 50 eventi a caso con risultati trimestrali noti (`prova_100/`) devono avere il modulo in almeno 40;
  società con il CIK trovato in almeno il 90% degli eventi. Se un controllo non passa, fermarsi prima dei rendimenti.

## Regola
Conto sempre al 100% in SPY. Nei giorni di evento, ogni titolo comprato all'**apertura della barra delle 9:35** per il 10% del conto, al massimo 10 titoli insieme (se sono di più: i 10 con
più scambi il mese prima), venduto all'asta di chiusura dello stesso giorno. Niente la notte oltre allo SPY. Leva in giornata al massimo 2.

## Varianti (6)
| V | Regola |
|---|---|
| V1 | salto ≤ −4% **senza** modulo della SEC: si compra |
| V2 | salto ≤ −4%, tutti (la regola del video, senza guardare il motivo) |
| V3 | salto ≤ −4% **con** modulo della SEC: si vende allo scoperto (la notizia vera continua) |
| V4 | V1 più salto ≥ +4% senza modulo: si vende allo scoperto |
| V5 | V1 con salto ≤ −8% |
| V6 | V2 sui soli 16 titoli del video (AAPL MSFT NVDA AMZN GOOGL META TSLA AMD AVGO NFLX PLTR MU COIN JPM LLY UNH) |

Versione **fissata ora** per il periodo chiuso: **V1**. Accanto, senza giudicare: rendimento medio per evento in punti base prima e dopo i costi, per anno, coperto con lo SPY della stessa
fascia oraria; percentuale di eventi positivi; 2016-2022 e 2023-2024 separati; eventi nei giorni con SPY in apertura sotto −2% a parte; entrata alle 9:31 e alle 10:00 al posto delle 9:35;
controllo a caso: stessi titoli in altri giorni dello stesso mese, 500 estrazioni, seme 151.

## Costi
Entrata: mezzo scarto della prova 30 alle 9:35 per fascia di scambi, **raddoppiato** perché nei giorni di crollo lo scarto è più largo; uscita all'asta come la 13; tassa SEC sulle vendite; corti:
prestito 3% l'anno per un giorno e niente corti sotto 10 $. Nessun interesse per la leva in giornata. Si scrive anche il costo a cui il guadagno di V1 si annulla.

## Periodo, esame, consegne (come le prove 134-146)
* Sviluppo fino al 31/12/2024 (`stock/VAULT.md`; `ricerca/vault.py`). Ogni segnale usa solo dati noti prima dell'ordine.
* Esame: `ricerca/prova_001/esame.py`, `esame(serie, confronto=SPY, contanti=ricerca/contanti.py)`: t robusto almeno 3, ogni anno positivo, probabilità di battere lo SPY almeno 0,80.
* Accanto, sempre: **criterio del proprietario** = rendimento annuo composto sul conto sopra lo SPY negli stessi giorni E discesa massima non peggiore. Anche anni, beta, 2018, 2020, 2022, correlazione
  con le promosse.
* Consegne: `scarica.py`, `prova.py`, `varianti.csv` (tutte, anche fallite), `risultati/`, `RISULTATI.md`, `VERIFICA.md`, `AMBIGUITA.md` (chiuse prima del calcolo), `verifiche_prova151.py`.
