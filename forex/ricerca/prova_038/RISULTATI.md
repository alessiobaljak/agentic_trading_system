# Prova 038: risultati

1° gennaio 2027, 17:56 UTC.

## Aggiornamento delle 18:00 UTC: ripresa fermata dal blocco delle prove indipendenti
Il blocco sul petrolio è chiuso (le regole ora dicono Brent per tutto il 2016-2024). Alla ripresa il blocco `.claude/hooks/prove_indipendenti.py` ha fermato un comando unico che doveva aggiungere la chiusura in `AMBIGUITA.md`, scrivere `motore.py` e contare i giorni senza candele. Non è stato eseguito niente di quel comando e non l'ho rifatto in altro modo. Ancora nessun rendimento calcolato.
* Causa probabile (letto il codice del blocco): nel testo da aggiungere compariva il nome del file delle regole senza il percorso; il blocco lo scambia per un documento omonimo che esiste in `research/programma5/`. Falso allarme: nessun file di altre prove veniva aperto.
* Per ripartire: chi può decidere dica come procedere (per esempio far riscrivere il comando nominando i file solo con il percorso intero, oppure correggere il blocco).

## Riepilogo (del primo passaggio, 17:56 UTC)
**Prova non eseguita: controllo dei dati fallito.** La fonte delle regole non dà il petrolio (WTIUSD) dopo il 1° dicembre 2023. Nessun rendimento calcolato; l'esame non si può dire né passato né non passato.

## La prova come è scritta
`REGOLE.md` (salvata, commit e22e8561 al momento del lavoro): dopo una scossa di petrolio od oro si segue la valuta legata rimasta ferma; 17 coppie, 2016-2024, tre versioni.

## Implementazione
`scarica_materie.py` (scarico e controllo della pausa). Motore, controllo a mano e calcolo non scritti. Nessun commit.

## Versioni provate
Zero. In `varianti.csv` le tre versioni sono segnate «non eseguita».

## Controlli dei dati
| Dato | Esito |
|---|---|
| Oro (XAUUSD) 2016-2024 | presente tutti gli anni, 257-259 giorni l'anno |
| Petrolio (WTIUSD) 2016-2022 | presente, 252-259 giorni l'anno |
| Petrolio 2023 | 238 giorni: finisce il 1° dicembre |
| Petrolio 2024 | non scaricabile (codice di scarico vuoto nella pagina) |
| Pausa fra le 17 e le 18 di New York | 51 controlli su 51 file presenti (per stagione), nessuno fallito |
| Prezzi sotto 1 dollaro | nessun minuto, anche nel 2020 |

Dettaglio della pausa in `forex/ricerca/dati/p038/controllo_pausa.csv`.

## Risultati per versione e per anno, sensibilità alle versioni vicine, controllo a mano
Non calcolati. Nessuna coppia provata.

## Anomalie e possibili errori
* Le regole scrivono che le pagine del 2016 e del 2024 ci sono. La pagina del 2024 esiste, ma per il petrolio non consegna il file. Il conto dei casi prima delle regole aveva usato 2017, 2019 e 2022.

## Versioni non previste che proporrei (non eseguite)
Vanno decise e scritte dalla sessione principale prima di ogni calcolo.
1. **Consigliata**: petrolio Brent (`BCOUSD`, stessa fonte) come guida per tutto il 2016-2024. La pagina del 2024 offre il file (non scaricato: completezza non verificata). La pausa del Brent può essere diversa da quella scritta nelle regole: va controllata e scritta prima.
2. Un'altra fonte gratuita a un minuto per WTI da dicembre 2023 a dicembre 2024: non cercata, esistenza non verificata.
3. Sconsigliate: fermare il petrolio a novembre 2023, o provare solo l'oro. Cambiano la domanda e l'esame.

## Domande aperte
Quale guida per il petrolio: Brent per tutti gli anni, un'altra fonte di WTI, oppure la prova si chiude come non eseguibile?

## Fatti per la scheda
1. HistData a un minuto: il petrolio WTIUSD finisce il 1° dicembre 2023; il 2024 non è scaricabile (1° gennaio 2027).
2. HistData a un minuto, XAUUSD e WTIUSD (dove presenti) 2016-2024: la pausa giornaliera cade fra le 17 e le 18 di New York con la stessa correzione dell'ora delle valute (1° gennaio 2027).

## Letture delle regole
In `AMBIGUITA.md`.
