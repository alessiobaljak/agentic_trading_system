# Prova 158: controllo dei dati (23 dicembre 2026, prima dei rendimenti delle varianti)

Programmi: `scarica.py`, `controllo_dati.py`; tabelle complete in `risultati/controllo_dati.md`. Regole al salvataggio 74de0c5 (indicato dalla sessione
principale; la storia di git non è stata aperta). Nessun dato dopo il 31/12/2024; i file della 153 sul 2025-2026 non sono stati aperti.

## Dati
* Yahoo: LQD e IEF dal 30/7/2002, TIP dal 5/12/2003, MBB dal 16/3/2007, PFF dal 30/3/2007, **MUB dal 10/9/2007** (il paniere intero parte da lì).
  Nessun giorno mancante, nessun valore vuoto, nessuna data doppia. MBB ha un giorno a volume zero. Nessun frazionamento.
* Alpaca 2016-2024: 2.264 sedute su 2.264 per tutti i fondi.

## Distribuzioni e finestra (trappola 48)
* **2016-2024: nessuno stacco dentro la finestra** (giorni T−2, T−1, T0) per nessun fondo; 85-92% degli stacchi cade il primo giorno del mese.
* 2008-2015: 2 stacchi dentro (29/12/2008 e 29/12/2009; TIP solo il secondo), sono le distribuzioni di fine anno: il prezzo aggiustato le comprende.
* Ad Alpaca mancano stacchi (IEF 16 su 108, TIP 11 su 81, MBB 6, SPY 2, LQD e MUB 1, PFF 0): la fonte principale è Yahoo.

## Due fonti (rendimento aggiustato giornaliero, 2016-2024)
* Scarto medio 0,4-1,4 punti base (SPY 2,1); scarto annuo massimo 0,04-0,40 punti (SPY 0,58).
* Giorni oltre 0,5 punti: LQD 4 (massimo 4,09 il 16/3/2020), MUB 4 (1,37 il 12/3/2020), SPY 7 (marzo 2020, trappola 43); altri nessuno.
* Nei giorni di finestra lo scarto massimo è 0,32 punti (SPY) e 0,20 (LQD): le due fonti concordano dove si scambia.

## Scambiato mediano al giorno 2016-2024 (Alpaca)
LQD **1.508** milioni di dollari, TIP 208, MUB 131, MBB 122, PFF 122 (IEF 498). Attenzione: nel 2016 MUB e MBB stavano a 45 milioni.

## Lo studio citato nelle regole
Cercato un articolo del *Journal of Financial and Quantitative Analysis* (2024) sul ciclo dei rendimenti delle obbligazioni societarie attorno
all'ultima seduta del mese: ricerche su Crossref (anche limitate alla rivista) e OpenAlex. **Non trovato**: autori e titolo restano ignoti. L'unico
lavoro vicino sulla fine del mese trovato è Hartley e Schwarz (2019), sui titoli di Stato, già noto dalla 88. La frase delle regole va considerata
non verificata.

## Verifiche automatiche (`verifiche_prova158.py`, 7 su 7)
Nessun dato dal 2025; calendario T−3/T0 (febbraio 2020: 25 e 28); conto di V1 rifatto a mano sulla finestra di febbraio 2020 (quote, regolamento,
costi, fine settimana dopo la vendita); senza finestre il conto è lo SPY; paniere = IEF dà residuo zero; V1 della 153 riprodotta (16,12%, −32,7%,
scarto 1e-16 con la serie salvata); motore di questa prova uguale a quello della 153 sugli stessi rendimenti. La prima esecuzione ha dato 6 su 7:
era sbagliata la verifica (confronto delle finestre spostate allineate per posizione), corretta prima del calcolo delle varianti; il conto non è cambiato.

## Cambiamenti dopo aver visto i numeri
Solo il t della serie «conto meno SPY» (formula con una divisione per radice di 252 di troppo) e l'aggiunta dei t per finestra del residuo lordo e
netto. I due giri sono tenuti (`risultati/misure_giro1.json`, `accanto_giro1.json`, righe doppie in `varianti.csv`). Rendimenti e lettura invariati.

## Limite del conto
La notte dopo l'ultima vendita (31/12/2024) pagherebbe interessi nel 2025 e non è nel conto; nel «netto di IEF» invece è contata.
