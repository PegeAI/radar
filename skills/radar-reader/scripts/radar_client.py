"""Read Radar v1 or opt into the experimental HTTPS catalog. No credentials."""
import argparse
import hashlib
import re
import time
import unicodedata
from functools import partial
from pathlib import Path
from contextlib import closing
import http.client
import json
import sys
from datetime import datetime, timedelta, timezone
from urllib.parse import parse_qsl, urlencode, urlsplit

PAGE_SIZE = 50
MAX_RESPONSE_BYTES = 2_000_000
MAX_ONLINE_PAGES = 10
REQUEST_TIMEOUT = 6


class RadarHTTPError(RuntimeError):
    pass


def pages(filters, *, online=False):
    offset = 0
    page_count = 0
    while True:
        query = urlencode(dict(filters, limit=PAGE_SIZE, offset=offset))
        if online:
            # HTTPSConnection verifies the certificate and hostname by default.
            # It uses a direct connection and never follows redirects.
            conn = http.client.HTTPSConnection('pegeai.com', 443, timeout=REQUEST_TIMEOUT)
        else:
            conn = http.client.HTTPConnection('127.0.0.1', 8736, timeout=REQUEST_TIMEOUT)
        try:
            conn.request('GET', '/api/v1/opportunities?' + query)
            response = conn.getresponse()
            if response.status != 200:
                raise RadarHTTPError(f'Radar HTTP {response.status}')
            if online:
                length = response.length
                body = response.read(MAX_RESPONSE_BYTES + 1)
                if len(body) > MAX_RESPONSE_BYTES:
                    raise ValueError('response exceeds byte limit')
                if isinstance(length, int) and len(body) != length:
                    raise ValueError('incomplete response')
                data = json.loads(body.decode('utf-8'))
                items = data['items']
                if not isinstance(items, list) or len(items) > PAGE_SIZE:
                    raise ValueError('invalid items')
            else:
                data = json.loads(response.read(MAX_RESPONSE_BYTES))
        finally:
            conn.close()
        yield data
        next_offset = data['nextOffset']
        if next_offset is None:
            break
        if online:
            page_count += 1
            if type(next_offset) is not int or page_count >= MAX_ONLINE_PAGES:
                raise ValueError('invalid pagination or page limit exceeded')
        if not offset < next_offset <= 1000000:
            raise ValueError('invalid pagination')
        offset = next_offset

def active(source, filters, *, online=False):
    seen=set()
    for page in source:
        if page['version']!='1.0':
            raise ValueError('unsupported API version')
        for row in page['items']:
            if online:
                required = ('key', 'state', 'validUntil', *filters)
                if not all(isinstance(row[field], str) for field in required):
                    raise ValueError('invalid item fields')
                if not row['key']:
                    raise ValueError('empty item key')
            expires=datetime.fromisoformat(row['validUntil'].replace('Z','+00:00'))
            deadline = row.get('deadline')
            if online and deadline is not None and not isinstance(deadline, str):
                raise ValueError('invalid deadline')
            if deadline:
                deadline=datetime.fromisoformat(deadline.replace('Z','+00:00'))
                expires=min(expires,deadline)
            if row['state']!='已核验' or expires<=datetime.now(timezone.utc):
                continue
            if row['key'] in seen or any(row[k]!=v for k,v in filters.items()):
                continue
            seen.add(row['key'])
            yield row


# Catalog mode never forwards local filters and never falls back to v1.
HEADER = {'formatVersion', 'catalogVersion', 'publishedAt'}
ITEM_FIELDS = set('''id title summary track kind group market region eligibility
    firstSeenAt sources verification verifiedAt reviewAt deadlineType deadlineAt lifecycle'''.split())
GROUPS = '内容变现 平台激励 AI创作 创意资产 推广分佣 数字产品 技能服务 独立开发 全球接单 电商机会 商业需求 新兴机会'.split()
WINDOW = {'dynamic': 72, 'long_term': 720}


def require(ok):
    if not ok:
        raise ValueError('invalid catalog')


def utc(value):
    require(isinstance(value, str))
    require(re.fullmatch(r'[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z', value))
    return datetime.fromisoformat(value[:-1] + '+00:00')


def decode(raw):
    def unique(pairs):
        obj = dict(pairs)
        require(len(obj) == len(pairs))
        return obj

    require(len(raw) <= MAX_RESPONSE_BYTES)
    return json.loads(raw.decode('utf-8'), object_pairs_hook=unique)


def check_manifest(raw):
    m = decode(raw)
    require(type(m) is dict and set(m) == HEADER | {'file', 'sha256', 'itemCount', 'withdrawalCount'})
    require(type(m['formatVersion']) is int and m['formatVersion'] == 1)
    utc(m['publishedAt'])
    require(re.fullmatch('[a-z0-9][a-z0-9-]{0,63}', m['catalogVersion']))
    require(m['file'] == 'catalog-' + m['catalogVersion'] + '.json')
    require(re.fullmatch('[0-9a-f]{64}', m['sha256']))
    for k in ('itemCount', 'withdrawalCount'):
        require(type(m[k]) is int and m[k] >= 0)
    return m


def plain(value):
    require(isinstance(value, str) and value.strip())
    require(not re.search(r'</?[a-zA-Z][^>]*>|[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]', value))
    value.encode('utf-8')


def check_item(row, published):
    require(set(row) == ITEM_FIELDS)
    for k in ('title', 'summary', 'region', 'eligibility'):
        if row[k] is not None or k in ('title', 'summary'):
            plain(row[k])
    require(row['track'] in WINDOW)
    require(row['market'] in ('国内', '海外', None))
    require(row['group'] is None or row['group'] in GROUPS)
    require(row['kind'] in ('channel', 'incentive', 'demand', 'rule_change', 'unknown'))
    require(row['lifecycle'] in ('active', 'ended'))
    require(utc(row['firstSeenAt']) <= published)
    require(type(row['sources']) is list)
    urls = set()
    primary = False
    for s in row['sources']:
        require(type(s) is dict and set(s) == {'url', 'type', 'supports'})
        require(s['type'] in ('primary', 'secondary'))
        primary |= s['type'] == 'primary'
        plain(s['supports'])
        url = s['url']
        plain(url)
        link = urlsplit(url)
        require(link.scheme == 'https' and link.hostname and link.port in (None, 443))
        require(not link.username and '@' not in link.netloc and not re.search(r'[\\\s#]', url))
        require(url not in urls)
        urls.add(url)
    require(row['verification'] in ('verified', 'pending'))
    require((row['verifiedAt'] is None) == (row['reviewAt'] is None))
    if row['verification'] == 'verified':
        require(primary and row['verifiedAt'])
    if row['verifiedAt'] is not None:
        checked = utc(row['verifiedAt'])
        require(checked <= published and utc(row['reviewAt']) - checked == timedelta(hours=WINDOW[row['track']]))
    require(row['deadlineType'] in ('fixed', 'ongoing', 'unknown'))
    require(primary or row['deadlineType'] == 'unknown')
    if row['deadlineType'] == 'fixed':
        utc(row['deadlineAt'])
    else:
        require(row['deadlineAt'] is None)


def check_catalog(m, raw):
    require(hashlib.sha256(raw).hexdigest() == m['sha256'])
    doc = decode(raw)
    require(type(doc) is dict and set(doc) == HEADER | {'items', 'withdrawals'})
    require(type(doc['formatVersion']) is int and all(doc[k] == m[k] for k in HEADER))
    published = utc(m['publishedAt'])
    seen = set()
    for field, count in (('items', 'itemCount'), ('withdrawals', 'withdrawalCount')):
        rows = doc[field]
        require(type(rows) is list and len(rows) == m[count])
        last = ''
        for row in rows:
            require(type(row) is dict and re.fullmatch('[a-z][a-z0-9-]{3,66}', row['id']))
            require(row['id'] not in seen and row['id'] > last)
            last = row['id']
            seen.add(last)
            if field == 'items':
                check_item(row, published)
            else:
                require(row == {'id': last, 'lifecycle': 'withdrawn'})
    return doc


def public_get(path, *, refresh=False):
    conn = http.client.HTTPSConnection('pegeai.com', 443, timeout=REQUEST_TIMEOUT)
    try:
        if refresh:
            conn.request('GET', path, headers={'Cache-Control': 'no-cache'})
        else:
            conn.request('GET', path)
        response = conn.getresponse()
        if response.status == 410:
            raise RadarHTTPError('catalog retired')
        if response.status != 200:
            raise OSError('catalog unavailable')
        length = response.length
        data = response.read(MAX_RESPONSE_BYTES + 1)
        require(len(data) <= MAX_RESPONSE_BYTES and (length is None or length == len(data)))
        return data
    finally:
        conn.close()


def catalog_get(filename, *, refresh=False):
    return public_get('/catalog/' + filename, refresh=refresh and filename == 'manifest.json')


BOARD_VIEWS = ('hot', 'rising', 'events')
BOARD_METRICS = dict(stars='stars', upvotes='votes', comments='comments', views='views',
                     mentions='mentions', joined='people', participants='people',
                     registrations='registrations', submissions='submissions')
BOARD_AXIS = ('platform', 'publisherMarket', 'targetRegion', 'observedRegion', 'language',
              'subject', 'metric', 'unit', 'mode', 'start', 'end')
BOARD_ID = {'opportunityId', 'title', 'opportunityUrl', 'revision', 'sourceUrl', 'platform', 'validUntil'}
EVENT_TYPES = ('opened', 'published', 'changed', 'reopened', 'submission', 'discussion')


def source_link(value):
    require(type(value) is str and len(value) <= 500 and not re.search(r'[\s\\#]', value))
    url = urlsplit(value)
    require(url.scheme == 'https' and url.hostname == url.netloc and bool(url.path.strip('/'))
            and bool(re.fullmatch(r'[a-z0-9.-]+\.[a-z]+', url.netloc))
            and url.netloc != 'pegeai.com' and not url.netloc.endswith('.pegeai.com'))



def signal_source_link(value):
    """Match the public-signal locator contract; standalone campaign roots are valid.

    Never fetch or execute source URLs. Board evidence still requires a specific path.
    """
    require(type(value) is str and len(value) <= 500 and re.fullmatch(
        r'https://[a-z0-9.-]+(?:/[A-Za-z0-9._~/-]*)?(?:\?[a-zA-Z0-9._~=&-]+)?', value))
    url = urlsplit(value)
    labels = url.netloc.split('.')
    require(len(labels) > 1 and all(re.fullmatch(r'[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?', x)
                                   for x in labels)
            and labels[-1].isalpha()
            and labels[-1] not in ('localhost', 'local', 'internal', 'home', 'lan')
            and labels[-2:] != ['pegeai', 'com']
            and not any(x in ('.', '..') for x in url.path.split('/')))
    args = parse_qsl(url.query, keep_blank_values=True, strict_parsing=True,
                     max_num_fields=7) if url.query else []
    keys = [k.lower() for k, _ in args]
    require(len(keys) == len(set(keys))
            and all(k in ('id', 'articleid', 'p', 'v', 'page', 'hl', 'lang') for k in keys)
            and all(re.fullmatch(r'[a-zA-Z0-9._~-]{1,60}', v) for _, v in args))

def count(value):
    return type(value) is int and 0 <= value <= 2**53-1


def verify_observation(row, name, published):
    expected = BOARD_ID | set(BOARD_AXIS) | {'observedAt', 'value', 'rank', 'group'}
    require(set(row) in (expected, expected | {'comparison'}))
    require(row['metric'] in BOARD_METRICS and BOARD_METRICS[row['metric']] == row['unit']
            and count(row['value']) and count(row['rank']))
    require(row['subject'] in ('opportunity', 'linked-project') and
            all(type(row[k]) is str and re.fullmatch(r'[A-Za-z0-9-]{1,48}', row[k])
                for k in ('platform', 'publisherMarket', 'targetRegion', 'observedRegion', 'language')))
    end, observed = utc(row['end']), utc(row['observedAt'])
    require(end <= observed <= published and utc(row['validUntil']) <= end+timedelta(hours=72))
    if row['mode'] == 'period':
        start = utc(row['start'])
        require(start < end)
    else:
        require(row['mode'] == 'cumulative' and row['start'] is None and 'comparison' not in row)
    comparison = row.get('comparison')
    if 'comparison' in row:
        from decimal import Decimal, ROUND_HALF_UP
        require(type(comparison) is dict and set(comparison) == {
            'previousStart', 'previousEnd', 'previousObservedAt', 'previousValue', 'absoluteChange', 'percentChange'})
        require(row['mode'] == 'period' and count(comparison['previousValue']))
        require(utc(comparison['previousEnd']) == start
                and start-utc(comparison['previousStart']) == end-start
                and start <= utc(comparison['previousObservedAt']) < observed)
        before = comparison['previousValue']
        delta = row['value'] - before
        require(type(comparison['absoluteChange']) is int and comparison['absoluteChange'] == delta)
        percent = str((Decimal(delta)*100/Decimal(before)).quantize(Decimal('.01'), rounding=ROUND_HALF_UP)) if before else None
        require(comparison['percentChange'] == percent)
    require(name != 'rising' or (comparison and comparison['absoluteChange'] > 0))
    require(type(row['group']) is str and re.fullmatch(r'[a-f0-9]{16}', row['group']))
    return comparison['absoluteChange'] if name == 'rising' else row['value']


def board_query(view, filters, *, query=None, offset=0, limit=None, clock=time.time, get=None):
    get = get or public_get
    require(view in BOARD_VIEWS)
    manifest = check_manifest(get('/catalog/manifest.json', refresh=True))
    catalog = check_catalog(manifest, get('/catalog/' + manifest['file']))
    boards = decode(get('/catalog/boards.json'))
    require(manifest == check_manifest(get('/catalog/manifest.json', refresh=True)))
    now = datetime.fromtimestamp(clock(), timezone.utc)
    require(type(boards) is dict and set(boards) == {
        'version', 'batch', 'catalogVersion', 'feedLast', 'publishedAt', 'validUntil', *BOARD_VIEWS})
    fields = {k: v for k, v in boards.items() if k != 'batch'}
    packed = json.dumps(fields, ensure_ascii=False, sort_keys=True, separators=(',', ':'), allow_nan=False).encode()
    require(boards['version'] == 'opportunity-boards/1' and boards['catalogVersion'] == manifest['catalogVersion']
            and boards['batch'] == hashlib.sha256(packed).hexdigest())
    published, expires = utc(boards['publishedAt']), utc(boards['validUntil'])
    feed_last = datetime.fromisoformat(boards['feedLast'].replace('Z', '+00:00'))
    require(feed_last.utcoffset() == timedelta(0) and feed_last <= published <= now < expires <= published+timedelta(days=1))
    active_items = {r['id']: r for r in catalog_select(catalog, 'verified', {}, now, False) if r['track'] == 'dynamic'}
    selected = []
    for name in BOARD_VIEWS:
        groups, axes, seen, time_order = {}, {}, set(), None
        require(type(boards[name]) is list and len(boards[name]) <= 4000)
        for row in boards[name]:
            require(type(row) is dict and BOARD_ID <= row.keys())
            item = active_items.get(row['opportunityId'])
            require(item and row['title'] == item['title'] and type(row['revision']) is int and row['revision'] > 0
                    and any(source['type'] == 'primary' and source['url'] == row['opportunityUrl'] for source in item['sources'])
                    and expires <= utc(row['validUntil']) <= utc(item['reviewAt']))
            if item['deadlineAt']:
                require(utc(row['validUntil']) <= utc(item['deadlineAt']))
            source_link(row['sourceUrl'])
            if name == 'events':
                require(set(row) == BOARD_ID | {'eventType', 'occurredAt'})
                occurred = utc(row['occurredAt'])
                require(row['eventType'] in EVENT_TYPES and now-timedelta(days=1) < occurred <= published
                        and (time_order is None or occurred <= time_order)
                        and utc(row['validUntil']) <= occurred+timedelta(days=1))
                time_order = occurred
                identity = (row['opportunityId'], row['eventType'], row['occurredAt'], row['sourceUrl'])
            else:
                score = verify_observation(row, name, published)
                axis = tuple(row[k] for k in BOARD_AXIS)
                require(axes.setdefault(row['group'], axis) == axis)
                groups.setdefault(row['group'], []).append((score, row['rank']))
                identity = (row['group'], row['opportunityId'])
            require(identity not in seen)
            seen.add(identity)
            if name == view:
                selected.append(dict(with_detail(item), **{'event' if name == 'events' else 'observation': row}))
        for group in groups.values():
            order = sorted((score for score, _ in group), reverse=True)
            require(all(rank == (order.index(score)+1 if len(group) > 1 else 0) for score, rank in group))
    filters = {('id' if key == 'key' else key): value for key, value in filters.items()}
    selected = [r for r in selected if all(r.get(k) == v for k, v in filters.items())]
    selected = local_search(selected, query, None, now)
    items = selected[offset:None if limit is None else offset+limit]
    end = offset+len(items)
    return dict(source='catalog', view=view, status='online', catalogVersion=boards['catalogVersion'],
                batch=boards['batch'], feedLast=boards['feedLast'], publishedAt=boards['publishedAt'],
                validUntil=boards['validUntil'], total=len(selected), offset=offset, shown=len(items),
                nextOffset=end if end < len(selected) else None, items=items)


def signals_query(filters, clock=time.time, get=None):
    data = decode((get or public_get)('/api/signals'))
    require(type(data) is dict and set(data) == {'last', 'rows'} and type(data['rows']) is list
            and len(data['rows']) <= 512)
    now = datetime.fromtimestamp(clock(), timezone.utc)
    if data['last'] is None:
        require(not data['rows'])
        return data
    last = utc(data['last'])
    require(last <= now)
    rows, seen = [], set()
    for row in data['rows']:
        require(type(row) is dict and set(row) == {'key', 'title', 'summary', 'url', 'first', 'sourceLabel',
                                                  'market', 'status', 'sourceKind', 'validUntil'})
        require(type(row['key']) is str and re.fullmatch(r'[a-z][a-z0-9-]{3,66}', row['key'])
                and row['key'] not in seen and row['sourceKind'] in ('repost', 'original')
                and row['status'] == 'unverified' and row['market'] in ('国内', '海外'))
        seen.add(row['key'])
        for key in ('title', 'summary', 'sourceLabel'):
            plain(row[key])
        signal_source_link(row['url'])
        date = row['first']
        if type(date) is str and re.fullmatch(r'\d{4}-\d{2}-\d{2}', date):
            require(datetime.strptime(date, '%Y-%m-%d').date() <= last.astimezone(timezone(timedelta(hours=8))).date())
        else:
            require(utc(date) <= last)
        if utc(row['validUntil']) > now and all(row.get(k) == v for k, v in filters.items()):
            rows.append(row)
    return dict(last=data['last'], rows=rows)


def catalog_select(doc, view, filters, now, offline):
    items = []
    for original in doc['items']:
        row = dict(original)
        if row['reviewAt'] and utc(row['reviewAt']) <= now:
            row['verification'] = 'pending'
            if row['track'] == 'dynamic' and row['lifecycle'] == 'active':
                row['lifecycle'] = 'expired'
        if row['deadlineAt'] and utc(row['deadlineAt']) <= now:
            row['lifecycle'] = 'ended'
        if view == 'history':
            if row['lifecycle'] == 'active':
                continue
        else:
            if row['lifecycle'] != 'active':
                continue
            if row['verification'] != 'verified' and (offline or view == 'verified' or row['track'] == 'dynamic'):
                continue
        items.append(row)
    # Stable sort retains the checked ascending ID order for ties.
    items.sort(key=lambda i: i['firstSeenAt'], reverse=True)
    if view == 'history':
        items.extend(doc['withdrawals'])
    return [i for i in items if all(i.get(k) == v for k, v in filters.items())]


KIND_LABELS = {'channel': '渠道机制', 'incentive': '平台激励', 'demand': '买方需求',
               'rule_change': '规则变化', 'unknown': '未知'}


def normalized(text):
    return unicodedata.normalize('NFKC', text).casefold()


def local_search(items, query, ending_within, now):
    if query:
        terms = normalized(query).split()

        def matches(row):
            fields = ('title', 'summary', 'market', 'group', 'region', 'eligibility')
            words = [row.get(k) or '' for k in fields] + [KIND_LABELS.get(row.get('kind'), '')]
            text = normalized(' '.join(words))
            return all(term in text for term in terms)

        items = [row for row in items if matches(row)]
    if ending_within is not None:
        end = now + timedelta(days=ending_within)
        items = [row for row in items if row.get('deadlineType') == 'fixed'
                 and now < utc(row['deadlineAt']) <= end]
        items.sort(key=lambda row: (row['deadlineAt'], row['id']))
    return items


def with_detail(row):
    # Derive only known public routes from validated IDs. Never reuse arbitrary URLs.
    key = row['id']
    if row.get('track') == 'dynamic' and re.fullmatch('[a-z][a-z0-9-]{3,66}', key):
        slug = 'live-' + key
    elif row.get('track') == 'long_term' and re.fullmatch('stable-p[0-9]{2}', key):
        slug = key[7:]
    else:
        return row
    return dict(row, detailUrl='https://pegeai.com/opportunity/' + slug)


def read_catalog(db, view, filters, clock, fetch, *, query=None, limit=None,
                 offset=0, refresh=False, ending_within=None):
    # One writer revalidates the manifest while concurrent readers wait.
    db.execute('BEGIN IMMEDIATE')
    db.execute('CREATE TABLE IF NOT EXISTS snapshot (id INTEGER PRIMARY KEY, checked REAL, manifest BLOB, data BLOB)')
    db.execute('CREATE TABLE IF NOT EXISTS versions (version TEXT PRIMARY KEY, digest TEXT)')
    db.execute('CREATE TABLE IF NOT EXISTS retired (id TEXT PRIMARY KEY)')
    db.execute('CREATE TABLE IF NOT EXISTS observed (id INTEGER PRIMARY KEY, withdrawals INTEGER NOT NULL)')
    observed = db.execute('SELECT withdrawals FROM observed WHERE id=1').fetchone()
    stored = db.execute('SELECT checked, manifest, data FROM snapshot WHERE id=1').fetchone()
    retired = {r[0] for r in db.execute('SELECT id FROM retired')}
    minimum = max(len(retired), observed[0] if observed else 0)
    cached = None
    if stored:
        require(minimum == len(retired))
        checked, old_manifest, old_bytes = stored
        require(clock() >= checked)
        old = check_manifest(old_manifest)
        cached = check_catalog(old, old_bytes)
        require({w['id'] for w in cached['withdrawals']} == retired)
        require(db.execute('SELECT digest FROM versions WHERE version=?',
                           (old['catalogVersion'],)).fetchone() == (old['sha256'],))
    status = 'cached'
    if refresh or cached is None or not 0 <= clock() - checked < 300:
        try:
            manifest = fetch('manifest.json')
            m = check_manifest(manifest)
            require(utc(m['publishedAt']).timestamp() <= clock())
            known = db.execute('SELECT digest FROM versions WHERE version=?', (m['catalogVersion'],)).fetchone()
            require(not known or known == (m['sha256'],))
            require(m['withdrawalCount'] >= minimum)
            if m['withdrawalCount'] > minimum:
                # New withdrawals are known but the affected IDs are not. Invalidate
                # the old snapshot even if downloading the new file fails.
                db.execute('DELETE FROM snapshot')
                db.execute('INSERT OR REPLACE INTO observed VALUES (1,?)', (m['withdrawalCount'],))
                db.commit()
                cached = None
                db.execute('BEGIN IMMEDIATE')
                require(db.execute('SELECT 1 FROM snapshot').fetchone() is None)
                require(db.execute('SELECT withdrawals FROM observed WHERE id=1').fetchone()
                        == (m['withdrawalCount'],))
                retired = {r[0] for r in db.execute('SELECT id FROM retired')}
            data = old_bytes if cached and m == old else fetch(m['file'])
            doc = check_catalog(m, data)
            markers = {w['id'] for w in doc['withdrawals']}
            require(retired <= markers)
        except RadarHTTPError:
            db.execute('DELETE FROM snapshot')
            db.commit()
            raise
        except (OSError, http.client.HTTPException):
            if refresh or not cached or not 0 <= clock() - checked < 3600 or view == 'history':
                raise
            status = 'offline'
        else:
            checked = clock()
            db.execute('INSERT OR REPLACE INTO snapshot VALUES (1,?,?,?)', (checked, manifest, data))
            db.execute('INSERT OR IGNORE INTO versions VALUES (?,?)', (m['catalogVersion'], m['sha256']))
            db.executemany('INSERT OR IGNORE INTO retired VALUES (?)', ((i,) for i in markers))
            cached, status = doc, 'refreshed'
    instant = clock()
    require(instant >= checked and (status != 'offline' or instant - checked < 3600))
    now = datetime.fromtimestamp(instant, timezone.utc)
    items = catalog_select(cached, view, filters, now, status == 'offline')
    items = local_search(items, query, ending_within, now)
    shown = items[offset:None if limit is None else offset + limit]
    end = offset + len(shown)
    return dict(source='catalog', catalogVersion=cached['catalogVersion'], status=status,
                publishedAt=cached['publishedAt'], queriedAt=now.isoformat(),
                confirmedAt=datetime.fromtimestamp(checked, timezone.utc).isoformat(),
                view=view, total=len(items), offset=offset, shown=len(shown),
                nextOffset=end if end < len(items) else None,
                items=[with_detail(row) for row in shown])


def catalog_query(view, filters, folder=None, clock=time.time, fetch=None, *,
                  query=None, limit=None, offset=0, refresh=False, ending_within=None):
    import sqlite3
    require(view in ('default', 'verified', 'history'))
    require(type(offset) is int and offset >= 0)
    require(limit is None or (type(limit) is int and 1 <= limit <= 100))
    require(query is None or (isinstance(query, str) and query.strip() and len(query) <= 200))
    require(ending_within is None or (view != 'history' and type(ending_within) is int
                                      and 1 <= ending_within <= 365))
    folder = folder or Path.home() / '.cache' / 'radar-reader'
    folder.mkdir(mode=0o700, parents=True, exist_ok=True)
    path = folder / 'catalog.sqlite3'
    require(not folder.is_symlink() and not path.is_symlink())
    if 'key' in filters:
        filters = dict(filters)
        filters['id'] = filters.pop('key')
    try:
        with closing(sqlite3.connect(path, timeout=15)) as db, db:
            for attempt in range(2):
                force = refresh or attempt == 1
                get_file = fetch if fetch is not None else partial(catalog_get, refresh=force)
                try:
                    return read_catalog(db, view, filters, clock, get_file, refresh=force, query=query,
                                        limit=limit, offset=offset, ending_within=ending_within)
                except RadarHTTPError:
                    # A retired version may race a manifest switch. One fresh read only.
                    if attempt:
                        raise
    except sqlite3.Error as error:
        raise ValueError('catalog cache unavailable') from error


def main():
    parser=argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--snapshot', metavar='PATH', help='read a local JSON Lines snapshot')
    mode.add_argument('--online', action='store_true', help='query verified dynamic records from the v1 HTTPS API')
    mode.add_argument('--catalog', action='store_true',
                      help='experimental HTTPS catalog with local filtering and a persistent cache')
    mode.add_argument('--signals', action='store_true', help='read unverified public leads with source links')
    parser.add_argument('--view', choices=('default', 'verified', 'history', *BOARD_VIEWS),
                        help='catalog mode only; board views require a live catalog')
    parser.add_argument('--query', metavar='TEXT', help='catalog only, match all words locally')
    parser.add_argument('--limit', type=int, help='catalog page size from 1 to 100')
    parser.add_argument('--offset', type=int, help='catalog start index, defaults to zero')
    parser.add_argument('--ending-within', type=int, metavar='DAYS', help='catalog only, soonest fixed deadlines first')
    parser.add_argument('--refresh', action='store_true', help='revalidate catalog now, fail if unavailable')
    for key in ('market','group','kind','key'):
        parser.add_argument('--'+key)
    args=vars(parser.parse_args())
    snapshot = args.pop('snapshot')
    online = args.pop('online')
    catalog = args.pop('catalog')
    signals = args.pop('signals')
    view = args.pop('view')
    options = {k: args.pop(k) for k in ('query', 'limit', 'offset', 'ending_within', 'refresh')}
    if not catalog and (view or any(v is not None and v is not False for v in options.values())):
        parser.error('catalog options require --catalog')
    if options['offset'] is None:
        options['offset'] = 0
    filters = {k: v for k, v in args.items() if v}
    if signals:
        if filters.keys() - {'key', 'market'} or filters.get('market', '国内') not in ('国内', '海外'):
            parser.error('--signals supports --key and --market 国内|海外')
        try:
            print(json.dumps(signals_query(filters), ensure_ascii=False, allow_nan=False))
            return 0
        except OSError:
            print('Radar signals unavailable', file=sys.stderr)
            return 3
        except (RadarHTTPError, http.client.HTTPException, KeyError, TypeError, ValueError, RecursionError, OverflowError):
            print('Radar signals invalid', file=sys.stderr)
            return 4
    if catalog:
        if options['offset'] < 0 or (options['limit'] is not None and not 1 <= options['limit'] <= 100):
            parser.error('expected --offset >= 0 and --limit 1..100')
        query = options['query']
        if query is not None and (not query.strip() or len(query) > 200):
            parser.error('expected 1..200 characters for --query')
        days = options['ending_within']
        if days is not None and (view == 'history' or not 1 <= days <= 365):
            parser.error('--ending-within requires 1..365 days and an active view')
        if 'group' in filters:
            filters['group'] = filters['group'].replace('AI 创作', 'AI创作')
            if filters['group'] not in GROUPS:
                parser.error('unknown catalog group')
        if 'market' in filters and filters['market'] not in ('国内', '海外'):
            parser.error('catalog markets: 国内, 海外')
        if 'kind' in filters:
            aliases = {label: code for code, label in KIND_LABELS.items()}
            filters['kind'] = aliases.get(filters['kind'], filters['kind'])
            if filters['kind'] not in KIND_LABELS:
                parser.error('catalog kinds: channel, incentive, demand, rule_change, unknown')
        try:
            if view in BOARD_VIEWS:
                if options['ending_within'] is not None:
                    parser.error('--ending-within requires an opportunity view')
                result = board_query(view, filters, query=query, limit=options['limit'], offset=options['offset'])
            else:
                result = catalog_query(view or 'default', filters, **options)
            print(json.dumps(result, ensure_ascii=False))
        except OSError:
            print('Radar catalog unavailable', file=sys.stderr)
            return 3
        except (ImportError, RadarHTTPError, http.client.HTTPException, KeyError, TypeError,
                ValueError, RecursionError, OverflowError):
            print('Radar catalog unavailable or invalid', file=sys.stderr)
            return 4
        return 0
    if snapshot is not None:
        try:
            stream = argparse.FileType('r', encoding='utf-8')(snapshot)
        except argparse.ArgumentTypeError as error:
            parser.error(str(error))
        try:
            rows = list(active((json.loads(line) for line in stream), filters))
        finally:
            if stream is not sys.stdin:
                stream.close()
    elif online:
        try:
            rows = list(active(pages(filters, online=True), filters, online=True))
            # Serialize before writing so any protocol failure leaves stdout empty.
            output = json.dumps(rows, ensure_ascii=False, indent=2, allow_nan=False)
            output.encode(sys.stdout.encoding or 'utf-8')
        except OSError:
            print('Radar network error', file=sys.stderr)
            return 3
        except RadarHTTPError as error:
            print(f'Radar protocol error: {error}', file=sys.stderr)
            return 4
        except (http.client.HTTPException, KeyError, TypeError, ValueError, RecursionError):
            print('Radar protocol error: invalid or oversized response', file=sys.stderr)
            return 4
        print(output)
        return 0
    else:
        rows = list(active(pages(filters), filters))
    json.dump(rows, sys.stdout, ensure_ascii=False, indent=2)
    print()
    return 0

if __name__=='__main__':
    sys.exit(main())
