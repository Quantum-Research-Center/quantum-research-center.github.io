# Quantum Research Center: the daily UI/UX upgrade

The site is treated as an application that is never finished. Each day it gets **one improvement to its interface or to the experience of using it**, chosen for a reader, checked, published and recorded. This file is the whole routine: the steps, the list of candidates and the log.

**The direction.** The site is built from many repositories and should read as one place. On any page, at any width, a reader knows where they are, finds what they came for, and sees where to go next.

**What belongs here.** Only what a reader sees and does, on the site, its five parts and the projects' own sites:

- **Finding the way:** the bar, breadcrumbs, search, the links between pages, what a page offers at its end.
- **Reading:** layout, type, spacing, the order of a page, figures and their labels.
- **Using:** controls, maps, interactive models, and what they say when something is empty, loading or wrong.
- **Phones, access and speed:** narrow screens, touch, keyboard, screen readers, contrast, both themes, no JavaScript, loading time.
- **Consistency:** the same thing looks and works the same in every repository.

**What does not.** New or corrected content, course structure, the map's data, and build or test work that no reader notices. News and the map have their own daily runs (`content/DAILY-UPDATE.md` in `news`, `content/quantummap-daily.md` in `map`). An error of fact found on a walk is reported to the editor, not fixed here.

How the repositories join, and how to build them, is in [MAINTAINING.md](MAINTAINING.md). The standards every change must meet are in [AGENTS.md](AGENTS.md).

## The routine

To run it, start a fresh session and say: *Run today's UI/UX upgrade from qrc.md.*

### 1. Is the site well?

```sh
python3 scripts/status.py
```

This shows the last deploy of the site and its five parts, and anything not yet pushed. The projects' own sites are not in it yet. A failed deploy is silent on the site, so **if one failed, repair it first:** no improvement reaches a reader until it is. Leave uncommitted work that this session did not make as it is, and choose an upgrade that does not touch it.

### 2. Read the site as a reader

Take the day's walk on the live site, for about ten minutes, at desktop and phone width. Do what that reader came to do, and note where they would be lost, kept waiting, unable to read or use something, or left with nowhere to go. Add what you find to the candidates, with the page and the width.

| Day | Walk |
|---|---|
| Monday | A newcomer: the landing page to a first lesson |
| Tuesday | A student: one course chapter, from its place on the map and back |
| Wednesday | A researcher: from the search to one result, its sources and its recent papers |
| Thursday | One place page, followed to everything it links |
| Friday | A project's own site: entering it, using its map, and coming back |
| Saturday | Access and speed: keyboard, dark theme, no JavaScript, a slow connection |
| Sunday | No walk: the weekly review below |

### 3. Choose one upgrade

Take the first of these that applies:

1. Something a reader cannot use or read: a broken control, hidden text, a page wider than the phone, a dead link.
2. Something that leaves a reader lost or with nowhere to go.
3. Something that looks or works differently from the same thing elsewhere on the site.
4. The highest candidate that is not waiting for a decision.

It must fit in one session. If it does not, split it and do the first part that is useful alone. Before starting, write one sentence saying **what a reader will be able to do that they cannot do now**. If the sentence is hard to write, choose something else.

### 4. Make it

Edit sources, never built pages. Prefer improving or removing something to adding something. Put a fix in the shared files (`styles.css`, `navigation.js`, `scripts/project_bar.py`) when more than one part needs it, so that it is made once.

### 5. Check it

- Run `python3 scripts/check_changed.py` here, or the part's own checks in its repository.
- Run `node scripts/render_check.mjs PAGE.html`, and look at the page at desktop and phone width, in both themes. Compare it with the page before the change.
- Use what was changed by mouse, by touch and by keyboard alone, and check that the page still makes sense without JavaScript.
- After a change to a shared file, look at one page of every part and of one project.
- Read the sentence from step 3 again and try it as that reader. If it is not true, the upgrade is not done.

If it cannot be made to pass today, undo this session's changes, keep what was learned in the candidates, and log the day as such.

### 6. Publish it

Commit on `main` in each repository the upgrade touched, with only its own files. The editor pushes, with `sh scripts/push_all.sh` for all repositories at once (`--wait` when a shared file changed, so that the site is deployed first). The pre-push checks run then, and a push they stop must be repaired, not forced. The next day's step 1 confirms the deploy.

### 7. Record it

Add a line to the log, remove the finished candidate, and put the most useful next step near the top. Commit this file with the upgrade.

## Weekly review (Sunday)

- Read the week's log. Did readers gain something, or did the site only change?
- Reorder the candidates, and delete those no one would miss.
- Remove or merge one thing the interface does not need: a control, a box, a label, a second way of doing the same thing.
- On the first Sunday of the month, improve this routine by the same rule: one change, for a reason in the log.

## Limits

- **One upgrade a day.** A day with nothing worth changing is logged as such.
- **These need the editor's decision first:** a new section, a change to what the bar holds, moving or deleting public pages, a redesign of a page that readers already know.
- **Settled, not to be reopened here:** breadcrumbs start at the section, not at the map; the style is plain, without shadows or decorative boxes; the landing page has no search box or counts.
- **Never claim a check that was not made.** Say which pages, widths and themes were looked at.
- **No counting for its own sake.** More pages, controls or animation is not an improvement.

## Candidates

Highest first. Each says when it is done. Those marked **decide** wait for the editor.

1. **Interactive labs fit a phone.** Formulas typeset by a lab after the page has loaded still widen a few course pages, by 7 to 32 px in the pages sampled (Quantum Computing, the chapters on measurement and composite systems). *Done when* no chapter is wider than 390 px.
2. **A place page leads with its figure.** Some open with text alone, such as Bell states. *Done when* every place page that has a figure shows it first.
3. **One order for every place page:** the idea, how firmly it is known, where to learn it, a tool to try, recent papers, open questions, with Entanglement as the pattern. *Done when* that page follows it and the editor has approved it for the others.
4. **The project sites open faster.** Their front pages took about 3.2 seconds in one measurement, most other pages under 2. *Done when* the cause is known and they open as fast as the rest.
5. **The asteroid book takes the site's bar.** It is the one project site without it, since its reader has a toolbar of its own. *Done when* the two are one.
6. **A course chapter's phone bar gets out of the way.** It keeps both rows, 88 px, because the first holds the contents button; other pages keep 44 px on scrolling. *Done when* the contents button is in reach from a single row.
7. **Every page ends somewhere.** Pages with no place on the map, such as some news articles and the Type theory and Agents sites, have no related pages at their end. *Done when* each of them offers a next step.
8. **Companies and conferences are found where a reader expects them.** Only the footer and the search lead to them, and their breadcrumb says Research. **decide:** whether they move to News.

## Log

Newest first: date, the upgrade, what a reader gained, the commits. Keep the last 30 lines; older ones are in git's history.

- **2026-12-31.** One way of moving through the site: the research projects' pages take the site's bar, search and appearance; breadcrumbs start at the section everywhere; page titles share one face; a page ends with what the site has at the same places of the map; the phone bar gives up its first row on scrolling, and a long formula no longer widens the page.
- **2026-12-31.** The website map is gone, and the entanglement frontier has its own repository, `entanglement`, listed with the other projects under Research. One map to learn, and the frontier is found beside related work.
- **2026-12-31.** The routine itself, and `scripts/status.py`. It found the map's failed deploy on its first run.
