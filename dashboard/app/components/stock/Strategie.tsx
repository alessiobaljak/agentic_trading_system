'use client';

import { useMemo, useState } from 'react';
import s from './Strategie.module.css';
import datiGrezzi from './strategie.json';

/**
 * La pagina «Strategie» dell'area Azioni (18 dicembre 2026, rifatta: «è troppo caotica, difficile da leggere»). Dall'alto: dove sono i
 * soldi (i due conti demo e il paper a tavolino), le sei promosse in schede corte, poi tutte le prove in una tabella sola che si apre
 * riga per riga. Un numero che manca non si mostra. I dati li scrive `stock/strategie_dashboard.py` in `strategie.json` (si rilancia
 * quando l'elenco cambia): la pagina non legge Firebase.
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
interface Promossa { numero: number; nome: string; cosa: string; da_sapere: string | null; dove: string[] }
interface Posto {
  posto: string; tipo: string; cosa: string; prove: number[]; capitale: number | null; parti: number | null; fonte: string;
  nomi: Record<string, string>;
}
interface Dati {
  aggiornato: string; aggiornato_elenco: string; fonte: string; capitale_ipotesi: number; fine_2026: string | null;
  spy: Prova; prove: Prova[]; promosse: number[]; promosse_semplici: Promossa[]; dove_sono_i_soldi: Posto[];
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
const dollari = (x: number) => `${Math.round(x).toString().replace(/\B(?=(\d{3})+(?!\d))/g, '.')} $`;
const rosso = (x: number | null | undefined) => (ok(x) && x < 0 && Math.abs(x) >= 0.005 ? s.neg : undefined);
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
  return <span className={`${s.chip} ${e === 'promossa' ? s.chipVerde : ''}`}>{e}</span>;
}

/** Gli anni coperti, con la borsa sotto: solo quelli che ci sono. */
function Anni({ p }: { p: Prova }) {
  const anni = ANNI.filter((a) => ok(p.anni[a]));
  if (!anni.length) return <p className={s.nota}>Serie anno per anno non salvata.</p>;
  return (
    <div>
      <div className={s.anni}>
        {anni.map((a) => {
          const v = p.anni[a] as number;
          const b = SPY.anni[a];
          return (
            <div key={a} className={`${s.anno} ${a >= '2025' ? s.annoDopo : ''}`}>
              <span className={s.annoNome}>{a}</span>
              <span className={`${s.annoValore} ${rosso(v) ?? ''}`}>{perc(v)}</span>
              {ok(b) ? <span className={s.annoBorsa}>borsa {perc(b, 0)}</span> : null}
            </div>
          );
        })}
      </div>
      <p className={s.nota}>
        In azzurro gli anni chiusi, visti dopo{dati.fine_2026 ? ` (il 2026 fino al ${dataIt(dati.fine_2026)})` : ''}.
      </p>
    </div>
  );
}

/** I numeri che ci sono, in righe «nome: valore (borsa)». */
function Numeri({ p, senzaGrandi = false }: { p: Prova; senzaGrandi?: boolean }) {
  const righe: [string, string, string | undefined, string | null][] = [];
  if (ok(p.annuo)) righe.push(['Guadagno annuo 2016-2024', perc(p.annuo), rosso(p.annuo), ok(SPY.annuo) ? `borsa ${perc(SPY.annuo)}` : null]);
  if (ok(p.discesa)) righe.push(['Perdita massima 2016-2024', perc(p.discesa), rosso(p.discesa), ok(SPY.discesa) ? `borsa ${perc(SPY.discesa)}` : null]);
  if (ok(p.giorni_guadagno)) {
    righe.push(['Giorni in guadagno', `${num(p.giorni_guadagno, 1)}%`, undefined,
      ok(p.giorni_n) ? `su ${p.giorni_n.toLocaleString('it-IT')} giorni con posizione` : null]);
  }
  const c = p.chiuso;
  if (!senzaGrandi && c && ok(c.sharpe)) {
    righe.push(['Sharpe 2025-2026', num(c.sharpe), rosso(c.sharpe), ok(c.spy_sharpe ?? SPY.chiuso?.sharpe) ? `borsa ${num((c.spy_sharpe ?? SPY.chiuso?.sharpe) as number)}` : null]);
  }
  if (c && ok(c.annuo)) righe.push(['Guadagno annuo 2025-2026', perc(c.annuo), rosso(c.annuo), null]);
  if (!senzaGrandi && ok(p.capitale.finale) && p.capitale.dal) {
    righe.push([`10.000 $ dal ${p.capitale.dal} diventano`, dollari(p.capitale.finale), undefined,
      ok(SPY.capitale.finale) && p.capitale.dal === '2016' ? `borsa ${dollari(SPY.capitale.finale)}` : null]);
  }
  if (!righe.length) return null;
  return (
    <dl className={s.righe}>
      {righe.map(([nome, valore, classe, borsa]) => (
        <div key={nome}>
          <dt>{nome}</dt>
          <dd><b className={classe}>{valore}</b>{borsa ? <small>{borsa}</small> : null}</dd>
        </div>
      ))}
    </dl>
  );
}

/* ------------------------------------------------------------------ 1. dove sono i soldi */
function DoveSoldi() {
  return (
    <section className={s.sezione} aria-labelledby="t-soldi">
      <h2 id="t-soldi" className={s.titoloSezione}>Dove sono i soldi</h2>
      <div className={s.posti}>
        {dati.dove_sono_i_soldi.map((d, i) => {
          // una prova già mostrata in un posto sopra (20, 50, 56 nel demo 2) qui si nomina soltanto
          const prima = new Set(dati.dove_sono_i_soldi.slice(0, i).flatMap((x) => x.prove));
          const nuove = d.prove.filter((n) => !prima.has(n));
          const anche = d.prove.filter((n) => prima.has(n));
          return (
          <div key={d.posto} className={s.posto}>
            <div className={s.postoTesta}>
              <h3>{d.posto}</h3>
              <span className={s.postoTipo}>{d.tipo === 'paper' ? 'nessun soldo' : 'soldi finti del demo'}</span>
            </div>
            <p className={s.postoCosa}>{d.cosa}</p>
            <div className={s.postoProve}>
              {nuove.map((n) => (
                <span key={n} className={`${s.provaChip} ${dati.promosse.includes(n) ? s.provaChipVerde : ''}`}>
                  <b>{n}</b> {d.nomi[String(n)]}
                </span>
              ))}
              {anche.length ? <span className={s.anche}>e anche {anche.join(', ')}</span> : null}
            </div>
          </div>
          );
        })}
      </div>
    </section>
  );
}

/* ------------------------------------------------------------------ 2. le promosse */
function SchedaPromossa({ q }: { q: Promossa }) {
  const [aperta, setAperta] = useState(false);
  const p = PER_NUMERO.get(q.numero);
  if (!p) return null;
  const chiusoSpy = p.chiuso?.spy_sharpe ?? SPY.chiuso?.sharpe;
  return (
    <article className={s.promossa}>
      <div className={s.promossaTesta}>
        <span className={s.numero}>{q.numero}</span>
        <h3>{q.nome}</h3>
      </div>
      {q.cosa ? <p className={s.cosa}>{q.cosa}</p> : null}
      <dl className={s.grandi}>
        {ok(p.sharpe) ? (
          <div><dt>Sharpe 2016-2024</dt><dd className={rosso(p.sharpe)}>{num(p.sharpe)}</dd>{ok(SPY.sharpe) ? <small>borsa {num(SPY.sharpe)}</small> : null}</div>
        ) : null}
        {p.chiuso && ok(p.chiuso.sharpe) ? (
          <div><dt>Sharpe 2025-2026</dt><dd className={rosso(p.chiuso.sharpe)}>{num(p.chiuso.sharpe)}</dd>{ok(chiusoSpy) ? <small>borsa {num(chiusoSpy)}</small> : null}</div>
        ) : null}
        {ok(p.capitale.finale) ? (
          <div><dt>10.000 $ diventano</dt><dd>{dollari(p.capitale.finale)}</dd>{ok(SPY.capitale.finale) ? <small>borsa {dollari(SPY.capitale.finale)}</small> : null}</div>
        ) : null}
      </dl>
      <div className={s.dove}>
        {q.dove.map((d) => <span key={d} className={s.chip}>{d}</span>)}
      </div>
      {q.da_sapere ? <p className={s.daSapere}><b>Da sapere:</b> {q.da_sapere}</p> : null}
      <button type="button" className={s.apri} onClick={() => setAperta((a) => !a)} aria-expanded={aperta}>
        {aperta ? 'Chiudi' : 'Dettagli'} <span aria-hidden>{aperta ? '▴' : '▾'}</span>
      </button>
      {aperta ? (
        <div className={s.aperta}>
          <Anni p={p} />
          <Numeri p={p} senzaGrandi />
        </div>
      ) : null}
    </article>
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
          {p.perche ? <p className={s.perche}><b>Perché:</b> {maiuscola(p.motivi.map((m) => m.frase.toLowerCase()).filter(Boolean).join('; ') || p.perche)}
            {/\(([^)]*)\)/.test(p.perche) ? ` (${/\(([^)]*)\)/.exec(p.perche)![1]})` : ''}.</p> : null}
          <Anni p={p} />
          <Numeri p={p} />
          {p.versione ? <p className={s.nota}>Versione misurata: {p.versione}</p> : null}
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
    <button key={v} type="button" className={s.pill} aria-pressed={attuale === v} onClick={() => imposta(v)}>{testo}</button>
  );

  return (
    <section className={s.sezione} aria-labelledby="t-tutte">
      <h2 id="t-tutte" className={s.titoloSezione}>Tutte le prove <span className={s.quante}>{dati.prove.length}</span></h2>
      <div className={s.comandi}>
        <div className={s.gruppoPill} role="group" aria-label="quali prove">
          {pill(filtro, setFiltro, 'tutte', `Tutte ${conti.tutte}`)}
          {pill(filtro, setFiltro, 'promosse', `Promosse ${conti.promosse}`)}
          {pill(filtro, setFiltro, 'bocciate', `Bocciate ${conti.bocciate}`)}
        </div>
        <div className={s.gruppoPill} role="group" aria-label="ordine">
          <span className={s.pillNome}>Ordina per</span>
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
        {prove.length === 0 ? <p className={s.nota}>Nessuna prova con questo filtro.</p> : null}
      </div>
    </section>
  );
}

/* ------------------------------------------------------------------ la pagina */
export default function Strategie() {
  return (
    <div className={s.guscio}>
      <div className={s.pagina}>
        <header>
          <h1 className={s.titolo}>Strategie sulle azioni</h1>
          <p className={s.sotto}>
            Promossa = più forte della borsa sia nel 2016-2024 sia negli anni chiusi 2025-2026, e in guadagno in tutti e due.
          </p>
        </header>

        <DoveSoldi />

        <section className={s.sezione} aria-labelledby="t-promosse">
          <h2 id="t-promosse" className={s.titoloSezione}>Le promosse <span className={s.quante}>{dati.promosse_semplici.length}</span></h2>
          <div className={s.promosse}>
            {dati.promosse_semplici.map((q) => <SchedaPromossa key={q.numero} q={q} />)}
          </div>
          <p className={s.nota}>
            Sharpe = quanto guadagna per ogni unità di rischio, oltre gli interessi dei contanti: più alto è meglio. «10.000 $ diventano» è
            un calcolo dal 1° gennaio 2016 al {dataIt(dati.fine_2026) || 'giorno più recente'}, non un conto vero.
          </p>
        </section>

        <TutteLeProve />

        <p className={s.fonte}>
          Fonte: {dati.fonte} (elenco al {dati.aggiornato_elenco}); scritto il {dataIt(dati.aggiornato)} da stock/strategie_dashboard.py.
        </p>
      </div>
    </div>
  );
}
