# Risultati della prova 193 (BM: il basis momentum fra i perpetui)

### Riepilogo
**Fermata al cancello 0, nessun rendimento calcolato.** A: mancano i dati del premio (0 file). B: la quota di monete in comune con la lista di F5 è 63% (qualunque lato; soglia 60%), quindi per la regola scritta è «F5 (o il suo contrario) con un altro nome». Promettente: **no** (non esaminata). Il punto di lettura che potrebbe cambiare il verdetto è in `risultati_centonovantatreesima/VERIFICA.md`, n. 1.

### La prova come è scritta e scala di tempo
Regole `CENTONOVANTATREESIMA.md` (0b19e49): A cambio del premio a 7 giorni, B cambio del funding, contro la media dei 4 lunedì prima; long il quinto più alto, entrata 20%, uscita sotto 40%; pesi di F5. «Se la quota in comune con F5 è sopra 60%, o il valore assoluto della correlazione per rango sopra 0,6, la prova è F5 (o il suo contrario) con un altro nome: si ferma e si scrive.» Scala: settimanale, sviluppo fino al 31 dicembre 2024. Adattamento detto dalle regole: i perpetui non hanno un future lontano, il «basis momentum» è un'analogia.

### Implementazione
`research/programma7/centonovantatreesima.py` (modi `cancello`, `fermata`, `prova`; la `prova` è pronta ma non eseguita). Commit di base 0b19e49, file non committati. Usa solo `vault.pannello_sviluppo` e funzioni di 189 (pesi, quota in comune).

### Varianti provate
2 registrate, 0 con rendimenti: A `FERMATA_DATO_MANCANTE`, B `FERMATA_CANCELLO_0`. Registro: `research/trials/centonovantatreesima.csv`.

### Risultati
* **A**: nessun file del premio in `research/data/p6g/*/premio_mesi`. Dato mancante: i file mensili dell'indice del premio orario (premiumIndexKlines a 1 ora) dell'archivio pubblico di Binance, `research.programma6.scarico_premio`. Elenco (solo metadati, nulla scaricato): 259 monete dell'universo, **13.336 file mensili, circa 192,5 MB** (0,19 GB), di cui 8.516 fino a dicembre 2024; 5 nomi di rilanci (`*_prima_del_*`) non hanno file con quel nome. Si può scaricare (lo fa `scarico_premio`, con checksum).
* **B** (cancello 0, 208 lunedì, 4 gennaio 2021 - 23 dicembre 2024): monete con segnale mediana 100 (2021: 77), mai meno di 27; correlazione per rango fra Δ e −S7: media −0,41, mediana −0,40, solo 51 lunedì su 208 sopra 0,6 in valore assoluto (sotto la soglia di 0,6 in media). Quota in comune con la lista di F5: **qualunque lato 63% (mediana 62%, 131 lunedì su 208 sopra 60%)**, stesso lato 18%; con G1: qualunque lato 65%, stesso lato 17%. Liste di circa 49 (B) e 52 (F5) monete. Le monete in comune stanno di solito sul lato opposto: B è in buona parte il contrario di F5.
* Copertura del premio per moneta e anno: non misurabile (nessun file).
* Esame, Sharpe, discesa, ogni anno, correlazione con F5: non calcolati.

### Variante migliore e sensibilità
Non applicabile.

### Anomalie e possibili errori
Nessun errore di motore o dati. Il dato del premio non c'è (ricostruzione di `research/data`). Con liste di metà universo il «qualunque lato» casuale vale già circa 50%.

### Varianti non previste che proporrei (non eseguite)
Nessuna. Solo, se la sessione principale legge la regola come «stesso lato» o corregge la soglia, eseguire la B già pronta.

### Domande aperte
1. Il 60% della quota in comune si giudica sul «qualunque lato» (63%, fermata) o sul «stesso lato» (18%, via libera)? Cambia il verdetto.
2. Scaricare i file del premio (8.516 file fino a dicembre 2024, circa 0,12-0,19 GB) per la A? Serve anche per giudicare la quota in comune di A.
Letture scelte: vedi `VERIFICA.md`.

---
## Variante A (cambio del premio a 7 giorni), 12 dicembre 2026, dopo lo scarico

### Riepilogo (A)
**Fermata al cancello 0, nessun rendimento calcolato** (stessa lettura della B: «qualunque lato»). Quota in comune con la lista di F5: **60,7%** (mediana 61,5%; 117 lunedì su 208 sopra 60%; stesso lato 17%); con G1: 62,6% (stesso lato 17%). Correlazione per rango fra Δ e −S7: media −0,38 (solo 22 lunedì su 208 sopra 0,6 in valore assoluto, sotto la soglia). Promettente: **no** (non esaminata). Il valore è appena sopra la soglia: stessa domanda aperta della B (qualunque lato o stesso lato).

### Scarico
`research.programma6.scarico_premio` (funzioni di `scarico_giorni`, con checksum) per le monete dell'universo del periodo di sviluppo (259), solo i mesi fino a dicembre 2024: **8.516 file**, nessun errore di checksum; 5 monete (nomi di rilanci `*_prima_del_*`) senza file. Impronte scritte in `research/programma6/scarico_premio.json` (le 259 voci riscritte con i soli mesi fino a dicembre 2024; sono diverse dalle impronte committate, che avevano tutta la storia). Non fatto con il comando intero perché scaricherebbe anche i mesi dopo il 31 dicembre 2024.

### Cancello 0 (A)
208 lunedì (4 gennaio 2021 - 23 dicembre 2024). Monete con segnale mediana 98,5 (2021: 75; 2022: 98; 2023: 99; 2024: 100), mai meno di 27; nessun lunedì con meno di 20 monete. 5 monete dell'universo senza alcun segnale (nessun file). Liste di circa 49 (A) e 52 (F5) monete. Dettagli: `risultati_centonovantatreesima/cancello0_A.json`.

### Implementazione (A)
`centonovantatreesima.py`: aggiunti `delta_premio` (premio_7 del lunedì meno la media dei 4 lunedì prima; NaN se manca una delle 5 medie; premio orario del pannello di sviluppo, le ore dopo il 31 dicembre 2024 sono fuori per costruzione e c'è un controllo di forma), `cancelloA`, `fermataA`, e il modo `provaA` (pronto, non eseguito). Non committato. `settimane_A.csv.gz`: **non prodotto** (cancello non passato).

### Varianti (A)
Registrata `FERMATA_CANCELLO_0` in `research/trials/centonovantatreesima.csv` (la riga precedente «dato mancante» resta).

### Letture scelte (A)
1. Soglia: giudicata sul «qualunque lato» (60,7% > 60%), come la B; sul «stesso lato» (17%) il cancello passerebbe. Anche la media dei lunedì è appena sopra.
2. La quota sulla media dei lunedì; sulla mediana 61,5%.
3. Delta A con NaN se una delle 5 medie ha meno di 120 ore; nessun filtro di storia in più.
4. Impronte riscritte solo per le 259 monete e fino a dicembre 2024.
