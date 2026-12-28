"""Факты о событии из разметки schema.org и текста страницы. Запуск: python3 page.py <ссылка>...
Время переведено в бангкокское. «Free entry» и цена 0 у bangkok-nights бывают заглушкой: без подтверждения в тексте цену не писать."""
import sys,re,json,datetime as D,concurrent.futures as F
from collect import get,text
def bkk(s):
    if not s or 'T' not in s:return s
    d=D.datetime.fromisoformat(s.replace('Z','+00:00'));return (d.astimezone(D.timezone(D.timedelta(hours=7))) if d.tzinfo else d).strftime('%Y-%m-%d %H:%M')
def evs(q):
    q=[q]
    while q:
        x=q.pop()
        if isinstance(x,list):q+=x
        elif isinstance(x,dict):
            if x.get('startDate'):yield x
            else:q+=x.values()
def one(u):
    t=get(u);o=['##### '+u]
    for b in re.findall(r'(?s)<script[^>]*ld\+json[^>]*>(.*?)</script>',t):
        try:j=json.loads(b)
        except ValueError:continue
        for x in list(evs(j))[:4]:
            l=x.get('location') or {};l=l if isinstance(l,dict) else {};a=l.get('address');g=l.get('geo') or {}
            f=x.get('offers') or [];f=f if isinstance(f,list) else [f]
            o.append(' | '.join(str(y) for y in (x.get('name'),bkk(x.get('startDate')),'до',bkk(x.get('endDate')),l.get('name'),a.get('streetAddress') if isinstance(a,dict) else a,g.get('latitude'),g.get('longitude'),'цены:',[(y.get('name'),y.get('price') or y.get('lowPrice'),y.get('description')) for y in f if isinstance(y,dict)][:4],'теги:',x.get('keywords'),x.get('eventStatus'))));o.append('  '+re.sub(r'\s+',' ',str(x.get('description')))[:700])
    L=[x for x in text(t) if not x.startswith('[')];T=' / '.join(L)
    o+=['  цена в тексте: '+T[max(0,m.start()-70):m.end()+50] for m in list(re.finditer(r'(?i)\d[\d,]* ?(?:THB|baht|฿)|(?:THB|฿) ?\d|free (?:entry|admission)|\+\+',T))[:5]]
    i=next((i for i,x in enumerate(L) if re.match(r'(?i)(about|description|details|what to expect)',x)),None)
    if i is not None:o.append('  текст: '+' / '.join(L[i:i+16])[:700])
    return '\n'.join(o)
if __name__=='__main__':
    with F.ThreadPoolExecutor(4) as p:print('\n'.join(p.map(one,sys.argv[1:])))
