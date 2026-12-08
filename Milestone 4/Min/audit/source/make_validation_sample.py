"""Draw a 500 song validation sample for manual coding (two coders), stratified by country, weighted by slot weeks.
Outputs: out/validation/kodlama_ornegi_500.xlsx (blind coding sheet), out/validation/kodlama_anahtar_500.csv (algorithm key, kept separate).
"""
import pandas as pd, numpy as np, os, urllib.parse
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
base = '/home/claude/ytcharts/multi'; out = f'{base}/out'; vd = f'{out}/validation'; os.makedirs(vd, exist_ok=True)
rng = np.random.default_rng(20261023)
R = pd.read_parquet(f'{out}/rows_enriched.parquet'); SH = pd.read_parquet(f'{out}/song_home.parquet')
lang = pd.read_csv(f'{base}/covariates/language.csv'); NAME = dict(zip(lang['cc'], lang['country_tr']))
countries = sorted(R['cc'].unique()); per = int(np.ceil(500 / len(countries)))  # 12 per country → 516, trimmed to 500
chosen = []
for cc in countries:
    w = R[R['cc'] == cc].groupby('key').size()
    w = w[~w.index.isin(chosen)]
    pick = rng.choice(w.index.values, size=per, replace=False, p=(w / w.sum()).values)
    chosen.extend(pick.tolist())
chosen = chosen[:500] if len(chosen) >= 500 else chosen
S = SH.set_index('key').loc[chosen].reset_index()
S['no'] = np.arange(1, len(S) + 1)
def link(k, title, artists):
    if k.startswith('T:'): return 'https://www.youtube.com/results?search_query=' + urllib.parse.quote_plus(f'{title} {artists}')
    return f'https://www.youtube.com/watch?v={k}'
S['youtube_link'] = [link(k, t, a) for k, t, a in zip(S['key'], S['title'], S['artists'])]
S['release_year'] = pd.to_datetime(S['release_date'], errors='coerce').dt.year
# countries where the song charted (for the key file only)
cl = R[R['key'].isin(chosen)].groupby('key')['cc'].agg(lambda s: ';'.join(sorted(set(s))))
S['charted_in'] = S['key'].map(cl)
S['sampled_for'] = ''  # which stratum drew it
strat = {}
i = 0
for cc in countries:
    for _ in range(per):
        if i < len(chosen): strat[chosen[i]] = cc; i += 1
S['sampled_for'] = S['key'].map(strat)
key = S[['no', 'key', 'title', 'artists', 'lead', 'lead_id', 'release_year', 'home_song', 'home_artist', 'home_source', 'home_song_chart', 'n_countries', 'total_weeks', 'charted_in', 'sampled_for']]
key.to_csv(f'{vd}/kodlama_anahtar_500.csv', index=False, encoding='utf-8-sig')

# blind coding workbook
wb = Workbook(); ws = wb.active; ws.title = 'Kodlama'
HF = Font(name='Arial', bold=True, color='FFFFFF'); HFILL = PatternFill('solid', fgColor='1F3A5F'); BF = Font(name='Arial')
cols = ['no', 'baslik', 'sanatcilar', 'youtube_link', 'cikis_yili', 'sanatci_ulke', 'sanatci_ulke_guven', 'sarki_dili', 'diaspora', 'tur', 'not']
widths = [6, 42, 36, 48, 10, 14, 16, 14, 10, 16, 30]
for j, (c, w) in enumerate(zip(cols, widths), start=1):
    cell = ws.cell(row=1, column=j, value=c); cell.font = HF; cell.fill = HFILL; ws.column_dimensions[cell.column_letter].width = w
for r, row in enumerate(S.itertuples(index=False), start=2):
    vals = [row.no, row.title, row.artists, row.youtube_link, int(row.release_year) if pd.notna(row.release_year) else None, '', '', '', '', '', '']
    for j, v in enumerate(vals, start=1): ws.cell(row=r, column=j, value=v).font = BF
ws.freeze_panes = 'A2'
wn = wb.create_sheet('Yonerge')
notes = [
 ('Amaç', 'Algoritmanın her şarkıya atadığı "ev ülkesi"nin doğruluğunu ölçmek. 500 şarkı, 43 ülkenin listelerinden slot ağırlıklı ve ülkeye göre katmanlı rastgele seçildi. İki kodlayıcı birbirinden bağımsız kodlar; sonra uyuşma (Cohen kappa) ve algoritma doğruluğu hesaplanır.'),
 ('sanatci_ulke', 'Baş sanatçının (listedeki ilk sanatçı) kariyerinin bağlı olduğu ülke. ISO 2 harfli kod yazın (TR, US, GB, DE, KR, BR, NG ...). Grup ise grubun kurulduğu ülke. Birden çok ülke varsa kariyerin ağırlıklı olduğu ülke; kararsız kalırsanız ikisini noktalı virgülle yazın (TR;DE).'),
 ('Diaspora kuralı', 'Göçmen kökenli sanatçılar (örnek: Almanya doğumlu Türk kökenli rapçi) için kariyerin yürütüldüğü ülke yazılır (DE); diaspora sütununa kökenin ülkesi yazılır (TR). Köken bilgisi yoksa boş bırakın.'),
 ('sanatci_ulke_guven', 'yuksek: Wikipedia ya da resmî kaynakla doğrulandı. orta: dolaylı ipucu (dil, plak şirketi, sosyal medya). dusuk: tahmin. Bulunamadıysa sanatci_ulke sütununa ? yazın.'),
 ('sarki_dili', 'Sözlerin ana dili (Türkçe, İngilizce, İspanyolca, Korece ...). Enstrümantal ise "enstrümantal". İki dil belirginse noktalı virgülle ayırın.'),
 ('tur', 'İsteğe bağlı: pop, rap, arabesk, rock, elektronik, halk, Kore popu, Latin, Afrobeats, film müziği ...'),
 ('Kaynaklar', 'YouTube bağlantısı (video açıklaması, kanal), Wikipedia, Discogs, MusicBrainz, Spotify sanatçı sayfası, plak şirketi sayfası.'),
 ('Körlük', 'Algoritmanın atamasını içeren anahtar dosya ayrı tutulur; kodlama sırasında bakılmaz.'),
 ('Süre', 'Şarkı başına ortalama 1 ila 2 dakika hedeflenir; 500 şarkı için yaklaşık 10 ila 15 saat.'),
]
wn.column_dimensions['A'].width = 22; wn.column_dimensions['B'].width = 120
for r, (a, b) in enumerate(notes, start=1):
    wn.cell(row=r, column=1, value=a).font = Font(name='Arial', bold=True); c = wn.cell(row=r, column=2, value=b); c.font = BF; c.alignment = Alignment(wrap_text=True, vertical='top')
wb.save(f'{vd}/kodlama_ornegi_500.xlsx')
print('örnek', len(S), 'şarkı; kaynak dağılımı', S['home_source'].value_counts().to_dict(), '; ülke başına', per)
print(S[['no', 'title', 'artists', 'home_song', 'home_source', 'sampled_for']].head(12).to_string())
