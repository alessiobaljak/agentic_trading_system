'use client';

import { useMemo } from 'react';
import giorniGrezzi from '../../data/azioni_giorni.json';
import mesiGrezzi from '../../data/azioni_mesi.json';
import type { Storico } from '../../lib/dettagli';
import { metricheDaSerie, serieConOggi, type DatiRamo, type DefStrategia, type Giorni, type Metriche } from '../../lib/strategie';
import { ferialePrima } from '../../lib/conti';
import { giornoBreve, giornoNelFuso, spostaGiorno } from '../comuni';
import { useAzioni, type Azioni } from './dati';
import { useSecondoDemo, type DatiDemo2 } from './datiDemo2';

/**
 * Le strategie delle azioni nella stessa forma di quelle crypto (lib/strategie.ts), così le pagine «Strategie» e «Dettagli» usano gli stessi
 * pezzi (il proprietario, 24 dicembre 2026: «stock deve essere speculare a crypto»). Da dove arrivano i numeri:
 *
 * * **il primo demo** (la regola sul VIX): dal vivo da Firebase `/azioni`, ogni 5 minuti; il valore è quello della sua cassa da 10.000 $, non
 *   del conto intero (sul conto c'è solo lei: i dollari che il conto guadagna o perde sono i suoi);
 * * **il secondo demo**: dalla macchina a ogni giro (`/azioni/demo2`), con i giri salvati nel repository per i primi giorni;
 * * **il paper**: `app/data/azioni_giorni.json`, scritto da `dashboard/strumenti/azioni_dati.py` a ogni cambio di stock/paper/paper_60_61.csv;
 * * **il passato** mese per mese: `app/data/azioni_mesi.json`, le stesse serie degli esami.
 */
export interface DefAzioni extends DefStrategia {
  borsa: true;
  /** il numero della prova (il «passato in numeri» e «da sapere» vengono da strategie.json) */
  numero: number | null;
  /** la chiave nei due file dei dati */
  linea: string;
  /** falso per le varianti della stessa prova: stanno nelle schede e in Dettagli, non nel grafico a 100 */
  nelGrafico: boolean;
}

const base = { base: 'capitale_iniziale' as const, primoGiornoDallaBase: true, unita: '$' as const, borsa: true as const };
const paper = (pagina: string, linea: string, numero: number, breve: string, nome: string, colore: number, descrizione: string,
  nelGrafico = true): DefAzioni => ({
  ...base, ramo: `azioni_${pagina}`, pagina, linea, numero, breve: `${numero} ${breve}`, nome: `${numero} · ${nome}`, tipo: 'paper',
  colore: `var(--serie-${colore})`, descrizione, nelGrafico,
});

/**
 * Le pagine tolte dal paper dal proprietario il 31 dicembre 2026 («Togli dal paper quelle che non battono SPY»): non stanno più in Strategie né in
 * Dettagli; definizione, giorni e passato restano, e si vedono in Archivio, «Tolte dal paper». Le stesse linee sono in stock/paper/ordine.py (FERMATE).
 */
const TOLTE = ['13', '13x2', '20', '35', '50', '56', '60', '60x2', '61', '61veloce', '88', '96', '116'];

/** L'ordine e i colori sono fissi: un colore segue la sua strategia. I due demo hanno i colori dei due demo crypto. */
export const TUTTE_LE_AZIONI: DefAzioni[] = [
  {
    ...base, ramo: 'azioni_demo1', pagina: 'demo1', linea: 'demo1', numero: 34, tipo: 'demo', colore: 'var(--serie-2)', nelGrafico: true,
    breve: 'VIX demo', nome: 'Regola sul VIX sul conto demo',
    descrizione: 'Tiene lo SPY quando la paura misurata dal VIX è più alta di quella dei movimenti veri degli ultimi giorni, altrimenti sta fuori. Ordini veri sul primo conto demo di Alpaca, con una cassa da 10.000 $: soldi finti, prezzi veri.',
  },
  {
    ...base, ramo: 'azioni_demo2', pagina: 'demo2', linea: 'demo2', numero: null, tipo: 'demo', colore: 'var(--serie-11)', nelGrafico: true,
    breve: 'Secondo demo', nome: 'Più strategie a leva 2 sul secondo conto demo',
    descrizione: 'Le strategie 20, 50 e 96 insieme (tolte la 56 il 23 dicembre 2026 e la 88 il 31), 10.000 $ ciascuna a leva 2 (fino a 20.000 $ investiti, prestito finto al 6,75% l\'anno). Ordini veri sul secondo conto demo di Alpaca, un giro al giorno alle 15:33 di New York: soldi finti, prezzi veri.',
  },
  {
    ...base, ramo: 'azioni_demo176', pagina: 'demo176', linea: '176-notte', numero: 176, tipo: 'demo', colore: 'var(--serie-14)', nelGrafico: false,
    breve: '176 demo', nome: '176 · La notte fra azioni sul conto demo',
    descrizione: 'La notte fra azioni con il modello, con ordini veri sul secondo conto demo di Alpaca: una parte da 10.000 $ finti, 25 azioni comprate e 25 vendute allo scoperto poco prima della chiusura, chiuse poco dopo l\'apertura. Il conto demo non esegue gli ordini d\'asta: qui si paga lo scarto fra chi compra e chi vende, che la strategia con le aste vere non paga.',
  },
  paper('13', '13-notte', 13, 'Notte', 'La notte fra azioni', 1, 'Ogni sera 50 azioni comprate e 50 vendute in pari all\'asta di chiusura, chiuse all\'apertura del giorno dopo.'),
  paper('13x2', '13-notte-L2', 13, 'Notte ×2', 'La notte fra azioni, a leva 2', 1, 'Come la 13, con guadagni, perdite e costi per 2.', false),
  paper('20', '20-vigilia', 20, 'Feste', 'Le feste di borsa', 3, 'Tiene lo SPY dai 5 giorni di borsa prima di una festa ai 5 dopo; contanti il resto del tempo.'),
  paper('35', '35-IBS-QQQ', 35, 'Rimbalzo', 'Il rimbalzo del Nasdaq', 8, 'Compra il QQQ dopo una chiusura vicina al minimo del giorno e lo vende alla chiusura di due giorni dopo.'),
  paper('50', '50-VIX9D', 50, 'Paura breve', 'La paura a breve (VIX a 9 giorni)', 4, 'Tiene lo SPY, ma esce quando il VIX a 9 giorni supera il VIX normale.'),
  paper('56', '56-incertezza', 56, 'Giornali', 'L\'incertezza dai giornali', 5, 'Ogni venerdì esce dallo SPY per una settimana se l\'incertezza nei giornali è salita molto in 4 settimane. Bocciata dal revisore: resta solo come calcolo.'),
  paper('60', '60-V1', 60, 'Calma', 'Più borsa quando è calma, fino a 1,5 volte', 6, 'Tiene più SPY quando la borsa è calma e meno quando è agitata: da un quarto a una volta e mezza il conto. Decide ogni settimana.'),
  paper('60x2', '60-V5', 60, 'Calma ×2', 'Più borsa quando è calma, fino a 2 volte', 6, 'Come l\'altra 60, ma può arrivare a due volte il conto.', false),
  paper('61', '61-V1', 61, 'Tendenza', 'Borsa più tendenza a un anno', 7, 'Sempre lo SPY, più una parte che segue la tendenza dell\'ultimo anno di titoli di Stato, oro, materie prime e dollaro. Decide ogni mese.'),
  paper('61veloce', '61-V2', 61, 'Tendenza veloce', 'Borsa più tendenza a sei mesi', 7, 'Come l\'altra 61, con la tendenza degli ultimi sei mesi.', false),
  paper('88', '88-IEF-fine-mese', 88, 'Fine mese', 'Titoli di Stato a fine mese', 9, 'Tiene i titoli di Stato a 7-10 anni (IEF) negli ultimi 3 giorni di borsa del mese; contanti il resto.'),
  paper('96', '96-volatilita', 96, 'Borsa agitata', 'Fuori quando la borsa è agitata', 10, 'Tiene lo SPY, ma passa ai contanti quando i suoi movimenti superano una soglia. Decide ogni fine mese.'),
  paper('116', '116-DIX-GEX', 116, 'Acquisti nascosti', 'Gli acquisti nascosti e le opzioni', 12, 'Tiene lo SPY fra il 50% e il 125%: meno quando i grandi operatori di opzioni amplificano le mosse, di più quando gli acquisti nascosti sono alti.'),
  paper('153', '153-SPY-IEF', 153, 'SPY + fine mese', 'SPY più titoli di Stato a fine mese', 13, 'Tiene sempre lo SPY intero; negli ultimi 3 giorni di borsa del mese aggiunge titoli di Stato a 7-10 anni comprati a debito.'),
  paper('176', '176-notte', 176, 'Notte, modello', 'La notte fra azioni con il modello', 14, 'Ogni sera un modello sceglie fra le 1.500 azioni più scambiate le 25 da comprare e le 25 da vendere allo scoperto all\'asta di chiusura; tutto chiuso all\'asta d\'apertura del giorno dopo.'),
  paper('224', '224-insieme', 224, 'Tutte insieme', 'Le strategie del paper in un conto solo', 15, 'Undici strategie della borsa sullo stesso conto: otto sempre, con un ottavo ciascuna, e tre di pochi giorni (feste, rimbalzo del Nasdaq, fine mese) aggiunte con un terzo solo nei loro giorni. Le posizioni si sommano, si compra e si vende solo la differenza. Primo rendimento il 4 gennaio 2027.'),
];
/** Le strategie accese: i due demo e il paper di oggi. */
export const STRATEGIE_AZIONI = TUTTE_LE_AZIONI.filter((s) => !TOLTE.includes(s.pagina));
export const TOLTE_DAL_PAPER = TUTTE_LE_AZIONI.filter((s) => TOLTE.includes(s.pagina));

export const defAzioni = (pagina: string | undefined) => STRATEGIE_AZIONI.find((s) => s.pagina === pagina);

/* ------------------------------------------------------------------ i due file dei dati */
export interface LineaPaper {
  partenza: string; giorni: Giorni; posizioni: Record<string, number>; spese: number; borsa: number | null;
  cambi: { giorno: string; prima: Record<string, number>; dopo: Record<string, number> }[];
}
const FILE = giorniGrezzi as unknown as { linee: Record<string, LineaPaper | undefined>; borsa: Giorni; demo2: Record<string, Giorni | undefined> };
export const BORSA = FILE.borsa;
/** I giorni di paper di una linea, anche se tolta. */
export const lineaPaper = (linea: string) => FILE.linee[linea];
export const PASSATO = Object.fromEntries(STRATEGIE_AZIONI.map((s) => [s.ramo,
  (mesiGrezzi.strategie as unknown as Record<string, Storico | undefined>)[s.linea]]));

/* ------------------------------------------------------------------ i dati di una strategia */
export interface DatiAzioni {
  dr: DatiRamo;
  metriche: Metriche;
  /** l'ultimo giorno con un numero */
  ultimo: string | null;
  /** «Oggi», «Il 22 dic» o «Dal 18 dic» se fra i due ultimi numeri manca qualche giorno */
  etichettaOggi: string;
  /** vero se l'ultimo giorno è ancora in corso (solo il primo demo, a borsa aperta) */
  inCorso: boolean;
  linea?: LineaPaper;
}
const VUOTO: DatiRamo = { stato: null, giorni: null, ultimoRibilancio: null, arrivato: false };
const mezzogiorno = (g: string) => Date.parse(`${g}T12:00:00Z`) / 1000;
const feriale = (g: string) => ![0, 6].includes(new Date(`${g}T12:00:00Z`).getUTCDay());
function componi(def: DefAzioni, giorni: Giorni, equity: number | null, capitale: number, adesso: number, opz: {
  arrivato: boolean; aggiornato?: number | null; inCorso?: boolean; linea?: LineaPaper;
}): DatiAzioni {
  const date = Object.keys(giorni).sort();
  const ultimo = date[date.length - 1] ?? null;
  const valore = equity ?? (ultimo ? giorni[ultimo] : null);
  const inCorso = !!opz.inCorso;
  const dr: DatiRamo = {
    ...VUOTO, arrivato: opz.arrivato, giorni: date.length ? giorni : null,
    stato: valore != null && ultimo ? { equity: valore, capitale_iniziale: capitale, aggiornato: mezzogiorno(ultimo), stato: 'acceso' } : null,
  };
  const m = metricheDaSerie({ serie: serieConOggi(dr), valore, base: capitale, aggiornato: opz.aggiornato ?? null, giornoDiOggi: ultimo,
    primoGiornoDallaBase: true, adesso });
  // un giorno chiuso conta fra i «giorni in guadagno»: solo quello in corso no
  const chiusi = ultimo && !inCorso ? metricheDaSerie({ serie: serieConOggi(dr), valore, base: capitale, aggiornato: null,
    giornoDiOggi: spostaGiorno(ultimo, 1), primoGiornoDallaBase: true, adesso }) : m;
  const prima = date[date.length - 2] ?? null;
  const etichettaOggi = inCorso ? 'Oggi' : !ultimo ? 'Ultimo giorno' : !prima || prima === ferialePrima(ultimo)
    ? `Il ${giornoBreve(ultimo)}` : `Dal ${giornoBreve(prima)}`;
  return { dr, metriche: { ...m, giorniSu: chiusi.giorniSu, giorniTot: chiusi.giorniTot }, ultimo, etichettaOggi, inCorso, linea: opz.linea };
}

/** Il primo demo: la cassa da 10.000 $ della regola, giorno per giorno dai dollari del conto. Senza la cassa si mostra il conto intero. */
function primoDemo(def: DefAzioni, a: Azioni | null, arrivato: boolean, adesso: number): DatiAzioni {
  const demo = a?.demo;
  if (!demo || demo.valore == null) return componi(def, {}, null, 10_000, adesso, { arrivato });
  const cassa = a?.strategie?.vix_premio?.cassa;
  const conto = demo.valore;
  const quando = demo.aggiornato ?? adesso;
  let oggi = giornoNelFuso(quando, 'America/New_York');
  if (!feriale(oggi)) oggi = ferialePrima(oggi);
  const pos = Object.values(demo.posizioni ?? {}).find((p) => p.simbolo === 'SPY');
  const prezzo = pos?.valore && pos.quantita ? pos.valore / pos.quantita : null;
  const daiDollari = cassa?.cassa != null && /^\d{4}-\d{2}-\d{2}/.test(cassa.nata ?? '');
  const valore = daiDollari ? cassa!.cassa! + (cassa!.quote ? cassa!.quote * ((prezzo ?? cassa!.prezzo_medio ?? 0) - (cassa!.prezzo_medio ?? 0)) : 0) : conto;
  const giorni: Giorni = {};
  for (const [g, v] of Object.entries(a?.demo_giorni ?? {})) {
    if (!feriale(g) || g > oggi || (daiDollari && g < cassa!.nata!.slice(0, 10))) continue;
    giorni[g] = daiDollari ? valore - (conto - Number(v)) : Number(v);
  }
  giorni[oggi] = valore;
  const primo = Object.keys(giorni).sort()[0];
  return componi(def, giorni, valore, daiDollari ? cassa!.iniziale ?? 10_000 : giorni[primo], adesso,
    { arrivato, aggiornato: quando, inCorso: !!demo.mercato_aperto });
}

/** La notte fra azioni sul secondo demo: il valore della sua parte dopo ogni notte. */
function notteDemo(def: DefAzioni, a: Azioni | null, arrivato: boolean, adesso: number): DatiAzioni {
  const n = a?.demo_notte;
  return componi(def, n?.giorni ?? {}, null, n?.capitale ?? 10_000, adesso, { arrivato });
}

/** Il secondo demo: la somma delle parti ancora aperte, a ogni giro. */
function secondoDemo(def: DefAzioni, d: DatiDemo2, adesso: number): DatiAzioni {
  const giorni: Giorni = {};
  const dentro = d.parti.filter((p) => !p.chiusa || p.dentro).map((p) => String(p.numero));
  const passati: Record<string, Record<string, number>> = {};
  for (const n of dentro) for (const [g, v] of Object.entries(FILE.demo2[n] ?? {})) (passati[g] ??= {})[n] = v;
  for (const [g, v] of Object.entries(d.giorni ?? {})) passati[g] = { ...passati[g], ...v };
  for (const [g, v] of Object.entries(passati)) {
    if (dentro.every((n) => v[n] != null) && (!d.ultimo_giro || g < d.ultimo_giro)) giorni[g] = dentro.reduce((t, n) => t + v[n], 0);
  }
  if (d.ultimo_giro && d.conto.parti != null) giorni[d.ultimo_giro] = d.conto.parti;
  return componi(def, giorni, d.conto.parti, d.conto.partenza_parti, adesso, { arrivato: true });
}

export interface TutteLeAzioni { azioni: Azioni | null; demo2: DatiDemo2; di: Record<string, DatiAzioni> }

export function useStrategieAzioni(adesso: number): TutteLeAzioni {
  const { dati, arrivato } = useAzioni();
  const demo2 = useSecondoDemo();
  const di = useMemo(() => Object.fromEntries(STRATEGIE_AZIONI.map((def) => {
    if (def.pagina === 'demo1') return [def.ramo, primoDemo(def, dati, arrivato, adesso)];
    if (def.pagina === 'demo176') return [def.ramo, notteDemo(def, dati, arrivato, adesso)];
    if (def.pagina === 'demo2') return [def.ramo, secondoDemo(def, demo2, adesso)];
    const l = FILE.linee[def.linea];
    return [def.ramo, componi(def, l?.giorni ?? {}, null, 10_000, adesso, { arrivato: true, linea: l })];
  })), [dati, arrivato, demo2, adesso]);
  return { azioni: dati, demo2, di };
}

/* ------------------------------------------------------------------ le posizioni in parole */
const quota = (x: number) => `${Math.abs(100 * x).toLocaleString('it-IT', { maximumFractionDigits: 0 })}%`;
/** «SPY al 125%», «in contanti», «5 fondi», «50 azioni comprate e 50 vendute». */
export function inParole(p: Record<string, number>): string {
  if (p.lunghi != null) return `${p.lunghi} azioni comprate e ${p.corti} vendute`;
  const aperte = Object.entries(p).filter(([, w]) => Math.abs(w) > 1e-6);
  if (!aperte.length) return 'in contanti';
  return aperte.map(([s, w]) => (w < 0 ? `${s} venduto ${quota(w)}` : `${s} al ${quota(w)}`)).join(', ');
}
