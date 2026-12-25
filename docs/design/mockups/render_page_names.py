import json,re
o=json.load(open('/tmp/w/ex.json'))
G=["Senses","Tokens and links","Asking and searching","The map","Supposing and doubt","Needs","Acting"]
N={0:"inputs and clock",1:"tokens ×10",2:"links",3:"current token, answer",4:"step along a link",5:"coming back",6:"links back",7:"the question",8:"state detectors",9:"walk latches",10:"moves asked in turn",11:"candidates",12:"selection",13:"commands",14:"command done",15:"place seen again",16:"surveying",17:"the wave",18:"wave read-out",19:"guided walk",20:"where the agent is",21:"move taken",22:"world seen",23:"shared binding",24:"survey pointer",25:"two link stores",26:"question held",27:"slots ×3",28:"relations to ask",29:"conclusion stored",30:"rule kept",31:"links in synapses",32:"how two things stand",33:"ways ×4",34:"new way recruited",35:"way as relation",36:"supposed, kept apart",37:"question kept",38:"chain of relations",39:"need levels",40:"need asks",41:"things of a kind",42:"world's answer",43:"refuted",44:"next supposition",45:"doubt per thing",46:"supposed link written",47:"asked again",48:"kept as belief",49:"curiosity",50:"need held off",51:"look where it stopped",52:"look is over",53:"the eye",54:"trait in view",55:"kind seen",56:"unknown: look twice",57:"belief fails",58:"believer lets go",59:"no conclusion named",60:"held off, asks again",61:"something to do",62:"what is wanted next",63:"an act",64:"effectors ×4",65:"which effector",66:"nothing can be done"}
gr={0:[0,53,54,55,56,52,32,22,41],1:[1,2,6,31,25,23,33,34,35,29,59],2:[7,37,26,27,28,38,30,47,10,11,12,13,14,4,3,5,8,9,15],3:[17,18,19,20,21,16,24],4:[44,36,46,45,42,43,48,57,58],5:[39,40,49,51,50,60,66],6:[61,62,63,65,64]}
g={i:k for k,v in gr.items() for i in v}; assert sorted(g)==list(range(67))
C=[];P=[]
for j,c in enumerate(o['cards']):
  x,y=map(float,re.findall(r'[\d.]+',c['tr'])); P.append((x,y+c['h']/2))
  a=''.join(str(min(9,round((o['acts'][str(i)][j]-.1)/.7*9))) for i in range(118))
  C.append(dict(n=N[j],f=re.sub(r'^P:(in )?','',c['id']),g=g[j],s=c['stats'],x=round(x/5490*1000),y=round((y-61)/5790*1000),a=a))
L={}
for l in o['links']:
  if not l.get('m'): continue
  q=list(map(float,re.findall(r'-?[\d.]+',l['d']))); 
  near=lambda x,y,dx:min(range(67),key=lambda i:abs(P[i][0]+dx-x)*3+abs(P[i][1]-y))
  a,b=near(q[0],q[1],250),near(q[-2],q[-1],0)
  if a!=b: L[(a,b)]=({'+':0,'-':1,'learned':2,'mixed':3}[l['m']],round(float(l['w'])))
s=open('/tmp/w/replay.html').read(); i=s.index('const DATA = ')+13; D=json.JSONDecoder().raw_decode(s[i:])[0]
ev=[[w['t'],w['id']] for w in D['world'] if w['kind']=='note']
ag=[[w['t'],w['fields']['at']] for w in D['world'] if w['kind']=='agent']
hd=[[w['t'],w['id'] if w['fields']['held'] else ''] for w in D['world'] if w['kind']=='thing']
ed=[[w['t'],*w['id']] for w in D['world'] if w['kind']=='edge']
ds={d['stem']:d['changes'] for d in D['displays'] if d['stem'] in('urge','supposing','fired','wished')}
short={'effector 0':0,'effector 1':1,'effector 2':2,'effector 3':3}
ds['fired']=[[t,[int(x[9]) for x in v]] for t,v in ds['fired']]
data=json.dumps(dict(C=C,L=[[a,b,k,w] for (a,b),(k,w) in L.items()],G=G,gr=[gr[k] for k in range(7)],ev=ev,ag=ag,hd=hd,ed=ed,ds=ds),separators=(',',':'),ensure_ascii=False).replace('<','\\u003c')
print(len(L),len(data))
common='const D='+data+''';
const END=176950,EP=[[1,15300,95950,2],[2,106050,116050,1],[3,117350,151600,3],[4,152900,159750,1],[5,161050,167750,1],[6,169050,175650,1]];
const PL=[[0,'thing 0',0,0],[6,'store 0',0,1],[1,'thing 1',1,0],[10,'store 1',1,1],[2,'thing 2',2,0],[3,'store 2',2,1],[8,'key a',0,2],[4,'key b',1,2],[5,'kind store',3,1],[7,'kind key',3,2]];
const last=(xs,t)=>{let r=null;for(const x of xs){if(x[0]>t)break;r=x}return r};
const EF=['goes where it points','takes what is here','does nothing','uses what it holds'];
const now=t=>{const u=last(D.ds.urge,t)[1],w=last(D.ds.wished,t)[1],f=last(D.ds.fired,t)[1],h=last(D.hd,t),a=last(D.ag,t);
 return {need:u===null?'none':u==='3'?'curiosity':'thing '+u,sup:last(D.ds.supposing,t)[1]?'yes':'no',want:w.length?w.join(', '):'nothing',eff:f.length?EF[f[0]]:'none',held:h?h[1]:'',at:a?a[1]:-1}};
const segs=(k,on)=>{const c=D.ds[k],r=[];c.forEach((x,i)=>{if(on(x[1])){const e=i+1<c.length?c[i+1][0]:END;r.push({l:(x[0]/END*100).toFixed(2)+'%',w:Math.max(.25,(e-x[0])/END*100).toFixed(2)+'%'})}});return r};
const TR=[{n:'need in control',s:segs('urge',v=>v!==null)},{n:'supposing',s:segs('supposing',v=>v)},{n:'effect wanted',s:segs('wished',v=>v.length)},{n:'effector fired',s:segs('fired',v=>v.length)}];
const near=(i)=>{const a=new Set(),b=new Set();for(const l of D.L){if(l[1]===i)a.add(l[0]);if(l[0]===i)b.add(l[1])}return[a,b]};
const secs=t=>(t/1000).toFixed(1)+' s';
class Base extends DCLogic{
 state={i:62,sel:46,play:false};
 componentWillUnmount(){clearInterval(this.tm)}
 base(){const s=this.state,i=s.i,t=i*1500,n=now(t);
  const toggle=()=>{clearInterval(this.tm);if(!s.play)this.tm=setInterval(()=>this.setState(q=>({i:(q.i+1)%118})),250);this.setState({play:!s.play})};
  const W=[['Need in control',n.need],['Supposing',n.sup],['Effect wanted',n.want],['Effector fired',n.eff],['In hand',n.held||'nothing']].map(x=>({k:x[0],v:x[1]}));
  const places=PL.map(p=>({n:p[1],x:12+p[2]*24.5+'%',y:16+p[3]*32+'%',me:p[0]===n.at,held:n.held===p[1]}));
  const xy=id=>{const p=PL.find(q=>q[0]===id);return[12+p[2]*24.5,16+p[3]*32]};
  const edges=D.ed.filter(e=>e[0]<=t).map(e=>{const a=xy(e[1]),b=xy(e[2]);return`M${a} L${b}`}).join('');
  const past=D.ev.filter(e=>e[0]<=t).slice(-6).reverse().map(e=>({t:secs(e[0]),x:e[1]}));
  const c=D.C[s.sel],[inn,out]=near(s.sel);
  return{i,t,time:secs(t),cur:(t/END*100).toFixed(2)+'%',playL:s.play?'Pause':'Play',toggle,seek:e=>this.setState({i:+e.target.value}),W,places,edges,past,tracks:TR,inn,out,
   sel:{n:c.n,f:c.f,s:c.s,g:D.G[c.g],nin:inn.size,nout:out.size,a:c.a[i]*11+'%',line:'M0 40 '+[...c.a].map((v,k)=>`L${k} ${40-v*4}`).join(' ')+' L117 40Z'},
   pick:k=>()=>this.setState({sel:k})}}
}
'''
for f in('Main','Console','Partition','Retenue'):
  h=open(f'/tmp/w/{f}.tpl').read().replace('/*LEAKS*/',json.dumps([dict(n='match_k_w',c='34 gates',w='100%',r='up to 69 Hz'),dict(n='taken_k_w0',c='10 gates',w='36%',r='up to 25 Hz'),dict(n='want_*',c='3 gates',w='25%',r='up to 17 Hz'),dict(n='step_k_w0',c='2 gates',w='9%',r='up to 6 Hz')])).replace('/*COMMON*/',common); open(f'/home/user/m/project/{f}.dc.html','w').write(h); print(f,len(h))
