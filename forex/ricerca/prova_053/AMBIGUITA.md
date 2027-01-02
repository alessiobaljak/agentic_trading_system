# Prova 053: ambiguità chiuse prima di ogni rendimento

Chiuse il 2 gennaio 2027 intorno alle 09:22 di Greenwich, prima di calcolare qualunque rendimento (primo calcolo dei rendimenti alle 09:26). Codice salvato al momento: 38b1c584. Nessuna cambia la domanda.

## Segnale e volatilità
1. **P**: chiusura dell'ultimo minuto che comincia fra le 15:30 e le 15:59 di New York. Se non c'è, quel giorno non ha P.
2. **Giorni**: 2016-2024 `calendario()`; 2014-2015 lunedì-venerdì senza 25 dicembre e 1° gennaio.
3. **M senza P**: si prende il giorno di calendario prima, fino a 5. Vale anche per P(fine M−h). Se manca ancora una durata richiesta o la volatilità, non si manda nessun ordine per quella coppia (restano le quantità che ha). I casi si contano.
4. **Volatilità**: r fra due P consecutivi disponibili (un giorno senza P si salta, il rendimento successivo copre due giorni). Pesi (1−d)·d^i con d = 60/61 su tutta la storia dal 2014, **riportati a somma 1**; la media usa gli stessi pesi; almeno 120 rendimenti; compreso il rendimento di M. sigma = radice(261 × varianza pesata), mai sotto 5%.

## Quote ed esecuzione
5. **Conto del momento**: saldo più guadagni aperti valutati, per ogni coppia, al prezzo del suo ordine di quel giorno (o, se l'ordine non si fa, all'ultimo prezzo noto alle 9:00), prima delle spese del giorno.
6. **Prezzo delle 9:00**: apertura del primo minuto che comincia dalle 9:00 in poi, entro le 17:00 di New York. Se non ce n'è nessuno, si rifà il giorno di calendario dopo. La regola "entra solo entro 5 minuti" della scheda non vale perché le regole dicono altro. Si contano gli ordini oltre 5 minuti e quelli spostati di giorno.
7. **Quantità**: unità = valore voluto in dollari / (prezzo × cambio in dollari della seconda valuta del giorno prima). Fra un mese e l'altro le unità restano ferme.
8. **Dollari**: cambio = ultimo prezzo prima delle 17:00 del giorno di calendario prima; anche il guadagno di ogni giorno si converte con quello.
9. **Valutazione**: ultimo prezzo prima delle 17:00 di New York di quel giorno (se manca, l'ultimo noto).
10. **Chiusura finale**: apertura del primo minuto dalle 16:00 del 31 dicembre 2024 (prima delle 17:00); se non c'è, l'ultimo prezzo noto. Quel giorno non si conta la notte.
11. **Limite 5**: sulla somma dei valori voluti a ogni cambio di mese. Se poi sale per i prezzi non si taglia; si scrive il massimo.

## Letture accanto
12. **Le 28 e le 20**: ciascuna è un conto a sé da 10.000 $ con la stessa formula, divisa per il numero delle sue coppie (28 o 20) invece di 48, limite 5. Per la probabilità contano gli Sharpe delle versioni A, B, C calcolate sullo stesso gruppo (servono solo a questo e vanno nel registro delle varianti).
13. **Coppia da sola**: versione A, valore = S × 1 volta il conto a ogni cambio di mese (senza volatilità né divisione); probabilità con i 48 Sharpe.
14. **serie_coppie_A.csv.gz**: contributo di ogni coppia al netto del gruppo (la somma fa la serie). In più `serie_coppie_sole_A.csv.gz`: le 48 coppie da sole.
15. **Quota di una valuta**: due conti, il netto di tutte le coppie che la contengono diviso il netto del gruppo (ogni coppia conta per due valute), e la divisione a metà fra le due valute (somma 100).
16. **Differenza doppia**: si raddoppia tutto quello che restituisce `spese.differenza` (commissione compresa), lo scarto resta.

## Dove sta ogni spesa della scheda
| Spesa | Dove nel calcolo |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno, ora | `spese.differenza` su ogni quantità comprata, all'istante dell'ordine (`motore.py`) |
| Commissione 0,007% a giro | già dentro `spese.differenza` |
| Allargamento 16:55-17:00 di New York | già dentro `spese.differenza` (nessun ordine cade lì, salvo ripieghi) |
| Scarto 0,002% / 0,01% | `spese.scarto` su ogni ordine, comprato o venduto |
| Notizie forti e riunioni (per 3) | `prepara.forti`: 5 minuti intorno a 8:30, 10:00, 14:00 di New York; 7:00 (dal 2020) o 9:30 (prima) e 12:00 di Londra; 13:45 / 14:15 di Francoforte; ogni riunione di `banche_centrali.csv`. Passata a `differenza` e moltiplica anche lo scarto |
| Interessi della notte e margine (0,75%, 2%, 4%), notte tripla | `spese.notte` per ogni giorno di calendario tenuto alle 17:00, sul valore in dollari alle 17:00; il margine è separato nei totali |
| Lira turca: 20 punti in più a chi vende lire | conto a parte su USDTRY ed EURTRY comprate |
| Notti del 25 dicembre e 1° gennaio | non contate (come dice la scheda) |
| Interessi sui contanti | non contati |
| Ordini a limite, stop, protezioni | non ce ne sono |
