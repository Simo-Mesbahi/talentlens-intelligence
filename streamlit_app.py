"""Local interactive companion. Run with streamlit run streamlit_app.py."""
import json
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import networkx as nx
import plotly.graph_objects as go
st.set_page_config(page_title='TalentLens',layout='wide')
locale=st.sidebar.selectbox('Language / Langue / Sprache',['EN','FR','DE'])
catalog=json.loads(Path('public/lang.js').read_text().split('=',1)[1].split(';\n',1)[0])
def tr(t):
 if not isinstance(t,str):return t
 if len(t)>4 and t[1:4]==' - ' and t[0] in catalog['nace']:
  return t[0]+' · '+catalog['nace'][t[0]][['EN','FR','DE'].index(locale)]
 if locale=='EN':return t
 return catalog['terms'].get(t,[t,t])[['FR','DE'].index(locale)]
def local(frame):
 df=frame.rename(index=tr,columns=tr)
 if df.index.name:df.index.name=tr(df.index.name)
 return df
@st.cache_data
def read(k):return json.load(open(Path(__file__).parent/'public'/(k+'.json')))
d=dict(read('data'),models=read('forward'))
m=pd.DataFrame(d['market'],columns=['Month','New','Vacancies','Jobseekers','Pressure']).set_index('Month')
nav=['Market','Europe','Exploration','Skills','Forecasting','Earnings','Segments','Econometrics','ESCO','Synthetic Product Analytics Lab','Evidence']
tab=st.sidebar.radio('TalentLens · LU / EU',nav,format_func=tr)
st.title(tr(tab))
st.caption(tr('Independent research')+' • '+d['checked'][:10]+' • '+d['vintage'])
def show(frame):
 frame=local(frame)
 st.dataframe(frame,width='stretch')
 st.download_button(tr('Export CSV'),frame.to_csv().encode('utf-8-sig'),file_name='TalentLens.csv',mime='text/csv')
def line(df):
 st.plotly_chart(px.line(local(df),template='plotly_white'),width='stretch')
if tab==nav[0]:
 n=st.slider(tr('History in months'),12,len(m),60)
 for col,(key,value) in zip(st.columns(4),m.iloc[-1].items()):col.metric(tr(key),f'{value:,.1f}',f'{100*(value/m.iloc[-13][key]-1):.1f}% '+tr('YoY'))
 st.caption(tr('ADEM • Emploi only • Pressure = vacancies per 100 available resident jobseekers.'))
 sel=st.multiselect(tr('Series'),m.columns,['New','Vacancies'],format_func=tr)
 if sel:line(m.tail(n)[sel])
 z=pd.DataFrame(read('sectors'),columns=['Month','NACE','New','Stock'])
 ind=st.selectbox(tr('NACE'),sorted(z.NACE.unique()),format_func=tr)
 show(z[z.NACE==ind].head(n))
elif tab==nav[1]:
 a=pd.DataFrame({k:dict(v) for k,v in d['eu'].items()}).sort_index()
 st.caption(tr('Eurostat • unemployment rate, seasonally adjusted, % active population'))
 gs=st.multiselect(tr('Geography'),a.columns,list(a.columns))
 if gs:line(a[gs]);show(a[gs])
elif tab==nav[2]:
 st.dataframe(local(m.describe()))
 line(m[['Vacancies']].assign(Trend=d['study']['trend']))
 st.plotly_chart(px.imshow(m.iloc[:,:3].pct_change(12).corr(st.selectbox(tr('Correlation'),['pearson','spearman','kendall'])),zmin=-1,zmax=1,text_auto='.2f',color_continuous_scale='RdBu'))
 show(pd.DataFrame(d['study']['summary']).T)
elif tab==nav[3]:
 st.caption(tr('ADEM • Jan 2022 – Jun 2026 • distinct ads, not positions'))
 j=pd.DataFrame(read('jobs'),columns=['Code','Occupation','Ads','Skill','Count'])
 job=st.selectbox(tr('Occupation'),j.Occupation.unique())
 a=j[j.Occupation==job]
 st.plotly_chart(px.bar(a,x='Count',y='Skill',labels={'Count':tr('Count'),'Skill':tr('Skill')},orientation='h'))
 v=pd.DataFrame(read('skills'),columns=['Skill','Ads','H1 25','H1 26','Δ pp'])
 show(v[v.Skill.str.contains(st.text_input(tr('Skill')),case=False,regex=False)])
 p=pd.DataFrame(read('pairs'),columns=['A','B','Ads','Lift','Group A','Group B'])
 s=st.selectbox(tr('Skill network'),sorted(set(p.A)|set(p.B)))
 edges=p[(p.A==s)|(p.B==s)].head(12)
 g=nx.from_pandas_edgelist(edges,'A','B','Lift')
 pos=nx.spring_layout(g,seed=42)
 fig=go.Figure()
 for a,b in g.edges:
  fig.add_scatter(x=[pos[a][0],pos[b][0]],y=[pos[a][1],pos[b][1]],mode='lines',line_color='#69a69e',showlegend=False)
 fig.add_scatter(x=[x for x,y in pos.values()],y=[y for x,y in pos.values()],text=list(pos),mode='markers+text',textposition='top center',showlegend=False)
 st.plotly_chart(fig);st.dataframe(local(edges))
elif tab==nav[4]:
 a=d['models'][st.selectbox(tr('Target'),list(d['models']),format_func=tr)]
 st.caption(tr('December 2026 estimate • selected on validation: ')+tr(a['selected'])+tr(' • sector values are new positions'))
 k=st.selectbox(tr('Compare'),[x['model'] for x in a['scores']],index=3,format_func=tr)
 line(pd.DataFrame({'Actual':a['actual'],k:a['predictions'][[x['model'] for x in a['scores']].index(k)]},index=m.index[-24:]))
 show(pd.DataFrame(a['scores']))
elif tab==nav[5]:
 z=pd.DataFrame(d['salary'],columns=['Sector','Year','Mean','Women','Men'])
 ind=st.selectbox(tr('Industry'),z.Sector.unique(),format_func=tr)
 eu=read('earnings')
 st.subheader(tr('Eurostat • annual full-time adjusted earnings (EUR)'))
 line(pd.DataFrame(eu['rows'],columns=eu['columns']).set_index('Year'))
 st.caption(tr('STATEC • nominal gross annual earnings in euros, full-time workers'))
 a=z[z.Sector==ind].drop(columns='Sector').set_index('Year').sort_index();line(a);show(a)
elif tab==nav[6]:
 c=d['clusters'];i=st.selectbox(tr('Method'),range(len(c['models'])),format_func=lambda k:c['models'][k]['model'])
 b=c['models'][i];a=pd.DataFrame(c['points'],columns=['PC1','PC2']).assign(NACE=list(map(tr,c['names'])),Group=list(map(str,b['labels'])))
 st.plotly_chart(px.scatter(a,x='PC1',y='PC2',color='Group',labels={'Group':tr('Group')},hover_name='NACE'))
 st.caption(tr('Exploratory only • weak separation • silhouette %.3f • stability %.3f')%(b['silhouette'],b['ARI']));show(a)
elif tab==nav[7]:
 st.caption(tr('Annual growth rates • HAC(12) OLS • scenario is an association, not a forecast or causal effect'))
 co=pd.DataFrame(d['study']['coeff']).T
 st.metric(tr('Implied vacancy stock change'),'%.1f%%'%(co.OLS['const']+sum(co.OLS[k]*st.slider(tr(k)+' · '+tr('Growth')+' (%)',-30,30,0) for k in ['flow','seekers'])))
 st.write(tr('Candidate breaks (fixed count):'),d['study']['breaks']);show(co)
elif tab==nav[8]:
 atlas=read('atlas')
 st.caption(tr('MiniLM concept explorer • closest neighbours by cosine, not simultaneous demand'))
 i=st.selectbox(tr('Skill'),list(range(len(atlas))),index=next(i for i,r in enumerate(atlas) if r[1].startswith('Python (')),format_func=lambda i:atlas[i][1])
 st.dataframe(pd.DataFrame([[atlas[j][1],v] for j,v in atlas[i][3]],columns=['Related label','Cosine']))
 st.subheader(tr('English alias benchmark • 4,112 labels'))
 st.dataframe(pd.DataFrame(read('semantic')['metrics']).T)
 a=pd.DataFrame(read('esco'),columns=['URI','EN','FR','DE','NL'])
 q=st.text_input(tr('Find a skill label'))
 st.caption(tr('Restricted multilingual subset · 113 labels only'));st.dataframe(pd.DataFrame(d['search']).T);show(a[a.iloc[:,1:].apply(lambda col:col.str.contains(q,case=False,regex=False)).any(axis=1)])
elif tab==nav[9]:
 a=d['lab'];st.warning(tr('Simulated weekly cohorts only. No observed users or transactions.'))
 st.plotly_chart(go.Figure(go.Funnel(y=list(map(tr,['Acquired','Activated','Paid'])),x=a['funnel'])))
 st.write(tr('Activation A/B'),a['rates'],'p-value',a['p'])
 st.plotly_chart(px.imshow(a['cohorts'],text_auto='.1f',labels=dict(x='Week index',y='Cohort index',color='Retained %')))
 st.metric(tr('8-week revenue per payer'),'€%.2f'%a['value'])
else:
 st.json({tr(k):v for k,v in d['quality'].items()});st.json(d['sources']);st.download_button(tr('Research report'),Path('public/report'+('' if locale=='EN' else '-'+locale.lower())+'.html').read_bytes(),'TalentLens.html')
