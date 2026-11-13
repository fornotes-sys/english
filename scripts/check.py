from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit,unquote
import json,re
P=Path(__file__).resolve().parents[1];D=P/'dist';errors=[];count=0
class Parser(HTMLParser):
 def __init__(self):super().__init__();self.ids=set();self.refs=[];self.h1=0;self.links=[]
 def handle_starttag(self,t,attrs):
  d=dict(attrs)
  if t=='h1':self.h1+=1
  if 'id' in d:
   if d['id'] in self.ids:errors.append('Duplicate ID: '+d['id'])
   self.ids.add(d['id'])
  for attr in ['href','src']:
   if attr in d:self.refs.append(d[attr])
  if t=='img' and 'alt' not in d:errors.append('Image missing alt')
pages={}
for f in D.glob('*.html'):
 p=Parser();p.feed(f.read_text());pages[f.name]=p
 if p.h1!=1:errors.append(f'{f.name}: expected 1 h1, found {p.h1}')
for name,p in pages.items():
 for ref in p.refs:
  u=urlsplit(ref)
  if u.scheme or u.netloc:continue
  count+=1;dest=unquote(u.path) or name
  if not (D/dest).exists():errors.append(f'{name}: missing {ref}')
  if u.fragment and dest in pages and u.fragment not in pages[dest].ids:errors.append(f'{name}: missing fragment {ref}')
quiz=json.loads((P/'source/quiz.json').read_text())
assert len(quiz)==50
for q in quiz:
 assert q['q'] and len(q['options'])==3 and 0<=q['answer']<3
cats=json.loads((P/'source/catalog.json').read_text());assert len(cats)==14
for c in cats:assert (D/(c['slug']+'.html')).exists()
for f in D.glob('*.html'):
 s=f.read_text()
 for token in ['Content Oriented Web','Здесь твой какой-то текст','tel:+7123456789','lenakitova.com/https:']:
  if token in s:errors.append(f'{f.name}: stale content {token}')
print(f'Checked {len(pages)} pages, {count} local links/assets, 14 catalog entries, 50 quiz questions.')
if errors: print('\n'.join(errors));raise SystemExit(1)
print('All checks passed.')
