(()=>{
'use strict';
const $=id=>document.getElementById('sg-'+id), f=(v,n=2)=>v.toFixed(n);
const {files,rows}=window.CWRUsignals, rpms=[1797,1772,1750,1730], marks=['●','■','▲','◆'], codes=['BPFO','BPFI','BSF','1X','2X'], orders=[3.5848,5.4152,4.7135,1,2], part=['외륜','내륜','볼','축 회전','축 회전 2배'];
const root=document.getElementById('lesson'), q=new URLSearchParams(location.search).get('row');
const initial=page===1?184:page===2?184:1066;
let i=q!==null&&/^\d+$/.test(q)&&Number(q)<1184?Number(q):initial;
let mode=3, target=0, full=true, axes=[5,6], span=4096, feature=5;
const getFile=()=>files.find(a=>a.start<=i && i<a.start+a.count);
const prefs=()=>{target=[0,1,0,2][D.y[i]];feature=target+5};
prefs();
const stats=items=>'<div class="stats">'+items.map(([a,b])=>'<div><small>'+a+'</small><strong>'+b+'</strong></div>').join('')+'</div>';
const tag=c=>'<b style="color:'+D.colors[c]+'">'+marks[c]+' '+D.labels[c]+'</b>';
const table=(heads,L,hl=-1)=>'<div class="scroll"><table class="sg-table"><thead><tr>'+heads.map(v=>'<th>'+v+'</th>').join('')+'</tr></thead><tbody>'+L.map((a,r)=>'<tr'+(hl===r?' class="sg-hl"':'')+'>'+a.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>';
const options=a=>a.map((n,k)=>'<option value="'+k+'">'+n+'</option>').join('');
const select=(txt,id,opts)=>'<label>'+txt+' <select id="sg-'+id+'">'+options(opts)+'</select></label>';
const colors=D.colors;
const decode=([scale,s])=>{let a=atob(s),v=new Float32Array(a.length/2);for(let k=0;k<v.length;k++){let n=a.charCodeAt(2*k)+256*a.charCodeAt(2*k+1);v[k]=(n>32767?n-65536:n)*scale/32767}return v};
function svgFrame(title,xmax,ymin,ymax,xlabel,ylabel,xmin=0,H=260){
 const w=Math.max(325,Math.min(950,window.innerWidth-80)),l=59,r=w-20,t=28,b=H-42;
 const sx=x=>l+(x-xmin)/(xmax-xmin)*(r-l),sy=y=>b-(y-ymin)/(ymax-ymin)*(b-t);
 let html='<svg viewBox="0 0 '+w+' '+H+'" role="img" aria-label="'+title+'" class="sg-chart"><text x="8" y="16">'+ylabel+'</text><text x="'+(w/2)+'" y="'+(H-5)+'" text-anchor="middle">'+xlabel+'</text>';
 const tick=x=>Math.abs(x)<1e-10?'0':String(+x.toPrecision(3));
 const nx=w<520?4:6;
 for(let k=0;k<=4;k++){
 let v=ymin+(ymax-ymin)*k/4,y=sy(v);
 html+='<path stroke="'+(Math.abs(v)<1e-10?'#889aaa':'#dbe5ed')+'" d="M'+l+' '+y+'H'+r+'"/><text x="'+(l-6)+'" y="'+(y+4)+'" text-anchor="end">'+tick(v)+'</text>'}
 for(let k=0;k<=nx;k++){
 let v=xmin+(xmax-xmin)*k/nx,x=sx(v);
 html+='<path stroke="#e9edf1" d="M'+x+' '+t+'V'+b+'"/><text x="'+x+'" y="'+(b+19)+'" text-anchor="middle">'+tick(v)+'</text>'}
 return {html,sx,sy,t,b,w}
}
function path(a,sx,sy,step,color,offset=0,thick=1){
 return '<path fill="none" stroke="'+color+'" stroke-width="'+thick+'" stroke-linejoin="round" d="'+Array.from(a,(v,j)=>(j?'L':'M')+f(sx((j+offset)*step),2)+' '+f(sy(v),2)).join('')+'"/>';
}
function wave(a,col,env=null,lim=null,H=250){
 const max=lim||1.08*Math.max(...a,-Math.min(...a),...(env||[]));
 const {html,sx,sy}=svgFrame('가속도 시간 파형',a.length/12,-max,max,'시간 (ms)','가속도 (g)',0,H);
 return html+path(a,sx,sy,1/12,col)+(env?path(env,sx,sy,1/12,'#D55E00',0,2.2):'')+'</svg>'
}
const segspec=()=>rows[i][3], denom=()=>segspec().slice(1).reduce((a,b)=>a+b,0), hz=k=>rpms[D.hp[i]]/60*orders[k];
function band(spec,step,center){
 let max=-1,j=0;spec.forEach((v,k)=>{if(Math.abs(k*step-center)<6&&v>max){j=k;max=v}});
 return [j*step,max];
}
function spectralChart(spec,step,fc,xmax,harmonics){
 const start=Math.floor(5/step)+1,a=spec.slice(start,Math.ceil(xmax/step)),top=Math.max(...a)*1.25;
 const {html,sx,sy,t,b}=svgFrame('포락선 진폭 스펙트럼',xmax,0,top,'주파수 (Hz)','진폭 (g)');
 let s=html+'<rect x="'+sx(fc-6)+'" y="'+t+'" width="'+(sx(fc+6)-sx(fc-6))+'" height="'+(b-t)+'" fill="#fee7d0"/>'+path(a,sx,sy,step,'#0072B2',start,1.7);
 for(let k=1;k<=(harmonics?3:1);k++){
 let x=sx(k*fc);
 s+='<path d="M'+x+' '+t+'V'+b+'" stroke="#bf4d00" stroke-width="1.5" stroke-dasharray="5 4"/><text x="'+x+'" y="'+(t-6)+'" text-anchor="middle" style="fill:#a34200">'+k+'×</text>'
 }
 const [pk,amp]=band(spec,step,fc);
 return s+'<circle cx="'+sx(pk)+'" cy="'+sy(amp)+'" r="4" fill="#d55e00" stroke="white"/></svg>';
}
const phaseNames=['① 원파형','② 대역통과','③ 포락선','④ 스펙트럼'];
const featNames=['RMS','Kurtosis','Crest','Skewness','Peak',...codes];
const featUnit=k=>[0,4].includes(k)?' (g)':k>=5?' (%)':'';
const keys=['전체 진동 크기','충격에 민감한 첨도','최대 진폭과 RMS의 비','분포의 비대칭','절대 진폭의 최댓값','외륜 상대 피크','내륜 상대 피크','볼 상대 피크','회전 기본 성분','회전 2배 성분'];
let extra=page===1?select('표시 구간','span',['전체 341.3 ms','처음 200 ms','처음 50 ms']):page===2?phaseNames.map((a,j)=>'<button data-stage="'+j+'">'+a+'</button>').join(''):'';
root.innerHTML='<section class="card try sg"><h2>직접 해보기 · '+['','같은 길이로 자른 진동 비교','충격이 반복되는 주파수 찾기','한 구간에서 특성 10개 읽기'][page]+'</h2>'+
'<div class="ctl">'+select('부하','load',rpms.map((v,j)=>j+' hp · '+v+' rpm'))+select('상태','state',D.labels)+select('결함 크기','size',['정상','0.007 in','0.014 in','0.021 in'])+'</div>'+
'<div class="ctl"><label for="sg-slide">파일 내 구간</label><input type="range" min="1" id="sg-slide"><b id="sg-pos"></b><button id="sg-pre" aria-label="이전 구간">−</button><button id="sg-next" aria-label="다음 구간">+</button></div>'+
'<div class="ctl"><button id="sg-a">사례 1065</button><button id="sg-b">사례 1066</button><button id="sg-reset">원 실습 설정으로 복원</button></div><div id="sg-label" class="sg-label"></div>'+
'<div class="ctl">'+extra+'</div>'+
(page===2?'<div id="sg-spectral" class="ctl">'+select('기준선','target',codes.slice(0,3).map((c,k)=>part[k]+' · '+c))+select('대상','extent',['파일 전체 · 8등분','선택 구간 · 2등분'])+'</div>':'')+
'<div id="sg-plot"></div><div id="sg-read"></div><div id="sg-jump" class="sg-jump"></div></section>'+
'<section class="card sg"><h2>작은 숫자 예제 · '+['','한 파일에서 몇 구간을 얻을까?','회전수로 이론 주파수 계산하기','상대 피크를 직접 계산하기'][page]+'</h2>'+
(page===3?'<div class="ctl">'+select('주파수 특성','feature',codes)+'</div>':'')+'<div id="sg-calc"></div></section>'+
'<section class="card sg"><h2>한눈에 비교 · '+['','같은 부하에서 네 상태의 진동 크기','이론선과 실제 피크','상태별 분포와 특성의 조합'][page]+'</h2>'+
(page===3?'<div class="ctl">'+select('가로축','x',featNames)+select('세로축','y',featNames)+'<button id="sg-pair">RMS와 첨도</button></div>':'')+'<div id="sg-compare"></div></section>';
function p1(file,idx,x){
 const v=D.x[i],n=file.n;
 $('plot').innerHTML=wave(x.slice(0,span),colors[D.y[i]])+stats([['선택 구간 RMS',f(v[0],3)+' g'],['절대 최댓값',f(v[4],3)+' g'],['첨도',f(v[1])]]);
 $('read').innerHTML='<p class="note">수평축은 구간 시작부터의 시간이다. 파형을 확대해도 위 수치는 4,096점 전체로 계산한다. 구간마다 세로축을 맞추므로 진폭은 숫자로 비교해 보자.</p>';
 let cap=D.y[i]?25:75,slots=Math.floor(n/4096),cut=n-4096*file.count;
 $('calc').innerHTML='<p>12,000점으로 1초를 표현한다고 두면 4,096 ÷ 12,000 ≈ <b>0.341초</b>다. 한 구간이 끝난 다음 점부터 새 구간을 시작한다.</p>'+
 '<div class="sg-strip">'+Array.from({length:file.count},(_,j)=>'<i style="background:'+(j===idx?'#d55e00':'#0072b2')+';flex:4096"></i>').join('')+'<i style="background:#d7e0e7;flex:'+cut+'"></i></div>'+
 '<p class="muted">파랑은 나머지 사용 구간, 주황은 선택 구간, 회색은 사용하지 않은 뒷부분이다.</p>'+
 '<p>'+n.toLocaleString()+'점 ÷ 4,096점 → 완전한 구간 <b>'+slots+'개</b>. 이 파일에 적용한 상한은 '+cap+'개이므로 앞에서부터 <b>'+file.count+'개</b>를 쓴다. 선택 구간은 원본의 '+(idx*4096).toLocaleString()+'~'+(idx*4096+4095).toLocaleString()+'번 점이다(0부터 셈).</p>'+
 '<p>정상은 파일 4개에서 59 + 75 + 75 + 75 = 284개다. 0 hp 정상 파일은 243,938점이라 59개만 나온다. 고장은 세 유형마다 4개 부하 × 3개 크기 × 25개 = 300개다. 총 <b>284 + 900 = 1,184개</b>가 된다.</p>';
 const size=D.size[i]||.021;
 const A=[0,1,2,3].map(c=>files.find(z=>D.y[z.start]===c&&D.hp[z.start]===D.hp[i]&&D.size[z.start]===(c?size:0)));
 const lim=Math.max(...A.map(z=>z.peak))*1.04;
 $('compare').innerHTML='<p>'+D.hp[i]+' hp · 결함 크기 '+f(size,3)+' inch. 아래 네 파형에 같은 세로축을 썼다. 각 파일의 처음 200 ms를 나타내며 표의 수치는 파일 전체 기준이다.</p>'+
 '<div class="sg-grid">'+A.map((z,j)=>'<div>'+tag(j)+wave(decode(rows[z.start][0]).slice(0,2400),colors[j],null,lim,164)+'</div>').join('')+'</div>'+
 table(['상태','파일 길이(점)','RMS(g)','절대 최댓값(g)'],A.map((z,j)=>[tag(j),z.n.toLocaleString(),f(z.rms,3),f(z.peak)]),D.y[i])+
 '<p>이 조건에서 파일 전체 RMS는 '+tag(A.findIndex(z=>z.rms===Math.max(...A.map(m=>m.rms))))+'에서 가장 크다. 부하나 결함 크기를 바꿔 순서가 유지되는지 확인하자.</p><p class="muted">P1의 계산 조건은 모든 파일에서 12 kHz다. 정상 파일의 원취득 표본화율은 별도 확인이 필요하다. 외륜은 6시 방향(OR@6)이다.</p>';
}
function p2(file,idx,x){
 const bp=decode(rows[i][1]),env=decode(rows[i][2]),fr=hz(3),fc=hz(target);
 const spec=full?file.spec:segspec(),step=full?file.step:12000/2048;
 const [pk,amp]=band(spec,step,fc);
 $('spectral').hidden=mode!==3;
 root.querySelectorAll('[data-stage]').forEach(el=>el.setAttribute('aria-pressed',Number(el.dataset.stage)===mode));
 $('plot').innerHTML=mode===3?spectralChart(spec,step,fc,600,true)+stats([['이론선 '+codes[target],f(fc)+' Hz'],['±6 Hz 내 최대점',f(pk)+' Hz'],['주파수 간격',f(step,3)+' Hz']]):wave(mode?bp:x.slice(0,600),'#0072b2',mode===2?env:null);
 $('read').innerHTML='<p class="note">'+[
 '선택 구간의 처음 50 ms다. 베어링 결함으로 생긴 충격이 기계 구조를 울리면 짧은 진동이 겹친다. 먼저 고주파 진동을 따로 보자.',
 '파란 선은 2~4 kHz 대역만 남긴 진동이다. P1은 Butterworth 필터의 차수 인수로 4를 주고 앞뒤 방향으로 적용한다.',
 '주황 선은 필터링된 신호에 힐베르트 변환을 적용해 얻은 해석 신호의 크기다. 이 포락선에서 진폭의 반복 주기를 읽는다.',
 (full?'파일 전체를 8등분해 평균했다. 같은 파일 안에서 구간을 바꿔도 이 그림은 유지된다. 구간별 차이는 대상 메뉴를 바꿔 확인하자.':'선택한 4,096점을 두 구간으로 나누어 진폭 스펙트럼을 평균했다.')+' 주황 점선은 '+codes[target]+'의 1~3배 이론선이다. 주황 점은 기본선 ±6 Hz에서 가장 큰 관측값이다.'+
 (D.y[i]===0?' 정상에도 비교 목적으로 이론선을 그렸다.':'')
 ][mode]+'</p>';
 $('calc').innerHTML='<p>'+rpms[D.hp[i]]+' rpm ÷ 60 = <b>'+f(fr,3)+' Hz</b>. 축이 1초에 도는 횟수에 베어링별 계수를 곱한다. P1의 6205-2RS 계수와 명칭을 적용했다.</p>'+
 table(['성분','계수','기본선(Hz)','2배(Hz)','3배(Hz)'],codes.slice(0,3).map((v,k)=>[part[k]+' '+v,orders[k],f(hz(k)),f(hz(k)*2),f(hz(k)*3)]),target)+
 '<p>예상 충격 간격은 주파수의 역수다. '+codes[target]+'의 경우 1,000 ÷ '+f(fc)+' ≈ <b>'+f(1000/fc)+' ms</b>다. 부하를 바꾸면 회전수와 표시선이 함께 움직인다.</p>';
 $('compare').innerHTML='<p>아래 표는 '+(full?'파일 전체':'선택 구간')+'에서 각 이론선 ±6 Hz 안의 최댓값을 찾은 결과다. 주변에 큰 다른 성분이 있으면 그 성분을 고를 수 있다.</p>'+
 table(['기준','이론(Hz)','관측(Hz)','진폭(g)'],codes.slice(0,3).map((v,k)=>{const [a,b]=band(spec,step,hz(k));return [v,f(hz(k)),f(a),f(b,5)]}),target)+
 '<p>현재 '+codes[target]+' 주변 최대 진폭은 '+f(amp,5)+' g다. 해당 주파수에 점이 있다는 이유만으로 고장을 확정할 수 없다. 0 hp·0.021 inch 볼 결함의 전체 파일을 보면 BSF 근처보다 강한 성분도 관찰된다.</p>'+
 '<p class="muted">각 소구간에서 포락선 평균을 빼고 Hann 창을 곱한다. 실수 FFT 진폭에 4를 곱하고 소구간 길이로 나눈 후 평균한다. 그래프는 5~600 Hz, 특성 분모는 5~800 Hz를 이용한다.</p>';
}
const avg=(c,k)=>{let sum=0,n=0;D.x.forEach((v,r)=>{if(D.y[r]===c){sum+=v[k];n++}});return sum/n};
function scatter(){
 const [u,v]=axes,X=D.x.map(a=>a[u]),Y=D.x.map(a=>a[v]);
 const x1=Math.min(0,...X),x2=Math.max(...X)*1.06,y1=Math.min(0,...Y),y2=Math.max(...Y)*1.08;
 const {html,sx,sy}=svgFrame('두 특성의 상태별 분포',x2,y1,y2,featNames[u]+featUnit(u),featNames[v]+featUnit(v),x1,350);
 let s=html;
 const marker=['M-3,0a3,3 0 1,0 6,0a3,3 0 1,0 -6,0','M-3,-3h6v6h-6Z','M0,-4L3.5,3H-3.5Z','M0,-4L4,0L0,4L-4,0Z'];
 D.x.forEach((a,j)=>{const c=D.y[j];s+='<path data-row="'+j+'" d="'+marker[c]+'" transform="translate('+f(sx(a[u]))+' '+f(sy(a[v]))+')" opacity=".64" fill="'+colors[c]+'"><title>'+j+'번 · '+D.labels[c]+' · '+f(a[u],3)+' / '+f(a[v],3)+'</title></path>'});
 let x=sx(X[i]),y=sy(Y[i]);
 return s+'<circle cx="'+x+'" cy="'+y+'" r="8" stroke="#1d2733" fill="none" stroke-width="2.5" pointer-events="none"/></svg>';
}
function boxplots(k){
 const w=Math.max(320,Math.min(920,window.innerWidth-80)),z=D.x.map(a=>a[k]),min=Math.min(...z),max=Math.max(...z);
 const px=x=>54+(x-min)/(max-min)*(w-74);
 let s='<h3>'+featNames[k]+'의 상태별 분포</h3><svg class="sg-chart" viewBox="0 0 '+w+' 204" role="img" aria-label="'+featNames[k]+' 상태별 상자그림">';
 for(let j=0;j<=4;j++){
  const v=min+j/4*(max-min),p=px(v);
  s+='<path d="M'+p+' 2V156" stroke="#e7edf1"/><text x="'+p+'" y="174" text-anchor="middle">'+f(v,2)+'</text>'
 }
 D.labels.forEach((label,c)=>{
  const list=z.filter((v,j)=>D.y[j]===c).sort((a,b)=>a-b),q=p=>{let t=p*(list.length-1),a=Math.floor(t);return list[a]+(t-a)*(list[a+1]-list[a])};
  const a=q(.25),b=q(.75),m=q(.5),r=1.5*(b-a),lo=list.find(v=>v>=a-r),hi=[...list].reverse().find(v=>v<=b+r);
  const col=colors[c],y=20+39*c;
  s+='<g stroke="'+col+'" fill="'+col+'"><title>'+label+' · 중앙값 '+f(m,3)+'</title><text y="'+(y+5)+'" x="4" stroke="none">'+label+'</text>'+
  '<path d="M'+px(lo)+' '+y+'H'+px(hi)+'M'+px(lo)+' '+(y-6)+'v12M'+px(hi)+' '+(y-6)+'v12"/>'+
  '<rect x="'+px(a)+'" y="'+(y-10)+'" width="'+(px(b)-px(a))+'" height="20" fill-opacity=".25"/>'+
  '<path d="M'+px(m)+' '+(y-10)+'v20" stroke-width="3"/>'+
  list.filter(v=>v<lo||v>hi).map(v=>'<circle r="2" cx="'+px(v)+'" cy="'+y+'" opacity=".5"/>').join('')+'</g>';
  if(c===D.y[i])s+='<circle cx="'+px(z[i])+'" cy="'+y+'" r="6" stroke="#1d2733" stroke-width="2" fill="none"/>';
 });
 return s+'<text x="'+w/2+'" y="199" text-anchor="middle">'+featNames[k]+featUnit(k)+'</text></svg>'+
 '<p class="muted">가로축을 바꾸면 상자그림도 바뀐다. 상자는 가운데 50%, 굵은 선은 중앙값이다. 수염은 상자 폭의 1.5배 이내 자료까지 뻗고 그 바깥의 점은 따로 표시한다. 검은 원은 선택 구간이다.</p>';
}
function p3(file,idx,x){
 const a=D.x[i],center=hz(feature-5),[peak,amp]=band(segspec(),12000/2048,center);
 $('plot').innerHTML=wave(x,colors[D.y[i]],null,null,182);
 $('read').innerHTML=table(['특성','계산 의미','현재 값','같은 상태 평균'],featNames.map((name,k)=>[name+featUnit(k),keys[k],f(a[k],3),f(avg(D.y[i],k),3)]),feature)+
 '<p class="note">Peak ÷ RMS = '+f(a[4],4)+' ÷ '+f(a[0],4)+' ≈ <b>'+f(a[2],2)+'</b>가 Crest다. 큰 충격이 드물게 튀면 이 비율이 커질 수 있다. 첨도는 중심 4차 모멘트를 표준편차의 4제곱으로 나눈 값이며 3을 빼지 않았다.</p>';
 $('calc').innerHTML=spectralChart(segspec(),12000/2048,center,800,false)+
 '<p>'+featNames[feature]+' 이론선 '+f(center)+' Hz의 ±6 Hz 안에서 최대점은 '+f(peak)+' Hz다. 주황 점의 진폭을 5~800 Hz 사이 진폭의 합으로 나눈다.</p>'+
 '<div class="note sg-num">100 × '+f(amp,6)+' ÷ '+f(denom(),6)+' ≈ <b>'+f(a[feature],3)+'%</b></div>'+
 '<p>2,048점씩 두 번 계산하므로 주파수 간격은 5.86 Hz다. 분자는 대역 안에서 가장 큰 한 점이다. 분모는 진폭의 합이므로 제곱값을 더하는 에너지 비율과 다르다.</p>';
 const [u,v]=axes;
 $('compare').innerHTML='<div class="ctl">'+D.labels.map((_,k)=>tag(k)).join('')+' <b>◎ 선택한 '+i+'번</b></div>'+scatter()+
 '<p class="muted">모든 구간을 표시했다. 점을 눌러 위의 파형과 특성값을 바꿀 수 있다.</p>'+
 boxplots(u)+table(['상태',featNames[u]+' 평균'+featUnit(u),featNames[v]+' 평균'+featUnit(v)],D.labels.map((_,c)=>[tag(c),f(avg(c,u),3),f(avg(c,v),3)]))+
 '<p>평균 BPFI는 내륜, 평균 BPFO는 외륜에서 가장 크다. 하지만 평균 BSF는 외륜 1.513%, 볼 1.366%다. 한 특성만으로 모든 상태를 구분하기 어려워 여러 특성을 함께 사용한다.</p>';
}
function draw(){
 const file=getFile(),j=i-file.start;
 $('load').value=D.hp[i];$('state').value=D.y[i];$('size').value=Math.round(D.size[i]*1000/7);
 $('size').disabled=!D.y[i];$('size').options[0].disabled=!!D.y[i];
 $('slide').max=file.count;$('slide').value=j+1;$('pos').textContent=(j+1)+' / '+file.count;
 $('pre').disabled=!j;$('next').disabled=j===file.count-1;
 $('a').setAttribute('aria-pressed',i===1065);$('b').setAttribute('aria-pressed',i===1066);
 $('label').innerHTML=tag(D.y[i])+' · <b>'+i+'번 행</b> (0부터 셈) · '+file.name;
 const x=decode(rows[i][0]);
 if(page===1){$('span').value=[4096,2400,600].indexOf(span);p1(file,j,x)}
 if(page===2){$('target').value=target;$('extent').value=full?0:1;p2(file,j,x)}
 if(page===3){$('x').value=axes[0];$('y').value=axes[1];$('feature').value=feature-5;p3(file,j,x)}
 $('jump').innerHTML='<small>실측 신호 · P1 재계산 · 파형은 표시용으로 양자화, 수치는 원본 기준</small><a href="'+linkTo(page+1,i)+'">'+i+'번으로 '+['','포락선 보기','특성 보기','이상 점수 보기'][page]+' →</a>';
}
function move(row){
 i=row;prefs();draw()
}
for(const id of ['load','state','size'])$(id).onchange=()=>{
 const h=+$('load').value,c=+$('state').value,sz=c?(+$('size').value||3)*7:0;
 const file=files.find(z=>D.hp[z.start]===h&&D.y[z.start]===c&&Math.round(D.size[z.start]*1000)===sz);
 move(file.start+Math.min(file.count-1,+$('slide').value-1));
};
$('slide').oninput=()=>{i=getFile().start+Number($('slide').value)-1;draw()};
$('pre').onclick=()=>{i--;draw()};$('next').onclick=()=>{i++;draw()};
$('a').onclick=()=>{full=false;move(1065)};$('b').onclick=()=>{full=false;move(1066)};
$('reset').onclick=()=>{full=true;span=4096;mode=3;axes=[5,6];move(initial)};
if(page===1)$('span').onchange=()=>{span=[4096,2400,600][+$('span').value];draw()};
if(page===2){
 if(q!==null)full=false;
 root.querySelectorAll('[data-stage]').forEach(el=>el.onclick=()=>{mode=Number(el.dataset.stage);draw()});
 $('target').onchange=()=>{target=Number($('target').value);draw()};
 $('extent').onchange=()=>{full=!Number($('extent').value);draw()};
}
if(page===3){
 $('feature').onchange=()=>{feature=5+Number($('feature').value);draw()};
 ['x','y'].forEach((id,k)=>$(id).onchange=()=>{const old=axes[k];axes[k]=Number($(id).value);if(axes[0]===axes[1])axes[1-k]=old;draw()});
 $('pair').onclick=()=>{axes=[0,1];draw()};
 $('compare').onclick=e=>{const p=e.target.closest('[data-row]');if(p)move(+p.dataset.row)};
}
draw();
})();
