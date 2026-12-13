# Verifica della prova 215 (13 dicembre 2026)

Regole committate: f141ded (13 dicembre 2026, 06:47 UTC). Dati: solo sviluppo (fino al 31 dicembre 2024). Controllo dati
`buchi_archivio`: 3 monete con giorni mancanti, tutti dal 1 settembre 2026 (fuori dal periodo di sviluppo, nessun effetto).

## Ambiguita' che cambiano i numeri
Nessuna che ho giudicato bloccante. Due punti che toccano i numeri, chiusi con la lettura piu' vicina al testo (da confermare):
1. **Inizio del giudizio.** Il testo dice «si giudica dal 4 gennaio 2021 se il pannello ha l'anno prima; altrimenti dal primo lunedi' possibile».
   Il pannello ha almeno 20 monete nell'universo solo dalla riga 35 circa (agosto 2020): 52 settimane da cui imparare finiscono il lunedi' 30 agosto 2021
   (riga 86). Quindi il giudizio comincia il 30 agosto 2021, non il 4 gennaio 2021, per tutte le serie (A, B, F5, paniere, Bitcoin, miscela). Il 2021 ha solo 18 settimane.
2. **Banda 10/20.** «10 monete ... entra una moneta gia' in portafoglio solo se resta nelle prime 20»: letto come F5 (`pesi_banda`): restano le
   monete gia' tenute se sono nelle prime 20 per previsione, piu' le prime 10; il numero di monete e' quindi da 10 a 20 (non si riempie ne' si taglia a 10).

## Letture minori (non cambiano il senso)
- Ingredienti: tutti con dati fino al giorno prima del lunedi' (stesso schema di `funding_7` e `sigma_30`). 3 = rendimento 90 giorni su chiusure; 4 = chiusura
  del giorno prima / massimo degli **alti** dei 90 giorni; 6 e 7 = deviazione standard del residuo e pendenza della regressione dei rendimenti giornalieri a 90
  giorni sul Bitcoin (almeno 60 giorni validi); 8 = log della media del volume in dollari a 30 giorni; 9 = media volume 7 / media 30; 10 = acquisti a mercato / volume,
  7 giorni; 11 = media di (alto - basso)/chiusura, 7 giorni; 13 = S7 meno (somma funding giorni lun-35..lun-8)/4; 14 = log di min(giorni dalla prima chiusura, 1095).
- Universo di ogni lunedi' = quello di F5 (universo del pannello, sigma30 valida e positiva, almeno 20 monete). Rango percentuale medio (da -0,5 a +0,5),
  mancante = 0 (come `terza.ranghi`).
- Obiettivo: rendimento di prezzo della settimana (`ps["R"]`) meno la mediana delle monete con rendimento valido, diviso sigma30 x radice di 7.
- Finestra di A: settimane k-104..k-1; B: dall'inizio alla settimana k-1. Primo riallenamento a k0, poi ogni 4 lunedi'.
- Portafoglio: a parita' di previsione l'ordine dei simboli; peso inverso di sigma30 con somma 1; prima di k0 contanti.
- Paniere uguale: tutte le monete dell'universo del lunedi', peso uguale, somma 1. Bitcoin da solo: peso 1; entrambi con il conto del motore (spese e funding).
- Miscela 75/25: media pesata delle due serie nette settimanali (ribilanciata ogni settimana).
- Controlli: per A previsioni mescolate dentro ogni settimana (seme 215+i, 200 giri); per B obiettivi mescolati dentro ogni settimana con una permutazione per settimana
  e per giro (seme 215+i, 20 giri), modello rialleniato ad ogni scadenza.
- Condizione 1: «Sharpe da sola» = Sharpe su 52 settimane della serie netta; «t robusto» e «ogni anno positivo» = quelli di `asticella.esame` (parte in vigore).
- Condizione 3: «il termine costante sul Bitcoin» letto sulla differenza (variante meno paniere) regredita sul rendimento settimanale di prezzo di Bitcoin, t di Newey e West a
  4 ritardi; riporto anche la lettura alternativa (la variante da sola sul Bitcoin) e se cambia l'esito.
- Cancello 0: quota = media sulle settimane con posizioni della frazione di monete della variante dentro il lato lungo di F5 (a caso = quota media del lato lungo di F5
  nell'universo); correlazione = rango di Spearman per settimana fra previsione e -S7, media. «Cancello passato» = quota <= 40% e correlazione media fra -0,3 e +0,5;
  la sola quota sopra il 40% ferma la variante (come nelle prove 212 e 213); le soglie della correlazione e il «meno di 15 monete» si scrivono e pesano sulla condizione 5.
