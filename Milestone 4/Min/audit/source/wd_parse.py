"""Parse the Wikidata artist lookup (TSV transferred from the browser) into covariates/artist_country.csv
Rules: humans (Q5): citizenship P27; if several, prefer the birthplace country; groups: origin P495, else formation place country P740, else citizenship.
"""
import pandas as pd, numpy as np, sys
src = sys.argv[1] if len(sys.argv) > 1 else '/home/claude/ytcharts/multi/wd_txt/all.txt'
W = pd.read_csv(src, sep='\t', dtype=str, keep_default_na=False, quoting=3)
print('rows', len(W), 'distinct ids', W['id'].nunique())
def pick(row):
    cit = [c for c in row['citizenship'].split(';') if c]; ori = [c for c in row['origin'].split(';') if c]; form = [c for c in row['formation'].split(';') if c]; birth = [c for c in row['birth'].split(';') if c]
    human = 'Q5' in row['instances'].split(';')
    if human:
        if len(cit) == 1: return cit[0], 'P27'
        if len(cit) > 1:
            inb = [c for c in cit if c in birth]
            return (inb[0], 'P27+P19') if inb else (cit[0], 'P27multi')
        if birth: return birth[0], 'P19'
        if ori: return ori[0], 'P495'
        return '', ''
    else:
        if len(ori) >= 1: return ori[0], 'P495'
        if form: return form[0], 'P740'
        if len(cit) >= 1: return cit[0], 'P27'
        if birth: return birth[0], 'P19'
        return '', ''
res = W.apply(pick, axis=1, result_type='expand'); W['country'] = res[0].str.lower(); W['country_prop'] = res[1]
W['human'] = W['instances'].str.split(';').apply(lambda l: 'Q5' in l)
# one row per id (keep the first with a country)
W = W.sort_values(['id', 'country'], ascending=[True, False]).drop_duplicates('id')
out = sys.argv[2] if len(sys.argv) > 2 else '/home/claude/ytcharts/multi/covariates/artist_country.csv'
W[['id', 'qid', 'label', 'country', 'country_prop', 'human', 'languages']].to_csv(out, index=False)
print('matched ids', len(W), 'with country', (W['country'] != '').sum()); print(W['country'].value_counts().head(25)); print(W['country_prop'].value_counts())
