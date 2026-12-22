# Prova 129: ambiguità e letture (verifica fatta prima di ogni calcolo, 22 dicembre 2026)

Nessuna ambiguità trovata che sia giudicata capace, da sola, di cambiare l'esito: la prova è stata eseguita con le letture qui sotto,
scritte prima di calcolare un rendimento.

## Da decidere prima di un'eventuale apertura del periodo chiuso
Le regole dicono: il periodo chiuso «si apre solo se la prova passa esame (o il criterio del proprietario, se il proprietario lo chiede)
e revisione». Il brief dice: si apre se V1 passa il criterio nel 2016-2024. Se V1 passasse il criterio ma non l'esame, i due testi
direbbero cose diverse (manca anche la revisione).

## Letture scelte (la più prudente o la più letterale)
1. **Carica**: come la 128. Si esclude chi ha come titolo solo «10%», «Member of a Group» o niente. Vale per acquisti e vendite.
2. **Società** = simbolo di borsa (maiuscolo, senza spazi). Simboli vuoti scartati.
3. **Vendite**: tutte le righe con codice S (anche «S - Sale+OE», vendita con esercizio di opzioni).
4. **N** del giorno t: società distinte con almeno un acquisto depositato negli ultimi 63 giorni di borsa fino a t compreso (i giorni di
   calendario in mezzo contano). Primo N solo con 63 giorni interi.
5. **Rango** di t: fra i 756 valori di N dei giorni di borsa prima di t (t escluso), quota di valori minori di N(t) più metà degli uguali, per 100.
6. **Inizio**: OpenInsider non ha righe prima del 28 luglio 2003 (controllo di copertura fatto sui conteggi, non sui rendimenti): i dati
   partono da lì. Servono 63 giorni per il primo N e poi 756 valori di N (non 756 giorni di dati): il segnale parte verso novembre 2006.
   Tocca solo la lettura 2006-2015.
7. **Venerdì sera** = ultimo giorno di borsa della settimana (se il venerdì è festa, il giovedì). Si usano i depositi fino a quel giorno
   compreso. Ordine all'apertura del giorno di borsa dopo.
8. **Banda**: si passa allo stato «di più» con rango almeno soglia + 3; si torna a 100% con rango sotto soglia - 3. Soglia bassa di V6:
   si entra al 50% con rango al massimo 17, si esce con rango sopra 23.
9. **V4**: rapporto = società che comprano / (società che comprano + società che vendono), sugli stessi 63 giorni; una società che fa tutte e
   due le cose conta in tutti e due i numeri. Il rango è quello del rapporto.
10. **V5**: la quota in più vale solo se, al giorno della decisione, la chiusura dello SPY (rettificata) è sopra la media delle ultime 50 chiusure.
11. **Pesi**: a ogni ordine settimanale la quota torna all'obiettivo (anche se lo stato non cambia); fra un ordine e l'altro va con il mercato.
12. **Contanti di V6**: la parte non investita (50%) rende i buoni del Tesoro («rendimento sul conto, interessi compresi»). Accanto, come
    informazione, il risultato senza quegli interessi.
13. **Tipo di serie**: serie sul conto (tipo C0): i contanti si tolgono una volta sola, dentro l'esame.
14. **Episodio** = tratto continuo di settimane nello stato «di più» (in V6 anche «di meno» si conta a parte). Si scrive anche il conto unendo
    i tratti separati da meno di 13 settimane. Si contano gli episodi che toccano il 2016-2024.
15. **Al contrario**: la quota in più quando il rango è al massimo 100 - soglia, con la stessa banda; per V6 si scambiano 50% e 150%.
16. **1.000 serie spostate**: lo stato settimanale 2016-2024 ruota di un numero a caso di settimane (seme 129), per tutte e 6 le varianti.
17. **2006-2015**: debito al buono del Tesoro a 3 mesi del giorno prima più 1,5%, su 360 giorni; il resto identico.
