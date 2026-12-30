import hashlib
import importlib.util
import json
from pathlib import Path
import stat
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


class CatalogTests(unittest.TestCase):
    def setUp(self):
        import tempfile
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.folder = Path(tmp.name)
        self.now = reader.utc('2026-03-01T00:00:00Z').timestamp()
        sample = dict(id='demo-call', title='Demo', summary='Fictional call', track='dynamic',
                      kind='incentive', group=None, market=None, region=None, eligibility=None,
                      firstSeenAt='2026-02-28T00:00:00Z',
                      sources=[dict(url='https://studio.example/demo', type='primary', supports='demo')],
                      verification='verified', verifiedAt='2026-03-01T00:00:00Z',
                      reviewAt='2026-03-04T00:00:00Z', deadlineType='unknown',
                      deadlineAt=None, lifecycle='active')
        self.rows = [
            sample,
            dict(sample, id='demo-guide', track='long_term', reviewAt='2026-03-31T00:00:00Z'),
            dict(sample, id='demo-pending', track='long_term', reviewAt=None, verifiedAt=None,
                 verification='pending', sources=[]),
        ]
        self.files = {}
        self.publish('v1', self.rows)
        self.fetch = MagicMock(side_effect=self.files.__getitem__)

    def publish(self, version, rows, withdrawn=()):
        header = dict(formatVersion=1, catalogVersion=version, publishedAt='2026-03-01T00:00:00Z')
        doc = dict(header, items=rows, withdrawals=[dict(id=k, lifecycle='withdrawn') for k in withdrawn])
        filename = 'catalog-' + version + '.json'
        data = json.dumps(doc).encode()
        self.files[filename] = data
        manifest = dict(header, file=filename, sha256=hashlib.sha256(data).hexdigest(),
                        itemCount=len(rows), withdrawalCount=len(withdrawn))
        self.files['manifest.json'] = json.dumps(manifest).encode()

    def query(self, view='default', **filters):
        return reader.catalog_query(view, filters, self.folder, lambda: self.now, self.fetch)

    def test_public_signals_preserve_precision_and_expiry(self):
        row = dict(key='sample-signal', url='https://studio.example/demo', first='2026-02-28',
                   title='Fictional lead', summary='An explicitly unverified fixture', sourceLabel='Sample',
                   sourceKind='repost', status='unverified', market='海外', validUntil='2026-03-02T00:00:00Z')
        data = dict(last='2026-03-01T00:00:00Z', rows=[row])
        get = MagicMock(return_value=json.dumps(data).encode())
        self.assertEqual(reader.signals_query({}, lambda: self.now, get), data)
        get.assert_called_once_with('/api/signals')
        self.assertEqual(reader.signals_query({}, lambda: self.now+86400, get)['rows'], [])
        row['url'] = 'https://pegeai.com/private'
        get.return_value = json.dumps(data).encode()
        with self.assertRaises(ValueError):
            reader.signals_query({}, lambda: self.now, get)

    def test_signals_accept_standalone_campaign_root_without_loosening_boards(self):
        row = dict(key='sample-root-lead', url='https://campaign.example/', first='2026-02-28',
                   title='Fictional lead', summary='An explicitly unverified fixture', sourceLabel='Sample',
                   sourceKind='original', status='unverified', market='海外', validUntil='2026-03-02T00:00:00Z')
        data = dict(last='2026-03-01T00:00:00Z', rows=[row])
        for url in ('https://campaign.example/', 'https://campaign.example',
                    'https://campaign.example/?id=demo', 'https://campaign.example/news/2026?id=demo'):
            with self.subTest(url=url):
                row['url'] = url
                self.assertEqual(reader.signals_query({}, lambda: self.now,
                    MagicMock(return_value=json.dumps(data).encode())), data)
        for root in ('https://campaign.example/', 'https://campaign.example'):
            with self.assertRaises(ValueError):
                reader.source_link(root)
        reader.source_link('https://campaign.example/news')

    def test_signal_source_links_reject_unsafe_hosts_paths_and_queries(self):
        for url in ('http://campaign.example/', 'https://campaign.example:443/',
                    'https://name@campaign.example/', 'https://campaign.example/#fragment',
                    'https://campaign.example/\\wrong', 'https://campaign.example/%2e%2e/',
                    'https://campaign.example/../', 'https://campaign.example/a/./b',
                    'https://campaign.example/?token=demo', 'https://campaign.example/?id=',
                    'https://campaign.example/?id=demo&ID=again', 'https://campaign.example/?id=demo&bad',
                    'https://campaign.example/?id=has%20space', 'https://campaign.example/?',
                    'https://127.0.0.1/', 'https://localhost/', 'https://service.internal/',
                    'https://service.local/', 'https://campaign..example/', 'https://bad-.example/',
                    'https://pegeai.com/', 'https://private.pegeai.com/'):
            with self.subTest(url=url), self.assertRaises(ValueError):
                reader.signal_source_link(url)

    def test_boards_bind_the_live_catalog_and_verify_evidence(self):
        axis = ['fictional', 'CN', 'CN', 'CN', 'zh', 'opportunity', 'joined', 'people',
                'cumulative', None, '2026-02-28T23:59:59Z']
        digest = hashlib.sha256(json.dumps(axis, separators=(',', ':')).encode()).hexdigest()[:16]
        identity = dict(opportunityId='demo-call', title='Demo', opportunityUrl='https://studio.example/demo',
                        revision=1, sourceUrl='https://studio.example/demo', platform='fictional',
                        validUntil='2026-03-01T22:00:00Z')
        hot = dict(identity, **{k: v for k, v in zip(reader.BOARD_AXIS, axis) if k != 'platform'},
                   observedAt='2026-02-28T23:59:59Z', rank=0, group=digest, value=0)
        event = dict(identity, occurredAt='2026-02-28T22:00:00Z', eventType='published')
        boards = dict(version='opportunity-boards/1', catalogVersion='v1', publishedAt='2026-03-01T00:00:00Z',
                      feedLast='2026-03-01T00:00:00.000000+00:00', validUntil=identity['validUntil'],
                      hot=[hot], rising=[], events=[event])

        def rehash():
            packed = json.dumps(boards, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()
            return json.dumps(dict(boards, batch=hashlib.sha256(packed).hexdigest())).encode()

        self.files['boards.json'] = rehash()

        def get(path, **kw):
            return self.files[path.rsplit('/', 1)[-1]]

        self.assertEqual(reader.board_query('hot', {}, get=get, clock=lambda: self.now)['items'][0]['observation'], hot)
        self.assertEqual(reader.board_query('events', {}, get=get, clock=lambda: self.now)['items'][0]['event'], event)
        for field, wrong in [('eventType', 'reviewed'), ('occurredAt', '2026-02-28T00:00:00Z')]:
            with self.subTest(field=field):
                old = event[field]
                event[field] = wrong
                self.files['boards.json'] = rehash()
                with self.assertRaises(ValueError):
                    reader.board_query('events', {}, get=get, clock=lambda: self.now)
                event[field] = old
        self.files['boards.json'] = rehash()
        self.publish('v2', self.rows)
        with self.assertRaises(ValueError):
            reader.board_query('hot', {}, get=get, clock=lambda: self.now)

    def local(self, **options):
        return reader.catalog_query('default', {}, self.folder, lambda: self.now, self.fetch, **options)

    def test_keywords_paging_and_first_party_links(self):
        self.rows[0].update(title='ＤＥＭＯ 画笔', group='创意资产', market='海外')
        self.rows[2].update(id='stable-p05', title='Demo 模板', market='海外')
        self.publish('v2', self.rows)
        result = self.local(query='demo 海外', limit=1)
        self.assertEqual((result['total'], result['shown'], result['nextOffset']), (2, 1, 1))
        self.assertEqual(result['items'][0]['detailUrl'], 'https://pegeai.com/opportunity/live-demo-call')
        page2 = self.local(query='demo 海外', limit=1, offset=1)
        self.assertEqual(page2['items'][0]['detailUrl'], 'https://pegeai.com/opportunity/p05')
        self.assertIsNone(page2['nextOffset'])
        self.assertEqual(self.local(query='画笔 创意资产')['total'], 1)
        self.assertEqual(self.local(query='画笔 模板')['total'], 0)
        self.assertEqual(self.local(offset=25)['shown'], 0)
        self.assertEqual([c.args for c in self.fetch.call_args_list], [('manifest.json',), ('catalog-v2.json',)])
        self.assertNotIn('detailUrl', reader.with_detail(dict(self.rows[0], id='../private')))
        self.assertNotIn('detailUrl', reader.with_detail(dict(self.rows[1], id='unknown')))
        self.assertEqual(result['publishedAt'], '2026-03-01T00:00:00Z')

    def test_explicit_refresh_does_not_use_stale_cache(self):
        self.query()
        self.assertEqual(self.local(refresh=True)['status'], 'refreshed')
        self.assertEqual(self.fetch.call_count, 3)
        self.fetch.side_effect = OSError()
        with self.assertRaises(OSError):
            self.local(refresh=True)
        self.assertEqual(self.query()['status'], 'cached')

    def test_new_withdrawal_manifest_invalidates_old_snapshot_before_download(self):
        self.query()
        self.publish('v2', self.rows[1:], ['demo-call'])
        changed = dict(self.files)
        self.fetch.side_effect = [changed['manifest.json'], OSError()]
        with self.assertRaises(OSError):
            self.local(refresh=True)
        self.fetch.side_effect = OSError()
        with self.assertRaises(OSError):
            self.query()
        self.publish('v1', self.rows)
        self.fetch.side_effect = self.files.__getitem__
        with self.assertRaises(ValueError):
            self.query()
        self.fetch.side_effect = changed.__getitem__
        self.assertEqual(self.query(key='demo-call')['total'], 0)
        self.assertEqual(self.query('history')['items'], [dict(id='demo-call', lifecycle='withdrawn')])

    def test_retired_file_refetches_manifest_once(self):
        old = self.files['manifest.json']
        self.publish('v2', self.rows[1:], ['demo-call'])
        self.fetch.side_effect = [old, reader.RadarHTTPError(), self.files['manifest.json'],
                                  self.files['catalog-v2.json']]
        self.assertEqual(self.query()['catalogVersion'], 'v2')
        self.assertEqual(self.fetch.call_count, 4)

    def test_fixed_deadlines_use_exclusive_boundary(self):
        self.rows[0].update(deadlineType='fixed', deadlineAt='2026-03-03T00:00:00Z')
        self.rows[1].update(deadlineType='fixed', deadlineAt='2026-03-02T00:00:00Z')
        self.publish('v2', self.rows)
        self.assertEqual([r['id'] for r in self.local(ending_within=2)['items']], ['demo-guide', 'demo-call'])
        self.now += 86400
        self.assertEqual([r['id'] for r in self.local(ending_within=1)['items']], ['demo-call'])
        self.now += 86400
        self.assertEqual(self.local(ending_within=10)['items'], [])

    def test_catalog_cli_local_flags_only(self):
        from io import StringIO
        for args in (['--online', '--query', 'demo'], ['--online', '--offset', '0'],
                     ['--catalog', '--view', 'history', '--ending-within', '1'],
                     ['--catalog', '--limit', '0'], ['--catalog', '--offset', '-1'],
                     ['--catalog', '--kind', '全球商机'], ['--catalog', '--query', '  ']):
            with self.subTest(args=args), patch.object(sys, 'argv', ['reader'] + args), \
                    patch.object(sys, 'stderr', StringIO()), self.assertRaises(SystemExit) as exc:
                reader.main()
            self.assertEqual(exc.exception.code, 2)
        with patch.object(sys, 'argv', ['reader', '--catalog', '--query', 'demo', '--kind', '平台激励',
                                       '--group', 'AI 创作', '--limit', '3', '--refresh']), \
                patch.object(reader, 'catalog_query', return_value={}) as query, \
                patch.object(sys, 'stdout', StringIO()):
            self.assertEqual(reader.main(), 0)
        self.assertEqual(query.call_args.args[1], {'kind': 'incentive', 'group': 'AI创作'})
        self.assertEqual(query.call_args.kwargs['query'], 'demo')
        self.assertTrue(query.call_args.kwargs['refresh'])

    @patch.object(reader.http.client, 'HTTPSConnection')
    def test_forced_reads_revalidate_only_the_fixed_manifest(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status, response.length = 200, 2
        response.read.return_value = b'{}'
        reader.catalog_get('manifest.json', refresh=True)
        connection.return_value.request.assert_called_once_with(
            'GET', '/catalog/manifest.json', headers={'Cache-Control': 'no-cache'})

    def test_reject_modified_cache_and_clock_regression(self):
        import sqlite3
        from contextlib import closing
        self.query()
        self.now -= 1
        with self.assertRaises(ValueError):
            self.query()
        self.now += 2
        with closing(sqlite3.connect(self.folder / 'catalog.sqlite3')) as db, db:
            db.execute("UPDATE snapshot SET data=?", (b'{}',))
        with self.assertRaises(ValueError):
            self.query()

    def test_pending_override_before_review_date(self):
        self.rows[1]['verification'] = 'pending'
        self.publish('v2', self.rows)
        self.assertEqual(self.query(key='demo-guide')['total'], 1)
        self.assertEqual(self.query('verified', key='demo-guide')['items'], [])
        self.now += 300
        self.fetch.side_effect = OSError()
        self.assertEqual(self.query(key='demo-guide')['items'], [])

    def test_exact_filters_and_local_key(self):
        self.assertEqual(self.query()['total'], 3)
        self.assertEqual(self.query('verified')['total'], 2)
        self.assertEqual(self.query(market='海外')['items'], [])
        self.assertEqual(self.query(key='demo-call')['total'], 1)
        self.assertEqual([c.args for c in self.fetch.call_args_list], [('manifest.json',), ('catalog-v1.json',)])

    def test_independent_expiry_and_deadline(self):
        self.rows[0].update(deadlineType='fixed', deadlineAt='2026-03-05T00:00:00Z')
        self.publish('v2', self.rows)
        self.now += 72 * 3600
        self.assertEqual(self.query()['total'], 2)
        row = self.query('history')['items'][0]
        self.assertEqual((row['verification'], row['lifecycle']), ('pending', 'expired'))
        self.now += 86400
        self.assertEqual(self.query('history')['items'][0]['lifecycle'], 'ended')
        self.now += 26 * 86400
        self.assertEqual(self.query('verified')['total'], 0)
        self.assertEqual(self.query()['total'], 2)

    def test_revalidation_and_offline_cutoff(self):
        self.query()
        self.now += 299
        self.assertEqual(self.query()['status'], 'cached')
        self.assertEqual(self.fetch.call_count, 2)
        self.now += 1
        self.assertEqual(self.query()['status'], 'refreshed')
        self.assertEqual(self.fetch.call_count, 3)
        self.fetch.side_effect = OSError()
        self.now += 3599
        offline = self.query()
        self.assertEqual((offline['status'], offline['total']), ('offline', 2))
        with self.assertRaises(OSError):
            self.query('history')
        self.now += 1
        with self.assertRaises(OSError):
            self.query()

    def test_offline_never_extends_deadline(self):
        self.rows[0].update(deadlineType='fixed', deadlineAt='2026-03-01T00:05:00Z')
        self.publish('v1', self.rows)
        self.query()
        self.now += 300
        self.fetch.side_effect = OSError()
        self.assertEqual(self.query(key='demo-call')['items'], [])

    def test_withdrawals_survive_restarts_and_stale_responses(self):
        self.query()
        self.now += 300
        self.publish('v2', self.rows[1:], ['demo-call'])
        self.assertEqual(self.query(key='demo-call')['items'], [])
        self.assertEqual(self.query('history')['items'], [{'id':'demo-call', 'lifecycle':'withdrawn'}])
        self.assertEqual(self.query('history', kind='channel')['items'], [])
        self.assertEqual(self.query('history', key='demo-call')['total'], 1)
        self.assertEqual(self.query('history', key='demo-guide')['total'], 0)
        self.now += 300
        self.publish('v1', self.rows)
        with self.assertRaises(ValueError):
            self.query()
        self.fetch.side_effect = OSError()
        self.assertEqual(self.query(key='demo-call')['items'], [])

    def test_gone_invalidates_even_if_server_later_unreachable(self):
        self.query()
        self.now += 300
        self.fetch.side_effect = reader.RadarHTTPError()
        with self.assertRaises(reader.RadarHTTPError):
            self.query()
        self.fetch.side_effect = OSError()
        with self.assertRaises(OSError):
            self.query()

    def test_parallel_refresh_is_coalesced(self):
        from concurrent.futures import ThreadPoolExecutor
        with ThreadPoolExecutor(5) as pool:
            results = list(pool.map(lambda _: self.query(), range(10)))
        self.assertTrue(all(result['total'] == 3 for result in results))
        self.assertEqual(self.fetch.call_count, 2)

    def test_invalid_snapshots_and_file_paths(self):
        for changes in (dict(file='../demo.json'), dict(sha256='a'*64), dict(itemCount=99),
                        dict(formatVersion=True), dict(extra='unexpected')):
            with self.subTest(changes=changes):
                self.publish('v1', self.rows)
                m = json.loads(self.files['manifest.json'])
                self.files['manifest.json'] = json.dumps(dict(m, **changes)).encode()
                with self.assertRaises(ValueError):
                    self.query()
        self.files['manifest.json'] = b'{"a":1,"a":2}'
        with self.assertRaises(ValueError):
            self.query()
        for bad in (dict(id='abc'), dict(sources=[]), dict(extra=1), dict(reviewAt=None),
                    dict(deadlineType='fixed'), dict(lifecycle='withdrawn')):
            with self.subTest(bad=bad):
                self.publish('v1', [dict(self.rows[0], **bad)])
                with self.assertRaises(ValueError):
                    self.query()

    def test_changed_data_cannot_reuse_version(self):
        self.query()
        self.now += 300
        self.publish('v1', [])
        with self.assertRaises(ValueError):
            self.query()

    @patch.object(reader.http.client, 'HTTPSConnection')
    def test_fixed_https_only(self, connection):
        response = connection.return_value.getresponse.return_value
        response.status, response.length = 200, 2
        response.read.return_value = b'{}'
        self.assertEqual(reader.catalog_get('manifest.json'), b'{}')
        connection.assert_called_once_with('pegeai.com', 443, timeout=6)
        connection.return_value.request.assert_called_once_with('GET', '/catalog/manifest.json')
        response.status = 302
        with self.assertRaises(OSError):
            reader.catalog_get('manifest.json')
        response.status = 410
        with self.assertRaises(reader.RadarHTTPError):
            reader.catalog_get('manifest.json')

    def test_catalog_failure_does_not_fall_back(self):
        from io import StringIO
        with patch.object(sys, 'argv', ['reader', '--catalog']), patch.object(
                reader, 'catalog_query', side_effect=ValueError()), patch.object(reader, 'pages') as pages, \
                patch.object(sys, 'stdout', StringIO()) as out, patch.object(sys, 'stderr', StringIO()):
            self.assertEqual(reader.main(), 4)
            self.assertEqual(out.getvalue(), '')
            pages.assert_not_called()


class SkillZipTests(unittest.TestCase):
    """Standalone Skill ZIP packaging: whitelist, contents and failure paths.

    Every test works inside its own temporary directory via the ``root``
    parameter; nothing under the repository or beside it is written, so
    pre-existing files are never overwritten or removed.
    """

    def setUp(self):
        import shutil
        import tempfile
        self.tmp = Path(tempfile.mkdtemp(prefix='skill-zip-tests-'))
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)
        self.destination = self.tmp / 'skill.zip'
        spec = importlib.util.spec_from_file_location(
            'check_bundle', ROOT / 'check_bundle.py')
        self.check = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(self.check)

    def synthetic_tree(self):
        """Minimal repo clone (every approved file) inside the temp dir."""
        import shutil
        root = self.tmp / 'repo'
        for source in self.check.FILES:
            target = root / source
            target.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / source, target)
        return root

    def whitelist(self):
        return {key for key in self.check.SKILL_PACKAGE}

    def test_reviewed_readme_images_are_exact_and_not_in_skill_zip(self):
        root = self.synthetic_tree()
        paths = self.check.DOC_IMAGE_SHA256
        self.assertEqual(len(paths), 3)
        self.assertTrue(set(paths).issubset(self.check.inventory(root)))
        self.assertTrue(set(paths).isdisjoint(self.check.SKILL_PACKAGE))
        for path, digest in paths.items():
            self.assertEqual(hashlib.sha256((root / path).read_bytes()).hexdigest(), digest)
        path = root / next(iter(paths))
        path.write_bytes(path.read_bytes() + b'unreviewed')
        with self.assertRaisesRegex(ValueError, 'Unreviewed documentation image'):
            self.check.inventory(root)

    def test_extra_documentation_image_is_not_in_allowlist(self):
        root = self.synthetic_tree()
        (root / 'docs/assets/extra.webp').write_bytes(b'RIFF0000WEBP')
        with self.assertRaisesRegex(ValueError, 'Unexpected file or link'):
            self.check.inventory(root)

    def test_build_skill_zip_contains_exactly_five_whitelisted_files(self):
        root = self.synthetic_tree()
        digest = self.check.build_skill_zip(self.destination, root)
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
                source = {target: src for src, target in self.check.SKILL_PACKAGE.items()}[name[len('radar-reader/'):]]
                self.assertEqual(archive.read(name), (root / source).read_bytes(),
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
        root = self.synthetic_tree()
        stranger = root / 'stranger.txt'
        stranger.write_text('synthetic', encoding='utf-8')
        with self.assertRaises(ValueError):
            self.check.build_skill_zip(self.destination, root)
        self.assertFalse(self.destination.exists())

    def test_build_rejects_skill_file_outside_bundle_whitelist(self):
        root = self.synthetic_tree()
        original = dict(self.check.SKILL_PACKAGE)
        self.check.SKILL_PACKAGE['README.md'] = 'README.md'
        self.addCleanup(self.check.SKILL_PACKAGE.clear)
        self.addCleanup(self.check.SKILL_PACKAGE.update, original)
        with self.assertRaises(ValueError):
            self.check.build_skill_zip(self.destination, root)
        self.assertFalse(self.destination.exists())

    def test_build_rejects_wrong_archive_layout(self):
        root = self.synthetic_tree()
        original = dict(self.check.SKILL_PACKAGE)
        self.check.SKILL_PACKAGE['LICENSE'] = 'license.txt'
        self.addCleanup(self.check.SKILL_PACKAGE.clear)
        self.addCleanup(self.check.SKILL_PACKAGE.update, original)
        with self.assertRaises(ValueError):
            self.check.build_skill_zip(self.destination, root)
        self.assertFalse(self.destination.exists())

    def test_verify_rejects_missing_entry(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        pruned = self.tmp / 'pruned.zip'
        with zipfile.ZipFile(self.destination) as archive:
            kept = [info for info in archive.infolist()
                    if info.filename != 'radar-reader/NOTICE.md']
            with zipfile.ZipFile(pruned, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in kept:
                    out.writestr(info, archive.read(info))
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(pruned, root)

    def test_verify_rejects_extra_entry(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        bloated = self.tmp / 'bloated.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(bloated, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    out.writestr(info, archive.read(info))
                out.writestr('radar-reader/EXTRA.md', 'synthetic')
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(bloated, root)

    def test_verify_rejects_top_level_drift(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        moved = self.tmp / 'moved.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(moved, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    out.writestr(info.filename.replace('radar-reader/', 'skills/radar-reader/'),
                                 archive.read(info))
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(moved, root)

    def test_verify_rejects_corrupt_archive(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        corrupt = self.tmp / 'corrupt.zip'
        payload = self.destination.read_bytes()
        corrupt.write_bytes(payload[:len(payload) // 2] + payload[len(payload) // 2 + 20:])
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(corrupt, root)

    def test_verify_rejects_symlink_entry(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        linked = self.tmp / 'linked.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(linked, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    out.writestr(info, archive.read(info))
                out.writestr('radar-reader/agents/link.yaml', 'synthetic')
        with zipfile.ZipFile(linked, 'a') as patch:
            info = patch.getinfo('radar-reader/agents/link.yaml')
            info.external_attr = (stat.S_IFLNK | 0o777) << 16
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(linked, root)

    def test_verify_rejects_non_regular_entry(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        special = self.tmp / 'special.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(special, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    out.writestr(info, archive.read(info))
                out.writestr('radar-reader/agents/fifo.yaml', 'synthetic')
        with zipfile.ZipFile(special, 'a') as patch:
            info = patch.getinfo('radar-reader/agents/fifo.yaml')
            info.external_attr = (stat.S_IFIFO | 0o644) << 16
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(special, root)

    def test_verify_rejects_directory_entry(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        listed = self.tmp / 'listed.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(listed, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    out.writestr(info, archive.read(info))
                out.writestr(zipfile.ZipInfo('radar-reader/agents/'), '')
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(listed, root)

    def test_verify_rejects_tampered_entry(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        tampered = self.tmp / 'tampered.zip'
        with zipfile.ZipFile(self.destination) as archive:
            with zipfile.ZipFile(tampered, 'w', zipfile.ZIP_DEFLATED) as out:
                for info in archive.infolist():
                    payload = archive.read(info)
                    if info.filename == 'radar-reader/LICENSE':
                        payload = payload + b'\n'
                    out.writestr(info, payload)
        with self.assertRaises(ValueError):
            self.check.verify_skill_zip(tampered, root)

    def test_verify_accepts_built_archive(self):
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        self.check.verify_skill_zip(self.destination, root)  # must not raise

    def test_cli_skill_zip_writes_archive_and_digest(self):
        root = self.synthetic_tree()
        output = self.tmp / 'cli' / 'cli-skill.zip'
        output.parent.mkdir()
        result = subprocess.run([sys.executable, '-B', str(root / 'check_bundle.py'),
                                 '--skill-zip', str(output)],
                                capture_output=True, text=True, encoding='utf-8', check=True)
        self.assertTrue(output.exists())
        self.assertIn('SHA-256:', result.stdout)
        digest = result.stdout.split('SHA-256:', 1)[1].strip().splitlines()[0]
        self.assertEqual(hashlib.sha256(output.read_bytes()).hexdigest(), digest)
        self.check.verify_skill_zip(output, root)

    def test_review_zip_mode_is_unchanged(self):
        review = self.tmp / 'cli' / 'review.zip'
        review.parent.mkdir()
        root = self.synthetic_tree()
        subprocess.run([sys.executable, '-B', str(root / 'check_bundle.py'),
                        '--zip', str(review)],
                       capture_output=True, text=True, check=True)
        with zipfile.ZipFile(review) as archive:
            names = archive.namelist()
        self.assertTrue(all(name.startswith('radar-reader/') for name in names))
        self.assertIn('radar-reader/skills/radar-reader/SKILL.md', names)
        self.assertIn('radar-reader/LICENSE', names)

    def test_tests_write_only_inside_temp_directory(self):
        """Regression: no test may create files under the real repository tree."""
        before = {path for path in ROOT.rglob('*') if '.git' not in path.parts}
        root = self.synthetic_tree()
        self.check.build_skill_zip(self.destination, root)
        self.check.verify_skill_zip(self.destination, root)
        after = {path for path in ROOT.rglob('*') if '.git' not in path.parts}
        self.assertEqual(before, after)
