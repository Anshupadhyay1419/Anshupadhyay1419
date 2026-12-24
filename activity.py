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
 out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 790" width="900" role="img" aria-label="GitHub activity"><rect width="900" height="790" fill="#101b29"/>']
 def t(x,y,v,size=19,c=muted,a='start',weight=400):
  out.append(f'<text x="{x}" y="{y}" text-anchor="{a}" font-family="Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{c}">{escape(str(v))}</text>')
 def rect(x,y,w,h,c):
  out.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="2" fill="{c}"/>')
 m=[sum(v for k,v in days.items() if int(k[5:7])==i) for i in range(1,date.month+1)]
 first=date.replace(month=1,day=1)
 rows=[]
 streak=best=0
 for offset in range((date-first).days+1):
  day=first+dt.timedelta(days=offset)
  col,row=divmod(first.weekday()+offset,7)
  v=days.get(day.isoformat(),0)
  streak=streak+1 if v else 0
  best=max(streak,best)
  rows.append((row,col,day,v))
 out.append('''<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="#15283f"/><stop offset="1" stop-color="#0c1625"/></linearGradient><linearGradient id="beam"><stop stop-color="#87dbff" stop-opacity="0"/><stop offset="1" stop-color="#87dbff" stop-opacity=".14"/></linearGradient><clipPath id="field"><rect x="47" y="141" width="830" height="185"/></clipPath></defs><style>@media(prefers-reduced-motion:no-preference){.tower{transform-box:fill-box;transform-origin:50% 100%;animation:rise 6s ease-in-out infinite}.scan{animation:scan 12s linear infinite}.peak{animation:pulse 3s ease-in-out infinite}}@keyframes rise{0%,32%,100%{transform:scaleY(1)}12%{transform:scaleY(.34)}23%{transform:scaleY(1.07)}}@keyframes scan{0%{transform:translateX(0)}80%,100%{transform:translateX(956px)}}@keyframes pulse{50%{opacity:.28}}</style><rect width="900" height="395" fill="url(#sky)"/>''')
 t(32,39,'Contribution skyline',24,ink,weight=600)
 t(866,38,date.strftime('Jan 1 – %b %d, %Y')+'   /   UTC',17,muted,'end')
 peak=max(rows,key=lambda r:r[3])
 for i,(label,value,color) in enumerate([('Contributions',sum(m),ink),('Active days',len(days),'#8bc6ff'),('Best streak',str(best)+' days','#73e5cd'),('Peak day'+(' · '+peak[2].strftime('%b %d') if peak[3] else ''),peak[3],red)]):
  x=32+i*216
  if i:rect(x-21,65,1,60,'#35475b')
  t(x,94,value,32,color,weight=700)
  t(x,122,label,17,muted)
 colors=['#263d57','#457fc0','#71bcff','#60dccc','#ff7893']
 def tile(points,c,alpha=1):
  out.append('<polygon points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in points)+f'" fill="{c}" opacity="{alpha}"/>')
 for row,col,day,v in sorted(rows):
  x=53+col*14.45+row*7.5
  y=214+row*15
  h=3 if not v else 6+min(45,8*v**.5)
  color=colors[sum(v>=limit for limit in (1,3,6,12))]
  if v:out.append(f'<g class="tower" style="animation-delay:{-6+col*.075+row*.075:.3f}s">')
  tile([(x,y-h),(x+12,y-h),(x+18,y-h+11),(x+18,y+11),(x+6,y+11),(x,y)],color)
  tile([(x+6,y-h+11),(x+18,y-h+11),(x+18,y+11),(x+6,y+11)],'#070e21',.44)
  tile([(x,y-h),(x+6,y-h+11),(x+6,y+11),(x,y)],'#070e21',.66)
  if v and v==peak[3]:out.append(f'<circle class="peak" cx="{x+9}" cy="{y-h+5}" r="3.4" fill="white"/>')
  if v:out.append('</g>')
 out.append('<g clip-path="url(#field)"><g class="scan"><path d="M-81 151H0L81 327H0Z" fill="url(#beam)"/><path d="M0 151L81 327" stroke="#aae5ff" stroke-opacity=".34"/></g></g>')
 for month in range(1,date.month+1):
  col=(first.weekday()+(date.replace(month=month,day=1)-first).days)//7
  t(57+14.45*col,157,calendar.month_abbr[month],15)
 for i,label in [(0,'Mon'),(2,'Wed'),(4,'Fri'),(6,'Sun')]:t(44+i*7.5,222+i*15,label,14,muted,'end')
 t(32,366,'Contributions per day',17,muted)
 for i,label in enumerate(['0','1–2','3–5','6–11','12+']):
  rect(427+90*i,353,13,13,colors[i])
  t(448+90*i,366,label,16)
 out.append('<g transform="translate(0 376)">')
 t(32,58,'Monthly totals',22,ink,weight=600)
 for i,n in enumerate(m):
  x=65+70*i
  h=88*n/max(1,max(m))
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
 out.append('</g>')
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
 md=md.replace('assets/activity.svg?v=2','assets/contribution-skyline.svg').replace('Monthly contributions, public pull requests and daily activity','Animated 3D contribution skyline, monthly totals and public pull requests')
 assert 'assets/contribution-skyline.svg' in md
 path.write_text(md.split(start)[0]+start+'\n\n'+summary(*data[3:])+'\n\n'+stop+md.split(stop)[1],encoding='utf8')
 Path('assets/contribution-skyline.svg').write_text(render(*data),encoding='utf8')
