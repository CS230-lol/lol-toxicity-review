import { useCallback, useEffect, useMemo, useState } from "react";
import GameView from "./GameView";
import Summary from "./Summary";
import { type Game, type GameEvent, type Label, type Labels, type LedgerTotals, type Results, RUN_SHORT, STOPPED_DEF, TIER_ORDER, isLabeled, mmss, runShort, trackedInfo } from "./types";

const get = <T,>(u: string): Promise<T> => fetch(u).then((r) => r.json());
const pref = <T,>(k: string, d: T): T => { try { const v = localStorage.getItem(k); return v ? JSON.parse(v) : d; } catch { return d; } };
const savePref = (k: string, v: unknown) => { try { localStorage.setItem(k, JSON.stringify(v)); } catch { /* no storage */ } };

type Sort = "order" | "chat" | "toxic" | "disagree" | "tier" | "duration";

export default function App() {
  const [games, setGames] = useState<Game[]>([]);
  const [texts, setTexts] = useState<Record<string, string>>({});
  const [results, setResults] = useState<Results>({});
  const [ledger, setLedger] = useState<LedgerTotals>({});
  const [labels, setLabels] = useState<Labels>({});
  const [events, setEvents] = useState<Record<number, GameEvent[]>>({});
  // deep links: /<game_id> opens a game, /<game_id>/<seq> also focuses that chat line; the URL follows the selection
  const fromUrl = () => {
    const m = window.location.pathname.match(/^\/(\d+)(?:\/(\d+))?\/?$/);
    return m ? { gid: +m[1], seq: m[2] !== undefined ? +m[2] : null } : null;
  };
  const [sel, setSel] = useState<number | null>(() => fromUrl()?.gid ?? pref("tox.sel", null));
  const [focusSeq, setFocusSeq] = useState<number | null>(() => fromUrl()?.seq ?? null);
  const [view, setView] = useState<"review" | "summary">("review");
  const [showModels, setShowModels] = useState<boolean>(() => pref("tox.showModels", true));
  const [sort, setSort] = useState<Sort>(() => pref("tox.sort", "order"));
  const [q, setQ] = useState("");
  const [onlyStopped, setOnlyStopped] = useState(false);
  const [onlyUnlabeled, setOnlyUnlabeled] = useState(false);
  const [saveErr, setSaveErr] = useState<string | null>(null);
  const [hiddenRuns, setHiddenRuns] = useState<string[]>(() => pref("tox.hiddenRuns", []));
  // dark mode: saved choice, else the system setting; `d` toggles it unless typing in a field
  const [dark, setDark] = useState<boolean>(() => pref("tox.dark", window.matchMedia?.("(prefers-color-scheme: dark)").matches ?? false));
  useEffect(() => { document.documentElement.classList.toggle("dark", dark); }, [dark]);
  useEffect(() => {
    const h = (ev: KeyboardEvent) => {
      const t = ev.target as HTMLElement;
      if (["INPUT", "TEXTAREA", "SELECT"].includes(t?.tagName) || t?.isContentEditable || ev.metaKey || ev.ctrlKey || ev.altKey) return;
      if (ev.key === "d") setDark((v) => { savePref("tox.dark", !v); return !v; });
    };
    window.addEventListener("keydown", h);
    return () => window.removeEventListener("keydown", h);
  }, []);
  useEffect(() => savePref("tox.hiddenRuns", hiddenRuns), [hiddenRuns]);

  const reload = useCallback(() => {
    get<Results>("/api/results").then(setResults);
    get<LedgerTotals>("/api/ledger").then(setLedger);
  }, []);
  useEffect(() => {
    get<Game[]>("/api/games").then((g) => { setGames(g); setSel((s) => (s !== null && g.some((x) => x.game_id === s) ? s : g[0]?.game_id ?? null)); });
    get<Record<string, string>>("/api/chats").then(setTexts);
    get<Labels>("/api/labels").then(setLabels);
    reload();
  }, [reload]);
  useEffect(() => savePref("tox.sel", sel), [sel]);
  useEffect(() => {
    if (sel === null) return;
    const path = `/${sel}${focusSeq !== null ? `/${focusSeq}` : ""}`;
    if (path === window.location.pathname) return;
    const sameGame = fromUrl()?.gid === sel;
    window.history[sameGame ? "replaceState" : "pushState"](null, "", path);   // new game = history entry; line moves don't
  }, [sel, focusSeq]);
  useEffect(() => {
    const h = () => { const u = fromUrl(); if (u) { setSel(u.gid); setFocusSeq(u.seq); setView("review"); } };
    window.addEventListener("popstate", h);
    return () => window.removeEventListener("popstate", h);
  }, []);
  useEffect(() => savePref("tox.showModels", showModels), [showModels]);
  useEffect(() => savePref("tox.sort", sort), [sort]);
  useEffect(() => {
    if (sel !== null && !events[sel]) get<GameEvent[]>(`/api/events/${sel}`).then((ev) => setEvents((m) => ({ ...m, [sel]: ev })));
  }, [sel, events]);

  const allRuns = useMemo(() => {
    const order = Object.keys(RUN_SHORT);
    return Object.keys(results).sort((a, b) => (order.indexOf(a) + 99 * +!order.includes(a)) - (order.indexOf(b) + 99 * +!order.includes(b)));
  }, [results]);
  const runs = useMemo(() => allRuns.filter((r) => !hiddenRuns.includes(r)), [allRuns, hiddenRuns]);

  // per-game counts: lines, labeled, hand-toxic, toxic per run, disagreements
  const counts = useMemo(() => {
    const c: Record<number, { lines: number; labeled: number; hand: number; run: Record<string, number>; err: number; disagree: number }> = {};
    for (const g of games) c[g.game_id] = { lines: 0, labeled: 0, hand: 0, run: {}, err: 0, disagree: 0 };
    for (const k of Object.keys(texts)) {
      const gid = +k.split(":")[0]; const x = c[gid]; if (!x) continue;
      x.lines++;
      const lab = labels[k];
      if (isLabeled(lab)) { x.labeled++; if (lab.toxic) x.hand++; }
      const vs: boolean[] = [];
      for (const r of runs) {
        const res = results[r]?.[k];
        if (res?.verdict) { vs.push(res.verdict.toxic); if (res.verdict.toxic) x.run[r] = (x.run[r] ?? 0) + 1; }
        else if (res) x.err++;
      }
      if (new Set(vs).size > 1 || (isLabeled(lab) && vs.some((v) => v !== lab.toxic))) x.disagree++;
    }
    return c;
  }, [games, texts, labels, results, runs]);

  const shown = useMemo(() => {
    const needle = q.trim().toLowerCase();
    let gs = games.filter((g) => {
      if (onlyStopped && !g.tracked_stopped) return false;
      if (onlyUnlabeled && counts[g.game_id]?.labeled === counts[g.game_id]?.lines) return false;
      if (!needle) return true;
      return [g.why, g.queue, g.med_tier, g.ended_by, String(g.game_id), ...g.roster.map((r) => r.champion)].join(" ").toLowerCase().includes(needle);
    });
    const tier = (g: Game) => TIER_ORDER.indexOf(g.med_tier ?? "");
    const maxTox = (g: Game) => Math.max(0, counts[g.game_id]?.hand ?? 0, ...Object.values(counts[g.game_id]?.run ?? {}));
    const by: Record<Sort, (g: Game) => number> = {
      order: (g) => g.order, chat: (g) => -g.chat_lines, toxic: (g) => -maxTox(g), disagree: (g) => -(counts[g.game_id]?.disagree ?? 0),
      tier: (g) => tier(g), duration: (g) => -g.duration_s,
    };
    gs = [...gs].sort((a, b) => by[sort](a) - by[sort](b) || a.order - b.order);
    return gs;
  }, [games, q, onlyStopped, onlyUnlabeled, sort, counts]);

  const setLabel = useCallback((k: string, l: Label | null) => {
    setLabels((m) => { const n = { ...m }; if (l) n[k] = l; else delete n[k]; return n; });
    fetch("/api/labels", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ key: k, label: l }) })
      .then((r) => { if (!r.ok) throw new Error(`HTTP ${r.status}`); setSaveErr(null); })
      .catch((e) => setSaveErr(String(e)));
  }, []);

  const nextGame = (d: number) => {
    const i = shown.findIndex((g) => g.game_id === sel);
    const g = shown[Math.max(0, Math.min(shown.length - 1, i + d))];
    if (g) { setSel(g.game_id); setFocusSeq(null); }
  };
  const jump = (gid: number, seq: number) => { setSel(gid); setFocusSeq(seq); setView("review"); };
  const game = games.find((g) => g.game_id === sel);
  const nLabeled = Object.keys(texts).filter((k) => isLabeled(labels[k])).length;

  return (
    <div className="h-screen flex flex-col">
      <header className="flex items-center gap-4 px-4 py-2 bg-slate-900 text-white">
        <h1 className="font-semibold">Toxicity pilot</h1>
        {(["review", "summary"] as const).map((v) => (
          <button key={v} onClick={() => setView(v)} className={`text-sm px-2 py-0.5 rounded ${view === v ? "bg-white text-slate-900" : "text-slate-300"}`}>{v}</button>
        ))}
        <label className="text-sm flex items-center gap-1 ml-4">
          <input type="checkbox" checked={showModels} onChange={(e) => setShowModels(e.target.checked)} /> show model output (m)
        </label>
        <span className="text-sm text-slate-300">{nLabeled}/{Object.keys(texts).length} labeled</span>
        <span className="text-sm text-slate-400 flex items-center gap-1 flex-wrap">runs:
          {allRuns.length ? allRuns.map((r) => (
            <button key={r} title={hiddenRuns.includes(r) ? "show this run" : "hide this run"}
              onClick={() => setHiddenRuns((h) => (h.includes(r) ? h.filter((x) => x !== r) : [...h, r]))}
              className={`text-xs px-1.5 rounded border ${hiddenRuns.includes(r) ? "border-slate-600 text-slate-500 line-through" : "border-slate-400 text-white"}`}>
              {runShort(r)}={r}
            </button>
          )) : "none yet"}
        </span>
        <button onClick={reload} className="text-xs text-slate-300 underline">reload results</button>
        {saveErr && <span className="text-sm text-red-300">label save failed: {saveErr}</span>}
        <label className="text-sm flex items-center gap-1 ml-auto shrink-0" title="toggle dark mode (d)">
          <input type="checkbox" checked={dark} onChange={(e) => { setDark(e.target.checked); savePref("tox.dark", e.target.checked); }} /> dark (d)
        </label>
      </header>
      <div className="flex flex-1 min-h-0">
        <aside className="themed w-80 shrink-0 border-r bg-white flex flex-col min-h-0">
          <div className="p-2 border-b space-y-1">
            <input value={q} onChange={(e) => setQ(e.target.value)} placeholder="filter: tier, queue, champion, why…" className="w-full text-sm border rounded px-2 py-1" />
            <div className="flex items-center gap-2 text-xs">
              <select value={sort} onChange={(e) => setSort(e.target.value as Sort)} className="border rounded px-1 py-0.5">
                <option value="order">sample order</option><option value="chat">most chat</option><option value="toxic">most toxic</option>
                <option value="disagree">most disagreement</option><option value="tier">tier</option><option value="duration">longest</option>
              </select>
              <label><input type="checkbox" checked={onlyStopped} onChange={(e) => setOnlyStopped(e.target.checked)} /> stopped</label>
              <label><input type="checkbox" checked={onlyUnlabeled} onChange={(e) => setOnlyUnlabeled(e.target.checked)} /> unlabeled</label>
              <span className="ml-auto text-slate-400">{shown.length}</span>
            </div>
          </div>
          <div className="overflow-y-auto flex-1">
            {shown.map((g) => <GameRow key={g.game_id} g={g} c={counts[g.game_id]} runs={runs} showModels={showModels}
              selected={g.game_id === sel} onClick={() => { setSel(g.game_id); setFocusSeq(null); setView("review"); }} />)}
          </div>
        </aside>
        <main className="themed flex-1 min-w-0">
          {view === "review" && game && (
            <GameView game={game} events={events[game.game_id]} runs={runs} results={results} labels={labels} showModels={showModels}
              focusSeq={focusSeq} setFocusSeq={setFocusSeq} setLabel={setLabel} nextGame={nextGame} toggleModels={() => setShowModels((s) => !s)} />
          )}
          {view === "summary" && (
            <Summary games={games} runs={runs} results={results} labels={labels} ledger={ledger} texts={texts} jump={jump} />
          )}
        </main>
      </div>
    </div>
  );
}

const TIER_CLS: Record<string, string> = {
  IRON: "bg-stone-300", BRONZE: "bg-amber-700 text-white", SILVER: "bg-slate-300", GOLD: "bg-yellow-400", PLATINUM: "bg-teal-300",
  EMERALD: "bg-emerald-500 text-white", DIAMOND: "bg-blue-500 text-white", "MASTER+": "bg-fuchsia-600 text-white",
};

function GameRow({ g, c, runs, showModels, selected, onClick }: {
  g: Game; c?: { lines: number; labeled: number; hand: number; run: Record<string, number>; err: number; disagree: number };
  runs: string[]; showModels: boolean; selected: boolean; onClick: () => void;
}) {
  const done = c && c.lines > 0 && c.labeled === c.lines;
  return (
    <button onClick={onClick} className={`w-full text-left px-2 py-1.5 border-b text-xs ${selected ? "bg-indigo-50 border-l-4 border-l-indigo-500" : "hover:bg-slate-50"}`}>
      <div className="flex items-center gap-1">
        <span className="text-slate-400 w-5">{g.order + 1}</span>
        <span className="font-medium text-sm truncate flex-1">{g.why}</span>
        {g.stars > 0 && <span className="px-1 rounded bg-slate-800 text-white" title="typed *** in chat">***</span>}
        {g.tracked_stopped && <span className="px-1 rounded bg-purple-600 text-white cursor-help"
          title={g.tracked.filter((t) => t.ends_session).map((t) => { const i = trackedInfo(t); return `P${t.pid} ${g.roster.find((r) => r.pid === t.pid)?.champion}: ${i.status}${i.detail ? `, ${i.detail}` : ""}`; }).join("\n") + "\n\n" + STOPPED_DEF}>stopped</span>}
      </div>
      <div className="flex items-center gap-1 mt-0.5 pl-5">
        <span className={`px-1 rounded ${TIER_CLS[g.med_tier ?? ""] ?? "bg-slate-200"}`}>{g.med_tier ?? "—"}</span>
        <span>{g.queue}</span>
        <span className="mono">{mmss(g.duration_s)}</span>
        <span className={g.winner === "blue" ? "text-sky-700 font-semibold" : "text-rose-700 font-semibold"}>{g.winner}</span>
        <span className="mono"><span className="text-sky-700">{g.kills.blue}</span>–<span className="text-rose-700">{g.kills.red}</span></span>
        <span className="text-slate-500" title="towers destroyed blue–red">T{g.towers.blue}–{g.towers.red}</span>
        <span className={g.ended_by === "nexus" ? "text-slate-400" : "text-amber-700"}>{g.ended_by === "surrender" ? "ff" : g.ended_by === "early_surrender" ? "early ff" : "nexus"}</span>
      </div>
      <div className="flex flex-wrap items-center gap-x-1.5 mt-0.5 pl-5 whitespace-nowrap">
        <span title="typed all-chat lines">💬 {g.chat_lines}</span>
        {showModels && runs.map((r) => <span key={r} title={`${r}: toxic lines`} className={c?.run[r] ? "text-red-700 font-semibold" : "text-slate-400"}>{runShort(r)} {c?.run[r] ?? 0}</span>)}
        <span title="hand-labeled toxic / labeled" className={c?.hand ? "text-red-700 font-semibold" : "text-slate-500"}>✋ {c?.hand ?? 0}</span>
        {c && c.lines > 0 && <span className={done ? "text-emerald-600" : "text-slate-400"}>{c.labeled}/{c.lines}</span>}
        {g.mutes > 0 && <span className="text-purple-700" title="total times players were muted">🔇{g.mutes}</span>}
        {g.afk > 0 && <span className="text-red-700 font-semibold" title="AFK or leaver flagged">AFK</span>}
        {g.disconnects > 0 && <span className="text-slate-500" title="mid-game disconnects">dc{g.disconnects}</span>}
        {showModels && c && c.err > 0 && <span className="text-purple-700">err {c.err}</span>}
      </div>
    </button>
  );
}

