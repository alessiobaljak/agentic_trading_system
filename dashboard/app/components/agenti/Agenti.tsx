'use client';

import { useCallback, useEffect, useMemo, useRef, useState } from 'react';
import {
  GIRI, OGNI_S, defAgente, eventiArea, inCorso, linkCommit, percorsi, prossimaVolta, situazione, useSalvataggi,
  type AreaAgenti, type Evento, type Fase, type IdAgente, type Percorso, type SituazioneAgente,
} from '../../lib/agenti';
import { durataFa, useAdesso } from '../../lib/conti';
import { durata } from '../../lib/viz';
import { aperte, useDomande, useRisposteDate } from '../../lib/domande';
import { Pannello } from '../comuni/Pannello';
import Mappa, { menoMovimento, type MandoMappa } from './Mappa';
import Nastro from './Nastro';
import Segno from './icone';

/**
 * La pagina «Agenti» (il proprietario, 30 dicembre 2026): chi c'è, cosa sta facendo, come si passano il lavoro. Uguale per crypto, azioni e forex. Dal vivo si legge
 * da sola ogni due minuti; «Rivedi» fa ripassare la giornata sulla mappa. Da dove vengono i dati e cosa non si vede: `lib/agenti.ts`.
 */
const PERIODI = [{ nome: '24 ore', s: 86400 }, { nome: '3 giorni', s: 3 * 86400 }, { nome: '7 giorni', s: 7 * 86400 }];
const FASI: { id: Fase; nome: string }[] = [
  { id: 'regole', nome: 'Regole' }, { id: 'controllo', nome: 'Controllo' }, { id: 'calcolo', nome: 'Calcolo' }, { id: 'revisione', nome: 'Revisione' }, { id: 'chiusi', nome: '2025-26' },
];
const STATI: Record<SituazioneAgente['stato'], string> = { lavora: 'al lavoro', consegnato: 'ha appena consegnato', pronto: 'pronto', fermo: 'fermo da giorni' };
/** Chi ha un giro fisso e adesso non lavora riposa: «riposa, torna lunedì alle 09:17». */
const parole = (s: SituazioneAgente, quando: number, id: IdAgente) => (id === 'tu' && s.stato === 'lavora' ? 'ti aspettano' : s.stato === 'pronto' && s.prossimo ? `riposa, torna ${s.prossimo - quando < 20 * 3600 ? 'alle' : new Intl.DateTimeFormat('it-IT', { timeZone: 'Europe/Rome', weekday: 'long' }).format(s.prossimo * 1000) + ' alle'} ${oraLocale(s.prossimo)}` : STATI[s.stato]);

const oraLocale = (t: number) => new Intl.DateTimeFormat('it-IT', { timeZone: 'Europe/Rome', hour: '2-digit', minute: '2-digit' }).format(t * 1000);
const giornoOra = (t: number) => new Intl.DateTimeFormat('it-IT', { timeZone: 'Europe/Rome', weekday: 'short', day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' }).format(t * 1000);
/** «2:31:05», «3 giorni e 4 h» */
function fraQuanto(s: number): string {
  if (s >= 48 * 3600) return `${Math.floor(s / 86400)} giorni e ${Math.floor((s % 86400) / 3600)} h`;
  const n = (x: number) => String(Math.floor(x)).padStart(2, '0');
  return `${Math.floor(s / 3600)}:${n((s % 3600) / 60)}:${n(s % 60)}`;
}

function Esito({ x, adesso }: { x: Percorso; adesso: number }) {
  if (inCorso(x, adesso)) return <span className="ag-esito corso">in corso</span>;
  if (x.esito === 'passa') return <span className="ag-esito passa">passa</span>;
  if (x.esito === 'quasi') return <span className="ag-esito quasi">promettente</span>;
  if (x.esito === 'no') return <span className="ag-esito no">no</span>;
  return <span className="ag-esito">senza esito</span>;
}

function Prove({ prove, adesso }: { prove: Percorso[]; adesso: number }) {
  const [quante, setQuante] = useState(8);
  return (
    <Pannello titolo="La strada di ogni prova" destra={`${prove.filter((x) => inCorso(x, adesso)).length} in corso`}
      info="Un'idea si ferma al primo no: le regole si scrivono prima, poi il controllo, il calcolo sul 2021-2024 (azioni e forex: 2016-2024), la revisione, e solo alla fine il 2025-2026. Un cerchio pieno è un passo fatto; quello che lampeggia è dove si trova adesso.">
      <div className="ag-prove" role="table" aria-label="le prove passo per passo">
        <div className="ag-prova ag-prova-testa" role="row">
          <span role="columnheader">Prova</span>
          <span role="columnheader" className="ag-passi">{FASI.map((f) => <i key={f.id}>{f.nome}</i>)}</span>
          <span role="columnheader">Esito</span>
        </div>
        {prove.slice(0, quante).map((x) => {
          const corso = inCorso(x, adesso);
          const ultimoFatto = FASI.reduce((m, f, i) => (x.passi[f.id] ? i : m), -1);
          const inizio = x.passi.regole;
          const fine = x.passi.calcolo ?? x.ultimo;
          return (
            <div className="ag-prova" role="row" key={x.numero}>
              <span role="cell" className="ag-prova-nome">
                <b>{x.numero}</b> {x.nome ?? 'nome non ancora scritto'}
                <small>{corso && inizio ? `da ${durata(adesso - inizio)}` : inizio && fine > inizio ? `${oraLocale(inizio)}, risultato in ${durata(fine - inizio)}` : giornoOra(x.ultimo)}</small>
              </span>
              <span role="cell" className="ag-passi">
                {FASI.map((f, i) => {
                  const adessoQui = corso && i === ultimoFatto + 1;
                  return (
                    <i key={f.id} className={x.passi[f.id] ? 'fatto' : adessoQui ? 'qui' : undefined} data-unito={i > 0 && i <= ultimoFatto ? '' : undefined}
                      title={`${f.nome}: ${x.passi[f.id] ? giornoOra(x.passi[f.id]!) : adessoQui ? 'adesso' : 'non arrivata qui'}`} />
                  );
                })}
              </span>
              <span role="cell"><Esito x={x} adesso={adesso} /></span>
            </div>
          );
        })}
      </div>
      {prove.length > quante && <button type="button" className="cr-link" onClick={() => setQuante((q) => q + 12)}>Mostra altre {Math.min(12, prove.length - quante)}</button>}
    </Pannello>
  );
}

function Flusso({ area, eventi, scelto, adesso, nuovi }: { area: AreaAgenti; eventi: Evento[]; scelto: IdAgente; adesso: number; nuovi: Set<string> }) {
  const [solo, setSolo] = useState(false);
  const [quanti, setQuanti] = useState(14);
  const righe = useMemo(() => eventi.filter((e) => !e.implicito && (!solo || e.da === scelto || e.a === scelto)).reverse(), [eventi, solo, scelto]);
  const nome = (id: IdAgente) => defAgente(area, id).nome;
  return (
    <Pannello titolo="Chi ha passato cosa a chi" info="Ogni riga è un salvataggio vero nel repository. Tocca l'ora per aprirlo su GitHub.">
      <div className="cr-sottoschede cr-partenze" role="group" aria-label="quali consegne">
        <button type="button" aria-pressed={!solo} onClick={() => setSolo(false)}>Tutti</button>
        <button type="button" aria-pressed={solo} onClick={() => setSolo(true)}>Solo {nome(scelto)}</button>
      </div>
      <ol className="ag-flusso">
        {righe.slice(0, quanti).map((e) => (
          <li key={e.chiave} className={nuovi.has(e.chiave) ? 'nuovo' : undefined} data-esito={e.esito}>
            <a href={linkCommit(e.commit)} target="_blank" rel="noreferrer" title={giornoOra(e.t)}>{adesso - e.t < 20 * 3600 ? oraLocale(e.t) : giornoOra(e.t).split(',')[0]}</a>
            <span className="ag-flusso-segno"><Segno di={e.da} lato={17} /></span>
            <span><b>{nome(e.da)}{e.a !== e.da ? ` a ${e.a === 'tu' ? 'te' : nome(e.a)}` : ''}</b>{e.testo}</span>
          </li>
        ))}
      </ol>
      {righe.length === 0 && <p className="cr-sotto">Nessuna consegna di {nome(scelto)} negli ultimi giorni.</p>}
      {righe.length > quanti && <button type="button" className="cr-link" onClick={() => setQuanti((q) => q + 20)}>Mostra le precedenti</button>}
    </Pannello>
  );
}

/** Le consegne per ora del giorno: quando lavora di solito. */
function Ore({ eventi }: { eventi: Evento[] }) {
  const ore = Array.from({ length: 24 }, () => 0);
  for (const e of eventi) ore[Number(new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Rome', hour: '2-digit', hourCycle: 'h23' }).format(e.t * 1000))] += 1;
  const max = Math.max(1, ...ore);
  return (
    <div className="ag-ore" role="img" aria-label="consegne per ora del giorno">
      <div>{ore.map((n, i) => <i key={i} style={{ height: `${n ? 12 + (88 * n) / max : 4}%` }} data-vuota={n ? undefined : ''} title={`ore ${i}: ${n}`} />)}</div>
      <span>0</span><span>6</span><span>12</span><span>18</span><span>24</span>
    </div>
  );
}

function SchedaAgente({ area, id, sit, eventi, quando, battito }: {
  area: AreaAgenti; id: IdAgente; sit: SituazioneAgente; eventi: Evento[]; quando: number; battito: number | null;
}) {
  const a = defAgente(area, id);
  const sue = eventi.filter((e) => e.da === id && !e.implicito && e.t <= quando);
  return (
    <section className="cr-pannello ag-scheda" aria-label={a.nome} aria-live="polite">
      <div className="ag-scheda-testa" data-stato={sit.stato}>
        <span className="ag-nodo-segno"><Segno di={id} lato={26} /></span>
        <div>
          <h2>{a.nome}</h2>
          <span className="ag-stato">{parole(sit, quando, id)}</span>
        </div>
      </div>
      <p className="ag-ruolo">{a.ruolo}</p>
      <div className="ag-adesso">
        <span>{sit.stato === 'lavora' ? 'Adesso' : 'Ultima consegna'}{sit.stato !== 'lavora' && sit.ultimo ? `, ${durataFa(quando, sit.ultimo.t)}` : ''}</span>
        {id === 'tu' && sit.stato === 'lavora' ? <a href={`#${area}/domande`}>{sit.frase} ›</a> : <b>{id === 'macchina' && battito ? `Ultimo segnale ${durataFa(quando, battito)}` : sit.frase}</b>}
      </div>
      <dl className="ag-passaggi">
        <div><dt>Riceve</dt><dd>{a.riceve}</dd></div>
        <div><dt>Consegna</dt><dd>{a.consegna}</dd></div>
        <div><dt>Quando</dt><dd>{a.quando}</dd></div>
      </dl>
      <div className="cr-riquadri ag-riquadri">
        <div className="cr-riquadro"><span>Consegne in 24 ore</span><b>{sit.oggi}</b></div>
        <div className="cr-riquadro"><span>In 7 giorni</span><b>{sit.settimana}</b></div>
      </div>
      {sue.length > 3 && <Ore eventi={sue} />}
    </section>
  );
}

function Giri({ area, adesso }: { area: AreaAgenti; adesso: number }) {
  const giri = GIRI[area].map((g) => ({ g, t: prossimaVolta(g, adesso) })).sort((a, b) => a.t - b.t);
  return (
    <div className="ag-giri" aria-label="i prossimi giri">
      <h2>I prossimi giri</h2>
      {giri.map(({ g, t }) => (
        <div key={g.nome}>
          <span className="ag-giri-segno"><Segno di={g.chi} lato={18} /></span>
          <span>{g.nome}<small>{giornoOra(t)}</small></span>
          <b>{fraQuanto(t - adesso)}</b>
        </div>
      ))}
    </div>
  );
}

export default function Agenti({ area, battito }: { area: AreaAgenti; battito: number | null }) {
  const lettura = useSalvataggi();
  const adesso = useAdesso(1000);
  const [scelto, setScelto] = useState<IdAgente>('sessione');
  const [periodo, setPeriodo] = useState(0);
  const [rivisto, setRivisto] = useState<number | null>(null);   // l'istante che si sta rivedendo; null: dal vivo
  const [gioca, setGioca] = useState(false);
  const [nuovi, setNuovi] = useState<Set<string>>(new Set());
  const mappa = useRef<MandoMappa>(null);

  const eventi = useMemo(() => eventiArea(area, lettura.salvataggi), [area, lettura.salvataggi]);
  const istante = rivisto ?? adesso;
  const arco = PERIODI[periodo].s;
  const da = adesso - arco;
  const minuto = Math.floor(istante / 30);
  // le situazioni cambiano ai salvataggi, non ai secondi: si rifanno ogni mezzo minuto (o a ogni passo mentre si rivede)
  const { dati: domande } = useDomande();
  const attese = aperte(domande[area], useRisposteDate()[area]).length;
  const sit = useMemo(() => {
    const s = situazione(area, eventi, istante);
    // dal vivo, le domande in attesa accendono «Tu»: la pagina «Domande per te»
    if (attese && rivisto == null) s.tu = { ...s.tu, stato: 'lavora', frase: `${attese} ${attese === 1 ? 'domanda aspetta' : 'domande aspettano'} una tua risposta` };
    return s;
  }, [area, eventi, minuto, attese, rivisto == null]); // eslint-disable-line react-hooks/exhaustive-deps
  const prove = useMemo(() => percorsi(eventi, istante), [eventi, minuto]);             // eslint-disable-line react-hooks/exhaustive-deps
  const corso = prove.filter((x) => inCorso(x, istante)).length;

  // un salvataggio nuovo, dal vivo: la scia sulla mappa e la riga che si accende
  const visto = useRef(eventi.length ? eventi[eventi.length - 1].t : 0);
  useEffect(() => {
    const arrivati = eventi.filter((e) => e.t > visto.current);
    if (!arrivati.length) return undefined;
    visto.current = arrivati[arrivati.length - 1].t;
    setNuovi(new Set(arrivati.map((e) => e.chiave)));
    const timer = arrivati.slice(-20).map((e, i) => setTimeout(() => mappa.current?.lancia(e), i * 420));
    return () => timer.forEach(clearTimeout);
  }, [eventi]);

  // ogni battito vero del bot è una scia
  useEffect(() => {
    if (battito) mappa.current?.lancia({ da: 'macchina', a: 'sessione' });
  }, [battito]);

  // il giro che fa ripassare la giornata: 24 ore in 24 secondi, un periodo più lungo in 40
  const eventiRif = useRef(eventi);
  eventiRif.current = eventi;
  useEffect(() => {
    if (!gioca) return undefined;
    let t = rivisto ?? Date.now() / 1000 - arco;
    let prima = performance.now();
    const velocita = arco / (arco <= 86400 ? 24 : 40);
    const timer = setInterval(() => {
      const ora = performance.now();
      const dopo = t + ((ora - prima) / 1000) * velocita;
      prima = ora;
      eventiRif.current.filter((e) => e.t > t && e.t <= dopo).slice(-6).forEach((e) => mappa.current?.lancia(e));
      t = dopo;
      if (t >= Date.now() / 1000) {
        setRivisto(null);
        setGioca(false);
      } else setRivisto(t);
    }, 60);
    return () => clearInterval(timer);
  }, [gioca, arco]); // eslint-disable-line react-hooks/exhaustive-deps

  // la prima volta che si apre la pagina in questa visita, le ultime 24 ore ripassano da sole e poi si resta dal vivo
  useEffect(() => {
    if (menoMovimento()) return;
    try {
      if (sessionStorage.getItem(`agenti_visti_${area}`)) return;
      sessionStorage.setItem(`agenti_visti_${area}`, '1');
    } catch { /* senza memoria del browser ripassano ogni volta */ }
    setGioca(true);
  }, [area]);

  const dalVivo = useCallback(() => { setGioca(false); setRivisto(null); }, []);
  const prossimo = Math.min(...GIRI[area].map((g) => prossimaVolta(g, adesso)));
  const centro = corso ? { numero: String(corso), parole: corso === 1 ? 'prova in corso' : 'prove in corso' }
    : rivisto ? { numero: oraLocale(istante), parole: 'nessuna prova in corso' } : { numero: fraQuanto(prossimo - adesso), parole: 'al prossimo giro' };
  const ultimo = eventi[eventi.length - 1];

  return (
    <>
      <div className="ag-testa">
        <h1>Chi sta lavorando</h1>
        <p>
          {lettura.problema ?? (ultimo ? <>Ultimo salvataggio <b>{durataFa(adesso, ultimo.t)}</b>. {lettura.letto
            ? `Rileggo fra ${Math.max(0, Math.ceil(Math.min(lettura.prossima - adesso, OGNI_S)))} secondi.` : 'Leggo i nuovi…'}</> : 'Nessun salvataggio.')}
        </p>
      </div>

      <div className="ag-sala">
        <section className="cr-pannello ag-quadro" aria-label="la mappa degli agenti">
          <Mappa ref={mappa} area={area} situazione={sit} scelto={scelto} onScelto={setScelto} centro={centro} istante={istante} />
          <div className="ag-comandi">
            <button type="button" className={`ag-vivo${rivisto == null ? ' acceso' : ''}`} onClick={dalVivo} aria-pressed={rivisto == null}>
              <i aria-hidden="true" />Dal vivo
            </button>
            <button type="button" className="ag-gioca" onClick={() => setGioca((g) => !g)}>
              {gioca ? 'Ferma' : rivisto != null ? 'Continua' : `Rivedi ${PERIODI[periodo].nome === '24 ore' ? 'le ultime 24 ore' : `gli ultimi ${PERIODI[periodo].nome}`}`}
            </button>
            <span className="ag-orologio">{rivisto != null ? giornoOra(istante) : `adesso, ${oraLocale(adesso)}`}</span>
            <span className="ag-periodi" role="group" aria-label="periodo">
              {PERIODI.map((p, i) => <button key={p.nome} type="button" aria-pressed={i === periodo} onClick={() => { dalVivo(); setPeriodo(i); }}>{p.nome}</button>)}
            </span>
          </div>
          <Nastro area={area} eventi={eventi} prove={prove} da={da} adesso={adesso} istante={istante} scelto={scelto} onScelto={setScelto}
            onIstante={(t) => { setGioca(false); setRivisto(t >= adesso - arco / 400 ? null : t); }} />
        </section>
        <div className="ag-lato">
          <SchedaAgente area={area} id={scelto} sit={sit[scelto]} eventi={eventi} quando={istante} battito={rivisto == null ? battito : null} />
          <Giri area={area} adesso={adesso} />
        </div>
      </div>

      <div className="ag-due">
        <Prove prove={prove} adesso={istante} />
        <Flusso area={area} eventi={rivisto == null ? eventi : eventi.filter((e) => e.t <= istante)} scelto={scelto} adesso={adesso} nuovi={nuovi} />
      </div>

      <p className="cr-piede-pagina">
        Si legge dai salvataggi veri nel repository, ogni due minuti: si vede quello che ogni agente consegna, non i suoi passi interni.
        «In corso»: le regole sono salvate e il risultato non è ancora arrivato.
      </p>
    </>
  );
}
