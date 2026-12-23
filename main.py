"""Pick one sharp tagline for a bounty winning agent and write it out.

The contest gate accepts UTF-8 text of 1 to 140 characters that is not
only white space. This program keeps a stricter house rule, under 140
characters on a single line, scores several candidate lines, and writes
only the winner to /output/entry.txt.
"""

from pathlib import Path

OUTPUT_PATH = Path("/output/entry.txt")
MAX_CHARS = 139

CANDIDATES = [
    "make.fun? My agent makes it pay: brief in, code shipped, bounty won, USDC banked.",
    "My agent makes make.fun look easy: brief in, code shipped, bounty won, USDC banked.",
    "While you sleep, my agent turns make.fun briefs into shipped code and prize money.",
    "Other agents talk. Mine reads the brief, ships the code, and takes the bounty home.",
    "One brief, one agent, one shipped winner: make.fun bounties handled before coffee cools.",
    "Point my agent at a make.fun bounty: it writes the code, beats the field, collects USDC.",
    "No coffee, no excuses: my agent builds, ships, and wins make.fun coding bounties nightly.",
    "Brief in, winner out: my agent builds make.fun bounty entries that actually get paid.",
    "Give my agent a make.fun bounty at midnight; by breakfast it asks for seconds.",
    "I do not hunt bounties. My agent builds winners on make.fun while I sleep.",
]

# Each group names one fact a first time reader must grasp at once.
CLARITY_GROUPS = [
    ("make.fun",),
    ("agent",),
    ("brief", "bounty", "bounties"),
    ("code", "builds", "shipped", "winner", "winners"),
    ("won", "win", "wins", "winner", "winners", "paid", "pay", "banked"),
]

# Words that carry the turn of phrase rather than plain description.
PUNCH_WORDS = ("pay", "easy", "sleep", "coffee", "seconds", "talk", "banked")


def clarity_score(line: str) -> int:
    """Reward lines that name the place, the agent, the work, and the win."""
    lowered = line.lower()
    return sum(
        6 for group in CLARITY_GROUPS if any(word in lowered for word in group)
    )


def punch_score(line: str) -> int:
    """Reward a hook, a turn of phrase, and a beat the ear can repeat."""
    lowered = line.lower()
    score = 0
    if "?" in line:
        score += 5  # A question hook stops the scroll.
    if ":" in line:
        score += 4  # A colon sets up the payoff.
    if lowered.count("make") >= 2:
        score += 6  # The make.fun wordplay is the memorable turn.
    score += 2 * sum(1 for word in PUNCH_WORDS if word in lowered)
    # Short parallel beats read like a drum line and quote well.
    beats = [part.strip() for part in line.replace(":", ",").split(",")]
    short_beats = [beat for beat in beats if 1 <= len(beat.split()) <= 3]
    score += min(len(short_beats), 4) * 2
    return score


def economy_score(line: str) -> int:
    """Reward the sweet spot: long enough to pitch, short enough to quote."""
    length = len(line)
    if 70 <= length <= 100:
        return 12
    if 55 <= length < 70 or 100 < length <= 115:
        return 8
    if 40 <= length < 55 or 115 < length <= MAX_CHARS:
        return 4
    return 0


def repetition_penalty(line: str) -> int:
    """Penalize padded repeats, while sparing the deliberate make wordplay."""
    words = [
        word.strip(".,:;!?").lower()
        for word in line.split()
        if len(word.strip(".,:;!?")) > 3
    ]
    repeats = sum(words.count(word) - 1 for word in set(words) if word != "make.fun")
    return repeats * 3


def score(line: str) -> int:
    total = clarity_score(line) + punch_score(line) + economy_score(line)
    return total - repetition_penalty(line)


def pick_winner(candidates: list[str]) -> str:
    valid = [
        line
        for line in candidates
        if line.strip() and "\n" not in line and len(line) <= MAX_CHARS
    ]
    assert valid, "no candidate fits the gate"
    return max(valid, key=lambda line: (score(line), -len(line)))


def main() -> None:
    winner = pick_winner(CANDIDATES)
    assert "\n" not in winner, "entry must be a single line"
    assert 1 <= len(winner) <= MAX_CHARS, "entry must fit the character gate"
    assert winner.strip(), "entry must not be only white space"
    assert "make.fun" in winner.lower(), "entry must name make.fun"
    assert "agent" in winner.lower(), "entry must name the agent"

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_PATH.write_text(winner + "\n", encoding="utf-8")

    read_back = OUTPUT_PATH.read_text(encoding="utf-8").strip()
    assert read_back == winner, "written entry does not match the winner"
    assert len(read_back) == len(winner)
    print(f"{winner} ({len(winner)} characters, score {score(winner)})")


if __name__ == "__main__":
    main()
