"""Compare the independent coding of the 500 song sample (coded/coded_*.csv) with the algorithm's home country (kodlama_anahtar_500.csv).
Outputs: out/validation/dogrulama_sonuclari.xlsx, dogrulama_sonuclari.csv, validation_results.json, insan_kontrol_100.xlsx
"""
import pandas as pd, numpy as np, glob, json, os
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
base = '/home/claude/ytcharts/multi'; vd = f'{base}/out/validation'
key = pd.read_csv(f'{vd}/kodlama_anahtar_500.csv')
C = pd.concat([pd.read_csv(f, dtype=str, keep_default_na=False) for f in sorted(glob.glob(f'{vd}/coded/coded_*.csv'))], ignore_index=True)
C['no'] = pd.to_numeric(C['no'], errors='coerce').astype('Int64'); C = C.drop_duplicates('no')
d = key.merge(C, on='no', how='left', indicator=True)
print('key rows', len(key), 'coded rows', len(C), 'merged with code', (d['_merge'] == 'both').sum())
norm = lambda s: s.fillna('').astype(str).str.strip().str.lower()
d['coded'] = norm(d['country']); d['alg'] = d['home_song'].str.lower(); d['alg_chart'] = d['home_song_chart'].str.lower()
d['coded_set'] = d['coded'].str.split(';').apply(lambda l: {x.strip() for x in l if x.strip()})
EQUIV = {'pr': 'us'}  # Puerto Rico coded PR, Wikidata citizenship US
def match(alg, s):
    if not s or '?' in s: return np.nan
    s2 = {EQUIV.get(x, x) for x in s}
    return float(alg in s2 or EQUIV.get(alg, alg) in s2)
d['match'] = [match(a, s) for a, s in zip(d['alg'], d['coded_set'])]
d['match_chart'] = [match(a, s) for a, s in zip(d['alg_chart'], d['coded_set'])]
d['coded_known'] = d['match'].notna()
RES = {'n': int(len(d)), 'n_coded': int(d['coded_known'].sum()), 'n_unknown': int((~d['coded_known']).sum())}
k = d[d['coded_known']]
RES['accuracy'] = float(k['match'].mean()); RES['accuracy_chart_only'] = float(k['match_chart'].mean())
RES['by_source'] = {s: {'n': int(len(g)), 'accuracy': float(g['match'].mean())} for s, g in k.groupby('home_source')}
RES['by_confidence'] = {c: {'n': int(len(g)), 'accuracy': float(g['match'].mean())} for c, g in k.groupby(norm(k['confidence']))}
# high confidence only
hc = k[norm(k['confidence']) == 'yuksek']; RES['accuracy_high_conf'] = float(hc['match'].mean()); RES['n_high_conf'] = int(len(hc))
# Wilson interval for overall accuracy
def wilson(p, n, z=1.96):
    den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den; h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den; return (c - h, c + h)
RES['accuracy_ci95'] = wilson(RES['accuracy'], RES['n_coded'])
# local/foreign agreement from the chart country's perspective (what matters for local share)
k = k.copy(); k['alg_local'] = k['alg'] == k['sampled_for']; k['coded_local'] = [sampled in {EQUIV.get(x, x) for x in s} or sampled in s for sampled, s in zip(k['sampled_for'], k['coded_set'])]
RES['local_flag_agreement'] = float((k['alg_local'] == k['coded_local']).mean())
RES['local_share_alg'] = float(k['alg_local'].mean()); RES['local_share_coded'] = float(k['coded_local'].mean())
from sklearn.metrics import cohen_kappa_score
RES['local_flag_kappa'] = float(cohen_kappa_score(k['alg_local'], k['coded_local']))
# mismatches
mm = k[k['match'] == 0]
RES['mismatch_pairs'] = mm.groupby(['alg', 'coded']).size().sort_values(ascending=False).head(15).reset_index().values.tolist()
# Türkiye specifics
tr_alg = k[k['alg'] == 'tr']; tr_coded = k[k['coded_set'].apply(lambda s: 'tr' in s)]
RES['tr'] = {'alg_tr_n': int(len(tr_alg)), 'alg_tr_precision': float(tr_alg['match'].mean()) if len(tr_alg) else None, 'coded_tr_n': int(len(tr_coded)), 'coded_tr_recall': float(tr_coded['match'].mean()) if len(tr_coded) else None,
             'diaspora_tr_origin': int((norm(k['diaspora']) == 'tr').sum()), 'diaspora_tr_rows': k[norm(k['diaspora']) == 'tr'][['no', 'title', 'artists', 'alg', 'coded']].values.tolist()}
RES['diaspora_total'] = int((norm(k['diaspora']) != '').sum())
# language distribution by chart country (sample)
lang_tab = d.groupby('sampled_for')['language'].agg(lambda s: s.value_counts().head(3).to_dict())
print(json.dumps({x: RES[x] for x in ['n', 'n_coded', 'n_unknown', 'accuracy', 'accuracy_ci95', 'accuracy_chart_only', 'by_source', 'by_confidence', 'accuracy_high_conf', 'local_flag_agreement', 'local_flag_kappa', 'local_share_alg', 'local_share_coded', 'diaspora_total']}, ensure_ascii=False, indent=1))
print('mismatch pairs', RES['mismatch_pairs'][:10]); print('TR', json.dumps(RES['tr'], ensure_ascii=False)[:800])
json.dump(RES, open(f'{vd}/validation_results.json', 'w'), ensure_ascii=False, indent=1, default=str)
# detailed table
out = d[['no', 'sampled_for', 'title', 'artists', 'lead', 'release_year', 'home_source', 'alg', 'alg_chart', 'coded', 'match', 'confidence', 'language', 'diaspora', 'genre', 'source', 'note']].copy()
out.columns = ['no', 'liste_ulkesi', 'baslik', 'sanatcilar', 'bas_sanatci', 'cikis_yili', 'atama_kaynagi', 'algoritma_ulke', 'liste_tabanli_ulke', 'kodlanan_ulke', 'eslesme', 'guven', 'sarki_dili', 'diaspora', 'tur', 'kaynak', 'not']
out.to_csv(f'{vd}/dogrulama_sonuclari.csv', index=False, encoding='utf-8-sig')
def write_xlsx(df, path, sheet, widths):
    wb = Workbook(); ws = wb.active; ws.title = sheet
    HF = Font(name='Arial', bold=True, color='FFFFFF'); HFILL = PatternFill('solid', fgColor='1F3A5F'); BF = Font(name='Arial'); RED = PatternFill('solid', fgColor='FDE9E7')
    for j, (c, w) in enumerate(zip(df.columns, widths), start=1):
        cell = ws.cell(row=1, column=j, value=c); cell.font = HF; cell.fill = HFILL; ws.column_dimensions[cell.column_letter].width = w
    for r, row in enumerate(df.itertuples(index=False), start=2):
        for j, v in enumerate(row, start=1):
            if isinstance(v, float) and np.isnan(v): v = None
            elif hasattr(v, 'item'): v = v.item()
            cell = ws.cell(row=r, column=j, value=v); cell.font = BF
            if df.columns[j - 1] == 'eslesme' and v == 0: cell.fill = RED
    ws.freeze_panes = 'A2'; wb.save(path)
write_xlsx(out, f'{vd}/dogrulama_sonuclari.xlsx', 'Dogrulama', [5, 8, 36, 30, 20, 8, 12, 10, 12, 10, 8, 8, 9, 9, 14, 44, 40])
# human check subsample: all mismatches and unknowns plus random matches up to 100
rng = np.random.default_rng(7)
need = d[(d['match'] == 0) | (~d['coded_known'])]
rest = d[(d['match'] == 1)]
take = rest.sample(n=max(0, min(len(rest), 100 - len(need))), random_state=7)
hc_df = pd.concat([need, take]).sort_values('no')
hc_out = hc_df[['no', 'title', 'artists', 'lead', 'release_year', 'coded', 'alg', 'confidence', 'language', 'diaspora', 'source']].copy()
hc_out.columns = ['no', 'baslik', 'sanatcilar', 'bas_sanatci', 'cikis_yili', 'kodlanan_ulke', 'algoritma_ulke', 'guven', 'sarki_dili', 'diaspora', 'kaynak']
hc_out['sizin_karariniz'] = ''; hc_out['not'] = ''
write_xlsx(hc_out, f'{vd}/insan_kontrol_100.xlsx', 'Kontrol', [5, 36, 30, 20, 8, 12, 12, 8, 9, 9, 44, 14, 30])
print('insan kontrol örneği', len(hc_out), 'satır (', len(need), 'uyuşmayan/bilinmeyen +', len(take), 'rastgele uyuşan)')
