# Prova 66: risultati (15 dicembre 2026)

## Riepilogo
**Nessuna delle 6 varianti è promettente.** Le migliori (1, 3 e 5) perdono nel 2020 (−1,1%, −2,0%, −1,3%); la 5 anche nel 2021 (−0,0%). Le altre falliscono anche t e sconto.
Il punto vero: queste varianti **investono pochissimo** (posizioni in media 1,5-3 su 20 possibili, esposizione media circa 2% del capitale, massima 30-40%). Lo Sharpe alto (1,25-1,77) viene quasi tutto dai contanti a `DTB3`: **sopra i contanti lo Sharpe è 0,02 (V1), 0,01 (V3), −0,02 (V5)**.
Il premio per posizione c'è e somiglia alla letteratura (V1: +2,4% medio per i 49 titoli usciti dalla borsa in circa 79 giorni, circa 11% l'anno sul capitale impegnato) ma pesa il 5% del capitale per posizione, con 2-3 posizioni aperte: non muove il conto.
Il controllo «tenere lo stesso titolo» (V6, tutti i salti ≥15% con volume, fino a 20 posizioni) fa +19,8% l'anno ma con discesa −61%, 2022 a −25%, Sharpe 0,73, t robusto 2,00: il filtro inchiodato toglie il rischio e con lui il rendimento.

## La prova come è scritta (citata) e scala di tempo
Regole: `stock/ricerca/prova_066/REGOLE.md` (commit 960114b dato dal brief; non controllato da me, il log di git è bloccato dall'area). Citazioni: «Giorno D = giorno di borsa con rendimento chiusura-chiusura ≥ +15% [...] e volume ≥ 5 volte la mediana del volume dei 60 giorni prima, e prezzo di chiusura prima del salto ≥ 3 $»; «Prezzo inchiodato: nei 5 giorni D+1 … D+5 ogni rendimento [...] ≤ 1,0% e ogni giorno ha (Massimo − Minimo)/Chiusura ≤ 2,0%, e |Chiusura(D+5)/Chiusura(D) − 1| ≤ 2,5%»; «La decisione è presa alla chiusura di D+5; ordine d'acquisto all'apertura di D+6»; 5% del capitale per titolo, al massimo 20 insieme.
Scala di tempo: eventi (un'entrata e un'uscita per accordo, tenuta H = 126 o 252 giorni di borsa); conto sui giorni di borsa (252 l'anno), dal 4 gennaio 2016 al 31 dicembre 2024 (nessun dato dal 2025).

## Implementazione (file, commit)
`stock/ricerca/prova_066/`: `scarica.py` (elenco dei dati, nessuno scarico), `prova.py`, `VERIFICA.md` (letture scelte prima di ogni rendimento), `test_prova066_regole.py` (10 test, passano), `risultati/` (`varianti.csv`, `varianti.json`, `controllo_dati.md`, `eventi_v1..6.csv`, `rendimenti_giornalieri.csv`, `elenco_dati.csv`). Nessun commit (come chiesto): il codice sta nell'albero di lavoro sopra il commit delle regole 960114b. Esame: `prova_001/esame.py` (ritardi 20, giorni efficaci), sconto `prova_018/conto.py` con N = 9, accanto N = 6 e N = 71.

## Varianti provate
6 (tutte e sole quelle scritte). Registro: `stock/ricerca/prova_066/risultati/varianti.csv`: **12 righe**. La prima corsa ha scritto 6 righe con un errore mio (giorni senza barra davano valori vuoti, serie quasi solo contanti); le righe non si cancellano. Valide sono le ultime 6 (la nota lo dice). Nessun parametro è stato cambiato dopo aver visto un risultato.

## Risultati (netto, con contanti a DTB3; 2016-2024)
| Variante | Accordi | Sharpe | Annuo comp. | Discesa | t robusto | 2018 | 2020 | 2021 | 2022 | Anni negativi | Prob. con sconto N=9 (N=6 / 71) | Batte V6 | Batte SPY stessa esposizione |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 salto 15%, H 126 | 70 | 1,25 | 2,03% | −4,6% | 4,57 | +2,4% | −1,1% | 0,0% | +1,7% | 2020 | 0,92 (0,95 / 0,56) | 0,93 | 0,85 |
| 2 H 252 | 70 | 0,83 | 1,69% | −5,5% | 2,84 | +2,4% | −0,2% | 0,0% | −1,7% | 2020, 2022 | 0,59 (0,70 / 0,15) | 0,62 | 0,61 |
| 3 stop −15% | 70 | 1,77 | 2,02% | −3,4% | 4,69 | +2,4% | −2,0% | 0,0% | +1,9% | 2020 | 0,93 (0,95 / 0,80) | 0,94 | 0,92 |
| 4 filtro largo | 149 | 0,55 | 2,42% | −14,5% | 1,61 | +4,9% | −2,7% | +0,5% | −0,6% | 2020, 2022 | 0,29 (0,40 / 0,04) | 0,31 | 0,27 |
| 5 salto 25% | 43 | 1,60 | 1,99% | −3,6% | 5,68 | +2,3% | −1,3% | −0,0% | +2,3% | 2020, 2021 | 0,98 (0,99 / 0,84) | 0,98 | 0,84 |
| 6 controllo, stesso titolo | 357 | 0,73 | 19,75% | −61,4% | 2,00 | −2,0% | +126,3% | +17,7% | −25,4% | 2022 | 0,47 (0,59 / 0,10) | non c'è | 0,39 |

Sconto: V = dispersione di 2 gruppi per correlazione (soglia di Sharpe di confronto 0,75 con N = 9). Costo medio: 0,14% del valore della posizione per giro (circa 0,007% del capitale per posizione); costo annuo 0,03-0,12% del capitale (V6 0,27%); con scarto 0,10% per lato lo Sharpe resta 1,21 (V1), 1,72 (V3), 1,57 (V5).
**Sopra i contanti** (composto): V1 2018 +0,4%, 2020 −1,5%, 2021 0,0%, 2022 −0,3%, Sharpe 0,02; V3 2020 −2,4%, Sharpe 0,01; V5 Sharpe −0,02.
**Accordi** (V1, 70): 2016: 1, 2017: 1, 2018: 8, 2019: 10, 2020: 10, 2021: 8, 2022: 17, 2023: 6, 2024: 9; anni con meno di 3 accordi: 2016 e 2017 (V5 anche 2016). Usciti dalla borsa 49 su 70 (V2: 60), scarto medio all'uscita +2,37% (V3 +2,36%, V5 +1,66%, V4 +2,60%); tenuta media 79 giorni (V2 103); accordi falliti (un giorno oltre −15% dopo l'ingresso) 2 su 70 = 2,9% (V2 3, V4 11 = 7,4%, V6 112 = 31%); stop scattato 4 volte nella V3. Correlazione con lo SPY 0,42-0,55 (V6 0,53). Posizioni aperte in media V1 2,4 (massimo 9), V4 6,2 (massimo 14), V6 18,9 (massimo 20); esposizione massima V1 40%, V6 100% (76 posizioni ridotte per mancanza di capitale: nessun prestito).
Confronto accanto, SPY con la stessa esposizione: Sharpe 0,87 (V1), 0,83 (V3), 1,21 (V5), 0,82 (V6).

## Variante migliore e sua sensibilità
Per Sharpe V3 (stop −15%, 1,77; lo stop scatta 4 volte e toglie i 2 accordi falliti della V1); per probabilità con sconto V5 (0,98, 43 accordi). **Nessuna passa «ogni anno positivo»** (2020 negativo in V1, V3, V5; V5 anche 2021 per −0,0%). Sensibilità: la tenuta lunga (V2) peggiora tutto (2022 −1,7%); il filtro largo (V4) porta dentro accordi con pagamento in azioni e scende a Sharpe 0,55, discesa −14,5%; salto 25% e stop migliorano di poco. Nessuna variante vicina cambia l'esito.

## Anomalie e possibili errori di motore o dati
* Errore mio nella prima corsa (NaN nei giorni senza barra; corretto riportando avanti la chiusura, come la prova 64): 6 righe vecchie in `varianti.csv`, segnalate.
* Dati: 2.356 simboli con raw e all (le regole dicono circa 2.369); 33.238 righe con volume 0 o prezzo non positivo tolte; il simbolo DJT scarta 19 giorni D per «primo giorno senza volume» (probabile vero riuso del simbolo).
* Esposizione media di 1,5-3 posizioni (circa 2% del capitale): lo Sharpe della serie intera è in pratica quello dei contanti, con volatilità minuscola; il t robusto è alto ma senza significato economico (sopra i contanti nulla).
* Il filtro base lascia fuori quasi tutti gli accordi con azioni; il largo li porta dentro e perde.
* Il campione sono i titoli già in `dati/` (451 spariti prima di dicembre 2024): molti accordi veri mancano (limite scritto nelle regole).

## Varianti non previste che proporrei (non eseguite)
1. Peso per accordo molto più grande (per esempio capitale diviso fra gli accordi aperti, con un tetto), perché con il 5% e 2 posizioni medie il premio non muove il conto: è una variante di dimensione, non di segnale.

## Domande aperte
* Con 5% a posizione e 2,4 posizioni in media la strategia non può rendere più di pochi decimi di punto l'anno sopra i contanti: la dimensione scritta è voluta o va letta come «capitale diviso fra gli accordi aperti»? Non l'ho cambiata.
* Il confronto con V6 si batte facilmente per Sharpe (V6 ha discesa −61%): V1, V3, V5 lo battono con probabilità 0,93-0,98 senza significato economico. Basta per l'esame, o serve anche un confronto con V6 scalata alla stessa volatilità?
* Lettura 8 di VERIFICA.md (le uscite entro 20 giorni dopo D+6 entrano comunque; salta solo la fine dei dati): da confermare.
* Costi dello SPY nel confronto (0,01% + 0,01% per lato): non scritti nelle regole.
* Il registro ha 12 righe invece di 6 per l'errore della prima corsa: vanno bene così?

## Letture delle regole che ho dovuto scegliere
Tutte in `VERIFICA.md` (17 punti): evento con dati fino a D+5; frazionamento con soglia 1%; D−1 deve essere il giorno di borsa prima; tolte tutte le righe con volume 0; regola dei simboli riusati; le uscite entro 20 giorni entrano (salta solo la fine dei dati); posti pieni = saltato per sempre, ordine alfabetico a parità; nessun prestito (quota ridotta); nessuna tassa SEC; costi dello SPY; stop controllato da D+6; serie dal 4 gennaio 2016 con anche i giorni di soli contanti; V6 senza il suo confronto.
