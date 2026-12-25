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
        groups = self.page.select('#documentation .pg-projects__group')
        self.assertEqual([g.h3.get_text(strip=True) for g in groups], ['数据库内核', '运维工具', '扩展'])
        self.assertEqual([len(g.select('li')) for g in groups], [11, 11, 11])
        rows = {row.strong.text: row for row in self.page.select('#home-projects li')}
        self.assertEqual(len(rows), 33)
        self.assertEqual(rows['PostgreSQL'].a['href'], '/docs/current/index.html')
        self.assertEqual(rows['pig'].a['href'], 'https://pig.pgsty.com/zh/')
        for name in ('PgBouncer', 'PostGIS', 'HAProxy'):
            self.assertEqual(rows[name].a['href'], f'https://doc.pg.center/{name.lower()}/zh/')
        self.assertEqual(len(rows['HAProxy'].select('.pg-project__versions a')), 2)
        suite = rows['PGSTY SUITE'].select('.pg-project__versions a')
        self.assertEqual([(a.text, a['href']) for a in suite], [('v0.1', 'https://ext.pgsty.com/zh/')])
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
