# Prova 231: le vendite obbligate dei fondi a volatilità fissa. Risultati (30 dicembre 2026)

## Riepilogo
**Non passa.** La versione fissata A fallisce tutte e quattro le condizioni della lettura. **Esame intero: no** (t robusto 1,92 sotto 3; due anni in perdita, 2018 e 2022). Contando col guadagno composto del conto oltre gli
interessi gli anni in perdita sono tre: 2018, 2020 e 2022. Nel 2016-2024 da 10.000 $: A 29.602 $, SPY 33.525 $. Il 2025-2026 non è stato aperto né letto.

## La prova come è scritta e scala di tempo
`REGOLE.md` (già nel repository, non modificato). Segnale: «s(t) = radice(252 × max(media pesata esponenziale dei quadrati dei rendimenti logaritmici con fattore 0,94; la stessa con 0,97)). w(t) = min(1,5; 0,10 / s(t))»;
«f(d) = w(d−2) − w(d−3)»; «vendita grande» se f(d) ≤ −0,05. A: «se c'è una vendita grande in arrivo: SPY 50% [...] Altrimenti, se c'è stata una vendita grande in una delle ultime 5 chiusure (t compresa): SPY 150%. Altrimenti SPY 100%».
Scala giornaliera, ordini all'asta di chiusura. Periodo: 4/1/2016 - 31/12/2024, 2.264 sedute.

## Implementazione
`dati.py` (caricamento e controlli), `prova.py` (segnale, conto, lettura), `verifiche.py` (rifacimento), in questa cartella. Nessun salvataggio in git per incarico: in `varianti.csv` c'è l'impronta dei file. Seme 231.
Ambiguità chiuse prima di ogni rendimento in `AMBIGUITA.md`, con il posto di ogni costo.

## Varianti provate
Tre versioni (A, B, C), più il confronto col semplice calo e le tre versioni sul 1994-2015 (solo informazione): sette righe in `varianti.csv`. Nessun'altra variante, nessuna esecuzione da ripetere nel registro.

## Risultati (2016-2024, da 10.000 $, con tutte le spese)
| | Finale | Annuo composto | Discesa più grande | Sharpe oltre i contanti | t robusto | Prob. Sharpe sopra SPY | Prob. differenza (sconto 3) | Prob. esame (sconto 3) | Anni in perdita (somma / composto) |
|---|---|---|---|---|---|---|---|---|---|
| **A** | 29.602 $ | 12,84% | -43,0% | 0,61 | 1,92 | 0,35 | 0,26 | 0,94 | 2018, 2022 / 2018, 2020, 2022 |
| B | 33.199 $ | 14,29% | -32,5% | 0,75 | 2,48 | 0,52 | 0,36 | 0,98 | 2018, 2022 / 2018, 2022 |
| C | 29.892 $ | 12,96% | -43,9% | 0,60 | 1,94 | 0,34 | 0,28 | 0,94 | 2018, 2022 / 2018, 2020, 2022 |
| SPY | 33.525 $ | 14,41% | -33,7% | 0,73 | | | | | |

Nessuna versione rende più dello SPY. B ha una discesa un po' più piccola ma rende 0,12 punti l'anno in meno.

### La lettura, sulla A
| Condizione | Numero | Esito |
|---|---|---|
| 1. Rende più dello SPY con discesa non peggiore | 12,84% contro 14,41%; -43,0% contro -33,7% | no |
| 2. Due probabilità almeno 0,80 | 0,35 e 0,26 | no |
| 3. Segnale rimescolato: il criterio 1 passa al massimo in 5 giri su 100 | passa in 24; 84 giri su 100 rendono più della A | no |
| 4. Esame intero | t robusto 1,92; probabilità 0,94; anni in perdita 2018, 2022 | no |

### Anno per anno (rendimento composto del conto, senza togliere gli interessi)
| Anno | A | B | C | SPY |
|---|---|---|---|---|
| 2016 | 14,3% | 12,1% | 14,2% | 12,0% |
| 2017 | 24,0% | 20,9% | 24,8% | 21,7% |
| 2018 | -2,6% | -1,2% | -6,0% | -4,6% |
| 2019 | 28,7% | 27,9% | 32,0% | 31,2% |
| 2020 | -0,1% | 18,6% | -0,3% | 18,3% |
| 2021 | 34,8% | 26,7% | 37,0% | 28,7% |
| 2022 | -25,0% | -18,3% | -24,8% | -18,2% |
| 2023 | 22,2% | 24,6% | 23,7% | 26,2% |
| 2024 | 35,1% | 26,7% | 33,1% | 24,9% |

### Spese e segnale
A: 221 cambi di quota, spese in tutto 69 $, in media 0,0018% del conto per cambio; debito 0,47% l'anno; senza alcuna spesa né interesse sul debito 13,43% l'anno (ancora sotto lo SPY). Giorni al 50%: 175; al 150%: 311.
Margine: minimo 2,1 volte il richiesto, nessuna chiusura forzata, mai sotto neppure al minimo del giorno.
Il prezzo delle 15:45 cambia il segnale rispetto alla chiusura vera 34 volte (14 allarmi in più, 20 mancati, su 96 vendite grandi).

### Cosa la farebbe fallire (scritto prima)
* Rimbalzo mentre si sta al 50%: nei 175 giorni lo SPY ha reso in media +0,03% al giorno (tutti i giorni: +0,06%); somma delle differenze A meno SPY in quei giorni -2,0 punti.
* 150% in mezzo al crollo: nei 311 giorni lo SPY ha reso in media -0,01% al giorno; somma delle differenze -6,5 punti. Marzo 2020 (19/2-30/4): A scende del 42,8%, lo SPY del 33,7%.
* Uguale al semplice calo: peggio del semplice calo (sotto).

### Accanto, solo informazione
* A comandata dal semplice calo (soglia -1,86% logaritmico, 96 giorni, scelta a posteriori): 16,83% l'anno, discesa -22,3%, Sharpe 0,86, t 3,06, probabilità sullo SPY 0,67 e 0,61, anni in perdita 2018 e 2022 (esame: no). Il flusso calcolato
  non aggiunge niente rispetto al semplice calo. Non è una strategia provata: la soglia è scelta guardando tutto il periodo.
* 1994-2015 (chiusure al posto delle 15:45, contanti a zero prima del 2006): SPY 8,93% con discesa -55,2%; A 8,78% e -59,8%; B 8,55% e -54,9%; C 9,15% e -60,1%.

## Variante migliore e sensibilità
Fra le tre, B (solo difesa): 14,29% l'anno, -32,5%, Sharpe 0,75; non passa. A e C sono quasi uguali fra loro: la parte al 150% è quella che peggiora rendimento e discesa. La lettura resta sulla A.

## Anomalie e possibili errori di motore o dati
* Nessun errore trovato in motore o dati. Rifacimento della A da f(d) come scritto nelle regole: quote uguali in tutti i 2.264 giorni; rendimento senza spese d'asta 12,89% contro 12,84% col conto.
* Un comando è stato fermato dal controllo delle aree (nome di file senza percorso completo, letto come file delle crypto); non era stato eseguito nulla; ripetuto con lo stesso strumento e il percorso completo.
* L'esame somma i rendimenti giornalieri: nel 2020 la A e la C risultano non in perdita con la somma e in perdita col composto.
* Il rendimento dei contanti di Alpaca non è verificato (la prova li fa rendere come i buoni a 3 mesi, come dicono le regole).

## Non verificato
Parametri del modello S&P (dichiarati «probabili» nelle regole); valori delle tasse SEC e FINRA, margine e interesse sul debito di Alpaca (come in `stock/README.md`); prezzo d'asta senza scarto sul conto demo; revisione indipendente; 2025-2026.

## Varianti non previste che proporrei
Nessuna.

## Domande aperte
Nessuna.

## Letture delle regole scelte
Le undici di `AMBIGUITA.md` (formula, prezzo delle 15:45, prima decisione, finestra delle 5 chiusure e sua applicazione a C, ribilancio giornaliero, inizio del conto, contanti, rimescolamento, semplice calo, due probabilità, discesa).
