# Prova 227: gli acquisti e le vendite obbligate dei fondi indice quando l'S&P 500 aggiorna il numero di azioni
Regole scritte il 30 dicembre 2026, prima di ogni calcolo. Nessun rendimento guardato.

## Perché dovrebbe funzionare, e fonti
Alla chiusura del terzo venerdì di marzo, giugno, settembre e dicembre l'indice aggiorna il numero di azioni di ogni società: chi ne ha emesse pesa di più, chi ne ha ricomprate pesa di meno, e i fondi indice devono
comprare o vendere in quell'asta, a qualunque prezzo. Il numero nuovo si legge settimane prima nei bilanci. Fonti: S&P Dow Jones Indices, «S&P U.S. Indices Methodology» (ribilancio trimestrale: regole esatte e soglie
del periodo da annotare in `AMBIGUITA.md` prima del calcolo); Petajisto 2011 sul costo per chi segue l'indice. L'effetto sui cambi di indice si è ridotto negli anni (Greenwood e Sammon 2022): probabilità bassa.
Parenti (domanda diversa: qui nessuna società entra o esce): 9, 67, 78, 157.

## Dato e disponibilità
* Azioni in circolazione dalla copertina di 10-Q e 10-K (SEC, `companyfacts`, campo `dei:EntityCommonStockSharesOutstanding`, col giorno di deposito). Controllato il 30 dicembre: circa 4.700-5.500 società per trimestre.
  Società a più classi: scartate se la somma delle classi non è certa.
* Membri dell'S&P 500 giorno per giorno: tabella dei cambi di Wikipedia (raggiungibile). Controllo: 495-510 nomi in ogni data.
* Prezzi Alpaca dal 2016; SPY da Yahoo. 36 ribilanci nel 2016-2024.

## Universo
Membri dell'S&P 500 alla data del segnale.

## Segnale e ora
Sei sedute prima del terzo venerdì: variazione fra l'ultimo numero di azioni depositato e quello depositato circa un trimestre prima, corretta per i frazionamenti. Si scartano variazioni oltre il 5% in valore assoluto
(di solito aggiornate subito dall'indice) e le società con fusioni o scorpori nel trimestre.

## Entrata, uscita, quote, spese
* Lunghe le 30 con la variazione più alta, vendute le 30 con la più bassa, pesi uguali.
* Entrata: asta di chiusura cinque sedute prima del terzo venerdì; uscita: asta di chiusura del terzo venerdì. Fuori da quei giorni tutto in contanti a interesse.
* 100% lunghi e 100% corti su 10.000 $ (circa 333 $ a titolo: sul corto azioni intere, dire quante posizioni non si aprono).
* Aste: scarto 0, 0,0043 $ per azione per lato, tasse, prestito 3%, margine dei corti, ricavato dei corti non contro il debito.

## Versioni (due; fissata V1)
* **V1 (fissata)**: come sopra. V2: V1 più il rovescio: nelle cinque sedute dopo, posizioni invertite.

## Lettura scritta prima (sulla V1, 2016-2024)
1. Rende più dello SPY degli stessi giorni con discesa non peggiore.
2. Le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py`, `contanti=`, `sharpe_versioni=`, `n_versioni=2`).
3. Segnale rimescolato: 100 giri con le variazioni assegnate a caso fra i membri dello stesso giorno: il criterio passa al massimo in 5.
4. Esame intero (`giudizio.py`): al massimo un anno in perdita oltre i contanti, t robusto da 3, probabilità da 0,80.

## Nel 2025-2026
Solo se passa e il revisore dice PASS; stesso codice: più dello SPY, discesa non superiore, netto positivo, Sharpe almeno la metà, discesa non oltre 1,5 volte.

## Cosa la farebbe fallire
Variazioni troppo piccole rispetto agli scambi d'asta; altri hanno già comprato prima; solo 36 occasioni: difficile arrivare a t 3 e battere lo SPY restando investiti circa 2 settimane ogni 3 mesi.
