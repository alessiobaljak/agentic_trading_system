# Prova 100: dopo i conti, la prima mezz'ora conferma il balzo e si segue fino a fine giornata, coperto con lo SPY (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Dopo un comunicato dei conti il prezzo si aggiusta in parte all'apertura e il resto nella giornata e nei giorni dopo, perché i fondi grandi spezzano gli ordini (Bernard e Thomas 1989, deriva dopo i conti, Journal of Accounting Research; Chordia e Shivakumar 2006, «Earnings and price momentum», Journal of Financial Economics). Le prove 3, 22 e 26 hanno guardato la deriva dalla chiusura e il momento del comunicato; **nessuna ha guardato dentro la giornata di reazione**: entrare alle 10:00 solo se la prima mezz'ora ha confermato il verso del salto, uscire alle 15:30 o alla chiusura. Chi perde: chi compra o vende tardi nella stessa giornata.
**Cercato nel registro** (3, 5, 22, 26, 90, 91, 97): 90 e 91 lavorano a giorni, la 97 è inversione senza notizia alle 15:30. Famiglia nuova: «dentro il giorno dei conti».
**Guadagna anche quando la borsa scende?** Sì: lunga e corta, coperta con lo SPY, tenuta di poche ore.
Stima nostra, non misura: 2-5 punti l'anno in pari (circa 400 eventi l'anno, 20-30 punti base lordi, costi 7-8: la 97 insegna che i costi mangiano un lordo piccolo), probabilità 0,08; **guadagno atteso circa 0,25, secondo in ordine**.

## Dati (verificati, nessun rendimento)
Barre da 30 minuti delle 500 azioni a 9:30, 10:00, 13:00, 15:00, 15:30: `stock/ricerca/dati/p14_*.csv.gz` (simbolo, giorno, slot, Open, Close, Volume; slot 12 = 15:30 come nella 97) e `dati/p97_*`; SPY alle stesse ore dai file della 97. Date e ore dei conti: `dati/p22_sec/sub_*.json.gz` (8-K voce 2.02, ora UTC → New York); `simboli_cik.json`; prezzi giornalieri `dati_comuni.giornalieri_universo(500)`. Giorno `R`: conto accettato fra le 16:00 di `D−1` e le 9:30 di `D` → `R = D`; **conti durante la seduta o dopo la chiusura sono fuori** (la prima mezz'ora non sarebbe pulita). Periodo 2016-2024. Limiti: solo società quotate oggi, corti solo se vendibili oggi. **Prima di calcolare si scrive in `controllo_dati.md` per quanti eventi esistono le barre 9:30 e 10:00**: se meno del 60% degli eventi o meno di 150 l'anno, la prova è «non misurabile» e si ferma (come la 70).

## Segnale e tempi
- Salto `S` = apertura di `R` / chiusura di `R−1` − 1, meno il salto dello SPY. Evento se `|S| ≥ T`.
- Conferma `C` = (chiusura della barra 9:30 / apertura di `R` − 1) meno lo stesso per lo SPY. Si entra solo se `C` ha lo **stesso segno** di `S` (variante 3: anche `|C| ≥ 0,5%`).
- Entrata al prezzo **Open della barra 10:00**, nel verso di `S`; peso 5% del conto per evento, somma opposta in SPY; somma dei pesi lunghi e corti al massimo 100% per lato.
- Uscita all'**apertura 15:30** (variante 1) o alla **chiusura** (le altre).
- Costi: 0,01% per lato + scarto 0,02% titoli (0,01% SPY) + tassa SEC sulle vendite; prestito 2% l'anno sui corti; accanto con ordine limite 0,02%.

## Varianti (6, tutte e sole queste)
1. `T = 5%`, conferma di segno, uscita 15:30.
2. `T = 5%`, conferma di segno, uscita alla chiusura.
3. `T = 5%`, conferma di segno e `|C| ≥ 0,5%`, uscita alla chiusura.
4. `T = 3%`, conferma di segno, uscita alla chiusura.
5. `T = 5%`, **senza conferma**, entrata alle 10:00, uscita alla chiusura (misura quanto vale la conferma).
6. **Controllo a caso**: come la 2 ma l'azione è presa a caso fra le 500 dello stesso giorno con lo stesso verso (1.000 estrazioni, seme 7).
Perché 6: uscita presto (1), tarda (2), conferma forte (3), soglia bassa (4), senza conferma (5), caso (6). Nessuna soglia scelta dopo.

## L'esame (2016-2024, oltre i contanti)
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`, tipo **E** (in pari). Sharpe, t robusto da 3, probabilità con sconto **N = 10** (6 + le famiglie vicine 3, 22, 26, 90; accanto N = 6 e N = 99) almeno 0,80; **ogni anno solare positivo**; la migliore fra 1-4 sopra il 95° percentile del controllo (6); batte lo SPY tenuto con probabilità almeno 0,80 **oppure** la base 20/80 accanto (la decide la sessione principale). Accanto, senza giudicare: eventi per anno; lordo per evento in punti base contro costi (interesse pratico: lordo almeno il doppio del costo); beta e correlazione con SPY; 2018, 2020, 2022; lunghi contro corti; 2016-2019 contro 2020-2024; quanto del movimento è già fatto alle 10:00. Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: `R` con ora di New York (solo prima delle 9:30); entrata al prezzo Open della barra 10:00, mai alla 9:30; `C` usa solo la barra 9:30; copertura SPY pari; seme 7; nessun dato dal 2025.
