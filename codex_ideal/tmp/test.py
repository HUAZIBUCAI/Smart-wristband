from pathlib import Path
from pypdf import PdfReader
from PIL import Image
import json, re, zipfile, xml.etree.ElementTree as et
data=json.loads(Path('tmp/list.json').read_text(encoding='utf-8'))
pdf=next(Path('output/pdf').glob('*.pdf'))
sheet=next(Path('outputs').glob('*/*.xlsx'))
d=PdfReader(pdf)
assert len(d.pages)==9
urls=[a.get_object()['/A']['/URI'] for a in d.pages[-1].get('/Annots',[])]
assert set(urls)==set(data['urls'].values())
print('PDF OK',len(d.pages),'pages',len(urls),'links')
texts=[p.extract_text() for p in d.pages]
assert all(row[0] in texts[1]+texts[2] for row in data['items'])
assert all(row[0] in texts[7] for row in data['extras'])
assert 'GPIO8' in texts[4]
with zipfile.ZipFile(sheet) as package:
 assert package.testzip()==None
 ns={'m':'http://schemas.openxmlformats.org/spreadsheetml/2006/main'}
 sst=[''.join(i.itertext()) for i in et.fromstring(package.read('xl/sharedStrings.xml'))]
 for k in (1,2):
  root=et.fromstring(package.read(f'xl/worksheets/sheet{k}.xml'))
  rows={}
  for e in root.findall('.//m:c',ns):
   val=e.findtext('m:v',namespaces=ns)
   if val is None:continue
   assert e.get('t')!='e'
   rows[e.get('r')]=sst[int(val)] if e.get('t')=='s' else val
  print('sheet',k,len(rows),'cells',len(root.findall('.//m:f',ns)),'formulas')
  if k==1:
   print('totals',[(r,rows.get(r)) for r in ['H3','I3','H4','I4']])
   for j,v in enumerate(data['items'],8):
    assert rows['A'+str(j)]==v[0]
    for key,idx in [('H',5),('I',6)]:assert abs(float(rows[key+str(j)])-v[4]*v[idx])<.00001
   assert [float(rows[x]) for x in ['H3','I3','H4','I4']]==[202.1,444,155.2,391]
  else:
   assert [rows['E'+str(k)] for k in (8,10,12,14)]==['地址 '+i for i in ('0x6A','0x57','0x48','0x3C')]
folder=Path('手环方案')
for path in folder.glob('*.png'):
 im=Image.open(path)
 print(path.name,im.size)
 im.verify()
output=Path('ESP32-S3智能手环资料包.zip')
with zipfile.ZipFile(output,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for p in [sheet,pdf,*folder.glob('*.png'),folder/'效果图提示词.txt']:z.write(p,arcname=p.name)
with zipfile.ZipFile(output) as z:
 assert z.testzip()==None and len(z.namelist())==9
 print('ZIP',z.namelist())

