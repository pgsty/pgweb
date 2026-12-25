#!/usr/bin/env python3
#
# This hook script is run by gitdeployer when the code is
# deployed to a server. figure out which templates have been
# modified and queue automatic purges for them.
# Gitdeployer will pass a list of all modified files on
# stdin.

import sys
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from pgweb.dbconfig import connect_pgweb

# Templates that we don't want to ban automatically
BANNED_TEMPLATES = (
    'base/base.html',
)

if __name__ == "__main__":
    conn = connect_pgweb('pgweb-purgehook')
    curs = conn.cursor()

    for l in sys.stdin:
        if '--static' in sys.argv:
            # For the static files part, we always purge just on filename, with a prefix
            curs.execute("SELECT varnish_purge('^/files/' || %(u)s || '$')", {
                'u': l.strip(),
            })
        elif l.strip() == 'data/manual_pdfs.json':
            curs.execute("SELECT varnish_purge_xkey('pgdocs_pdf')")
        elif l.startswith('templates/'):
            # On regular website, if it's a template do an xkey purge of all pages using that template
            tmpl = l[len('templates/'):].strip()
            if tmpl not in BANNED_TEMPLATES:
                curs.execute("SELECT varnish_purge_xkey(%(key)s)", {
                    'key': 'pgwt_{0}'.format(hashlib.md5(tmpl.encode('ascii')).hexdigest()),
                })
        elif l.startswith('media/'):
            # For media we can't xkey, but the URL is exact so we can
            # use a classic single-url purge.
            curs.execute("SELECT varnish_purge('^/' || %(u)s || '$')", {
                'u': l.strip(),
            })

            # If it's a CSS file, we also need to purge /dyncss/
            if l.strip().endswith('.css'):
                curs.execute("SELECT varnish_purge('^/dyncss/')")
        elif l.startswith('data/'):
            # Data files map to xkeys with the same name as the file prefixed by data_
            curs.execute("SELECT varnish_purge_xkey(%(key)s)", {
                'key': 'data_{}'.format(str(Path(l[5:].strip()).with_suffix('')).replace('/', '_')),
            })
    conn.commit()
    conn.close()
