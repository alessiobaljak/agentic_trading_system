# Prova 317: letture delle regole, chiuse prima di ogni rendimento (31 dicembre 2026, ore 23:11 UTC)

Ora del file alla scrittura: 23:11:15; primo calcolo dei rendimenti: 23:11:46. (Corretta dopo il calcolo solo questa intestazione, che diceva 23:12.)

Visti fin qui solo i dati grezzi (emissioni, prezzi d'asta, dividendi) e i loro controlli; nessun rendimento della strategia né dello SPY calcolato.

## Segnale
1. Giorno D = seduta di borsa. Emissioni e scadenze in un giorno senza seduta passano alla seduta dopo. Una scadenza in un fine settimana o in una festa delle banche (anche Columbus Day e Veterans Day, con la borsa aperta) si paga il primo giorno di banca dopo, poi vale la regola sopra.
2. Noto alla chiusura di P (seduta prima di D): un'emissione conta se `announcemt_date` <= P; importo accettato se `auction_date` <= P, altrimenti `offering_amt`. Le scadenze sono le somme accettate delle emissioni con quella scadenza (annunciate entro P).
3. Netti passati per la soglia: i netti realizzati (accettato) delle 252 sedute prima di D; 75° percentile (interpolazione lineare) dei soli positivi; il netto di D deve essere strettamente maggiore.
4. `total_accepted` usato come pubblicato (le quote della Fed non si distinguono: limite delle regole). Un solo valore mancante (titolo del 2001): si usa l'offerto. Adeguamento all'inflazione dei titoli indicizzati non contato.

## Prezzi, periodo, posizioni
5. Primo D = 5 gennaio 2016 (la prima asta di chiusura di Alpaca è del 4), ultimo 31 dicembre 2024; SPY sugli stessi giorni. Alla fine del periodo la posizione si chiude.
6. Prezzi: asta di chiusura (Alpaca, lo scambio d'asta più grande). Il 20 luglio 2024 (sabato) compare nelle aste senza prezzo: scartato. Scarto massimo dalla chiusura di Yahoo 0,11%.
7. Dividendi: ricavati da `Adj Close` / `Close` di `dati/SPY.csv` e `dati/QQQ.csv`. In QQQ.csv manca quello del 21 settembre 2020 (0,388 $): aggiunto dalle operazioni societarie di Alpaca (tocca solo la versione B).
8. Quote intere = parte intera di conto / prezzo alla chiusura d'ingresso; restano le stesse per tutti i giorni di seguito.
9. SPY di confronto: comprato e tenuto, prezzo d'asta più dividendi reinvestiti, senza spese.

## Spese: dove sta ciascuna (`prova.py`, funzione `simula`)
10. Commissione 0; tassa SEC 20,60 $ per milione su ogni vendita; FINRA 0,000166 $ per azione venduta (massimo 8,30 $); 0,0043 $ per azione per lato; scarto 0 (aste).
11. Prestito 3% l'anno sul valore venduto alla chiusura precedente, per i giorni di calendario tenuti, diviso 360. Dividendi pagati sul venduto. Accanto, solo informazione: prestito zero e 15%. Il conto "senza titoli non facili" non si applica (SPY e QQQ sono facili).
12. Interessi: buoni del Tesoro di `contanti.py` sul capitale proprio ogni giorno (anche nei giorni venduti); il ricavato dello scoperto non rende. Da comprato (versione C) rende solo il contante non investito.
13. Debito: nessuno (mai oltre il 100%). Tetto del 200%: mai raggiunto. Margine dei corti (30%, almeno 5 $ a quota): controllato ogni giorno. Adesioni volontarie: nessuna.

## Lettura
14. Le due probabilità: (a) Sharpe oltre i contanti sopra quello dello SPY; (b) la serie differenza con SPY, con lo sconto per 3 versioni. Tutte e due almeno 0,80. La terza (esame intero) è lo sconto per 3 versioni sulla serie oltre i contanti.
15. Segnale rimescolato: seme 317, 1.000 giri; in ogni coppia anno e giorno della settimana tanti giorni quanti quelli del segnale, presi a caso fra le sedute della prova; stesso motore. Passa se il criterio riesce in al massimo 50 giri.
