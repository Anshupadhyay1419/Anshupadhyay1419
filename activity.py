import json, subprocess, calendar, datetime as dt
from pathlib import Path
from collections import Counter
from html import escape
def load():
 def gh(*args):return json.loads(subprocess.check_output(['gh','api',*args]))
 u='Anshupadhyay1419'
 today=dt.datetime.now(dt.timezone.utc).date()
 start=today.replace(month=1,day=1)
 q='''query($from:DateTime!){user(login:"Anshupadhyay1419"){ contributionsCollection(from:$from){contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'''
 weeks=gh('graphql','-f','query='+q,'-f','from='+str(start)+'T00:00:00Z')['data']['user']['contributionsCollection']['contributionCalendar']['weeks']
 days={d['date']:d['contributionCount'] for w in weeks for d in w['contributionDays'] if str(start)<=d['date']<=str(today) and d['contributionCount']}
 def pages(url):return sum(gh('--paginate','--slurp',url),[])
 repos=pages('users/'+u+'/repos?type=owner&per_page=100')
 own=[r for r in repos if not r['fork'] and not r['private']]
 releases=sum(bool(r['published_at']) and not r['draft'] for repo in own for r in pages('repos/'+repo['full_name']+'/releases?per_page=100'))
 def count(f):
  result=gh('search/issues?q=author:'+u+'+is:public+is:pr+'+f)
  assert not result['incomplete_results']
  return result['total_count']
 return str(today),days,[count(x) for x in ['is:open','is:merged','is:closed+is:unmerged']],len(repos),len(own),releases,Counter(r['language'] or 'Other' for r in own)
def render(end,days,prs,total,own,releases,langs):
 date=dt.date.fromisoformat(end)
 ink,red,muted='#eef4fb','#ff8095','#afc4da'
 out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 645" width="900" role="img" aria-label="GitHub activity"><rect width="900" height="645" fill="#101b29"/>']
 def t(x,y,v,size=19,c=muted,a='start',weight=400):
  out.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{c}">{escape(str(v))}</text>')
 def rect(x,y,w,h,c):
  out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}"/>')
 m=[sum(v for k,v in days.items() if int(k[5:7])==i) for i in range(1,date.month+1)]
 t(32,46,f'{sum(m)} contributions',28,ink,weight=600)
 t(868,45,f'{len(days)} active days   /   Jan 1 – '+date.strftime('%b %d, %Y'),20,muted,'end')
 for i,n in enumerate(m):
  x=65+70*i
  h=106*n/max(1,max(m))
  c=red if n==max(m) and n else '#80a9d4'
  rect(x-20,206-h,40,h,c)
  t(x,195-h,n,19,c,'middle',600)
  t(x,235,calendar.month_abbr[i+1],18,muted,'middle')
 rect(32,206,836,1,'#35475b')
 rect(32,260,836,1,'#35475b')
 t(32,300,f'{sum(prs)} public pull requests',23,ink,weight=600)
 t(868,299,'Authored  /  All time',18,muted,'end')
 x=32
 for i,(n,c,label) in enumerate(zip(prs,[red,'#83cdbb','#8393a8'],['Open','Merged','Closed without merge'])):
  w=836*n/max(1,sum(prs))
  if n:rect(x,322,max(1,w-3),15,c)
  x+=w
  xx=[32,275,530][i]
  rect(xx,369,13,13,c)
  t(xx+24,383,f'{label}   {n}',20,ink)
 rect(32,411,836,1,'#35475b')
 t(32,451,'Daily contributions',23,ink,weight=600)
 t(868,450,'Year to date',18,muted,'end')
 first=date.replace(month=1,day=1)
 for offset in range((date-first).days+1):
  day=first+dt.timedelta(days=offset)
  col,row=divmod(first.weekday()+offset,7)
  value=days.get(day.isoformat(),0)
  shade=['#22364c','#45658b','#80a9d4','#83cdbb','#ff8095'][sum(value>=v for v in (1,3,6,12))]
  rect(83+col*14.7,478+row*15,12,12,shade)
 for i,label in [(0,'Mon'),(2,'Wed'),(4,'Fri'),(6,'Sun')]:t(30,489+i*15,label,15)
 for i,(label,shade) in enumerate(zip(['0','1–2','3–5','6–11','12+'],['#22364c','#45658b','#80a9d4','#83cdbb','#ff8095'])):
  rect(435+89*i,605,13,13,shade)
  t(455+89*i,618,label,16)
 t(32,618,'Contributions per day',17,muted)
 out.append('</svg>')
 return ''.join(out)
def summary(total,own,releases,langs):
 return f'**{total} public repositories** · {own} original · {total-own} forks · {releases} published releases in original repositories\n\nPrimary languages across original repositories, by project count\n\n'+' · '.join(f'{escape(k)} ({v})' for k,v in Counter(langs).most_common())
if __name__=='__main__':
 data=load()
 path=Path('README.md')
 md=path.read_text(encoding='utf8')
 start,stop='<!-- stats -->','<!-- end stats -->'
 assert md.count(start)==md.count(stop)==1
 path.write_text(md.split(start)[0]+start+'\n\n'+summary(*data[3:])+'\n\n'+stop+md.split(stop)[1],encoding='utf8')
 Path('assets/activity.svg').write_text(render(*data),encoding='utf8')
