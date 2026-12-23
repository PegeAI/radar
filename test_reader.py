import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
import zipfile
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


class SkillZipTests(unittest.TestCase):
    """Standalone Skill ZIP packaging: whitelist, contents and failure paths."""

    def setUp(self):
        import tempfile
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.destination = Path(self.tmp.name) / 'skill.zip'
        self.check = importlib.util.spec_from_file_location(
            'check_bundle', ROOT / 'check_bundle.py')
        bundle = importlib.util.module_from_spec(self.check)
        self.check.loader.exec_module(bundle)
        self.check = bundle

    def whitelist(self):
        return {key for key in self.check.SKILL_PACKAGE}

    def test_build_skill_zip_contains_exactly_five_whitelisted_files(self):
        digest = self.check.build_skill_zip(self.destination)
        self.assertTrue(self.destination.exists())
        with zipfile.ZipFile(self.destination) as archive:
            names = sorted(archive.namelist())
            self.assertEqual(names, [
                'radar-reader/LICENSE',
                'radar-reader/NOTICE.md',
                'radar-reader/SKILL.md',
                'radar-reader/agents/openai.yaml',
                'radar-reader/scripts/radar_client.py',
            ])
            for name in names:
                source = 'skills/radar-reader/' + name[len('radar-reader/'):] if not name.startswith('radar-reader/SKILL') else 'skills/radar-reader/SKILL.md'
                if name in ('radar-reader/LICENSE',):
                    source = 'LICENSE'
                if name == 'radar-reader/NOTICE.md':
                    source = 'NOTICE.md'
                self.assertEqual(archive.read(name), (ROOT / source).read_bytes(),
                                 msg=name)
        self.assertEqual(digest, hashlib.sha256(self.destination.read_bytes()).hexdigest())
        self.assertRegex(digest, r'^[0-9a-f]{64}$')

    def test_skill_zip_whitelist_is_subset_of_bundle_and_unique(self):
        whitelist = self.whitelist()
        self.assertEqual(len(whitelist), 5)
        self.assertTrue(whitelist.issubset(self.check.FILES))
        self.assertEqual(len(set(self.check.SKILL_PACKAGE.values())), 5)
        self.assertEqual(self.check.check_skill_whitelist(), sorted(self.check.SKILL_ARCHIVE_PATHS))

    def test_build_rejects_unexpected_repository_file(self):
        stranger = ROOT / 'stranger.txt'
        stranger.write_text('synthetic', encoding='utf-8')
        self.addCleanup(stranger.unlink)
        with self.assertRaises(ValueError):
            self.check.build_skill_zip(self.destination)
        self.assertFalse(self.destination.exists())

    def test_build_rejects_skill_file_outside_bundle_whitelist(self):
        original = dict(self.check.SKILL_PACKAGE)
        self.check.SKILL_PACKAGE['README.md'] = 'README.md'
        self.addCleanup(self.check.SKILL_PACKAGE.clear)
        self.addCleanup(self.check.SKILL_PACKAGE.update, original)
        with self.assertRaises(ValueError):
            self.check.build_skill_zip(self.destination)
        self.assertFalse(self.destination.exists())

    def test_build_rejects_wrong_archive_layout(self):
        original = dict(self.check.SKILL_PACKAGE)
        self.check.SKILL_PACKAGE['LICENSE'] = 'license.txt'
        self.addCleanup(self.check.SKILL_PACKAGE.clear)
        self.addCleanup(self.check.SKILL_PACKAGE.update, original)
        with self.assertRaises(ValueError):
            self.check.build_skill_zip(self.destination)
        self.assertFalse(self.destination.exists())

    def test_verify_rejects_missing_entry(self):
        self.check.build_skill_zip(self.destination)
        pruned = Path(self.tmp.name) / 'pruned.zip'
        with zipfile.ZipFile(self.destination) as archive:
            kept = [info for info in archive.infolist()
                    if info.filename != 'radar-reader/NOTICE.md']
            with zipfile.ZipFile(pruned, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in kept:
                    out.writestr(info, archive.read(info))
        self.addCleanup(pruned.unlink, missing_ok=True)
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(pruned)

    def test_verify_rejects_extra_entry(self):
        self.check.build_skill_zip(self.destination)
        bloated = Path(self.tmp.name) / 'bloated.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(bloated, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    out.writestr(info, archive.read(info))
                out.writestr('radar-reader/EXTRA.md', 'synthetic')
        self.addCleanup(bloated.unlink, missing_ok=True)
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(bloated)

    def test_verify_rejects_top_level_drift(self):
        self.check.build_skill_zip(self.destination)
        moved = Path(self.tmp.name) / 'moved.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(moved, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    out.writestr(info.filename.replace('radar-reader/', 'skills/radar-reader/'),
                                 archive.read(info))
        self.addCleanup(moved.unlink, missing_ok=True)
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(moved)

    def test_verify_rejects_corrupt_archive(self):
        self.check.build_skill_zip(self.destination)
        corrupt = Path(self.tmp.name) / 'corrupt.zip'
        payload = self.destination.read_bytes()
        corrupt.write_bytes(payload[:len(payload) // 2] + payload[len(payload) // 2 + 20:])
        self.addCleanup(corrupt.unlink, missing_ok=True)
        with self.assertRaises((ValueError, zipfile.BadZipFile)):
            self.check.verify_skill_zip(corrupt)

    def test_cli_skill_zip_writes_archive_and_digest(self):
        import tempfile
        output = Path(tempfile.mkdtemp()) / 'cli-skill.zip'
        self.addCleanup(output.unlink, missing_ok=True)
        script = ROOT / 'check_bundle.py'
        result = subprocess.run([sys.executable, '-B', str(script), '--skill-zip', str(output)],
                                capture_output=True, text=True, encoding='utf-8', check=True)
        self.assertTrue(output.exists())
        self.assertIn('SHA-256:', result.stdout)
        digest = result.stdout.split('SHA-256:', 1)[1].strip().splitlines()[0]
        self.assertEqual(hashlib.sha256(output.read_bytes()).hexdigest(), digest)

    def test_review_zip_mode_is_unchanged(self):
        review = ROOT.parent / 'radar-reader-review.zip'
        self.addCleanup(review.unlink, missing_ok=True)
        subprocess.run([sys.executable, '-B', str(ROOT / 'check_bundle.py'), '--zip'],
                       capture_output=True, text=True, check=True)
        with zipfile.ZipFile(review) as archive:
            names = archive.namelist()
        self.assertTrue(all(name.startswith('radar-reader/') for name in names))
        self.assertIn('radar-reader/skills/radar-reader/SKILL.md', names)
        self.assertIn('radar-reader/examples/demo.jsonl', names)
