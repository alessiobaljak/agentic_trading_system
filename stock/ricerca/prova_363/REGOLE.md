# Prova 363: l'ordine d'acquisto più in basso dopo un calo violento (ConnorsRSI con ordine limite)
Scritta il 2 gennaio 2027 (scout delle azioni), prima di ogni calcolo. Nessun rendimento guardato: solo conteggi di segnali, ordini riempiti e sedute tenute (2019 e 2022).

## Perché dovrebbe funzionare, e la fonte
* Fonte delle regole: Connors, Alvarez e Radtke, «An Introduction to ConnorsRSI», Connors Research, 2012 (libretto, https://www.qmatix.com/ConnorsRSI-Pullbacks-Guidebook.pdf, letto alle pagine 5-23 e 25-29).
  Arrivata dalle raccolte di GitHub (`sofus-nl/swing-trading-strategies`, `deodeveloper/larryconnors-trading`).
* Chi paga: chi è costretto o spinto a vendere il secondo giorno di un crollo (richiami di margine, limiti di perdita dei fondi, paura). L'ordine fermo molto sotto la chiusura compra solo se qualcuno vende a quel prezzo: si viene pagati
  per dare compratori quando non ce ne sono.
* Dichiarato dalla fonte (2001 - settembre 2012, non verificato, senza spese scritte): con l'ordine 8-10% sotto, guadagno medio per operazione fra 8% e 15%, 75-80 operazioni su 100 in guadagno, 2-7 sedute tenute. Il 2016-2024 è tutto dopo la pubblicazione.
* Parenti (solo nomi): 35, 236, 239, 238 (ritorno alla media su fondi o indici), 4 e 112 (rimbalzo fra azioni), 168, 169 e 351 (ordini limite in asta o di sera), 38. Domanda diversa: **su singole azioni, un ordine limite in seduta molto sotto la
  chiusura, solo il giorno dopo un crollo misurato con ConnorsRSI, ADX e posizione della chiusura, uscita sul recupero**.

## Dati
* `ricerca/dati/barre_tutte.parquet` (chiusure corrette e grezze, scambi in dollari; comprese le società uscite dalla borsa) e `legame_tutte.parquet` con `attacca_serie()`; le chiusure passano da `correggi()` di `ricerca/rettifiche.py`.
* Barre giornaliere di Alpaca `feed=sip`, `adjustment=all`, per massimo, minimo e apertura (il file di casa non li ha). Si scarica per anno solo chi ha almeno un giorno con ConnorsRSI sotto 10 (2.376 titoli nel 2019, 2.916 nel 2022),
  da agosto dell'anno prima a gennaio dell'anno dopo, mai oltre il 31/12/2024. Circa 100-120 richieste per anno, circa 1.000 in tutto: a 20 al minuto circa un'ora. Provato e riuscito il 2 gennaio 2027.
* Una serie di Alpaca (simbolo di oggi, senza `asof`) vale solo se le variazioni di chiusura tornano con la serie di casa (scarto oltre 3 punti in più di 3 giorni su 100: fuori, e si conta). Nel conteggio: fuori 31 su 2.376 (2019), 15 su 2.916 (2022).
* Codice del conteggio, da riusare per le formule: `ricerca/dati/p363/tmp/conta.py`. Lavorare un anno per volta (la memoria è poca).

## Universo (al giorno del segnale)
* Serie con una società (`cik`) nel legame; fuori i fondi (per nome: ETF, ETN, Fund, Trust, ProShares, Direxion, iShares, SPDR e simili, salvo «Common Stock» o «Ordinary Share») e i titoli di prova (CBX, IGZ, ZBZX, IBO fino al 2018).
* Prezzo grezzo sopra 5 $; media a 21 sedute delle azioni scambiate (dollari diviso prezzo grezzo) almeno 250.000. Barre a volume zero buttate.

## Segnale (noto dopo la chiusura del giorno t)
1. ConnorsRSI(3,2,100) = media di: RSI di Wilder a 3 sulle chiusure; RSI a 2 sulla fila di giorni in salita (positiva) o in discesa (negativa); percentuale dei 100 rendimenti giornalieri precedenti più bassi di quello di oggi. **Sotto 10.**
2. ADX di Wilder a 10 giorni sopra 30.
3. Il minimo di oggi almeno il 4% sotto la chiusura di ieri.
4. La chiusura nel quarto più basso del giorno: (chiusura - minimo) / (massimo - minimo) al massimo 0,25.

## Entrata, uscita, quote
* La sera di t si mette un ordine limite di acquisto **valido solo il giorno t+1**, all'8% sotto la chiusura di t. È riempito solo se il minimo di t+1 va **sotto** il limite (non uguale); se l'apertura è già sotto, il prezzo è l'apertura.
* 10 posti, ciascuno il 10% del conto (valore della sera), azioni intere. Ordini solo per i posti liberi, ai titoli con ConnorsRSI più basso; mai due posizioni sullo stesso titolo; nessun debito.
* Uscita: alla prima chiusura, dal giorno dell'entrata in poi, con ConnorsRSI sopra 70, si vende **all'asta d'apertura del giorno dopo** (la fonte vende alla chiusura stessa, che però si conosce troppo tardi per mandare l'ordine).
  Nessun limite di perdita e nessun limite di tempo (come la fonte). Serie che finisce con il titolo in mano: uscita all'ultima chiusura; accanto, solo come informazione, la stessa con il 50% in meno.
* Spese (`stock/README.md`): entrata con scarto 0,05%; uscita in asta senza scarto, più 0,0043 $ per azione; tassa SEC e FINRA sulle vendite. Contanti fermi con l'interesse di `ricerca/contanti.py`.

## Versioni (tre, la fissata è la A)
* **A (fissata)**: come sopra (limite 8%). Sono i valori dell'esempio del libretto (pagina 17) con l'uscita che gli autori preferiscono; non scelti da noi sui prezzi.
* B: limite 4% (più occasioni, più piccole).
* C: limite 10% (il più alto della fonte).
Accanto, solo informazione e fuori dall'esame: A con riempimento richiesto mezzo punto sotto il limite; A senza i titoli con meno di 1 milione di $ scambiati al giorno.

## Lettura ed esame (scritti prima)
* Periodo 2016-2024 (i primi segnali possibili a metà 2016: servono 100 sedute; il 2016 conta com'è). Confronto: SPY con dividendi (`SPY.csv`), stessi giorni.
* Criterio del proprietario: più dello SPY degli stessi giorni con discesa non peggiore; le due probabilità di battere lo SPY almeno 0,80 (`prova_001/esame.py` con `contanti=`, `sharpe_versioni=`, `n_versioni=3`).
* **Esame intero, obbligatorio** (`ricerca/giudizio.py`): nessun anno del 2016-2024 in perdita oltre gli interessi sui contanti, t robusto da 3, probabilità da 0,80.
* Segnale rimescolato (200 giri): stessi giorni e stesso numero di ordini, titoli presi a caso fra quelli scaricati quell'anno che quel giorno hanno prezzo e scambi richiesti e stanno nello stesso quinto di variabilità a 100 giorni del titolo vero;
  stesso limite e stessa uscita. Il criterio (più dello SPY con discesa non peggiore) deve passare al massimo in 5 giri su 100.
* 2025-2026, stesso codice e solo se passa tutto: A rende più dello SPY degli stessi giorni con discesa non peggiore, nessuno dei due anni in perdita oltre gli interessi, almeno 50 operazioni.
* La fa fallire: ordini riempiti soprattutto nei crolli che continuano; guadagno medio netto sotto circa 1,8% per operazione; un anno in perdita; il vantaggio che sparisce chiedendo mezzo punto in più sotto il limite.

## Coerenza con l'esame
Non tiene la borsa sotto: sta quasi sempre in contanti (in media 1-2,5 posti occupati) e guadagna solo sui rimbalzi dopo vendite violente, che ci sono anche negli anni in discesa (2022: più occasioni del 2019). Il rischio vero è un crollo lungo in cui tutti i posti si riempiono insieme.

## Conto a mente
A: circa 75 operazioni l'anno (51 nel 2019, 94 nel 2022) × 10% del conto. La fonte dice circa 10% a operazione; prendendone un quinto (2% netto): 75 × 2% × 10% = 15% l'anno, più circa 1,5% di interessi sui contanti, circa 16% contro uno SPY medio di 13-15%.
Arriva di poco; se fosse metà della fonte (5%) farebbe circa 38%. Le spese tolgono meno di 1 punto l'anno.

## Casi contati
| Anno | giorni-titolo con ConnorsRSI sotto 10 | segnali con tutti i filtri (titoli) | operazioni A (10 posti) | B | C | ordini A | sedute tenute A |
|---|---|---|---|---|---|---|---|
| 2019 | 10.183 | 1.459 (890) | 51 | 167 | 26 | 900 | 6,2 |
| 2022 | 18.314 | 3.466 (1.690) | 94 | 204 | 59 | 883 | 7,2 |
Senza il tetto dei 10 posti A riempirebbe 69 e 311 ordini. Nel 2022 fino a 62 riempimenti in un solo giorno: il tetto conta. Segnali in 216-220 giorni l'anno.
**Minimo**: A almeno 350 operazioni nel 2016-2024 e almeno 25 in ogni anno intero 2017-2024; sotto, la prova è «casi insufficienti».

## Con 10.000 $
Nessun riempimento contato ha un prezzo grezzo sopra 1.000 $ (quota per posto): si aprono tutte.

## Dieci casi letti a mano (2019, A): titolo, giorno del segnale, chiusura di t, minimo di t+1
WATT 27/2 (scorporo inverso dopo: prezzi corretti alti), calo da 6.018 a 3.726 corretto, minimo 3.360; RAD 17/7 7,79 -> 7,15; VHC 1/8 37,38 -> 34,02; TWST 2/8 29,95 -> 27,35; PRMW 5/8 12,09 -> 9,82;
DXCM 6/9 40,12 -> 36,21; URGN 23/9 33,13 -> 29,73; CYRX 7/10 13,59 -> 12,40; EXTN 18/11 6,84 -> 5,97; AMR 18/11 7,85 -> 6,63. Tutti crolli veri di uno o più giorni. Nel 2022 letti anche MRTX 6/12 (crollo su un risultato clinico) e CFLT 9/5.
Difetto da gestire: i prezzi corretti molto alti per scorpori inversi successivi non vanno usati per le quote intere (si usa il prezzo grezzo).
