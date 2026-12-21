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
