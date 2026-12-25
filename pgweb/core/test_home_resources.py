from pathlib import Path

from bs4 import BeautifulSoup
from django.conf import settings
from django.test import TestCase


class HomeResourcesTests(TestCase):
    def setUp(self):
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)
        self.page = BeautifulSoup(response.content, 'html.parser')

    def test_books_and_docs_are_separate_home_sections(self):
        books = self.page.select_one('main > section#books')
        self.assertIsNotNone(books)
        self.assertIsNotNone(self.page.select_one('main > section#books + section#documentation'))
        self.assertEqual(len(books.select('.pg-resource')), 12)
        self.assertEqual(len(books.select('a[href^="/docs/tutorials/#"]')), 2)
        cover = books.select_one('a[href="https://postgres-internals.cn/docs/"] img')
        self.assert_local_image(cover)

    def test_chinese_directory_links_and_artwork(self):
        self.assertIn('33 个项目，含 25 个组件的 319 版中英文手册', self.page.select_one('#documentation [role="status"]').text)
        groups = self.page.select('#documentation .pg-projects__group')
        self.assertEqual([g.h3.get_text(strip=True) for g in groups], ['数据库内核', '运维工具', '扩展'])
        self.assertEqual([len(g.select('li')) for g in groups], [11, 11, 11])
        rows = {row.strong.text: row for row in self.page.select('#home-projects li')}
        self.assertEqual(len(rows), 33)
        self.assertEqual(rows['PostgreSQL'].a['href'], '/docs/current/index.html')
        self.assertEqual(rows['pig'].a['href'], 'https://pig.pgsty.com/zh/')
        for name in ('PgBouncer', 'PostGIS', 'HAProxy'):
            self.assertEqual(rows[name].a['href'], f'https://doc.pg.center/{name.lower()}/zh/')
        expected = {
            'Cloudberry': [('v2.2.0-incubating', 'cloudberry/zh/v2.2/')],
            'DocumentDB': [('v1.3.0', 'documentdb/zh/v1.3/')],
            'PostGIS': [('v3.7.1', 'postgis/zh/v3.7/')],
            'TimescaleDB': [('v2.32.3', 'timescale/zh/v2.32/')],
            'pg_search': [('v0.28.4', 'pg_search/zh/v0.28/')],
            'Citus': [('v15.0.0', 'citus/zh/v15/')],
            'Patroni': [('v5.0.0', 'patroni/zh/v5.0/')],
            'pgBackRest': [('v2.60.2', 'pgbackrest/zh/v2.60/')],
            'HAProxy': [('v3.4.11 LTS', 'haproxy/zh/v3.4/'), ('v3.5.2', 'haproxy/zh/v3.5/')],
            'pgEdge Spock': [('v6.0.0-beta.2', 'pgedge/zh/v6.0/'), ('v5.0.15', 'pgedge/zh/v5.0/')],
            'Apache AGE': [('v1.8.0', 'age/zh/pg18-v1.8/')],
        }
        for name, versions in expected.items():
            links = rows[name].select('.pg-project__versions a')
            self.assertEqual([(a.text, a['href']) for a in links],
                             [(tag, 'https://doc.pg.center/' + path) for tag, path in versions], name)
        hosted = self.page.select('#home-projects .pg-project__link[href^="https://doc.pg.center/"]')
        self.assertEqual(len(hosted), 25)
        for link in hosted:
            self.assertTrue(link['href'].endswith('/zh/'))
            for edition in link.parent.select('.pg-project__versions a'):
                self.assertTrue(edition['href'].startswith(link['href']))
        suite = rows['PGSTY SUITE'].select('.pg-project__versions a')
        self.assertEqual([(a.text, a['href']) for a in suite], [
            ('acdat v0.1.1', 'https://ext.pgsty.com/zh/docs/acdat/'),
            ('pgs3 v0.1.2', 'https://ext.pgsty.com/zh/docs/pgs3/'),
            ('opencc v0.1.0', 'https://ext.pgsty.com/zh/docs/opencc/'),
        ])
        for title, row in rows.items():
            with self.subTest(project=title):
                self.assert_local_image(row.img)
                self.assertTrue(row.select('.pg-project__versions a[href]'))
                for link in row.select('a[href^="https://"]'):
                    self.assertEqual(link['target'], '_blank')
                    self.assertIn('noopener', link['rel'])

    def assert_local_image(self, image):
        self.assertTrue(image['src'].startswith('/media/img/'))
        self.assertTrue((Path(settings.BASE_DIR) / image['src'].lstrip('/')).is_file(), image['src'])
