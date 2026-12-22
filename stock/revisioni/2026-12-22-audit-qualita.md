# Controllo di qualità dell'area azioni, 22 dicembre 2026 (richiesto dal proprietario)

Fatto dalla sessione principale, che ha scritto parte del codice: non è una revisione indipendente. La parte indipendente (demo e paper) è in fondo.

## Esito in breve
I calcoli e i prezzi delle strategie che contano reggono. Trovati e corretti: pagina «Strategie» ferma alla prova 116, tre test superati dai fatti,
la prova 140 mancante dall'elenco. Un solo numero già detto al proprietario era sbagliato: gli interessi del prestito finto (sotto).

## 1. Le sette promosse rifatte da zero
Codice nuovo, prezzi scaricati adesso da Yahoo, Cboe e FRED (`repro_audit_*.py`); 2016-2024, sul conto.

| Strategia | Salvata | Rifatta | Somiglianza giorno per giorno | Nota |
|---|---|---|---|---|
| 13 | lordo 11,17% | lordo 11,17% | 1,000 | stessi dati di Alpaca, codice nuovo; 2.011 giorni comuni su 2.036 |
| 20 | 9,94% | 9,67% | 0,988 | differenze dai prezzi di Alpaca di marzo-aprile 2020 (trappola 48) e dalla finestra di Natale 2024, che nei dati di allora non si vedeva |
| 50 | 10,26% | 10,11% | 1,000 | |
| 56 | 12,31% | 12,57% | 0,999 | |
| 88 | 4,38% | 2,42% | 0,998 | la salvata ha dentro gli interessi dei contanti, la rifatta no |
| 96 | 12,43% | 12,30% | 0,999 | |
| 116 | 14,05% | 14,01% | 0,997 | la GEX del 2016-2020 resta non dimostrata (prova 145) |

## 2. I prezzi
* 13: 126.894 notti di 59 azioni a caso, Alpaca contro Yahoo: scarto tipico 0,0015%, scarto medio con segno zero; 43 notti oltre il 3% di scarto.
* Le notti estreme non fanno il guadagno: tagliando ogni notte a ±30% il lordo passa da 11,17% a 10,85%, a ±15% a 10,41%. Senza i 10 titoli migliori
  restano 63 punti su 86.
* Fiserv, Meta, WTW e Block (simboli cambiati) sono continui nei dati della 13: la trappola 51 riguarda solo l'archivio della 134.

## 3. Il conto demo
Letto direttamente da Alpaca: 82,0771 SPY, contanti 40.128,85 $, due ordini eseguiti a 731,02 e 727,88 $. Uguale ai nostri file al centesimo.

## 4. Test
141 file di controlli: 136 passati, 5 no. Tre erano vecchi (40, 62, 84: davano per chiuse prove aperte il 17 dicembre), corretti e ripassati. Due (130, 132) non
si possono rifare qui perché i loro archivi grandi sono stati tolti dal disco; sono prove già «non provate» per i dati.

## 5. Registro e lavori automatici
* 150 prove, 150 righe, 150 file di regole. 140 aggiunta all'elenco. Nessuna chiave o indirizzo nel repository (area azioni).
* Tre lavori automatici accesi (giro del demo, idee, riepilogo del lunedì), ultimo giro riuscito per tutti e tre; gli altri sono spenti.
* Pagina «Strategie» ferma alla prova 116 dal 20 dicembre: corretta, ora si rifà a ogni aggiornamento della pagina del demo.

## 6. Da sapere (aperti)
* **Medio: la 50 dipende dal giorno d'ingresso.** Con un giorno di attesa, come la regola, fa 12,5% l'anno dal 2025; entrando subito 3,6%. Nel 2016-2024 10,1% e
  11,2%. Un vantaggio vero non dovrebbe cambiare così: il 2025-2026 della 50 vale poco come conferma.
* **Medio: 24 dicembre**, borsa chiusa alle 13:00: il giro delle 15:32 trova chiuso e salta (scritto nel README). Se il 23 il segnale della 50 dice «fuori», si vende il 28.
* Basso: solo la 13 e la 88 hanno t sopra 3; con i giorni veri come tetto 3,34 e 3,01.
* Basso: 249 MB di file dell'area nel repository, in gran parte cache della prova 31.

## 7. Controllo indipendente di demo e paper (agente separato, sola lettura, nessuna indicazione sul risultato atteso)
Nessun problema Alto: ordini, valori delle parti, regole e linea della 13 a leva 2 giusti (112 controlli passati e simulazioni con dati finti).

| Problema | Peso | Fatto |
|---|---|---|
| Un giro a borsa chiusa (24/12) scrive righe con la data della seduta dopo: la pagina avrebbe mostrato «ultimo giro 28/12» e parti «ferme» | Medio | la pagina ignora quelle righe e salta le sedute corte; **resta in `demo2/esegui.py`** la data sbagliata nel giornale (percorso degli ordini: nel prossimo gruppo di modifiche, con live-path-reviewer) |
| «Contanti non usati 50.000 $» falso a leva 2 | Medio | ora «Contanti nel conto» 40.129 $, uguale ad Alpaca |
| Lo stato del paper tagliato a 30 righe perdeva in silenzio le ultime decisioni | Medio | tolto il taglio |
| Interessi: si pagano sul debito delle parti messe insieme (9.871 $), quindi **1,85 $ al giorno**, non 5,60 (né 5,97) come scritto al proprietario | Basso | corretto nella pagina e detto al proprietario |
| Schede della 13 sparivano se lo SPY era indietro di un giorno | Basso | confronto fino all'ultimo giorno comune |
| «Valore di oggi» era il valore delle 15:32 | Basso | ora «Valore all'ultimo giro» |
| I testi dicono 15:40, il giro parte alle 15:32 | Basso | lasciato |

