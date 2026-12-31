# Prova 284: vendere chi paga molto in azioni quando i dipendenti tornano liberi di vendere
Scritta il 31 dicembre 2026 prima di ogni calcolo. Nessun rendimento è stato calcolato. Solo dati fino al 31/12/2024.

## Perché dovrebbe funzionare
Chi è pagato in azioni non può venderle nelle settimane prima dei conti; la finestra si riapre uno o due giorni dopo il comunicato e in molti vendono subito,
per spese e tasse, senza sapere niente di nuovo sul prezzo. Sono venditori con un calendario noto. Perde chi vende in quei giorni; guadagna chi è venduto su quei titoli.
Fonte: Hartzmark e Solomon, «Predictable Price Pressure», NBER 30688 (2022), SSRN 4288522: le società con molta spesa in azioni rendono meno quando il divieto
si toglie (circa 1,17% in quattro sedute; campione 2002-2020). **Limite detto onestamente**: letti solo i riassunti della ricerca web, non il testo intero; la lettura
del testo scaricato è stata fermata da un blocco del progetto e non è stata cercata per altra via. Le regole qui sotto sono quindi scelte di questa prova.
Lo studio è del 2022: il 2023-2024 è già fuori dal suo campione.

## Parenti (solo nomi)
azioni 185 (stessi autori, altro studio: i dividendi di tutto il mercato), 215 e 195 (prima dei conti), 3 (deriva dopo i conti). Qui la domanda è diversa:
vendite dei dipendenti, titolo per titolo, dopo il comunicato.

## Dati (gratuiti)
* Comunicato dei conti: 8-K con la voce 2.02, con l'ora di accettazione, da `https://data.sec.gov/submissions/CIK##########.json` (anche i file più vecchi elencati lì).
  Controllare su 10 casi a mano in che fuso è `acceptanceDateTime` prima di usarlo.
* Spesa in azioni: `companyfacts` XBRL, voce `ShareBasedCompensation` (se manca, `AllocatedShareBasedCompensationExpense`), con la data `filed`. Provato il 31/12/2026:
  circa 4.800 società l'anno hanno la voce (2016, 2019, 2023).
* Azioni in circolazione: `stock/ricerca/dati/azioni_frontespizio.parquet` (solo dopo `depositato`), dove manca `dati/conti/`, con le avvertenze di `stock/README.md`.
* Prezzi e legame: `serie_complete.barre()` e `attacca_serie()`, con `rettifiche.correggi()`. SPY da `dati/SPY.csv`; QQQ con dividendi, stessa fonte pubblica.
* Al massimo 1 richiesta al secondo alla SEC, User-Agent generico.

## Universo
Ogni giorno le 1.000 azioni più scambiate (mediana dei dollari nelle 63 sedute fino al giorno prima del comunicato), prezzo vero di chiusura di quel giorno da 5 $,
con società legata; fondi esclusi con elenco proprio; una sola serie per società (la più scambiata).

## Segnale (tutto noto prima dell'entrata)
* S = spesa in azioni degli ultimi quattro trimestri / valore di borsa. Si usano solo depositi con `filed` **prima del giorno del comunicato**. Ultimi quattro trimestri =
  ultimo anno intero + progressivo di quest'anno − progressivo dell'anno prima; se manca un pezzo, l'ultimo anno intero (non più vecchio di 15 mesi).
  Valore di borsa = azioni note × prezzo non corretto della chiusura prima del comunicato. S sopra il 100%: dato scartato.
* Soglia: S nel quinto più alto, con la soglia calcolata sui comunicati dell'universo del **trimestre solare precedente** (mai quello in corso).
* Comunicato: il primo 8-K 2.02 della società da almeno 60 giorni. R0 = la prima seduta che apre dopo l'ora di accettazione (accettato prima delle 09:30 del giorno d:
  R0 = d; altrimenti la seduta dopo).

## Operazioni
* Base: 100% SPY sempre.
* Vendita allo scoperto all'asta d'apertura di **R0+1**, ricomprata all'asta di chiusura di **R0+4**.
* Ogni titolo il 4% del conto, al massimo 50% in tutto (12 titoli); se sono di più si prendono quelli con S più alta fra chi entra quel giorno; chi è già dentro resta.
  Quote intere (10.000 $): si scrive quanti non si possono aprire. Azioni con un 8-K di acquisizione annunciata (voce 1.01 con «merger») note prima dell'entrata: escluse.
* Copertura: comprato QQQ per lo stesso valore dei titoli venduti, aggiornato ogni giorno alla chiusura (fondo senza asta nel conto: scarto 0,02%).

## Spese
Tutte quelle di `stock/README.md`: aste senza scarto ma 0,0043 $ per azione per lato; se l'asta non c'è, 0,05% per lato (0,02% sulle 100 più scambiate); tasse SEC e FINRA;
prestito 3% l'anno (accanto, prestito zero, fuori dal criterio); 6,75% su 360 giorni sui lunghi oltre il 100% (il ricavato dei corti non riduce il debito);
dividendi pagati sui corti e incassati sui lunghi; controllo del margine ogni giorno.

## Versioni (tre, tutte riportate)
* **V1, quella che decide**: come sopra.
* V2: copertura con SPY invece di QQQ (per vedere quanto conta il settore).
* V3: entrata a R0+2, uscita a R0+5 (se la finestra si apre dopo due sedute).

## Lettura, scritta prima
Periodo: dal primo comunicato con soglia disponibile nel 2016 al 31/12/2024 (nel primo trimestre del 2016 solo SPY). Tutte insieme:
1. V1 rende più dello SPY (totale, con dividendi) degli stessi giorni, con discesa massima non peggiore;
2. Sharpe di V1 sopra quello dello SPY con probabilità almeno 0,80, e serie differenza con lo sconto (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`,
   `n_versioni=3`) almeno 0,80;
3. segnale rimescolato: 100 giri in cui ogni titolo scelto è sostituito da un titolo a caso dell'universo, fuori dal quinto alto, con il comunicato nello stesso giorno
   (o nel più vicino): il criterio 1 passa al massimo in 5 giri su 100;
4. esame intero con `stock/ricerca/giudizio.py`: al massimo un anno 2016-2024 in perdita oltre gli interessi sui contanti (contato anche col guadagno composto),
   t robusto da 3, probabilità da 0,80.

Informazioni accanto, che non decidono: resa di quattro sedute del quinto alto meno il quinto basso; quota di corti non apribili; anno per anno.

## 2025-2026 (solo dopo esame e PASS del revisore)
Stesso codice: rende più dello SPY degli stessi giorni con discesa non peggiore, e la parte aggiunta (V1 meno SPY) è positiva.

## Cosa la farebbe fallire
Effetto sparito dopo la pubblicazione; comunicati confusi con la deriva dopo i conti (i titoli saliti continuano a salire); prestito e debito (circa 10% l'anno sulla
parte aggiunta quando è piena) che mangiano il vantaggio; troppi titoli sopra 400 $; il mercato che paga già in anticipo.

## Stima (non misurata)
Se regge: 2-6 punti l'anno sopra lo SPY. Probabilità di passare tutto: circa 0,15-0,20. Titoli grandi e di solito facili da prestare: è eseguibile.

## Nota della sessione principale (31/12/2026, prima di ogni calcolo)
* La spesa in azioni al suo giorno di deposito è già in casa: `ricerca/dati/conti_voci/` (voce `ShareBasedCompensation`, 2012-2024, valori come depositati). Se la voce di riserva non c'è, quei titoli restano fuori e si dice quanti.
* Il numero di azioni è a volte vecchio dopo fusioni e scorpori e gonfierebbe S proprio nel gruppo scelto. Un titolo resta fuori se il numero del frontespizio e la media pesata delle azioni dell'ultimo bilancio
  depositato (`WeightedAverageNumberOfSharesOutstandingBasic`, in `ricerca/dati/conti/`) distano di oltre 2 volte, o se uno dei due è sotto 1 milione. Si scrive quanti escono così. Nient'altro cambia.

## Regola nuova del proprietario (31/12/2026, scritta prima di ogni rendimento di questa prova)
«Per quanto riguarda gli anni metti per ora nessuno in perdita»: nell'esame intero dove è scritto «al massimo un anno in perdita» vale **nessun anno in perdita** (oltre gli interessi sui contanti, contato anche col guadagno composto).
`ricerca/giudizio.py` è già aggiornato. Nient'altro cambia.
