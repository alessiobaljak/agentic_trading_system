# Prova 61: verifica delle regole (15 dicembre 2026, PRIMA di calcolare i rendimenti)

Letti: `REGOLE.md` (commit 096bedc dato dal brief; il log di git per questa cartella e' bloccato dal controllo dell'area, quindi non l'ho verificato io), `vault.py`, `dati_comuni.py`,
`prova_001/esame.py`, `prova_018/conto.py`, `prova_059/prova.py` e `VERIFICA.md` come modello, `prova_028/griglia.py` per il numero N. Dati scaricati con `scarica.py` (Yahoo con agente
«Mozilla/5.0», una richiesta per fondo; FRED DFF e DTB3) e controllati in `risultati/controllo_dati.md`: solo date, conti di righe e salti di prezzo; nessun rendimento della strategia.
I conti di righe coincidono con le regole (TLT, GLD, DBC, SHY 4.530, UUP 4.491 dal 1/3/2007; DFF 6.575 righe dal 1/1/2007, le regole dicevano 6.576; DTB3 4.697, 202 vuote). Stesso calendario dello SPY,
nessuna apertura vuota. Stacchi: TLT 215 (distribuzione mensile), DBC 7, UUP 8, SHY 150, GLD 0; sugli stacchi di TLT e DBC il salto corretto resta fra -1,7% e +2,9%: nessun salto falso.
Unica stranezza: UUP ha nel novembre 2007 aperture fuori posto (13/11/2007 salto +9,1%); e' prima del primo segnale possibile (sono servite 252 sedute), non entra nei conti.

## Letture mie (dichiarate)
1. **Tempi del segnale.** Per il fine mese `t` (ultima seduta del mese nel calendario dello SPY) servono solo righe fino a `t` compreso (chiusura di `t`): `R` su L righe = `AdjClose(t)/AdjClose(t-L)-1`, `σ` = deviazione (ddof 1)
   dei rendimenti giornalieri corretti sulle 63 righe che finiscono in `t`, per radice di 252. Nessuna riga dopo `t`. Ordine effettivo all'**apertura** della seduta dopo `t`. «Fine del mese prima» = fine del mese che precede il mese di tenuta.
2. **Rendimento giornaliero.** Giorno `u`: `p_prima * (AdjOpen_u/AdjClose_{u-1} - 1) + p_dopo * (AdjClose_u/AdjOpen_u - 1)`; `p_prima` e' la posizione tenuta alla chiusura di `u-1`, `p_dopo` quella dopo l'ordine all'apertura di `u`.
   `AdjOpen = Open * AdjClose/Close`. I dividendi dei lunghi sono incassati e quelli dei corti pagati dal prezzo corretto (un corto ha segno negativo): nessun conto a parte.
3. **Soglia di cambio.** Per ogni classe, a ogni fine mese, la posizione cambia al nuovo obiettivo se il **segno** dell'obiettivo e' diverso dal segno di quella tenuta (0 conta come terzo segno: nella variante 4 il passaggio da lungo a 0 e' un cambio di segno)
   oppure se `|Δp| >= 0,10`; altrimenti resta. Si parte da zero. Il tetto 1,5 si applica due volte: all'obiettivo (tutte le quote scalate insieme) e alla posizione risultante dopo la soglia (se supera 1,5 scalo tutto, e conta come scambio).
4. **Prima seduta con gamba.** Servono tutte e 4 le classi con 252 rendimenti (UUP limita: primo fine mese utile febbraio-marzo 2008). Tutte e 5 le varianti partono dallo stesso primo fine mese (anche la 2, che avrebbe potuto partire prima). **[CORRETTO dopo l'esecuzione: nel codice ogni variante parte quando ha i propri segnali; la V2 (L=126) parte dal 4/9/2007 e le altre dal 3/3/2008. Lo scrivo e non rieseguo: cambia solo la colonna 2008-2015 e, per la soglia dipendente dal percorso, in modo marginale il 2016-2024.]** La serie
   corre ininterrotta dal 2008 al 2024 (le posizioni passano da un anno all'altro, la soglia dipende dal percorso); il **giudizio** e' sul 2016-2024 (da 4/1/2016, ordine del 31/12/2015 incluso); il 2008-2015 e' una colonna senza giudizio.
5. **Costi.** Scambi: `0,0005 * Σ|p_dopo - p_prima|` all'apertura. Lungo: `Σ lunghi * (DFF + 1,0%) * giorni_di_calendario/365`, DFF del giorno di calendario prima. Corto: `Σ corti * 0,3% * giorni/365`, nessun interesse sul ricavato. Si paga sulla
   posizione tenuta dalla chiusura precedente (`p_prima`) per i giorni di calendario fra le due chiusure (il venerdi' pesa 3). DTB3 non entra nei conti. Lo SPY non e' mai scambiato (nessun costo, nessuna tassa).
   Non aggiungo tassa sulle vendite ne' scarto diverso da 0,05% per lato (le regole non li dicono).
6. **L'insieme.** Rendimento del giorno = rendimento SPY corretto chiusura-chiusura + rendimento netto della gamba (frazioni del capitale 1; lo SPY e' 100% ogni giorno, la gamba e' sopra, finanziata come scritto). `esame.py` e' applicato
   alla serie dell'insieme con lo SPY come confronto; Sharpe senza sottrarre il tasso privo di rischio (come le prove precedenti).
7. **N dello sconto = 21.** 5 varianti di questa prova + 16 della famiglia B della prova 28 (`griglia.py`: 4 regole x 2 lati x 2 universi, tendenza nel tempo su SPY e cesto di paesi): 5 + 16 = **21**, ufficiale come scritto nelle regole.
   **Segnalo**: le regole dicono che le miscele G della 28 sono «senza tendenza»; in realta' due di esse (`faber_5_classi_media_126/210`: sopra la media mobile su SPY, paesi, TLT, IEF, GLD) sono tendenza nel tempo anche su obbligazioni e oro, e altre quattro usano il rendimento a 252
   giorni su TLT/IEF/GLD. Accanto, non ufficiale: N = 29 (21 + 8 miscele G con tendenza o rendimento a 252 giorni; escluse le 2 a inverso della volatilita') e N = 107 (tutta la griglia 28). La dispersione V e' degli Sharpe dell'**insieme** delle 5 varianti, senza quelle con |t semplice| sopra 3
   (se ne restano meno di 2 le uso tutte e lo scrivo), come nelle prove 57-59 (`conto.v_simmetrica`).
8. **Esame, due letture.** (a) Ufficiale, la piu' severa: `esame.py` per intero sull'insieme (netto positivo, t robusto >= 3, ogni anno solare con media positiva, probabilita' con sconto N=21 >= 0,80) piu' probabilita' di battere lo SPY >= 0,80 e Sharpe piu' alto
   dello SPY. (b) Accanto: la lettura «oppure» delle regole (probabilita' >= 0,80 **oppure** Sharpe sopra lo SPY). **Segnalo**: «ogni anno solare positivo» vale anche per un insieme che contiene lo SPY al 100%: gli anni negativi dello SPY (2018, 2022) rendono l'esame impossibile
   da passare se la gamba non li compensa; riporto gli anni non positivi dell'insieme e quelli dello SPY, e per anno insieme contro SPY (regola delle compagne: la gamba puo' perdere in qualche anno se accanto allo SPY batte lo SPY).
9. **Accanto, senza giudicare:** la gamba da sola (lordo, netto, per anno, per classe: contributo lordo annuo di ogni classe), gamba nei giorni con lo SPY sotto -2% (rendimento medio netto al giorno) e composto nel 2018, 2020, 2022, correlazione gamba-SPY, rotazione
   (Σ|Δp| l'anno) e costo per anno, 2016-2019 contro 2020-2024, colonna 2008-2015. SHY scaricato solo per il confronto, non usato.
10. **Registro** `risultati/varianti.csv` in sola aggiunta, una riga per variante anche fallita; colonne in `prova.py`. Nessun seme.

Nessuna ambiguita' cambia un rendimento in modo ovvio; le due da vedere (N della famiglia e anni positivi dello SPY) sono dichiarate sopra. Nessuna variante nuova proposta in questa fase.
