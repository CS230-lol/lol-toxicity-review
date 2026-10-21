export type Team = "blue" | "red";

export interface RosterRow {
  pid: number; team: Team; champion: string; position: string | null; tier: string | null; division: string | null;
  win: boolean; k: number; d: number; a: number; muted_by: number; muted_all: number; afk: boolean; leaver: boolean;
  disconnected_s: number;
}

export interface Game {
  game_id: number; order: number; why: string; queue_id: number; queue: string; duration_s: number; winner: Team;
  ended_by: string; med_tier: string | null; kills: Record<Team, number>; towers: Record<Team, number>;
  dragons: Record<Team, number>; barons: Record<Team, number>; chat_lines: number; stars: number; mutes: number;
  afk: number; disconnects: number; tracked: { pid: number; ends_session: boolean | null; gap_after_min: number | null }[];
  tracked_stopped: boolean; sample_tracked: string; roster: RosterRow[];
}

export interface GameEvent {
  seq: number; t: number; t_source: string; type: string; actor: number | null; target: number | null;
  team: Team | null; channel: string | null; text: string | null; line: string;
}

export interface Verdict {
  toxic: boolean; severity: number; target: string; category: string; conclusion: string;
}

export interface Usage { input: number; cache_write: number; cache_read: number; output: number; reasoning: number | null }

export interface Result {
  verdict: Verdict | null; reasoning: string; error: string | null; usage: Usage; cost_usd: number; latency_s: number;
}

/** run -> "game:seq" -> result */
export type Results = Record<string, Record<string, Result>>;

/** A note alone doesn't make a line labeled; `toxic` does. */
export interface Label { toxic?: boolean; severity?: number; note?: string; at?: string }
export interface FullLabel { toxic: boolean; severity: number; note?: string }
export const isLabeled = (l?: Label): l is Label & FullLabel => !!l && typeof l.toxic === "boolean";
export type Labels = Record<string, Label>;

export type LedgerTotals = Record<string, {
  calls: number; lines: number; errors: number; cost_usd: number; api_equiv_usd: number; input: number; cache_write: number; cache_read: number;
  output: number; reasoning: number; latency_s: number;
}>;

export const key = (gid: number, seq: number) => `${gid}:${seq}`;

/** Badge names. -cc runs are Claude Code subagents and chatgpt is pasted ChatGPT output; both use whole-game batch prompts. */
export const RUN_SHORT: Record<string, string> = {
  "claude-haiku": "H", "claude-sonnet": "S", "codex-luna-low": "L", "codex-luna-medium": "Lm",   // claude / codex CLI
  "haiku-cc": "Hs", "sonnet-cc": "Ss",                                                            // Claude Code subagents
  "haiku-low": "Hb", "luna-low": "Lb", "luna-medium": "Lbm",                                      // Bedrock API
  chatgpt: "G",
};
export const runShort = (r: string) => RUN_SHORT[r] ?? r;

export const TIER_ORDER = ["IRON", "BRONZE", "SILVER", "GOLD", "PLATINUM", "EMERALD", "DIAMOND", "MASTER+"];

/** Gap between a tracked player's game and their next one, readable: "7 min", "11.4 h", "1 d 2 h". */
export const fmtGap = (min: number | null) => {
  if (min === null) return null;
  if (min < 60) return `${Math.round(min)} min`;
  if (min < 24 * 60) return `${(min / 60).toFixed(1)} h`;
  const d = Math.floor(min / 1440), h = Math.round((min - d * 1440) / 60);
  return `${d} d ${h} h`;
};

export type Tracked = Game["tracked"][number];
/** Badge text and tooltip for a tracked player (from DS histories.parquet: ends_session, gap_after_min). */
export function trackedInfo(t: Tracked) {
  const gap = fmtGap(t.gap_after_min);
  const status = t.ends_session === null ? "unknown" : t.ends_session ? "stopped after" : "kept playing";
  const detail = gap ? `next game ${gap} later` : t.ends_session ? "no later game in their history" : "";
  return { status, detail, title: STOPPED_DEF + (gap ? `\nGap to next game: ${gap} (${Math.round(t.gap_after_min!)} min).` : "") };
}
export const STOPPED_DEF =
  "Stopped = this tracked player's session ended after this game: their next game in any queue started more than 45 min " +
  "after this one ended (or, if this was their latest game, they had been idle over 45 min when their history was fetched). " +
  "Kept playing = next game within 45 min. Unknown = latest game, fetched less than 45 min after it.";

export const mmss = (t: number) => {
  const s = Math.floor(t);
  return `${String(Math.floor(s / 60)).padStart(2, "0")}:${String(s % 60).padStart(2, "0")}`;
};
