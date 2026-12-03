"""'Did you know?' facts shown on the loading screen, 10 per role.

Kept qualitative on purpose (no statistics that can go out of date).
"""
from __future__ import annotations

import random

FACTS: dict[str, list[str]] = {
    "student": [
        "Scammers target what students are waiting for: scholarships, financial aid, housing and jobs. A message that offers exactly what you hoped for deserves an extra look.",
        "Real campus IT will never ask for your password by email, text or chat, however official the message looks.",
        "Fake job offers aimed at students often send a check and ask you to wire back the \"extra\". The check bounces days later, and the money you sent is gone.",
        "Rental and roommate scams ask for a deposit before you have seen the place. If you cannot tour it in person or on a live video call, do not pay.",
        "The text of a link can say one thing while the address behind it goes somewhere else. Hover over it (or long-press on a phone) before you tap.",
        "Real help with student aid is free. If someone asks for a fee, or for your FSA ID, to \"unlock\" forgiveness or a refund, stop.",
        "Lookalike addresses swap a few characters, like \"rn\" for \"m\" or a zero for the letter O. Read the sender's domain slowly, letter by letter.",
        "Phishing is not only email. It also arrives as texts, social media DMs and QR codes on posters that lead to fake login pages.",
        "Multi-factor authentication means a stolen password alone is not enough. But if you get an approval prompt you did not start, deny it.",
        "Urgency is a tool. \"Act in 24 hours or lose your account\" is written to make you skip thinking. A real office can wait while you check.",
    ],
    "professor": [
        "Your name, department, email and papers are public, so attackers use them to write personal-looking \"spear phishing\" emails to faculty.",
        "A classic scam: a message that looks like it is from your dean or chair, asking you to quietly buy gift cards. Real leaders do not make requests like that by email.",
        "Predatory journals and conferences flatter you by name and promise quick publication for a fee. Check a journal's reputation and indexing before you reply.",
        "An email from a real colleague's address can still be fraud if their account was hacked. For unusual requests, confirm through another channel, like a call or in person.",
        "Attackers email payroll or HR pretending to be you, asking to move your direct deposit. Pay changes should only go through the official HR portal.",
        "Fake \"shared document\" and e-signature links lead to look-alike university login pages. Go to the service directly instead of through the link.",
        "Faculty accounts are a prize because they can reach student records, grades and research files. One stolen login can expose a lot.",
        "Unexpected requests to review a manuscript, with a link or attachment you did not ask for, can be a lure. Check the editor and the journal first.",
        "In \"MFA fatigue\" attacks, criminals spam you with approval prompts hoping you tap Approve to make them stop. If you did not log in, deny and report it.",
        "A message that claims to be from a student and urgently asks you to change a grade or open an attachment should go through the official system, not your inbox.",
    ],
    "visitor": [
        "Visiting faculty are new to campus and do not yet know what real emails from IT, HR or the international office look like. Scammers count on that.",
        "Real immigration and visa offices do not demand payment by gift card, wire or crypto, and do not threaten arrest by email. Check with your host department or international office.",
        "Fake rental listings use lovely photos and ask for a deposit before you arrive. Verify housing through the university housing office or a live video tour.",
        "Your host department is your best fact-checker. If an email claims to be from the dean, finance or HR, ask your host, in person or on a number you already trust.",
        "Universities pay honoraria and reimbursements through official systems. A request to reply with your bank details, especially from a free-mail address, is a red flag.",
        "Messages saying your guest account or Wi-Fi access will be deleted unless you log in through a link are a classic trick. Go to the official portal yourself.",
        "Real university offices write from the university's own domain. A \"Dean's office\" writing from a free-mail address is pretending.",
        "Travellers are targeted with fake hotel and airline emails about a \"problem with your booking\". Check on the official app or website instead of the link.",
        "Urgent \"reply within 24 hours\" messages feel scarier when you are far from home. Slow down: real offices will wait while you verify.",
        "Keep your home-university and host-university accounts separate, and never reuse a password between them. One stolen password should not open every door.",
    ],
}


def pick(role: str, n: int = 1, rng: random.Random | None = None, exclude: str | None = None) -> list[str]:
    """n different facts for a role, in random order (a fresh pick every launch).

    `exclude` is the fact shown last time, so the same one never appears twice in a row.
    """
    pool = FACTS.get(role) or FACTS["student"]
    options = [f for f in pool if f != exclude] or pool
    return (rng or random).sample(options, min(n, len(options)))
