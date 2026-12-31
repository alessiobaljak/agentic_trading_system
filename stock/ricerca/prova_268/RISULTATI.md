# Prova 268: interrotta prima di ogni rendimento (31 dicembre 2026)

### Riepilogo
Nessun rendimento calcolato. Nessun verdetto: né lettura né esame. Lo scarico delle barre mancanti è fermo per un blocco del controllo delle aree (vedi `AMBIGUITA.md`, «Stato»).

### La prova come è scritta
`REGOLE.md` in questa cartella, scala di un giorno.

### Implementazione
Scritti: `depositi.py`, `elenchi.py`, `abbina.py`, `scarica_barre.py`, `coperture.py`, `controllo_mano.py`. Il conto (tre versioni, rimescolati, mesi finti, esame) non è scritto. Niente è salvato in git.

### Varianti provate
Zero eseguite; le tre scritte sono in `varianti.csv` come non eseguite.

### Dati
* Elenchi: 211 fondo-deposito. Sui 84 letti dalle pagine HTML, 82 tornano col totale dichiarato; in 2 (XME 31/3/2018, XRT 31/3/2017) la riga del totale non è stata letta, ma la somma è il 99,7% e il 99,6% del patrimonio.
* Controllo a mano di 5 elenchi contro il documento (`controllo_mano.txt`): righe campione, totale e patrimonio coincidono.
* Coppie fondo-cambio (`coppie.csv`), stato **provvisorio**: 216 coppie, 39 sotto il 90% (KRE 15, XHB 13, XRT 11), 42 saltate contando marzo 2016 (19,4%, soglia di arresto 25%). Quota minima 80,1%, mediana 97,2%.
* La quota è provvisoria perché lo scarico delle barre mancanti è incompleto (soprattutto banche piccole).

### Risultati
Nessuno.

### Variante migliore e sensibilità
Nessuna.

### Anomalie
Due elenchi senza riga del totale letta (sopra). Nessun errore trovato nei caricatori.

### Varianti non previste che proporrei
Nessuna.

### Domande aperte
1. Autorizzi la correzione di `scarica_barre.py` con lo strumento di modifica e il rilancio dello scarico?

### Letture delle regole
In `AMBIGUITA.md`.
