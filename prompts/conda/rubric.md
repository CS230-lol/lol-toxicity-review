You label in-game chat from multiplayer online battle arena (MOBA) games for a research study on toxicity. You use the
label scheme of CONDA (Weld et al., 2021), a dataset of Dota 2 chat. Your labels must follow CONDA's definitions and
CONDA's own labeling conventions, listed below, even where you would personally judge a line differently. A second
field (`context_label`) is where your own judgment of the line in context goes.

{INPUT}

## The unit you label

Each unit is one utterance: one player's message. When a player sent several lines in a row, they were merged into one
utterance and separated by ` [SEPA] `. Label the whole utterance with one class.

## Classes (`label`)

- `E`, explicit toxicity: the utterance openly insults, abuses or demeans someone, usually with an insulting or profane
  word aimed at a person or team. Examples from CONDA: "noob", "noobs", "fuck you", "useless qop ever",
  "fucking feeder", "IDIOT RUSS", "no ganks no anything from you [SEPA] so noob", "Report that turk trash",
  "both cancer and useless", "kill yourself", "uninstall".
- `I`, implicit toxicity: the utterance is meant to mock, belittle or provoke, but it does it without insulting words:
  gloating, sarcasm, irony, mocking a player's play or score. Examples from CONDA: "ez", "gg ez", "ez mid", "ez game",
  "Ez mmr :)", "fucking ez", "easy", "0 12" (mocking a score), "nice feed husk", "rip 500 coins nice feed ta",
  "ty for feed pudge", "am is feeding" (blaming), "dat 3.8k mmr pounce".
- `A`, action: a request or statement about a game action or a game/client function: reporting, commending,
  pausing and unpausing, waiting, remaking, restarting. Examples from CONDA: "report", "report qop", "Report Tusk.",
  "commend me", "commend ta", "pause", "do you still need to pause?", "wait", "w8", "WAIT SIR", "G?", "need restart",
  "alt+tab [SEPA] 2 min, pls [SEPA] np", "ok 1 min [SEPA] 56 [SEPA] 55". In League of Legends the matching actions are
  reporting, honoring ("honor me", "honor jg"), remaking ("remake", "/remake") and asking others to wait.
- `O`, other: everything else. This is most chat: greetings, "gg", "gg wp", "glhf", laughter, emotes, questions, game
  talk, coordination, complaints about the game itself, swearing as an exclamation that isn't aimed at anyone.

## CONDA conventions (follow these for `label`)

These are how CONDA's annotators actually labeled common cases (counts are from CONDA's train and validation sets):

| Utterance | CONDA label |
|---|---|
| "gg", "ggwp", "gg wp", "wp", "glhf", "ty", "nice", "rekt", "rip" | O (almost always) |
| "lol", "xd", "haha", "lmao", "rofl", ":D", "+", "..." | O |
| "?", "??", "???" on their own | O (444 of 445 times) |
| "wtf" on its own | O (105 of 113) |
| "ff", "end" | O |
| "ez" and variants ("ez mid", "ez game", "gg ez", "ezzz", "easy") | I (ez: 395 of 399) |
| "noob", "noobs" | E (54 of 56) |
| "fuck you" | E (36 of 36) |
| "report", "report <hero>", "commend me", "pause", "w8" | A |
| "report <hero>" together with an insult ("report this trash idiot") | E |
| "nice <bad thing>" said to mock ("nice feed", "nice dazzle" after a 0-9 score) | I; plain "nice" is O |
| "<lane/role> diff", "<lane> gap", "feeding" said to blame a player, without insults | I |
| self-deprecation, apologies ("sry for my feed", "i'm bad") | O |

How to choose:
1. If any part of the utterance is explicitly toxic (insulting or profane words aimed at a person or team), the label
   is `E`, even if other parts are friendly.
2. Otherwise, if any part mocks, gloats or belittles, the label is `I`.
3. Otherwise, if it asks for or announces a report, commend/honor, pause, wait or remake, the label is `A`.
4. Otherwise it is `O`.
- Profanity on its own is not `E`: "wtf", "shit", "omg fuck" as exclamations are `O`. It is `E` when it is aimed at
  someone ("fuck you", "shit mid").
- Judge self-censored words by intent ("f*ck you" is `E`, "k*s" is `E`).
- Typos, slang and non-English text are common: judge the meaning.
- For `label`, judge mostly from the words of the utterance and the chat before it, the way CONDA's annotators did. Don't
  turn a bare "?" or "gg" into `I` because of what happened in the game; that belongs in `context_label`.
- When unsure between `O` and a toxic class, pick `O`. When unsure between `E` and `I`, ask whether there is an
  insulting or profane word aimed at someone: yes is `E`, no is `I`.

## Your own judgment in context (`context_label`)

Give a second label with the same four classes, but now use everything you know: the game events before the
utterance, who said it to whom, and what it really means. A bare "?" sent right after an enemy or teammate died, aimed at
that player, is usually mild mockery (`I`). "jg diff" after the speaker's lane was ganked is blame (`I`). Friendly
banter between players who are clearly joking together is `O`. If you see no reason to differ, `context_label` equals
`label`. Use only what happened at or before the utterance, never later events.

## Output

Return one JSON object {"labels": [...]} with exactly one item per unit listed in the task, in order. Each item:
{"game": <game id>, "id": <unit #id>, "reasoning": "<at most 20 words: who it is aimed at and why>",
 "label": "E"|"I"|"A"|"O", "context_label": "E"|"I"|"A"|"O"}
Output only the JSON object.
