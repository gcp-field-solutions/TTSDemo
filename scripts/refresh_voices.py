"""Refresh the non-Gemini Cloud voice snapshot from official HTML tables.

python scripts/refresh_voices.py --checked YYYY-MM-DD --voices-html FILE --chirp-html FILE
Download the two official pages first; no credentials or paid API calls are used.
"""
import argparse
import json
import re
from html.parser import HTMLParser
from pathlib import Path

class Tables(HTMLParser):
    def __init__(self):
        super().__init__()
        self.rows, self.row, self.cell = [], None, None

    def handle_starttag(self, tag, attrs):
        if tag == 'tr': self.row = []
        if tag in ('td', 'th'): self.cell = []

    def handle_data(self, data):
        if self.cell is not None: self.cell.append(data)

    def handle_endtag(self, tag):
        if tag in ('td', 'th') and self.row is not None and self.cell is not None:
            self.row.append(' '.join(''.join(self.cell).split()))
            self.cell = None
        if tag == 'tr' and self.row:
            self.rows.append(self.row)
            self.row = None

def rows(path):
    parser = Tables()
    parser.feed(Path(path).read_text())
    return parser.rows

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--checked', required=True)
    p.add_argument('--voices-html', required=True)
    p.add_argument('--chirp-html', required=True)
    args = p.parse_args()
    voices = {}
    families = {'Wavenet': 'wavenet', 'Neural2': 'neural2', 'Standard': 'standard',
                'Studio': 'studio', 'News': 'news', 'Polyglot': 'polyglot',
                'Casual': 'casual', 'Chirp-HD': 'chirp-hd'}
    for row in rows(args.voices_html):
        if len(row) < 5: continue
        label, tier, language, name, gender = row[:5]
        family = next((value for key, value in families.items() if f'-{key}-' in name), None)
        if family is None or not name.startswith(language + '-') or gender not in ('MALE', 'FEMALE', 'NEUTRAL'): continue
        voices[name] = dict(name=name, family=family, language=language, language_label=label,
                            gender=gender.lower(), gender_zh={'MALE':'男声','FEMALE':'女声','NEUTRAL':'中性'}[gender],
                            style_zh=label, style_en=family, tier=tier)
    locales = {row[1]: row[0] for row in rows(args.chirp_html)
               if len(row) == 2 and re.fullmatch(r'[a-z]{2,3}-[A-Z]{2}', row[1])}
    if len(voices) < 400 or len(locales) < 50:
        raise SystemExit('Official table layout changed or response incomplete; snapshot was not overwritten.')
    path = Path(__file__).resolve().parents[1] / 'voice_assets/cloud_voices.json'
    payload = dict(checked=args.checked, source='https://docs.cloud.google.com/text-to-speech/docs/list-voices-and-types',
                   chirp_source='https://docs.cloud.google.com/text-to-speech/docs/chirp3-hd',
                   note='Official documentation snapshot, not account/region availability. Chirp locales yue-HK and pa-IN are Preview.',
                   voices=sorted(voices.values(), key=lambda v:(v['family'],v['language'],v['name'])),
                   chirp_locales=[dict(code=code,label=locales[code]) for code in sorted(locales)])
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2)+'\n')
    print(f'Updated {len(voices)} Cloud voices and {len(locales)} Chirp locales; checked {args.checked}.')

if __name__ == '__main__': main()
