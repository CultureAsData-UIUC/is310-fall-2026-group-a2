"""Spotify robustness: same measures on Spotify weekly Top 200 (and Top 100 subset) for the sampled weeks, compared with YouTube.
Inputs: out/sp_rows.parquet, covariates/sp_artist_country.csv (optional), out/country_week.parquet, out/pairwise_similarity.parquet
Outputs: out/sp/*.csv, out/sp/results.json, fig/fig13..fig15
"""
import pandas as pd, numpy as np, itertools, json, os
import statsmodels.api as sm
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
base = '/home/claude/ytcharts/multi'; out = f'{base}/out'; so = f'{out}/sp'; fig = f'{base}/fig'; os.makedirs(so, exist_ok=True)
lang = pd.read_csv(f'{base}/covariates/language.csv'); NAME = dict(zip(lang['cc'], lang['country_tr']))
TOPN = int(os.environ.get('TOPN', '100'))   # compare Spotify top 100 with YouTube top 100 by default
R = pd.read_parquet(f'{out}/sp_rows.parquet'); R = R[R['rank'] <= TOPN].copy()
G = R[R['cc'] == 'global'].copy(); R = R[R['cc'] != 'global'].copy()
countries = sorted(R['cc'].unique()); print('spotify countries', len(countries), 'topN', TOPN)
# sampled weeks: weeks present for all countries (every 4th week); TR and global have all weeks
wk_count = R.groupby('week_end')['cc'].nunique(); sample_weeks = sorted(wk_count[wk_count >= 0.8 * len(countries)].index)
cov = R[R['week_end'].isin(sample_weeks)].groupby('cc')['week_end'].nunique(); full = sorted(cov[cov == len(sample_weeks)].index); partial = {c: int(v) for c, v in cov[cov < len(sample_weeks)].items()}
print('sampled weeks', len(sample_weeks), 'full coverage countries', len(full), 'partial:', partial)
RES = {'topn': TOPN, 'n_countries': len(countries), 'n_sampled_weeks': len(sample_weeks), 'full_countries': full, 'partial_countries': partial}

# ---------- home country: Wikidata (P1902) + chart based fallback ----------
R['lead'] = R['artists'].str.split(' | ', regex=False).str[0].fillna(''); R['lead_uri'] = R['artist_uris'].str.split(' | ', regex=False).str[0].fillna('')
R['lead_id'] = R['lead_uri'].str.replace('spotify:artist:', '', regex=False)
tot = R.groupby(['cc', 'week_end'])['streams'].transform('sum'); R['share'] = R['streams'] / tot
art_cc = R.groupby(['lead_id', 'cc'])['share'].sum().reset_index(); home_art_chart = art_cc.sort_values(['lead_id', 'share'], ascending=[True, False]).drop_duplicates('lead_id').set_index('lead_id')['cc']
wd_path = f'{base}/covariates/sp_artist_country.csv'
if os.path.exists(wd_path):
    WD = pd.read_csv(wd_path, dtype=str, keep_default_na=False); WD = WD[WD['country'] != '']; wd_map = dict(zip(WD['id'], WD['country']))
else: wd_map = {}
ov_path = f'{base}/covariates/home_overrides.csv'; ov_map = {}
if os.path.exists(ov_path):
    OV = pd.read_csv(ov_path, dtype=str, keep_default_na=False); OV = OV[OV['platform'] == 'sp']; ov_map = dict(zip(OV['id'], OV['country'])); wd_map.update(ov_map); print('manual overrides applied:', len(ov_map))
R['home_wd'] = R['lead_id'].map(wd_map); R['home'] = R['home_wd'].fillna(R['lead_id'].map(home_art_chart)); R['home_source'] = np.where(R['lead_id'].isin(ov_map.keys()), 'manual', np.where(R['home_wd'].notna(), 'wikidata', 'chart'))
R['local'] = R['home'] == R['cc']
print('home source share:', R['home_source'].value_counts(normalize=True).round(3).to_dict())
RES['home_source'] = R['home_source'].value_counts(normalize=True).round(3).to_dict()
gsets = {w: set(d['key']) for w, d in G.groupby('week_end')}
R['in_global'] = [k in gsets.get(w, set()) for k, w in zip(R['key'], R['week_end'])]
def jacc(a, b): u = len(a | b); return len(a & b) / u if u else np.nan
sets = {cc: {w: set(d['key']) for w, d in R[R['cc'] == cc].groupby('week_end')} for cc in countries}
cw = R.groupby(['cc', 'week_end']).agg(local_share=('local', 'mean'), global_hit_share=('in_global', 'mean'), n=('key', 'size')).reset_index()
cw['jaccard_global'] = [jacc(sets[c][w], gsets.get(w, set())) for c, w in zip(cw['cc'], cw['week_end'])]
cw.to_csv(f'{so}/sp_country_week.csv', index=False)
# pairwise similarity on common weeks
pairs = list(itertools.combinations(countries, 2)); sim_rows = []
for w in sample_weeks:
    for a, b in pairs:
        if w in sets[a] and w in sets[b]: sim_rows.append((w, a, b, jacc(sets[a][w], sets[b][w])))
SIM = pd.DataFrame(sim_rows, columns=['week_end', 'a', 'b', 'jaccard']); SIM.to_csv(f'{so}/sp_pairwise_similarity.csv', index=False)
SIMf = SIM[SIM['a'].isin(full) & SIM['b'].isin(full)]

# ---------- YouTube on the same countries and weeks ----------
Y = pd.read_parquet(f'{out}/country_week.parquet'); YS = pd.read_parquet(f'{out}/pairwise_similarity.parquet')
Yc = Y[Y['cc'].isin(full)]; YSc = YS[YS['a'].isin(full) & YS['b'].isin(full) & YS['week_end'].isin(sample_weeks)]
cwf = cw[cw['cc'].isin(full)]
def hac(s, maxlags=6):
    s = s.dropna(); x = np.arange(len(s)); m = sm.OLS(s.values, sm.add_constant(x)).fit(cov_type='HAC', cov_kwds={'maxlags': maxlags})
    return {'start': float(s.iloc[:7].mean()), 'end': float(s.iloc[-7:].mean()), 'slope_per_year': float(m.params[1] * 13), 'se': float(m.bse[1] * 13), 'p': float(m.pvalues[1]), 'n': int(len(s))}
cmp = pd.DataFrame({'sp_sim': SIMf.groupby('week_end')['jaccard'].mean(), 'yt_sim': YSc.groupby('week_end')['jaccard'].mean(),
                    'sp_local': cwf[cwf['week_end'].isin(sample_weeks)].groupby('week_end')['local_share'].mean(), 'yt_local': Yc[Yc['week_end'].isin(sample_weeks)].groupby('week_end')['local_share_song'].mean(),
                    'sp_gh': cwf[cwf['week_end'].isin(sample_weeks)].groupby('week_end')['global_hit_share'].mean(), 'yt_gh': Yc[Yc['week_end'].isin(sample_weeks)].groupby('week_end')['global_hit_share'].mean(),
                    'sp_jg': cwf[cwf['week_end'].isin(sample_weeks)].groupby('week_end')['jaccard_global'].mean(), 'yt_jg': Yc[Yc['week_end'].isin(sample_weeks)].groupby('week_end')['jaccard_global'].mean()})
cmp.to_csv(f'{so}/sp_vs_yt_weekly.csv')
ycmp = cmp.groupby(cmp.index.year).mean().round(3); print(ycmp); ycmp.to_csv(f'{so}/sp_vs_yt_yearly.csv')
RES['trends'] = {k: hac(cmp[k]) for k in cmp.columns}
for k, v in RES['trends'].items(): print(f"{k}: {v['start']:.3f} → {v['end']:.3f}, eğim/yıl {v['slope_per_year']:+.4f} (p={v['p']:.3g})")
RES['corr_weekly'] = {'sim': float(cmp['sp_sim'].corr(cmp['yt_sim'])), 'local': float(cmp['sp_local'].corr(cmp['yt_local'])), 'gh': float(cmp['sp_gh'].corr(cmp['yt_gh']))}
print('haftalık seri korelasyonları (SP ile YT):', {k: round(v, 3) for k, v in RES['corr_weekly'].items()})
# split trends around mid 2023
cut = pd.Timestamp('2023-07-01'); RES['split'] = {}
for k in ['sp_sim', 'yt_sim', 'sp_local', 'yt_local']:
    RES['split'][k] = {'pre': hac(cmp.loc[cmp.index < cut, k]), 'post': hac(cmp.loc[cmp.index >= cut, k])}
    print(f"{k}: önce {RES['split'][k]['pre']['slope_per_year']:+.4f} (p={RES['split'][k]['pre']['p']:.2g}) sonra {RES['split'][k]['post']['slope_per_year']:+.4f} (p={RES['split'][k]['post']['p']:.2g})")

# ---------- country level comparison ----------
cws = cw[cw['week_end'].isin(sample_weeks)]; Yall = Y[Y['cc'].isin(countries)].merge(cws[['cc', 'week_end']], on=['cc', 'week_end'])
cs = pd.DataFrame({'sp_local': cws.groupby('cc')['local_share'].mean(), 'yt_local': Yall.groupby('cc')['local_share_song'].mean(),
                   'sp_jg': cws.groupby('cc')['jaccard_global'].mean(), 'yt_jg': Yall.groupby('cc')['jaccard_global'].mean(), 'n_weeks': cws.groupby('cc')['week_end'].nunique()})
cs['country'] = [NAME.get(c, c) for c in cs.index]; cs.round(3).to_csv(f'{so}/sp_vs_yt_country.csv')
from scipy.stats import spearmanr
RES['corr_country'] = {'local_pearson': float(cs['sp_local'].corr(cs['yt_local'])), 'local_spearman': float(spearmanr(cs['sp_local'], cs['yt_local'])[0]), 'jg_spearman': float(spearmanr(cs['sp_jg'], cs['yt_jg'])[0])}
print('ülke düzeyi korelasyon:', {k: round(v, 3) for k, v in RES['corr_country'].items()}); print(cs.sort_values('yt_local', ascending=False).round(3).to_string())
# pairwise structure: correlation of pair means
pm = pd.DataFrame({'sp': SIMf.groupby(['a', 'b'])['jaccard'].mean(), 'yt': YSc.groupby(['a', 'b'])['jaccard'].mean()}).dropna()
RES['corr_pairs'] = float(pm['sp'].corr(pm['yt'])); print('çift ortalamaları korelasyonu', round(RES['corr_pairs'], 3), 'n çift', len(pm))
# Türkiye all weeks: local share, global hit share, anomaly window on Spotify
if 'tr' in countries:
    trs = cw[cw['cc'] == 'tr'].set_index('week_end').sort_index(); try_ = Y[Y['cc'] == 'tr'].set_index('week_end').sort_index()
    win = (trs.index >= '2023-11-23') & (trs.index <= '2024-10-31'); pre = (trs.index >= '2022-11-01') & (trs.index < '2023-11-23'); post = (trs.index > '2024-10-31') & (trs.index <= '2025-10-31')
    RES['tr'] = {'sp_local_mean': float(trs['local_share'].mean()), 'yt_local_mean': float(try_['local_share_song'].mean()),
                 'sp_gh_win_ratio': float(trs.loc[win, 'global_hit_share'].mean() / ((trs.loc[pre, 'global_hit_share'].mean() + trs.loc[post, 'global_hit_share'].mean()) / 2)),
                 'yt_gh_win_ratio': float(try_.loc[win, 'global_hit_share'].mean() / ((try_.loc[pre, 'global_hit_share'].mean() + try_.loc[post, 'global_hit_share'].mean()) / 2)),
                 'sp_local_trend': hac(trs['local_share'], 26), 'yt_local_trend': hac(try_['local_share_song'], 26), 'corr_weekly_local': float(trs['local_share'].corr(try_['local_share_song']))}
    RES['tr']['sp_local_trend']['slope_per_year'] *= 4; RES['tr']['yt_local_trend']['slope_per_year'] *= 4  # weekly series: 52 not 13 per year
    print('Türkiye:', json.dumps(RES['tr'], ensure_ascii=False)[:600])
    trs.to_csv(f'{so}/sp_tr_weekly.csv')

# ---------- figures ----------
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 10, 'axes.spines.top': False, 'axes.spines.right': False})
C1, C2, C3, C4 = '#1f4e79', '#c0504d', '#6b8e23', '#7f7f7f'
f, ax = plt.subplots(1, 2, figsize=(11, 4))
ax[0].plot(cmp.index, cmp['yt_sim'].rolling(3, center=True, min_periods=1).mean(), color=C1, lw=2, label='YouTube Top 100'); ax[0].plot(cmp.index, cmp['sp_sim'].rolling(3, center=True, min_periods=1).mean(), color=C2, lw=2, label=f'Spotify Top {TOPN}')
ax[0].set_title(f'Ortalama ikili Jaccard, {len(full)} ortak ülke, örneklenen haftalar'); ax[0].legend(frameon=False)
ax[1].plot(cmp.index, cmp['yt_local'].rolling(3, center=True, min_periods=1).mean(), color=C1, lw=2, label='YouTube'); ax[1].plot(cmp.index, cmp['sp_local'].rolling(3, center=True, min_periods=1).mean(), color=C2, lw=2, label='Spotify')
ax[1].set_title('Yerli şarkı payı, ülke ortalaması'); ax[1].legend(frameon=False)
f.tight_layout(); f.savefig(f'{fig}/fig13_spotify_vs_youtube.png', dpi=160); plt.close(f)
f, ax = plt.subplots(figsize=(6, 5.5))
ax.scatter(cs['yt_local'], cs['sp_local'], color=C1, s=28)
for c, r in cs.iterrows(): ax.annotate(NAME.get(c, c), (r['yt_local'], r['sp_local']), fontsize=7.5, xytext=(3, 2), textcoords='offset points', color=C2 if c == 'tr' else '#333')
ax.plot([0, 1], [0, 1], color=C4, lw=0.8, ls='--'); ax.set_xlabel('YouTube yerli şarkı payı'); ax.set_ylabel(f'Spotify yerli şarkı payı (Top {TOPN})'); ax.set_title(f'Ülke ortalamaları, Spearman {RES["corr_country"]["local_spearman"]:.2f}')
f.tight_layout(); f.savefig(f'{fig}/fig14_spotify_country_scatter.png', dpi=160); plt.close(f)
if 'tr' in countries:
    f, ax = plt.subplots(figsize=(9, 3.8))
    ax.plot(try_.index, try_['global_hit_share'].rolling(5, center=True, min_periods=1).mean(), color=C1, lw=2, label='YouTube Top 100')
    ax.plot(trs.index, trs['global_hit_share'].rolling(5, center=True, min_periods=1).mean(), color=C2, lw=2, label=f'Spotify Top {TOPN}')
    ax.axvspan(pd.Timestamp('2023-11-23'), pd.Timestamp('2024-10-31'), color='#f0a30a', alpha=0.2, label='Kasım 2023 ila Ekim 2024'); ax.legend(frameon=False, fontsize=8.5)
    ax.set_title('Türkiye: küresel liste ile ortak şarkı payı, iki platform (5 haftalık hareketli ortalama)')
    f.tight_layout(); f.savefig(f'{fig}/fig15_tr_anomaly_spotify.png', dpi=160); plt.close(f)
json.dump(RES, open(f'{so}/results.json', 'w'), ensure_ascii=False, indent=1)
print('kaydedildi')
