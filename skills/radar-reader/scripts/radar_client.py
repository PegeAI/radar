"""Read Radar v1 from a snapshot, loopback, or the official HTTPS API. No credentials."""
import argparse
import http.client
import json
import sys
from datetime import datetime, timezone
from urllib.parse import urlencode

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

def main():
    parser=argparse.ArgumentParser()
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--snapshot', metavar='PATH', help='read a local JSON Lines snapshot')
    mode.add_argument('--online', action='store_true', help='query the official HTTPS API')
    for key in ('market','group','kind','key'):
        parser.add_argument('--'+key)
    args=vars(parser.parse_args())
    snapshot = args.pop('snapshot')
    online = args.pop('online')
    filters = {k: v for k, v in args.items() if v}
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
