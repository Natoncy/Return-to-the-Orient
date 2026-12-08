// orient_cargo_ship.cfg/.ifo (Dhow) -> orient_baghlah.cfg/.ifo
const fs=require('fs'),path=require('path');
const MOD=require('path').resolve(__dirname,'../../..').split(require('path').sep).join('/')+'/';
const SRC=MOD+'data/graphics/vehicle/orient/orient_cargo_ship/orient_cargo_ship';
const DIR='data/graphics/vehicle/orient/orient_baghlah/';
const OUT=process.argv[2]||'stage/';
const sails=JSON.parse(fs.readFileSync('out/sails.json','utf8')),hull=JSON.parse(fs.readFileSync('hull_tris.json','utf8'));
let t=fs.readFileSync(SRC+'.cfg','utf8');const NL=t.includes('\r\n')?'\r\n':'\n';
const f6=x=>x.toFixed(6);
const section=(tag)=>{const a=t.indexOf('<'+tag+'>'),z=t.indexOf('</'+tag+'>',a)+tag.length+3;return [a,z];};
// direct child <Config> blocks of a section
function blocks(txt){const re=/<Config>|<\/Config>/g;let m,d=0,s=-1;const out=[];while((m=re.exec(txt))){if(m[0]==='<Config>'){if(d===0)s=m.index;d++;}else{d--;if(d===0)out.push([s,m.index+9]);}}return out;}
function editSection(tag,fn){const [a,z]=section(tag);const sec=t.slice(a,z);const bl=blocks(sec.slice(tag.length+2));const off=tag.length+2;const parts=bl.map(([s,e])=>sec.slice(off+s,off+e));
  const res=fn(parts);const ind=sec.slice(off,off+bl[0][0]);const tail=sec.slice(off+bl[bl.length-1][1]);t=t.slice(0,a)+'<'+tag+'>'+res.map(p=>ind+p).join('')+tail+t.slice(z);}
const setXf=(b,p,q,s)=>{const i=b.indexOf('ORIENTATION_TRANSFORM');let h=b.slice(0,i),r=b.slice(i);const rep=(k,v)=>{r=r.replace(new RegExp('<'+k.replace('.','\\.')+'>[^<]*<'),'<'+k+'>'+v+'<');};
  ['x','y','z'].forEach((a,k)=>rep('Position.'+a,f6(p[k])));if(q)['x','y','z','w'].forEach((a,k)=>rep('Rotation.'+a,f6(q[k])));if(s!==undefined)rep('Scale',f6(s));return h+r;};
const setTag=(b,k,v,nth=0)=>{let n=0;return b.replace(new RegExp('<'+k+'>[^<]*</'+k+'>','g'),m=>n++===nth?'<'+k+'>'+v+'</'+k+'>':m);};
const lastName=(b,v)=>{const i=b.lastIndexOf('<Name>',b.indexOf('<Materials>')>=0?b.indexOf('<Materials>'):b.length);return b.slice(0,i)+b.slice(i).replace(/<Name>[^<]*<\/Name>/,'<Name>'+v+'</Name>');};
// ---- bounds
const P=hull.tris.flatMap(x=>x.v);for(const s of Object.values(sails))P.push(...Object.values(s.corners));
const mn=[0,1,2].map(i=>Math.min(...P.map(p=>p[i]))),mx=[0,1,2].map(i=>Math.max(...P.map(p=>p[i])));const mc=mn.map((x,i)=>(x+mx[i])/2),me=mn.map((x,i)=>(mx[i]-x)/2);
[['MeshCenter.x',mc[0]],['MeshCenter.y',mc[1]],['MeshCenter.z',mc[2]],['MeshExtent.x',me[0]],['MeshExtent.y',me[1]],['MeshExtent.z',me[2]],['MeshRadius',Math.hypot(...me)]].forEach(([k,v])=>{t=setTag(t,k,f6(v));});
// ---- collisions: mizzen mast, main mast (cylinder along local y, Length = full length)
editSection('Collisions',p=>{const mk=(b,name,c,len,r)=>{b=setTag(b,'Name',name);b=setTag(b,'Length',f6(len));b=setTag(b,'Radius',f6(r));return setXf(b,c,[0,0,0,1]);};
  return [mk(p[0],'m01',[-1.99,3.15,0.03],3.77,0.08),mk(p[1],'m02',[-0.185,3.02,0.025],4.67,0.09)];});
// ---- clothes: Dhow order back, front, middle(player_logo)
editSection('Clothes',p=>{const mk=(b,key,name)=>{const s=sails[key];b=setTag(b,'FileName',DIR+'rdm/baghlah_sail_'+key+'.rdm');b=setTag(b,'CollisionIndex',String(s.ci===2?1:s.ci));b=setXf(b,s.pos,s.q);return name?lastName(b,name):b;};
  return [mk(p[0],'back','orient_baghlah_sail_back'),mk(p[1],'front','orient_baghlah_sail_front'),mk(p[2],'main',null)];});
const topY=(x,z,below=99)=>{let b=null;for(const tr of hull.tris){if(tr.m===2)continue;const [a,c,d]=tr.v;const den=(c[2]-d[2])*(a[0]-d[0])+(d[0]-c[0])*(a[2]-d[2]);if(Math.abs(den)<1e-12)continue;const w0=((c[2]-d[2])*(x-d[0])+(d[0]-c[0])*(z-d[2]))/den,w1=((d[2]-a[2])*(x-d[0])+(a[0]-d[0])*(z-d[2]))/den,w2=1-w0-w1;if(w0<0||w1<0||w2<0)continue;const y=w0*a[1]+w1*c[1]+w2*d[1];if(y<below&&(b===null||y>b))b=y;}return b;};
const LA=[0.10,topY(0.10,0.28,1.2),0.28],LB=[-1.55,topY(-1.55,0.0),0.0],LC=[-0.33,1.80,0.03];console.log('lanterns',LA,LB,LC);
// ---- files: 2 flags (mast tops, 1404 positions), 3 lamps
editSection('Files',p=>[setXf(p[0],[-0.17,5.17,0.03],null,0.9),setXf(lastName(p[2],p[2].match(/<Name>([^<]*)<\/Name>\s*<\/Config>\s*$/)[1].replace(/\.002$/,'.001')),[-1.97,4.74,0.0],null,0.9),
  setXf(p[3],[LA[0],LA[1]+0.09,LA[2]],[0,0,0,1]),setXf(p[4],[LB[0],LB[1]+0.09,LB[2]],[0,0,0,1]),setXf(p[5],[LC[0],LC[1]-0.09,LC[2]],[0,0,0,1])]);
// ---- prop containers: 0 floating boards (sinking), 1 the Dhow's deck cargo (dropped: a warship, and the decks differ), 2 lanterns
editSection('PropContainers',p=>{let l=p[2];const pos=[LB,LA,LC];let n=0;
  l=l.replace(/<Position\.x>[^<]*<\/Position\.x>(\s*)<Position\.y>[^<]*<\/Position\.y>(\s*)<Position\.z>[^<]*<\/Position\.z>/g,(m,a,b)=>{if(n===0){n++;return m;}const q=pos[n-1];n++;
    return '<Position.x>'+f6(q[0])+'</Position.x>'+a+'<Position.y>'+f6(q[1])+'</Position.y>'+b+'<Position.z>'+f6(q[2])+'</Position.z>';});
  if(n!==4)throw new Error('lantern positions '+n);return [p[0],l];});
// ---- models: 0 debris, 1 death, 2 main
const TEX=n=>DIR+'maps/'+n+'.psd';
function material(tpl,name,diff,norm,cut,alphaRef){let m=setTag(tpl,'Name',name);m=setTag(m,'cModelDiffTex',TEX(diff));m=setTag(m,'cModelNormalTex',TEX(norm));m=setTag(m,'WATER_CUTOUT_ENABLED',cut?'1':'0');
  if(alphaRef)m=m.replace(/(\s*)<cOpacity>[^<]*<\/cOpacity>/,(x,ws)=>x+ws+'<cAlphaRef>'+alphaRef+'</cAlphaRef>');return m;}
editSection('Models',p=>{
  let death=p[1],main=p[2];
  const mats=(b,list)=>{const a=b.indexOf('<Materials>'),z=b.indexOf('</Materials>');const inner=b.slice(a+11,z);const bl=blocks(inner);const ind=inner.slice(0,bl[0][0]),tail=inner.slice(bl[bl.length-1][1]);const tpl=inner.slice(bl[0][0],bl[0][1]);
    return b.slice(0,a+11)+list(tpl).map(m=>ind+m).join('')+tail+b.slice(z);};
  death=setTag(death,'FileName','data\\graphics\\vehicle\\orient\\orient_baghlah\\rdm\\baghlah_death_lod0.rdm',0);
  death=setTag(death,'FileName','data\\graphics\\vehicle\\orient\\orient_baghlah\\anims\\baghlah_death_01.rdm',1);
  death=lastName(death,'data\\graphics\\vehicle\\orient\\orient_baghlah\\rdm\\baghlah_death_lod0');
  death=mats(death,tpl=>[material(tpl,'baghlah_death_hull','baghlah_diff','baghlah_norm',false),material(tpl,'baghlah_death_rig','baghlah_rig_diff','baghlah_rig_norm',false,'0.5')]);
  main=setTag(main,'FileName',DIR+'rdm/baghlah_lod0.rdm',0);main=lastName(main,'data\\graphics\\vehicle\\orient\\orient_baghlah\\rdm\\baghlah_lod0');
  main=mats(main,tpl=>[material(tpl,'baghlah_deck','baghlah_diff','baghlah_norm',true),material(tpl,'baghlah_hull_water','baghlah_diff','baghlah_norm',false),
    material(tpl,'baghlah_rig','baghlah_rig_diff','baghlah_rig_norm',true,'0.5').replace(/\s*<cNightGlowMap>[^<]*<\/cNightGlowMap>/,'').replace('<NIGHT_GLOW_ENABLED>1<','<NIGHT_GLOW_ENABLED>0<')]);
  return [setXf(p[0],[1.4,0,0],null),death,main];});
if(/<!--/.test(t))throw new Error('comment in cfg');
fs.mkdirSync(OUT+DIR,{recursive:true});fs.writeFileSync(OUT+DIR+'orient_baghlah.cfg',t);
// ---- ifo
let f=fs.readFileSync(SRC+'.ifo','utf8');
const dummy=(name,p,q,e)=>`\t<Dummy>${NL}\t\t<Name>${name}</Name>${NL}\t\t<Position>${NL}\t\t\t<xf>${f6(p[0])}</xf>${NL}\t\t\t<yf>${f6(p[1])}</yf>${NL}\t\t\t<zf>${f6(p[2])}</zf>${NL}\t\t</Position>${NL}\t\t<Rotation>${NL}\t\t\t<xf>${f6(q[0])}</xf>${NL}\t\t\t<yf>${f6(q[1])}</yf>${NL}\t\t\t<zf>${f6(q[2])}</zf>${NL}\t\t\t<wf>${f6(q[3])}</wf>${NL}\t\t</Rotation>${NL}\t\t<Extents>${NL}\t\t\t<xf>${f6(e[0])}</xf>${NL}\t\t\t<yf>${f6(e[1])}</yf>${NL}\t\t\t<zf>${f6(e[2])}</zf>${NL}\t\t</Extents>${NL}\t</Dummy>${NL}`;
const a=f.indexOf('<Dummy>'),z=f.indexOf('<IntersectBox>');const lead=f.slice(f.lastIndexOf('\n',a)+1,a);
const I=[0,0,0,1],S7=Math.SQRT1_2;const D=[];
D.push(dummy('DamageImpact10675',[0.1,1.05,-0.6],I,[0.61,0.5,0.73]),dummy('DamageImpact13428',[-2.1,1.6,0.5],I,[0.61,0.5,0.73]),dummy('DamageImpact8068',[1.4,1.0,0.6],I,[0.58,0.47,0.56]));
D.push(dummy('FireDummy_0',[1.35,1.35,0.0],I,[0.4,0.33,0.4]),dummy('FireDummy_1',[-1.9,2.15,0.0],I,[0.6,0.6,0.6]),dummy('FireDummy_2',[0.1,0.8,0.0],I,[0.8,0.8,0.8]));
D.push(dummy('hit_wood_0',[-2.6,1.4,0.75],I,[0.1,0.1,0.1]),dummy('hit_wood_1',[-0.1,0.5,0.95],I,[0.13,0.1,0.1]),dummy('hit_wood_2',[1.9,0.7,-0.75],I,[0.13,0.1,0.1]));
const mz=s=>hull.muzzles.filter(m=>m.side===s).sort((x,y)=>y.p[0]-x.p[0]);
// Shoot dummies: the vanilla Frigate's 40, copied verbatim. The engine reads only their positions (no rotation), and
// with our own 7+7 dummies at the gun muzzles the Baghlah attacked bow-on instead of turning its broadside like the
// Frigate; with the Frigate's layout it turns correctly (user, in game 2026-12-08). Our muzzle list is kept for the
// log only. Some flashes now start inside the hull / at the stern, not at our guns.
const FRIGATE_IFO='D:/anno_data/1800/data/graphics/vehicle/frigate/frigate.ifo';
for(const m of fs.readFileSync(FRIGATE_IFO,'utf8').match(/[ \t]*<Dummy>\s*<Name>shoot[^<]*<\/Name>[\s\S]*?<\/Dummy>\r?\n/g))
  D.push(m.replace(/\r?\n/g,NL).replace(/^[ \t]+/gm,s=>'\t'.repeat(Math.round(s.replace(/\t/g,'  ').length/2))));
f=f.slice(0,f.lastIndexOf('\n',a)+1)+D.join('')+lead+f.slice(z);
// hitbox + mesh bounding box
const setBox=(tag,p,e)=>{const i=f.indexOf('<'+tag+'>'),j=f.indexOf('</'+tag+'>',i);let b=f.slice(i,j);const v=[...p,0,0,0,1,...e];let n=0;b=b.replace(/<(xf|yf|zf|wf)>[^<]*</g,(m,k)=>'<'+k+'>'+f6(v[n++])+'<');f=f.slice(0,i)+b+f.slice(j);};
const hp=hull.tris.filter(x=>x.m!==2).flatMap(x=>x.v);const hmn=[0,1,2].map(i=>Math.min(...hp.map(p=>p[i]))),hmx=[0,1,2].map(i=>Math.max(...hp.map(p=>p[i])));
setBox('IntersectBox',[(hmn[0]+hmx[0])/2,(0+mx[1])/2,0],[(hmx[0]-hmn[0])/2,mx[1]/2,1.0]);
setBox('MeshBoundingBox',mc,me);
f=f.replace(/(<Duration>)15133(<\/Duration>)/,'$115133$2');
fs.writeFileSync(OUT+DIR+'orient_baghlah.ifo',f);
console.log('mesh bounds',mn.map(f6),mx.map(f6),'muzzles L/R',mz(1).length,mz(-1).length);
console.log('left muzzles',mz(1).map(m=>m.p.map(x=>x.toFixed(2)).join(',')).join(' | '));
