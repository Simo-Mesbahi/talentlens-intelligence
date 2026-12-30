from streamlit.testing.v1 import AppTest
a=AppTest.from_file('streamlit_app.py',default_timeout=30).run()
assert not a.exception,a.exception
for name in a.radio[0].options:
 a.radio[0].set_value(name).run()
 assert not a.exception,(name,a.exception)
 print(name,'OK')
