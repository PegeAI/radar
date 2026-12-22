import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch, MagicMock

ROOT = Path(__file__).resolve().parent
SCRIPT = ROOT / 'skills/radar-reader/scripts/radar_client.py'
SAMPLE = ROOT / 'examples/demo.jsonl'
spec = importlib.util.spec_from_file_location('reader', SCRIPT)
reader = importlib.util.module_from_spec(spec)
spec.loader.exec_module(reader)


class ReaderTests(unittest.TestCase):
    def setUp(self):
        self.page = json.loads(SAMPLE.read_text(encoding='utf8'))

    def test_cli_offline(self):
        result = subprocess.check_output(
            [sys.executable, '-B', str(SCRIPT), '--snapshot', str(SAMPLE),
             '--market', '海外'])
        self.assertEqual([x['key'] for x in json.loads(result)], ['demo-illustration'])

    def test_archive_and_expiry(self):
        first, second = self.page['items']
        first['validUntil'] = '2000-01-01T00:00:00Z'
        second['state'] = '已撤回'
        self.assertEqual(list(reader.active([self.page], {})), [])

    def test_dedup_and_filter(self):
        rows = list(reader.active([self.page, self.page], {'group': '平台激励'}))
        self.assertEqual([x['key'] for x in rows], ['demo-template'])

    def test_past_deadline_overrides_snapshot(self):
        self.page['items'][0]['deadline']='2000-01-01T00:00:00Z'
        self.assertEqual(len(list(reader.active([self.page],{}))),1)

    def test_unknown_version(self):
        self.page['version'] = '2.0'
        with self.assertRaises(ValueError):
            list(reader.active([self.page], {}))

    @patch.object(reader.http.client, 'HTTPConnection')
    def test_read_only_pages(self, connection):
        responses = []
        for offset, row in enumerate(self.page['items']):
            r = MagicMock(status=200)
            r.read.return_value = json.dumps(dict(self.page, items=[row], offset=offset,
                                                   nextOffset=1 if not offset else None)).encode()
            responses.append(r)
        conn = connection.return_value
        conn.getresponse.side_effect = responses
        self.assertEqual(len(list(reader.active(reader.pages({}), {}))), 2)
        for call in connection.call_args_list:
            self.assertEqual(call.args, ('127.0.0.1', 8736))
        self.assertEqual([call.args for call in conn.request.call_args_list],
                         [('GET', '/api/v1/opportunities?limit=50&offset='+str(i))
                          for i in range(2)])

    @patch.object(reader.http.client, 'HTTPConnection')
    def test_service_error(self, connection):
        connection.return_value.getresponse.return_value.status = 503
        with self.assertRaises(RuntimeError):
            list(reader.pages({}))


class ReaderAdditionalTests(unittest.TestCase):
    def setUp(self):
        self.page = json.loads(SAMPLE.read_text(encoding='utf8'))

    def test_combined_filters_require_all_fields(self):
        rows = list(reader.active([self.page], {
            'market': '海外', 'kind': '全球商机', 'group': '创意资产',
            'key': 'demo-illustration',
        }))
        self.assertEqual([row['key'] for row in rows], ['demo-illustration'])
        self.assertEqual(list(reader.active([self.page], {
            'market': '海外', 'group': '平台激励',
        })), [])

    def test_inactive_duplicate_does_not_hide_active_revision(self):
        original = self.page['items'][0]
        expired = dict(original, revision=1, validUntil='2000-01-01T00:00:00Z')
        withdrawn = dict(original, revision=2, state='已撤回')
        current = dict(original, revision=3)
        later = dict(original, revision=4)
        pages = [dict(self.page, items=[expired, withdrawn]),
                 dict(self.page, items=[current, later])]
        self.assertEqual(list(reader.active(pages, {})), [current])

    def test_cli_no_match_outputs_empty_json_array(self):
        result = subprocess.run(
            [sys.executable, '-B', str(SCRIPT), '--snapshot', str(SAMPLE),
             '--key', 'missing-demo-key'],
            capture_output=True, text=True, encoding='utf8', check=True)
        self.assertEqual(json.loads(result.stdout), [])
        self.assertEqual(result.stderr, '')


class OnlineCompatibilityTests(unittest.TestCase):
    def setUp(self):
        self.page = json.loads(SAMPLE.read_text(encoding='utf8'))

    def response(self, page=None, status=200, body=None):
        response = MagicMock(status=status)
        response.length = None
        response.read.return_value = (body if body is not None else
                                      json.dumps(page).encode('utf-8'))
        return response

    def test_https_pages_read_only_and_deduplicate(self):
        domestic, first = self.page['items']
        second = dict(domestic, market='海外')
        pages = [dict(self.page, items=[first], nextOffset=1),
                 dict(self.page, items=[first, second], nextOffset=None)]
        with patch.object(reader.http.client, 'HTTPSConnection') as connection:
            conn = connection.return_value
            conn.getresponse.side_effect = [self.response(p) for p in pages]
            rows = list(reader.active(reader.pages({'market': '海外'}, online=True),
                                      {'market': '海外'}, online=True))
            self.assertEqual([r['key'] for r in rows], ['demo-illustration', 'demo-template'])
            for call in connection.call_args_list:
                self.assertEqual(call.args[:2], ('pegeai.com', 443))
                self.assertGreater(call.kwargs['timeout'], 0)
            from urllib.parse import urlsplit, parse_qs
            for index, call in enumerate(conn.request.call_args_list):
                self.assertEqual(len(call.args), 2)
                self.assertEqual(call.args[0], 'GET')
                url = urlsplit(call.args[1])
                self.assertEqual(url.path, '/api/v1/opportunities')
                self.assertEqual(parse_qs(url.query), {
                    'market': ['海外'], 'limit': ['50'], 'offset': [str(index)]})
                self.assertFalse(call.kwargs)
            self.assertEqual(conn.close.call_count, 2)

    def test_non_success_and_redirect_are_rejected(self):
        for status in (301, 302, 307, 400, 429, 503):
            with self.subTest(status=status), patch.object(
                    reader.http.client, 'HTTPSConnection') as connection:
                connection.return_value.getresponse.return_value = self.response(status=status)
                with self.assertRaises(RuntimeError):
                    list(reader.pages({}, online=True))
                self.assertEqual(connection.call_count, 1)
                connection.return_value.close.assert_called_once()

    def test_timeout_closes_connection(self):
        with patch.object(reader.http.client, 'HTTPSConnection') as connection:
            connection.return_value.getresponse.side_effect = TimeoutError()
            with self.assertRaises(TimeoutError):
                list(reader.pages({}, online=True))
            connection.return_value.close.assert_called_once()

    def test_malformed_and_oversized_responses(self):
        for body in (b'{', b'\xff', b'x' * 2_000_001):
            with self.subTest(size=len(body)), patch.object(
                    reader.http.client, 'HTTPSConnection') as connection:
                connection.return_value.getresponse.return_value = self.response(body=body)
                with self.assertRaises((ValueError, KeyError)):
                    list(reader.pages({}, online=True))

    def test_stalled_pagination(self):
        with patch.object(reader.http.client, 'HTTPSConnection') as connection:
            connection.return_value.getresponse.return_value = self.response(
                dict(self.page, nextOffset=0))
            with self.assertRaises(ValueError):
                list(reader.pages({}, online=True))

    def test_missing_fields_and_unknown_fields(self):
        row = dict(self.page['items'][0], futureField={'note': 'synthetic'})
        self.assertEqual(list(reader.active([dict(self.page, items=[row])], {},
                                            online=True)), [row])
        for field in ('key', 'state', 'validUntil'):
            broken = dict(row)
            del broken[field]
            with self.subTest(field=field), self.assertRaises((KeyError, ValueError)):
                list(reader.active([dict(self.page, items=[broken])], {}, online=True))

    def test_expired_archived_and_empty(self):
        first, second = self.page['items']
        expired = dict(first, deadline='2000-01-01T00:00:00Z')
        archived = dict(second, state='已撤回')
        self.assertEqual(list(reader.active(
            [dict(self.page, items=[expired, archived])], {}, online=True)), [])
        self.assertEqual(list(reader.active(
            [dict(self.page, items=[])], {}, online=True)), [])

    def test_source_flags_are_exclusive(self):
        result = subprocess.run([sys.executable, '-B', str(SCRIPT), '--online',
                                 '--snapshot', str(SAMPLE)], capture_output=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(result.stdout, b'')

    def test_online_errors_never_return_sample(self):
        from contextlib import redirect_stdout, redirect_stderr
        from io import StringIO
        for failure, expected in ((TimeoutError(), 3), (ValueError(), 4)):
            with self.subTest(failure=type(failure)), patch.object(
                    reader, 'pages', side_effect=failure), patch.object(
                    sys, 'argv', ['reader', '--online']):
                out, err = StringIO(), StringIO()
                with redirect_stdout(out), redirect_stderr(err):
                    self.assertEqual(reader.main(), expected)
                self.assertEqual(out.getvalue(), '')
                self.assertTrue(err.getvalue())
