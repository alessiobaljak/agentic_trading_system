'use client';

import { useEffect, useState } from 'react';
import storico from '../data/agenti.json';

/**
 * Il lavoro degli agenti, ricostruito dai salvataggi nel repository (il proprietario, 30 dicembre 2026: «una sezione nella Dashboard che mostra
 * tutti gli agenti cosa stanno facendo e come lavorano tra di loro [...] interattiva dinamica non statica come se fosse live»).
 *
 * Ogni passo del lavoro finisce in un commit con un titolo parlante («prove 333, 334 e 335: regole scritte prima», «prova 333: punti chiusi prima
 * del calcolo», «prova 333: no (…)»): da lì si capisce chi ha consegnato cosa a chi. Lo storico è `app/data/agenti.json` (strumenti/agenti_dati.py);
 * i salvataggi più nuovi la pagina li legge da sola su GitHub ogni due minuti (repository pubblico, nessuna chiave).
 *
 * Cosa NON si vede: i passi interni di un agente fra un salvataggio e l'altro. «Al lavoro» vuol dire: le regole di una prova sono salvate e il suo
 * risultato non c'è ancora.
 */
export type AreaAgenti = 'crypto' | 'azioni' | 'forex';
export type IdAgente =
  | 'tu' | 'sessione' | 'scout' | 'ricercatore' | 'revisore' | 'regista' | 'ordini' | 'installatore' | 'macchina' | 'confronto' | 'miglioratore' | 'allocatore';

export interface DefAgente {
  id: IdAgente;
  nome: string;
  /** cosa fa, in una frase */
  ruolo: string;
  riceve: string;
  consegna: string;
  quando: string;
}

const MACCHINA: Record<AreaAgenti, DefAgente> = {
  crypto: { id: 'macchina', nome: 'Bot', ruolo: 'Compra e vende nel paper e sui conti demo di Binance, giorno e notte.', riceve: 'le strategie approvate',
    consegna: 'i valori dei conti che vedi in questa dashboard', quando: 'Sempre acceso.' },
  azioni: { id: 'macchina', nome: 'Servizio della borsa', ruolo: 'Compra e vende sui conti demo di Alpaca, a borsa aperta.', riceve: 'le strategie approvate',
    consegna: 'i valori dei conti che vedi in questa dashboard', quando: 'Sempre acceso.' },
  forex: { id: 'macchina', nome: 'Conto finto', ruolo: 'Terrà i conti delle strategie che passano l\'esame, con i prezzi veri. Oggi è vuoto: nessuna è ancora passata.', riceve: 'le strategie che passano l\'esame',
    consegna: 'i valori dei conti finti', quando: 'Quando passa la prima strategia.' },
};
const DEF = (area: AreaAgenti): DefAgente[] => [
  { id: 'sessione', nome: 'Sessione principale', ruolo: 'Coordina tutti: affida il lavoro, controlla quello che torna e lo salva.',
    riceve: 'le tue richieste e le consegne degli agenti', consegna: 'gli incarichi, i salvataggi e le risposte a te', quando: 'Sempre, a ogni giro e a ogni tuo messaggio.' },
  { id: 'tu', nome: 'Tu', ruolo: 'Decidi le cose importanti: conti demo, soldi veri, riavvii.', riceve: 'i risultati che contano e le proposte',
    consegna: 'le richieste e i sì', quando: 'Quando vuoi.' },
  { id: 'scout', nome: 'Scout', ruolo: 'Cerca idee nuove in studi, libri, forum e video, e scrive le regole della prova prima di ogni calcolo.',
    riceve: 'un incarico senza i risultati delle altre strategie', consegna: 'le regole di una prova',
    quando: area === 'azioni' ? 'A ogni giro, quando le prove in corso sono meno di tre.' : 'Due volte al giorno, e quando la coda è vuota.' },
  { id: 'ricercatore', nome: 'Ricercatore', ruolo: 'Controlla che le regole siano chiare, poi fa il calcolo sul passato. Ne lavorano fino a tre insieme.',
    riceve: 'le regole già salvate', consegna: 'i risultati, belli o brutti', quando: 'Appena c\'è una prova con le regole pronte.' },
  { id: 'revisore', nome: 'Revisore', ruolo: 'Rifà i conti di ogni risultato promettente e dice se è vero o falso.', riceve: 'le prove che sembrano buone',
    consegna: 'un verdetto: passa, non passa, non si sa', quando: 'Solo dopo un risultato promettente.' },
  { id: 'regista', nome: 'Regista', ruolo: 'Fa lavorare insieme, sullo stesso conto, le strategie che sono già nel paper.', riceve: 'le strategie del paper',
    consegna: 'la miscela migliore, se batte la migliore da sola', quando: 'Quando entra una strategia nuova, e ogni lunedì.' },
  { id: 'ordini', nome: 'Guardiano degli ordini', ruolo: 'Rilegge ogni modifica al codice che muove gli ordini.', riceve: 'le modifiche prima del riavvio',
    consegna: 'approvato, oppure cosa correggere', quando: 'Prima di ogni riavvio che tocca gli ordini.' },
  { id: 'installatore', nome: 'Installatore', ruolo: 'Porta sul server le versioni già approvate e controlla che funzionino. Esegue gli ordini della sessione: da solo non decide niente.',
    riceve: 'un ordine della sessione principale, dopo il sì del guardiano', consegna: 'installata, oppure perché no', quando: area === 'crypto' ? 'Quando c\'è una versione nuova per la stock. Il bot delle crypto si riavvia con il tuo ok.' : area === 'azioni' ? 'Quando c\'è una versione nuova per i conti demo.' : 'Per ora niente da installare: nel forex non c\'è ancora una strategia accesa.' },
  MACCHINA[area],
  { id: 'confronto', nome: 'Controllore dei conti', ruolo: 'Confronta quello che paper e demo hanno fatto davvero con quello che la ricerca prevede.',
    riceve: 'i conti della settimana', consegna: 'le differenze, e da dove vengono', quando: 'Ogni lunedì, e sempre prima dei soldi veri.' },
  { id: 'miglioratore', nome: 'Miglioratore', ruolo: 'Prova versioni migliori delle strategie che girano già. L\'originale non si tocca mai.',
    riceve: 'le strategie in corso', consegna: 'una variante da mettere accanto', quando: area === 'crypto' ? 'Ogni mattina, un passo alla volta.' : area === 'azioni' ? 'Quando la sessione delle azioni lo chiama.' : 'Quando ci sarà una strategia accesa.' },
  { id: 'allocatore', nome: 'Allocatore', ruolo: 'Dice quale strategia usare e con quanto capitale. Propone, non esegue.', riceve: 'i confronti della settimana',
    consegna: 'una proposta per te', quando: 'Ogni lunedì, dopo il controllore dei conti.' },
];
const PER_AREA: Record<AreaAgenti, DefAgente[]> = { crypto: DEF('crypto'), azioni: DEF('azioni'), forex: DEF('forex') };
export const agentiDi = (area: AreaAgenti) => PER_AREA[area];
export const defAgente = (area: AreaAgenti, id: IdAgente) => PER_AREA[area].find((a) => a.id === id)!;

/** Il giro attorno alla sessione, in senso orario da te: a destra la strada di un'idea fino al bot, a sinistra quella dei conti fino a te. */
export const GIRO: IdAgente[] = ['tu', 'scout', 'ricercatore', 'revisore', 'regista', 'ordini', 'installatore', 'macchina', 'confronto', 'miglioratore', 'allocatore'];

/* ------------------------------------------------------------------ dai titoli agli eventi */
export type Salvataggio = [istante: number, commit: string, titolo: string, indizi: string[]];
export type Fase = 'regole' | 'controllo' | 'calcolo' | 'revisione' | 'chiusi';
export type Esito = 'no' | 'quasi' | 'passa';
export interface Evento {
  chiave: string;
  t: number;
  commit: string;
  da: IdAgente;
  a: IdAgente;
  testo: string;
  prove: number[];
  fase?: Fase;
  esito?: Esito;
  /** vero per il passaggio che segue da solo (la sessione che affida la prova): si vede sulla mappa, non nell'elenco */
  implicito?: boolean;
}

export const areaDi = (titolo: string): AreaAgenti => (/^azioni\b/i.test(titolo) ? 'azioni' : /^forex\b/i.test(titolo) ? 'forex' : 'crypto');

/** I pezzi di un titolo, divisi dai «;» fuori dalle parentesi. */
export function pezzi(titolo: string): string[] {
  const out: string[] = [];
  let livello = 0;
  let ora = '';
  for (const c of titolo) {
    if (c === '(') livello += 1;
    if (c === ')') livello = Math.max(0, livello - 1);
    if (c === ';' && livello === 0) {
      out.push(ora.trim());
      ora = '';
    } else ora += c;
  }
  if (ora.trim()) out.push(ora.trim());
  return out;
}

/** I numeri delle prove nominate in un pezzo: «prove 333, 334 e 335: …», «regole della 322 (…)», «(237-242)». */
export function numeriDiProva(pezzo: string): number[] {
  const gamma = pezzo.match(/\((\d{2,3})-(\d{2,3})\)/);
  if (gamma && Number(gamma[2]) > Number(gamma[1]) && Number(gamma[2]) - Number(gamma[1]) < 15) {
    return Array.from({ length: Number(gamma[2]) - Number(gamma[1]) + 1 }, (_, i) => Number(gamma[1]) + i);
  }
  const testa = pezzo.split(/:|\(|\snon passa|\sno\b|\spassa|\sprima\b|\sfermata|\smancano/)[0];
  if (!/\bprov[ae]\b|\bregole\b|\brevision|\brivista|^\d{3}\b/i.test(testa)) return [];
  const numeri = Array.from(testa.matchAll(/(?<![\d.,%+-])\b(\d{2,3})\b(?![\d%.,]\d|%)/g), (m) => Number(m[1]));
  // le prime nove prove di un'area nuova hanno una cifra sola: vale solo subito dopo «prova» o «prove»
  const prime = numeri.length ? null : testa.match(/\bprov[ae]\s+(\d(?:(?:,\s*|\s+e\s+)\d)*)(?!\d)/i);
  return prime ? Array.from(prime[1].matchAll(/\d/g), (m) => Number(m[0])) : numeri;
}

const RE = {
  regole: /\bregole\b.*\b(prima|scritt|adottat)|^regole (dell|scritt)|regole dell[ae] (\w+ )?prov/i,
  controllo: /punti chiusi|verifica fatta|regole chiuse|chiarit[io] prima|fermata ai conteggi/i,
  revisione: /\brevision|\brevisore\b|\brivista\b|PASS tecnico/i,
  chiusi: /periodo chiuso|sul 2025-2026|2025-2026 aperto/i,
  dati: /scarico|elenco e impronte|dati scaricati/i,
  ordini: /revisore degli ordini|codice approvato|percorso degli ordini/i,
  installatore: /installazione delle azioni|ordine d'installazione/i,
  confronto: /\bgate2\b|riconciliazion|confronto settimanale/i,
  allocatore: /allocazione|proposta sul capitale/i,
  regista: /\bregista\b|in un conto solo/i,
  miglioratore: /\bmigliora(re|ment|t)|\bvariante nuova/i,
  macchina: /^ops: risposte|riavvi|segnale di vita del bot|stato e log del bot|nel paper dal|entra nel paper/i,
  tu: /richiesta del proprietario|decision[ei] del proprietario|regole comuni/i,
  no: /non passa|\bno\b|bocciat|non (è|sono) confermat|non misurabile|non regge|ferma (prima di ogni rendimento|per il dato)/i,
  quasi: /mancano \d|sotto l'esame ma|guadagna quando|per poco|per una condizione|per una probabilit/i,
};

const senzaArea = (t: string) => t.replace(/^(azioni|forex)[:,]\s*/i, '');
const maiuscola = (t: string) => t.charAt(0).toUpperCase() + t.slice(1);
const quali = (n: number[]) => (n.length === 1 ? `la prova ${n[0]}` : n.length === 2 ? `le prove ${n[0]} e ${n[1]}` : `${n.length} prove`);

export function eventiDi(s: Salvataggio): Evento[] {
  const [t, commit, titolo, indizi] = s;
  const out: Evento[] = [];
  const metti = (da: IdAgente, a: IdAgente, testo: string, altro: Partial<Evento> = {}) =>
    out.push({ chiave: `${commit}-${out.length}`, t, commit, da, a, testo: maiuscola(testo), prove: [], ...altro });
  const puliti = pezzi(senzaArea(titolo));
  let prima = '';
  for (const p of puliti) {
    // «329: punti chiusi» dopo «prove 325 e 327: regole»: il numero da solo eredita la parola «prova»
    const intero = /^\d{3}\b/.test(p) && /prov/.test(prima) ? `prova ${p}` : p;
    prima = `${prima} ${intero}`;
    // «prova 338 (miglioratore): regole scritte prima»: la prova la porta avanti lui
    const migliora = /\(miglioratore\)/i.test(intero);
    const pezzo = intero.replace(/\s*\(miglioratore\)/i, '');
    const prove = numeriDiProva(pezzo);
    const regista = RE.regista.test(pezzo) || indizi.includes('regista');
    const chi: IdAgente = migliora ? 'miglioratore' : regista ? 'regista' : 'ricercatore';
    const autore: IdAgente = chi === 'ricercatore' ? 'scout' : chi;
    if (prove.length && RE.controllo.test(pezzo)) {
      metti(chi, 'sessione', pezzo, { prove, fase: 'controllo' });
      metti('sessione', chi, `via al calcolo per ${quali(prove)}`, { prove, implicito: true });
    } else if (prove.length && RE.revisione.test(pezzo) && !RE.regole.test(pezzo)) {
      metti('revisore', 'sessione', pezzo, { prove, fase: 'revisione', esito: RE.no.test(pezzo) ? 'no' : /PASS|pass/.test(pezzo) ? 'passa' : undefined });
    } else if (prove.length && RE.regole.test(pezzo)) {
      metti(autore, 'sessione', pezzo, { prove, fase: 'regole' });
      metti('sessione', chi, `affida ${quali(prove)}`, { prove, implicito: true });
    } else if (prove.length && RE.dati.test(pezzo)) {
      metti('sessione', 'ricercatore', pezzo, { prove });
    } else if (prove.length && RE.chiusi.test(pezzo) && !/: no\b/.test(pezzo)) {
      metti('ricercatore', 'sessione', pezzo, { prove, fase: 'chiusi', esito: RE.no.test(pezzo) ? 'no' : /passa/i.test(pezzo) ? 'passa' : undefined });
    } else if (prove.length && (RE.no.test(pezzo) || RE.quasi.test(pezzo) || /passa|%/.test(pezzo))) {
      const esito: Esito = RE.no.test(pezzo) ? 'no' : /passa/.test(pezzo) && !RE.quasi.test(pezzo) ? 'passa' : 'quasi';
      metti(chi, 'sessione', pezzo, { prove, fase: 'calcolo', esito });
      if (esito !== 'no') metti('sessione', 'revisore', `chiede di controllare ${quali(prove)}`, { prove, implicito: true });
    } else if (RE.installatore.test(pezzo)) {
      if (/^richiesta alla macchina/i.test(pezzo)) metti('installatore', 'macchina', pezzo);
      else metti('sessione', 'installatore', pezzo);
    } else if (RE.ordini.test(pezzo)) metti('ordini', 'sessione', pezzo);
    else if (RE.confronto.test(pezzo)) metti('confronto', 'sessione', pezzo);
    else if (RE.allocatore.test(pezzo)) {
      metti('allocatore', 'sessione', pezzo);
      metti('sessione', 'tu', 'porta la proposta sul capitale', { implicito: true });
    } else if (RE.macchina.test(pezzo)) {
      if (/^ops: risposte/.test(pezzo)) metti('macchina', 'sessione', 'manda il battito e le risposte');
      else metti('sessione', 'macchina', pezzo, { prove });
    } else if (RE.tu.test(pezzo)) metti('tu', 'sessione', pezzo);
    else if (RE.miglioratore.test(pezzo)) metti('miglioratore', 'sessione', pezzo);
    else if (/\bidee?\b|\bscout\b/i.test(pezzo) && indizi.includes('scout')) metti('scout', 'sessione', pezzo);
    else metti('sessione', 'sessione', pezzo, { prove });
  }
  // la cartella toccata dice chi ha lavorato anche quando il titolo non lo nomina
  for (const i of indizi as IdAgente[]) {
    if (!out.some((e) => e.da === i || (i === 'scout' && e.fase))) metti(i, 'sessione', senzaArea(titolo));
  }
  return out;
}

/* ------------------------------------------------------------------ le prove, passo per passo */
export interface Percorso {
  numero: number;
  nome: string | null;
  passi: Partial<Record<Fase, number>>;
  esito: Esito | null;
  /** l'istante dell'ultimo passo */
  ultimo: number;
  /** chi la porta avanti: il ricercatore, o il regista e il miglioratore per le loro */
  di: 'ricercatore' | 'regista' | 'miglioratore';
}
/** Una prova con le regole salvate da più di così, senza risultato, non è «in corso»: è ferma o è stata chiusa senza dirlo nel titolo. */
const IN_CORSO_S = 10 * 3600;

const accorcia = (t: string) => (t.length > 58 ? `${t.slice(0, 56).replace(/\s+\S*$/, '')}…` : t);
/** Il nome di una prova fra parentesi nel titolo; con più prove, il suo posto nell'elenco («prove 333 e 334: … (Ether contro Bitcoin, marea del volume)»). */
function nomeDi(e: Evento, n: number): string | null {
  const dentro = e.testo.match(/\(([^()]{4,150})\)/)?.[1];
  if (!dentro || /^\d+-\d+$/.test(dentro)) {
    // «Regole delle sei prove dai video di … (237-242), prima del calcolo» → «sei prove dai video di …»
    const gruppo = e.fase === 'regole' ? e.testo.replace(/\(\d+-\d+\)/, '').replace(/,?\s*prima (del|di) .*/, '').replace(/^regole dell[ae]\s*/i, '').trim() : '';
    if (gruppo && !/^prov[ae][\d\s,e]*$|\bregole\b|:/.test(gruppo)) return gruppo;
    // senza parentesi, il risultato si racconta da solo: «Prova 332: le sorelle e la marea non sono confermate…»
    const racconto = e.fase === 'calcolo' && e.prove.length === 1 ? e.testo.split(': ')[1] : undefined;
    return racconto && racconto.length > 12 ? accorcia(racconto.split(/[,;]/)[0]) : null;
  }
  const voci = dentro.split(/,\s*|;\s*/);
  const nome = e.prove.length === 1 ? dentro.split(/[:;]/)[0] : voci.length === e.prove.length ? voci[e.prove.indexOf(n)] : null;
  if (!nome || /^\d|criteri|2021-2024|^il regista$|^le stesse/.test(nome)) return null;
  return accorcia(nome);
}

export function percorsi(eventi: Evento[], finoA: number): Percorso[] {
  const p = new Map<number, Percorso>();
  for (const e of eventi) {
    if (e.t > finoA || !e.fase) continue;
    for (const n of e.prove) {
      const x: Percorso = p.get(n) ?? { numero: n, nome: null, passi: {}, esito: null, ultimo: 0, di: 'ricercatore' };
      x.passi[e.fase] ??= e.t;
      if (e.esito) x.esito = e.esito;
      if (e.da === 'regista' || e.da === 'miglioratore') x.di = e.da;
      x.ultimo = Math.max(x.ultimo, e.t);
      x.nome ??= nomeDi(e, n);
      p.set(n, x);
    }
  }
  return Array.from(p.values()).sort((a, b) => b.ultimo - a.ultimo || b.numero - a.numero);
}

export const inCorso = (x: Percorso, adesso: number) =>
  !!x.passi.regole && !x.passi.calcolo && !x.passi.chiusi && !x.esito && adesso - x.passi.regole < IN_CORSO_S;
export const aspettaRevisore = (x: Percorso, adesso: number) =>
  (x.esito === 'quasi' || x.esito === 'passa') && !!x.passi.calcolo && !x.passi.revisione && !x.passi.chiusi && adesso - x.passi.calcolo < 3 * 3600;

export type StatoAgente = 'lavora' | 'consegnato' | 'pronto' | 'fermo';
export interface SituazioneAgente {
  stato: StatoAgente;
  /** cosa sta facendo o ha fatto per ultimo */
  frase: string;
  ultimo: Evento | null;
  /** quante consegne nelle 24 ore prima */
  oggi: number;
  settimana: number;
  /** la prossima volta che lavora di sicuro (i giri fissi), in secondi */
  prossimo: number | null;
}

/** Cosa fa ogni agente in un istante (adesso, o un momento della giornata che si rivede). */
export function situazione(area: AreaAgenti, eventi: Evento[], quando: number): Record<IdAgente, SituazioneAgente> {
  const prove = percorsi(eventi, quando);
  const corso = prove.filter((x) => inCorso(x, quando));
  const out = {} as Record<IdAgente, SituazioneAgente>;
  for (const a of agentiDi(area)) {
    const suoi = eventi.filter((e) => e.da === a.id && e.t <= quando && !e.implicito);
    const ultimo = suoi[suoi.length - 1] ?? null;
    const sue = corso.filter((x) => x.di === a.id);
    const da = ultimo ? quando - ultimo.t : Infinity;
    const giri = GIRI[area].filter((g) => g.chi === a.id).map((g) => prossimaVolta(g, quando));
    const prossimo = giri.length ? Math.min(...giri) : null;
    let stato: StatoAgente = ultimo && da < 15 * 60 ? 'consegnato' : ultimo || prossimo ? 'pronto' : 'fermo';
    let frase = ultimo ? ultimo.testo : 'Nessuna consegna negli ultimi giorni.';
    if (sue.length) {
      stato = 'lavora';
      const calcola = sue.filter((x) => x.passi.controllo).map((x) => x.numero);
      const legge = sue.filter((x) => !x.passi.controllo).map((x) => x.numero);
      frase = [calcola.length ? `calcola ${quali(calcola)}` : '', legge.length ? `controlla le regole e poi calcola ${quali(legge)}` : ''].filter(Boolean).join('; ');
      frase = maiuscola(frase);
    } else if (a.id === 'revisore') {
      const attese = prove.filter((x) => aspettaRevisore(x, quando)).map((x) => x.numero);
      if (attese.length) { stato = 'lavora'; frase = `Controlla ${quali(attese)}`; }
    } else if (a.id === 'sessione' && corso.length) {
      stato = 'lavora';
      frase = `Segue ${quali(corso.map((x) => x.numero))} in corso`;
    } else if (a.id === 'macchina' && area !== 'forex') stato = 'lavora';      // nel forex il conto finto è ancora vuoto
    out[a.id] = { stato, frase, ultimo, oggi: suoi.filter((e) => e.t > quando - 86400).length, settimana: suoi.filter((e) => e.t > quando - 7 * 86400).length, prossimo };
  }
  return out;
}

/* ------------------------------------------------------------------ i giri fissi */
export interface Giro { nome: string; chi: IdAgente; ore: [number, number][]; fuso: string; soloLunedi?: boolean }
export const GIRI: Record<AreaAgenti, Giro[]> = {
  crypto: [
    { nome: 'Raccolta e controlli', chi: 'sessione', ore: [[0, 17], [4, 17], [8, 17], [12, 17], [16, 17], [20, 17]], fuso: 'UTC' },
    { nome: 'Cerca idee nuove', chi: 'scout', ore: [[8, 17], [20, 17]], fuso: 'UTC' },
    { nome: 'Il bot decide G1', chi: 'macchina', ore: [[0, 0]], fuso: 'UTC' },
    { nome: 'Conti del mattino', chi: 'sessione', ore: [[6, 13]], fuso: 'UTC' },
    { nome: 'Il bot decide F5', chi: 'macchina', ore: [[0, 5]], fuso: 'UTC', soloLunedi: true },
    { nome: 'Migliora le strategie in corso', chi: 'miglioratore', ore: [[8, 17]], fuso: 'UTC' },
    { nome: 'Confronto della settimana', chi: 'confronto', ore: [[8, 17]], fuso: 'UTC', soloLunedi: true },
    { nome: 'Strategie insieme', chi: 'regista', ore: [[8, 17]], fuso: 'UTC', soloLunedi: true },
    { nome: 'Proposta sul capitale', chi: 'allocatore', ore: [[8, 17]], fuso: 'UTC', soloLunedi: true },
  ],
  azioni: [
    { nome: 'Idee e prove', chi: 'scout', ore: [[7, 43], [11, 43], [14, 43], [20, 43]], fuso: 'Europe/Zurich' },
    { nome: 'Apre la borsa di New York', chi: 'macchina', ore: [[9, 30]], fuso: 'America/New_York' },
    { nome: 'Chiude la borsa di New York', chi: 'macchina', ore: [[16, 0]], fuso: 'America/New_York' },
    { nome: 'Confronto della settimana', chi: 'confronto', ore: [[8, 13]], fuso: 'Europe/Zurich', soloLunedi: true },
    { nome: 'Strategie insieme', chi: 'regista', ore: [[8, 13]], fuso: 'Europe/Zurich', soloLunedi: true },
    { nome: 'Proposta sul capitale', chi: 'allocatore', ore: [[8, 13]], fuso: 'Europe/Zurich', soloLunedi: true },
  ],
  forex: [
    { nome: 'Idee e prove', chi: 'scout', ore: [[10, 38], [18, 38]], fuso: 'Europe/Zurich' },
    { nome: 'Riepilogo della settimana', chi: 'sessione', ore: [[9, 52]], fuso: 'Europe/Zurich', soloLunedi: true },
  ],
};

/** Quanto il fuso sta avanti sull'UTC in quell'istante, in secondi. */
function scartoFuso(t: number, fuso: string): number {
  if (fuso === 'UTC') return 0;
  const p = new Intl.DateTimeFormat('en-CA', { timeZone: fuso, hourCycle: 'h23', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit' })
    .formatToParts(t * 1000);
  const n = (k: string) => Number(p.find((x) => x.type === k)?.value);
  return Date.UTC(n('year'), n('month') - 1, n('day'), n('hour'), n('minute')) / 1000 - Math.floor(t / 60) * 60;
}

/** La prossima volta di un giro, in secondi. La borsa salta sabato e domenica (non le feste). */
export function prossimaVolta(g: Giro, adesso: number): number {
  const s = scartoFuso(adesso, g.fuso);
  const mezzanotte = Math.floor((adesso + s) / 86400) * 86400;
  for (let d = 0; d < 9; d += 1) {
    const giorno = new Date((mezzanotte + d * 86400) * 1000).getUTCDay();
    if (g.soloLunedi && giorno !== 1) continue;
    if (g.fuso === 'America/New_York' && (giorno === 0 || giorno === 6)) continue;
    for (const [h, m] of g.ore) {
      const t = mezzanotte + d * 86400 + h * 3600 + m * 60 - s;
      if (t > adesso) return t;
    }
  }
  return adesso;
}

/* ------------------------------------------------------------------ la lettura dal vivo */
const REPOSITORY = 'alessiobaljak/agentic_trading_system';
const LETTURA = `https://api.github.com/repos/${REPOSITORY}/commits?per_page=100`;
/** GitHub concede 60 letture l'ora a chi non ha una chiave: una ogni due minuti, e solo con la pagina davanti agli occhi. */
export const OGNI_S = 120;
export const linkCommit = (sha: string) => `https://github.com/${REPOSITORY}/commit/${sha}`;

export interface LetturaAgenti {
  salvataggi: Salvataggio[];
  /** l'ultima lettura riuscita su GitHub, in secondi (null: solo lo storico pubblicato con la dashboard) */
  letto: number | null;
  /** la prossima lettura, in secondi */
  prossima: number;
  problema: string | null;
}

const PUBBLICATI = (storico as unknown as { salvataggi: Salvataggio[] }).salvataggi;
let memoria: LetturaAgenti = { salvataggi: PUBBLICATI, letto: null, prossima: 0, problema: null };

interface RigaGitHub { sha: string; commit: { message: string; author: { name: string; date: string }; committer: { date: string } }; parents: unknown[] }

export function daGitHub(righe: RigaGitHub[]): Salvataggio[] {
  return righe.flatMap((r) => {
    const titolo = r.commit.message.split('\n')[0].slice(0, 170);
    const autore = r.commit.author?.name;
    if (r.parents.length > 1 || !(autore === 'Claude' || (autore === 'ops-agent' && /risposte e battito/.test(titolo)))) return [];
    return [[Math.floor(Date.parse(r.commit.committer.date) / 1000), r.sha.slice(0, 7), titolo, []] as Salvataggio];
  });
}

function unisci(vecchi: Salvataggio[], nuovi: Salvataggio[]): Salvataggio[] {
  const noti = new Set(vecchi.map((s) => s[1]));
  const veri = nuovi.filter((s) => !noti.has(s[1]));
  return veri.length ? [...vecchi, ...veri].sort((a, b) => a[0] - b[0]) : vecchi;
}

async function leggi(): Promise<LetturaAgenti> {
  const adesso = Date.now() / 1000;
  try {
    const r = await fetch(LETTURA, { headers: { accept: 'application/vnd.github+json' }, cache: 'no-store' });
    if (r.status === 403 || r.status === 429) {
      const fine = Number(r.headers.get('x-ratelimit-reset')) || adesso + 600;
      return { ...memoria, prossima: Math.max(fine + 5, adesso + OGNI_S), problema: 'GitHub chiede di aspettare: troppe letture da questa rete.' };
    }
    if (!r.ok) throw new Error(String(r.status));
    const nuovi = daGitHub((await r.json()) as RigaGitHub[]);
    return { salvataggi: unisci(memoria.salvataggi, nuovi), letto: adesso, prossima: adesso + OGNI_S, problema: null };
  } catch {
    return { ...memoria, prossima: adesso + OGNI_S, problema: 'GitHub non risponde: riprovo da solo.' };
  }
}

/** I salvataggi di sempre più quelli nuovi, riletti ogni due minuti mentre la pagina è visibile. Una lettura sola per tutte le pagine aperte. */
const ascolto = new Set<(m: LetturaAgenti) => void>();
let inLettura = false;
export function useSalvataggi(): LetturaAgenti {
  const [stato, setStato] = useState(memoria);
  useEffect(() => {
    ascolto.add(setStato);
    setStato(memoria);
    const giro = async () => {
      if (inLettura || document.hidden || Date.now() / 1000 < memoria.prossima) return;
      inLettura = true;
      memoria = await leggi();
      inLettura = false;
      ascolto.forEach((f) => f(memoria));
    };
    void giro();
    const timer = setInterval(giro, 2000);
    return () => {
      ascolto.delete(setStato);
      clearInterval(timer);
    };
  }, []);
  return stato;
}

export function eventiArea(area: AreaAgenti, salvataggi: Salvataggio[]): Evento[] {
  return salvataggi.filter((s) => areaDi(s[2]) === area).flatMap(eventiDi);
}
