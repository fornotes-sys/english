import sys,json,re,pathlib,urllib.request,concurrent.futures,hashlib

from bs4 import BeautifulSoup
P=pathlib.Path(__file__).resolve().parents[1];S=P/'source';A=P/'dist/assets'
# Recover the complete existing placement test, including answer keys.
s=BeautifulSoup((S/'english.html').read_text(),'html.parser');quiz=[]
for q in s.select_one('.t806').select('.t806__question'):
 ans=q.select('.t806__answer');key=q.select_one('.t806__answers')['data-right-answer']
 quiz.append({'q':q.select_one('.t806__quest-text').get_text(' ',strip=True),'options':[a.select_one('.t806__answer-text_wrap').get_text(' ',strip=True) for a in ans],'answer':next(i for i,a in enumerate(ans) if a['data-answer-id']==key),'explanation':next(a.select_one('.t806__details').get_text(' ',strip=True) for a in ans if a['data-answer-id']==key)})
(S/'quiz.json').write_text(json.dumps(quiz,ensure_ascii=False,indent=2))
print('Quiz:',len(quiz))
# Preserve source review screenshots and course media; decorative legacy art is not carried into the redesign.
reviews={};media={};jobs=[]
for slug,recid in [('transcription','rec602720093'),('reading','rec702166005'),('gnome','rec723129314')]:
 s=BeautifulSoup((S/(slug+'.html')).read_text(),'html.parser');rec=s.find(id=recid);urls=list(dict.fromkeys(t['data-original'] for t in rec.select('[data-original]')))
 urls=[u for u in urls if not any(x in u.lower() for x in ['.svg','rawpixel','bg.jpg','.gif'])]
 reviews[slug]=[]
 for i,u in enumerate(urls):
  dest=f'review-{slug}-{i}.webp';reviews[slug].append(dest);jobs.append((u,dest))
def download(job):
 u,dest=job
 try:
  data=urllib.request.urlopen(u,timeout=35).read()
  from PIL import Image
  from io import BytesIO
  im=Image.open(BytesIO(data)); im.thumbnail((1200,2000)); im.convert('RGB').save(A/dest,'WEBP',quality=85)
  return dest
 except Exception as e:print('FAIL',dest,str(e));return None
with concurrent.futures.ThreadPoolExecutor(max_workers=5) as ex:success=set(ex.map(download,jobs))
reviews={k:[v for v in a if v in success] for k,a in reviews.items()}
for f in S.glob('*.html'):
 s=BeautifulSoup(f.read_text(),'html.parser');m=[]
 for el in s.select('[data-content-popup-video-url-vimeo]'):
  vid=el.get('data-content-popup-video-url-vimeo');h=el.get('data-content-popup-video-hash-vimeo');m.append({'type':'video','url':f'https://player.vimeo.com/video/{vid}'+(f'?h={h}' if h else '')})
 for el in s.select('[data-videolazy-type]'):
  if el.get('data-videolazy-type')=='youtube':m.append({'type':'video','url':'https://www.youtube-nocookie.com/embed/'+el['data-videolazy-id']})
 for u in re.findall(r'https?[^\s\'"<>]+\.mp3(?:\?[^\s\'"<>]*)?',f.read_text()):m.append({'type':'audio','url':u})
 media[f.stem]=list({m['url']:m for m in m}.values())
(S/'media.json').write_text(json.dumps(media,ensure_ascii=False,indent=2));(S/'reviews.json').write_text(json.dumps(reviews,ensure_ascii=False,indent=2))
print('Reviews:',sum(map(len,reviews.values())),'Media:',sum(map(len,media.values())))
