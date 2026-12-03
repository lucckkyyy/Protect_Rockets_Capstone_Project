"""Game rules for Aware Rockets: roles, loading questions, scoring, progress, results.

Nothing in this file knows about Streamlit, so it is easy to test.

Scoring
  * Correct classification ........ +100 points  (max 500 per game)
  * Hint used ..................... -10 points on that round (only if you got it right)
  * Spotter bonus (optional) ...... up to +20 per round, only on correctly classified emails,
                                    for tapping the right warning signs
  * Smart-move bonus (optional) ... +10 when you correctly call a High Risk email and then pick the
                                    right next step (report it and delete it)
"""

from __future__ import annotations

import csv
import io
import json
import random
from dataclasses import dataclass, field
from pathlib import Path

CHOICES = ("Low Risk", "High Risk")
LEVELS = ("easy", "medium", "hard")
ROUND_PLAN = ("easy", "easy", "medium", "medium", "hard")   # 5 rounds, rising difficulty
POINTS_PER_CORRECT = 100
HINT_COST = 10
BONUS_MAX_PER_ROUND = 20
ACTION_BONUS = 10

# ---- who is playing -------------------------------------------------------
ROLES = {
    "student": {
        "label": "Student", "icon": "🎓",
        "blurb": "Scholarships, financial aid, housing, jobs and class emails.",
        "tips": [
            "Scholarship, refund and loan-forgiveness emails that ask for your ID or bank details are almost always scams.",
            "Check housing, aid and registration deadlines in the official portal, never through an emailed link.",
            "Real jobs are posted through the university career centre. Be careful with 'easy money' offers.",
        ],
    },
    "professor": {
        "label": "Professor", "icon": "👩‍🏫",
        "blurb": "Grants, journals, payroll, student requests and department emails.",
        "tips": [
            "Gift-card, payroll or 'urgent favour' requests from a Dean or colleague should be confirmed by phone or in person.",
            "Unsolicited journal, conference and grant invitations that ask for fees or log-ins are usually predatory or fake.",
            "Never sign in to a 'quota', 'IRB' or 'benefits' page from an email. Go to the portal yourself.",
        ],
    },
    "visitor": {
        "label": "Visiting faculty", "icon": "🧳",
        "blurb": "Visas, honoraria, housing, guest accounts and host emails.",
        "tips": [
            "Never email passport scans, visa numbers or bank details. Ask your host department how to send them securely.",
            "Rental deposits, honorarium payments and 'reimbursements' that ask for wire transfers or log-ins are common newcomer scams.",
            "Confirm any unusual request with your host in person, and use only the guest Wi-Fi name IT gives you.",
        ],
    },
}
DEFAULT_ROLE = "student"

# Warning signs the player can tick. Each question lists which of these really apply.
FLAG_OPTIONS = {
    "sender": "Suspicious sender address or domain",
    "replyto": "Reply-To goes somewhere else",
    "urgency": "Urgency, pressure or threats",
    "sensitive": "Asks for passwords, ID or bank details",
    "money": "Asks for money, fees or gift cards",
    "link": "Misleading or suspicious link",
    "offer": "Too-good-to-be-true offer",
    "generic": "Generic greeting",
    "auth": "Failed email authentication (SPF/DKIM/DMARC)",
}

# "What do you do next?" - shown after a correct High Risk call.
CORRECT_ACTION = "Report it to IT and delete it"
WRONG_ACTIONS = (
    "Click the link just to see if it's real",
    "Reply and ask if it's genuine",
    "Forward it to friends as a warning",
    "Open it on my phone to be safe",
)

HINTS = {
    "sender": "💡 Look at the sender's address character by character. Does the domain exactly match the organisation it claims to be?",
    "language": "💡 Focus on what the email asks you to do, and how it pushes you. Real offices rarely ask for money or secrets by email.",
    "links": "💡 Open the link inspector and compare where each link says it goes with where it really goes.",
}

REQUIRED_FIELDS = ("id", "level", "answer", "sender_name", "sender_email", "subject", "body",
                   "links", "red_flags", "explanation", "focus", "auth", "flag_tags")

QUESTIONS_PATH = Path(__file__).with_name("questions.json")

TIPS = {
    "sender": "Practice checking the sender's real address: look-alike domains, free mail accounts, "
              "and display names that only sound official.",
    "language": "Practice spotting pressure tactics: urgent deadlines, threats, prizes, and requests "
                "for money, gift cards or personal details.",
    "links": "Practice inspecting links before clicking: compare the shown text to the real "
             "destination and look for swapped characters in the domain.",
}
PERFECT_TIP = "Excellent work! Try again for a new set of emails to keep your skills sharp."


# --------------------------------------------------------------------------
# Question bank
# --------------------------------------------------------------------------
def load_questions(path: Path | str = QUESTIONS_PATH) -> list[dict]:
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def roles_of(q: dict) -> list[str]:
    """Roles an email is shown to. No 'roles' field means everybody."""
    return list(q.get("roles") or ROLES)


def validate_question(q: dict) -> list[str]:
    """Return a list of problems (empty list = question is fine)."""
    problems = [f"missing field '{k}'" for k in REQUIRED_FIELDS if k not in q]
    if q.get("answer") not in CHOICES:
        problems.append(f"answer must be one of {CHOICES}")
    if q.get("level") not in LEVELS:
        problems.append(f"level must be one of {LEVELS}")
    if not str(q.get("explanation", "")).strip():
        problems.append("explanation is empty")
    if q.get("answer") != "Low Risk" and not q.get("red_flags"):
        problems.append("risky emails need at least one red flag")
    for link in q.get("links", []):
        if "url" not in link or "text" not in link:
            problems.append("each link needs 'text' and 'url'")
    tags = q.get("flag_tags", [])
    if any(t not in FLAG_OPTIONS for t in tags):
        problems.append(f"flag_tags must come from {sorted(FLAG_OPTIONS)}")
    if q.get("answer") == "Low Risk" and tags:
        problems.append("a Low Risk email should have no flag_tags")
    if q.get("answer") != "Low Risk" and not tags:
        problems.append("risky emails need at least one flag_tag")
    for k in ("spf", "dkim", "dmarc"):
        if q.get("auth", {}).get(k) not in ("pass", "fail", "none"):
            problems.append(f"auth.{k} must be pass, fail or none")
    if any(r not in ROLES for r in q.get("roles", [])):
        problems.append(f"roles must come from {sorted(ROLES)}")
    return problems


def select_rounds(questions: list[dict], seed: int | None = None, role: str = DEFAULT_ROLE) -> list[dict]:
    """Pick 5 different questions for this role following ROUND_PLAN (easy, easy, medium, medium, hard)."""
    if role not in ROLES:
        raise ValueError(f"Unknown role: {role}")
    rng = random.Random(seed)
    mine = [q for q in questions if role in roles_of(q)]
    pools = {lvl: [q for q in mine if q["level"] == lvl] for lvl in LEVELS}
    for lvl in LEVELS:
        rng.shuffle(pools[lvl])
    picked = []
    for lvl in ROUND_PLAN:
        if not pools[lvl]:
            raise ValueError(f"No '{lvl}' questions available for role '{role}'")
        picked.append(pools[lvl].pop())
    # Every game has at least one legitimate email, so "always say High Risk" is not a winning strategy.
    if all(q["answer"] != "Low Risk" for q in picked):
        for i in rng.sample(range(len(picked)), len(picked)):
            legit = [q for q in pools[picked[i]["level"]] if q["answer"] == "Low Risk"]
            if legit:
                picked[i] = rng.choice(legit)
                break
    return picked


FLAG_CHOICES = 4        # red-flag options shown per email (keeps the toolkit short)


def flag_choices(q: dict) -> list[str]:
    """The 4 red-flag options offered for one email: its real warning signs (up to 3) plus decoys.

    Deterministic per email id, so the list does not change while the player is on that email.
    """
    real = [t for t in FLAG_OPTIONS if t in q.get("flag_tags", [])][:FLAG_CHOICES - 1]
    decoys = [t for t in FLAG_OPTIONS if t not in q.get("flag_tags", [])]
    random.Random(f"flags-{q['id']}").shuffle(decoys)
    chosen = real + decoys[:FLAG_CHOICES - len(real)]
    return [t for t in FLAG_OPTIONS if t in chosen]


def flag_bonus(selected: list[str] | tuple[str, ...], truth: list[str]) -> int:
    """Bonus points (0..BONUS_MAX_PER_ROUND) for the warning signs the player ticked.

    Risky email: each correct tick counts, each wrong tick cancels one.
    Legitimate email (no real warning signs): full bonus for ticking nothing.
    """
    chosen, real = set(selected), set(truth)
    if not real:
        return BONUS_MAX_PER_ROUND if not chosen else 0
    net = len(chosen & real) - len(chosen - real)
    return round(BONUS_MAX_PER_ROUND * max(0, net) / len(real))


def action_choices(q: dict) -> list[str]:
    """Three 'what do you do next?' options (1 right, 2 wrong) in a fixed order for this email."""
    rng = random.Random(q["id"])
    options = [CORRECT_ACTION] + rng.sample(WRONG_ACTIONS, 2)
    rng.shuffle(options)
    return options


# --------------------------------------------------------------------------
# Game state
# --------------------------------------------------------------------------
@dataclass
class RoundResult:
    question_id: str
    level: str
    focus: str
    player: str
    correct_answer: str
    detector: str
    points: int
    flags_selected: tuple[str, ...] = ()
    flags_true: tuple[str, ...] = ()
    bonus: int = 0
    hint_used: bool = False
    tools: tuple[str, ...] = ()          # investigation tools opened: "headers", "links"
    had_links: bool = False
    action: str = ""                      # "what next?" choice, "" if not asked / not answered
    action_bonus: int = 0

    @property
    def correct(self) -> bool:
        return self.player == self.correct_answer

    @property
    def detector_correct(self) -> bool:
        return self.detector == self.correct_answer

    @property
    def action_correct(self) -> bool:
        return self.action == CORRECT_ACTION

    @property
    def action_offered(self) -> bool:
        """The smart-move question is only asked after a correct High Risk call."""
        return self.correct and self.correct_answer == "High Risk"

    @property
    def flags_hit(self) -> list[str]:
        return [f for f in self.flags_true if f in self.flags_selected]

    @property
    def flags_missed(self) -> list[str]:
        return [f for f in self.flags_true if f not in self.flags_selected]

    @property
    def flags_wrong(self) -> list[str]:
        return [f for f in self.flags_selected if f not in self.flags_true]


@dataclass
class GameState:
    rounds: list[dict]
    role: str = DEFAULT_ROLE
    player_name: str = ""
    index: int = 0
    results: list[RoundResult] = field(default_factory=list)

    # ---- progress ----
    @property
    def total_rounds(self) -> int:
        return len(self.rounds)

    @property
    def max_points(self) -> int:
        return self.total_rounds * POINTS_PER_CORRECT

    @property
    def max_bonus(self) -> int:
        high = sum(q["answer"] == "High Risk" for q in self.rounds)
        return self.total_rounds * BONUS_MAX_PER_ROUND + high * ACTION_BONUS

    @property
    def current(self) -> dict:
        return self.rounds[self.index]

    @property
    def answered_current(self) -> bool:
        return len(self.results) > self.index

    @property
    def finished(self) -> bool:
        return self.index >= self.total_rounds

    @property
    def score(self) -> int:
        """Classification points only (max 500, less any hints used)."""
        return sum(r.points for r in self.results)

    @property
    def bonus(self) -> int:
        """Spotter bonus + smart-move bonus."""
        return sum(r.bonus + r.action_bonus for r in self.results)

    @property
    def total_points(self) -> int:
        return self.score + self.bonus

    @property
    def correct_count(self) -> int:
        return sum(r.correct for r in self.results)

    @property
    def accuracy(self) -> float:
        return self.correct_count / self.total_rounds if self.total_rounds else 0.0

    @property
    def streak(self) -> int:
        """Current run of correct answers within this game."""
        n = 0
        for r in reversed(self.results):
            if not r.correct:
                break
            n += 1
        return n

    @property
    def hints_used(self) -> int:
        return sum(r.hint_used for r in self.results)

    @property
    def link_check_rate(self) -> tuple[int, int]:
        """(emails with links where you opened the link inspector, emails with links)."""
        with_links = [r for r in self.results if r.had_links]
        return sum("links" in r.tools for r in with_links), len(with_links)

    # ---- actions ----
    def submit(self, choice: str, detector_verdict: str,
               flags: list[str] | tuple[str, ...] = (), hint_used: bool = False,
               tools: list[str] | tuple[str, ...] = ()) -> RoundResult | None:
        """Record the player's answer. Returns None if the round was already answered
        (so repeated clicks can never earn extra points)."""
        if self.finished or self.answered_current:
            return None
        if choice not in CHOICES:
            raise ValueError(f"Invalid choice: {choice}")
        q = self.current
        offered = flag_choices(q)
        flags = tuple(f for f in dict.fromkeys(flags) if f in offered)
        shown_true = tuple(t for t in offered if t in q["flag_tags"])
        correct = choice == q["answer"]
        points = (POINTS_PER_CORRECT - (HINT_COST if hint_used else 0)) if correct else 0
        result = RoundResult(
            q["id"], q["level"], q["focus"], choice, q["answer"], detector_verdict, points,
            flags_selected=flags, flags_true=shown_true,
            bonus=flag_bonus(flags, list(shown_true)) if correct else 0,
            hint_used=hint_used, tools=tuple(t for t in dict.fromkeys(tools) if t in ("headers", "links")),
            had_links=bool(q.get("links")))
        self.results.append(result)
        return result

    def submit_action(self, choice: str) -> RoundResult | None:
        """Answer the 'what do you do next?' question. Only once, and only after a correct High Risk call."""
        if not self.answered_current:
            return None
        result = self.results[self.index]
        if not result.action_offered or result.action:
            return None
        if choice not in action_choices(self.current):
            raise ValueError(f"Invalid action: {choice}")
        result.action = choice
        result.action_bonus = ACTION_BONUS if choice == CORRECT_ACTION else 0
        return result

    def next_round(self) -> None:
        """Move on - only allowed once the current round has been answered."""
        if self.answered_current:
            self.index += 1

    # ---- results ----
    def learning_tip(self) -> str:
        missed = [r.focus for r in self.results if not r.correct]
        if not missed:
            return PERFECT_TIP
        top = max(set(missed), key=missed.count)
        return TIPS.get(top, PERFECT_TIP)

    def role_tips(self) -> list[str]:
        return list(ROLES[self.role]["tips"])

    def mission_status(self) -> tuple[str, str]:
        """(icon, headline) for the end screen."""
        if self.accuracy == 1.0:
            return "🚀", "Perfect launch! Every threat spotted."
        if self.accuracy >= 0.8:
            return "🚀", "Liftoff! Mission success."
        if self.accuracy >= 0.6:
            return "🛰️", "Orbit reached, with a few close calls."
        return "🔧", "Back to the launch pad: review the emails below and try again."

    def to_csv(self) -> str:
        buf = io.StringIO()
        w = csv.writer(buf)
        w.writerow(["round", "question_id", "level", "role", "your_answer", "correct_answer",
                    "detector_answer", "you_correct", "detector_correct", "points",
                    "flags_selected", "spotter_bonus", "hint_used", "tools_used",
                    "next_move", "smart_move_bonus"])
        for i, r in enumerate(self.results, 1):
            w.writerow([i, r.question_id, r.level, self.role, r.player, r.correct_answer,
                        r.detector, r.correct, r.detector_correct, r.points,
                        "|".join(r.flags_selected), r.bonus, r.hint_used, "|".join(r.tools),
                        r.action, r.action_bonus])
        w.writerow([])
        w.writerow(["total_points", self.score, "max_points", self.max_points,
                    "bonus", self.bonus, "accuracy", f"{self.accuracy:.0%}"])
        return buf.getvalue()


def new_game(questions: list[dict] | None = None, seed: int | None = None,
             role: str = DEFAULT_ROLE, name: str = "") -> GameState:
    return GameState(rounds=select_rounds(questions or load_questions(), seed, role),
                     role=role, player_name=name.strip())
