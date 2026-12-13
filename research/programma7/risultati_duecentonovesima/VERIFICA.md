# Verifica della prova 209 (12 dicembre 2026)

Regole committate 18102d2. Dati: pannello dal 2020-01-01 (BTC ed ETH senza buchi), quindi la storia per la mediana basta (oltre 180 giorni prima del 4 gennaio 2021). Nessuna ambiguita' cambia i numeri decisivi. Letture scelte:
1. Rendimento della settimana: apertura del lunedi' d su apertura d+7; paniere 50/50 per valore ribilanciato ogni lunedi' = media dei due rendimenti; funding vero dei giorni d..d+6 sul valore (come la 205), il lungo paga il positivo.
2. sigma: deviazione standard (ddof 1) dei rendimenti giornalieri chiusura su chiusura del paniere 50/50 ribilanciato ogni giorno (media dei due rendimenti), ultimi 30 (A) o 7 (B) giorni fino alla domenica d-1, per radice di 365. S = mediana di tutti i sigma disponibili fino alla domenica (finestra che si allunga).
3. e = min(1, max(0,25, S/sigma)). Se |e - e della settimana prima tenuta| < 0,10 la quantita' resta quella di prima (e tenuta); la prima settimana apre sempre.
4. Costi: 0,05% a mercato + scarto 0,01% (BTC ed ETH) sul valore scambiato, come la 205 (non il limite 0,02%): apertura iniziale e, a ogni cambio, |variazione di e|; chiusura finale dell'ultima settimana. Il piccolo scarto di deriva 50/50 fra due lunedi' non si ribilancia a costo (effetto trascurabile).
5. Mercato fermo: m = media su tutte le settimane dello sviluppo del rendimento settimanale netto di funding del paniere; serie VG - e_tenuta*m; media e t robusto di Newey e West (4 ritardi, `asticella.rapporto_robusto`) con t = media/errore semplice * radice del rapporto.
6. Con esposizione fissa: stessa parte con e = media di e_tenuta, un'apertura e una chiusura.
7. Cancello 0: quota in comune con la 205 B = quota di settimane in cui (e sopra la sua mediana) coincide con (205 B lunga), da settimane_B della 205 (quota != 0); correlazione per rango di e con l'indicatore binario della media dei 100 giorni.
8. Miscela, gruppi +5/-5 (chiusura d+6 su d-1 di Bitcoin), settimana migliore di VG tolta sia dalla miscela sia da F5, esame: come la 205.
