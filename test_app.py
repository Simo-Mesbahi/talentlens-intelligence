from streamlit.testing.v1 import AppTest
for lang in ['EN','FR','DE']:
 a=AppTest.from_file('streamlit_app.py',default_timeout=30).run()
 assert not a.exception,a.exception
 a.sidebar.selectbox[0].set_value(lang).run()
 assert not a.exception,a.exception
 for name in ['Market','Europe','Exploration','Skills','Forecasting','Earnings','Segments','Econometrics','ESCO','Synthetic Product Analytics Lab','Evidence']:
  a.radio[0].set_value(name).run()
  assert not a.exception,(name,a.exception)
  print(lang,name,'OK')
