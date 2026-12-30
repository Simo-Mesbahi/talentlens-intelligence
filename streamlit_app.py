"""Local interactive companion. Run with streamlit run streamlit_app.py."""
import json
from pathlib import Path
import pandas as pd
import streamlit as st
import plotly.express as px
import networkx as nx
import plotly.graph_objects as go
st.set_page_config(page_title='TalentLens',layout='wide')
@st.cache_data
def read(k):return json.load(open(Path(__file__).parent/'public'/(k+'.json')))
d=dict(read('data'),models=read('forward'))
m=pd.DataFrame(d['market'],columns=['Month','New','Vacancies','Jobseekers','Pressure']).set_index('Month')
nav=['Market','Europe','Exploration','Skills','Forecasting','Earnings','Segments','Econometrics','ESCO','Synthetic Product Analytics Lab','Evidence']
tab=st.sidebar.radio('TalentLens · LU / EU',nav)
st.title(tab)
st.caption('Independent research • '+d['checked'][:10]+' • '+d['vintage'])
def show(frame):
 st.dataframe(frame,width='stretch')
 st.download_button('Export CSV',frame.to_csv().encode('utf-8-sig'),file_name='TalentLens.csv',mime='text/csv')
def line(df):
 st.plotly_chart(px.line(df,template='plotly_white'),width='stretch')
if tab==nav[0]:
 n=st.slider('History in months',12,len(m),60)
 for col,(key,value) in zip(st.columns(4),m.iloc[-1].items()):col.metric(key,f'{value:,.1f}',f'{100*(value/m.iloc[-13][key]-1):.1f}% YoY')
 st.caption('ADEM • Emploi only • Pressure = vacancies per 100 available resident jobseekers.')
 sel=st.multiselect('Series',m.columns,['New','Vacancies'])
 if sel:line(m.tail(n)[sel])
 z=pd.DataFrame(read('sectors'),columns=['Month','NACE','New','Stock'])
 ind=st.selectbox('NACE',sorted(z.NACE.unique()))
 show(z[z.NACE==ind].head(n))
elif tab==nav[1]:
 a=pd.DataFrame({k:dict(v) for k,v in d['eu'].items()}).sort_index()
 st.caption('Eurostat • unemployment rate, seasonally adjusted, % active population')
 gs=st.multiselect('Geography',a.columns,list(a.columns))
 if gs:line(a[gs]);show(a[gs])
elif tab==nav[2]:
 st.dataframe(m.describe())
 line(m[['Vacancies']].assign(Trend=d['study']['trend']))
 st.plotly_chart(px.imshow(m.iloc[:,:3].pct_change(12).corr(st.selectbox('Correlation',['pearson','spearman','kendall'])),zmin=-1,zmax=1,text_auto='.2f',color_continuous_scale='RdBu'))
 show(pd.DataFrame(d['study']['summary']).T)
elif tab==nav[3]:
 st.caption('ADEM • Jan 2022 – Jun 2026 • distinct ads, not positions')
 j=pd.DataFrame(read('jobs'),columns=['Code','Occupation','Ads','Skill','Count'])
 job=st.selectbox('Occupation',j.Occupation.unique())
 a=j[j.Occupation==job]
 st.plotly_chart(px.bar(a,x='Count',y='Skill',orientation='h'))
 v=pd.DataFrame(read('skills'),columns=['Skill','Ads','H1 25','H1 26','Δ pp'])
 show(v[v.Skill.str.contains(st.text_input('Skill'),case=False,regex=False)])
 p=pd.DataFrame(read('pairs'),columns=['A','B','Ads','Lift','Group A','Group B'])
 s=st.selectbox('Skill network',sorted(set(p.A)|set(p.B)))
 edges=p[(p.A==s)|(p.B==s)].head(12)
 g=nx.from_pandas_edgelist(edges,'A','B','Lift')
 pos=nx.spring_layout(g,seed=42)
 fig=go.Figure()
 for a,b in g.edges:
  fig.add_scatter(x=[pos[a][0],pos[b][0]],y=[pos[a][1],pos[b][1]],mode='lines',line_color='#69a69e',showlegend=False)
 fig.add_scatter(x=[x for x,y in pos.values()],y=[y for x,y in pos.values()],text=list(pos),mode='markers+text',textposition='top center',showlegend=False)
 st.plotly_chart(fig);st.dataframe(edges)
elif tab==nav[4]:
 a=d['models'][st.selectbox('Target',list(d['models']))]
 st.caption('December 2026 estimate • selected on validation: '+a['selected']+' • sector values are new positions')
 k=st.selectbox('Compare',[x['model'] for x in a['scores']],index=3)
 line(pd.DataFrame({'Actual':a['actual'],k:a['predictions'][[x['model'] for x in a['scores']].index(k)]},index=m.index[-24:]))
 show(pd.DataFrame(a['scores']))
elif tab==nav[5]:
 z=pd.DataFrame(d['salary'],columns=['Sector','Year','Mean','Women','Men'])
 ind=st.selectbox('Industry',z.Sector.unique())
 eu=read('earnings')
 st.subheader('Eurostat • annual full-time adjusted earnings (EUR)')
 line(pd.DataFrame(eu['rows'],columns=eu['columns']).set_index('Year'))
 st.caption('STATEC • nominal gross annual earnings in euros, full-time workers')
 a=z[z.Sector==ind].drop(columns='Sector').set_index('Year').sort_index();line(a);show(a)
elif tab==nav[6]:
 c=d['clusters'];i=st.selectbox('Method',range(len(c['models'])),format_func=lambda k:c['models'][k]['model'])
 b=c['models'][i];a=pd.DataFrame(c['points'],columns=['PC1','PC2']).assign(NACE=c['names'],Group=list(map(str,b['labels'])))
 st.plotly_chart(px.scatter(a,x='PC1',y='PC2',color='Group',hover_name='NACE'))
 st.caption('Exploratory only • weak separation • silhouette %.3f • stability %.3f'%(b['silhouette'],b['ARI']));show(a)
elif tab==nav[7]:
 st.caption('Annual growth rates • HAC(12) OLS • scenario is an association, not a forecast or causal effect')
 co=pd.DataFrame(d['study']['coeff']).T
 st.metric('Implied vacancy stock change','%.1f%%'%(co.OLS['const']+sum(co.OLS[k]*st.slider(k+' growth (%)',-30,30,0) for k in ['flow','seekers'])))
 st.write('Candidate breaks (fixed count):',d['study']['breaks']);show(co)
elif tab==nav[8]:
 atlas=read('atlas')
 st.caption('MiniLM concept explorer • closest neighbours by cosine, not simultaneous demand')
 i=st.selectbox('Skill',list(range(len(atlas))),index=next(i for i,r in enumerate(atlas) if r[1].startswith('Python (')),format_func=lambda i:atlas[i][1])
 st.dataframe(pd.DataFrame([[atlas[j][1],v] for j,v in atlas[i][3]],columns=['Related label','Cosine']))
 st.subheader('English alias benchmark • 4,112 labels')
 st.dataframe(pd.DataFrame(read('semantic')['metrics']).T)
 a=pd.DataFrame(read('esco'),columns=['URI','EN','FR','DE','NL'])
 q=st.text_input('Find a skill label')
 st.caption('Restricted multilingual subset · 113 labels only');st.dataframe(pd.DataFrame(d['search']).T);show(a[a.iloc[:,1:].apply(lambda col:col.str.contains(q,case=False,regex=False)).any(axis=1)])
elif tab==nav[9]:
 a=d['lab'];st.warning('Simulated weekly cohorts only. No observed users or transactions.')
 st.plotly_chart(go.Figure(go.Funnel(y=['Acquired','Activated','Paid'],x=a['funnel'])))
 st.write('Activation A/B',a['rates'],'p-value',a['p'])
 st.plotly_chart(px.imshow(a['cohorts'],text_auto='.1f',labels=dict(x='Week index',y='Cohort index',color='Retained %')))
 st.metric('8-week revenue per payer','€%.2f'%a['value'])
else:
 st.json(d['quality']);st.json(d['sources']);st.download_button('Research report',Path('public/report.html').read_bytes(),'TalentLens.html')
