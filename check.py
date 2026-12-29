"""Проверяет events.json по правилам приложения. Код 0: можно выкладывать. Запуск: python3 check.py [ГГГГ-ММ-ДД]"""
import sys,re,json,os,datetime as D
sys.stdout.reconfigure(encoding='utf-8');H=os.path.dirname(os.path.abspath(__file__))
T=sys.argv[1] if len(sys.argv)>1 else str((D.datetime.now(D.timezone.utc)+D.timedelta(hours=7)).date())
E=[];b=lambda *a:E.append(' '.join(map(str,a)));dt=lambda s:isinstance(s,str) and re.fullmatch(r'\d{4}-\d\d-\d\d',s) and D.date.fromisoformat(s)
raw=open(H+'/events.json',encoding='utf-8').read();x=json.loads(raw);K=json.load(open(H+'/known.json',encoding='utf-8'))
if set(x)!={'at','rows','off'}:b('лишние или пропавшие поля',set(x))
if x['at']!=T:b('at должно быть',T,'а стоит',x['at'])
if len(x['rows'])>200:b('больше 200 событий')
if len(raw)>300000:b('файл больше 300 КБ')
seen=set();DG={};G=('girls','gogo','techno','club','fest','live','show','fight','talk','drag','gay')
for r in x['rows']:
    n=r[3] if isinstance(r,list) and len(r)>3 else r
    if not isinstance(r,list) or len(r) not in(11,12):b(n,'полей не 11 и не 12');continue
    if not(dt(r[0]) and dt(r[1]) and r[0]<=r[1]):b(n,'даты');continue
    if r[1]<T:b(n,'уже прошло')
    if r[0]>'2027-01-10':b(n,'позже 10 января')
    if r[2] and not re.fullmatch(r'([01]\d|2[0-3]):[0-5]\d',r[2]):b(n,'время',r[2])
    for i,m in ((3,90),(4,90),(5,80),(7,400)):
        if not isinstance(r[i],str) or len(r[i])>m:b(n,'поле',i,'длиннее',m)
    if not r[3] or not r[4]:b(n,'нет названия или площадки')
    if '|' in r[3]:b(n,'знак | в названии ломает ключ')
    if not re.fullmatch(r'[mxzsfkrn]{1,3}',r[6]):b(n,'категории',r[6])
    if not re.match(r'https://[\w.-]+/',r[7]):b(n,'ссылка',r[7])
    if r[8] not in('S','A','B'):b(n,'класс',r[8])
    if not(isinstance(r[9],list) and len(r[9])==4 and all(isinstance(y,str) and 0<len(y)<=260 for y in r[9])):b(n,'четыре текста до 260 знаков')
    c=r[10]
    if c is not None and not(isinstance(c,list) and len(c)==2 and 13.4<c[0]<14.2 and 100.2<c[1]<101):b(n,'точка вне Бангкока',c)
    if re.search(r'[<>—]|(?<!\d)–|–(?!\d)',r[3]+''.join(r[9]) if isinstance(r[9],list) else ''):b(n,'длинное тире или <> в тексте')
    if len(r)==12 and r[11] not in G:b(n,'жанр',r[11])
    if len(r)==12 and r[11] in('drag','gay'):DG[r[0]]=DG.get(r[0],0)+(r[0]==r[1])
    k=(r[0],r[3])
    if k in seen:b(n,'повтор')
    seen.add(k)
for d,c in DG.items():
    if c>1:b(d,'дрэг и гей-вечеринок больше одной:',c)
ks={'★'+k[0]+'|'+k[3] for k in K}
for o in x['off']:
    if o not in ks:b('off: такого события в приложении нет:',o)
print(f"событий {len(x['rows'])}, отменено {len(x['off'])}, ошибок {len(E)}");[print('  ',e) for e in E];sys.exit(bool(E))
