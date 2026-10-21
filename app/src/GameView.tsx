import { useEffect, useMemo, useRef, useState } from "react";
import { type Game, type GameEvent, type Label, type Labels, type Result, type Results, isLabeled, key, mmss, runShort, trackedInfo } from "./types";

const GROUPS: Record<string, string[]> = {
  chat: ["chat"], kill: ["kill"], objective: ["monster", "dragon_soul"], building: ["building"],
  ping: ["ping"], share: ["share"], other: ["disconnect", "reconnect", "system", "announcement", "purchase", "milestone"],
};
const GROUP_OF: Record<string, string> = Object.fromEntries(Object.entries(GROUPS).flatMap(([g, ts]) => ts.map((t) => [t, g])));
const DEFAULT_ON = ["chat", "kill", "objective", "building", "other"];

export const SEV_CLS = ["bg-slate-200 text-slate-700", "bg-yellow-200 text-yellow-900", "bg-orange-300 text-orange-950", "bg-red-500 text-white"];
const TEAM_TXT = { blue: "text-sky-700", red: "text-rose-700" } as const;
const TEAM_BG = { blue: "bg-sky-50 border-sky-200", red: "bg-rose-50 border-rose-200" } as const;

interface Props {
  game: Game; events: GameEvent[] | undefined; runs: string[]; results: Results; labels: Labels; showModels: boolean;
  focusSeq: number | null; setFocusSeq: (s: number | null) => void;
  setLabel: (k: string, l: Label | null) => void; nextGame: (d: number) => void; toggleModels: () => void;
}

function loadSet(k: string, dflt: string[]) {
  try { const v = localStorage.getItem(k); if (v) return new Set<string>(JSON.parse(v)); } catch { /* no storage */ }
  return new Set(dflt);
}

export default function GameView(p: Props) {
  const { game, events, runs, results, labels, showModels, focusSeq, setFocusSeq, setLabel } = p;
  const [on, setOn] = useState<Set<string>>(() => loadSet("tox.groups", DEFAULT_ON));
  const [open, setOpen] = useState<Set<string>>(new Set());
  const [noteFor, setNoteFor] = useState<number | null>(null);
  const rowRefs = useRef<Record<number, HTMLDivElement | null>>({});
  const champ = useMemo(() => Object.fromEntries(game.roster.map((r) => [r.pid, r])), [game]);

  useEffect(() => { try { localStorage.setItem("tox.groups", JSON.stringify([...on])); } catch { /* */ } }, [on]);
  const chats = useMemo(() => (events ?? []).filter((e) => e.type === "chat"), [events]);
  const visible = useMemo(() => (events ?? []).filter((e) => on.has(GROUP_OF[e.type] ?? "other")), [events, on]);

  useEffect(() => {
    if (focusSeq !== null) rowRefs.current[focusSeq]?.scrollIntoView({ block: "center", behavior: "smooth" });
  }, [focusSeq, events]);

  const moveFocus = (d: number) => {
    if (!chats.length) return;
    const i = chats.findIndex((c) => c.seq === focusSeq);
    const j = i < 0 ? (d > 0 ? 0 : chats.length - 1) : Math.max(0, Math.min(chats.length - 1, i + d));
    setFocusSeq(chats[j].seq);
  };
  const applyLabel = (seq: number, patch: Partial<Label> | null, advance = false) => {
    const k = key(game.game_id, seq);
    if (patch === null) { setLabel(k, null); return; }
    const cur: Label = labels[k] ?? {};
    let next: Label = { ...cur, ...patch };
    if (patch.severity !== undefined) next.toxic = patch.severity >= 1;
    if (patch.toxic !== undefined && patch.severity === undefined) next.severity = patch.toxic ? Math.max(1, cur.severity ?? 0) : 0;
    if (!next.note) { const { note: _n, ...rest } = next; next = rest; }
    if (!isLabeled(next) && !next.note) { setLabel(k, null); return; }
    setLabel(k, { ...next, at: new Date().toISOString() });
    if (advance) moveFocus(1);
  };

  useEffect(() => {
    const h = (ev: KeyboardEvent) => {
      const tag = (ev.target as HTMLElement)?.tagName;
      if (tag === "INPUT" || tag === "TEXTAREA" || tag === "SELECT" || ev.metaKey || ev.ctrlKey || ev.altKey) return;
      const k = ev.key;
      if (k === "j" || k === "ArrowDown") { moveFocus(1); ev.preventDefault(); }
      else if (k === "k" || k === "ArrowUp") { moveFocus(-1); ev.preventDefault(); }
      else if (k === "[") p.nextGame(-1);
      else if (k === "]") p.nextGame(1);
      else if (k === "m") p.toggleModels();
      else if (focusSeq === null) return;
      else if ("0123".includes(k) && k.length === 1) applyLabel(focusSeq, { severity: +k }, true);
      else if (k === "y") applyLabel(focusSeq, { toxic: true }, true);
      else if (k === "n") applyLabel(focusSeq, { toxic: false }, true);
      else if (k === "x" || k === "Backspace") applyLabel(focusSeq, null);
      else if (k === "e") { setNoteFor(focusSeq); ev.preventDefault(); }
      else if (k === "r" && showModels) {
        setOpen((s) => { const n = new Set(s); runs.forEach((r) => { const id = `${r}|${focusSeq}`; n.has(id) ? n.delete(id) : n.add(id); }); return n; });
      }
    };
    window.addEventListener("keydown", h);
    return () => window.removeEventListener("keydown", h);
  });

  const nLabeled = chats.filter((c) => isLabeled(labels[key(game.game_id, c.seq)])).length;
  const winTeam = game.winner;

  return (
    <div className="flex flex-col h-full">
      <div className="px-4 pt-3 pb-2 border-b bg-white">
        <div className="flex flex-wrap items-baseline gap-x-3 gap-y-1">
          <h2 className="text-lg font-semibold">{game.why}</h2>
          <span className="text-sm text-slate-500 mono">{game.game_id}</span>
          <span className="text-sm">{game.queue} · {game.med_tier ?? "?"} · {mmss(game.duration_s)} · {game.ended_by}</span>
          <span className="text-sm"><b className={TEAM_TXT[winTeam]}>{winTeam} won</b> · kills <span className="text-sky-700">{game.kills.blue}</span>–<span className="text-rose-700">{game.kills.red}</span> · towers {game.towers.blue}–{game.towers.red} · drakes {game.dragons.blue}–{game.dragons.red}</span>
          <span className="text-sm text-slate-600">{nLabeled}/{chats.length} labeled</span>
          {game.tracked.map((t) => {
            const info = trackedInfo(t);
            return (
              <span key={t.pid} className={`text-xs px-1.5 py-0.5 rounded cursor-help ${t.ends_session ? "bg-purple-600 text-white" : "bg-slate-200"}`} title={info.title}>
                tracked P{t.pid} {champ[t.pid]?.champion}: <b>{info.status}</b>{info.detail && ` · ${info.detail}`}
              </span>
            );
          })}
        </div>
        <div className="grid grid-cols-2 gap-1 mt-2">
          {(["blue", "red"] as const).map((team) => (
            <div key={team} className={`flex flex-wrap gap-1 rounded border p-1 ${TEAM_BG[team]}`}>
              {game.roster.filter((r) => r.team === team).map((r) => (
                <span key={r.pid} className="text-xs px-1 whitespace-nowrap" title={`muted by ${r.muted_by}${r.muted_all ? ", muted all" : ""}`}>
                  <b className={TEAM_TXT[team]}>P{r.pid}</b> {r.champion} <span className="text-slate-500">{(r.position ?? "?").slice(0, 3)} {r.tier ? `${r.tier.slice(0, 4)} ${r.division ?? ""}` : "unr"} {r.k}/{r.d}/{r.a}</span>
                  {r.muted_by > 0 && <span className="text-purple-700"> 🔇{r.muted_by}</span>}
                  {(r.afk || r.leaver) && <span className="text-red-700 font-semibold"> AFK</span>}
                </span>
              ))}
            </div>
          ))}
        </div>
        <div className="flex flex-wrap gap-1 mt-2 items-center">
          {Object.keys(GROUPS).map((g) => (
            <button key={g} onClick={() => setOn((s) => { const n = new Set(s); n.has(g) ? n.delete(g) : n.add(g); return n; })}
              className={`text-xs px-2 py-0.5 rounded-full border ${on.has(g) ? "bg-slate-800 text-white border-slate-800" : "bg-white text-slate-500"}`}>
              {g} {(events ?? []).filter((e) => (GROUP_OF[e.type] ?? "other") === g).length}
            </button>
          ))}
          <span className="text-xs text-slate-400 ml-2">j/k line · 0–3 severity · y/n · x clear · e note · r reasoning · m models · d dark · [ ] game</span>
        </div>
      </div>

      <div className="flex-1 overflow-y-auto px-2 py-2">
        {!events && <div className="p-4 text-slate-500">Loading…</div>}
        {events && chats.length === 0 && <div className="p-3 text-slate-500 text-sm">No typed chat in this game (control).</div>}
        {visible.map((e) => {
          if (e.type !== "chat") {
            return (
              <div key={e.seq} className="mono text-[11px] leading-4 text-slate-400 pl-14 whitespace-pre-wrap">
                {e.line}
              </div>
            );
          }
          const k = key(game.game_id, e.seq);
          const sp = e.actor ? champ[e.actor] : undefined;
          const lab = labels[k];
          const focused = focusSeq === e.seq;
          return (
            <div key={e.seq} ref={(el) => { rowRefs.current[e.seq] = el; }} onClick={() => setFocusSeq(e.seq)}
              className={`my-1 rounded-md border bg-white px-2 py-1.5 ${focused ? "ring-2 ring-indigo-500 border-indigo-300" : "border-slate-200"}`}>
              <div className="flex flex-wrap items-start gap-x-2 gap-y-1">
                <span className="mono text-xs text-slate-500 w-11 pt-1 shrink-0">{mmss(e.t)}</span>
                <span className={`text-sm font-semibold pt-0.5 shrink-0 w-28 truncate ${sp ? TEAM_TXT[sp.team] : ""}`}>
                  P{e.actor} <span className="font-normal">{sp?.champion}</span>
                </span>
                <span className="flex-1 min-w-[14rem] text-[15px] font-medium text-slate-900 break-words pt-0.5">{e.text}</span>
                <span className="flex flex-wrap items-center gap-1 ml-auto">
                {showModels && runs.map((r) => <VerdictBadge key={r} run={r} res={results[r]?.[k]} openNow={open.has(`${r}|${e.seq}`)}
                  onClick={() => setOpen((s) => { const n = new Set(s); const id = `${r}|${e.seq}`; n.has(id) ? n.delete(id) : n.add(id); return n; })} />)}
                <LabelControls lab={lab} onSet={(patch) => applyLabel(e.seq, patch)} onNote={() => setNoteFor(e.seq)} />
                </span>
              </div>
              {(noteFor === e.seq || lab?.note) && (
                <div className="pl-[3.25rem] pt-1">
                  <input autoFocus={noteFor === e.seq} defaultValue={lab?.note ?? ""} placeholder="note (Enter to save, Esc to cancel)"
                    className="w-full text-sm border rounded px-2 py-0.5"
                    onKeyDown={(ev) => {
                      if (ev.key === "Enter") { applyLabel(e.seq, { note: (ev.target as HTMLInputElement).value }); setNoteFor(null); (ev.target as HTMLInputElement).blur(); }
                      if (ev.key === "Escape") { setNoteFor(null); (ev.target as HTMLInputElement).blur(); }
                    }}
                    onBlur={(ev) => { if (ev.target.value !== (lab?.note ?? "")) applyLabel(e.seq, { note: ev.target.value }); setNoteFor(null); }} />
                </div>
              )}
              {showModels && runs.filter((r) => open.has(`${r}|${e.seq}`)).map((r) => <Reasoning key={r} run={r} res={results[r]?.[k]} />)}
            </div>
          );
        })}
      </div>
    </div>
  );
}

function VerdictBadge({ run, res, onClick, openNow }: { run: string; res?: Result; onClick: () => void; openNow: boolean }) {
  const short = runShort(run);
  if (!res) return <span className="text-xs px-1.5 py-0.5 rounded bg-slate-100 text-slate-400 shrink-0" title={`${run}: not run`}>{short} –</span>;
  if (!res.verdict) return <button onClick={onClick} className="text-xs px-1.5 py-0.5 rounded bg-purple-200 text-purple-900 shrink-0" title={res.error ?? ""}>{short} err</button>;
  const v = res.verdict;
  return (
    <button onClick={(ev) => { ev.stopPropagation(); onClick(); }} title={`${run}: ${v.conclusion}`}
      className={`text-xs px-1.5 py-0.5 rounded shrink-0 ${SEV_CLS[v.severity] ?? SEV_CLS[0]} ${openNow ? "ring-2 ring-slate-500" : ""}`}>
      {short} {v.severity}{v.toxic ? ` ${v.category.replace("_teammate", "")}` : ""}{v.toxic && v.target !== "none" ? `→${v.target}` : ""}
    </button>
  );
}

function Reasoning({ run, res }: { run: string; res?: Result }) {
  if (!res) return null;
  const u = res.usage;
  return (
    <div className="ml-[3.25rem] mt-1 rounded bg-slate-50 border border-slate-200 p-2 text-sm">
      <div className="flex flex-wrap gap-x-2 items-baseline">
        <b>{run}</b>
        {res.verdict && <span>toxic={String(res.verdict.toxic)} · sev {res.verdict.severity} · {res.verdict.category} · target {res.verdict.target}</span>}
        <span className="text-xs text-slate-400 ml-auto mono">
          {!(u?.input || u?.cache_read || u?.output) ? "whole-game batch call (usage per game in the ledger)" : <>in {u?.input ?? 0} · cw {u?.cache_write ?? 0} · cr {u?.cache_read ?? 0} · out {u?.output ?? 0}{u?.reasoning != null ? ` (reas ${u.reasoning})` : ""} · ${res.cost_usd?.toFixed(5)} · {res.latency_s}s</>}
        </span>
      </div>
      {res.verdict && <div className="mt-1 font-medium">{res.verdict.conclusion}</div>}
      {res.error && <div className="mt-1 text-purple-800">{res.error}</div>}
      {res.reasoning && <div className="mt-1 text-slate-600 whitespace-pre-wrap text-[13px]">{res.reasoning}</div>}
      {!res.reasoning && <div className="mt-1 text-slate-400 text-xs">(no reasoning text returned)</div>}
    </div>
  );
}

const CLEAR: Partial<Label> = { toxic: undefined, severity: undefined };

function LabelControls({ lab, onSet, onNote }: { lab?: Label; onSet: (p: Partial<Label>) => void; onNote: () => void }) {
  return (
    <span className="flex items-center gap-0.5 shrink-0" onClick={(ev) => ev.stopPropagation()}>
      {/* clicking the active Y/N again clears the label (a note stays) */}
      <button onClick={() => onSet(lab?.toxic === true ? CLEAR : { toxic: true })} className={`text-xs w-6 h-6 rounded border ${lab?.toxic ? "bg-red-600 text-white border-red-600" : "bg-white"}`} title={lab?.toxic === true ? "click to clear" : "toxic (y)"}>Y</button>
      <button onClick={() => onSet(lab?.toxic === false ? CLEAR : { toxic: false })} className={`text-xs w-6 h-6 rounded border ${lab?.toxic === false ? "bg-emerald-600 text-white border-emerald-600" : "bg-white"}`} title={lab?.toxic === false ? "click to clear" : "not toxic (n)"}>N</button>
      <span className="w-1" />
      {[0, 1, 2, 3].map((s) => (
        <button key={s} onClick={() => onSet({ severity: s })} title={`severity ${s} (${s})`}
          className={`text-xs w-6 h-6 rounded border ${isLabeled(lab) && lab.severity === s ? SEV_CLS[s] + " border-slate-500 font-bold" : "bg-white text-slate-500"}`}>{s}</button>
      ))}
      <button onClick={onNote} className={`text-xs px-1 h-6 rounded border ${lab?.note ? "bg-indigo-100" : "bg-white text-slate-500"}`} title="note (e)">✎</button>
    </span>
  );
}
