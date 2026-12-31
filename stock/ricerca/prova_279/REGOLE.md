# Prova 279. Le notizie di tutto il mondo per decidere lo SPY ogni giorno (archivio GDELT, mai usato nelle azioni)

Scritta il 31 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e la fonte
Chi investe in America legge soprattutto notizie americane. Il tono delle notizie degli altri paesi sull'economia contiene informazione che
entra nei prezzi americani in ritardo (attenzione limitata, lingue e giornali che pochi seguono); dall'altra parte c'è chi decide solo sulle notizie di casa.
Fonte: G. Freire, A. Moin, A. Quaini, A. Soebhag, «Global News Networks and Return Predictability», 2025 (SSRN 5421496;
https://wp.lancs.ac.uk/fofi2026/files/2026/03/FoFI-2026-006-Amar-Soebhag.pdf): 14 paesi, GDELT, foresta casuale a finestra crescente rifatta
ogni 20 giorni, comprato o venduto secondo il segno della previsione, campione febbraio 2015 - dicembre 2023.
Lo scout ha letto solo i riassunti (il testo intero non è stato letto): **le regole qui sotto sono nostre, non la copia dello studio**.
Gli autori hanno già visto il 2015-2023: il 2016-2023 non è un periodo mai visto per l'idea.

Domanda diversa dalle parenti (azioni 56, 139, 250): qui il segnale è il tono delle notizie di molti paesi, per lo SPY del giorno.

## Dato
* GDELT GKG 1.0, un file al giorno: `https://data.gdeltproject.org/gkg/AAAAMMGG.gkg.csv.zip`, gratuito, senza chiave, dal 1° aprile 2013.
  Controllo del 31/12/2026: 20130401 10.239 righe, 20160104 130.530, 20240603 98.714; colonne DATE, NUMARTS, THEMES, LOCATIONS, TONE.
  Il file del giorno D è pubblicato la mattina di D+1 (circa le 6:00 di New York, da documentazione GDELT: **da verificare** sull'intestazione
  `Last-Modified` di un campione; se risulta più tardi delle 9:00, si usa l'apertura di D+2).
* Dimensione: 30-50 MB compressi al giorno, circa 150 GB in tutto. Si legge ogni file in memoria o in un file temporaneo, si tengono solo le
  somme giornaliere (meno di 50 MB in `ricerca/dati/p279/`), il resto si cancella. Se non ci sta nei limiti della sessione, ci si ferma e si dice.
* File mancanti: si contano; il giorno mancante non ha segnale (si tiene la posizione di prima). Più del 3% mancante in un anno: ci si ferma.
* SPY: prezzi di apertura e dividendi (Yahoo, `ricerca/dati/SPY.csv`); contanti da `ricerca/contanti.py`. Solo fino al 31/12/2024.

## Variabili
* Paesi (codici GDELT): US, UK, CA, GM, FR, JA, AS, IT, SP, NL, SZ, SW, HK, SN. Una riga appartiene a un paese se quel codice è fra le sue LOCATIONS.
* Per paese e giorno: tono medio (primo numero di TONE) pesato per NUMARTS, di tutte le righe e delle sole righe con un tema che comincia per `ECON_`.
* Ogni serie si prende meno la propria media dei 30 file precedenti (il livello del tono cambia negli anni). 28 variabili (2 sole per la versione A).
* Il file di D raccoglie le notizie di D: segnale noto la mattina di D+1. I file di sabato e domenica si sommano a quello del venerdì
  nel segnale della mattina di lunedì (stesso calcolo pesato).

## Stima
* Bersaglio: rendimento dello SPY oltre i contanti dall'apertura della seduta in cui il segnale è noto all'apertura della seduta dopo.
* Foresta casuale (scikit-learn, regressione): 500 alberi, profondità massima 5, almeno 20 casi per foglia, variabili per taglio = radice del numero.
  Cinque semi fissi (1, 2, 3, 4, 5); previsione = media dei cinque.
* Finestra crescente dal 1° aprile 2013; prima stima con i dati fino al 31/12/2015; rifatta ogni 20 sedute usando solo bersagli già chiusi.
* A un soffio dalla soglia (previsione fra -0,01% e +0,01%): si tiene la posizione di prima (all'inizio: comprati).

## Versioni (tre, registrate tutte)
* A: solo notizie degli Stati Uniti; comprati 100% SPY se la previsione è positiva, venduti 100% se negativa.
* **B (fissata)**: tutti i 14 paesi; comprati 100% se positiva, venduti 100% se negativa (come nello studio; guadagna anche nei ribassi).
* C: tutti i 14 paesi; comprati 100% se positiva, contanti se negativa.

## Esecuzione e spese
* Ordine «opg» all'asta d'apertura, solo quando la posizione cambia; conto 10.000 $, quote intere (il resto in contanti).
* Commissioni 0; scarto in asta 0 (`stock/README.md`), più 0,0043 $ per azione per lato; tasse SEC e FINRA sulle vendite.
* Accanto, solo informazione: scarto 0,02% per lato.
* Corto: prestito 3% l'anno, dividendi pagati, margine di Alpaca; il ricavato non rende interessi.
* Si riporta il numero di cambi di posizione per anno.

## Lettura, scritta prima (versione B, 2016-2024; 2.264 sedute circa)
1. Criterio del proprietario: più dello SPY degli stessi giorni, con discesa massima non peggiore.
2. Probabilità di battere lo SPY, tutte e due almeno 0,80: Sharpe sopra quello dello SPY, e serie differenza con lo sconto
   (`ricerca/prova_001/esame.py` con `contanti=`, `sharpe_versioni=` di A, B, C, `n_versioni=3`).
3. Segnale rimescolato: le posizioni di B spostate in cerchio di un numero di sedute a caso (almeno 60), 100 giri con seme fisso;
   il criterio 1 passa al massimo in 5.
4. Esame intero (`ricerca/giudizio.py`): al massimo un anno in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.

Si riportano A e C, la divisione 2016-2019 / 2020-2024, il solo 2024 (fuori dal campione dello studio) e la differenza B meno A.

## Nel 2025-2026 (solo se passa tutto e il revisore scrive PASS; si apre una volta, stesso codice)
Più dello SPY degli stessi giorni con discesa non peggiore; rendimento netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre
1,5 volte.

## Cosa la farebbe fallire
Previsione giornaliera troppo debole (il caso più probabile); guadagno solo nel 2020; B non meglio di A (le notizie del mondo non aggiungono
niente); il tono di GDELT che cambia metodo negli anni.

## Stima prima del calcolo
Probabilità di passare tutto: circa 4%. Se passa: da 3 a 8 punti l'anno sopra lo SPY. È una stima dello scout, senza dati.
