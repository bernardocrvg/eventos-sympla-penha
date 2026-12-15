#!/usr/bin/env python3
import os,json,re,html
from datetime import datetime,timezone
import requests
class SymplaProcessor:
 def __init__(self):
  self.key=os.getenv('SYMPLA_API_KEY')
  if not self.key: raise ValueError('SYMPLA_API_KEY nao encontrada')
  self.base='https://api.sympla.com.br/public/v1.5.1';self.headers={'S_TOKEN':self.key,'User-Agent':'Mozilla/5.0'}
 @staticmethod
 def classify(title):
  t=title.casefold()
  if 'curso de noivos' in t or 'curso online de noivos' in t:return 'noivos'
  if not any(x in t for x in ('curso online de pais e padrinhos','curso de pais e padrinhos','pais e padrinhos')):return None
  if 'fora da basílica' in t or 'fora da basilica' in t:return 'outras'
  if 'na basílica' in t or 'na basilica' in t:return 'penha'
  return 'geral'
 @staticmethod
 def date(item,title):
  for key in ('start_date','date','event_date','start_time','begin_date'):
   v=item.get(key)
   if v:
    try:return datetime.fromisoformat(str(v).replace('Z','+00:00'))
    except ValueError:pass
  m=re.search(r'(\d{2})/(\d{2})/(\d{4})',title)
  return datetime.strptime(m.group(0),'%d/%m/%Y') if m else None
 def fetch(self):
  out=[]
  for p in range(1,21):
   r=requests.get(f'{self.base}/events?page={p}&page_size=100&published=true',headers=self.headers,timeout=30);r.raise_for_status();items=r.json().get('data',[])
   if not items:break
   for i in items:
    title=i.get('name') or i.get('title') or '';kind=self.classify(title);dt=self.date(i,title)
    if not kind or not dt or dt.date()<datetime.now().date():continue
    days={'Sun':'Dom','Mon':'Seg','Tue':'Ter','Wed':'Qua','Thu':'Qui','Fri':'Sex','Sat':'Sáb'};day=days[dt.strftime('%a')];eid=i.get('id','');url=i.get('url') or i.get('public_url') or i.get('link') or f'https://www.sympla.com.br/evento/{eid}'
    out.append({'id':eid or f'evento-{dt:%Y%m%d}','title':title,'date':dt.strftime('%d/%m/%Y'),'day_of_week':day,'sympla_url':url,'event_type':kind,'full_date_time':dt.isoformat(),'created_at':datetime.now(timezone.utc).isoformat()})
  return out
 @staticmethod
 def fragment(events):
  if not events:return '<div class="empty-state">Nenhum evento disponivel no momento.</div>'
  months=['','JANEIRO','FEVEREIRO','MARCO','ABRIL','MAIO','JUNHO','JULHO','AGOSTO','SETEMBRO','OUTUBRO','NOVEMBRO','DEZEMBRO'];days={'Dom':'DOMINGO','Seg':'SEGUNDA-FEIRA','Ter':'TERCA-FEIRA','Qua':'QUARTA-FEIRA','Qui':'QUINTA-FEIRA','Sex':'SEXTA-FEIRA','Sáb':'SABADO'};groups={}
  for e in sorted(events,key=lambda x:x['full_date_time']):
   d=datetime.fromisoformat(e['full_date_time']);groups.setdefault((d.year,d.month),[]).append(e)
  out=[]
  for (y,m),items in groups.items():
   out.append(f'<section class="month-section"><h2>{months[m]}/{y}</h2><div class="event-list">')
   for e in items:out.append(f'<a href="{html.escape(e["sympla_url"],quote=True)}" target="_blank" rel="noopener noreferrer" class="event-button">{e["date"]} ({days[e["day_of_week"]]})</a>')
   out.append('</div></section>')
  return ''.join(out)
 def run(self):
  all_events=self.fetch();result={}
  for kind in ('penha','outras','geral','noivos'):
   events=[e for e in all_events if e['event_type']==kind];result[kind+'_events']=events;result[kind+'_events_count']=len(events);result['html_'+kind]=self.fragment(events)
  result['total_events']=len(all_events);result['last_update']=datetime.now(timezone.utc).isoformat();result['generated_at']=datetime.now(timezone.utc).strftime('%d/%m/%Y as %H:%M UTC');return result
if __name__=='__main__':json.dump(SymplaProcessor().run(),open('events-data.json','w',encoding='utf-8'),ensure_ascii=False,indent=2)
