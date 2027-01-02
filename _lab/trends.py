"""Google Trends pubblico (widget API): serie IT, 5 anni, ricampionate a mensile."""
import json
import statistics
import urllib.parse
import urllib.request

UA = {'User-Agent': 'Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36'}
TERMS = ['chatgpt', 'intelligenza artificiale', 'ESG']
TIMEFRAME = 'today 5-y'


def get(url):
    r = urllib.request.Request(url, headers=UA)
    body = urllib.request.urlopen(r, timeout=40).read().decode('utf-8', 'replace')
    return json.loads(body[body.index('{'):])


def explore():
    req = {'comparisonItem': [{'keyword': t, 'geo': 'IT', 'time': TIMEFRAME} for t in TERMS],
           'category': 0, 'property': ''}
    q = urllib.parse.quote(json.dumps(req, separators=(',', ':')))
    d = get(f'https://trends.google.com/trends/api/explore?hl=it&tz=-60&req={q}')
    for w in d['widgets']:
        if w.get('id') == 'TIMESERIES':
            params = urllib.parse.urlencode({
                'req': json.dumps(w['request'], separators=(',', ':')),
                'token': w['token'], 'tz': '-60', 'hl': 'it'})
            return get('https://trends.google.com/trends/api/widgetdata/multiline?' + params)
    raise SystemExit('widget TIMESERIES non trovato')


def main():
    data = explore()
    pts = data['default']['timelineData']
    series = {t: {} for t in TERMS}
    for p in pts:
        ym = p['formattedTime'].split(' ')[0][:7]
        for k, val in zip(TERMS, p['value']):
            series[k].setdefault(ym, []).append(val)
    monthly = {k: {ym: round(statistics.mean(vs), 1) for ym, vs in sorted(d2.items())} for k, d2 in series.items()}
    out = {'source': 'Google Trends, geo=IT, timeframe=' + TIMEFRAME + ', rilevazione 31-12-2026',
           'months': sorted({ym for m in monthly.values() for ym in m}), 'series': monthly}
    with open('/var/www/carlogandolfo/carlogandolfo_it/_lab/trends_ai_it.json', 'w', encoding='utf-8') as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    for k, m in monthly.items():
        vals = list(m.values())
        print(k, '| primi:', vals[:3], '| ultimi:', vals[-3:], '| max:', max(vals), '| min:', min(vals))


if __name__ == '__main__':
    main()
