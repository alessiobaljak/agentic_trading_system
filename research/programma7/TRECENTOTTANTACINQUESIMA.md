# Prova 385 — ricerca nei dati: dai minuti alle ore (idea 425)

Terreno scritto dalla sessione principale il 2 gennaio 2027, prima di ogni calcolo. Non c'è un'idea da verificare: la regola la trova chi cerca, guardando i dati («l'obiettivo è trovare, non andare a indovinare ma a trovare», il proprietario, 2 gennaio 2027). Nessun risultato di altre prove in questo file.

## Dove si cerca
Dove si muovono i soldi da un minuto all'altro: candele a 1 e a 5 minuti di tutte le monete che le hanno, con volumi, numero di scambi e acquisti a mercato se ci sono, funding e premio del perpetuo come contorno, e le prime ore e i primi giorni delle monete appena quotate. Tenute da un minuto a dodici ore. I minuti in casa non ci sono per tutte le monete e tutti i mesi: prima di cercare si guarda quali mancano, perché possono non mancare a caso.

## Gli anni
* **Ricerca**: 2021-2022, più il 2020 dei perpetui da quando ci sono e il 2018-2020 a pronti dove bastano apertura, chiusura e volume. I dati si leggono solo con `research/src/anni_di_ricerca.py`, che si ferma al 31 dicembre 2022.
* **Giudizio**: 2023-2024. Chi cerca non lo legge mai. Lo calcola un altro ricercatore, una volta sola, con le ricette già salvate.
* Il 2025-2026 è chiuso come sempre.

## Che cosa può variare
Tutto: le monete (una, poche, tutte), il fatto che fa partire l'operazione, l'ora, i segnali e quanti insieme, a mano o con un modello che impara, comprare o vendere o tutti e due, ordini a mercato o in attesa (con il riempimento severo del metodo), uscite, durata fino a dodici ore, quote, quante posizioni, copertura, leva. Nessun tetto ai tentativi.

## Che cosa si cerca
La ricetta che fa crescere di più il conto dopo tutte le spese, con una discesa fino al 35% (è lo stop dei conti) e una leva fino a 3 volte il conto. Deve poter chiudere ogni anno in guadagno.

## Spese, minimi, conto
Come da metodo (`METODO_PROVE.md`, parti 2 e 5): conto da 1.000 USDT, accanto 10.000; spese, funding, margine e minimi veri sempre accesi.

## Che cosa si consegna
1. Il programma della ricerca e, nel registro delle varianti, una riga per ogni famiglia di tentativi con quante versioni ha.
2. **Da una a tre ricette congelate**, in ordine, con un programma che va da solo su qualunque anno: ogni scelta scritta, e per i modelli come e quando si riallenano, sempre solo col passato.
3. Quanto rendono negli anni di ricerca, pezzo per pezzo, e quanto rende una ricerca uguale su segnali mescolati.
4. Il perché che si vede nei dati: chi paga. Se non si capisce si scrive «non si capisce».
Se non c'è niente che valga la pena, lo si scrive e non si congela niente.

## Esame (`REGOLE_COMUNI.md` sezione 4, `ASTICELLA.md` sezione 8)
L'esame in vigore su tutto il 2021-2024. In più, sul 2023-2024 da solo: i due anni in guadagno e probabilità che non sia fortuna da 0,95. Ogni ricetta fa l'esame da sola; va avanti ogni ricetta che passa, con la sua revisione e il suo 2025-2026.

## Il periodo chiuso: che cosa deve succedere per passare
Punto 12 del metodo.

## Ricette congelate
Le scrive la sessione principale dopo la ricerca, prima del giudizio.

## Entrata e uscita
Dal vivo fra la chiusura di un minuto e l'ordine passa qualche secondo: l'ordine a mercato parte all'apertura del minuto **dopo** quello successivo alla chiusura (un minuto intero di ritardo). Accanto, per informazione, due e cinque minuti di ritardo.
