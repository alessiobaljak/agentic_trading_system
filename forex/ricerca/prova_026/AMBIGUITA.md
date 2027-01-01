# Prova 026: letture scelte prima di ogni rendimento

Chiuse il 1° gennaio 2027 alle 14:23 (ora di Greenwich), prima di calcolare qualunque rendimento. Regole: salvataggio 1d5a4699 (3d9c3494, scritto anche nelle prime righe di varianti.csv, era il salvataggio più recente del deposito in quel momento).

## Segnale
1. Solo prezzi 2016-2024, come dice «Dati»: il 2013-2015 non si usa come storia. I primi segnali arrivano dopo 40 giorni di scambio del 2016.
2. «60 giorni di scambio precedenti» = le 60 date di dati.calendario() strettamente prima del giorno di scambio della candela; servono almeno 40 candele valide della stessa ora. Il giorno della candela non entra. Le candele scartate per notizie restano nella storia.
3. Fine della candela «fra le 19:00 del giorno prima e le 12:59»: ora di fine da 19:00 a 12:00 comprese; una candela che finisce alle 13:00 è fuori. Controllato solo contando i casi: nel gruppo vengono 66,5 (A), 17,8 (B), 36,3 (C) casi l'anno per coppia con corpo mediano 0,29%, 0,46%, 0,53%, come scritto nelle regole (67, 18, 37; con la fine alle 13 sarebbero 70,6, 18,7, 43,8). Le candele di 4 ore ammesse finiscono alle 21, 1, 5 e 9. Per le altre 20 coppie il conto viene 113, 39, 39 contro 117, 41, 46 delle regole.
4. «Comincia alle 8, 10, 14 ...»: ora di inizio della candela di 1 ora, anche per le 9 di Londra dopo il 2020. Francoforte = fuso Europe/Berlin.
5. «La candela dopo»: si scarta la candela se una decisione cade nell'intervallo che va da una durata prima del suo inizio fino alla sua fine (ora d'orologio). Ore delle decisioni come nel file (Giappone: 11:00 di Tokyo, ora di comodo del file). Canada e Nuova Zelanda non sono nel file: per loro non si scarta niente.
6. Candela con corpo zero: nessun verso, nessuna operazione. Nessun caso di misura normale zero fra le candele ammesse.

## Entrata e uscita
7. Entrata all'apertura del primo minuto che comincia alla fine della candela o dopo, entro 30 minuti compresi.
8. «Già oltre l'obiettivo» sul prezzo del lato che chiude: comprato = prezzo di vendita all'entrata >= obiettivo, si salta; venduto = prezzo di acquisto all'entrata <= obiettivo, si salta (il prezzo di acquisto richiede la differenza, che qui serve a eseguire e non a fare il segnale).
9. Protezione già superata all'entrata (salto, o differenza larga): si entra e si esce nello stesso minuto all'apertura.
10. Obiettivo a limite eseguito quando il prezzo del lato giusto lo supera di almeno lo scarto; si paga il livello. Le regole dicono «scarto su ogni ordine»: lo scarto si toglie anche all'obiettivo (più prudente delle scelte fisse, che lo tolgono solo a mercato e a stop).
11. Uscita a tempo: primo minuto che comincia a (entrata + 4 ore, versione C 12 ore) o dopo, mai oltre le 15:55 di New York del giorno di scambio dell'entrata. Protezione e obiettivo non si guardano più da quel minuto.
12. Una posizione per coppia: una nuova entrata si fa nello stesso minuto dell'uscita precedente solo se quella era all'apertura (a tempo o per salto); dopo protezione o obiettivo serve un minuto successivo. Un segnale saltato per il limite di 25 non occupa la coppia.
13. Limite: al massimo 25 posizioni aperte nel gruppo (28; a parte le altre 20). Allo stesso minuto prima il multiplo più alto, poi l'ordine alfabetico.
14. Ogni posizione vale 0,2 del conto di quel momento (rendimento del giorno = somma di 0,2 per il guadagno di ogni posizione; da sole 1 volta).
15. Le altre 20: si calcolano le tre versioni anche per loro (servono agli Sharpe di tutte le coppie); l'esame del loro gruppo usa i loro tre Sharpe, si legge la versione A.
16. Coppia da sola: passa o no si legge sulla versione A, con 144 Sharpe (48 coppie per 3 versioni).

## Dove sta ogni spesa di forex/README.md
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, una per giro, all'ora in cui si compra | motore.py, prepara: spese.differenza su ogni minuto; comprato = all'entrata, venduto = al riacquisto. Comprende il ricarico di 0,01% e l'allargamento 16:55-17:00 |
| Scarto di ogni ordine | motore.py, operazione: spese.scarto all'entrata e all'uscita |
| Per 3 entro 5 minuti da dati e riunioni | motore.py, finestre: 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020), 9:30 (prima), 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; riunioni di banche_centrali.csv per le due valute. Moltiplica differenza e scarto |
| Interessi della notte | motore.py, operazione: spese.notte per ogni giorno di scambio attraversato alle 17:00 (25 dicembre e 1° gennaio esclusi) |
| Lira turca venduta, 20 punti in più | gruppo.py: 0,20/360 per notte sugli acquisti di USDTRY ed EURTRY, a parte |
| Niente acquisti in attesa 16:55-18:00 | motore.py, operazione: l'obiettivo di chi ha venduto non si esegue in quella fascia |
| Guadagno in dollari col cambio del giorno prima | motore.py, cambio |
| Posizioni aperte valutate alle 17:00 | motore.py, operazione (valori giornalieri) |
