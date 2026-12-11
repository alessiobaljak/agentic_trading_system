# Le leve di profitto delle azioni, in ordine

Prima versione: 11 dicembre 2026, sessione «trading stock» nuova (esempio: `docs/leve_di_profitto.md` delle crypto). Serve alla routine
della proposta di ogni giorno: si prende la prima leva non fatta che si può muovere, la si fa partire e la si scrive al proprietario in tre
righe. Si aggiorna con l'esito di ogni leva.

**Come si legge.** Guadagno atteso = guadagno in un anno se la leva riesce × probabilità che riesca, in dollari su **10'000** (il capitale
virtuale di una strategia sul demo). Sono soldi finti finché il proprietario non chiede i soldi veri. Ogni numero ha la sua fonte; dove è
una stima della sessione c'è scritto «stima».

**Detto onestamente, prima di tutto.** Nessuna strategia delle azioni ha ancora battuto lo SPY per bravura: le due che passano il primo
punto dell'esame (prove 14 e 61) battono lo SPY perché tengono il QQQ o le 10 azioni più grandi, non per la regola (`prove/RICONTO_SPY.md`,
paragrafo «Punto 2»: sul periodo chiuso la prova 14 sul QQQ fa 1,07 contro 1,09 del QQQ tenuto fermo). Il guadagno «in più» delle prime
due leve è soprattutto un guadagno da rischio in più, non da abilità.

## Stato delle leve
* **11 dicembre 2026**: leva 1 **chiusa: no**. Il revisore (`prove/REVISIONE_P014_QQQ.md`) trova i conti giusti ma un problema
  bloccante: le regole della prova 14, scritte prima, dicevano che il 2016-2024 è «solo da leggere» e che decide il periodo chiuso, che sul
  QQQ ha già fallito il 24 ottobre (1,07 contro 1,09 del QQQ tenuto fermo). Promuoverla oggi con un confronto nuovo vorrebbe dire cambiare
  l'esame dopo aver visto i dati (`VAULT.md`, punto 4): resta bocciata, si guarda solo in avanti. Prossima: la leva 2.

## La tabella, in ordine di guadagno atteso

| # | Leva | Se riesce, l'anno su 10'000 | Probabilità | Atteso l'anno | Fonte | Cosa serve | Tempo |
|---|---|---|---|---|---|---|---|
| 1 | **Prova 14 sul QQQ al demo** (sempre nel QQQ, leva al 148% nelle 24 ore prima della banca centrale): ha passato i due punti dell'esame dell'11 dicembre | circa +600 sopra lo SPY (2016-2024: +440% contro +240% dello SPY tenuto, 9 anni) | 0,5 (stima: revisione del programma, poi il proprietario) | **circa 300** | `prove/P014_risultati.md` righe 7-12; `prove/RICONTO_SPY.md` | revisore sul programma (partito), poi ok del proprietario per il demo | 1-2 giorni |
| 2 | **Prova 61, le 10 azioni con la media di 200 sedute, sui suoi dati chiusi** | circa +900 sopra lo SPY (2016-2024: +538% contro +230%) | 0,3 (stima: dati chiusi, poi il sospetto di come sono scelte le 10 azioni) | **circa 270** | `prove/P061_risultati.md` righe 131-145 | un programma `p061_chiuso` con lo stesso codice, il lavoro di GitHub della ricerca (i prezzi di Alpaca), poi il revisore | 1 giorno |
| 3 | **Il costo della prima candela sul demo**: con 10'000 e azioni intere la commissione minima pesa circa 0,24% al giorno | fino a qualche centinaio (stima: dipende da quante sedute opera) | 0,5 (stima) | **circa 100** (stima) | `avanti/REVISIONE_RIPARTENZA.md`, punto AZ11; `STATO.md` | misurare sul demo i costi veri di dicembre (`avanti/resoconto.py`), poi una proposta al proprietario | 1 giorno di misura |
| 4 | **Un'idea nuova della coda** (ognuna: opzioni con perdita limitata, conti delle aziende, ciclo della banca centrale, ecc.) | 500-1'000 (stima) | 0,03 | **15-30** | `REGISTRO.md` sezione 2 (I62-I75) | il flusso di sempre, fuori dalle ore di borsa | giorni |
| 5 | **Il blocco sotto 25'000 dollari del conto Alpaca** (oggi 29'700,76): evita che le tre strategie si fermino insieme | protegge, non guadagna | — | — | `avanti/valori.csv` (10 dicembre); `avanti/REVISIONE_RIPARTENZA.md`, punto AZ13 | scelta del proprietario: fermare nel codice o rimettere soldi finti | 1 ora |
