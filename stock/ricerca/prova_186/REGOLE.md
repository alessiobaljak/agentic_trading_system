# Prova 186: titoli di Stato legati all'inflazione quando la rivalutazione dei prossimi giorni è già pubblica
Regole scritte il 25/12/2026 dallo scout, prima di ogni calcolo. Controllato solo che i dati rispondano. Nessun rendimento né segnale guardato.
**Cambiate dalla sessione principale lo stesso giorno, prima del calcolo**: la regola dell'area (`stock/README.md`, 22 dicembre) dice che il ricavato delle vendite allo scoperto NON riduce il debito. Con quella regola la coppia sopra uno SPY intero costa circa 3,4 punti l'anno e non può passare. Quindi questa prova è una **misura**: dice se l'effetto esiste nella coppia da sola, senza debito. Non può essere promossa; se l'effetto c'è, si scrivono regole nuove per usarlo.

## Idea e fonti
Il capitale dei titoli di Stato indicizzati (quelli dentro il fondo VTIP) si rivaluta ogni giorno del mese m esattamente quanto sono saliti i prezzi al consumo (non destagionalizzati) fra i mesi m-3 e m-2. Il numero è pubblico circa due settimane prima che il mese cominci: si sa in anticipo se il fondo maturerà molto o poco.
Se il mercato non mette tutto nel prezzo, conviene avere gli indicizzati al posto dei titoli normali di pari scadenza nei mesi ricchi, e il contrario nei mesi poveri. Chi perde: chi tiene fondi per scadenza senza guardare il calendario (stagionalità dei prezzi forte e nota: gennaio-maggio alti, novembre-dicembre bassi).
Fonti: regola del Tesoro sul coefficiente d'indicizzazione (https://www.treasurydirect.gov/marketable-securities/tips/); Ejsing, Garcia e Werner, «The term structure of euro area break-even inflation rates: the impact of seasonality», BCE, documento di lavoro 830, 2007 (https://www.ecb.europa.eu/pub/pdf/scpwps/ecbwp830.pdf); Fleckenstein, Longstaff e Lustig, «The TIPS-Treasury Bond Puzzle», *Journal of Finance* 2014 (indicizzati e normali non sono prezzati in modo coerente). Nessuna fonte trovata che provi la regola con i fondi: l'idea di usarla così è nostra.
Nel registro non c'è (cercato: TIPS, inflazione, CPI, VTIP). La 158 ha toccato i fondi indicizzati solo per la fine del mese.

## Dati (gratuiti, provati il 25/12)
* Prezzi al consumo `CPIAUCNS`, **come pubblicati allora**: ALFRED `https://alfred.stlouisfed.org/graph/alfredgraph.csv?id=CPIAUCNS&vintage_date=AAAA-MM-GG`, con la data di pubblicazione.
* Inflazione attesa dal mercato a 5 anni `T5YIE` (FRED), valore del giorno prima della decisione.
* VTIP, VGSH, STIP, SHY, TIP, IEF: Alpaca, aste ufficiali dal 2016, aggiustati per le distribuzioni col rapporto barra «all» / barra «raw»; SPY per il conto.

## Segnale
Alla prima seduta del mese m: `a(m)` = 12 x (CPI(m-2) / CPI(m-3) - 1), dai valori pubblicati prima di quel giorno; `s(m)` = a(m) - T5YIE del giorno prima (in punti).
`s > +1` = mese ricco; `s < -1` = mese povero; in mezzo, niente.

## Regola e versioni: 4, la prima fissata
La coppia da sola, senza SPY e senza debito. Posizione presa all'asta di chiusura della prima seduta del mese m e tenuta fino alla stessa asta del mese dopo (così non usa i giorni di fine mese della 153). Gambe da 100% del conto l'una; contanti dal ricavato e fermi: nessun interesse (prudente), e si giudica il guadagno della coppia, non oltre i contanti.
| V | Mese ricco | Mese povero |
|---|---|---|
| **V0 (fissata)** | compro VTIP, vendo VGSH | compro VGSH, vendo VTIP |
| V1 | compro VTIP, vendo VGSH | niente |
| V2 | come V0 con soglia 0 invece di 1 | |
| V3 | come V0 con gambe da 50% sopra uno SPY al 100% e il debito della regola dell'area: solo informazione | |

## Spese e periodo
Riferimento: 0,01% per lato all'asta su ogni fondo più tassa SEC; accanto 0,02% e 0,05%. Prestito dei titoli venduti 0,5% l'anno (accanto 3%), distribuzioni pagate. Nella V3 il debito è 6,75% l'anno sui lunghi oltre il 100% del conto, non ridotto dal ricavato.
Sviluppo **1/2/2016 - 31/12/2024**. Nessun dato dal 2025 (`ricerca/vault.py`).

## Confronto, esame, lettura scritta prima
Esame: `ricerca/prova_001/esame.py` sulla coppia, `sharpe_versioni=[V0,V1,V2]`, `n_versioni=3`. Il confronto è la coppia **sempre** lunga VTIP e corta VGSH (senza segnale: scommessa sull'inflazione).
L'effetto **c'è** solo se per la V0 valgono tutte:
1. guadagno netto almeno 1 punto l'anno, con t robusto almeno 2;
2. positiva in almeno 7 anni su 9, e anche senza il 2021-2022;
3. batte la coppia sempre lunga VTIP con probabilità, con lo sconto, almeno 0,80;
4. su STIP contro SHY e su TIP contro IEF la differenza fra mesi ricchi e poveri ha lo stesso segno.
V1-V3 si riportano e non sostituiscono la V0.

## Rimescolati
20 rimescolamenti: i segnali dei mesi si permutano dentro lo stesso anno; si conta in quanti passano le condizioni 1-3 e dove sta il vero. Vale solo se passano al massimo 1 su 20 e il vero supera il 95° percentile.

## Periodo chiuso
Non si apre per questa misura.

## Stima e tempo
Guadagno atteso: +0,6 punti l'anno sul conto sopra lo SPY se regge, probabilità 0,15 (circa 0,1). Stima, non misura: è la più piccola delle idee, ma slegata dalla borsa e costa poco provarla.
Cosa può farla fallire: la rivalutazione nota è già nel prezzo; il rumore da petrolio supera il guadagno; marzo 2020 (indicizzati giù con la borsa). Tempo: circa 30 minuti.

## Cambio del 25/12/2026, prima di ogni rendimento
STIP non ha l'asta di chiusura ufficiale in 702 giorni su 2.264 (31 giorni di decisione su 107): la prova si era fermata sul controllo dei dati, senza calcolare nessun rendimento. STIP serve solo alla condizione 4. Nei giorni senza asta, **solo per STIP**, si usa la chiusura della barra giornaliera non aggiustata, con lo stesso rapporto di aggiustamento. Tutto il resto non cambia. Nei risultati si scrive in quanti giorni è successo.
