"""Optional release gate for the published snapshot. No writes or credentials."""
import hashlib,json,subprocess,sys
from pathlib import Path
def check():
 for cmd in [[sys.executable,'tests.py'],[sys.executable,'test_app.py'],['node','--check','public/lang.js'],['node','--check','public/app.js'],['node','--check','public/enhance.js']]:
  subprocess.run(cmd,check=True)
 for path,expected in json.loads(Path('release-lock.json').read_text()).items():
  if hashlib.sha256(Path(path).read_bytes()).hexdigest()!=expected:
   raise ValueError(f'Snapshot drift: {path}')
 print('Verified frozen snapshot')
if __name__=='__main__':check()
