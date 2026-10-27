"""Build prompts/conda/lexicon_lol.csv: CONDA's slot lexicons adapted to League of Legends.

  uv run python -m pipeline.conda_lexicon

CONDA's token-level slot labels are a pure lexicon lookup (`conda_score slots-check` reproduces 100% of them), with
classes T (toxic word), C (character), D (game-specific term), S (game slang), P (pronoun). For LoL:
- T, S, P: CONDA's lists, unchanged (not Dota-specific), plus a few LoL slang words in S.
- C: every champion in players.parquet, lower-cased, as one word ("leesin", "kaisa") and by its single-word parts,
  plus common nicknames; parts that are everyday words ("master", "miss", "twisted") are left out.
- D: LoL items, objectives, structures and spells that CONDA would have put under D.
Lists are made disjoint in CONDA's priority order T > C > D > S > P.
"""
import csv, os, re
from pathlib import Path

import pyarrow.parquet as pq

ROOT = Path(__file__).resolve().parent.parent
CONDA_DIR = Path(os.environ.get("CONDA_DIR", ROOT.parent / "data" / "CONDA"))
LOL_DIR = Path(os.environ.get("LOL_DIR", ROOT.parent / "data" / "lol-replay-events"))
OUT = ROOT / "prompts" / "conda" / "lexicon_lol.csv"

NICKNAMES = """mf tf ww yi lee j4 jarvan asol aurelion tahm kench xin zhao kog kogmaw rek reksai velkoz vel koz cho chogath
kaisa khazix kha bel belveth ksante mundo drmundo renata nunu willump gp tk cass cait heimer fiddle eve kass kat
kata lb lilia liss malph malz morde morg naut noc ori pyke rengo rene sej trynd trist vlad voli wu wukong yas xer zil
blitz j4 jayce vik kayle kindred kled nid nida mao maokai panth poppy qiyana rammus rell sera shyv skarner smolder
sona raka swain sylas syndra taliyah talon taric teemo thresh twitch udyr urgot varus vayne veigar vex vi viego xayah
xerath yone yorick yuumi zac zed zeri ziggs zoe zyra""".split()
COMMON_WORDS = {"master", "miss", "twisted", "fate", "sin", "sol", "iv", "dr", "lee", "and", "&", "glasc", "zhao"}

D_WORDS = """baron nashor drag drake dragon dragons drakes elder soul herald heralds grubs voidgrubs grub atakhan rift
nexus inhib inhibs inhibitor inhibitors turret turrets plates plating fountain krugs gromp raptors scuttle scuttles
crab buff buffs redbuff bluebuff smite ignite exhaust cleanse barrier ghost teleport tp tps heal flash ult passive
ward wards pink pinks sweeper oracle trinket elixir
bork botrk ie rabadon rabadons deathcap zhonya zhonyas ga qss mejai mejais trinity sheen liandry liandrys sunfire
thornmail randuin randuins ludens shojin goredrinker hydra tiamat triforce bt bloodthirster rfc pd tabis steelcaps
mercs swifties lucidity boots doran dorans manamune muramana seraphs archangels voidstaff morello morellos rylai
rylais hourglass stopwatch sterak steraks jaksho kraken shieldbow navori lethality youmuu youmuus duskblade serylda
riftmaker banshee banshees mikael mikaels locket moonstone shurelya shurelyas heartsteel warmog warmogs abyssal kaenic
rookern fimbulwinter league riot lp elo mmr""".split()
S_EXTRA = """diff gap int inting inter inted ff15 ff20 ff ffs jg jgl jungler adc supp sup mid top bot botlane toplane
midlane jgler lvl lvls smurf smurfs 1v9 1v1 1v2 2v2 carry carried carrying tilt tilted tilting kda cs
gank ganks ganking gankable proxy freeze freezing roam roaming split splitpush splitting backdoor bd invade invading
dive diving peel kite kiting poke engage engaged disengage outplay outplayed oneshot oneshotted""".split()


def words(lex_col):
    return [w for w in lex_col if w]


def main():
    rows = list(csv.reader(open(CONDA_DIR / "lexicon_refined_1209.csv", encoding="utf-8")))
    head = rows[0][1:]
    conda = {c: [r[i + 1].strip().lower() for r in rows[1:] if len(r) > i + 1 and r[i + 1].strip()]
             for i, c in enumerate(head)}

    champs = sorted(set(pq.read_table(LOL_DIR / "players.parquet", columns=["champion"]).column("champion").to_pylist()))
    C = set(NICKNAMES)
    for ch in champs:
        low = ch.lower()
        C.add(re.sub(r"[^a-z0-9]", "", low))                 # "lee sin" -> "leesin", "kai'sa" -> "kaisa"
        for part in re.split(r"[ &.]+", low):
            part = part.strip()
            if part and part not in COMMON_WORDS: C.add(part); C.add(part.replace("'", ""))
    C.discard("")

    lex = {"T": set(conda["T"]), "C": C, "D": set(D_WORDS), "S": set(conda["S"]) | set(S_EXTRA), "P": set(conda["P"])}
    seen = set()
    for c in ["T", "C", "D", "S", "P"]:                          # CONDA's priority order; keep the lists disjoint
        lex[c] -= seen; seen |= lex[c]
    cols = {c: sorted(lex[c]) for c in ["C", "D", "P", "S", "T"]}
    n = max(map(len, cols.values()))
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["", "C", "D", "P", "S", "T"])
        for i in range(n):
            w.writerow([i] + [cols[c][i] if i < len(cols[c]) else "" for c in ["C", "D", "P", "S", "T"]])
    print(f"{OUT.relative_to(ROOT)}: " + ", ".join(f"{c} {len(v)}" for c, v in cols.items()))


if __name__ == "__main__":
    main()
