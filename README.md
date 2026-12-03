# Protect Rockets

A capstone project to protect college students from phishing emails and malicious links. It has three parts that work together: an **awareness game**, a **detection tool**, and a **website** that hosts both.

**Website:** protectrockets.utoledo.edu (in progress)
**Play the game:** https://protectrocketscapstoneproject-vdlisivferyfkzf9c73tyh.streamlit.app/

## The three parts

| Part | What it is | Owners | Status |
|------|-----------|--------|--------|
| **Aware Rockets** | A Streamlit awareness game that teaches students, professors and visiting faculty to spot phishing | Aryan, Anjaelo | Playable, live online (v2) |
| **Protect Rockets (tool)** | A detection tool that analyzes suspicious emails and links (sender, language, URL and email-authentication checks) | Ashton | In progress |
| **Website** | The public site (built with Lovable) with the game link and the tool download | Waleed, Ahmad | In progress |

## Team and roles

- **Aryan Rajguru:** Project lead and game developer. Set up the repo, planned the project, and built Aware Rockets.
- **Anjaelo:** Game co-owner (Aware Rockets). Contributions to be added.
- **Ashton:** Builds the Protect Rockets detection tool.
- **Waleed and Ahmad:** Build the project website (protectrockets.utoledo.edu) with Lovable.

## What's done so far

### Aware Rockets (the game), by Aryan
- I built the whole game from scratch in Python and Streamlit.
- I wrote a rule-based phishing detector that checks the sender, the wording, the links and SPF/DKIM/DMARC results, and the game compares your answer against it.
- I wrote 44 email scenarios: 7 shared by every role, 10 for professors, 10 for visiting faculty, and the rest for students. They include legitimate emails with alarming wording so players don't just call everything a scam.
- I added a role picker (Student, Professor, Visiting faculty) so each player gets emails that fit their campus life.
- I made every answer a simple choice: **Low Risk** or **High Risk**.
- I added an investigation toolkit: check the sender and headers, inspect where links really go, use a hint, and tap the red flags you spot for bonus points.
- I added a "smart move" follow-up question after a correct High Risk call, a rocket progress tracker, streaks, toasts, ranks (Cadet, Navigator, Pilot, Commander) and a results screen.
- I added a loading screen with 30 "Did you know?" facts (10 per role) so the facts change from game to game.
- I designed Pip, an original penguin mascot who thinks, cheers "Hooray!" and says "Oh no..."
- I designed the UToledo blue-and-gold theme and made it work on iPad and phone.
- I wrote 104 automated tests and tested the game in a real browser.
- I deployed it on Streamlit Community Cloud and published the playable link.

### Project setup, by Aryan
- I created this GitHub repo and wrote the team plan: who owns what, which tools we use, and the budget.
- I picked the names Aware Rockets and Protect Rockets and planned the website structure.

### Protect Rockets tool and website
- Add progress here (Ashton for the tool, Waleed and Ahmad for the website).

## Repo structure

The game files are currently in the repo root. The plan is to give each part its own folder:

```
/game      Aware Rockets (Streamlit game)
/tool      Protect Rockets detection tool
/website   Website files
/docs      Reports, slides, diagrams
```

## Run the game locally

```
pip install -r requirements.txt
streamlit run app.py
```

On Windows you can double-click `run_game.bat` instead.

## How scoring works

| Action | Points |
|--------|--------|
| Correct Low Risk / High Risk call | +100 |
| Used a hint (and got it right) | -10 |
| Spotted the right red flags | up to +20 per email |
| Picked the smart next move (after a correct High Risk call) | +10 |

Players earn XP at the end of a mission and rank up from Cadet to Commander.

## Tech stack

Python, Streamlit, Lovable (website), GitHub, Streamlit Community Cloud, Cursor and Claude for development.

## Next steps

- [ ] Finish and test the Protect Rockets detection tool
- [ ] Finish the website and add the game link and tool download
- [ ] Move each part into its own folder
- [ ] Test the full project with real students
- [ ] Final report and presentation

## Notes

All emails in the game are simulated for training. No real links are ever opened.

© 2026 Aryan Rajguru. Aware Rockets was created by Aryan Rajguru.
