import sys

from bs4 import BeautifulSoup
import urllib.request,urllib.parse,json,concurrent.futures,pathlib,re
ROOT=pathlib.Path(__file__).resolve().parents[1]/'source';ROOT.mkdir(exist_ok=True)
base='https://lenakitova.com/'
def get(url):
 try:
  raw=urllib.request.urlopen(url,timeout=35).read().decode('utf-8'); s=BeautifulSoup(raw,'html.parser')
  slug=urllib.parse.urlsplit(url).path.strip('/') or 'home'
  if 'tilda.ws' in url:slug='legal-'+slug
  (ROOT/(slug+'.html')).write_text(raw)
  for e in s(['script','style','noscript']):e.decompose()
  texts=[]
  for e in s.select('.tn-atom,.t-title,.t-descr,.t-text,.t-heading,.t-name,.t-btn, h1,h2,h3'):
   if e.find_parent(class_=lambda x:x and any(c in x.split() for c in ['tn-atom','t-text','t-descr'])):continue
   txt=e.get_text(' ',strip=True)
   if txt and txt not in texts:texts.append(txt)
  links=[{'text':a.get_text(' ',strip=True),'href':urllib.parse.urljoin(url,a['href'])} for a in s.select('a[href]')]
  images=list(dict.fromkeys([e.get('data-original') or e.get('src') for e in s.select('img') if e.get('data-original') or e.get('src')]))
  data={'url':url,'title':s.title.get_text() if s.title else slug,'text':texts,'links':links,'images':images}
  (ROOT/(slug+'.json')).write_text(json.dumps(data,ensure_ascii=False,indent=2))
  print(slug,len(texts),'blocks',len(links),'links',flush=True)
  return data
 except Exception as e:print(url,type(e).__name__,str(e),flush=True);return {}
urls=[base]+[base+x for x in ['transcription','english','gnome','englishclub','friday24','audioclub','challenge','movieclub','reading','tenses','travel','privacy','offer','payment']]+['https://lovemyenglish.tilda.ws/offer','https://lovemyenglish.tilda.ws/privacy']
with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:pages=list(pool.map(get,urls))
known=set(urls)
internal=sorted(set(a['href'].split('#')[0] for p in pages for a in p.get('links',[]) if urllib.parse.urlsplit(a['href']).hostname in ['lenakitova.com','www.lenakitova.com'] and a['href'].split('#')[0] not in known))
print('ADDITIONAL',json.dumps(internal,ensure_ascii=False))
(ROOT/'pages.json').write_text(json.dumps(pages,ensure_ascii=False,indent=2))
