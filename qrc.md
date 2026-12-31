# Quantum Research Center: the daily upgrade

The site is treated as an application that is never finished. Each day it gets **one improvement**, chosen for a reader, checked, published and recorded. This file is the whole routine: the steps, the list of candidates and the log.

**The direction.** A reader can go from the first definition to a question no one has yet answered, and can see at every step how firmly each thing is known.

**What belongs here.** Improvements to how the site works, reads and connects. New content has its own daily runs, each in a session of its own:

| Run | Procedure |
|---|---|
| News, papers and AI claims | `content/DAILY-UPDATE.md` in `news` |
| Places, roads and place pages | `content/quantummap-daily.md` in `map` |

How the repositories join, and how to build them, is in [MAINTAINING.md](MAINTAINING.md). The standards every change must meet are in [AGENTS.md](AGENTS.md).

## The routine

To run it, start a fresh session and say: *Run today's upgrade from qrc.md.*

### 1. Is the site well?

```sh
python3 scripts/status.py
```

This shows each repository's last deploy and anything not yet pushed. A failed deploy is silent on the site, so **if one failed, repairing it is today's upgrade.** Leave uncommitted work that this session did not make as it is, and choose an upgrade that does not touch it.

### 2. Read the site as a reader

Take the day's walk on the live site, for about ten minutes, at desktop and phone width. Note where a reader would be lost, misled, kept waiting or left with nowhere to go. Add what you find to the candidates.

| Day | Walk |
|---|---|
| Monday | A newcomer: the landing page to a first lesson |
| Tuesday | A student: one course chapter, from its place on the map and back |
| Wednesday | A researcher: one result, its standing, its sources and its recent papers |
| Thursday | One place page, followed to everything it links |
| Friday | The Center's own work: one project or research question |
| Saturday | Access and speed: keyboard, dark theme, no JavaScript, a slow connection |
| Sunday | No walk: the weekly review below |

### 3. Choose one upgrade

Take the first of these that applies:

1. Something false, broken or misleading.
2. Something that stops a reader on the way from the first definition to an open question.
3. The highest candidate that is not waiting for a decision.

It must fit in one session. If it does not, split it and do the first part that is useful alone. Before starting, write one sentence saying **what a reader will be able to do that they cannot do now**. If the sentence is hard to write, choose something else.

### 4. Make it

Edit sources, never built pages. Prefer improving or removing something to adding something.

### 5. Check it

- Run `python3 scripts/check_changed.py` here, or the part's own checks in its repository.
- For anything visible, run `node scripts/render_check.mjs PAGE.html`, and look at the page at both widths and in both themes.
- Read the sentence from step 3 again and try it as that reader. If it is not true, the upgrade is not done.

If it cannot be made to pass today, undo this session's changes, keep what was learned in the candidates, and log the day as such.

### 6. Publish it

Commit on `main` in each repository the upgrade touched, with only its own files. The editor pushes. The pre-push checks run then, and a push they stop must be repaired, not forced. The next day's step 1 confirms the deploy.

### 7. Record it

Add a line to the log, remove the finished candidate, and put the most useful next step near the top. Commit this file with the upgrade.

## Weekly review (Sunday)

- Read the week's log. Did readers gain something, or did the site only change?
- Reorder the candidates, and delete those no one would miss.
- Remove or merge one thing the site does not need: a page, a control, a paragraph, a script.
- On the first Sunday of the month, improve this routine by the same rule: one change, for a reason in the log.

## Limits

- **One upgrade a day.** A day with nothing worth changing is logged as such.
- **These need the editor's decision first:** a new section, a change to the bar, moving or deleting public pages, moving places on the map, a change to a course's structure, anything that names a person or speaks in the editor's voice.
- **Never claim a check that was not made.** A page is reviewed only when a named person has reviewed it. Work done with AI is not a review.
- **No counting for its own sake.** More pages, places or visits is not an improvement.

## Candidates

Highest first. Each says when it is done. Those marked **decide** wait for the editor.

1. **The map's failed deploy.** Commit `7f44d70` failed its tests on GitHub on 30 December and passes them here, so eight place pages still link to old chapters. *Done when* the deploy succeeds and the cause is known.
2. **Entanglement as the pattern for a place page.** The idea, how firmly it is known, where to learn it, a tool to try, recent papers, open questions, always in that order. *Done when* that page follows it and the editor has approved it for the others.
3. **The history of standings.** Record the date, reason and source whenever a result's standing changes. *Done when* the map's data holds it, its `check` requires it, and one result shows its history.
4. **One complete route,** from Hilbert space to an open problem in tensor geometry and entanglement. *Done when* every place on it has a full page and it ends at the stated problem.
5. **Open problems on the map,** each at its places with what is proved around it (phase R5 of the map's roadmap). *Done when* the first five are drawn. **decide:** which five.
6. **Checked AI claims at the results they concern,** from the register in News. *Done when* a result's card shows the claim and its finding.
7. **One main route through the courses,** starting at Qubit Mechanics, with the rest as branches. **decide:** the order.
8. **Research holds only the Center's own work.** Companies and conferences move to News. **decide:** the move.
9. **Quantum Programming's notebooks and pages agree again.** The pages differ from what `notebook_pages.py` would write, so running it would lose edits. *Done when* it reproduces the pages.
10. **A chapter's places are written once.** `places.json` in `education` takes them from each `outline.md`. *Done when* renaming a chapter no longer needs both.
11. **The courses' browser check loads images before judging them.** *Done when* `check_render.mjs` passes on Quantum Programming.
12. **The site's own account of itself:** why it exists, how it is made, what AI does in it, who has checked what. **decide:** the editor's own words.

## Log

Newest first: date, the upgrade, what a reader gained, the commits. Keep the last 30 lines; older ones are in git's history.

- **2026-12-31.** The website map is gone, and the entanglement frontier has its own repository, `entanglement`, listed with the other projects under Research. One map to learn, and the frontier is found beside related work.
- **2026-12-31.** The routine itself, and `scripts/status.py`. It found the map's failed deploy on its first run.
