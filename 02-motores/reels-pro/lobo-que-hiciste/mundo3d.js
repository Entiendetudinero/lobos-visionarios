// «Lobo, ¿qué hiciste?» v2: terraza de Valencia al atardecer en 3D real (three.js).
// Anderson = anderson-captura.glb (gestos capturados de sus vídeos + boca por visemas). Lobo = lobo-rig.glb (rig Mixamo de Tripo)
// con los gestos reales de Anderson re-dirigidos (delta de pose de reposo), cabeza que asiente con su voz.
import * as THREE from 'three';
import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';
import {RoundedBoxGeometry} from 'three/addons/geometries/RoundedBoxGeometry.js';
import {RoomEnvironment} from 'three/addons/environments/RoomEnvironment.js';
import {MeshoptDecoder} from 'three/addons/libs/meshopt_decoder.module.js';
const W=1080,H=1920,Q=new URLSearchParams(location.search);
const R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.setPixelRatio(+(Q.get('pr')||1.4));R.setSize(W,H);
R.outputColorSpace=THREE.SRGBColorSpace;R.toneMapping=THREE.ACESFilmicToneMapping;R.toneMappingExposure=1.08;R.shadowMap.enabled=true;R.shadowMap.type=THREE.PCFSoftShadowMap;
document.getElementById('cv').appendChild(R.domElement);
const S=new THREE.Scene();S.fog=new THREE.Fog('#d8857a',14,60);
{const pm=new THREE.PMREMGenerator(R);S.environment=pm.fromScene(new RoomEnvironment(),.04).texture;S.environmentIntensity=.35}
const cam=new THREE.PerspectiveCamera(30,W/H,.05,200);
const mat=(c,o={})=>new THREE.MeshStandardMaterial({color:c,roughness:.75,metalness:0,...o});
const canvasTex=(w,h,fn,rep)=>{const c=document.createElement('canvas');c.width=w;c.height=h;fn(c.getContext('2d'),w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;if(rep){t.wrapS=t.wrapT=THREE.RepeatWrapping;t.repeat.set(...rep)}t.anisotropy=8;return t};
let sd=11;const rnd=()=>(sd=(sd*9301+49297)%233280)/233280;
// cielo (cúpula con degradado) y sol
const sky=new THREE.Mesh(new THREE.SphereGeometry(120,32,16),new THREE.ShaderMaterial({side:THREE.BackSide,depthWrite:false,fog:false,
 vertexShader:'varying vec3 p;void main(){p=normalize(position);gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.);}',
 fragmentShader:`varying vec3 p;void main(){float y=p.y;vec3 top=vec3(.16,.11,.36),mid=vec3(.70,.29,.49),low=vec3(.99,.55,.36),hz=vec3(1.,.80,.55);
 vec3 c=y>.35?mix(mid,top,smoothstep(.35,.9,y)):y>.08?mix(low,mid,smoothstep(.08,.35,y)):mix(hz,low,smoothstep(-.02,.08,y));
 float s=max(0.,dot(normalize(p),normalize(vec3(.35,.06,-1.))));c+=vec3(1.,.75,.45)*pow(s,40.)*.9+vec3(1.,.6,.4)*pow(s,6.)*.25;gl_FragColor=vec4(c,1.);}`}));S.add(sky);
// ciudad al fondo: tejados, cúpula, campanario y palmeras con ventanas encendidas
const city=canvasTex(2048,512,(g,w,h)=>{g.clearRect(0,0,w,h);let x=0;while(x<w){const bw=70+rnd()*150,bh=120+rnd()*260;g.fillStyle=rnd()<.5?'#3a2350':'#47295c';g.fillRect(x,h-bh,bw,bh);
 for(let k=0;k<10;k++)if(rnd()<.5){g.fillStyle=`rgba(255,${190+rnd()*40|0},110,${.6+rnd()*.4})`;g.fillRect(x+10+rnd()*(bw-26),h-bh+16+rnd()*(bh-50),12,17)}x+=bw-6}
 g.fillStyle='#331f49';g.beginPath();g.moveTo(560,250);g.quadraticCurveTo(660,80,760,250);g.fill();g.fillRect(540,250,240,262);g.fillRect(655,40,10,60);
 g.fillStyle='#2e1c44';g.fillRect(1500,30,90,482);g.fillRect(1515,-10,60,50);g.fillStyle='rgba(255,210,140,.6)';g.fillRect(1528,70,34,50);
 const palm=(px,k)=>{g.save();g.translate(px,h);g.scale(k,k);g.fillStyle='#2a1a3c';g.fillRect(-6,-330,12,330);for(const [a,b] of [[-130,-300],[-110,-360],[0,-390],[110,-360],[140,-300]]){g.beginPath();g.moveTo(0,-330);g.quadraticCurveTo(a/2,b-40,a,b);g.quadraticCurveTo(a/2,b-15,0,-322);g.fill()}g.restore()};
 palm(900,1);palm(1080,.8);palm(1900,.95);palm(250,.7)});
const cm=new THREE.Mesh(new THREE.PlaneGeometry(64,16),new THREE.MeshBasicMaterial({map:city,transparent:true,fog:false}));cm.position.set(0,1.2,-30);S.add(cm);
// suelo de baldosa de barro
const tile=canvasTex(512,512,(g,w,h)=>{for(let i=0;i<4;i++)for(let j=0;j<4;j++){const v=rnd()*18;g.fillStyle=`rgb(${190+v|0},${100+v*.6|0},${68+v*.4|0})`;g.fillRect(i*128,j*128,128,128)}
 g.strokeStyle='#7a3a26';g.lineWidth=6;for(let i=0;i<=4;i++){g.beginPath();g.moveTo(i*128,0);g.lineTo(i*128,512);g.stroke();g.beginPath();g.moveTo(0,i*128);g.lineTo(512,i*128);g.stroke()}},[7,5]);
const floor=new THREE.Mesh(new THREE.PlaneGeometry(14,10),mat('#fff',{map:tile,roughness:.85}));floor.rotation.x=-Math.PI/2;floor.position.z=1;floor.receiveShadow=true;S.add(floor);
// murete de ladrillo con albardilla
const brick=canvasTex(512,256,(g,w,h)=>{g.fillStyle='#7a3a2a';g.fillRect(0,0,w,h);for(let r=0;r<8;r++)for(let c=-1;c<9;c++){const v=rnd()*25;g.fillStyle=`rgb(${165+v|0},${78+v*.5|0},${55+v*.3|0})`;g.fillRect(c*64+(r%2)*32+3,r*32+3,58,26)}},[7,1]);
const wall=new THREE.Mesh(new THREE.BoxGeometry(14,1.05,.28),mat('#fff',{map:brick}));wall.position.set(0,.525,-2.6);wall.receiveShadow=wall.castShadow=true;S.add(wall);
const cop=new THREE.Mesh(new THREE.BoxGeometry(14.1,.07,.4),mat('#e6c3a0',{roughness:.6}));cop.position.set(0,1.085,-2.6);cop.castShadow=true;S.add(cop);
// guirnalda de bombillas
const BULBS=[];const bulbM=new THREE.MeshStandardMaterial({color:'#fff3c4',emissive:'#ffd98a',emissiveIntensity:2.2});
const cable=(a,b,sag,n)=>{const pts=[];for(let i=0;i<=40;i++){const u=i/40;const p=a.clone().lerp(b,u);p.y-=sag*4*u*(1-u);pts.push(p)}
 S.add(new THREE.Mesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts),60,.008,4),mat('#1a1222')));
 for(let i=1;i<n;i++){const u=i/n;const p=a.clone().lerp(b,u);p.y-=sag*4*u*(1-u)+.06;const m=new THREE.Mesh(new THREE.SphereGeometry(.045,12,8),bulbM);m.position.copy(p);S.add(m);BULBS.push(m)}};
cable(new THREE.Vector3(-4.5,3.3,-2.4),new THREE.Vector3(4.5,3.0,-2.4),.5,16);cable(new THREE.Vector3(-4.5,3.2,1.2),new THREE.Vector3(4.5,3.4,-2.4),.6,16);
const warm=[[-1.6,2.6,-1],[1.6,2.6,-1.2],[0,2.7,1]].map(([x,y,z])=>{const l=new THREE.PointLight('#ffc77a',4.5,7,2);l.position.set(x,y,z);S.add(l);return l});
// luces: sol bajo a contraluz, relleno cálido, borde azul (marca)
S.add(new THREE.HemisphereLight('#c08ad0','#6a3a2a',1.15));
const sun=new THREE.DirectionalLight('#ffb070',3.2);sun.position.set(4,3.2,-6);sun.castShadow=true;sun.shadow.mapSize.set(2048,2048);Object.assign(sun.shadow.camera,{left:-4,right:4,top:4,bottom:-2,near:.5,far:20});sun.shadow.bias=-.0005;S.add(sun);
const fill=new THREE.DirectionalLight('#ffe0c0',1.5);fill.position.set(-1.5,2.2,5);S.add(fill);
const rimB=new THREE.DirectionalLight('#4fb4ff',2.4);rimB.position.set(-4,2.5,-3);S.add(rimB);
// planta, mesa con portátil, tumbona
const pot=new THREE.Mesh(new THREE.CylinderGeometry(.26,.2,.55,24),mat('#c26a43'));pot.position.set(-2.3,.275,-1.9);pot.castShadow=true;S.add(pot);
for(let i=0;i<22;i++){const lf=new THREE.Mesh(new THREE.SphereGeometry(.17,12,8),mat(i%3?'#2f6b3a':'#3f8a4c'));lf.scale.set(.7,1.5,.35);const a=i*2.4;lf.position.set(-2.3+Math.cos(a)*.22,.75+(i%6)*.13,-1.9+Math.sin(a)*.22);lf.rotation.set(Math.cos(a)*.6,a,Math.sin(a)*.6);lf.castShadow=true;S.add(lf)}
const desk=new THREE.Mesh(new RoundedBoxGeometry(1.5,.06,.75,3,.02),mat('#eadcc6',{roughness:.5}));desk.position.set(1.9,.78,-1.6);desk.castShadow=desk.receiveShadow=true;S.add(desk);
[[-.65,-.3],[.65,-.3],[-.65,.3],[.65,.3]].forEach(([x,z])=>{const l=new THREE.Mesh(new THREE.CylinderGeometry(.02,.02,.76),mat('#6b4a2f'));l.position.set(1.9+x,.38,-1.6+z);l.castShadow=true;S.add(l)});
const lap=new THREE.Group();const lb=new THREE.Mesh(new RoundedBoxGeometry(.42,.02,.3,2,.006),mat('#9aa3b5',{metalness:.6,roughness:.35}));lap.add(lb);
const lid=new THREE.Mesh(new RoundedBoxGeometry(.42,.28,.015,2,.006),mat('#1b2030',{metalness:.5}));lid.position.set(0,.14,-.15);lid.rotation.x=-.25;lap.add(lid);
const scrT=canvasTex(512,340,(g,w,h)=>{const gr=g.createLinearGradient(0,0,w,h);gr.addColorStop(0,'#0f3b6e');gr.addColorStop(1,'#1d77c9');g.fillStyle=gr;g.fillRect(0,0,w,h);g.fillStyle='rgba(255,255,255,.85)';g.font='bold 34px sans-serif';g.fillText('Lobos Publicador',30,60);
 for(let i=0;i<5;i++){g.fillStyle='rgba(255,255,255,.16)';g.fillRect(30,90+i*48,450,36);g.fillStyle='#34d399';g.fillRect(40,100+i*48,16,16)}});
const scr=new THREE.Mesh(new THREE.PlaneGeometry(.39,.25),new THREE.MeshBasicMaterial({map:scrT}));scr.position.set(0,.14,-.141);scr.rotation.x=-.25;lap.add(scr);lap.position.set(1.75,.82,-1.75);lap.rotation.y=-.35;S.add(lap);
const scrL=new THREE.PointLight('#3d8bff',1.6,2.2);scrL.position.set(1.65,1.05,-1.45);S.add(scrL);
const cup=new THREE.Mesh(new THREE.CylinderGeometry(.04,.035,.1,16),mat('#fff'));cup.position.set(2.35,.86,-1.5);S.add(cup);
const chair=new THREE.Group();{const wood=mat('#7a5233'),cloth=mat('#fff',{map:canvasTex(64,64,(g)=>{for(let i=0;i<4;i++){g.fillStyle=i%2?'#f4efe4':'#2EA8FF';g.fillRect(i*16,0,16,64)}},[3,1]),side:THREE.DoubleSide});
 const leg=(x1,y1,z1,x2,y2,z2)=>{const a=new THREE.Vector3(x1,y1,z1),b=new THREE.Vector3(x2,y2,z2);const m=new THREE.Mesh(new THREE.CylinderGeometry(.02,.02,a.distanceTo(b)),wood);m.position.copy(a).add(b).multiplyScalar(.5);m.quaternion.setFromUnitVectors(new THREE.Vector3(0,1,0),b.clone().sub(a).normalize());m.castShadow=true;chair.add(m)};
 for(const x of [-.28,.28]){leg(x,0,.35,x,.8,-.35);leg(x,0,-.25,x,.42,.25)}
 const seat=new THREE.Mesh(new THREE.PlaneGeometry(.56,.95,1,8),cloth);const p=seat.geometry.attributes.position;for(let i=0;i<p.count;i++){const y=p.getY(i);p.setZ(i,-.12*Math.cos(y*2.2))}seat.geometry.computeVertexNormals();
 seat.position.set(0,.5,-.02);seat.rotation.x=-1.05;seat.castShadow=true;chair.add(seat)}
chair.position.set(-.57,0,-.2);chair.rotation.y=.35;chair.visible=false;S.add(chair);
// personajes
const LD=new GLTFLoader();LD.setMeshoptDecoder(MeshoptDecoder);
const [GA,GW]=await Promise.all([LD.loadAsync(Q.get('a')||'anderson-captura.glb'),LD.loadAsync(Q.get('w')||'lobo-rig.glb')]);
const fit=(o,h)=>{const b=new THREE.Box3().setFromObject(o);o.scale.setScalar(h/(b.max.y-b.min.y));o.updateMatrixWorld(true);const b2=new THREE.Box3().setFromObject(o);o.position.y-=b2.min.y};
const A=GA.scene,Wf=GW.scene;fit(A,1.74);fit(Wf,1.9);A.rotation.y=-Math.PI/2+.42;A.position.x=-.52;Wf.rotation.y=-.42;Wf.position.x=.58;Wf.position.z=-.15;S.add(A,Wf);
[A,Wf].forEach(o=>o.traverse(m=>{if(m.isMesh){m.castShadow=true;m.receiveShadow=true;m.frustumCulled=false}}));
const bones=o=>{const m={};o.traverse(b=>{if(b.isBone)m[b.name.replace('mixamorig','').replace(':','')]=b});return m};const BA=bones(A),BW=bones(Wf);
const MXA=new THREE.AnimationMixer(A),MXW=new THREE.AnimationMixer(Wf);
const clipA=n=>GA.animations.find(c=>c.name.startsWith(n));
const sm=(a,b,x)=>{x=Math.min(1,Math.max(0,(x-a)/(b-a)));return x*x*(3-2*x)};
// gestos tranquilos: cada clip se suaviza (media gaussiana de cuaterniones) y se acerca a su pose media (menos amplitud = sin tics)
const smoothClip=(c,win,amp,name,legsFrom)=>{const tr=[];for(const t of c.tracks){const isQ=t.name.endsWith('.quaternion');const n=isQ?4:3,v=t.values,K=v.length/n;
 const fps=K/Math.max(.001,c.duration),r=Math.max(1,Math.round(win*fps)),sg=r/2,out=new Float32Array(v.length);
 const mean=new Array(n).fill(0);for(let k=0;k<K;k++){let sgn=1;if(isQ){let d=0;for(let j=0;j<4;j++)d+=v[k*4+j]*v[j];sgn=d<0?-1:1}for(let j=0;j<n;j++)mean[j]+=sgn*v[k*n+j]/K}
 if(isQ){const l=Math.hypot(...mean);for(let j=0;j<4;j++)mean[j]/=l}
 for(let k=0;k<K;k++){const acc=new Array(n).fill(0);let ws=0;for(let o=-r;o<=r;o++){const kk=Math.min(K-1,Math.max(0,k+o)),w=Math.exp(-o*o/(2*sg*sg));let sgn=1;if(isQ){let d=0;for(let j=0;j<4;j++)d+=v[kk*4+j]*v[k*4+j];sgn=d<0?-1:1}for(let j=0;j<n;j++)acc[j]+=w*sgn*v[kk*n+j];ws+=w}
  for(let j=0;j<n;j++)acc[j]/=ws;if(isQ){let d=0;for(let j=0;j<4;j++)d+=acc[j]*mean[j];const m=d<0?mean.map(x=>-x):mean;const q=new THREE.Quaternion(...m).slerp(new THREE.Quaternion(...acc).normalize(),amp);out.set([q.x,q.y,q.z,q.w],k*4)}
  else for(let j=0;j<3;j++)out[k*3+j]=mean[j]+(acc[j]-mean[j])*amp}
 const T=isQ?THREE.QuaternionKeyframeTrack:THREE.VectorKeyframeTrack;tr.push(new T(t.name,t.times,out))}
 return new THREE.AnimationClip(name,c.duration,tr)};
const LEG=/(UpLeg|Leg|Foot|Toe)/;
const mixLegs=(talk,listen)=>{const lm={};listen.tracks.forEach(t=>lm[t.name]=t);talk.tracks=talk.tracks.map(t=>LEG.test(t.name)&&lm[t.name]?lm[t.name]:t);return talk};
const mk=(MX,c)=>{const a=MX.clipAction(c);a.play();a.setEffectiveWeight(0);return a};
const cA=clipA('captura_8841'),acts={habla:mk(MXA,mixLegs(smoothClip(cA,.45,.75,'aT'),smoothClip(cA,2.5,.3,'aL'))),escucha:mk(MXA,smoothClip(cA,2.5,.3,'aL2')),movil:mk(MXA,smoothClip(clipA('play_mobile_game'),.3,.85,'aM'))};
// re-dirigir clip de Anderson al lobo: q_lobo = reposo_lobo · reposo_anderson⁻¹ · q_anderson
const rest=o=>{const m={};o.traverse(b=>{if(b.isBone)m[b.name]=b.quaternion.clone()});return m};const rW=rest(Wf),rA=rest(A);
const retarget=(c)=>{const tr=[];for(const t of c.tracks){const [bn,pr]=t.name.split('.');if(!rW[bn]||pr!=='quaternion')continue;const v=t.values.slice(),q=new THREE.Quaternion(),ia=rA[bn].clone().invert();
 for(let i=0;i<v.length;i+=4){q.fromArray(v,i);q.premultiply(ia).premultiply(rW[bn]);q.toArray(v,i)}tr.push(new THREE.QuaternionKeyframeTrack(t.name,t.times,v))}return new THREE.AnimationClip(c.name,c.duration,tr)};
const cW=retarget(clipA('captura_8840')),wacts={habla:mk(MXW,mixLegs(smoothClip(cW,.5,.7,'wT'),smoothClip(cW,3,.25,'wL'))),escucha:mk(MXW,smoothClip(cW,3,.25,'wL2'))};
// hocico del Lobo: la mandíbula inferior (vértices del hocico bajo la línea de la boca) gira sobre la bisagra
let WJ=null;Wf.traverse(o=>{if(o.isSkinnedMesh&&!WJ){const hi=o.skeleton.bones.findIndex(b=>/Head$/.test(b.name));const g=o.geometry,P=g.attributes.position,J=g.attributes.skinIndex,Wt=g.attributes.skinWeight;const H=[];
 for(let i=0;i<P.count;i++){let w=0;for(let k=0;k<4;k++)if(J.getComponent(i,k)===hi)w+=Wt.getComponent(i,k);if(w>.3)H.push(i)}
 let mn=[1e9,1e9,1e9],mx=[-1e9,-1e9,-1e9];for(const i of H){const p=[P.getX(i),P.getY(i),P.getZ(i)];for(let k=0;k<3;k++){mn[k]=Math.min(mn[k],p[k]);mx[k]=Math.max(mx[k],p[k])}}
 const Z0=+(Q.get('jz')||.6),Y0=+(Q.get('jy')||.15),Y1=+(Q.get('jy1')||.10);const idx=[],wt=[];
 for(const i of H){const z=(P.getZ(i)-mn[2])/(mx[2]-mn[2]),y=(P.getY(i)-mn[1])/(mx[1]-mn[1]);if(z<Z0-.05)continue;const yl=Y0+(Y1-Y0)*Math.min(1,Math.max(0,(z-Z0)/(1-Z0)));
  if(y<yl){idx.push(i);wt.push(sm(Z0-.05,Z0+.08,z)*sm(yl+.0,yl-.03,y))}}
 const hz=mn[2]+Z0*(mx[2]-mn[2]),hy=mn[1]+Y0*(mx[1]-mn[1]);WJ={P,idx,wt,hz,hy,orig:Float32Array.from(P.array)}}});
function wjaw(a){if(!WJ)return;const {P,idx,wt,hz,hy,orig}=WJ;for(let n=0;n<idx.length;n++){const i=idx[n],an=a*wt[n],y=orig[i*3+1]-hy,z=orig[i*3+2]-hz,c=Math.cos(an),s=Math.sin(an);P.setY(i,hy+y*c-z*s);P.setZ(i,hz+y*s+z*c)}P.needsUpdate=true}
// material del Lobo: menos plástico, más pelo (sin brillo de metal)
Wf.traverse(m=>{if(m.isMesh){const M=m.material;M.metalness=0;M.roughness=1;M.metalnessMap=null;if(M.normalScale)M.normalScale.set(.8,.8);M.envMapIntensity=.6;M.needsUpdate=true}});
// boca de Anderson (mandíbula procedural + calcomanía de labios, como en la captura)
let JAW=null;A.traverse(o=>{if(o.isSkinnedMesh&&!JAW){const hi=o.skeleton.bones.findIndex(b=>/Head$/.test(b.name));const g=o.geometry,P=g.attributes.position,Jn=g.attributes.skinIndex,Wt=g.attributes.skinWeight;const idx=[];let ymin=1e9,ymax=-1e9,zmax=-1e9;
 for(let i=0;i<P.count;i++){let w=0;for(let k=0;k<4;k++)if(Jn.getComponent(i,k)===hi)w+=Wt.getComponent(i,k);if(w>.5){idx.push(i);const y=P.getY(i),z=P.getX(i);ymin=Math.min(ymin,y);ymax=Math.max(ymax,y);zmax=Math.max(zmax,z)}}JAW={o,idx,ymin,ymax,zmax,orig:Float32Array.from(P.array),P}}});
function jaw(m){if(!JAW)return;const {idx,ymin,ymax,zmax,orig,P}=JAW;const Hh=ymax-ymin,ym=ymin+Hh*.155,zc=zmax-Hh*.35;
 for(const i of idx){const z=orig[i*3],y=orig[i*3+1],x=orig[i*3+2];let dy=0;if(y<ym&&z>zc){const fy=sm(ymin-Hh*.05,ym-Hh*.02,y)*(1-sm(ym-Hh*.08,ym,y))+(y<ym-Hh*.08?1:0);dy=-m*Hh*.05*Math.min(1,fy)*(1-sm(Hh*.12,Hh*.32,Math.abs(x)))*sm(zc,zc+Hh*.15,z)}P.setY(i,y+dy)}P.needsUpdate=true}
const MC=document.createElement('canvas');MC.width=512;MC.height=256;const mg=MC.getContext('2d');const MT=new THREE.CanvasTexture(MC);MT.colorSpace=THREE.SRGBColorSpace;
function drawMouth(w,h,r,v){const g=mg;g.clearRect(0,0,512,256);if(h<.04)return;const cx=256,cy=96,Wd=150*w*(1-.25*r),Hd=150*h*(.55+.35*r);
 const path=ex=>{g.beginPath();g.moveTo(cx-Wd-ex,cy);g.bezierCurveTo(cx-Wd*.6-ex,cy-Hd*.35-ex*.8-6*r,cx+Wd*.6+ex,cy-Hd*.35-ex*.8-6*r,cx+Wd+ex,cy);g.bezierCurveTo(cx+Wd*.8+ex,cy+Hd*1.05+ex,cx-Wd*.8-ex,cy+Hd*1.05+ex,cx-Wd-ex,cy);g.closePath()};
 path(9);g.fillStyle='#6e3a33';g.fill();path(6);g.fillStyle='#86473f';g.fill();path(0);g.save();g.clip();g.fillStyle='#1c0708';g.fillRect(0,0,512,256);g.fillStyle='#8e3a40';g.beginPath();g.ellipse(cx,cy+Hd,Wd*.6,Hd*.45,0,0,7);g.fill();
 const ty=cy-Hd*.32,th=Math.min(Hd*.38+6,34);g.fillStyle='#e9e2d6';g.fillRect(cx-Wd*.8,ty,Wd*1.6,th);if('IEF'.includes(v)){g.fillStyle='#ece6da';g.fillRect(cx-Wd*.65,cy+Hd*.85-Math.min(Hd*.3,18),Wd*1.3,40)}g.restore();MT.needsUpdate=true}
let MOUTH=null;function setupMouth(){if(!JAW)return false;const {o,idx,ymin,ymax,orig}=JAW;const Hh=ymax-ymin,ym=ymin+Hh*.325;let best=null;
 for(const i of idx){const z=orig[i*3],y=orig[i*3+1],x=orig[i*3+2];if(Math.abs(y-ym)<Hh*.02&&Math.abs(x)<Hh*.03){if(!best||z>best[0])best=[z,i]}}if(!best)return false;
 A.updateMatrixWorld(true);const i=best[1];const wp=new THREE.Vector3(orig[i*3],orig[i*3+1],orig[i*3+2]).applyMatrix4(o.matrixWorld);const p0=new THREE.Vector3(0,ymin,0).applyMatrix4(o.matrixWorld),p1=new THREE.Vector3(0,ymax,0).applyMatrix4(o.matrixWorld);const HW=p1.distanceTo(p0);
 const d=new THREE.Mesh(new THREE.PlaneGeometry(1,.5),new THREE.MeshBasicMaterial({map:MT,transparent:true,depthWrite:false}));const fw=new THREE.Vector3(0,0,1).applyAxisAngle(new THREE.Vector3(0,1,0),A.rotation.y+Math.PI/2);
 d.position.copy(wp).add(new THREE.Vector3(0,-.066-HW*.0075,0)).add(fw.clone().multiplyScalar(-.018));d.rotation.y=A.rotation.y+Math.PI/2;d.scale.setScalar(HW*.30);S.add(d);
 o.skeleton.bones.find(b=>/Head$/.test(b.name)).attach(d);return true}
// planos de cámara (objetivo = cabeza real de cada personaje)
const hp=(B)=>B.Head.getWorldPosition(new THREE.Vector3());
const ease=t=>t<0?0:t>1?1:t*t*(3-2*t);
function camFor(name,lt){A.updateMatrixWorld(true);Wf.updateMatrixWorld(true);const ha=hp(BA),hw=hp(BW);const mid=ha.clone().add(hw).multiplyScalar(.5);const dl=Math.min(lt,3)*.06;
 const P={wide:[[mid.x,1.5,7.2-dl],[mid.x,1.05,0],30],A:[[ha.x+.75,ha.y+.02,ha.z+2.3-dl*.5],[ha.x+.12,ha.y-.18,ha.z],30],L:[[hw.x-.8,hw.y,hw.z+2.5-dl*.5],[hw.x-.12,hw.y-.22,hw.z],30],
  A2:[[ha.x+.9,ha.y-.15,ha.z+2.6-dl],[ha.x,ha.y-.35,ha.z],30],L2:[[hw.x-.9,hw.y-.15,hw.z+2.7-dl],[hw.x,hw.y-.4,hw.z],30],sit:[[mid.x,1.3,6.4-dl],[mid.x,.95,0],30]}[name]||null;
 const p=P||[[mid.x,1.5,7.2-dl],[mid.x,1.05,0],30];cam.fov=p[2];cam.position.set(...p[0]);cam.position.x+=Math.sin(lt*.5)*.02;cam.position.y+=Math.sin(lt*.37)*.01;cam.lookAt(new THREE.Vector3(...p[1]));cam.updateProjectionMatrix()}
let VIS=[];window.setVis=v=>{VIS=v};
// peso de "hablando" con rampas suaves (0,4 s) para que los cambios no salten
const talkW=(D,who,t)=>{let w=0;for(const l of D.lines)if(l.who===who){const x=Math.min(sm(l.t0-.45,l.t0+.05,t),1-sm(l.t1-.05,l.t1+.45,t));w=Math.max(w,x)}return w};
const blend=(acts,ws,t,off,sc)=>{for(const n in acts){const a=acts[n];a.setEffectiveWeight(ws[n]||0);a.time=((t*sc+off)%a.getClip().duration+a.getClip().duration)%a.getClip().duration}};
const envS=(D,t,win)=>{let s=0,n=0;for(let k=-win;k<=win;k++){s+=D.envL[Math.max(0,Math.floor(t*50)+k)]||0;n++}return s/n};
window.R3=(t,sh,D)=>{if(MOUTH===null)MOUTH=setupMouth();
 const sit=t>=D.sit;chair.visible=sit;
 const ta=talkW(D,'A',t);blend(acts,sit?{movil:1}:{habla:ta,escucha:1-ta},t,sit?0:(D.offA??30),.85);MXA.update(0);
 if(sit){A.position.set(-.62,.0,-.12);A.rotation.y=-Math.PI/2+.42}else{A.position.set(-.52,0,0)}
 const tl=talkW(D,'L',t);blend(wacts,{habla:tl,escucha:1-tl},t,D.offW??52,.8);MXW.update(0);
 // Lobo: hocico con la voz (envolvente corta) y cabeza que asiente lento (envolvente larga), pequeño
 const ej=envS(D,t,3),el=envS(D,t,20);wjaw(Q.get('jd')?+Q.get('jd'):Math.min(.32,ej*.55)*tl);
 if(BW.Head){const e=new THREE.Euler(-el*.05*tl+Math.sin(t*.9)*.012,Math.sin(t*.35)*.03,Math.sin(t*.5)*.012);BW.Head.quaternion.multiply(new THREE.Quaternion().setFromEuler(e))}
 const f=Math.floor(t*30),vv=VIS[f]||[.9,0,0,'X'];jaw(vv[1]*.5);drawMouth(vv[0],vv[1],vv[2],vv[3]);
 BULBS.forEach((b,i)=>b.scale.setScalar(1+.08*Math.sin(t*3+i*1.7)));warm.forEach((l,i)=>l.intensity=4.2+.4*Math.sin(t*2.3+i));
 camFor(sh.cam,t-sh.t);R.render(S,cam)};
window.R3READY=true;
