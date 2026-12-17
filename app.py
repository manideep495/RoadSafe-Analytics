from pathlib import Path
from io import BytesIO
import json
import numpy as np
import pandas as pd
from flask import Flask, jsonify, render_template, request, send_file
from sklearn.cluster import KMeans, DBSCAN
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import silhouette_score
from sklearn.neighbors import KernelDensity

ROOT = Path(__file__).resolve().parent
DATA = ROOT / 'data'
DATA.mkdir(exist_ok=True)
DEMO_PATH = DATA / 'demo_accidents.csv'
app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 12 * 1024 * 1024

DEMO = [
 ('Bengaluru Urban',2019,1240,312),('Bengaluru Urban',2020,890,241),('Bengaluru Urban',2021,1190,287),('Bengaluru Urban',2022,1380,326),('Bengaluru Urban',2023,1510,351),
 ('Mysuru',2019,520,126),('Mysuru',2020,410,101),('Mysuru',2021,488,119),('Mysuru',2022,556,130),('Mysuru',2023,602,143),
 ('Belagavi',2019,610,159),('Belagavi',2020,490,128),('Belagavi',2021,580,145),('Belagavi',2022,647,168),('Belagavi',2023,710,183),
 ('Dakshina Kannada',2019,570,119),('Dakshina Kannada',2020,440,96),('Dakshina Kannada',2021,516,110),('Dakshina Kannada',2022,588,123),('Dakshina Kannada',2023,630,132),
 ('Dharwad',2019,430,112),('Dharwad',2020,340,91),('Dharwad',2021,395,102),('Dharwad',2022,460,119),('Dharwad',2023,498,127),
 ('Kalaburagi',2019,390,121),('Kalaburagi',2020,315,99),('Kalaburagi',2021,365,111),('Kalaburagi',2022,420,129),('Kalaburagi',2023,455,137),
 ('Tumakuru',2019,480,138),('Tumakuru',2020,375,110),('Tumakuru',2021,442,124),('Tumakuru',2022,510,145),('Tumakuru',2023,552,156),
 ('Udupi',2019,280,55),('Udupi',2020,220,46),('Udupi',2021,260,51),('Udupi',2022,301,62),('Udupi',2023,325,67),
 ('Ballari',2019,350,105),('Ballari',2020,282,88),('Ballari',2021,330,97),('Ballari',2022,378,113),('Ballari',2023,412,122),
 ('Hassan',2019,320,81),('Hassan',2020,250,66),('Hassan',2021,294,72),('Hassan',2022,340,86),('Hassan',2023,369,92),
 ('Shivamogga',2019,305,69),('Shivamogga',2020,240,58),('Shivamogga',2021,285,62),('Shivamogga',2022,328,74),('Shivamogga',2023,354,79),
 ('Chikkamagaluru',2019,210,52),('Chikkamagaluru',2020,168,43),('Chikkamagaluru',2021,198,48),('Chikkamagaluru',2022,230,57),('Chikkamagaluru',2023,249,61),
 ('Kodagu',2019,145,31),('Kodagu',2020,117,25),('Kodagu',2021,138,28),('Kodagu',2022,158,34),('Kodagu',2023,172,37),
 ('Kolar',2019,275,83),('Kolar',2020,218,67),('Kolar',2021,256,75),('Kolar',2022,295,90),('Kolar',2023,320,97),
 ('Vijayapura',2019,290,88),('Vijayapura',2020,231,70),('Vijayapura',2021,271,80),('Vijayapura',2022,312,94),('Vijayapura',2023,338,101),
 ('Mandya',2019,330,76),('Mandya',2020,260,63),('Mandya',2021,307,71),('Mandya',2022,353,82),('Mandya',2023,382,88),
 ('Raichur',2019,245,79),('Raichur',2020,194,64),('Raichur',2021,229,73),('Raichur',2022,263,85),('Raichur',2023,285,91),
 ('Bidar',2019,205,63),('Bidar',2020,162,51),('Bidar',2021,191,58),('Bidar',2022,220,67),('Bidar',2023,238,72),
 ('Chitradurga',2019,260,78),('Chitradurga',2020,207,63),('Chitradurga',2021,244,72),('Chitradurga',2022,281,83),('Chitradurga',2023,304,90),
 ('Uttara Kannada',2019,230,48),('Uttara Kannada',2020,184,40),('Uttara Kannada',2021,216,44),('Uttara Kannada',2022,249,51),('Uttara Kannada',2023,270,55),
]
if not DEMO_PATH.exists():
    pd.DataFrame(DEMO, columns=['District','Year','Accident Count','Death Count']).to_csv(DEMO_PATH,index=False)

ALIASES = {'accidents':'Accident Count','accident_count':'Accident Count','deaths':'Death Count','death_count':'Death Count','district':'District','year':'Year','latitude':'Latitude','longitude':'Longitude','severity':'Severity'}
REQUIRED = ['District','Year','Accident Count','Death Count']
def normalize(df):
    df=df.copy(); df.columns=[str(c).strip() for c in df.columns]
    rename={c: ALIASES.get(c.strip().lower().replace(' ','_'), c.strip()) for c in df.columns}
    df=df.rename(columns=rename)
    return df
def load_frame():
    if 'uploaded_data' in app.config: return app.config['uploaded_data'].copy(), app.config.get('data_source','Uploaded dataset')
    return pd.read_csv(DEMO_PATH), 'DEMO DATA — illustrative only, not official accident statistics'
def clean_frame(df):
    d=normalize(df)
    missing=[c for c in REQUIRED if c not in d.columns]
    if missing: raise ValueError('Required columns missing: '+', '.join(missing))
    d=d.dropna(subset=REQUIRED).copy()
    for c in ['Year','Accident Count','Death Count']:
        d[c]=pd.to_numeric(d[c],errors='coerce')
    d=d.dropna(subset=['Year','Accident Count','Death Count'])
    d['Year']=d.Year.astype(int); d['Accident Count']=d['Accident Count'].clip(lower=0); d['Death Count']=d['Death Count'].clip(lower=0)
    d['District']=d.District.astype(str).str.strip()
    return d
def analytics(filters=None):
    raw,source=load_frame(); d=clean_frame(raw); filters=filters or {}
    if filters.get('district') and filters['district']!='All districts': d=d[d.District==filters['district']]
    if filters.get('year') and filters['year']!='All years': d=d[d.Year==int(filters['year'])]
    if filters.get('min_accidents'): d=d[d['Accident Count']>=float(filters['min_accidents'])]
    if filters.get('min_deaths'): d=d[d['Death Count']>=float(filters['min_deaths'])]
    return d,source
def risk_table(d):
    g=d.groupby('District',as_index=False).agg(accidents=('Accident Count','sum'),deaths=('Death Count','sum'),years=('Year','nunique'))
    if g.empty: return g
    # transparent composite percentile score; equal weights for accident and fatality volume
    g['accident_pct']=g.accidents.rank(pct=True); g['death_pct']=g.deaths.rank(pct=True)
    g['risk_score']=((g.accident_pct+g.death_pct)/2*100).round(1)
    g['risk']=np.select([g.risk_score>=67,g.risk_score>=34],['High','Medium'],default='Low')
    if 'Severity' in d.columns:
        labels=d['Severity'].astype(str).str.strip().str.lower()
        weights=np.select([labels.str.contains('fatal|death|critical|severe',regex=True),labels.str.contains('serious|moderate|major',regex=True),labels.str.contains('minor|slight|low',regex=True)],[3,2,1],default=0)
        weighted=pd.DataFrame({'District':d['District'],'weight':weights}).groupby('District').weight.sum()
        g['severity_weighted_score']=(weighted.reindex(g.District).fillna(0).rank(pct=True)*100).round(1).values
    return g.sort_values(['risk_score','accidents'],ascending=False)
@app.get('/')
def home(): return render_template('index.html',page='home')
@app.get('/<page>')
def pages(page):
    valid=['dashboard','analysis','hotspots','map','data','about']
    if page not in valid: return render_template('index.html',page='home'),404
    return render_template('index.html',page=page)
@app.get('/api/summary')
def summary():
    try:
        d,source=analytics(request.args); risks=risk_table(d)
        years=sorted(d.Year.unique().tolist()); districts=sorted(d.District.unique().tolist())
        yearly=d.groupby('Year',as_index=False).agg(accidents=('Accident Count','sum'),deaths=('Death Count','sum'))
        bydist=d.groupby('District',as_index=False).agg(accidents=('Accident Count','sum'),deaths=('Death Count','sum')).sort_values('accidents',ascending=False)
        severity=d.dropna(subset=['Severity']).groupby('Severity').size().rename_axis('severity').reset_index(name='count').to_dict('records') if 'Severity' in d.columns else []
        risk_cols=['District','accidents','deaths','risk_score','risk']+(['severity_weighted_score'] if 'severity_weighted_score' in risks else [])
        result={'source':source,'total_accidents':int(d['Accident Count'].sum()),'total_deaths':int(d['Death Count'].sum()),'district_count':len(districts),'average_accidents':round(float(d['Accident Count'].mean()),1) if len(d) else 0,'top_district':str(risks.iloc[0].District) if len(risks) else '—','top_year':int(yearly.loc[yearly.accidents.idxmax(),'Year']) if len(yearly) else '—','years':years,'districts':districts,'yearly':yearly.to_dict('records'),'districts_data':bydist.to_dict('records'),'severity':severity,'ranking':risks[risk_cols].to_dict('records'),'rows':d.to_dict('records'),'has_coordinates':bool({'Latitude','Longitude'}<=set(d.columns) and d[['Latitude','Longitude']].notna().all(axis=1).any()),'has_severity':'Severity' in d.columns}
        return jsonify(result)
    except Exception as e: return jsonify(error=str(e)),400
@app.post('/api/upload')
def upload():
    f=request.files.get('file')
    if not f or not f.filename.lower().endswith('.csv'): return jsonify(error='Choose a CSV file.'),400
    try:
        raw=pd.read_csv(f); normalized=normalize(raw); clean=clean_frame(normalized)
        app.config['uploaded_data']=clean; app.config['data_source']=f'Uploaded dataset: {f.filename}'
        return jsonify(message='CSV validated and loaded.',filename=f.filename,rows=len(clean),columns=list(clean.columns),missing=raw.isna().sum().to_dict(),duplicates=int(raw.duplicated().sum()),optional=[c for c in ['Latitude','Longitude','Date','Time','Weather','Road Type','Vehicle Type','Severity'] if c in clean.columns])
    except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/export')
def export():
    try:
        d,_=analytics(request.args); out=BytesIO(); d.to_csv(out,index=False); out.seek(0)
        return send_file(out,mimetype='text/csv',as_attachment=True,download_name='roadsafe_filtered_data.csv')
    except Exception as e: return jsonify(error=str(e)),400
@app.get('/api/hotspots')
def hotspots():
    try:
        d,_=analytics(); risks=risk_table(d)
        risk_cols=['District','accidents','deaths','risk_score','risk']+(['severity_weighted_score'] if 'severity_weighted_score' in risks else [])
        result={'ranking':risks[risk_cols].to_dict('records'),'methods':[],'coordinates_available':False}
        if 'severity_weighted_score' in risks:
            result['methods'].append('Severity-weighted district ranking is available: Fatal/Critical/Severe labels weigh 3, Serious/Moderate/Major weigh 2, Minor/Slight/Low weigh 1; unrecognized labels weigh 0.')
        if {'Latitude','Longitude'}<=set(d.columns):
            geo=d.copy(); geo['Latitude']=pd.to_numeric(geo['Latitude'],errors='coerce'); geo['Longitude']=pd.to_numeric(geo['Longitude'],errors='coerce')
            geo=geo.dropna(subset=['Latitude','Longitude']); geo=geo[geo.Latitude.between(-90,90)&geo.Longitude.between(-180,180)]
            if len(geo)>=3:
                X=np.radians(geo[['Latitude','Longitude']].astype(float).values)
                labels=DBSCAN(eps=25/6371.0088,min_samples=2,metric='haversine').fit_predict(X); result['coordinates_available']=True
                result['spatial_clusters']=int(len(set(labels)-{-1})); result['noise_points']=int((labels==-1).sum())
                u,c=np.unique(labels,return_counts=True); result['cluster_counts']=[{'cluster':int(a),'points':int(b)} for a,b in zip(u,c)]
                kde=KernelDensity(kernel='gaussian',metric='haversine',bandwidth=10/6371.0088).fit(X); density=kde.score_samples(X)
                result['kde']={'observations':int(len(X)),'bandwidth_km':10,'highest_density_score':round(float(np.max(density)),4),'median_density_score':round(float(np.median(density)),4)}
                result['methods'].append('Spatial DBSCAN groups uploaded coordinate rows within 25 km using haversine distance (min_samples=2).')
                result['methods'].append('Kernel Density Estimation fits a Gaussian density surface to uploaded coordinates with a 10 km bandwidth. Scores are relative density estimates, not accident probabilities.')
        feat=risks[['accidents','deaths']].values
        if len(feat)>=3 and len(np.unique(feat,axis=0))>=2:
            X=StandardScaler().fit_transform(feat); k=min(3,len(feat)-1)
            labels=KMeans(n_clusters=k,random_state=42,n_init=10).fit_predict(X)
            result['kmeans']=[{'district':str(r.District),'group':int(l)} for r,l in zip(risks.itertuples(),labels)]
            if len(set(labels))>1 and len(set(labels))<len(labels): result['silhouette']=round(float(silhouette_score(X,labels)),3)
            result['methods'].append('K-Means groups districts using annual aggregate accident and death totals, scaled to comparable units.')
        result['methods'].append('KDE needs actual coordinate-level observations. District aggregate data cannot produce a geographic density surface.')
        return jsonify(result)
    except Exception as e: return jsonify(error=str(e)),400
@app.get('/health')
def health(): return jsonify(status='ok')
if __name__=='__main__': app.run(debug=True,port=5000)
