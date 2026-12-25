#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from lib.log import log
from lib.genericsite import GenericSiteCrawler
from lib.sitemapsite import SitemapSiteCrawler
from lib.threadwrapper import threadwrapper

from configparser import ConfigParser
import time
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from pgweb.dbconfig import connect_pgweb


def doit(cp):
    conn = connect_pgweb('pgweb-site-crawler')

    curs = conn.cursor()

    # Start by indexing the main website
    log("Starting indexing of main website")
    local_baseurl = cp.get("search", "local_baseurl") if cp.has_option("search", "local_baseurl") else None
    hostname = cp.get("search", "web")  # pgsql.cc
    https = cp.get("search", "https").lower() == 'true' if cp.has_option("search", "https") else True
    SitemapSiteCrawler(hostname, conn, 1, cp.get("search", "frontendip"), https, local_baseurl).crawl()
    # Keep result URLs and the site label aligned with the configured domain
    # after a successful crawl. Existing document rows retain their site id.
    curs.execute("""UPDATE sites SET
        description=replace(description, hostname, %(hostname)s),
        hostname=%(hostname)s, baseurl=%(baseurl)s, https=%(https)s
        WHERE id=1""", {
        'hostname': hostname,
        'baseurl': ('https://' if https else 'http://') + hostname,
        'https': https,
    })
    conn.commit()

    # Skip id=1, which is the main site..
    curs.execute("SELECT id, hostname, https FROM sites WHERE id>1")
    for siteid, hostname, https in curs.fetchall():
        log("Starting indexing of %s" % hostname)
        GenericSiteCrawler(hostname, conn, siteid, https).crawl()
        conn.commit()

    curs.execute("WITH t AS (SELECT site,count(*) AS c FROM webpages GROUP BY site) UPDATE sites SET pagecount=t.c FROM t WHERE id=t.site")
    conn.commit()

    time.sleep(1)


if __name__ == "__main__":
    cp = ConfigParser()
    cp.read("search.ini")

    threadwrapper(doit, cp)
