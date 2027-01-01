# Prova 021: letture chiuse prima di ogni rendimento

Scritto il 1° gennaio 2027 alle 13:27 UTC, dopo il calendario e prima di leggere un solo prezzo.

## Calendario
* Fonti e regole di costruzione: `calendario.py` (pagine salvate in `forex/ricerca/dati/p021/pagine/`). 543 riunioni, 2016-2024.
* Conteggi per anno (2016..2024): Riserva federale 8 ogni anno; Banca centrale europea 8; Banca d'Inghilterra 11,8,8,8,8,8,8,8,8; Giappone 8; Australia 11 (2016-2023), 8 (2024); Svizzera 4; Riksbank 6,6,6,6,5,5,5,5,8; Norges 6,6,8,8,8,8,8,8,8.
* Riunioni d'emergenza fuori (Riserva federale 3 e 15 marzo 2020; Banca d'Inghilterra 11 e 19 marzo 2020; Giappone 22 maggio 2020; Australia 19 marzo 2020; Norges 13 e 20 marzo 2020).
* Programmate poi annullate o spostate, segnate com'erano decise prima (regola «Chiuso prima del calcolo»): Riserva federale 18 marzo 2020; Giappone 19 marzo 2020 (anticipata al 16) e 28 aprile 2020 (ridotta al 27); Banca d'Inghilterra 15 settembre 2022 (spostata al 22); Norges 19 marzo 2020 (nel rapporto 4/19 la riunione è del 18, l'annuncio il giorno dopo).
* Controllo contro una seconda pagina (tre date a caso per banca, seme 21): date confermate. Per tre pagine l'indirizzo provato non esisteva (Giappone 2016, Riksbank 2024, Norges 2016) e sono state confermate con un altro indirizzo della stessa banca. Il 19 marzo 2020 di Norges sulla pagina della riunione di marzo porta il 13: confermato con la tabella delle riunioni del rapporto 4/19.
* Ore: Riserva federale 14:00 di New York (confermata sulle pagine delle tre date); Banca centrale europea 13:45 fino a giugno 2022, poi 14:15 di Francoforte (scheda del mercato); Banca d'Inghilterra 12:00 di Londra, 7:00 il 7 maggio, 6 agosto e 5 novembre 2020; Australia 14:30 di Sydney; Svizzera 9:30 di Zurigo; Riksbank 9:30 di Stoccolma; Norges 10:00 di Oslo; Giappone finestra 11:00-14:00 di Tokyo. Le ore di Australia, Svizzera, Riksbank, Norges e le 7:00 inglesi del 2020 **non sono confermate su una pagina della banca**: sono le ore abituali note.
* Peso messicano e rand (accanto, fuori dal giudizio): **non fatti**. La pagina della banca del Messico risponde 404 e quella del Sudafrica non dà l'elenco nella pagina; l'incarico chiede il calendario delle otto banche.

## Segnale
1. Paniere: «le altre sei» fra otto valute elencate fa in realtà sette. Si usano **tutte le altre dell'elenco** (7) per USD, EUR, GBP, JPY, CHF, AUD: non si sceglie quale togliere. SEK e NOK: solo contro USD ed EUR (le sole coppie dell'elenco).
2. Rendimento della coppia col segno positivo se la valuta che decide è la prima, negativo se è la seconda; media semplice.
3. Prezzo prima: chiusura dell'ultimo minuto cominciato fra T-5 e T-1. Prezzo dopo: chiusura dell'ultimo minuto fra T+55 e T+59 (Giappone: fine T = 14:00 di Tokyo).
4. «Manca il prezzo in più di metà»: con meno della metà delle coppie mancanti si fa la media di quelle presenti.
5. Mediana: i 60 giorni di `calendario()` precedenti la data locale dell'annuncio, senza quelli con una riunione programmata di quella banca; stessa ora locale e stessa finestra; servono almeno 40 giorni con il movimento calcolabile, altrimenti niente segnale. Prima che ci siano 60 giorni dal 1° gennaio 2016 niente segnale.

## Entrata, uscita, quote
6. Entrata: apertura del primo minuto fra T+60 e T+64 (Giappone: fra le 14:00 e le 14:04 di Tokyo). La coppia senza prezzo salta e la sua parte non si ridistribuisce.
7. «Venerdì dopo le 16:00»: fine finestra oltre le 16:00 di New York di venerdì, o di sabato e domenica: niente.
8. Giorno di scambio dell'entrata D = data di New York più 7 ore. A: 16:00 di New York del giorno di `calendario()` dopo D. B: primo 16:00 di New York dopo l'entrata. C: 16:00 del terzo giorno di `calendario()` dopo D. Uscita: apertura del primo minuto dalle 16:00.
9. Uscita oltre il 31 dicembre 2024: l'operazione non si conta.
10. Limite 5 volte: somma delle quote delle posizioni ancora aperte al momento dell'entrata; eventi con la stessa ora di entrata si dividono lo spazio in proporzione. Il controvalore è la quota per il conto alle 17:00 precedenti.

## Spese (`forex/README.md`): dove stanno (tutte in `prova_021.py`)
* Differenza fra acquisto e vendita, con ricarico e allargamento delle 16:55: `spese.differenza`, una volta per giro, all'ora in cui si compra (entrata del comprato, uscita del venduto).
* Scarto di ogni ordine: `spese.scarto`, entrata e uscita.
* Per 3: entrata o uscita entro 5 minuti (compresi) da 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020), 9:30 (prima), 12:00 di Londra; 13:45 (fino a giugno 2022) o 14:15 di Francoforte; annunci del calendario delle otto banche (Giappone: le 11:00 e le 14:00 di Tokyo non contano come ora d'annuncio; la sua finestra è già scambiata solo dopo le 14:00, che si conta come annuncio per prudenza). Moltiplica differenza (ricarico compreso) e scarto.
* Interessi: `spese.notte` per ogni 17:00 di New York fra entrata e uscita (anche quella in più se l'uscita scivola oltre le 17:00), tripla compresa; 25 dicembre e 1° gennaio non si contano.
* Dollari: `dati.in_dollari` del giorno prima. Posizioni valutate alle 17:00 di New York; giorni fuori calendario sommati al giorno dopo.
* Lira turca e Singapore: non toccate da questa prova. Interessi sui contanti: non contati.
