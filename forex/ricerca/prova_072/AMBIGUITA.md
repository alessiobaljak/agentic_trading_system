# Prova 72: letture scelte prima di ogni rendimento

Scritte il 2 gennaio 2027 alle 10:22 UTC, prima di leggere un solo prezzo delle valute. Regole al salvataggio `75d52159`.

## Letture
1. **Elenco dell'euro**: il titolo delle regole dice 45 società, l'elenco scritto ne ha 44. Vale l'elenco (44). In tutto 89 simboli.
2. **Chiusura del giorno prima**: l'ultima seduta di Yahoo prima dello stacco, come nel conteggio delle regole (`dati/p072/tmp/conta.py`); se quella riga non ha prezzo la cedola si scarta (se ne scrive il numero). La mediana usa le 252 sedute che finiscono quel giorno.
3. **Percentile**: interpolazione lineare (quella normale di pandas) su 252 giorni da lunedì a venerdì, t compreso.
4. **Giro**: giorni di segnale consecutivi fanno un solo giro. Nella C un segnale che arriva entro il giorno di uscita prolunga il giro. Un segnale uscito il giorno dopo l'uscita apre un giro nuovo.
5. **Entrata mancata**: se alle 16:00 di Londra (più 5 minuti, cioè fino alle 16:04 comprese) non c'è prezzo, quel giorno non si entra; se il giorno dopo c'è ancora segnale si ritenta. Soglia del controllo 4: entrate mancate divise per entrate tentate, per anno, le tre valute insieme (le regole per questo controllo non dicono «per ogni valuta»). Si scrive anche per valuta.
6. **Prezzo**: apertura del primo minuto dalle 16:00 di Londra. Uscita: il primo minuto dalle 16:00 di Londra o, se manca, il primo dopo, con le notti passate. Le uscite slittate si contano.
7. **Serie giornaliera**: posizione valutata alle 17:00 di New York; il valore di ogni giorno è 1,5 (o 1) volte la variazione del guadagno dell'operazione, come frazione del conto all'apertura (dentro un'operazione di pochi giorni il conto si considera fermo). Un giorno fuori calendario si somma al successivo.
8. **Notizie forti**: entro 5 minuti (prima o dopo, prudente) dalle ore fisse di `forex/README.md` e dalle riunioni di `banche_centrali.csv`: differenza di mercato e scarto per 3, commissione no.
9. **Differenza doppia**: si raddoppia tutta la differenza (commissione compresa); lo scarto resta.
10. **Giorni di segnale 2016-2024**: valgono solo i segnali datati dal 1° gennaio 2016 al 31 dicembre 2024.
11. **Coppie (letture in più)**: 21 coppie (14 con l'euro, 6 con il franco senza euro, USDSEK). Lato = segnale della prima valuta (venduta) meno segnale della seconda; se tutte e due o nessuna, fermi. Giorni consecutivi con lo stesso lato fanno un giro; se il lato si gira si chiude e si riapre alle 16:00. Posizione 1 volta il conto.
12. **Probabilità della coppia da sola**: conta 24 prove (21 coppie più 3 versioni), perché le regole dicono «tutte le coppie e le versioni». Per le tre versioni contano solo le tre versioni.
13. **Dollaro contro valuta** (solo descrittivo): parte del dollaro = movimento medio del dollaro contro sterlina, yen, australiano, neozelandese, canadese e corona norvegese, fra la stessa ora di entrata e di uscita di ogni operazione, per 1,5; il resto è della valuta venduta. Senza spese.
14. **Quota di ogni valuta**: somma del netto giornaliero delle operazioni di quella valuta, divisa per la somma del totale.
15. **Periodo** (per il guadagno medio prima e dopo le spese): un giro, dall'entrata all'uscita.
16. **Controllo 5** (a mano): un pagamento per ciascuno dei sei paesi (Svizzera, Svezia, Germania, Francia, Spagna, Italia).

## Dove sta ogni spesa di `forex/README.md`
| Spesa | Dove |
|---|---|
| Differenza fra acquisto e vendita, per coppia, mese, giorno e ora | `spese.differenza`, una volta a giro, nel minuto in cui si compra (entrata se si compra la coppia, uscita se si vende) |
| Allargamento 16:55-17:00 di New York | dentro `spese.differenza` |
| Commissione 0,007% a giro | dentro `spese.differenza` |
| Scarto per ogni ordine a mercato | `spese.scarto`, sul prezzo di entrata e su quello di uscita |
| Notizie forti per 3 | `differenza(..., forti)` e scarto per 3 (punto 8) |
| Interessi della notte con margine e notte tripla | `spese.notte`, ogni sera alle 17:00 di New York attraversata |
| Guadagno in dollari | cambio della seconda valuta all'uscita (o la sera) diviso quello all'entrata |
| Lira turca | nessuna regola qui vende lire (EURTRY si può solo vendere, cioè comprare lire): niente conto a parte |
| Ordini a limite, protezioni, obiettivi | non ce ne sono |

## Aggiunta delle 10:35 UTC, prima di ogni rendimento
* Regole con l'aggiunta salvate in `9d25438b`. I prezzi sono quelli di `dati.minuti` con il 2023 riempito dalla seconda fonte (28 coppie principali e incroci); la corona svedese contro dollaro e le coppie emergenti restano con i buchi.
* Controllo 4 rifatto con la lettura del punto 5 e la stessa soglia: A 21,7%, B 17,9%, C 16,7% (al massimo 35%). Passa. I file del primo controllo sono `primo_*`.
17. **Cambio della seconda valuta** (coppie in più): ultimo prezzo prima dell'istante (entrata, uscita, 17:00 di New York).
