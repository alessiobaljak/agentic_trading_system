# Prova 99: stesso titolo, due classi di azioni (GOOG/GOOGL, FOX/FOXA, NWS/NWSA, UA/UAA ...): il rapporto dei prezzi torna alla sua media (regole scritte prima del calcolo, 18 dicembre 2026)

## Perché
Due classi della stessa società hanno quasi gli stessi flussi di cassa: il rapporto dei prezzi si muove per il premio di voto, la liquidità e i flussi dei fondi indicizzati, e torna indietro (Gompers, Ishii e Metrick 2010, «Extreme governance», Journal of Financial Economics: il premio di voto varia nel tempo; Lamont e Thaler 2003, «Can the market add and subtract?», Journal of Political Economy: titoli gemelli con prezzi scostati). Chi perde: chi compra la classe più cara per fretta (un fondo che deve comprare proprio quella) e paga il divario. **Neutra per costruzione**: lungo una classe e corto l'altra della stessa società, nessuna copertura con lo SPY.
**Cercato nel registro** («doppia classe», «due classi», GOOGL, BRK, coppie): la 33 guarda coppie di società diverse dello stesso settore; **nessuna ha usato due classi della stessa società**. Famiglia nuova: «classi gemelle».
**Guadagna anche quando la borsa scende?** Sì: neutra, beta zero.
Stima nostra, non misura: 1-3 punti l'anno sul capitale intero (poche coppie liquide, scarti piccoli, 4 gambe di costo), probabilità 0,10 di passare l'esame (uno Sharpe alto è plausibile, il rendimento assoluto piccolo come nelle 66 e 67); **guadagno atteso circa 0,2, terzo in ordine**.

## Dati (verificati, nessun rendimento)
Alpaca giornaliero in `stock/ricerca/dati/alpaca_<SIMBOLO>_1Day_2015-01-01_2024-12-31_{raw,all}.csv.gz`. Coppie con **entrambe** le classi presenti (verificate in cartella il 18 dicembre): GOOG/GOOGL, FOX/FOXA, NWS/NWSA, UA/UAA, BF.A/BF.B, LEN/LEN.B, DISCA/DISCK, LBTYA/LBTYK, VIA/VIAB, HEI/HEI.A, Z/ZG, CWEN/CWEN.A, RDS.A/RDS.B. Fuori perché manca una classe: BRK.A/B, CMCSA/CMCSK, MOG.A/B, GEF/GEF.B, BIO/BIO.B (scritto in `controllo_dati.md`). Una coppia entra nel mese solo se **entrambe** hanno almeno 200 giorni di prezzi e volume mediano a 60 giorni sopra 200.000 azioni. Se il rapporto salta oltre il 15% in un giorno senza che i prezzi aggiustati lo spieghino (unificazione delle classi, scambio), la coppia esce da quel giorno (scritto). Periodo 2016-2024. Contanti `contanti_giornalieri(indice)`. Nessun dato da scaricare.

## Segnale e tempi
- `x_t` = log(prezzo non aggiustato classe A / classe B) alla chiusura (A = simbolo primo in ordine alfabetico); se le classi pagano dividendi per azione diversi si usa la chiusura aggiustata (scritto in `controllo_dati.md`).
- `z_t` = (x_t − media di x sui 60 giorni fino a `t−1`) / deviazione standard sugli stessi 60 giorni.
- Entrata all'apertura di `t+1` se `|z_t| ≥ Z`: `z>0` → corto A e lungo B; `z<0` → lungo A e corto B; pesi uguali in valore. Uscita alla chiusura del primo giorno con `|z| ≤ 0,5`, o dopo 10 giorni di borsa. Peso per coppia: 20% del conto per lato (somma per lato al massimo 100%).
- Costi: 0,01% per lato a mercato + scarto 0,02% sulle azioni (accanto 0,01%), tassa SEC sulle vendite, prestito del corto 2% l'anno (accanto 0% e 5%, perché le classi senza voto costano di più). Si paga quando la posizione cambia.

## Varianti (6, tutte e sole queste)
1. `Z = 2`, finestra 60, uscita a `|z| ≤ 0,5`.
2. `Z = 1,5`, come la 1.
3. `Z = 2,5`, come la 1.
4. `Z = 2`, finestra 120 giorni.
5. `Z = 2`, uscita solo a `z = 0` (o 10 giorni).
6. **Placebo**: coppie di società **diverse** dello stesso settore SIC3 e prezzo simile (1.000 estrazioni di 13 coppie, seme 7), regola della 1: dice se il guadagno viene dalla somiglianza vera delle classi o è un'inversione qualunque.
Perché 6: soglia centrale (1), più bassa (2), più alta (3), memoria lunga (4), uscita lenta (5), caso (6). Nessuna soglia scelta dopo.

## L'esame (2016-2024)
`stock/ricerca/prova_001/esame.py` con `contanti=contanti_giornalieri(indice)`; tipo **E** (in pari, oltre i contanti). Sharpe, t robusto da 3, probabilità con sconto **N = 7** (6 + la 33; accanto N = 6 e N = 98) almeno 0,80; **ogni anno solare positivo**; la 1 sopra il 95° percentile del placebo (6). Interesse pratico, scritto prima: **almeno 2% l'anno sul capitale intero** (sotto è «troppo piccolo per il conto», non «falso»). Accanto, senza giudicare: operazioni per coppia e per anno, durata media, lordo per operazione contro costi, 2018/2020/2022, quota del guadagno per coppia (nessuna sopra il 50%), 2016-2019 contro 2020-2024. Il periodo chiuso (dal 1/1/2025) non si legge (`VAULT.md`).

## Cosa si consegna
`prova.py`, `RISULTATI.md` (max 25 righe, «cosa può sbagliare» in cima: poche coppie, unificazioni, prestito delle classi senza voto), `varianti.csv` (6 righe), `risultati/controllo_dati.md`, test: rapporto dal non aggiustato; `z` usa solo i 60 giorni fino a `t−1`; entrata all'apertura di `t+1`; gambe di valore uguale; la coppia con salto del rapporto esce; seme 7; nessun dato dal 2025.
