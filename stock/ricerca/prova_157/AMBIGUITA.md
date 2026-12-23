# Prova 157: letture delle regole, chiuse il 23 dicembre 2026 PRIMA di ogni rendimento delle varianti

Visti prima di scrivere: righe delle tabelle, date, simboli, motivi, prezzi e volumi giornalieri (filtri, controllo dei salti e dei volumi), rendimenti annui di IJH e IJR (confronto Alpaca/Yahoo). Nessun rendimento delle varianti.

## Eventi
1. Entrate con `E` dal 1/1/2017 al 31/12/2024. Nessuna esclusione di anni con poche date (la 78 toglieva il 400 del 2017; le regole qui lo contano). Contano anche le righe senza titolo tolto (per questo i conteggi superano di 1-2 quelli delle regole).
2. **Classe**: migrazione se il titolo entrato è fra i tolti di un altro indice (500, 400, 600) con `E` ±1 giorno di calendario; «verso il basso» se l'indice di partenza è più grande (500→400, 400→600, anche 500→600), «verso l'alto» se più piccolo; altrimenti pura. V1: pure; V3: verso il basso; V4: tutte.
3. **Data d'annuncio** `A`: quella della 78 (`date=` del primo riferimento di S&P, poi la data nell'indirizzo); in più, se l'indirizzo dello stesso riferimento ha una data **più tardi** di `date=`, vale quella. Motivo: nessun ordine prima dell'annuncio (due casi in cui il volume conferma l'indirizzo: MRCY e AHCO).
4. `iA` = ultima seduta ≤ `A`, `iE` = prima seduta ≥ `E`; `n = iE − iA` in 1-15 (con `A` = `E` o dopo: scartato).
5. **20 sedute**: ci vogliono almeno 20 sedute proprie prima di `A` per tutti (servono comunque per il volume medio), con o senza «spin». Le società nate da scorporo le cui barre prima di `A` sono della società madre (AAN 2020, CR 2023, XPER 2022) sono scartate.
6. Il vuoto di 10 sedute nei 120 giorni (regola della 78) si conta dalla prima barra del titolo: una quotazione recente con almeno 20 sedute vale.
7. **Simbolo giusto**: barre chieste con `asof` = `E` (la società che aveva il simbolo quel giorno). Il confronto del nome con l'elenco di oggi (regola della 78) non si applica più perché scarta società solo rinominate; al suo posto il controllo del volume alla vigilia dell'ingresso. VSXY 2023 e CSW 2024 (la pagina scrive il simbolo cambiato dopo) si chiedono senza `asof`.
8. Chiusura ≥ 5 $ e volume medio a 20 sedute ≥ 100.000 sulle barre non aggiustate fino ad `A`.

## Conto
9. Giorni: tutte le sedute dal 3/1/2017 al 31/12/2024 (anche senza eventi). SPY rettificato di Yahoo; titoli e IJH/IJR rettificati di Alpaca («all»).
10. SPY = 100% del conto: si riporta al 100% alla chiusura di ogni giorno con un'entrata o un'uscita. Nessun costo per il primo acquisto (come lo SPY di confronto).
11. Grandezza: 10% del valore del conto della chiusura precedente, per il titolo e per l'ETF.
12. **Quote intere** solo per lo scoperto, sul prezzo non aggiustato all'entrata; conto iniziale **10.000 $** (la parte di una strategia nel demo dell'area); accanto 100.000 $ e quote frazionate. Il titolo comprato si frazione.
13. Posti: al massimo 5 eventi (V2: 10). Ordine di precedenza: giorno d'ingresso, poi `A`, poi `E`, indice, simbolo; chi non trova posto è saltato per sempre. Un posto si libera dopo la chiusura di uscita.
14. `E` = seduta dopo `A`: compra all'apertura e vende alla chiusura dello stesso giorno (contato). V5 compra alla chiusura di `iA+1`: serve almeno `n` = 3, altrimenti la tenuta è zero e l'evento si salta.
15. **V6**: gli eventi di V1, comprati all'apertura della seduta `iE+20` e venduti dopo lo stesso numero di sedute della V1; stessa copertura e stesso limite di posti; fuori dal 2024: saltati. «Non guadagna» = parte aggiunta netta 2017-2024 ≤ 0 (accanto il lordo).
16. **Costi**: commissione 0,05% per lato su tutto (SPY e IJH/IJR compresi, come la 78), scarto 0,02% sui titoli (accanto 0,10%) e 0,01% sugli ETF; SEC 0,00206% su ogni vendita.
17. **Debito**: 6,75%/360 per giorno di calendario sul contante negativo regolato (T+1); il titolo comprato crea debito, l'incasso dello scoperto resta bloccato; guadagni e perdite dello scoperto passano ogni giorno nel contante. Nessun interesse sul contante positivo.

## Lettura
18. «Parte aggiunta» = rendimento del conto meno quello dello SPY, somma dei giorni; positiva in 2017-2020 e in 2021-2024. «Criterio» = annuo composto sopra lo SPY e discesa non peggiore (tolleranza 1e-9).
19. **Rimescolamenti** (1.000, seme 157): per ogni evento di V1, spostamento a sé di 20-250 sedute, prima o dopo a caso, stessa durata; si ripesca se esce da 2017-2024 o il titolo non ha barre. Stessi posti e costi. Il 95° percentile è sulla parte aggiunta 2017-2024 netta.
20. «Lettura intera» di un rimescolamento = criterio, due metà positive, sopra il 95° percentile, e il suo controllo (20 sedute dopo la `E` spostata) ≤ 0; accanto con la V6 vera al posto del controllo spostato.
21. «Per evento, netto» = guadagno del titolo più l'ETF, meno costi delle due gambe, diviso la somma comprata; interessi a parte.
22. Esame: `prova_001/esame.py` con `contanti=`, SPY di confronto sugli stessi giorni, nessuno sconto per le prove (decisione dell'11 dicembre).
