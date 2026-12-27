#!/usr/bin/env python3
"""Refresh search after publishing a new, authorised PDF version. Requires pymupdf and authorised gh CLI.
Usage: python tools/publish_hatirla_index.py /path/to/exact-web.pdf 20261228-700 2026-12-28
For atomic PDF+index changes use build_hatirla_index.py and include generated index.json in the same commit as the PDF endpoint.
"""
import argparse,os,sys,subprocess,json,base64,re,tempfile
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('pdf',type=Path);p.add_argument('version');p.add_argument('date');a=p.parse_args()
if not re.fullmatch(r'[0-9]{8}-[0-9]+',a.version):p.error('version format: YYYYMMDD-PAGES')
if a.date.replace('-','')!=a.version[:8]:p.error('date must match version')
repo='MustafaUnalUs/mustafaunal';gh=os.environ.get('GH','gh')
def api(path,data=None,method=None,raw=False):
 args=[gh,'api',f'repos/{repo}/{path}']
 if raw:args+=['-H','Accept: application/vnd.github.raw+json']
 if data is not None:args+=['--method',method or 'POST','--input','-']
 r=subprocess.run(args,input=json.dumps(data) if data is not None else None,text=True,capture_output=True,check=True)
 return r.stdout if raw else json.loads(r.stdout)
with tempfile.TemporaryDirectory() as d:
 out=Path(d)/'index.json'
 sibling=Path(__file__).with_name('build_hatirla_index.py')
 subprocess.run([sys.executable,str(sibling),str(a.pdf),str(out),a.version,a.date],check=True)
 idx=json.loads(out.read_text());assert idx['pages']==int(a.version.split('-')[1])
 head=api('git/ref/heads/main')['object']['sha']
 endpoint=api('contents/functions/api/kitap-hatirla.js?ref='+head,raw=True)
 tag=a.date+'-'+a.version.split('-')[1]
 assert 'hatirla-ey-denizli-'+tag+'/' in endpoint,'PDF endpoint is not this published version; stop to avoid stale page mapping.'
 sha=api('git/blobs',{'content':base64.b64encode(out.read_bytes()).decode(),'encoding':'base64'})['sha']
 tree=api('git/commits/'+head)['tree']['sha']
 nt=api('git/trees',{'base_tree':tree,'tree':[{'path':'static/kitaplar/hatirla-ey-denizli/ara/index.json','mode':'100644','type':'blob','sha':sha}]})['sha']
 c=api('git/commits',{'message':'Refresh full-text index for Hatırla Ey Denizli '+a.version,'tree':nt,'parents':[head]})['sha']
 api('git/refs/heads/main',{'sha':c,'force':False},'PATCH')
 print('Search index refreshed:',c,idx['pages'],'pages')
