#!/usr/bin/env python3
"""Regenerate Hatırla Ey Denizli full-text browser search from the exact release PDF.
Usage: python -m pip install pymupdf; python tools/build_hatirla_index.py PDF static/kitaplar/hatirla-ey-denizli/ara/index.json 20261227-688 2026-12-27
"""
import argparse, hashlib, json, re, unicodedata
from pathlib import Path
import pymupdf
p=argparse.ArgumentParser();p.add_argument('pdf',type=Path);p.add_argument('out',type=Path);p.add_argument('version');p.add_argument('date');a=p.parse_args()
doc=pymupdf.open(a.pdf); toc=doc.get_toc(); sections=[{'title':'Ön kapak','page':1},{'title':'Yayın künyesi','page':2}]
for level,title,page,*_ in toc:
 if level==1 and page>0: sections.append({'title':title,'page':page})
if not any(s['page']==4 for s in sections) and 'İçindekiler' in doc[3].get_text(): sections.append({'title':'İçindekiler','page':4})
sections.append({'title':'Arka kapak','page':len(doc)}); sections.sort(key=lambda e:e['page'])
for s in sections: s['title']=unicodedata.normalize('NFC',s['title'])
pages=[]
for i,pg in enumerate(doc,1):
 section=max(j for j,s in enumerate(sections) if s['page']<=i)
 raw=unicodedata.normalize('NFC',pg.get_text()).replace('\xa0',' ').replace('\u00ad','')
 lines=raw.splitlines()
 # Remove only the repeated running title and actual page label; retain all body, captions, indexes and back-cover content.
 if lines and lines[0].strip()=='HATIRLA EY DENİZLİ': lines.pop(0)
 if lines and lines[0].strip()==sections[section]['title'] and i!=sections[section]['page']:lines.pop(0)
 if lines and lines[0].strip()==str(i):lines.pop(0)
 if lines and lines[-1].strip()==str(i):lines.pop()
 raw='\n'.join(lines)
 # Join hyphenated line wraps conservatively; preserve other punctuation, including archival reference numbers.
 raw=re.sub(r'(?<=[^\W\d_])-\s*\n\s*(?=[a-zçğıöşü])','',raw,flags=re.UNICODE)
 clean=re.sub(r'\s+',' ',raw).strip()
 display=[]
 for block in pg.get_text("blocks"):
  if len(block)<7 or block[6]!=0: continue
  tx=unicodedata.normalize("NFC",block[4]).replace("\xa0"," ").replace("\u00ad","").strip()
  tx=re.sub(r'(?<=[^\W\d_])-\s*\n\s*(?=[a-zçğıöşü])','',tx,flags=re.UNICODE)
  tx=re.sub(r"\s+"," ",tx).strip()
  if not tx or tx=="HATIRLA EY DENİZLİ" or tx==str(i):continue
  if tx==sections[section]['title'] and i!=sections[section]['page']:continue
  display.append(tx)
 pages.append([i,section,clean,display])
out={'version':a.version,'date':a.date,'pages':len(doc),'pdfSha256':hashlib.sha256(a.pdf.read_bytes()).hexdigest(),'sections':sections,'entries':pages}
a.out.parent.mkdir(parents=True,exist_ok=True); a.out.write_text(json.dumps(out,ensure_ascii=False,separators=(',',':')),encoding='utf-8')
print(json.dumps({'pages':len(doc),'textPages':sum(bool(e[2]) for e in pages),'sections':len(sections),'bytes':a.out.stat().st_size,'sha':out['pdfSha256']},ensure_ascii=False))
