'use client';

import { useMemo, useState } from 'react';
import { Pannello, Riquadro, giornoBreve, soldi } from '../comuni';
import { useAzioni } from './dati';
import { useSecondoDemo } from './datiDemo2';
import { TOLTE_DAL_PAPER, TUTTE_LE_AZIONI, lineaPaper } from './elenco';
import s from './Archivio.module.css';
import datiGrezzi from './strategie.json';

/**
 * L'archivio delle azioni (24 dicembre 2026, come l'Archivio crypto): tutte le prove fatte, in una tabella che si apre riga per riga, e le
 * promosse in schede corte. Un numero che manca non si mostra. I dati li scrive `stock/strategie_dashboard.py` in `strategie.json` (si rilancia
 * quando l'elenco cambia). In Archivio.module.css solo l'elenco delle prove: il resto sono i mattoni comuni.
 */
interface Motivo { lettera: string; frase: string }
interface Capitale { iniziale: number; finale: number | null; profitto: number | null; dal: string | null; al: string | null }
interface Chiuso {
  versione: string; sharpe: number | null; annuo: number | null; discesa: number | null; giorni_guadagno: number | null; fine: string | null;
  spy_sharpe?: number | null; nota?: string | null;
}
interface Prova {
  numero: number | string; nome: string; esito: string; perche: string; motivi: Motivo[]; con_numeri: boolean;
  versione: string | null; sharpe: number | null; annuo: number | null; discesa: number | null;
  giorni_guadagno: number | null; giorni_n: number | null;
  anni: Record<string, number | null>; chiuso: Chiuso | null; capitale: Capitale;
  parola_2025_26?: string | null; promossa?: boolean;
}
/** una strategia tolta dal paper: quanto ha reso l'anno sul passato, con lo SPY degli stessi giorni (stock/paper/confronto_spy.csv) */
interface Tolta { pagina: string; annuo: number; spy_annuo: number; discesa: number; spy_discesa: number }
interface Promossa { numero: number; nome: string; cosa: string; da_sapere: string | null; dove: string[] }
interface Dati {
  aggiornato: string; aggiornato_elenco: string; fonte: string; capitale_ipotesi: number; fine_2026: string | null;
  spy: Prova; prove: Prova[]; promosse: number[]; promosse_semplici: Promossa[]; tolte: Tolta[];
}

const dati = datiGrezzi as unknown as Dati;
const SPY = dati.spy;
const ANNI = ['2016', '2017', '2018', '2019', '2020', '2021', '2022', '2023', '2024', '2025', '2026'];
const PER_NUMERO = new Map(dati.prove.map((p) => [Number(p.numero), p]));
/** per le promosse la tabella usa lo stesso nome semplice delle schede */
const NOME_SEMPLICE = new Map(dati.promosse_semplici.map((q) => [q.numero, q.nome]));

/* ------------------------------------------------------------------ formati (virgola italiana) */
const ok = (x: number | null | undefined): x is number => x != null && Number.isFinite(x);
function num(x: number, cifre = 2, segno = false): string {
  const t = Math.abs(x).toFixed(cifre).replace('.', ',');
  if (x < 0 && Number(t.replace(',', '.')) !== 0) return `−${t}`;
  return segno && x > 0 ? `+${t}` : t;
}
const perc = (x: number, cifre = 1) => `${num(x, cifre, true)}%`;
const dollari = (x: number) => soldi(Math.round(x), '$', 0);
const coloreDi = (n: number) => TUTTE_LE_AZIONI.find((d) => d.numero === n && d.tipo === 'paper')?.colore ?? 'var(--text-faint)';
const segno = (x: number | null | undefined) => (!ok(x) || Math.abs(x) < 0.005 ? undefined : x > 0 ? 'cr-su' : 'cr-giu');
const rosso = (x: number | null | undefined) => (ok(x) && x <= -0.005 ? 'cr-giu' : undefined);
const dataIt = (iso: string | null | undefined) => {
  const m = iso ? /^(\d{4})-(\d{2})-(\d{2})$/.exec(iso) : null;
  return m ? `${Number(m[3])}/${Number(m[2])}/${m[1]}` : '';
};

/* ------------------------------------------------------------------ esito, motivo, 2025-26 */
type Esito = 'promossa' | 'bocciata' | 'in corso' | 'non misurabile' | 'di servizio';
function esitoDi(p: Prova): Esito {
  if (p.promossa) return 'promossa';
  if (/in corso/i.test(p.esito)) return 'in corso';
  if (p.motivi.some((m) => m.lettera === 'F')) return 'non misurabile';
  if (p.esito.trim() === '—') return 'di servizio';
  return 'bocciata';
}

const MOTIVO_BREVE: Record<string, string> = {
  A: 'i costi si mangiano il guadagno',
  B: 'nessun vantaggio',
  C: 'rende meno della borsa',
  D: 'può essere fortuna',
  E: 'perde in qualche anno',
  F: 'mancano i dati',
};
function motivoBreve(p: Prova): string {
  const e = esitoDi(p);
  if (e === 'promossa') return 'batte la borsa prima e dopo';
  if (e === 'di servizio') return 'misura i costi per le altre';
  if (e === 'non misurabile') {
    const dentro = /\(([^)]*)\)/.exec(p.perche)?.[1];
    return dentro && !/^poi /.test(dentro) ? dentro : MOTIVO_BREVE.F;
  }
  const frasi = p.motivi.map((m) => MOTIVO_BREVE[m.lettera]).filter(Boolean);
  return frasi.join(', ');
}
const maiuscola = (t: string) => (t ? t[0].toUpperCase() + t.slice(1) : t);

type Parola = 'meglio' | 'peggio' | 'non aperto';
function parola2526(p: Prova): Parola | null {
  const t = (p.parola_2025_26 ?? '').toLowerCase();
  if (t.startsWith('meglio')) return 'meglio';
  if (t.startsWith('peggio')) return 'peggio';
  if (t.startsWith('non aperto') || t.startsWith('non rifatta')) return 'non aperto';
  return null;
}

/* ------------------------------------------------------------------ pezzi piccoli */
function Chip({ e }: { e: Esito }) {
  return <span className={`cr-etichetta ${e === 'promossa' ? 'si' : ''}`}>{e}</span>;
}

/** Gli anni coperti, con la borsa accanto: solo quelli che ci sono. */
function Anni({ p }: { p: Prova }) {
  const anni = ANNI.filter((a) => ok(p.anni[a]));
  if (!anni.length) return <p className="cr-nota">Serie anno per anno non salvata.</p>;
  return (
    <div>
      <div className="cr-scorre">
        <table className={`cr-tabella ${s.anni}`}>
          <thead><tr><th>Anno</th>{anni.map((a) => <th key={a}>{a}{a >= '2025' ? '*' : ''}</th>)}</tr></thead>
          <tbody>
            <tr><td>La prova</td>{anni.map((a) => <td key={a} className={segno(p.anni[a])}><b>{perc(p.anni[a] as number)}</b></td>)}</tr>
            <tr><td>La borsa</td>{anni.map((a) => <td key={a}>{ok(SPY.anni[a]) ? perc(SPY.anni[a] as number) : '—'}</td>)}</tr>
          </tbody>
        </table>
      </div>
      <p className="cr-nota">* Gli anni chiusi, visti dopo{dati.fine_2026 ? ` (il 2026 fino al ${dataIt(dati.fine_2026)})` : ''}.</p>
    </div>
  );
}

/** I numeri che ci sono, nei riquadri «nome, valore, borsa». */
/** Il passato in numeri di una prova, per la pagina Dettagli: solo se la versione misurata è quella che gira. */
export function PassatoInNumeri({ numero }: { numero: number }) {
  const p = PER_NUMERO.get(numero);
  if (!p || (!ok(p.sharpe) && !ok(p.annuo))) return null;
  const daSapere = dati.promosse_semplici.find((q) => q.numero === numero)?.da_sapere;
  return (
    <Pannello titolo="Il passato in numeri" destra={`prova ${numero}: ${esitoDi(p)}`}
      info="Sharpe = quanto guadagna per ogni unità di rischio, oltre gli interessi dei contanti: più alto è meglio. Il 2025-26 è il periodo chiuso, visto dopo.">
      <Numeri p={p} conSharpe />
      {daSapere ? <p className="cr-nota" style={{ marginTop: 10 }}><b>Da sapere:</b> {daSapere}</p> : null}
    </Pannello>
  );
}

function Numeri({ p, conSharpe = false, senzaGrandi = false }: { p: Prova; conSharpe?: boolean; senzaGrandi?: boolean }) {
  const righe: [string, string, string | undefined, string | null][] = [];
  if (conSharpe && ok(p.sharpe)) righe.push(['Sharpe 2016‑24', num(p.sharpe), rosso(p.sharpe), ok(SPY.sharpe) ? `borsa ${num(SPY.sharpe)}` : null]);
  if (ok(p.annuo)) righe.push(["All'anno 2016‑24", perc(p.annuo), segno(p.annuo), ok(SPY.annuo) ? `borsa ${perc(SPY.annuo)}` : null]);
  if (ok(p.discesa)) righe.push(['Perdita massima 2016‑24', perc(p.discesa), rosso(p.discesa), ok(SPY.discesa) ? `borsa ${perc(SPY.discesa)}` : null]);
  if (ok(p.giorni_guadagno)) {
    righe.push(['Giorni in guadagno', `${num(p.giorni_guadagno, 1)}%`, undefined,
      ok(p.giorni_n) ? `su ${p.giorni_n.toLocaleString('it-IT')} giorni` : null]);
  }
  const c = p.chiuso;
  if (!senzaGrandi && c && ok(c.sharpe)) {
    righe.push(['Sharpe 2025‑26', num(c.sharpe), rosso(c.sharpe), ok(c.spy_sharpe ?? SPY.chiuso?.sharpe) ? `borsa ${num((c.spy_sharpe ?? SPY.chiuso?.sharpe) as number)}` : null]);
  }
  if (c && ok(c.annuo)) righe.push(["All'anno 2025‑26", perc(c.annuo), segno(c.annuo), null]);
  if (!senzaGrandi && ok(p.capitale.finale) && p.capitale.dal) {
    righe.push([`$10.000 dal ${p.capitale.dal}`, dollari(p.capitale.finale), undefined,
      ok(SPY.capitale.finale) && p.capitale.dal === '2016' ? `borsa ${dollari(SPY.capitale.finale)}` : null]);
  }
  if (!righe.length) return null;
  return (
    <div className="cr-riquadri">
      {righe.map(([nome, valore, classe, borsa]) => <Riquadro key={nome} nome={nome} valore={valore} cls={classe} sotto={borsa} />)}
    </div>
  );
}

/* ------------------------------------------------------------------ 2. le promosse */
function SchedaPromossa({ q }: { q: Promossa }) {
  const [aperta, setAperta] = useState(false);
  const p = PER_NUMERO.get(q.numero);
  if (!p) return null;
  const chiusoSpy = p.chiuso?.spy_sharpe ?? SPY.chiuso?.sharpe;
  return (
    <article className="cr-scheda" data-tipo="paper">
      <div className="cr-scheda-testa">
        <span className="cr-chiave" style={{ background: coloreDi(q.numero) }} aria-hidden="true" />
        <h3><span className="cr-numero-prova">{q.numero}</span>{q.nome}</h3>
      </div>
      <div className="cr-etichette">{q.dove.map((d) => <span key={d} className="cr-etichetta">{d}</span>)}</div>
      {q.cosa ? <p className="cr-descr" style={{ margin: 0 }}>{q.cosa}</p> : null}
      {ok(p.capitale.finale) ? (
        <div className="cr-valore">
          <span className="cr-valore-num">{dollari(p.capitale.finale)}</span>
          <span className="cr-valore-delta"><small>da $10.000 nel {p.capitale.dal ?? '2016'}{ok(SPY.capitale.finale) ? `, la borsa ${dollari(SPY.capitale.finale)}` : ''}</small></span>
        </div>
      ) : null}
      <dl className="cr-numeri">
        {ok(p.sharpe) ? <div><dt>Sharpe 2016‑24</dt><dd className={rosso(p.sharpe)}>{num(p.sharpe)}{ok(SPY.sharpe) ? <small>borsa {num(SPY.sharpe)}</small> : null}</dd></div> : null}
        {p.chiuso && ok(p.chiuso.sharpe) ? <div><dt>Sharpe 2025‑26</dt><dd className={rosso(p.chiuso.sharpe)}>{num(p.chiuso.sharpe)}{ok(chiusoSpy) ? <small>borsa {num(chiusoSpy)}</small> : null}</dd></div> : null}
        {ok(p.annuo) ? <div><dt>All&apos;anno 2016‑24</dt><dd className={segno(p.annuo)}>{perc(p.annuo)}{ok(SPY.annuo) ? <small>borsa {perc(SPY.annuo)}</small> : null}</dd></div> : null}
      </dl>
      <div className="cr-righe">
        {q.da_sapere ? <span><b>Da sapere:</b> {q.da_sapere}</span> : null}
        <button type="button" className="cr-link" onClick={() => setAperta((a) => !a)} aria-expanded={aperta} style={{ justifySelf: 'start' }}>
          {aperta ? 'Chiudi' : 'Dettagli ›'}
        </button>
      </div>
      {aperta ? <><Anni p={p} /><Numeri p={p} senzaGrandi /></> : null}
    </article>
  );
}

/* ------------------------------------------------------------------ le spente dal proprietario (31 dicembre 2026) */
const TOLTE_DAL_DEMO: Record<number, string> = { 20: '31 dicembre', 50: '31 dicembre', 56: '23 dicembre', 88: '31 dicembre', 96: '31 dicembre' };
/** Spente per la regola «nessun anno in perdita»; le altre perché non battono la borsa. */
const PER_GLI_ANNI: Record<string, string> = { 153: '2018 e 2022', 224: '2022' };
/** I due conti demo si svuotano dopo l'installazione: qui le quote che restano, lette dai conti (revisione degli ordini del 31 dicembre 2026, Medio R1). */
function DemoCheSiSvuotano() {
  const { dati: az } = useAzioni();
  const parti = useSecondoDemo().parti;
  const quote = (x: number) => x.toLocaleString('it-IT', { maximumFractionDigits: 2 });
  const uno = Object.values(az?.demo?.posizioni ?? {}).filter((p) => p.simbolo && Math.abs(p.quantita ?? 0) > 0).map((p) => `${quote(p.quantita ?? 0)} quote di ${p.simbolo}`);
  const perSimbolo = parti.filter((p) => p.dentro).reduce<Record<string, number>>((o, p) => ({ ...o, [p.simbolo]: (o[p.simbolo] ?? 0) + p.quote }), {});
  const due = Object.entries(perSimbolo).map(([sim, q]) => `${quote(q)} quote di ${sim}`);
  const stato = (letto: boolean, resto: string[]) => (!letto ? 'non ancora letto' : resto.length ? `tiene ancora ${resto.join(' e ')}: non spegnere niente` : 'in contanti');
  return (
    <Pannello titolo="I conti demo" info="Le strategie dei due demo sono spente: dopo l'installazione sulla macchina il programma vende tutto da solo. Finché qui non c'è scritto «in contanti» per tutti e due, sulla macchina non si spegne niente.">
      <div className="cr-riquadri">
        <Riquadro nome="Primo demo (regola sul VIX)" valore={stato(!!az?.demo, uno)} />
        <Riquadro nome="Secondo demo (le altre cinque)" valore={stato(parti.length > 0, due)} />
      </div>
    </Pannello>
  );
}

function TolteDalPaper() {
  const passato = new Map(dati.tolte.map((x) => [x.pagina, x]));
  const dalDemo = useSecondoDemo().parti.filter((p) => TOLTE_DAL_DEMO[p.numero]);
  return (
    <>
    <DemoCheSiSvuotano />
    <Pannello titolo="Spente da te" destra="31 dicembre 2026"
      info="Le hai fatte spegnere tu: o non battono la borsa, o hanno anni in perdita. Il passato va dal 2016 all'11 dicembre 2026, tutto da 10.000 $, spese comprese; accanto la borsa negli stessi giorni.">
      <div className="cr-scorre">
        <table className="cr-tabella">
          <thead><tr><th scope="col">Strategia</th><th scope="col">All&apos;anno sul passato</th><th scope="col">Discesa peggiore</th><th scope="col">Nel paper</th></tr></thead>
          <tbody>
            {TOLTE_DAL_PAPER.map((d) => {
              const x = passato.get(d.pagina);
              const l = lineaPaper(d.linea);
              const giorni = Object.keys(l?.giorni ?? {}).sort();
              const fine = giorni[giorni.length - 1];
              return (
                <tr key={d.pagina}>
                  <td style={{ whiteSpace: 'normal', minWidth: 104 }}>{d.nome}<small>{PER_GLI_ANNI[d.pagina] ? `in perdita: ${PER_GLI_ANNI[d.pagina]}` : 'non batte la borsa'}</small></td>
                  <td>{x ? <><b>{perc(100 * x.annuo)}</b><small>borsa {perc(100 * x.spy_annuo)}</small></> : '—'}</td>
                  <td>{x ? <><b>{perc(100 * x.discesa)}</b><small>borsa {perc(100 * x.spy_discesa)}</small></> : '—'}</td>
                  <td style={{ whiteSpace: 'normal', minWidth: 96 }}>{l && fine ? <><b>{dollari(l.giorni[fine])}</b><small>dal {giornoBreve(l.partenza)} al {giornoBreve(fine)}{l.borsa != null ? `, borsa ${dollari(10_000 * (1 + l.borsa))}` : ''}</small></> : '—'}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
      <p className="cr-nota">
        Spente anche sui conti demo. Per gli anni in perdita: la regola sul VIX (2018), le feste (2022), la paura breve (2018, 2022 e 2026) e la borsa agitata (2018 e 2022). I titoli di Stato perché non battono la borsa, i giornali perché bocciata dal revisore.
        {dalDemo.map((p) => ` Tolta dal demo il ${TOLTE_DAL_DEMO[p.numero]}: ${p.numero} · ${p.nome}, ${ok(p.valore) ? dollari(p.valore) : '—'} da ${dollari(p.partenza)}.`)}
      </p>
    </Pannello>
    </>
  );
}

/* ------------------------------------------------------------------ 3. tutte le prove */
type Filtro = 'tutte' | 'promosse' | 'bocciate';
type Ordine = 'numero' | 'sharpe';

function Riga({ p, aperta, tocca }: { p: Prova; aperta: boolean; tocca: () => void }) {
  const e = esitoDi(p);
  const parola = parola2526(p);
  const motivo = motivoBreve(p);
  return (
    <li className={`${s.riga} ${aperta ? s.rigaAperta : ''}`}>
      <button type="button" className={s.rigaTasto} onClick={tocca} aria-expanded={aperta}>
        <span className={s.cNum}>{p.numero}</span>
        <span className={s.cNome}>{NOME_SEMPLICE.get(Number(p.numero)) ?? p.nome}</span>
        <span className={s.cEsito}><Chip e={e} /></span>
        <span className={s.secondo}>
          <span className={s.cMotivo}>{maiuscola(motivo)}</span>
          <span className={s.cSharpe}>
            {ok(p.sharpe) ? <><i className={s.soloTelefono}>Sharpe </i><b className={rosso(p.sharpe)}>{num(p.sharpe)}</b></> : null}
          </span>
          <span className={`${s.cDopo} ${parola === 'meglio' ? s.meglio : ''}`}>
            {parola ? <><i className={s.soloTelefono}>2025-26 </i>{parola}</> : null}
          </span>
        </span>
      </button>
      {aperta ? (
        <div className={s.rigaDettaglio}>
          {p.perche ? <p className="cr-nota"><b>Perché:</b> {maiuscola(p.motivi.map((m) => m.frase.toLowerCase()).filter(Boolean).join('; ') || p.perche)}
            {/\(([^)]*)\)/.test(p.perche) ? ` (${/\(([^)]*)\)/.exec(p.perche)![1]})` : ''}.</p> : null}
          <Anni p={p} />
          <Numeri p={p} />
          {p.versione ? <p className="cr-nota">Versione misurata: {p.versione}</p> : null}
        </div>
      ) : null}
    </li>
  );
}

function TutteLeProve() {
  const [filtro, setFiltro] = useState<Filtro>('tutte');
  const [ordine, setOrdine] = useState<Ordine>('numero');
  const [aperta, setAperta] = useState<string | null>(null);

  const conti = useMemo(() => ({
    tutte: dati.prove.length,
    promosse: dati.prove.filter((p) => esitoDi(p) === 'promossa').length,
    bocciate: dati.prove.filter((p) => esitoDi(p) === 'bocciata').length,
  }), []);

  const prove = useMemo(() => {
    const scelte = dati.prove.filter((p) => (filtro === 'tutte' ? true
      : filtro === 'promosse' ? esitoDi(p) === 'promossa' : esitoDi(p) === 'bocciata'));
    if (ordine === 'numero') return scelte;
    return [...scelte].sort((a, b) => {
      if (!ok(a.sharpe) && !ok(b.sharpe)) return Number(a.numero) - Number(b.numero);
      if (!ok(a.sharpe)) return 1;
      if (!ok(b.sharpe)) return -1;
      return b.sharpe - a.sharpe;
    });
  }, [filtro, ordine]);

  const pill = <T extends string>(attuale: T, imposta: (v: T) => void, v: T, testo: string) => (
    <button key={v} type="button" aria-pressed={attuale === v} onClick={() => imposta(v)}>{testo}</button>
  );

  return (
    <Pannello titolo="Tutte le prove" destra={<b>{dati.prove.length}</b>} info="Tocca una riga per vedere perché è passata o no, anno per anno.">
      <div className="cr-comandi-lista">
        <div className="cr-sottoschede cr-partenze" role="group" aria-label="quali prove">
          {pill(filtro, setFiltro, 'tutte', `Tutte ${conti.tutte}`)}
          {pill(filtro, setFiltro, 'promosse', `Promosse ${conti.promosse}`)}
          {pill(filtro, setFiltro, 'bocciate', `Bocciate ${conti.bocciate}`)}
        </div>
        <div className="cr-sottoschede cr-partenze" role="group" aria-label="ordine">
          <span className="cr-partenze-nome">Ordina per:</span>
          {pill(ordine, setOrdine, 'numero', 'numero')}
          {pill(ordine, setOrdine, 'sharpe', 'Sharpe')}
        </div>
      </div>
      <div className={s.tabella}>
        <div className={s.intestazione} aria-hidden>
          <span className={s.cNum}>#</span>
          <span className={s.cNome}>Cosa provava</span>
          <span className={s.cEsito}>Esito</span>
          <span className={s.cMotivo}>Perché</span>
          <span className={s.cSharpe}>Sharpe 2016-24</span>
          <span className={s.cDopo}>2025-26</span>
        </div>
        <ul className={s.lista}>
          {prove.map((p) => (
            <Riga key={String(p.numero)} p={p} aperta={aperta === String(p.numero)}
              tocca={() => setAperta((x) => (x === String(p.numero) ? null : String(p.numero)))} />
          ))}
        </ul>
        {prove.length === 0 ? <p className="cr-nota">Nessuna prova con questo filtro.</p> : null}
      </div>
    </Pannello>
  );
}

/* ------------------------------------------------------------------ la pagina */
export const SEZIONI = [
  { id: 'prove', nome: 'Tutte le prove', intro: 'Ogni idea provata sui dati, con il suo esito e il perché. Tocca una riga per aprirla.' },
  { id: 'promosse', nome: 'Le promosse', intro: 'Per ogni unità di rischio hanno fatto meglio della borsa nel 2016-2024 e negli anni chiusi 2025-2026. Non vuol dire guadagnare di più.' },
  { id: 'tolte', nome: 'Spente da te', intro: 'Non si seguono più, ma i loro numeri restano qui.' },
] as const;
export type Sezione = (typeof SEZIONI)[number]['id'];

export default function Archivio({ sezione, onSezione }: { sezione: Sezione; onSezione: (s: Sezione) => void }) {
  return (
    <>
      <div className="cr-archivio-testa">
        <nav className="cr-sottoschede" role="tablist" aria-label="sezioni dell'archivio">
          {SEZIONI.map((x) => (
            <button key={x.id} type="button" role="tab" aria-selected={x.id === sezione} onClick={() => onSezione(x.id)}>{x.nome}</button>
          ))}
        </nav>
        <p className="cr-nota">{SEZIONI.find((x) => x.id === sezione)!.intro}</p>
      </div>
      {sezione === 'prove' ? <TutteLeProve /> : sezione === 'tolte' ? <TolteDalPaper /> : (
        <>
          <div className="cr-griglia-larga">{dati.promosse_semplici.map((q) => <SchedaPromossa key={q.numero} q={q} />)}</div>
          <p className="cr-nota">
            Sharpe = quanto guadagna per ogni unità di rischio, oltre gli interessi dei contanti: più alto è meglio. Il valore grande è un calcolo dal 1°
            gennaio 2016 al {dataIt(dati.fine_2026) || 'giorno più recente'}, non un conto vero.
          </p>
        </>
      )}
      <p className="cr-nota">
        Fonte: {dati.fonte} (elenco al {dati.aggiornato_elenco}); scritto il {dataIt(dati.aggiornato)} da stock/strategie_dashboard.py.
      </p>
    </>
  );
}
