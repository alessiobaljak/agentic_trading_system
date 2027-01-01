# Prova 019: candele da 1, 2 e 4 ore, il rientro dentro le bande quando il giorno non ha tendenza, chiuso in giornata

Scritta il 1° gennaio 2027, prima di ogni calcolo di rendimento. Tipo: in giornata, su candele. Richiesta del proprietario: «proprio pure day trading», «candele da 1 ora a 4», «tutti i tipi di pair e monete».

## 1. Perché dovrebbe funzionare, e la fonte
* Quando non ci sono notizie né tendenza, una spinta forte di poche ore viene spesso da qualcuno che **ha fretta** di cambiare (un'impresa, un ordine di copertura, gli stop di altri). Chi gli sta di fronte si fa pagare e il prezzo torna verso il suo valore medio.
  **Chi paga**: chi ha fretta e chi compra la rottura in un mercato fermo.
* Fonti: John Bollinger, «Bollinger on Bollinger Bands», 2001 (le bande e il rientro); video e forum di chi scambia (per esempio youtube.com/watch?v=W_vSFvnFsgE e youtube.com/watch?v=c9-SIpy3dEw, letti solo per titolo: nessuna regola precisa verificata);
  Blake LeBaron, «Foreign Exchange Reversals in New York Time» (people.brandeis.edu/~heidifox/fx.pdf): inversioni di un'ora nelle ore di New York, **al lordo** buone e al netto deboli o negative, dati fino al 2006.
* **Il perché è debole-medio**: nessuno studio trovato mostra un guadagno netto per chi paga la differenza. Si prova perché le candele da 1 a 4 ore in giornata le ha chieste il proprietario e questa forma non è ancora stata provata.
* Parenti (solo nomi): crypto 46 e 108, azioni 238 (regole con le bande); forex 16 (ritorno dentro una tendenza forte) e forex 17 (rifiuto sul massimo della settimana). Domanda diversa: qui si scambia **solo quando la tendenza del giorno manca**, sulle candele di valute.

## 2. Dati
Prezzi a un minuto HistData 2016-2024 già presenti, letti con `dati.minuti` (ora di Greenwich, prezzo di **vendita**). Spese da `spese.py`. Nessun dato nuovo. Solo fino al 31/12/2024.

## 3. Coppie
* **Gruppo che si giudica (deciso ora): le 32 coppie fra le dieci valute più scambiate** (USD, EUR, GBP, JPY, CHF, AUD, NZD, CAD, SEK, NOK, DKK), senza le tre legate: le 7 principali, i 21 incroci, EURNOK, EURSEK, USDNOK, USDSEK. Motivo: spesa piccola rispetto alla candela (`candele_spese.csv`).
* Accanto, calcolate tutte: il gruppo delle 48, le emergenti, e **ognuna delle 48 coppie da sola**. Una coppia da sola passa solo se supera l'esame contando nella probabilità tutte le 48 coppie per tutte le versioni.

## 4. La candela e il segnale
* Candele di N ore allineate al giorno di scambio: la prima comincia alle **17:00 di New York** (con l'ora legale di New York). Una candela si conosce **solo alla sua fine**. Una candela con meno di metà dei minuti non dà segnale (si conta).
* Bande: media semplice delle ultime 20 chiusure di candele di N ore (compresa quella appena chiusa), più e meno 2 deviazioni standard (della popolazione) delle stesse 20.
* **Giorno senza tendenza**: sulle chiusure giornaliere (17:00 di New York) già finite, la media delle ultime 20 si è spostata negli ultimi 5 giorni, in valore assoluto, meno di 0,5 volte l'ampiezza vera media di 20 giorni (ATR semplice). Si calcola solo con i giorni chiusi prima di quello del segnale.
* **Segnale di vendita**: la candela di prima ha chiuso sopra la sua banda alta, quella appena chiusa ha chiuso sotto la banda alta e ancora sopra la media. **Di acquisto**: lo specchio sulla banda bassa.
* Valgono solo le candele che **finiscono fra le 03:00 e le 12:00 di New York** comprese. Al massimo un'operazione al giorno per coppia (il primo segnale).

## 5. Entrata, uscita, stop
* Entrata a mercato al primo prezzo del minuto dopo la fine della candela (se manca entro 5 minuti, niente operazione). Compra al prezzo d'acquisto (`vendita × (1 + differenza)`), vende al prezzo di vendita, più lo scarto.
* **Stop**: oltre l'estremo (massimo per chi vende, minimo per chi compra) delle ultime due candele, più 0,25 volte l'ampiezza vera media di 20 candele.
* **Obiettivo**: la media delle 20 chiusure com'era alla fine della candela del segnale (ordine a limite fisso). Se dopo l'entrata la distanza dall'obiettivo è meno di 3 volte la spesa di un giro (differenza più due scarti), niente operazione.
* **Fine**: ciò che resta si chiude alle **16:00 di New York** dello stesso giorno. Niente notte, quindi niente interessi.
* Stop e obiettivo si guardano minuto per minuto sul prezzo del lato che chiude: **vendita per chi è comprato, acquisto per chi è venduto**. Stop: riempito al livello più lo scarto (o all'apertura del minuto se ha saltato). Obiettivo: come gli ordini a limite del README. Stesso minuto: vale lo stop.
* Se manca il prezzo alle 16:00 si esce al primo prezzo dopo.
* Entro 5 minuti da un dato forte o da una banca centrale differenza e scarto per 3, se il calcolo ha il calendario; altrimenti per 3 in ogni entrata, uscita a stop o a fine giornata entro 5 minuti dalle 8:30, 10:00 e 14:00 di New York (scelta prudente).

## 6. Quote e leva
Conto di 10.000 $. Ogni posizione vale **0,25 volte il conto** all'apertura. Somma delle posizioni al massimo **5 volte**; esposizione netta su una sola valuta al massimo **2 volte**. Segnali in più: si saltano, in ordine di ora e poi alfabetico (si contano). Ogni coppia da sola: una posizione da 1 volta il conto. Gruppi diversi: conti separati.

## 7. Versioni (tre, non di più)
* **A (fissata): candele di 1 ora.**
* B: candele di 2 ore.
* C: candele di 4 ore.

## 8. Il conto a mente (ipotesi dichiarate, non un risultato)
* Casi contati sui prezzi 2016-2024 (solo segnali, senza stop né filtro della distanza), su 48 coppie: circa **4.400 l'anno** con 1 ora, 1.700 con 2 ore, 590 con 4 ore. Nel gruppo delle 32 circa due terzi.
* Con 1 ora: circa 3.000 operazioni l'anno, quota 0,25. Se il guadagno lordo medio fosse 0,05% (un terzo di una candela di un'ora di euro-dollaro) e la spesa 0,03%, resterebbe 0,02% × 0,25 × 3.000 = **circa 15% l'anno**. Il pareggio sta a un lordo di 0,03% per operazione. Interessi: zero.
* Nessuna fonte dà quel guadagno lordo: è un'ipotesi. Probabilità che passi: **circa 3%**.
* Come può chiudere in guadagno ogni anno: migliaia di operazioni piccole su 32 coppie; se il vantaggio lordo è stabile e sopra la spesa, un anno intero negativo diventa raro.

## 9. Esame, secondo periodo, cosa la fa fallire
* Serie: guadagno netto del conto per ogni giorno di `calendario()`, 0 nei giorni fermi. **Esame** (`esame.py`): netto positivo dopo tutte le spese; **nessun anno del 2016-2024 in perdita**; t robusto almeno 3; probabilità che non sia fortuna almeno 0,80 contando le versioni di questa prova. Si giudica la versione A sul gruppo delle 32; B e C sono scritte accanto.
* Accanto, senza decidere: 15 gennaio 2015 (non è nei dati: dirlo), 7 ottobre 2016, 3 gennaio 2019, 5 agosto 2024; quota del guadagno da una sola valuta; differenza doppia; lordo medio per operazione; quota uscita a obiettivo, stop, fine giornata.
* **2025-2026** (solo dopo esame e revisore): stesso codice, versione A, 32 coppie; guadagno netto positivo, Sharpe almeno metà di quello del 2016-2024, discesa non oltre 1,5 volte.
* **Fallisce se**: un anno è in perdita, il lordo non copre la differenza, il guadagno sparisce con la differenza doppia solo in un'ora sottile, o viene da una sola valuta o dai buchi del 2023 (scrivere i giorni saltati).

## Chiuso prima del calcolo (sessione principale, 1° gennaio 2027)
* Dove le regole qui sopra non dicono altro valgono le «Scelte fisse» di `forex/README.md`. La differenza si paga una volta sola per giro.
* Accanto all'esame, `mesi_in_guadagno` (quanti mesi su 100 chiudono in guadagno).
* **Letture, decise adesso**: (1) le 32 coppie con le tre versioni **decidono**; (2) le altre 16 insieme, versione A, esame loro; (3) ognuna delle 48 da sola, versione A, `sharpe_versioni` = gli Sharpe di tutte le 48 nelle tre versioni. Il gruppo di tutte e 48 si riporta soltanto.
* `per_coppia.csv` per tutte e 48 e per ognuna delle tre durate di candela.
