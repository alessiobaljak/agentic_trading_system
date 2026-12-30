# Prova 235: ambiguità chiuse prima di ogni rendimento

Scritto il 2026-12-30 15:28 UTC. Ordine vero dei passi: scarico e controllo dei dati, poi conteggio del segnale (giorni con p < 0 ed episodi), poi questo file, poi i rendimenti. Nessun rendimento del conto né dello SPY è stato calcolato prima di questo file.

## Scelte (lettura più ovvia)
1. Sedute: il calendario delle borse (date dello SPY). I valori del VIX pubblicati nei giorni di festa (dal 2022) si scartano. Tre sedute prima del 2000 senza VIX restano fuori dalla stima.
2. h = sedute dopo t fino al giorno di scadenza compreso. Per gennaio 2025 si usa il calendario di borsa (feste note), non dati di mercato. La chiusura del 5 dicembre 2018, annunciata pochi giorni prima, è contata come nota.
3. Scadenza mensile: 30 giorni prima del terzo venerdì del mese dopo, con la seduta precedente se cade in festa. Le altre scadenze (settimanali) non si scaricano.
4. Previsione: ARMA(2,2) con costante sul logaritmo del VIX, massima verosimiglianza (statsmodels), stimata il primo giorno del mese sui dati fino alla seduta prima; poi, con quei parametri, lo stato si aggiorna fino a t. Previsione in livello = exp(media + varianza dell'errore a h passi / 2).
5. Episodio = sedute consecutive con p < 0. Il controllo «almeno 20» conta i giorni di segnale t del 2016-2024.
6. Segnale della sera t, ordine all'asta d'apertura di t+1. Il primo ordine è il 4 gennaio 2016 (segnale del 31 dicembre 2015).
7. Quote intere calcolate sul valore del conto ai prezzi d'asta d'apertura del giorno dell'ordine (così non nasce mai debito). Un conto vero deve decidere le quote prima dell'asta: differenza non misurata.
8. «Il primo giorno del mese» = prima seduta del mese, con lo stato noto la sera prima.
9. I contanti fermi non rendono nulla (conto Alpaca senza interessi). L'esame sottrae comunque gli interessi: lettura prudente, pesa soprattutto su V3 (70% in contanti quando p >= 0).
10. SPY: eseguito all'asta di Alpaca, valutato alla chiusura di Yahoo, dividendo incassato nel giorno di stacco (ricavato dal rapporto Adj Close / Close di Yahoo). VIXY e SVXY: valutati all'asta di chiusura di Alpaca, alla chiusura della barra nei giorni senza asta (VIXY 77 giorni, SVXY 1; all'apertura SVXY 1). Frazionamenti: fattore fra barre corrette e non corrette; la frazione di azione viene pagata in contanti al prezzo d'apertura.
11. Confronto SPY: comprato alla stessa asta del 4 gennaio 2016 e tenuto, rendimento totale Yahoo, senza il vincolo delle azioni intere (più severo per la strategia).
12. «Discesa massima non peggiore»: sulle chiusure giornaliere.
13. Probabilità di battere lo SPY, primo numero: probabilita_di_battere_lo_spy di esame con contanti. Secondo: esame sulla differenza giornaliera (strategia meno SPY) con sconto, sharpe_versioni = le tre differenze, n_versioni = 3. Esame intero: giudizio sul risultato di esame con contanti e i tre Sharpe delle versioni.
14. «Il criterio» del rimescolamento = condizioni 1 e 2 insieme (la lettura del proprietario più le due probabilità). Gli episodi si spostano senza sovrapporsi né toccarsi (stesso numero e stesse lunghezze), 100 giri, seme 235.
15. Accanto, solo per informazione: V1 con scarto 0,05% per lato; V1 valutata alla chiusura delle barre invece che all'asta (le aste di chiusura di VIXY sono a volte di poche azioni).

## Dove sta ogni costo di stock/README.md
| Voce | Nel calcolo |
|---|---|
| Commissione 0 | nessuna commissione |
| Tassa SEC 20,60 dollari per milione venduto | prova.py, funzione costi, su ogni vendita di tutto il periodo (valore di oggi) |
| Tassa FINRA 0,000166 dollari per azione venduta, massimo 8,30 per ordine | funzione costi |
| Asta: scarto 0; 0,0043 dollari per azione per lato | funzione costi |
| Scarto 0,02% / 0,05% / 0,10% fuori seduta | non si applica (solo aste); V1 con 0,05% riportata accanto |
| Prestito titoli, margine dei corti, debito con gamba corta | non si applica (nessuno scoperto) |
| Debito 6,75% | non si applica (mai oltre il 100%) |
| Dividendi | SPY incassati; VIXY e SVXY non ne pagano |
| Costo di tenuta di VIXY e SVXY | già nel prezzo |

## Controlli dei dati (superati)
VIX 1990-2024 senza valori nulli né doppi; 109 contratti mensili, ognuno fino alla scadenza, regolamento positivo in ogni seduta dal 31/12/2015; barre 2016-2024 senza buchi né volumi nulli; aste SPY contro Yahoo entro 0,11%. Nessun dato dopo il 31/12/2024 salvato.

## Note di lavoro
- Due volte un comando è stato bloccato dal controllo delle aree perché scrivevo un percorso in forma relativa dentro stock/ (letto come cartella delle crypto). Ripetuto con il percorso assoluto, dentro l'area delle azioni.
- Non ho controllato nella storia di git che le regole fossero salvate (l'incarico vieta di leggerla); git status non le segna come nuove o modificate.
- Installata la libreria statsmodels in questo ambiente per il modello.

## Aggiunta del 2026-12-30 16:14 UTC, ancora prima di ogni rendimento: come si cerca il massimo della stima
La verosimiglianza del modello ha più massimi locali e un fondo quasi piatto. Una stima da un solo punto di partenza, a catena da un mese all'altro, dava 378 giorni con p < 0 e 58 episodi (con un mese non convergito). Regola fissata: ogni mese si stima da otto punti di partenza fissi (scritti in segnale.py), si tiene il massimo e lo si rifinisce con il metodo di Powell. Con sei partenze: 392 giorni e 65 episodi; versione finale: 396 giorni e 69 episodi, tutti i mesi convergiti. Fra le ultime due versioni lo stato cambia in 50 giorni su 2264: il segnale dipende un poco da come si fa la stima. La scelta è stata fatta guardando solo la verosimiglianza e i conteggi, nessun rendimento.
