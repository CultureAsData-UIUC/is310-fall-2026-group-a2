"""Rebuild Min's Spotify source audit and chart comparison from preserved files.

Standard library only. No network requests and no upstream code is executed.
"""
import csv
import gzip
import hashlib
import json
import unicodedata
from collections import Counter, defaultdict
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MARKETS = {'us': 'United States', 'br': 'Brazil', 'ng': 'Nigeria', 'kr': 'South Korea', 'global': 'Global'}
DATES = ['2026-08-13', '2026-09-10', '2026-10-08']


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f))


def write_csv(path, rows):
    assert rows, f'No rows: {path}'
    with path.open('w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)


def norm(text):
    # Normalize typographic quotes, Unicode composition and whitespace only.
    return ' '.join(unicodedata.normalize('NFC', text).replace('’', "'").replace('‘', "'").casefold().split())


def credit(artists):
    return ', '.join(artists.split(' | '))


def main():
    for entry in json.loads((ROOT / 'audit/source_manifest.json').read_text()):
        data = (ROOT / 'audit/source' / entry['file']).read_bytes()
        assert hashlib.sha256(data).hexdigest() == entry['sha256'], f"Source changed: {entry['file']}"
    initial = read_csv(ROOT / 'data/initial_chart_sample.csv')
    assert len(initial) == 50 and len({r['record_id'] for r in initial}) == 50
    assert Counter(r['market_code'] for r in initial) == Counter({m: 10 for m in MARKETS})
    with gzip.open(ROOT / 'audit/source/spotify_top200_positions_2026.csv.gz', 'rt', encoding='utf-8-sig', newline='') as f:
        archive = list(csv.DictReader(f))
    dates_by_market = {cc: sorted({r['week_end'] for r in archive if r['cc'] == cc}) for cc in MARKETS}
    coverage = []
    for cc, dates in dates_by_market.items():
        gaps = [(date.fromisoformat(b) - date.fromisoformat(a)).days for a, b in zip(dates, dates[1:])]
        coverage.append({'market_code': cc, 'market_name': MARKETS[cc], 'weeks_in_2026_file': len(dates),
                         'first_week': dates[0], 'last_week': dates[-1], 'gap_days': ';'.join(map(str, sorted(set(gaps)))),
                         'original_week_present': int('2026-10-15' in dates)})
    write_csv(ROOT / 'audit/coverage.csv', coverage)

    index = {(r['cc'], r['week_end'], r['rank']): r for r in archive}
    assert len(index) == len(archive), 'Repeated country/week/rank keys need review'
    checked = []
    for r in initial:
        a = index.get((r['market_code'], r['chart_week_end'], r['rank']))
        out = {k: v for k, v in r.items() if k != 'macro_region'}
        out.update({'verification_source': 'https://doi.org/10.5281/zenodo.23645386',
                    'verification_date': '2026-12-07', 'verification_status': 'date_not_covered',
                    'archive_track_id': '', 'reported_streams_archive': '', 'reported_streams_spotify_direct': '',
                    'stream_delta_archive_minus_initial': '', 'match_method': 'none',
                    'official_verification_status': 'not_completed',
                    'review_note': 'Country date absent in the archive; no nearest-week substitution or inferred track ID.'})
        if a:
            same_track = norm(r['track_title']) == norm(a['title']) and norm(r['credited_artist']) == norm(credit(a['artists']))
            exact = r['track_title'] == a['title'] and r['credited_artist'] == credit(a['artists'])
            out.update({'verification_status': 'agreement_after_credit_normalization' if same_track else 'credit_disagreement',
                        'archive_track_id': a['track_id'] if same_track else '', 'reported_streams_archive': a['streams'],
                        'stream_delta_archive_minus_initial': int(a['streams'])-int(r['weekly_streams']),
                        'match_method': 'same_date_market_rank_then_normalized_title_credit',
                        'review_note': 'Same-date secondary-source comparison; not direct Spotify verification.' + (' Typography differs; both originals preserved.' if not exact else '')})
        checked.append(out)
    write_csv(ROOT / 'data/chart_verification.csv', checked)

    sample = [r for r in archive if r['cc'] in MARKETS and r['week_end'] in DATES and int(r['rank']) <= 10]
    sample.sort(key=lambda r: (r['week_end'], r['cc'], int(r['rank'])))
    assert len(sample) == 150 and len({(r['cc'],r['week_end'],r['rank']) for r in sample}) == 150
    write_csv(ROOT / 'audit/spotify_top10_three_dates.csv', sample)
    overlap = []
    for dt in DATES:
        glob = [r for r in sample if r['cc'] == 'global' and r['week_end'] == dt]
        ids = {r['track_id'] for r in glob}
        assert len(ids) == 10
        g200 = {r['track_id'] for r in archive if r['cc']=='global' and r['week_end']==dt}
        for cc in ['us','br','ng','kr']:
            local = [r for r in sample if r['cc']==cc and r['week_end']==dt]
            assert sorted(int(r['rank']) for r in local) == list(range(1,11))
            matched = [r for r in local if r['track_id'] in ids]
            overlap.append({'week_end':dt, 'market_code':cc, 'market_name':MARKETS[cc], 'country_top_n':10,
                            'overlap_global_top10':len(matched), 'overlap_global_top200':sum(r['track_id'] in g200 for r in local),
                            'matched_top10_titles': ' | '.join(r['title'] for r in matched), 'match_method':'Spotify track ID'})
    write_csv(ROOT / 'audit/overlap_by_date.csv', overlap)

    validation = read_csv(ROOT / 'audit/source/dogrulama_sonuclari.csv')
    known = [r for r in validation if r['kodlanan_ulke'] and r['kodlanan_ulke'] != '?']
    agree = sum(r['algoritma_ulke'] == r['kodlanan_ulke'] for r in known)
    rule_rows = []
    for row in validation:
        coded = {s.strip().lower() for s in row['kodlanan_ulke'].split(';') if s.strip()}
        known_row = bool(coded) and '?' not in coded
        alg = row['algoritma_ulke'].lower()
        strict = int(alg in coded) if known_row else ''
        equiv = {'us' if s == 'pr' else s for s in coded}
        source_match = int(alg in equiv or ('us' if alg == 'pr' else alg) in equiv) if known_row else ''
        if known_row:
            assert source_match == int(float(row['eslesme']))
        rule_rows.append({'validation_id':row['no'], 'title':row['baslik'], 'algorithm_country':alg,
                          'coded_country':row['kodlanan_ulke'], 'strict_match':strict,
                          'source_rule_match':source_match,
                          'equivalence_changes_result':int(strict != source_match) if known_row else ''})
    write_csv(ROOT/'audit/country_rule_sensitivity.csv', rule_rows)
    assert agree == sum(r['strict_match'] == 1 for r in rule_rows)
    rule_agree = sum(r['source_rule_match'] == 1 for r in rule_rows)
    report = {'initial_records':len(initial), 'verification_counts':dict(Counter(r['verification_status'] for r in checked)),
              'archive_2026_positions':len(archive), 'comparison_records':len(sample),
              'validation_total':len(validation), 'validation_known_country':len(known),
              'validation_country_agreements':agree, 'validation_agreement_on_known':agree/len(known),
              'validation_agreements_source_rule':rule_agree, 'validation_agreement_source_rule':rule_agree/len(known),
              'equivalence_changed_rows':sum(r['equivalence_changes_result'] == 1 for r in rule_rows),
              'source_validation_report':json.loads((ROOT/'audit/source/validation_results.json').read_text()),
              'source_author_check':json.loads((ROOT/'audit/source/validation_author_check.json').read_text())}
    (ROOT/'audit/results.json').write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n')
    print(json.dumps({k:v for k,v in report.items() if not k.startswith('source_')},indent=2))
    print('Overlap country Top 10 → Global Top 10 / Top 200:')
    for r in overlap: print(r['week_end'],r['market_code'],r['overlap_global_top10'],r['overlap_global_top200'])


if __name__ == '__main__':
    main()
