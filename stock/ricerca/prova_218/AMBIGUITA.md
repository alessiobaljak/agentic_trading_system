# Prova 218: ambiguità chiuse prima di ogni rendimento (scritto il 2026-12-29T21:50Z)

Quando queste righe sono state scritte non era stato calcolato nessun rendimento di nessuna serie né il conto dei climi. Letto: le regole, `stock/README.md`, `VAULT.md`, il codice e la scheda nominati, `prova_001/esame.py`, `giudizio.py`, `contanti.py`, `vault.py`, le prime 40 righe di `prova_217/AMBIGUITA.md` (letture, nessun risultato) e i pezzi di codice delle prove 6, 13, 61, 172, 176 che contengono i costi. Nessun `RISULTATI`, revisione, stato o leva. Niente dalla storia di git (le regole salvate non sono quindi verificate, per incarico).

## Letture delle regole
1. **Giorno D-1**: il giorno di borsa di SPY prima di D (calendario di `dati/SPY.csv`).
2. **Tendenza**: `Adj Close` di D-1 strettamente sopra la media delle 200 chiusure corrette fino a D-1 compreso. La correzione dei dividendi è moltiplicativa: non cambia il confronto e non usa il futuro.
3. **Agitazione**: ultima chiusura del VIX datata al più D-1, minore o uguale alla mediana di tutte le chiusure non vuote dal 2 gennaio 1990 a D-1.
4. **clima.csv**: la riga del giorno D porta il clima noto per decidere in D (dati fino a D-1). Il conto dei «giorni» per clima è fatto su queste righe, da dicembre 2015; accanto si contano i giorni giudicati per il clima della decisione in vigore.
5. **Settimana**: da lunedì a domenica; la decisione è l'ultimo giorno di borsa. Si usa solo se esiste D+2 nel calendario (come `motore.decisioni`). Dopo la prima decisione (mensile) seguono le settimane successive; l'eventuale settimana di fine mese della prima decisione non si ripete.
6. **Periodo giudicato**: da D+2 della prima decisione al 31/12/2024; conto da contanti, si pagano le spese d'ingresso. SPY = rendimento di `Adj Close`, senza spese.
7. **Versione D**: conta il rendimento datato t con il clima calcolato alla chiusura di t-2; si usano i giorni dal primo della strategia fino a D-1. Dentro: media giornaliera strettamente sopra zero (media di x meno i contanti per 60, 88, 96, 116, 153). Meno di 63 giorni di quel clima: vale la tabella. I contanti di `contanti.py` cominciano nel 2006: prima valgono zero (tocca solo D, su 88 e 153).
8. **Cambi di clima e di strategie l'anno**: cambi fra decisioni consecutive entrate nel periodo giudicato, divisi per gli anni (giorni/252). «Accensioni e spegnimenti» = ogni strategia che entra o esce conta 1.
9. **Condizioni**: 1 = annuo composto sopra lo SPY e discesa >= quella dello SPY; 2 = annuo, Sharpe oltre i contanti sopra e discesa >= quella delle parti uguali; 3a e 3b come nelle regole (la 3b senza `contanti`); 4 = `giudizio.py` sull'esame con `contanti`, gli Sharpe delle quattro versioni e `n_versioni=4`.
10. **Clima rimescolato (solo A)**: la sequenza dei climi alle decisioni settimanali di A entrate nel periodo giudicato è ruotata di k decisioni, k intero a caso fra 26 e N-26 (generatore numpy, seme 218, 100 estrazioni con ripetizione). Disponibilità, quote, m e spese rifatte. In ogni giro lo Sharpe di A nello sconto è quello del giro; B, C, D restano le vere. Le parti uguali non dipendono dal clima.
11. **Parti uguali**: tutte le disponibili, senza tetto per strategia, stessa frequenza e stesso m (m = 1 per il confronto con C).
12. **Senza ciascuna**: la strategia si toglie dall'elenco delle accese (e dalle parti uguali); il resto invariato. È una sensibilità di A, non una versione.
13. **Controllo di `controllo.py`**: il suo `__main__` scrive nella cartella della 217, quindi si chiamano le sue funzioni con l'uscita spostata in `dati/p218/`, si confrontano le serie rifatte con quelle di `dati/p217/` e si cancellano i file di passaggio. `commissione.py` non si rilancia: 13 e 176 si prendono da `dati/p217/`.
14. **VIX**: scaricato da FRED (`dati/p218/VIXCLS.csv`, 1990-01-02 → 2024-12-31). Coincide con la copia di casa sui 6.309 giorni in comune (scarto 0). La copia di casa parte dal 2000 e non sarebbe bastata. Nessun giorno di SPY dal 2015 senza VIX.

## I costi di `stock/README.md`: dove stanno
| Voce | Dove |
|---|---|
| Commissione Alpaca 0 | niente da aggiungere |
| Tassa SEC 20,60 $/milione | dentro le serie 13, 35, 50, 56, 60, 88, 116, 153, 176 (codice delle prove); 20 e 61 e 96 hanno uno scarto per lato (0,02%, 0,05%, 0,06%) che la copre; sui cambi di quota la copre lo 0,05% del motore |
| Tassa FINRA 0,000166 $/azione venduta | **non c'era in modo esplicito**. Fondi (ETF): coperta dallo scarto per lato dentro le serie (almeno 0,01%), dove all'asta il README chiede 0. 13 e 176: **aggiunta** in `dati/p218/serie_13.csv` e `serie_176.csv`, calcolata dalla commissione per azione (differenza fra serie senza e con) per 0,000166 / (2 x 0,0043). Motore: coperta dallo 0,05% |
| Commissione 0,0043 $/azione/lato alle aste | 13 e 176: in `dati/p217/`; ETF: coperta dallo scarto delle serie (controllo della 217 nel codice `commissione.altre`); cambi di quota: 0,05% del motore |
| Scarto e slittamento | dentro le serie (uguale o più alto di quello del README; alle aste il README dice 0); cambi di quota: 0,05% sul capitale mosso per L |
| Prestito dei titoli venduti 3% | dentro 13 (3%/365), 176 (3%/360), 61 rigenerata (3%) |
| Dividendi | prezzi corretti (chi è lungo incassa, chi è corto paga) nelle serie; SPY di confronto con `Adj Close` |
| Debito 6,75% su 360 | dentro le serie con leva propria (60, 61, 116 rigenerate; 153); quote oltre il conto: `motore.simula` |
| Debito con gamba corta (il ricavato non riduce) | 61: il debito si paga su tutta la gamba lunga oltre lo SPY; 13 e 176 non hanno lunghi oltre il conto; il debito del motore più quelli interni è sempre almeno quello dei lunghi totali oltre il conto |
| Margine minimo e conto mai sotto zero | `motore.simula` ferma il conto se arriva a zero; leva al massimo 1,9 alla decisione e rientro oltre 2: con lunghi al 25% e corti al 30% il margine richiesto resta sotto il conto. Il margine titolo per titolo dentro 13 e 176 non è ricontrollato |
| Variante «debito compensato dal ricavato» (solo informazione) | **non calcolata**: le serie non danno i lunghi e i corti giorno per giorno; la lettura usata è quella prudente |
| Fuori seduta 0,10% | nessuna serie scambia fuori seduta |

## Incidenti
* Il primo comando è stato fermato dal controllo delle aree (il percorso relativo `dati/p218` è stato letto come cartella delle crypto); il seguito dello stesso invio ha salvato per errore `VIXCLS.csv` nella **radice del repository**. Lo spostamento è stato bloccato dallo stesso controllo: non è stato aggirato, il file è ancora lì e va tolto da chi può scrivere in radice. La copia usata è quella scaricata di nuovo in `stock/ricerca/dati/p218/`.
