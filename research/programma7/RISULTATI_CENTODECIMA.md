# Risultati della prova 172 (GH): G1 su Hyperliquid (A) e metà e metà con Binance (B)

Esecuzione del 4 dicembre 2026. Regole: `CENTODECIMA.md` con «Chiusura delle ambiguità» (commit 24ff780). Numeri completi: `risultati_centodecima/esame.json`.

## Riepilogo
* **A (G1 solo su Hyperliquid): NON PROMETTENTE.** Netto -5,0% l'anno, anni 2024 -14,0%, 2025 +4,5%, 2026 -5,6%; Sharpe -0,18; t robusto -0,27; probabilità che non sia fortuna 0,004 (regola di prima 0,000).
* **B (metà Binance, metà Hyperliquid): NON PROMETTENTE.** +21,7% l'anno, ogni anno positivo, Sharpe 1,02, t robusto 1,41 (sotto 3), probabilità 0,215 (regola di prima 0,075).
* **B non migliora la strada rispetto a G1 solo su Binance** (nessuna delle tre condizioni): G1 sulle stesse 144 settimane ha Sharpe 2,34, discesa -17,9%, +58,9% l'anno.
* Varianti provate: 2 (A, B) più 3 controlli che non contano. Tutte e 22 le monete mancanti scaricate.

## La prova come è scritta (citata, non riformulata) e scala di tempo
«G1 solo su Hyperliquid, capitale tutto lì» (A); «metà Binance, metà Hyperliquid: ogni settimana il netto è 0,5 × (G1 su Binance, serie `settimane_G1.csv.gz`) + 0,5 × (A)» (B). Decisione ogni giorno alle 00:00 UTC, segnale meno il funding dei 7 giorni prima, banda 20%/40%, volatilità a 30 giorni, pesi con l'inverso della volatilità, ogni lato al 100%; universo: le 100 con più volume (mediana 30 giorni, volume in monete × chiusura) con almeno 200 giorni di storia e mediana da 1 milione di dollari; almeno 20 monete valide; primo giorno quando le valide sono almeno 40. Spese: 0,045% a mercato per lato più scarto (0,01% BTC, ETH, SOL; 0,02% le altre e le 22 senza simbolo). Esame dal 1° gennaio 2024 al 28 settembre 2026 (144 settimane). **Scala di tempo**: decisione e conto giornalieri, esame sulle settimane lunedì-domenica.

## Implementazione (file, commit)
* `research/programma7/centodecima_dati.py` (scarico delle 22 monete, riprende dai file già scaricati), `research/programma7/centodecima.py` (prova). Nessun commit (richiesto: non committare); il registro delle varianti registra il commit di partenza.
* Copie nei miei file (non toccati i motori): `universo_lunedi` con 1 milione, `pesi_banda` con la soglia come parametro, `conto` con costo a vettore o a matrice. Con 20 monete e costo a vettore le copie sono identiche a `ventiquattresima.pesi_banda` e `terza.conto` (controllo con `assert` sui primi 400 giorni, passato). Le altre parti sono quelle di G1: `ottava.sigma_30`, `sesta.funding_7`, `seconda.rendimenti`.
* Dati nuovi: `research/data/centodecima/` (fuori da git). Riepilogo dello scarico: `risultati_centodecima/scarico_22_monete.json`. 429 incontrati: 23 (la pausa si è adattata).
* Seme: 2026 (solo per il campionamento a blocchi, descrittivo). Il resto è deterministico. Tempo del calcolo: circa 40 secondi.

## Varianti provate
5 righe in `research/trials/centodecima.csv`: **A**, **B** (le due varianti), e tre controlli che non contano (`A_controllo_ferma_20_39`, `A_controllo_scarto_severo`, `B_controllo_senza_costo_spostamento`). Una sola esecuzione, nessun parametro cambiato dopo i numeri.

### Dati e monete valide per anno (scritti prima dei risultati)
* Monete nei dati: 235 (213 abbinate + 22 scaricate ora, **22 su 22 riuscite**, nessuna non scaricabile). Le monete ritirate già tolte dalla lista di Hyperliquid non si possono scaricare: **limite** (non si sa quante siano). Delle 22 nuove, solo 4 entrano nell'universo (MNT, kNEIRO, PURR, PAXG; 798 giorni-moneta su 53.614 totali, 1,5%).
* **Primo giorno di decisione: 1° gennaio 2024** (non il 27 dicembre 2023, vedi scelte): le settimane dell'esame partono quindi senza riscaldamento della banda.
* Giorni dell'esame 1.008 (sopra la soglia di arresto 250). Monete valide: 2024 su 366 giorni, mediana 42, minimo 35, massimo 78; 2025 su 365 giorni, mediana 56, minimo 42, massimo 78; 2026 su 277 giorni, mediana 52, minimo 43, massimo 65. **Giorni con 20-39 monete: 98** (14 lunedì), ultimo il 22 settembre 2024; mai sotto 20. Le 100 monete non si raggiungono mai.
* Campione di meno di 3 anni (2 anni e 9 mesi): giudizio più debole di G1 (5 anni e mezzo).

## Risultati (stesse 144 settimane, dal 1° gennaio 2024)
| | A | B | G1 Binance (limite) | G1 Binance (mercato) |
|---|---|---|---|---|
| Rendimento l'anno | -5,0% | +21,7% | +58,9% | +56,2% |
| 2024 / 2025 / 2026 | -14,0 / +4,5 / -5,6% | +21,8 / +33,3 / +6,3% | +68,0 / +72,5 / +28,5% | +65,4 / +69,2 / +26,4% |
| Anni composti (non ufficiali) | -17,9 / +1,7 / -6,9% | +20,6 / +37,3 / +3,5% | | |
| Sharpe (52 settimane) | -0,18 (365 giorni: -0,17) | 1,02 | 2,34 | 2,24 |
| Discesa massima (settimanale composta) | -42,6% | -23,2% | -17,9% | -18,6% |
| t semplice / t robusto | -0,30 / -0,27 | 1,69 / 1,41 | | |
| Settimane efficaci (di 144) | 121 | 100 | | |
| Sharpe corretto, regola in vigore | 0,004 | 0,215 | | |
| Sharpe corretto, regola di prima | 0,000 | 0,075 | | |
| Costo medio l'anno (sul capitale) | 8,9% | 13,1% (di cui 5,2% lo spostamento) | 6,9% | |
* Mazzo dell'esame: 297 serie, 205 famiglie, V con 154 valori, deviazione 0,575. A e B finiscono nella stessa famiglia (da sole). Controllo con 13 ritardi: t robusto A -0,27, B 1,27 (non cambia).
* A, scomposta: funding incassato +25,8% l'anno, prezzo -21,9%, spese 8,9%; giro 139 volte il capitale l'anno; in posizione in media 29 monete; mai fermo; peggior giorno -6,6%; peggior settimana -11,0% (B -8,5%, G1 -9,4%); peggior mese -16,5% (B -13,9%, G1 -11,0%). Nessuna liquidazione simulata.
* Correlazione settimanale **A con G1 (limite) 0,27** (con G1 a mercato 0,27): sotto 0,8, c'è diversificazione, ma A non guadagna.
* **Le tre condizioni di «migliora la strada» (B contro G1, stesse 144 settimane): tutte e tre NO.**
  1. Sharpe: B 1,02 contro G1 2,34 (serve B sopra): NO.
  2. Discesa massima: B -23,2% contro G1 -17,9% (serve B meno profonda): NO.
  3. Peggior anno: B sotto G1 di 46,2 punti nel 2024, 39,2 nel 2025, 22,2 nel 2026 (serve non oltre 5 punti): NO.
  Differenza di Sharpe B meno G1 -1,33, con intervallo a blocchi di 4 settimane (seme 2026) da -2,18 a -0,52: sempre negativa.

### Controlli che non contano
* **A ferma nei giorni con meno di 40 monete**: -7,4% l'anno, Sharpe -0,27, discesa -45,8%, 2024 -20,3% (peggio di A).
* **Scarto severo** (0,05% fuori dalle 30 monete più scambiate): -6,6% l'anno, Sharpe -0,23 (A -5,0%): lo scarto pesa poco, il difetto è il segno del prezzo.
* **B senza il costo dello spostamento** (1 USDT ogni lunedì): +26,9% l'anno, Sharpe 1,26, anni +27,0 / +38,5 / +11,5%. Non cambia nessuna delle tre condizioni.

## Variante migliore e sua sensibilità alle varianti vicine
Fra A e B, B ha i numeri migliori solo perché metà è G1 su Binance; **B è peggio di G1 da solo** su ogni misura. Nessuna ricerca di parametri (non prevista). I controlli vicini (ferma sotto 40, scarto severo, B senza costo) danno lo stesso verdetto.

## Anomalie e possibili errori di motore o dati
* Nessun errore di motore o dati trovato: 0 candele non a mezzanotte, 0 duplicate, 0 funding senza candele, 22 su 22 scaricate; le copie dei pezzi di G1 coincidono con gli originali.
* 181 rendimenti giornalieri (apertura su apertura) sopra il 50% dal 2024 nel pannello (massimi HYPER +365% il 10 luglio 2025, PNUT +363% il 13 novembre 2024): sono salti di prezzo di monete piccole, non verificati uno per uno; il peggior giorno di A (-6,6%) dice che non hanno distrutto il conto.
* Il funding di Hyperliquid per le 41 ritirate continua a zero dopo l'ultima candela (visto in verifica): non crea guadagno.
* Il costo di 1 USDT ogni lunedì pesa il 5,2% l'anno (0,1% a settimana su 1.000 USDT): non è trascurabile come scritto nelle regole; il controllo senza costo lo mostra.

## Varianti non previste che proporrei (non eseguite)
Nessuna. A perde sul prezzo (-21,9% l'anno) più di quanto incassa dal funding (+25,8%) con spese dell'8,9%: su un periodo di 2 anni e 9 mesi e poche monete (mediana 50) non vedo una variante con un perché forte oltre a quelle già escluse dal metodo.

## Domande aperte
1. Il primo giorno di decisione è il 1° gennaio 2024 e non il 27 dicembre 2023 (vedi scelta 1): la sessione principale conferma che con l'universo del lunedì va bene così?
2. I giorni con 20-39 monete sono 98 (14 lunedì) e non 84: confermare che la differenza con la verifica (universo ricalcolato ogni giorno) è accettata.
3. Le monete già ritirate dalla lista `meta` di Hyperliquid non sono scaricabili e restano un limite non misurabile.

## Letture delle regole che ho dovuto scegliere
1. **Universo**: l'insieme delle 100 si calcola il lunedì (come G1, come scritto in sezione 3) con le condizioni di `universo_lunedi` (storia 200 giorni dalla prima candela, mediana 30 giorni da 1 milione, apertura del lunedì presente, chiusura e volume della domenica); ogni giorno, in più, la moneta deve avere l'apertura del giorno, la chiusura e il volume (sopra zero) del giorno prima. Le «monete valide» sono quelle dell'insieme che hanno anche segnale e volatilità. La verifica aveva contato con un universo ricalcolato ogni giorno: per questo il primo giorno con 40 monete valide è il 1° gennaio 2024 (non il 27 dicembre 2023) e i giorni con 20-39 monete sono 98 (non 84). Conseguenza: il conto parte il 1° gennaio, il primo ingresso (spese comprese) cade nella prima settimana dell'esame.
2. **Moneta ritirata**: l'ultimo giorno di candela il rendimento va dall'apertura alla chiusura (`seconda.rendimenti`); il giorno dopo è fuori dalle monete valide e il peso va a zero con le spese sul peso derivato.
3. **Settimane**: `settimane_A.csv.gz` contiene solo le 144 settimane dell'esame (le prime settimane di dicembre non ci sono: non c'è riscaldamento); `settimane_A_con_riscaldamento.csv.gz` è lo stesso conto senza taglio (identico, perché il primo giorno è il 1° gennaio). `settimane_B.csv.gz` ha `netto` con il costo di 1 USDT su 1.000 USDT (0,1%) ogni lunedì e `spese`/`funding` come media delle due metà.
4. **Controllo «ferma sotto 40»**: la banda si azzera nei giorni con meno di 40 monete valide (stessa regola di `pesi_banda` sotto la soglia), quindi i pesi escono con le spese.
5. **Scarto severo**: le 30 più scambiate sono le prime 30 per mediana del volume a 30 giorni dentro l'insieme del lunedì; matrice di costi giorno per moneta.
6. **Discesa massima**: composta sulle settimane (`terza.numeri_settimana`), uguale per A, B e G1; Sharpe a 52 settimane; «anno» di B contro G1 come `asticella.per_anno` (media settimanale per 52, come l'esame).
7. **Mese peggiore**: mese di calendario del lunedì della settimana, composto sulle settimane. Il campionamento a blocchi di B contro G1 l'ho scritto nel file (5.000 estrazioni, blocchi di 4 settimane, seme 2026), non con `seconda.bootstrap_blocchi` (che dà solo la media).
8. **Nomi nel mazzo**: «172 A» e «172 B».
