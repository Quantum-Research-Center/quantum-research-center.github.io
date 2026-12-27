"""assets/site-index.json: the site's own pages, for the search of the site bar on every page of every part.

The parts' pages are not here: each part publishes part.json at <mount>/part.json when it deploys (its pages, the places
they concern and its bar menu), and navigation.js reads those files in the reader's browser, so a part's new pages are
found without a build of the site.

    pages: [[title, site path, kind, context, [place ids]]]  the format of a part's pages
"""
import json

SITE_PAGES = [('Quantum Research Center', 'index.html', 'Home', ''), ('Quantum companies', 'companies/index.html', 'Directory', ''),
              ('Quantum conferences', 'conferences/index.html', 'Directory', ''),
              ('Entanglement frontier', 'frontiers/entanglement/index.html', 'Research', ''),
              ('Website map', 'website-map/index.html', 'Site', '')]


def build(root=None):
    return {'pages': [[t, h, k, c, []] for t, h, k, c in SITE_PAGES]}


def write(root, outputs):
    outputs['assets/site-index.json'] = json.dumps(build(root), ensure_ascii=False, separators=(',', ':')) + '\n'
