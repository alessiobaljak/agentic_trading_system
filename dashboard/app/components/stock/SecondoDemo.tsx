'use client';

import { useEffect, useState } from 'react';
import { onValue, ref } from 'firebase/database';
import { firebaseReady, getRtdb } from '../../lib/firebase';
import s from './SecondoDemo.module.css';
import datiVeri from './demo2.json';

/**
 * La pagina «Secondo demo» dell'area Azioni (18 dicembre 2026, «sì aggiungi la sezione del secondo demo»): le cinque parti da 10.000 $ del
 * secondo conto demo di Alpaca (prove 20, 50, 56, 88, 96), con valore, guadagno, posizione e prossima mossa, e sotto gli ultimi ordini. I dati
 * li scrive `stock/demo2_dashboard.py` in `demo2.json` dai file del giro (stock/demo2/). Quando il giro passa alla macchina
 * (stock/demo2/macchina/, 23 dicembre 2026) gli stessi dati arrivano da Firebase `/azioni/demo2`: la pagina tiene quelli con il GIRO più recente,
 * a pari giorno quelli della macchina (l'ora in cui un file è stato scritto non conta). La 13, che vive nel paper, resta sempre quella di
 * `demo2.json`. Un giro mancato e l'allarme della macchina si vedono in cima. Un numero che manca non si mostra.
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
const dollari = (x: number, n = 0) => `${x < 0 ? '−' : ''}${cifre(x, n)} $`;
const conSegno = (x: number, n = 2) => `${x > 0 ? '+' : x < 0 ? '−' : ''}${cifre(x, n)}`;
const quote = (x: number) => cifre(x, 4).replace(/,?0+$/, '');
const GIORNI = ['domenica', 'lunedì', 'martedì', 'mercoledì', 'giovedì', 'venerdì', 'sabato'];
function data(iso: string | null | undefined, conGiorno = false): string {
  const m = iso ? /^(\d{4})-(\d{2})-(\d{2})/.exec(iso) : null;
  if (!m) return '';
  const t = `${Number(m[3])}/${Number(m[2])}/${m[1]}`;
  return conGiorno ? `${GIORNI[new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3])).getDay()]} ${t}` : t;
}
const rosso = (x: number | null | undefined) => (ok(x) && x < -0.004 ? s.neg : undefined);

/* ------------------------------------------------------------------ l'obiettivo: più dello SPY, senza scendere di più (21 dicembre 2026) */
function Obiettivo({ righe, leva }: { righe: Passato[]; leva: number }) {
  if (!righe.length) return null;
  return (
    <div>
      <div className={s.etichetta}>Sul passato, a leva {leva}, contro lo SPY</div>
      <table className={s.passato}>
        <thead><tr><th scope="col">Anni</th><th scope="col">Rende l&apos;anno</th><th scope="col">Discesa peggiore</th></tr></thead>
        <tbody>
          {righe.map((r) => (
            <tr key={r.periodo}>
              <th scope="row">{r.periodo.replace('-', ' - ')}</th>
              <td><b className={r.rende_piu ? s.si : s.no}>{cifre(r.annuo, 1)}%</b> <small>SPY {cifre(r.spy_annuo, 1)}%</small></td>
              <td><b className={r.discesa_non_peggiore ? s.si : s.no}>−{cifre(r.discesa, 1)}%</b> <small>SPY −{cifre(r.spy_discesa, 1)}%</small></td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

/* ------------------------------------------------------------------ una parte */
function SchedaParte({ p, leva }: { p: Parte; leva: number }) {
  return (
    <article className={s.parte}>
      <div className={s.testa}>
        <span className={s.numero}>{p.numero}</span>
        <h3>{p.nome}</h3>
        <span className={`${s.chip} ${p.dentro ? s.chipDentro : ''}`}>{p.dentro ? `dentro · ${p.simbolo}` : p.chiusa ? 'chiusa' : 'fuori'}</span>
      </div>

      <div className={s.cifre}>
        <div>
          <div className={s.etichetta}>{ok(p.valore) ? 'Valore all\'ultimo giro' : 'Partenza'}</div>
          <div className={s.grande}>{dollari(ok(p.valore) ? p.valore : p.partenza)}</div>
          {ok(p.valore) ? <div className={s.piccolo}>partenza {dollari(p.partenza)}</div> : null}
        </div>
        {ok(p.guadagno) ? (
          <div>
            <div className={s.etichetta}>Guadagno</div>
            <div className={`${s.medio} ${rosso(p.guadagno) ?? ''}`}>{conSegno(p.guadagno)} $</div>
            {ok(p.guadagno_pct) ? <div className={`${s.piccolo} ${rosso(p.guadagno_pct) ?? ''}`}>{conSegno(p.guadagno_pct)}%</div> : null}
          </div>
        ) : null}
        <div>
          <div className={s.etichetta}>Posizione</div>
          <div className={s.medio}>{p.dentro ? `${quote(p.quote)} ${p.simbolo}` : 'in contanti'}</div>
          {p.dentro && ok(p.investito) ? <div className={s.piccolo}>valgono {dollari(p.investito)}</div> : null}
          {p.dentro && p.prestito > 0 ? <div className={s.piccolo}>di cui {dollari(p.prestito)} in prestito</div> : null}
          {p.dentro && ok(p.prezzo) ? (
            <div className={s.piccolo}>prezzo {cifre(p.prezzo, 2)} ${p.prezzo_del ? ` del ${data(p.prezzo_del)}` : ''}</div>
          ) : null}
        </div>
      </div>

      <div className={s.mossa}>
        <div className={s.etichetta}>Prossima mossa</div>
        <p>{p.prossima.testo}</p>
      </div>
      {p.chiusa ? null : <Obiettivo righe={p.passato} leva={leva} />}
      {p.prossima.regola ? <p className={s.regola}>La regola: {p.prossima.regola[0].toLowerCase() + p.prossima.regola.slice(1)}</p> : null}
      {p.uguale_a.length ? (
        <p className={s.avviso}>
          Stessi numeri {p.uguale_a.length > 1 ? 'delle' : 'della'} {p.uguale_a.join(' e ')}: finora hanno comprato lo stesso, negli stessi
          giorni. Si separano quando una esce.
        </p>
      ) : null}
      {p.ferma ? <p className={s.avviso}>All&apos;ultimo giro era ferma (un dato non era arrivato): ha tenuto le sue quote.</p> : null}
    </article>
  );
}

/* ------------------------------------------------------------------ la 13, solo calcolata */
function SchedaTavolino({ t }: { t: Tavolino }) {
  return (
    <article className={s.parte}>
      <div className={s.testa}>
        <span className={s.numero}>{t.numero}</span>
        <h3>{t.nome}{t.leva > 1 ? `, a leva ${t.leva}` : ''}</h3>
        <span className={s.chip}>solo calcolata</span>
      </div>
      <div className={s.cifre}>
        <div>
          <div className={s.etichetta}>Valore</div>
          <div className={s.grande}>{dollari(t.valore)}</div>
          <div className={s.piccolo}>partenza {dollari(t.partenza)}</div>
        </div>
        <div>
          <div className={s.etichetta}>Guadagno</div>
          <div className={`${s.medio} ${rosso(t.guadagno) ?? ''}`}>{conSegno(t.guadagno)} $</div>
          <div className={`${s.piccolo} ${rosso(t.guadagno_pct) ?? ''}`}>{conSegno(t.guadagno_pct)}%</div>
        </div>
        <div>
          <div className={s.etichetta}>SPY negli stessi giorni</div>
          <div className={`${s.medio} ${rosso(t.spy_pct) ?? ''}`}>{conSegno(t.spy_pct)}%</div>
          <div className={s.piccolo}>
            dal {data(t.dal)} al {data(t.al)}, {t.notti} {t.notti === 1 ? 'notte' : 'notti'}
          </div>
        </div>
      </div>
      <p className={s.regola}>
        {t.leva > 1
          ? `Le stesse azioni e gli stessi giorni della 13 senza leva, con importi, guadagni, perdite e costi per ${t.leva}: ogni 10.000 $ di conto, `
            + `${dollari(5000 * t.leva)} comprati e ${dollari(5000 * t.leva)} venduti allo scoperto. È il massimo che Alpaca permette di notte.`
          : 'La regola: ogni sera compra 50 azioni (5.000 $ in tutto) e ne vende allo scoperto 50 (altri 5.000 $), e chiude tutto all\'apertura '
            + 'dopo. Senza leva.'}
      </p>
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

function usaDati(salvati: DatiDemo2): { dati: DatiDemo2; allarme: string | null } {
  const [vivi, setVivi] = useState<DatiDemo2 | null>(null);
  const [allarme, setAllarme] = useState<string | null>(null);
  useEffect(() => {
    if (!firebaseReady) return undefined;
    const via = onValue(ref(getRtdb(), 'azioni/demo2'), (x) => setVivi(dallaMacchina(x.val() as Partial<DatiDemo2> | null, salvati)), () => setVivi(null));
    const viaAllarme = onValue(ref(getRtdb(), 'azioni/allarmi/demo2'), (x) => setAllarme((x.val() as { testo?: string } | null)?.testo ?? null),
      () => setAllarme(null));
    return () => { via(); viaAllarme(); };
  }, [salvati]);
  return { dati: vivi ?? salvati, allarme };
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
  const { dati, allarme } = usaDati(salvati);
  const [ora, setOra] = useState<Date | null>(null);                  // dopo il primo disegno: sul server l'ora sarebbe un'altra
  useEffect(() => { setOra(new Date()); const t = setInterval(() => setOra(new Date()), 60_000); return () => clearInterval(t); }, []);
  const saltato = ora !== null && dati.dove === 'macchina' && giroSaltato(dati.prossimo_giro, ora);   // la macchina scrive a ogni giro, la sessione no
  const c = dati.conto;
  const quante = c.quante ?? dati.parti.length;
  const parole = ({ 3: 'tre', 4: 'quattro', 5: 'cinque' } as Record<number, string>)[quante] ?? String(quante);
  const guadagnoParti = ok(c.parti) ? c.parti - c.partenza_parti : null;
  return (
    <div className={s.guscio}>
      <div className={s.pagina}>
        <header>
          <h1 className={s.titolo}>Secondo conto demo</h1>
          <p className={s.sotto}>
            {parole[0].toUpperCase() + parole.slice(1)} strategie, 10.000 $ ciascuna a leva 2 dal 22/12 (fino a 20.000 $ investiti, prestito finto al 6,75% l'anno), con i
            soldi finti di Alpaca. Un giro al giorno alle 15:40 di New York.
            {c.debito_parti > 0 ? ` L'interesse si paga solo sul debito delle parti messe insieme: ora ${dollari(c.debito_parti)}, cioè ${cifre(c.interessi_al_giorno, 2)} $ al giorno.` : ''}
          </p>
        </header>

        {allarme ? <p className={s.allarme} role="status">{allarme}</p> : null}
        {saltato ? (
          <p className={s.allarme} role="status">
            Il giro di {data(dati.prossimo_giro, true)} non risulta: i numeri qui sotto sono quelli di {data(dati.ultimo_giro, true) || 'prima'}.
          </p>
        ) : null}
        {dati.primo_giro && dati.messaggio ? <p className={s.attesa}>{dati.messaggio}</p> : null}

        <section className={s.riepilogo} aria-label="il conto">
          <div>
            <div className={s.etichetta}>Le {parole} parti</div>
            <div className={s.grande}>{dollari(ok(c.parti) ? c.parti : c.partenza_parti)}</div>
            <div className={`${s.piccolo} ${rosso(guadagnoParti) ?? ''}`}>
              {ok(guadagnoParti) ? `${conSegno(guadagnoParti)} $ su ${dollari(c.partenza_parti)}` : `partenza ${quante} × 10.000 $`}
            </div>
          </div>
          {c.spy && ok(c.parti) ? (
            <div>
              <div className={s.etichetta}>SPY negli stessi giorni</div>
              <div className={`${s.medio} ${rosso(c.spy.pct) ?? ''}`}>{conSegno(c.spy.pct)}%</div>
              <div className={s.piccolo}>le {parole} parti {conSegno((c.parti / c.partenza_parti - 1) * 100)}%, dal {data(c.spy.dal)}</div>
            </div>
          ) : null}
          {ok(c.valore) ? (
            <div><div className={s.etichetta}>Conto intero</div><div className={s.medio}>{dollari(c.valore)}</div></div>
          ) : null}
          {ok(c.contanti) ? (
            <div><div className={s.etichetta}>Contanti nel conto</div><div className={s.medio}>{dollari(c.contanti)}</div></div>
          ) : null}
          <div>
            <div className={s.etichetta}>{dati.ultimo_giro ? 'Ultimo giro' : 'Primo giro'}</div>
            <div className={s.medio}>{data(dati.ultimo_giro ?? dati.prossimo_giro, true)}</div>
            {dati.ultimo_giro ? <div className={s.piccolo}>prossimo {data(dati.prossimo_giro, true)}</div> : null}
          </div>
        </section>

        <section className={s.sezione} aria-labelledby="t-parti">
          <h2 id="t-parti" className={s.titoloSezione}>Le parti</h2>
          <div className={s.insieme}>
            <p className={s.nota}>
              L&apos;obiettivo: rendere più dello SPY senza scendere di più. In verde dove il passato lo rispetta. Qui sotto le strategie aperte
              insieme, poi ognuna da sola. Una strategia chiusa, quando ha venduto tutto, esce dal totale: il suo risultato resta nella sua scheda.
            </p>
            <Obiettivo righe={c.passato} leva={c.leva} />
          </div>
          <div className={s.parti}>
            {dati.parti.map((p) => <SchedaParte key={p.chiave} p={p} leva={c.leva} />)}
          </div>
        </section>

        {dati.tavolino.length ? (
          <section className={s.sezione} aria-labelledby="t-tavolino">
            <h2 id="t-tavolino" className={s.titoloSezione}>Fuori dal conto demo</h2>
            <p className={s.nota}>
              Solo calcolate, senza ordini: comprano e vendono alle aste di chiusura e di apertura, che il conto demo di Alpaca non esegue in modo
              affidabile. Gli interessi sui contanti non sono contati.
            </p>
            <div className={s.parti}>{dati.tavolino.map((t) => <SchedaTavolino key={t.chiave} t={t} />)}</div>
          </section>
        ) : null}

        <section className={s.sezione} aria-labelledby="t-ordini">
          <h2 id="t-ordini" className={s.titoloSezione}>Ultimi ordini</h2>
          {dati.ordini.length ? (
            <ul className={s.ordini}>
              {dati.ordini.map((o, i) => (
                <li key={`${o.data}-${o.simbolo}-${i}`} className={s.ordine}>
                  <span className={s.oData}>{data(o.data)}{o.ora_ny ? <small> {o.ora_ny}</small> : null}</span>
                  <span className={s.oCosa}>
                    <b>{o.lato}</b> {ok(o.quantita) ? quote(o.quantita) : ''} {o.simbolo}
                  </span>
                  <span className={s.oPrezzo}>{ok(o.prezzo) ? `a ${cifre(o.prezzo, 2)} $` : ''}</span>
                  <span className={s.oStato}><span className={`${s.chip} ${o.stato === 'eseguito' ? s.chipDentro : ''}`}>{o.stato}</span></span>
                </li>
              ))}
            </ul>
          ) : <p className={s.nota}>Ancora nessun ordine: il primo parte al primo giro.</p>}
        </section>

        <p className={s.fonte}>
          Fonte: {dati.fonte}; scritto il {data(dati.aggiornato)} da stock/demo2_dashboard.py{dati.dove === 'macchina' ? ', sulla macchina' : ''}.
        </p>
      </div>
    </div>
  );
}
