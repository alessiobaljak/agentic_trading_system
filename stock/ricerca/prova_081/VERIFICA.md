# Prova 81: verifica delle regole (16 dicembre 2026, PRIMA di ogni rendimento)

Letti: `REGOLE.md` (commit 0ec221d dato dal brief: il log di git è bloccato dal controllo dell'area, non l'ho verificato io), `VAULT.md`, `vault.py`, `contanti.py`,
`prova_001/esame.py`, `prova_018/conto.py`, e `prova_061/scarica.py` e `prova_078/prova.py` come modello del motore. Nessun rendimento calcolato.

## STATO: FERMA. Mancano i sei tassi interbancari
Yahoo ha risposto (6 fondi, con i dividendi). **FRED non risponde**: `IR3TIB01AUM156N` (e anche `IR3TIB01JPM156N` e `DTB3` con la stessa richiesta) danno «Empty reply» (curl),
«HTTP/2 INTERNAL_ERROR» (curl diretto) e `ProxyError RemoteDisconnected` (requests), su più tentativi distanziati. Nei file locali non c'è nessuna copia dei sei tassi
(`DTB3` c'è come `p61_fred_DTB3.csv`, `VIXCLS` no). Senza i tassi non c'è classifica e quindi nessuna variante: non uso sostituti (nessun altro tasso, nessun'altra fonte) perché non scritto nelle regole.

## Dividendi dei fondi (controllo dei dati: i fondi pagano gli interessi?)
Sì, ma solo quando il tasso del paese è positivo; il rendimento aggiustato (`AdjClose`) li contiene già, come dice la regola. Dividendi dell'anno in % del prezzo di fine anno
(nessun rendimento di strategia):
* FXA (AUD): 187 pagamenti; 2007 5,2 | 2008 7,2 | 2009 2,1 | 2012 2,9 | 2016 1,0 | 2019 0,5 | 2020 0,03 | 2021 0 | 2022 0,05 | 2023 1,0 | 2024 1,7
* FXB (GBP): 60 pagamenti; 2007 4,8 | 2008 5,4 | 2009 0,1 | 2010-2021 nessuno | 2022 0,3 | 2023 2,4 | 2024 3,3
* FXC (CAD): 142 pagamenti; 2007 3,3 | 2008 2,8 | 2009-2017 0,0-0,2 | 2018 0,4 | 2019 0,75 | 2020 0,2 | 2021 0 | 2022 0,3 | 2023 2,0 | 2024 2,2
* FXE (EUR): 78 pagamenti; 2007 3,0 | 2008 3,6 | 2009 0,3 | 2010-2021 circa 0 | 2022 0,02 | 2023 1,5 | 2024 2,3
* FXF (CHF): 36 pagamenti; 2007 1,25 | 2008 1,1 | poi nessuno fino al 2023 (0,02) e 2024 (0,03)
* FXY (JPY): nessun pagamento (tasso zero o negativo: il costo del fondo scende nel prezzo)

Come entra nel rendimento: **solo tramite `AdjClose`** (rendimento totale, dividendi reinvestiti); la gamba lunga li incassa, la gamba corta li **deve** (il rendimento della
gamba ha il segno meno). Il prezzo `Close` grezzo serve solo per dividere «interesse / cambio» (dividendo = rendimento aggiustato meno rendimento del prezzo grezzo).
La commissione del fondo (0,40% l'anno) sta già dentro interessi e prezzo.
Date di partenza Yahoo diverse dalle regole: FXA/FXB/FXC/FXF 26/6/2006 (regole: 7/2006), FXE 3/1/2006, **FXY 13/2/2007** (regole: 3/2007). Il primo mese comune resta marzo 2007.
Aperture vuote o <= 0: nessuna. Salti di AdjClose oltre il 5% in un giorno: FXA 6, FXB 2, FXF 2 (da guardare nel controllo, non corretti).

## Letture scelte (ambiguità chiuse, prima di ogni rendimento)
1. **Tasso del mese**: il valore del mese `m` (FRED lo data al primo del mese) si usa dalla classifica dell'ultimo giorno di borsa del mese `m + 2`; alla classifica del mese `t` si usa l'ultimo valore con `m <= t - 2`. Primo ordine: apertura del primo giorno di borsa di aprile 2007 (classifica di fine marzo 2007, primo mese con tutti e sei i fondi).
2. **Ultimo ordine**: classifica di fine novembre 2024, ordine all'apertura del 2/12/2024; la classifica del 31/12/2024 non si usa (porterebbe un ordine nel 2025, periodo chiuso). Le posizioni restano aperte fino al 31/12/2024, senza chiusura.
3. **Pari merito**: lunghe = ordine per (tasso decrescente, simbolo alfabetico); vendute = ordine per (tasso crescente, simbolo alfabetico).
4. **Contanti dentro la serie**: la parte di capitale non in gambe lunghe frutta DTB3 del giorno di borsa prima (360 giorni, giorni di calendario, come la 78); i soldi della vendita allo scoperto NON fruttano (prudente, come la 78). L'esame poi sottrae DTB3/252 su tutto il capitale: la base (50% lunghe) porta quindi un costo fisso di mezzo tasso. Una lettura B (la vendita frutta il tasso) NON è una variante prevista: non la eseguo.
5. **Dimensione**: a ogni cambio la gamba nuova vale `peso × capitale della chiusura prima`; le gambe che restano non si toccano (quantità fissa, deriva). V3: 0,167 come scritto.
6. **Costi**: 0,05% + scarto 0,02% (0,01% FXE) per lato sul nominale che cambia; tassa SEC 0,00206% sulla vendita di una lunga e sull'apertura di una corta; prestito sul nominale corto, giorni di calendario / 365. Prestito 0% e 3% accanto.
7. **Filtro VIX (V4)**: chiusura di `VIXCLS` del giorno `t` (ultimo di borsa del mese) contro la media delle 252 chiusure che finiscono in `t` incluso; sopra = tutto in contanti il mese dopo.
8. **V5**: tasso medio delle 2 lunghe meno tasso medio delle 2 vendute >= 2,0 punti (valori in %).
9. **Placebo (V6)**: per ogni mese (aprile 2007 - dicembre 2024) un `permutation(6)` di `numpy.random.default_rng(7)`, prime 2 lunghe e seconde 2 vendute; 1.000 corse in fila. Confronto: Sharpe oltre i contanti del 2009-2024.
10. **Paniere (confronto dell'esame)**: media semplice dei rendimenti giornalieri aggiustati dei 6 fondi (pesi uguali ogni giorno, senza costi). Accanto, senza giudicare, lo SPY.
11. **N dello sconto**: 8 come scritto; accanto N = 6, N = 79 (le prove) e N = righe di tutti i `varianti.csv` fino alla 79. V = dispersione degli Sharpe dei gruppi delle varianti 1-5 (la 6 è una distribuzione, non una candidata).
12. **Giudizio**: oltre i contanti > 0; ogni anno solare 2009-2024 positivo; t robusto >= 3; probabilità con N=8 >= 0,80; probabilità di battere il paniere >= 0,80; V1 sopra il 90° percentile del placebo. 2007-2008 e 2016-2024 solo accanto.
13. **Cambio di classifica**: ogni gamba che si apre è un «cambio»; costo per cambio = costi totali / gambe aperte; lordo per cambio = guadagno lordo delle gambe / gambe aperte.

## Aggiornamento: file di FRED messi dalla sessione principale (controllati)
`scarica.fred` legge i file locali se esistono (non riscarica). Forma: colonne Date e nome della serie, nessun vuoto. AUD, GBP, CAD, EUR, CHF: 300 mesi 2000-01 / 2024-12; JPY: 273 mesi 2002-04 / 2024-12;
VIXCLS 6.522 giorni 2000-01-03 / 2024-12-31 (213 vuoti nei giorni festivi, la media a 252 giorni usa le chiusure presenti). Nessuna data oltre il 31/12/2024. Letture accettate dalla sessione principale: 13 sopra, contanti prudenti (2), date dei fondi (3).

## (storico) Cosa serve per ripartire
Solo i file `stock/ricerca/dati/p81_fred_<SERIE>.csv` (sei tassi e `VIXCLS`; `DTB3` c'è già come `p61_fred_DTB3.csv`): basta rilanciare
`python3 -m stock.ricerca.prova_081.scarica` quando FRED risponde (usa curl, taglia al 31/12/2024). Poi si scrivono `prova.py` e i test.
