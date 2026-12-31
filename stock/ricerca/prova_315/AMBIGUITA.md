# Prova 315: ambiguità chiuse prima di ogni rendimento

Scritte il 31 dicembre 2026 alle 23:36 (ora universale). Fino a quest'ora nessun rendimento è stato calcolato: solo scarico, universo, abbinamento, scelte.

## Letture scelte
1. **Scelta di marzo 2015**: non si può fare. L'universo chiede 63 giorni di scambi fino a marzo 2015 e i prezzi della ricerca cominciano il 4 gennaio 2016. Usare i primi mesi del 2016 sarebbe guardare in avanti, un'altra fonte di prezzi non è nelle regole. Fino all'asta del 1° aprile 2016 il conto resta in contanti (rende gli interessi, cioè zero oltre i contanti). Il file dell'anno fiscale 2014 non è stato scaricato. La domanda non cambia; mancano 3 mesi su 108.
2. **«Solo lavoro a tempo»**: nel file 2016 del Ministero la colonna del tempo pieno è vuota su tutte le 647.852 righe. Lettura: lavoro a tempo = visto H-1B (che è lavoro temporaneo), nessun filtro in nessun anno. Controllo senza rendimenti: con il filtro del tempo pieno negli anni dove c'è, le 50 scelte sono identiche in tutti e nove gli anni.
3. **Richieste certificate**: stato esattamente «CERTIFIED» (non «certified-withdrawn»); visto esattamente «H-1B» (non H-1B1 Cile e Singapore, non E-3). Ripetizioni dello stesso numero di pratica nello stesso anno fiscale (file trimestrali che si sovrappongono): se ne tiene una, l'ultima.
4. **Ultimo anno fiscale completo**: per la scelta di marzo dell'anno Y l'anno fiscale Y-1 (ottobre Y-2 - settembre Y-1). Ultimo usato: 2023.
5. **Universo**: media degli scambi in dollari dei 63 giorni fino all'ultima seduta di marzo (nel 2016 sono 61); prezzo grezzo di quel giorno almeno 5 $; «società americana» = con legame alla SEC e beni totali da un bilancio americano (10-K o 10-Q) depositato entro la chiusura del giorno della scelta, data dei conti non più vecchia di 18 mesi; fuori fondi (per nome) e settori 6770, 6221, 6726; una classe per società (la più scambiata). Barre a volume zero tolte.
6. **Abbinamento**: nome ripulito identico (la funzione `nucleo` della prova 288: maiuscole, punteggiatura, forma giuridica, sigle dello Stato, «formerly», «dba»), contro i nomi di oggi e passati della SEC e quelli dei bilanci. Nessuna regola per le controllate e nessun nome aggiunto a mano: per esempio Google LLC non diventa Alphabet, «Amazon.com Services» non diventa Amazon. Nome conteso: vince la società più scambiata. I posti di tutti i nomi di una società si sommano.
7. **Quinto più alto**: dentro ogni settore (prime due cifre del codice al momento del bilancio) con almeno 5 abbinate, le prime n diviso 5 (arrotondato per difetto). Si ordinano solo le abbinate. Poi le 50 più alte fra tutti i quinti.
8. **Esecuzione**: scelta alla chiusura dell'ultima seduta di marzo, prezzo di esecuzione = chiusura rettificata della seduta dopo (barre giornaliere, non il file delle aste). Una scelta senza barra quel giorno non si compra e la sua quota resta in contanti.
9. **Copertura**: valore venduto = valore delle azioni comprate (non della parte in contanti), quote intere arrotondate per difetto, riportato alle chiusure di fine mese e al cambio di marzo. Se le comprate superano il conto, il lordo può superare il 200%: si conta in quanti giorni e di quanto.
10. **Contanti**: rende solo il denaro proprio non investito (conto meno comprate, se positivo); il ricavato dello SPY venduto non rende niente.
11. **Segnale rimescolato**: i posti si mescolano fra le società abbinate dello stesso settore nello stesso anno.
12. **Due probabilità**: (a) Sharpe oltre i contanti della versione sopra quello dello SPY (`probabilita_di_battere_lo_spy`); (b) serie differenza strategia meno SPY, con lo sconto per 3 versioni.

## Dove sta ogni costo (`prova.py`, funzione `simula`)
* Commissione Alpaca: zero.
* Tassa SEC 20,60 $ per milione e FINRA 0,000166 $ per azione (al massimo 8,30 $ a ordine): `tasse_vendita`, su ogni vendita (anche lo SPY venduto allo scoperto e la chiusura di chi sparisce).
* Aste 0,0043 $ per azione per lato: `ASTA`, su ogni ordine di azioni e, per prudenza, anche sul fondo venduto.
* Scarto 0,02% per lato su SPY e QQQ: `SCARTO_FONDO`, su ogni ordine del fondo. Azioni nell'asta: nessuno scarto.
* Prestito 3% l'anno sul valore vero del fondo venduto, giorni di calendario su 365: `PRESTITO`; a parte, solo informazione, zero e 15%.
* Dividendi: incassati nei prezzi rettificati dei comprati; pagati sul venduto con il rendimento totale di Yahoo (SPY.csv, QQQ.csv).
* Debito 6,75% l'anno su 360 giorni sui comprati oltre il 100% del conto: `DEBITO`; il ricavato del venduto non lo riduce (a parte, informazione, la versione compensata).
* Margine: ogni giorno conto almeno 25% dei comprati più 30% del fondo venduto (`margine_min`, `margine_sotto`).
* Adesione a operazioni volontarie (100 $): non si applica, non si aderisce a niente. Vendita dopo un calo forte (regola 201): il solo venduto è un fondo, riportato a fine mese.
