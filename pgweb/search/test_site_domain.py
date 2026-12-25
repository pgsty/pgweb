from unittest.mock import patch

from django.http import HttpResponse
from django.test import RequestFactory, SimpleTestCase, override_settings

from .views import _run_site_search, legacy_search


class SiteDomainTests(SimpleTestCase):
    @patch('pgweb.search.views.connection')
    def test_site_search_uses_the_django_cursor(self, connection):
        cursor = connection.cursor.return_value.__enter__.return_value
        cursor.fetchall.return_value = [(1000, None, None, None, None, 0)]
        rows = _run_site_search('中文', 10, 10, '/docs/', True)
        self.assertEqual(rows, cursor.fetchall.return_value)
        sql, params = cursor.execute.call_args.args
        self.assertIn('site_search(', sql)
        self.assertEqual(params, {'query': '中文', 'firsthit': 10, 'hitsperpage': 10,
                                  'suburl': '/docs/', 'internal': True})

    @override_settings(SITE_ROOT='https://pgsql.cc/')
    @patch('pgweb.search.views.render', return_value=HttpResponse())
    @patch('pgweb.search.views._run_site_search')
    def test_primary_site_links_use_canonical_domain_before_recrawl(self, site_search, render):
        site_search.return_value = [
            (1, 'https://pg.center', '/docs/current/index.html', '中文手册', '摘要', 1),
            (2, 'https://www.postgresql.org', '/community/', 'Community', 'Summary', 1),
            (1000, None, None, None, None, 2),
        ]
        request = RequestFactory().get('/search/', {'site': '1', 'q': 'PostgreSQL'})
        legacy_search(request)
        hits = render.call_args[0][2]['hits']
        self.assertEqual(hits[0]['url'], 'https://pgsql.cc/docs/current/index.html')
        self.assertEqual(hits[1]['url'], 'https://www.postgresql.org/community/')
