# Prova 189 — verifica delle regole (12 dicembre 2026, prima del calcolo dei rendimenti)

Regole: `research/programma7/CENTOTTANTANOVESIMA.md`, committate in 5f84aa1. Esito: **eseguibili senza ambiguità che cambino il verdetto; sei letture scelte e scritte qui sotto.**
Per le letture che potevano cambiare le liste ho misurato solo l'accordo fra le liste di monete (cancello0.json, `sensibilita_letture`), mai i rendimenti.

| # | Punto | Lettura scelta | Alternativa | Effetto misurato sulle liste (media dei lunedì) |
|---|---|---|---|---|
| 1 | Inizio | primo lunedì con finestra di 180 giorni tutta dentro il 2021: **5 luglio 2021** (come scritto «circa luglio 2021» e «il 2021 conta solo da luglio»); il pannello ha dati dal 2020 ma la regola dice luglio 2021 | partire prima (ottobre 2020, 24 monete) | non misurato, la regola è esplicita |
| 2 | Universo del mercato m | universo della settimana di ogni giorno della finestra (`prima.universo_del_giorno`, «universo di quel giorno») | universo del lunedì di decisione per tutti i 180 giorni | A: 88% di monete in comune, rango 0,956; B: 96%, 0,995 |
| 3 | Covarianza e varianza di β⁻ | sui soli giorni in calo, con le medie di quei giorni (letterale: «calcolati solo sui giorni»; è anche la covarianza condizionata) | scarti dalle medie dell'intera finestra | A: 74% in comune, rango 0,83 (il più sensibile); B non cambia |
| 4 | Medie in ε e μ (B) | medie sui giorni validi della moneta (nel 99% dei casi tutti i 180) | μ dalla media di m su tutta la finestra | B: 99%, rango 0,998 |
| 5 | Rendimento giornaliero | chiusura su chiusura con NaN dove manca (come `sigma_30` e la prova 52); la riga d è il giorno d, la decisione del lunedì usa le righe fino alla domenica | `sc.rendimenti` (apertura su apertura, NaN a zero): non usabile per contare i giorni validi | uguale a meno degli arrotondamenti |
| 6 | Cancello 0, «quota in comune» | lista = monete con peso diverso da zero (lunghi e corti) nel lunedì; si riportano due misure: stesso lato e qualunque lato, media e mediana sui lunedì; G1 = pesi giornalieri di G1 nel lunedì | altre definizioni (per esempio il massimo, o la quota di lunedì sopra 60%) | stesso lato 26-27%; qualunque lato 53-57% (non sopra 60% in media né in mediana; 24-64 lunedì su 182 sopra 60% a seconda della coppia) |

Altre scelte meno rilevanti: nessun minimo di giorni in calo oltre varianza positiva e almeno 2 giorni; esame con il mazzo tagliato al periodo di sviluppo (come 187); correlazioni con le serie `risultati_ventiquattresima/settimane_F5.csv.gz` e `risultati_prima/settimane_G1.csv.gz` (come 184) tagliate subito al periodo di sviluppo; nessuno stop (esposizione 200%, regola della 174 non usata); spese a limite come la 56 con le candele a 1 ora del periodo di sviluppo.

Domanda per la sessione principale (non blocca): la lettura 6 «qualunque lato» è quasi per costruzione vicina al 50% (ogni lista copre circa metà dell'universo); se serve un'altra definizione del cancello, si ricalcola in pochi secondi.
