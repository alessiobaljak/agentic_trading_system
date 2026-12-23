# Prova 158: letture delle regole, scritte PRIMA di calcolare qualunque rendimento delle varianti (23 dicembre 2026)

Visti prima di scrivere: date, stacchi, scambiato e differenze fra le due fonti (`risultati/controllo_dati.md`), e le misure già pubblicate
della 153 e della sua revisione. Nessun rendimento delle varianti né del paniere.

## Il conto
1. **Calendario**: le righe di IEF (Yahoo), come 88 e 153. T0 = ultima riga del mese; T−3 = tre righe prima.
2. **Voci**: SPY, IEF, i cinque fondi, contanti (negativi = debito). Quote cambiate solo alla chiusura di T−3 e di T0; in mezzo si muovono con i
   prezzi (il paniere non è riportato in parti uguali dentro la finestra). Fuori finestra: solo SPY.
3. **Pesi** sul conto dopo i costi: SPY 100%, più V1 20% a ciascuno dei cinque; V2 50% IEF e 10% a ciascuno; V3 LQD 100%; V4 MUB 100%; V5 PFF 100%.
4. **Debito**: «sul saldo di regolamento (T+1)»: l'interesse della notte fra la seduta i−1 e la i si calcola sul saldo della chiusura della seduta
   i−2 (regolato entro i−1), 6,75% su 360 per ogni giorno di calendario fra le due chiusure. Stesso ritardo per incassare le vendite. T+1 per
   tutti gli anni, anche quando il regolamento vero era T+2 o T+3; tasso fisso anche negli anni a tassi zero.
5. **Costi**: 0,02% per lato per tutti i fondi (scritto nelle regole), tassa SEC 0,00206% sulle vendite. Nessun costo per comprare lo SPY la prima volta.
   `stock/README.md` indica 0,05% per i titoli fuori elenco (trappole 9 e 40): accanto V1 rifatta con 0,05% sui cinque fondi.
6. **Inizio**: il paniere esiste dal 10/9/2007 (nascita di MUB). La simulazione parte dalla prima finestra con tutti i fondi.
7. **Periodi**: sviluppo 4/1/2016-31/12/2024; «prima» 2/1/2008-31/12/2015, mai uniti. Niente dal 2025.
8. **V6**: finestre T−3..T0 spostate in avanti di 10 sedute, solo complete (come 88 e 153).

## Lettura fissata (i cinque punti)
9. **Criterio**: rendimento annuo composto sul conto di V1 sopra lo SPY negli stessi giorni E discesa non peggiore (tolleranza 1e-9), 2016-2024.
10. **«Parte aggiunta positiva nel 2008-2015»**: somma dei giorni di (conto − SPY) di V1 maggiore di zero.
11. **«Rendimento al netto di IEF»**: per ogni finestra, rendimento del paniere di V1 da T−3 a T0 (media dei cinque rendimenti di finestra, con le
    distribuzioni) meno beta × rendimento di IEF sugli stessi giorni, **meno i costi del paniere (0,04% più tassa SEC) e meno gli interessi** sul
    100% del conto (dal regolamento dell'acquisto a quello della vendita). Somma per anno; «positivo» = media dei nove anni 2016-2024 sopra zero.
    Lettura letterale e severa: tutte le spese stanno sul residuo. Accanto, senza decidere: la versione in cui anche beta × IEF paga le stesse
    spese, cioè (paniere − spese) − beta × (IEF − spese), e il residuo lordo.
12. **Beta**: regressione dei rendimenti giornalieri del paniere (media semplice dei cinque) su quelli di IEF, sulle 252 sedute che finiscono alla
    chiusura di T−3, togliendo da quelle 252 i giorni di rendimento delle finestre (T−2, T−1, T0). All'inizio del 2008 ci sono meno di 252 sedute:
    si usa quello che c'è (minimo 40). Il beta usa solo il passato.
13. **«Sopra il 95° percentile dei calendari a caso»**: la parte aggiunta annua di V1 nel 2016-2024 (somma dei giorni × 252 / giorni) è sopra il 95°
    percentile della stessa misura sui 1.000 calendari a caso. Accanto: il posto di V1 per rendimento annuo, netto di IEF e 2008-2015.
14. **Calendari a caso**: in ogni mese un blocco di 3 giorni di rendimento consecutivi, tutti dentro il mese; 1.000 estrazioni, seme 158. Se un blocco
    finisce dove comincia il successivo le quote non si vendono e ricomprano: si fa un solo ordine per portare i pesi a quelli voluti.
15. **«Tutti i calendari spostati possibili»**: la finestra di V1 spostata di ogni numero di sedute da −10 a +10, escluso 0 (20 calendari; un mese ha
    19-23 sedute).
16. **«Quante volte la lettura intera passa»**: per ogni calendario finto le stesse cinque condizioni (il suo «V6» è il calendario stesso spostato di
    altre 10 sedute). La condizione 4 per costruzione lascia passare al massimo il 5%: si riporta il conteggio con e senza.
17. **«V6 non guadagna»**: parte aggiunta di V6, al netto di costi e debito, somma 2016-2024 non positiva. Accanto: senza debito e posto fra i calendari.

## Misure accanto (non decidono)
18. Esame `prova_001/esame.py` con `contanti=contanti_giornalieri(...)` e SPY come confronto, per ogni variante e periodo; «tetto» = giorni efficaci mai
    più dei giorni veri (trappola 5). Il giudizio sull'esame vale per V1.
19. **V1 della 153 sugli stessi giorni**: (a) rieseguita con il suo codice e i suoi dati (interessi dal giorno dello scambio), per verificare che torni;
    (b) rifatta con il motore di questa prova (IEF 100%, interessi dal regolamento): è il confronto alla pari.
20. Accanto anche: V1 senza debito, V1 con costi 0,05%, discesa di marzo 2020 e del 2022, notti con leva sopra 2.
21. **Ora dell'ordine** (15:40): le regole non la chiedono e non ci sono le barre in questa prova: non misurata.

## Cose che le regole non coprono e non si decidono qui
* Lo studio citato (*Journal of Financial and Quantitative Analysis*, 2024, ciclo dei rendimenti delle obbligazioni societarie attorno all'ultima
  seduta del mese) **non è stato trovato** (ricerche su Crossref e OpenAlex, `VERIFICA.md`). Non cambia il calcolo.
