"""Read the loopback Radar v1 API or a local JSON Lines snapshot. No credentials."""
import argparse
import http.client
import json
import sys
from datetime import datetime, timezone
from urllib.parse import urlencode

def pages(filters):
    offset = 0
    while True:
        query = urlencode(dict(filters, limit=50, offset=offset))
        conn = http.client.HTTPConnection('127.0.0.1', 8736, timeout=6)
        try:
            conn.request('GET', '/api/v1/opportunities?' + query)
            response = conn.getresponse()
            if response.status != 200:
                raise RuntimeError('Radar HTTP '+str(response.status))
            data = json.loads(response.read(2_000_000))
        finally:
            conn.close()
        yield data
        next_offset = data['nextOffset']
        if next_offset is None:
            break
        if not offset < next_offset <= 1000000:
            raise ValueError('invalid pagination')
        offset = next_offset

def active(source, filters):
    seen=set()
    for page in source:
        if page['version']!='1.0':
            raise ValueError('unsupported API version')
        for row in page['items']:
            expires=datetime.fromisoformat(row['validUntil'].replace('Z','+00:00'))
            if row.get('deadline'):
                deadline=datetime.fromisoformat(row['deadline'].replace('Z','+00:00'))
                expires=min(expires,deadline)
            if row['state']!='已核验' or expires<=datetime.now(timezone.utc):
                continue
            if row['key'] in seen or any(row[k]!=v for k,v in filters.items()):
                continue
            seen.add(row['key'])
            yield row

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--snapshot',type=argparse.FileType('r',encoding='utf-8'))
    for key in ('market','group','kind','key'):
        parser.add_argument('--'+key)
    args=vars(parser.parse_args())
    snapshot=args.pop('snapshot')
    filters={k:v for k,v in args.items() if v}
    source=(json.loads(line) for line in snapshot) if snapshot else pages(filters)
    json.dump(list(active(source,filters)),sys.stdout,ensure_ascii=False,indent=2)
    print()

if __name__=='__main__':
    main()
