"""Obsidian-style interactive Mind Map / Graph Tree landing page for courses.

Builds a full-viewport radial mind-map tree of the course (Course -> Parts -> Chapters -> Sections
-> Topics) with Obsidian-style hover spotlighting, curved conceptual cross-links, live search,
floating detail cards, and an accessible HTML directory fallback—unified with the Quantum Map UI.
"""
from html import escape as esc
import json
import re

from site_navigation import COURSE_NAV, course_bits

PLACE_RE = re.compile(r'\{([^}]+)\}')
PART_COLOURS = ('--blue', '--violet', '--topic-information', '--section-heading', '--warm')


def _parse_outline_places(outline_path):
    """Extract {place-id} tags from outline.md grouped by chapter number and section number."""
    ch_places, sec_places = {}, {}
    if not outline_path.exists():
        return ch_places, sec_places
    cur_ch, cur_sec = None, None
    for line in outline_path.read_text().splitlines():
        m_ch = re.match(r'^##\s+(\d+)\s+', line)
        m_sec = re.match(r'^###\s+(\d+\.\d+)\s+', line)
        m_sub = re.match(r'^####\s+\d+\.\d+\.\d+\s+', line)
        if m_ch:
            cur_ch, cur_sec = int(m_ch.group(1)), None
            ch_places.setdefault(cur_ch, [])
        elif m_sec:
            cur_sec = m_sec.group(1)
            sec_places.setdefault(cur_sec, [])
        ids = []
        for grp in PLACE_RE.findall(line):
            for pid in grp.split(','):
                pid = pid.strip()
                if pid:
                    ids.append(pid)
        if ids:
            if cur_ch is not None:
                for pid in ids:
                    if pid not in ch_places[cur_ch]:
                        ch_places[cur_ch].append(pid)
            if cur_sec is not None and (m_sec or m_sub):
                for pid in ids:
                    if pid not in sec_places[cur_sec]:
                        sec_places[cur_sec].append(pid)
    return ch_places, sec_places


def _normalize_sections(c, sec_places):
    """Normalize chapter sections across course_builder, algorithms, computing, and experiments."""
    stem = c['stem']
    if c.get('parts'):
        # Quantum Computing: chapter has parts (sections) and sections (topics with part_id)
        out = []
        for p in c['parts']:
            subs = [
                {
                    'id': s['id'],
                    'number': s.get('number', ''),
                    'title': s['title'],
                    'url': s.get('url') or f'{stem}.html#{s["id"]}',
                }
                for s in c.get('sections', [])
                if s.get('part_id') == p['id']
            ]
            out.append({
                'id': p['id'],
                'number': p.get('number', ''),
                'title': p['title'],
                'url': f'{stem}.html#{p["id"]}',
                'subsections': subs,
                'places': sec_places.get(p.get('number', ''), []),
            })
        return out

    out = []
    for sec in c.get('sections', []):
        if 'topics' in sec:
            # Quantum Algorithms
            subs = [
                {
                    'id': t['id'],
                    'number': t.get('number', ''),
                    'title': t['title'],
                    'url': f'{stem}.html#{t["id"]}',
                }
                for t in sec.get('topics', [])
            ]
        else:
            subs = [
                {
                    'id': sec['id'].replace('section-', 'topic-') + f'-{j}',
                    'number': f'{sec.get("number", "")}.{j}' if sec.get('number') else str(j),
                    'title': sub_title,
                    'url': f'{stem}.html#{sec["id"].replace("section-", "topic-")}-{j}',
                }
                for j, sub_title in enumerate(sec.get('subsections', []), 1)
            ]
        out.append({
            'id': sec['id'],
            'number': sec.get('number', ''),
            'title': sec['title'],
            'url': sec.get('url') or f'{stem}.html#{sec["id"]}',
            'subsections': subs,
            'places': sec_places.get(sec.get('number', ''), []),
        })
    return out


def _resolve_parts(course, chapters, cfg):
    """Build parts list from explicit landing_map config, chapter['part'] labels, or a single default part."""
    if cfg.get('parts'):
        return cfg['parts']
    seen_parts = list(dict.fromkeys(c['part'] for c in chapters if c.get('part')))
    if len(seen_parts) > 1:
        return [
            {
                'id': re.sub(r'[^a-z0-9]+', '-', pname.lower()).strip('-') or f'part-{idx}',
                'title': pname,
                'colour': PART_COLOURS[idx % len(PART_COLOURS)],
                'chapters': [c['stem'] for c in chapters if c.get('part') == pname],
            }
            for idx, pname in enumerate(seen_parts)
        ]
    return [{
        'id': 'course',
        'title': course.title,
        'colour': cfg.get('colour', '--blue'),
        'chapters': [c['stem'] for c in chapters],
    }]


def render_course_landing_map(course, chapters, drafts=None):
    """Return the complete HTML document for an Obsidian-style course mind-map landing page."""
    cfg = getattr(course, 'landing_map', None) or {}
    parts = _resolve_parts(course, chapters, cfg)
    part_of = {stem: p['id'] for p in parts for stem in p['chapters']}
    links = cfg.get('links') or []
    extra_actions = cfg.get('actions') or []
    if drafts is None:
        drafts = sum(c.get('status') == 'draft' for c in chapters)

    ch_places, sec_places = _parse_outline_places(course.root / 'outline.md')
    guide_spec = getattr(course, 'guide', ())

    chapter_data = []
    for i, c in enumerate(chapters, 1):
        stem = c['stem']
        badge = 'A–E' if stem == 'appendices' else ('HW' if stem == 'assignments' else ('EX' if stem == 'exams' else f'{i:02}'))
        guide = [(label, c[key]) for label, key in guide_spec if c.get(key)]
        sec_list = _normalize_sections(c, sec_places)
        chapter_data.append({
            'number': i,
            'badge': badge,
            'stem': stem,
            'title': c['title'],
            'question': c.get('question', ''),
            'part': part_of.get(stem, parts[0]['id']),
            'exercise_count': c.get('exercise_count', 0),
            'guide': guide,
            'sections': sec_list,
            'places': ch_places.get(i, []),
        })

    map_payload = {
        'title': course.title,
        'slug': course.root.name,
        'bookKey': getattr(course, 'book_key', '') or course.root.name,
        'parts': [{'id': p['id'], 'title': p['title'], 'colour': p.get('colour', '--blue')} for p in parts],
        'chapters': chapter_data,
        'links': links,
    }
    json_blob = json.dumps(map_payload, ensure_ascii=False).replace('</', '<\\/')

    # Accessible directory (ensures every chapter & section link exists in static HTML).
    dir_html = ''
    for p in parts:
        part_chapters = [c for c in chapter_data if c['part'] == p['id']]
        if len(parts) > 1:
            dir_html += f'<p class="cmap-dir-part">{esc(p["title"])}</p>'
        items = ''
        for c in part_chapters:
            sec_links = ''.join(
                f'<li><span class="cmap-tree-row"><span class="cmap-tree-n">{esc(s["number"])}</span>'
                f'<a href="{esc(s["url"])}">{esc(s["title"])}</a>'
                f'<button type="button" class="cmap-tree-pin" data-pin-section="{esc(s["id"])}" '
                f'aria-label="Focus section {esc(s["number"])} on mind map"></button></span></li>'
                for s in c['sections']
            )
            items += (
                f'<li><details><summary>'
                f'<span class="cmap-tree-row"><span class="cmap-tree-n">{esc(c["badge"])}</span>'
                f'<a href="{esc(c["stem"])}.html">{esc(c["title"])}</a>'
                f'<button type="button" class="cmap-tree-pin" data-pin-chapter="{esc(c["stem"])}" '
                f'aria-label="Focus {esc(c["title"])} on mind map"></button></span>'
                f'</summary><ul class="cmap-tree-sub">{sec_links}</ul></details></li>'
            )
        dir_html += f'<ul class="cmap-tree">{items}</ul>'

    legend_parts = ''.join(
        f'<span class="cmap-legend-item"><i class="cmap-legend-dot" style="--swatch:var({esc(p.get("colour", "--blue"))})"></i>{esc(p["title"])}</span>'
        for p in parts
    )
    legend_html = (
        f'<div class="cmap-legend" aria-label="Mind map key">{legend_parts}'
        '<span class="cmap-legend-item"><i class="cmap-legend-line"></i>Topic branch</span>'
        + ('<span class="cmap-legend-item"><i class="cmap-legend-line is-dashed"></i>Conceptual link</span>' if links else '')
        + '</div>'
    )

    logo, crumbs = course_bits(course.root.name, course.title, 'index', course.title)
    total_sections = sum(len(c['sections']) for c in chapter_data)
    first_stem = chapters[0]['stem']
    slug = course.root.name
    credit = getattr(course, 'credit', 'Mithilesh Kumar')
    draft_note = getattr(course, 'draft_note', '')
    draft_line = f'<p>{drafts} of {len(chapters)} chapters{draft_note}</p>' if (draft_note and drafts) else ''
    extra_btns = ''.join(
        f'<a class="cmap-btn" href="{esc(href)}">{esc(label)}</a>'
        for label, href in extra_actions
    )
    extra_styles = ''.join(f'<link rel="stylesheet" href="{esc(s)}">' for s in getattr(course, 'landing_styles', ()))

    return (
        '<!doctype html>\n'
        f'<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">'
        f'<meta name="description" content="{esc(course.description)}">'
        f'<title>{esc(course.title)} · Quantum Research Center</title>'
        '<link rel="icon" href="../../icons/icon.svg">'
        f'<link rel="canonical" href="https://quantumresearch.center/education/{esc(slug)}/">'
        '<script src="../../assets/theme.js"></script>'
        '<script src="../../navigation.js"></script>'
        '<link rel="stylesheet" href="../../styles.css">'
        '<link rel="stylesheet" href="../shared/course-landing-map.css">'
        f'{extra_styles}'
        '<script defer src="../../assets/mathjax-config.js"></script>'
        '<script defer src="../../assets/vendor/mathjax/tex-svg.js"></script>'
        '<script defer src="../shared/course-landing-map.js"></script>'
        '</head>\n'
        f'<body class="cmap-page" data-course="{esc(slug)}">'
        '<a class="skip-link" href="#main">Skip to content</a>'
        f'<header class="site-bar">{logo}{COURSE_NAV}</header>'
        '<main id="main" tabindex="-1">'
        '<div id="course-map" class="cmap">'
        f'<canvas tabindex="0" aria-label="Interactive mind map of {esc(course.title)}. Drag canvas to pan or drag nodes to arrange; scroll, pinch, double-click or press plus and minus to zoom; click a chapter or section to inspect it; press Home to fit the whole course." aria-describedby="cmap-level"></canvas>'
        '<div class="cmap-panel">'
        '<div class="cmap-search" role="search">'
        f'<label for="cmap-q" class="visually-hidden">Search {esc(course.title)}</label>'
        f'<input id="cmap-q" type="search" placeholder="Search {esc(course.title)}" autocomplete="off" spellcheck="false" role="combobox" aria-expanded="false" aria-controls="cmap-results" aria-autocomplete="list">'
        '<ul id="cmap-results" class="cmap-results" role="listbox" aria-label="Chapters and sections" hidden></ul>'
        '<button id="cmap-overview-btn" type="button" class="cmap-overview-btn">Overview</button>'
        '</div>'
        f'<section id="cmap-overview" class="cmap-card" aria-labelledby="cmap-course-title">'
        '<button type="button" class="cmap-close" aria-label="Close course overview">×</button>'
        f'{crumbs}'
        f'<p class="cmap-kicker">{esc(credit)} · {len(chapters)} chapters · {total_sections} sections</p>'
        f'<h1 id="cmap-course-title">{esc(course.title)}</h1>'
        f'<p class="cmap-subtitle">{esc(course.subtitle)}</p>'
        f'<div class="cmap-summary">{course.about}</div>'
        '<div class="cmap-actions">'
        f'<a class="cmap-btn-primary" href="{esc(first_stem)}.html">Begin reading →</a>'
        '<a id="resume-reading" class="cmap-btn" hidden>Continue where you left off →</a>'
        f'{extra_btns}'
        f'<a class="cmap-btn" href="../../index.html#layers=courses&amp;course={esc(slug)}">On the Quantum Map</a>'
        '</div>'
        '<details><summary>Prerequisites and approach</summary>'
        f'<p>{course.prerequisites}</p>'
        f'{draft_line}'
        f'{course.extra}'
        '</details>'
        f'{legend_html}'
        '<noscript><p class="cmap-noscript">The interactive mind map needs JavaScript; use the chapter directory below to read the course.</p></noscript>'
        '</section>'
        '<section id="cmap-detail" class="cmap-card" aria-live="polite" hidden></section>'
        '<details class="cmap-directory">'
        f'<summary>Browse all {len(chapters)} chapters &amp; {total_sections} sections</summary>'
        f'{dir_html}'
        '</details>'
        '</div>'
        '<div class="cmap-controls">'
        '<button type="button" data-action="in" aria-label="Zoom in">+</button>'
        '<button type="button" data-action="out" aria-label="Zoom out">−</button>'
        '<button type="button" data-action="fit" aria-label="Fit entire mind map">Fit</button>'
        '</div>'
        '<p id="cmap-level" class="cmap-level" aria-live="polite">Mind map · Course overview</p>'
        '</div></main>'
        f'<script type="application/json" id="course-map-data">{json_blob}</script>'
        '</body></html>\n'
    )
