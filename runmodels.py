from research import *
from pathlib import Path
import json
D=Path('warehouse')/Path('warehouse/latest').read_text()
m=pd.read_parquet(D/'market.parquet').set_index('Date').sort_index()
m.index=pd.to_datetime(m.index)
sectors=pd.read_parquet(D/'sector.parquet').pivot(index='Date',columns='sector',values='flow').fillna(0).sort_index()
sectors=sectors.loc[:,sectors.sum()>500]
print(m.tail(2),sectors.shape,flush=True)
out={'study':analysis(m),'clusters':clusters(sectors),'lab':lab(),'models':{}}
for name,y in [('Vacancies',m.stock),('Jobseekers',m.seekers),('New positions',m.flow)]+[(n,sectors[n]) for n in sectors.sum().nlargest(3).index]:
 out['models'][name]=forecasts(y);print(name,out['models'][name]['selected'],flush=True)
Path('models.json').write_text(json.dumps(out,allow_nan=False))
