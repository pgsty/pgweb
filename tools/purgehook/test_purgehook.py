from io import StringIO
from pathlib import Path
import runpy
import sys
from unittest import TestCase
from unittest.mock import patch


class PurgeHookTests(TestCase):
    @patch('pgweb.dbconfig.connect_pgweb')
    def test_data_manifest_and_stylesheet_purges(self, connect):
        files = 'data/tutorials.yaml\ndata/manual_pdfs.json\nmedia/css/pgsql.css\n'
        script = Path(__file__).with_name('purgehook.py')
        with patch.object(sys, 'stdin', StringIO(files)), patch.object(sys, 'path', sys.path[:]):
            runpy.run_path(str(script), run_name='__main__')
        connect.assert_called_once_with('pgweb-purgehook')
        conn = connect.return_value
        execute = conn.cursor.return_value.execute
        execute.assert_any_call("SELECT varnish_purge_xkey(%(key)s)", {'key': 'data_tutorials'})
        execute.assert_any_call("SELECT varnish_purge_xkey('pgdocs_pdf')")
        execute.assert_any_call("SELECT varnish_purge('^/dyncss/')")
        conn.commit.assert_called_once_with()
        conn.close.assert_called_once_with()
