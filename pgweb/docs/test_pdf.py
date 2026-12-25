from datetime import date

from bs4 import BeautifulSoup
from django.contrib.staticfiles import finders
from django.template.defaultfilters import filesizeformat
from django.test import SimpleTestCase, TestCase, override_settings

from pgweb.core.models import Version

from .pdf import PDF_SIZES, pdf_resources
from .versions import DEVEL_MAJOR_VERSION


REPOSITORY = 'https://repo.pigsty.cc/doc/postgresql'


class PdfRepositoryTests(SimpleTestCase):
    def test_both_paper_sizes_are_published_for_every_manual(self):
        versions = [f'{major}.{minor}' for major, start, end in ((6, 3, 5), (7, 0, 4), (8, 0, 4), (9, 0, 6))
                    for minor in range(start, end + 1)]
        versions.extend(str(v) for v in range(10, DEVEL_MAJOR_VERSION + 1))
        for version in versions:
            with self.subTest(version=version):
                self.assertEqual(set(PDF_SIZES[version]), {'A4', 'US'})
                for size in PDF_SIZES[version].values():
                    self.assertIsInstance(size, int)
                    self.assertGreater(size, 0)

    def test_resources_preserve_major_and_only_offer_chinese_builds(self):
        for version in ('6.3', '9.0', 19, 20):
            with self.subTest(version=version):
                resources = pdf_resources(version)
                self.assertEqual([pdf['label'] for pdf in resources], ['A4 PDF', 'US PDF'])
                for pdf, paper in zip(resources, ('A4', 'US')):
                    self.assertEqual(pdf['url'], f'{REPOSITORY}/{version}/postgresql-{version}-{paper}-zh_CN.pdf')
        self.assertEqual(pdf_resources('0'), [])

    def test_legacy_full_and_split_manuals_go_to_the_matching_chinese_build(self):
        for version, filename, paper in (
            ('19', 'postgresql-19-US.pdf', 'US'),
            ('19', 'postgresql-19-A4-zh_CN.pdf', 'A4'),
            ('9.0', 'postgresql-9.0-A4.pdf', 'A4'),
            ('7.4', 'postgresql-7.4.2-US.pdf', 'US'),
            ('7.3', 'connections-7.3.2-A4.pdf', 'A4'),
            ('7.2', 'developer-7.2-US.pdf', 'US'),
            ('7.1', 'admin.pdf', 'A4'),
        ):
            with self.subTest(filename=filename):
                response = self.client.get(f'/files/documentation/pdf/{version}/{filename}')
                target = f'{REPOSITORY}/{version}/postgresql-{version}-{paper}-zh_CN.pdf'
                self.assertRedirects(response, target, status_code=301, fetch_redirect_response=False)

    def test_historical_figures_have_real_shared_assets(self):
        for figure in ('catalogs', 'clientserver', 'connections', 'layout'):
            asset = f'img/docs/manual/{figure}.gif'
            self.assertTrue(finders.find(asset))
            for prefix in ('/docs/6.3/', '/files/documentation/html/7.0/graphics/'):
                response = self.client.get(f'{prefix}{figure}.gif')
                self.assertRedirects(response, '/media/' + asset, status_code=301, fetch_redirect_response=False)


@override_settings(STATIC_CHECKOUT='/nonexistent')
class PdfPageTests(TestCase):
    def test_unknown_or_mismatched_link_is_not_redirected(self):
        for path in ('99/postgresql-99-US.pdf', '9.0/postgresql-9.1-A4.pdf', '19/postgresql-19.1-US.pdf',
                     '19/postgresql-19-A3.pdf', '7.2/admin.pdf'):
            with self.subTest(path=path):
                self.assertEqual(self.client.get('/files/documentation/pdf/' + path).status_code, 404)

    def test_docs_and_archive_tables_render_papers_and_sizes_without_local_copies(self):
        Version.objects.bulk_create([
            Version(tree=tree, supported=supported, current=supported, testing=0,
                    reldate=date(2026, 11, 19), firstreldate=date(2026, 11, 19), eoldate=date(2031, 11, 13))
            for tree, supported in ((19, True), (9, False))
        ])
        for path, versions in (('/docs/', ('19', '20')), ('/docs/manuals/archive/', ('9.0',))):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                soup = BeautifulSoup(response.content, 'html.parser')
                links = soup.select('table a[href$=".pdf"]')
                expected = [pdf for version in versions for pdf in pdf_resources(version)]
                self.assertEqual([a['href'] for a in links], [pdf['url'] for pdf in expected])
                for link, pdf in zip(links, expected):
                    self.assertEqual(link.get_text(strip=True), pdf['label'])
                    self.assertEqual(link.find_next_sibling('span').get_text(), f"({filesizeformat(pdf['bytes'])})")
