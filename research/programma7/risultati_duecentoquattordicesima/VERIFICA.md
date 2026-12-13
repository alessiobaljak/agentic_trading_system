# Verifica prova 214 (13 dicembre 2026) - ESITO: FERMA, una ambiguita' che cambia i numeri

Regole: commit cea864a (file ultimo toccato da f141ded). Nessun calcolo di rendimenti eseguito; nessun dato dal 2025 letto.

## Ambiguita' che cambia i numeri (non scelta)
Il metodo non dice come cominciare quando la storia per imparare non c'e'. Misura (universo del motore, `te.pannello_settimane`, che chiede 200 giorni di storia):
lunedi' con almeno 30 monete: il primo e' il 18 gennaio 2021 (riga 54). Il 4 e l'11 gennaio 2021 hanno 27 e 29 monete (saltati); prima di allora l'universo ha 0-24 monete.
Quindi alla prima settimana valida non c'e' nessuna settimana prima da cui imparare: A (L=8) avrebbe 8 settimane di storia solo dal 15 marzo 2021 circa, B (L=26) dal 19 luglio 2021 circa.
Opzioni (cambiano periodo, Sharpe, «ogni anno positivo», confronto con F5 «sulle stesse settimane»):
 (a) ogni variante parte quando ha L settimane valide; il confronto con F5 e la miscela sulle sole settimane in comune (A e B su periodi diversi);
 (b) tutte sulle settimane in cui B puo' operare (da luglio 2021), 2021 parziale;
 (c) finestra ridotta all'inizio (quante settimane minime?);
 (d) universo diverso per i fattori (per esempio monete con almeno 91 giorni di storia: al 4 gennaio 2021 sono 61, e gia' 24 ad aprile 2020), cioe' non lo stesso universo di F5.
Anche la lettura di «settimane prima» (prima del 4 gennaio 2021) vale solo con l'opzione (d).

## Letture minori (non cambiano il verdetto sul metodo; le userei)
- Rendimento 1 giorno = chiusura domenica / chiusura sabato - 1; finestre sui giorni fino alla domenica; volatilita' = deviazione standard dei rendimenti giornalieri.
- «20%» = floor(n*0.2) monete per lato (almeno 1); a parita' l'ordine dei simboli.
- Media dei fattori «in gioco»: divisa per il numero di fattori con segno diverso da 0 (tutti, salvo media esattamente 0); una moneta assente da un fattore vale 0 in quel fattore.
- Miscela 75/25: sui rendimenti netti settimanali delle due serie.
- Cancello 0 «stesso lato»: fra le monete tenute dalla variante, quota in cui F5 ha lo stesso segno (si calcola anche l'altra definizione, fra le monete in comune).
- Condizione (1): si riportano sia lo Sharpe a 52 settimane >= 0,80 sia l'esito `in_vigore`; sono «si» solo se entrambi.
- Condizione C a mercato fermo: C meno rendimento settimanale di BTC (senza funding), t robusto Newey-West.
