import os
from tempfile import TemporaryDirectory
from unittest.mock import mock_open, patch

from django.test import SimpleTestCase, override_settings

from pgweb.util.contexts import _get_gitrev


@override_settings(DEBUG=False)
class ReleaseRevisionTests(SimpleTestCase):
    def test_file_deployment_uses_release_commit_for_assets(self):
        revision = '1234abcd' * 5
        with patch('builtins.open', side_effect=[FileNotFoundError, mock_open(read_data=revision + '\n')()]) as files:
            self.assertEqual(_get_gitrev(), revision[:8])
            files.assert_called_with('.release-revision')

    def test_missing_or_invalid_revision_uses_fallback(self):
        for marker in (FileNotFoundError, mock_open(read_data='not-a-commit')()):
            with patch('builtins.open', side_effect=[FileNotFoundError, marker]):
                self.assertEqual(_get_gitrev(), 'eeeeeeee')


class StaticFilesRouteTests(SimpleTestCase):
    def test_files_url_serves_file_from_static_checkout(self):
        with TemporaryDirectory() as static_root:
            fixture_path = os.path.join(static_root, 'documentation', 'pdf')
            os.makedirs(fixture_path)
            with open(os.path.join(fixture_path, 'sample.txt'), 'wb') as f:
                f.write(b'static payload')

            with override_settings(STATIC_CHECKOUT=static_root):
                response = self.client.get('/files/documentation/pdf/sample.txt')
                content = b''.join(response.streaming_content) if response.streaming else response.content

        self.assertEqual(response.status_code, 200)
        self.assertEqual(content, b'static payload')
