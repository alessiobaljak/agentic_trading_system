# Ambiguità chiuse (prova 006)

Scritte alle 2027-01-01 10:55 UTC, prima di ogni rendimento.

1. **Notte**: sera (New York) di domenica-giovedì; il guadagno va nel giorno di scambio dopo. Se quel giorno non è in calendario (25 dicembre, 1° gennaio) si somma al giorno dopo (README).
2. **P0**: chiusura dell'ultimo minuto iniziato fra le 18:45 e le 18:59 di New York; se non c'è, la notte si salta.
3. **s**: ultime 20 notti del calendario delle notti (anche quelle vuote); una notte è valida se ha P0 e almeno 210 minuti fra le 19:00 di New York e le 07:00 di Londra; servono 15 valide. Primi dati: gennaio 2016 (nessun avvio prima).
4. **Ordini**: minuti iniziati fra le 19:00 e le 23:59 di New York. Il limite paga L anche se il minuto apre oltre (nessun miglioramento). Lo stop vale anche nel minuto dell'entrata; l'obiettivo no.
5. **Uscita**: apertura del primo minuto dalle 07:00 di Londra in poi. Se si esce dopo le 17:00 di New York si contano le notti di interessi.
6. **Quote**: contano le posizioni ancora aperte nel minuto del riempimento (anche quelle che escono in quel minuto); a parità di minuto, ordine alfabetico; l'ordine rifiutato è annullato per la notte.
7. **Conversione in dollari**: cambio dell'ultimo minuto noto di GBPUSD, USDCHF, USDCAD all'entrata e all'uscita.
8. **Notizie (per 3)**: non c'è un calendario dei dati nell'area. Dentro la finestra l'unico incrocio regolare è l'uscita delle 07:00 di Londra con i dati britannici dal 2020. Lettura prudente: per 3 differenza e scarto su **tutte** le uscite alle 07:00 delle coppie con la sterlina dal 2020 (anche nei giorni senza dati). Per il comprato, che nei prezzi non paga differenza all'uscita, si toglie la differenza di quell'ora una volta (metà dei due in più). Si mostra accanto il conto senza questo per 3. Dati tedeschi delle 08:00 di Francoforte non trattati come forti; riunioni d'emergenza non cercate.
9. **Differenza doppia**: si raddoppia la tabella (col ricarico) sia nel riempimento sia nel prezzo d'acquisto.

## Dove sta ogni spesa del README (motore.py)
| Voce | Dove |
|---|---|
| Differenza (tabella) e ricarico 0,01% | `spese.differenza`: riempimento di acquisto/vendita/obiettivo, ricompra del venduto (obiettivo, stop, uscita) |
| Scarto 0,002% | `spese.scarto` su stop e uscite a mercato; gli ordini a limite no |
| Notizie per 3 | lettura 8 |
| Interessi della notte | `spese.notte` per ogni 17:00 di New York passata (di norma nessuna) |
| Lira turca, Singapore, contanti fermi | non applicabili |
| Ordine a limite / stop saltato / stesso minuto | `motore.notte_coppia` |
