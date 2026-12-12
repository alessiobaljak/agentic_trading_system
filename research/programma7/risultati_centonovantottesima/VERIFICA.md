# Prova 198 — verifica delle regole (12 dicembre 2026)

Regole committate (69d453c). Dati controllati con `programma6.buchi_archivio` (solo giorni mancanti dal settembre 2026, fuori dal periodo). Nessuna ambiguità cambia l'esito del cancello 0:
con tutte le letture provate gli eventi che non sono E4 sono 612-620 (A) e 131-132 (B), contro il minimo di 60. Si è passati al calcolo.

Letture scelte (dove le regole non dicono):
1. «Un evento per moneta ogni 14 giorni (il primo)»: il primo evento valido apre una finestra di 14 giorni dal giorno del secondo regolamento, anche se poi non si può fare (A 613 invece di 621 se contassero solo i fatti).
2. «Anche E4»: stessa moneta e un passaggio a intervallo più corto con funding positivo (come `ventiseiesima.eventi`) entro 3 giorni dal secondo regolamento. Con finestra 0, 3 o 7 giorni il conto non cambia (1 evento in A, 0 in B).
3. Uscita a +30%: se il massimo orario tocca il +30% del prezzo di entrata, uscita a quel livello (all'apertura dell'ora se c'è un salto più alto); il Bitcoin si chiude alla chiusura di quell'ora; funding vero dei regolamenti fino alla fine di quell'ora. Se mancano le ore della moneta, si ripiega sul massimo giornaliero (35 operazioni su 612 in A, 5 su 131 in B).
4. Costi: commissione a mercato più scarto del motore (`seconda.costi_moneta`: 0,05% + 0,02%, 0,01% su Bitcoin) due volte per gamba, anche all'uscita a +30%.
5. Funding preso dai regolamenti veri dei file mensili (non dal pannello giornaliero); sulle operazioni a 7 giorni la differenza dal pannello è in media 0,08 punti (massimo 0,31).
6. Dimensionamento: 5% del conto per gamba a operazione (dalla stima delle regole); serie settimanale = somma delle operazioni nella settimana dell'ingresso (lunedì), settimane intere fino al 23 dicembre 2024.
7. Il numero di prove a eventi per dividere 0,01 non è scritto: si riporta il p e si guarda la soglia 0,01 intera (che già non è passata).
8. E4 per la correlazione: la prova 26 sul pannello di sviluppo (41 eventi con le sue regole, nessun +30%).
9. Controllo «giorni a caso»: 500 estrazioni (seme 198), stessa moneta, stesse regole, non entro 14 giorni da un evento vero.
