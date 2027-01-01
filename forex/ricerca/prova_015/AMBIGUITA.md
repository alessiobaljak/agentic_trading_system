# Prova 015: ambiguità chiuse prima di ogni rendimento

Scritte il 2027-01-01 12:32 UTC, prima di qualsiasi calcolo di guadagni.

## Letture scelte
1. Candele: giorno di scambio = ora di New York + 7 ore; candela k = ore intere da 0 del giorno divise per N. Fine = fine nominale dell'intervallo. Valida con almeno 15×N minuti.
2. «Massimo/minimo delle 55 (20) candele precedenti»: massimi e minimi (non chiusure) delle candele valide precedenti, quella del segnale esclusa.
3. Ampiezza media: ampiezza vera di Wilder (con la chiusura della candela valida precedente), avvio con la media semplice delle prime 20, candela del segnale compresa.
4. Prezzo d'entrata della protezione: quello pagato davvero (chi compra: vendita × (1 + differenza); chi vende: vendita). Protezione = entrata meno/più 2 ampiezze. La distanza usata per la quota è 2 ampiezze / prezzo d'entrata.
5. Protezione: si guarda dal minuto d'entrata compreso. Riempimento al livello (o all'apertura del minuto se ha saltato); lo scarto si toglie come spesa, una volta sola per ordine (equivale a «livello più lo scarto»), anche sul riempimento al salto.
6. Differenza nelle finestre delle notizie per 3 anche per decidere se la protezione di chi è venduto è toccata (prezzo d'acquisto più alto: più prudente). Finestra: da 5 minuti prima a 5 minuti dopo, ogni giorno.
7. Uscita di canale: primo minuto dalla fine della candela, senza il limite dei 30 minuti e senza il rinvio alle 18:00 (è scritto solo per l'entrata; alle 17:00 la spesa è più cara). Contano solo le candele che finiscono dopo l'entrata.
8. «Candela successiva» dopo l'uscita: la sua fine è dopo l'ora dell'uscita. Un segnale saltato per i limiti o per mancanza di prezzo non si recupera; vale il segnale di una candela dopo.
9. Entrata: il ritardo di 30 minuti si conta dall'ora prevista (fine candela, oppure le 18:00).
10. «Conto al momento»: conto con le posizioni aperte valutate all'ultima chiusura oraria nota. Somma dei valori e netto per valuta: con i valori in dollari all'apertura, divisi per il conto al momento. Il limite di 2 volte vale anche per il dollaro.
11. Ordine degli eventi: le uscite di canale dello stesso istante liberano posto alle entrate; le protezioni scattate dentro un minuto liberano posto solo dal minuto dopo.
12. Cambio in dollari: prezzo della coppia col dollaro al momento dell'entrata e dell'uscita (non la chiusura del giorno, che non sarebbe ancora nota).
13. Interessi: una notte per ogni 17:00 di New York di un giorno lavorativo con entrata < 17:00 <= uscita (`spese.notte`, mercoledì o giovedì triplo).
14. Differenza «intera una volta per giro»: si confrontano i due modi (metà entrata + metà uscita; tutta sull'ordine di acquisto) sommando le spese di tutti i candidati, prima di guardare guadagni; si usa il più caro.
15. Differenza doppia: tutta la tabella (ricarico compreso) per 2, anche nei prezzi di acquisto; si rifà tutto il calcolo, solo per la versione fissata.
16. Lira turca: il conto a parte toglie 20 punti l'anno (per notte di calendario, /360) a chi è comprato su USDTRY o EURTRY.
17. Chiusura finale: ultimo minuto prima delle 17:00 di New York del 31/12/2024.
18. Quota di una valuta: somma dei guadagni netti (in dollari) delle operazioni che contengono la valuta, divisa per il guadagno netto totale (ogni operazione conta in due valute).
19. `serie_coppie_C.csv.gz`: conto di ogni coppia da sola. `operazioni_*.csv.gz`: operazioni eseguite dei due gruppi (colonna «gruppo»).
20. 15/1/2015 non è nei dati.

## Dove sta ogni spesa del README
| Spesa | Dove |
|---|---|
| Differenza (tabella per coppia, anno, giorno, ora, ricarico 0,01% dentro) | `prepara.py`: `spese.differenza` per ogni minuto, colonna `d` di entrata e uscita |
| Scarto 0,002% o 0,01% per ordine | `prepara.py`: `spese.scarto`, una volta per ordine |
| Notizie per 3 (differenza e scarto) | `prepara.py`: maschera `notizie` |
| Interessi della notte, margine nei due versi, notte tripla | `conti.py`: `spese.notte` sui giorni lavorativi |
| Lira turca +20 punti | `conti.py`: conto a parte |
| Interessi sui contanti fermi | non contati, come scritto |

## Aggiunta delle 12:35 UTC (prima di ogni guadagno)
Punto 14: confronto sui soli costi dei candidati: metà e metà 0,0577% / 0,0537% / 0,0510% (1, 2, 4 ore); tutta sull'ordine di acquisto 0,0602% / 0,0563% / 0,0529%. Vale il secondo, più caro. Il primo è riportato accanto.
