# Verifica della prova 208 (12 dicembre 2026)

Regole committate (18102d2). Nessuna ambiguita' ferma il calcolo; le letture scelte sono sotto. Quelle che possono cambiare i numeri: 3 e 4.
1. Potenza: un punto = giorno UTC (x diviso 86400), usato dal giorno dopo. Lunedi' d usa i giorni fino a d-1. M30 e M60 = medie semplici degli ultimi 30 e 60 giorni. Capitolazione C = M30 < M60. Giorni mancanti dal 1 novembre 2020: 0. Dati dopo il 31 dicembre 2024 scartati subito al caricamento.
2. Segnale = giorno k in cui C passa da vero a falso, con almeno 7 giorni di C di fila subito prima (contati al massimo su 180). La storia va dal 2012 (la potenza serve per le medie, ma i segnali contati sono solo quelli con ingresso nello sviluppo).
3. Ingresso: primo lunedi' dopo il segnale (A). Se quel lunedi' M30 e' di nuovo sotto M60 (cioe' l'uscita sarebbe subito), non si entra e il segnale decade (non si entra per una settimana per poi uscire). Diverso: entrare comunque per una settimana. Succede in A il 4 luglio 2022 e il 17 giugno 2024.
4. B: ingresso il primo dei 4 lunedi' dopo il segnale con chiusura della domenica sopra la media delle ultime 10 chiusure (compresa la domenica); se in uno di quei lunedi' M30 e' sotto M60 il segnale decade.
5. Uscita: il primo lunedi' con M30 sotto M60 (dati fino alla domenica), oppure dopo 26 settimane (settimane 0..25 in posizione). Una posizione ancora aperta al 23 dicembre 2024 si chiude li' (costo contato).
6. Costi come la 205: 0,05% + scarto 0,01% a ogni apertura e chiusura (a mercato, la lettura piu' cauta; i limite a 0,02% non usati); funding vero sul valore tenuto, apertura-apertura.
7. Mercato fermo: m = media settimanale di (rendimento - funding) del perpetuo su tutte le 208 settimane; serie = HR - pos*m; t robusto Newey e West con i ritardi di `asticella.RITARDI`.
8. Esame: `asticella.esame` due volte per variante: sulla serie HR da sola e sulla miscela (mazzo tagliato al 2024). Condizione 7: tolgo da miscela e F5 la settimana migliore di HR; la miscela resta sopra se lo Sharpe e' maggiore.
9. Sovrapposizione col 205 B: quota delle settimane in posizione di HR in cui Bitcoin e' sopra la media dei 100 giorni (chiusura d-1 sopra media d-100..d-1).
