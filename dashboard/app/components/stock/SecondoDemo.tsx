'use client';

import { useEffect, useState, type CSSProperties, type ReactNode } from 'react';
import { onValue, ref } from 'firebase/database';
import { firebaseReady, getRtdb } from '../../lib/firebase';
import { Pannello, Riquadro, giornoBreve, soldi } from '../comuni';
import { coloreDi } from './dati';
import datiVeri from './demo2.json';

/**
 * La pagina «Secondo demo» dell'area Azioni (18 dicembre 2026, «sì aggiungi la sezione del secondo demo»): le cinque parti da 10.000 $ del
 * secondo conto demo di Alpaca (prove 20, 50, 56, 88, 96), con valore, guadagno, posizione e prossima mossa, e sotto gli ultimi ordini. I dati
 * li scrive `stock/demo2_dashboard.py` in `demo2.json` dai file del giro (stock/demo2/). Quando il giro passa alla macchina
 * (stock/demo2/macchina/, 23 dicembre 2026) gli stessi dati arrivano da Firebase `/azioni/demo2`: la pagina tiene quelli con il GIRO più recente,
 * a pari giorno quelli della macchina (l'ora in cui un file è stato scritto non conta). La 13, che vive nel paper, resta sempre quella di
 * `demo2.json`. Un giro mancato si vede in cima; l'allarme della macchina nella riga di stato dell'area (Stato.tsx). Un numero che manca non si
 * mostra. Dal 24 dicembre 2026 ha lo stesso aspetto delle pagine crypto: pannelli, riquadri e schede sono i mattoni comuni.
 */
interface Prossima { regola: string; testo: string; data: string | null }
interface Passato { periodo: string; annuo: number; spy_annuo: number; discesa: number; spy_discesa: number; rende_piu: boolean; discesa_non_peggiore: boolean }
interface Parte {
  chiave: string; numero: number; nome: string; simbolo: string; partenza: number; valore: number | null; guadagno: number | null;
  guadagno_pct: number | null; quote: number; dentro: boolean; voluta_dentro: boolean | null; prezzo: number | null; prezzo_del: string | null;
  investito: number | null; prestito: number; uguale_a: number[]; ferma: boolean; passato: Passato[]; chiusa?: string | null; prossima: Prossima;
}
interface Tavolino {
  chiave: string; leva: number; numero: number; nome: string; partenza: number; valore: number; guadagno: number; guadagno_pct: number; spy_pct: number; dal: string; al: string;
  notti: number;
}
interface Ordine { data: string | null; ora_ny: string | null; simbolo: string | null; lato: string; quantita: number | null; prezzo: number | null; stato: string }
export interface DatiDemo2 {
  aggiornato: string; primo_giro: boolean; messaggio: string | null; ultimo_giro: string | null; prossimo_giro: string;
  conto: { valore: number | null; parti: number | null; partenza_parti: number; quante: number; contanti: number | null; debito_parti: number; interessi_al_giorno: number;
    spy: { pct: number; dal: string; al: string } | null; passato: Passato[]; leva: number };
  parti: Parte[]; ordini: Ordine[]; tavolino: Tavolino[]; fonte: string; dove?: string;
}

/* ------------------------------------------------------------------ formati (virgola italiana) */
const ok = (x: number | null | undefined): x is number => x != null && Number.isFinite(x);
const migliaia = (t: string) => t.replace(/\B(?=(\d{3})+(?!\d))/g, '.');
function cifre(x: number, n: number): string {
  const [i, d] = Math.abs(x).toFixed(n).split('.');
  return migliaia(i) + (d ? `,${d}` : '');
}
const dollari = (x: number, n = 0) => soldi(x, '$', n).replace('$-', '−$').replace('-', '−');
const dollariConSegno = (x: number, n = 2) => (Math.abs(x) < 0.005 ? soldi(0, '$', n) : `${x > 0 ? '+' : '−'}${soldi(Math.abs(x), '$', n)}`);
const conSegno = (x: number, n = 2) => `${x > 0 ? '+' : x < 0 ? '−' : ''}${cifre(x, n)}`;
const quote = (x: number) => cifre(x, 4).replace(/,?0+$/, '');
const GIORNI = ['domenica', 'lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato'];
function data(iso: string | null | undefined, conGiorno = false): string {
  const m = iso ? /^(\d{4})-(\d{2})-(\d{2})/.exec(iso) : null;
  if (!m) return '';
  const t = `${Number(m[3])}/${Number(m[2])}/${m[1]}`;
  return conGiorno ? `${GIORNI[new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])).getDay()]} ${t}` : t;
}
const segno = (x: number | null | undefined) => (!ok(x) || Math.abs(x) < 0.005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');

/* ------------------------------------------------------------------ l'obiettivo: più dello SPY, senza scendere di più (21 dicembre 2026) */
function Obiettivo({ righe }: { righe: Passato[] }) {
  if (!righe.length) return null;
  return (
    <table className="cr-tabella">
      <thead><tr><th scope="col">Sul passato</th><th scope="col">Rende l&apos;anno</th><th scope="col">Discesa peggiore</th></tr></thead>
      <tbody>
        {righe.map((r) => (
          <tr key={r.periodo}>
            <td>{r.periodo}</td>
            <td><b className={r.rende_piu ? 'cr-su' : 'cr-giu'}>{cifre(r.annuo, 1)}%</b><small>SPY {cifre(r.spy_annuo, 1)}%</small></td>
            <td><b className={r.discesa_non_peggiore ? 'cr-su' : 'cr-giu'}>−{cifre(r.discesa, 1)}%</b><small>SPY −{cifre(r.spy_discesa, 1)}%</small></td>
          </tr>
        ))}
      </tbody>
    </table>
  );
}

const Nome = ({ numero, children }: { numero: number; children: ReactNode }) => (
  <h3><span className="cr-numero-prova">{numero}</span>{children}</h3>
);

/* ------------------------------------------------------------------ una parte */
function SchedaParte({ p }: { p: Parte }) {
  const colore = coloreDi(p.numero);
  return (
    <article className="cr-scheda" data-tipo="demo" style={{ '--colore-scheda': colore } as CSSProperties}>
      <div className="cr-scheda-testa">
        <span className="cr-chiave" style={{ background: colore }} aria-hidden="true" />
        <Nome numero={p.numero}>{p.nome}</Nome>
        <span className={`cr-etichetta ${p.dentro ? 'si' : ''}`}>{p.dentro ? `dentro · ${p.simbolo}` : p.chiusa ? 'chiusa' : 'fuori'}</span>
      </div>
      {p.prossima.regola ? <p className="cr-descr">{p.prossima.regola[0].toUpperCase() + p.prossima.regola.slice(1)}</p> : null}

      <div className="cr-valore">
        <span className="cr-valore-num">{dollari(ok(p.valore) ? p.valore : p.partenza, 2)}</span>
        {ok(p.guadagno_pct) ? (
          <span className="cr-valore-delta"><span className={segno(p.guadagno_pct)}>{conSegno(p.guadagno_pct)}%</span> <small>dall&apos;inizio</small></span>
        ) : null}
      </div>

      <dl className="cr-numeri">
        <div><dt>Guadagno</dt><dd className={segno(p.guadagno)}>{ok(p.guadagno) ? dollariConSegno(p.guadagno) : '—'}</dd></div>
        <div><dt>Posizione</dt><dd>{p.dentro ? `${cifre(p.quote, 2)} ${p.simbolo}` : 'contanti'}</dd></div>
        <div><dt>In prestito</dt><dd>{p.dentro && p.prestito > 0 ? dollari(p.prestito) : '—'}</dd></div>
      </dl>

      <div className="cr-mossa"><span>Prossima mossa</span>{p.prossima.testo}</div>
      {p.chiusa ? null : <Obiettivo righe={p.passato} />}

      <div className="cr-righe">
        <span>
          Partita con <b>{dollari(p.partenza)}</b>
          {p.dentro && ok(p.investito) ? <> · investiti {dollari(p.investito)}</> : null}
          {p.dentro && ok(p.prezzo) ? <> · prezzo {dollari(p.prezzo, 2)}{p.prezzo_del ? ` del ${giornoBreve(p.prezzo_del.slice(0, 10))}` : ''}</> : null}
        </span>
        {p.uguale_a.length ? (
          <span>Stessi numeri {p.uguale_a.length > 1 ? 'delle' : 'della'} {p.uguale_a.join(' e ')}: finora hanno comprato lo stesso, negli stessi giorni.</span>
        ) : null}
        {p.ferma ? <span className="cr-vecchio">All&apos;ultimo giro era ferma (un dato non era arrivato): ha tenuto le sue quote.</span> : null}
      </div>
    </article>
  );
}

/* ------------------------------------------------------------------ la 13, solo calcolata */
function SchedaTavolino({ t }: { t: Tavolino }) {
  return (
    <article className="cr-scheda" data-tipo="paper">
      <div className="cr-scheda-testa">
        <span className="cr-chiave" style={{ background: coloreDi(t.numero) }} aria-hidden="true" />
        <Nome numero={t.numero}>{t.nome}{t.leva > 1 ? `, a leva ${t.leva}` : ''}</Nome>
        <span className="cr-etichetta">solo calcolata</span>
      </div>
      <p className="cr-descr">
        {t.leva > 1
          ? `Le stesse azioni e gli stessi giorni della 13 senza leva, con importi, guadagni, perdite e costi per ${t.leva}: ogni $10.000 di conto, `
            + `${dollari(5000 * t.leva)} comprati e ${dollari(5000 * t.leva)} venduti allo scoperto. È il massimo che Alpaca permette di notte.`
          : 'Ogni sera compra 50 azioni ($5.000 in tutto) e ne vende allo scoperto 50 (altri $5.000), e chiude tutto all\'apertura dopo. Senza leva.'}
      </p>
      <div className="cr-valore">
        <span className="cr-valore-num">{dollari(t.valore, 2)}</span>
        <span className="cr-valore-delta"><span className={segno(t.guadagno_pct)}>{conSegno(t.guadagno_pct)}%</span> <small>dall&apos;inizio</small></span>
      </div>
      <dl className="cr-numeri">
        <div><dt>Guadagno</dt><dd className={segno(t.guadagno)}>{dollariConSegno(t.guadagno)}</dd></div>
        <div><dt>SPY, stessi giorni</dt><dd className={segno(t.spy_pct)}>{conSegno(t.spy_pct)}%</dd></div>
        <div><dt>Notti</dt><dd>{t.notti}</dd></div>
      </dl>
      <div className="cr-righe"><span>Partita con <b>{dollari(t.partenza)}</b> · dal {giornoBreve(t.dal)} al {giornoBreve(t.al)}</span></div>
    </article>
  );
}

/* ------------------------------------------------------------------ i dati della macchina */
/** Firebase non salva gli elenchi vuoti né i valori nulli: qui tornano com'erano. */
function dallaMacchina(v: Partial<DatiDemo2> | null, salvati: DatiDemo2): DatiDemo2 | null {
  if (!v?.aggiornato || !v.conto || !v.parti?.length || (v.ultimo_giro ?? '') < (salvati.ultimo_giro ?? '')) return null;
  return {
    ...salvati, ...v, primo_giro: v.primo_giro ?? false, messaggio: v.messaggio ?? null, ultimo_giro: v.ultimo_giro ?? null,
    conto: { ...v.conto, quante: v.conto.quante ?? v.parti.length, spy: v.conto.spy ?? null, passato: v.conto.passato ?? [] },   // «quante» manca nel codice prima del 23/12
    parti: v.parti.map((p) => ({ ...p, uguale_a: p.uguale_a ?? [], passato: p.passato ?? [] })),
    ordini: v.ordini ?? [], tavolino: salvati.tavolino,
  };
}

function usaDati(salvati: DatiDemo2): DatiDemo2 {
  const [vivi, setVivi] = useState<DatiDemo2 | null>(null);
  useEffect(() => {
    if (!firebaseReady) return undefined;
    return onValue(ref(getRtdb(), 'azioni/demo2'), (x) => setVivi(dallaMacchina(x.val() as Partial<DatiDemo2> | null, salvati)), () => setVivi(null));
  }, [salvati]);
  return vivi ?? salvati;
}

/** Il giro atteso è passato? Dopo le 16:15 di New York del giorno del «prossimo giro» la pagina doveva già avere quello nuovo. */
function giroSaltato(prossimo: string, ora: Date): boolean {
  const ny = new Intl.DateTimeFormat('sv-SE', {
    timeZone: 'America/New_York', year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit',
  }).format(ora);
  return ny > `${prossimo} 16:15`;
}

/* ------------------------------------------------------------------ la pagina */
export default function SecondoDemo({ dati: salvati = datiVeri as unknown as DatiDemo2 }: { dati?: DatiDemo2 }) {
  const dati = usaDati(salvati);
  const [ora, setOra] = useState<Date | null>(null);                  // dopo il primo disegno: sul server l'ora sarebbe un'altra
  useEffect(() => { setOra(new Date()); const t = setInterval(() => setOra(new Date()), 60_000); return () => clearInterval(t); }, []);
  const saltato = ora !== null && dati.dove === 'macchina' && giroSaltato(dati.prossimo_giro, ora);   // la macchina scrive a ogni giro, la sessione no
  const c = dati.conto;
  const quante = c.quante ?? dati.parti.length;
  const parole = ({ 3: 'tre', 4: 'quattro', 5: 'cinque' } as Record<number, string>)[quante] ?? String(quante);
  const guadagnoParti = ok(c.parti) ? c.parti - c.partenza_parti : null;
  const testa = `${parole[0].toUpperCase() + parole.slice(1)} strategie, $10.000 ciascuna a leva 2 dal 22/12/2026 (fino a $20.000 investiti, prestito finto al 6,75% l'anno), con i soldi finti di Alpaca. Un giro al giorno alle 15:40 di New York.`;
  return (
    <>
      <Pannello titolo="Secondo conto demo" colore={coloreDi(20)} info={testa} etichetta={<span className="cr-etichetta demo" style={{ borderColor: coloreDi(20) }}>ordini veri · soldi finti</span>}>
        {saltato ? (
          <div className="cr-allarme" role="status" style={{ marginBottom: 10 }}>
            <span><b>Un giro manca.</b> Quello di {data(dati.prossimo_giro, true)} non risulta: i numeri sono quelli di {data(dati.ultimo_giro, true) || 'prima'}.</span>
          </div>
        ) : null}
        {dati.primo_giro && dati.messaggio ? <p className="cr-sotto">{dati.messaggio}</p> : null}
        <div className="cr-riquadri">
          <Riquadro nome={`Le ${parole} parti`} valore={dollari(ok(c.parti) ? c.parti : c.partenza_parti)} sotto={`partenza ${dollari(c.partenza_parti)}`} />
          {ok(guadagnoParti) ? <Riquadro nome="Dall'inizio" cls={segno(guadagnoParti)} valore={`${conSegno((guadagnoParti / c.partenza_parti) * 100)}%`} sotto={dollariConSegno(guadagnoParti)} /> : null}
          {c.spy ? <Riquadro nome="SPY, stessi giorni" cls={segno(c.spy.pct)} valore={`${conSegno(c.spy.pct)}%`} sotto={`dal ${giornoBreve(c.spy.dal)}`} /> : null}
          {ok(c.valore) ? <Riquadro nome="Conto intero" valore={dollari(c.valore)} /> : null}
          {ok(c.contanti) ? <Riquadro nome="Contanti nel conto" valore={dollari(c.contanti)} /> : null}
          {c.debito_parti > 0 ? <Riquadro nome="In prestito" valore={dollari(c.debito_parti)} sotto={`interessi ${dollari(c.interessi_al_giorno, 2)} al giorno`} /> : null}
          <Riquadro nome={dati.ultimo_giro ? 'Ultimo giro' : 'Primo giro'} valore={giornoBreve((dati.ultimo_giro ?? dati.prossimo_giro).slice(0, 10))} sotto={dati.ultimo_giro ? `prossimo ${giornoBreve(dati.prossimo_giro.slice(0, 10))}` : null} />
        </div>
      </Pannello>

      <div className="cr-gruppo-titolo">Le strategie <span>$10.000 ciascuna, a leva {c.leva}, con i soldi finti di Alpaca</span></div>
      <div className="cr-griglia-larga">{dati.parti.map((p) => <SchedaParte key={p.chiave} p={p} />)}</div>

      {c.passato.length ? (
        <Pannello titolo="Tutte insieme, contro lo SPY" destra={`sul passato, a leva ${c.leva}`}
          info="L'obiettivo: rendere più dello SPY senza scendere di più. In verde dove il passato lo rispetta. Una strategia chiusa, quando ha venduto tutto, esce dal totale: il suo risultato resta nella sua scheda.">
          <Obiettivo righe={c.passato} />
        </Pannello>
      ) : null}

      {dati.tavolino.length ? (
        <>
          <div className="cr-gruppo-titolo">Fuori dal conto demo <span>solo calcolate, senza ordini: le aste di apertura e chiusura il conto demo non le esegue bene; interessi sui contanti non contati</span></div>
          <div className="cr-griglia-larga">{dati.tavolino.map((t) => <SchedaTavolino key={t.chiave} t={t} />)}</div>
        </>
      ) : null}

      <Pannello titolo="Ultimi ordini" destra={<b>{dati.ordini.length}</b>}>
        {dati.ordini.length ? (
          <div className="cr-scorre">
            <table className="cr-tabella">
              <thead><tr><th>New York</th><th>Ordine</th><th>Prezzo</th><th>Stato</th></tr></thead>
              <tbody>
                {dati.ordini.map((o, i) => (
                  <tr key={`${o.data}-${o.simbolo}-${i}`}>
                    <td>{o.data ? giornoBreve(o.data.slice(0, 10)) : '—'}{o.ora_ny ? <small>{o.ora_ny}</small> : null}</td>
                    <td><b>{o.lato}</b> {ok(o.quantita) ? quote(o.quantita) : ''} {o.simbolo}</td>
                    <td>{ok(o.prezzo) ? dollari(o.prezzo, 2) : '—'}</td>
                    <td><span className={`cr-etichetta ${o.stato === 'eseguito' ? 'si' : ''}`}>{o.stato}</span></td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        ) : <p className="cr-nota">Ancora nessun ordine: il primo parte al primo giro.</p>}
      </Pannello>

      <p className="cr-nota">
        Fonte: {dati.fonte}; scritto il {data(dati.aggiornato)} da stock/demo2_dashboard.py{dati.dove === 'macchina' ? ', sulla macchina' : ''}.
      </p>
    </>
  );
}
