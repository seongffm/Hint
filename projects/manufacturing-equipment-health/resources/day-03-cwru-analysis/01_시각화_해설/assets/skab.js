(()=>{
'use strict';
const $=id=>document.getElementById('sk-'+id), F=(v,d=2)=>v.toFixed(d);
const {z,est,rn,s,raw,names,sensors,th,lab}=SK, train=343, last=1147;
const words=['가속도 1','가속도 2','전류','압력','온도','열전대','전압','유량'], labels=sensors.map(v=>words[names.indexOf(v)]);
const mean=a=>a.reduce((sum,x)=>sum+x,0)/a.length;
const dev=sensors.map((v,k)=>mean(rn.filter((a,j)=>lab[j]).map(a=>Math.abs(a[k]))));
const sd=sensors.map((v,k)=>{const a=z.slice(0,train).map((r,j)=>r[k]-est[j][k]),m=mean(a);return Math.sqrt(mean(a.map(v=>(v-m)**2)))});
let t=s.indexOf(Math.max(...s)),selected=5,threshold=th,zoom=true;
const blue='#0072b2',orange='#bd4b00',green='#00805c',purple='#8a4f9e';
const opts=a=>a.map((v,k)=>'<option value="'+k+'">'+v+'</option>').join('');
const stats=a=>'<div class="stats">'+a.map(([k,v])=>'<div><small>'+k+'</small><strong>'+v+'</strong></div>').join('')+'</div>';
function chart(series,title,lo=0,hi=last,line=null,now=t){
 const w=Math.max(320,Math.min(950,window.innerWidth-70)),h=196,L=56,R=w-21,T=22,B=153;
 const values=series.flatMap(([v])=>v.slice(lo,hi+1)),min=Math.min(...values),max=Math.max(...values,line??-Infinity),pad=(max-min)*.12||.01;
 const x=j=>L+(R-L)*(j-lo)/(hi-lo),y=v=>B-(B-T)*(v-min+pad)/(max-min+2*pad);
 let html='<svg viewBox="0 0 '+w+' '+h+'" width="100%" role="img" aria-label="'+title+'" data-lo="'+lo+'" data-hi="'+hi+'" style="cursor:crosshair;font-size:13px;fill:#40566c"><text x="4" y="15">'+title+'</text>';
 for(const [a,b,c] of [[0,342,'#e2f0fa'],[573,976,'#ffebdf']]){
 if(a<=hi&&b>=lo)html+='<rect x="'+x(Math.max(a,lo))+'" y="'+T+'" width="'+(x(Math.min(hi,b))-x(Math.max(lo,a)))+'" height="'+(B-T)+'" fill="'+c+'"/>';
 }
 for(let j=0;j<=3;j++){
 const yy=min+(max-min)*j/3,py=y(yy),idx=Math.round(lo+(hi-lo)*j/3);
 html+='<path d="M'+L+' '+py+'H'+R+'" stroke="#d9e4ed"/><text x="'+(L-6)+'" y="'+(py+4)+'" text-anchor="end">'+F(yy,max-min<.1?4:2)+'</text><text x="'+x(idx)+'" y="'+(B+18)+'" text-anchor="middle">'+idx+'</text>';
 }
 html+='<text x="'+(w/2)+'" y="193" text-anchor="middle">시점 번호 (1초 간격)</text>';
 for(const [arr,color,dash] of series){
 let d='';for(let j=lo;j<=hi;j++)d+=(j===lo?'M':'L')+F(x(j))+' '+F(y(arr[j]));
 html+='<path d="'+d+'" stroke="'+color+'" stroke-width="'+(hi-lo>200?1.15:1.9)+'" fill="none" stroke-linejoin="round" '+(dash?'stroke-dasharray="6 3"':'')+'/>';
 }
 if(line!==null)html+='<path d="M'+L+' '+y(line)+'H'+R+'" stroke="'+orange+'" stroke-width="2" stroke-dasharray="6 4"/><text x="'+R+'" y="15" text-anchor="end" fill="'+orange+'">임계치 '+F(line)+'</text>';
 if(now!==null){
 html+='<path d="M'+x(now)+' '+T+'V'+B+'" stroke="#253343" stroke-width="1.4"/>';
 series.forEach(([a,col])=>{html+='<circle cx="'+x(now)+'" cy="'+y(a[now])+'" r="4.5" stroke="white" stroke-width="1.5" fill="'+col+'"/>'});
 }
 return html+'</svg>';
}
document.getElementById('lesson').innerHTML=`
<section class="card try" id="sk-first">
<span class="badge">P4 · SKAB valve1/3.csv · 실측 자료 재계산</span>
<h2>직접 해보기 · 경보가 울릴 때 어떤 센서가 달라졌을까?</h2>
<p>수처리 설비의 1,148개 시점을 순서대로 놓았다. 연파랑은 정상 학습 구간, 연주황은 실제 이상 구간이다. 검은 세로선은 선택한 시점이다.</p>
<div class="ctl"><button id="sk-healthy">정상 예시</button><button id="sk-firstbad">이상 시작</button><button id="sk-max">최대 점수</button><button id="sk-fn">미검출 예시</button><button id="sk-fp">오경보 예시</button><button id="sk-reset">원 실습 설정으로 복원</button></div>
<div id="sk-overview"></div>
<div class="ctl"><label>시점 <input id="sk-time" type="range" min="0" max="1147" value="709" style="width:min(400px,60vw)"></label><button id="sk-prev" aria-label="이전 시점">−</button><button id="sk-next" aria-label="다음 시점">+</button><b id="sk-clock"></b></div>
<p class="muted">그래프를 클릭하거나 시점을 옮겨 보자. 아래 그래프도 같은 시점을 가리킨다.</p>
<div id="sk-values" aria-live="polite"></div>
<div class="ctl"><label>감시 센서 <select id="sk-channel">${opts(labels)}</select></label><button id="sk-zoom">선택 시점 전후 확대</button></div>
<div id="sk-graphs"></div>
<div id="sk-text" class="note"></div>
</section>
<section class="card">
<h2>작은 숫자 예제 · 여섯 잔차가 점수 하나가 되는 과정</h2>
<p>센서마다 정상일 때도 흔들리는 폭이 다르다. 각 센서의 관측값에서 재구성값을 빼고, 학습 구간의 잔차 표준편차로 나눈다. 그 결과가 몇 σ만큼 벗어났는지를 나타낸다.</p>
<div id="sk-detail"></div>
<details><summary>정상일 때의 값은 어떻게 재구성할까?</summary>
<p>최초 이상은 573번이다. 그 앞 구간의 60%인 343개 시점으로 평균과 표준편차를 구해 센서별로 표준화했다. 각 센서의 최솟값과 최댓값이 나온 시점을 먼저 넣고 나머지는 시드 0으로 뽑아 대표 상태 100개를 기억했다.</p>
<p>기억 행렬 D는 100행 6열이다. 두 상태의 거리 d에 대해 exp(−d² / (2 × 1.2²))로 유사도를 구한다. 대표 상태끼리 계산한 유사도 행렬의 대각선에 10⁻⁶을 더한 뒤 역행렬을 구한다. 여기에 대표 상태와 현재 관측의 유사도 벡터를 곱하고 가중치 합을 1로 맞춘다. 이 가중치로 기억한 상태들을 결합한 값이 재구성값이다.</p>
</details></section>
<section class="card try">
<h2>직접 해보기 · 임계치와 놓친 이상 시점</h2>
<p>학습 점수의 99.7백분위수가 원 실습의 기준이다. 임계치를 낮추면 약한 변화도 경보를 낸다. 실제 정상 구간에서는 어떤 일이 일어날까?</p>
<div class="ctl"><label>판정 임계치 <input type="range" min="0" max="9" step="any" id="sk-th"></label><b id="sk-thv"></b><button id="sk-baseline">99.7백분위수 복원</button></div>
<div id="sk-performance"></div>
<p class="muted">임계치 조작은 사전 계산한 점수의 판정만 바꾼다. 343~1,147번 평가 시점의 순위가 유지되므로 ROC AUC는 0.880으로 같다. 이 수치는 연속 이상 사건의 검출 건수나 첫 경보까지의 지연 시간을 나타내지 않는다.</p>
</section>
<section class="card">
<h2>한눈에 비교 · 이상 구간에서 가장 크게 벗어난 센서</h2>
<div id="sk-order"></div>
<p>실제로 이상인 404시점의 평균 절대 잔차를 비교했다. 유량은 먼저 살펴볼 변수다. 이 순위만으로 유량계 고장이나 밸브 이상의 원인을 확정할 수 없다.</p>
<h3>원신호 8개 중 두 센서를 제외한 이유</h3>
<div class="ctl"><label>원신호 <select id="sk-raw">${opts(words)}</select></label></div>
<div id="sk-source"></div>
<p class="note">P4는 예열 추세를 피하려고 온도와 열전대를 제외했다. 하지만 이 파일의 처음과 마지막 50점 평균은 각각 71.50 → 71.28, 25.53 → 25.44다. 두 센서 모두 계속 상승했다는 설명은 이 파형에서 확인되지 않는다. 제외 효과를 평가하려면 8개와 6개 입력을 같은 조건에서 다시 비교해야 한다.</p>
</section>`;
function results(){
 const cnt=[0,0,0,0];
 for(let j=train;j<=last;j++)cnt[lab[j]*2+Number(s[j]>threshold)]++;
 const [tn,fp,fn,tp]=cnt;
 $('thv').textContent=F(threshold,3);
 $('performance').innerHTML=stats([['검출률',F(100*tp/(tp+fn),1)+'%'],['오경보율',F(100*fp/(fp+tn),1)+'%'],['정밀도',tp+fp?F(100*tp/(tp+fp),1)+'%':'계산 불가'],['F1',F(2*tp/(2*tp+fp+fn),3)]])+
 '<div class="scroll"><table><thead><tr><th>실제 상태</th><th>정상 판정</th><th>이상 판정</th><th>합계</th></tr></thead><tbody><tr><th>정상</th><td>'+tn+'</td><td class="warn">'+fp+' 오경보</td><td>401</td></tr><tr><th>이상</th><td class="warn">'+fn+' 미검출</td><td>'+tp+'</td><td>404</td></tr></tbody></table></div>'+
 '<p class="note">'+(threshold===th?'원 실습에서는 경보 199개 중 196개가 실제 이상이었다. 그러나 이상 404개 중 208개는 놓쳤다. 정밀도가 높아도 재현율은 낮을 수 있다.':'변경한 판정 기준에서 정상 401개 중 '+fp+'개에 잘못 경보를 내고, 이상 404개 중 '+fn+'개를 놓쳤다.')+'</p>';
 $('fp').disabled=!fp;$('fn').disabled=!fn;$('healthy').disabled=!tn;
}
function draw(){
 $('time').value=t;$('clock').textContent=t+'번';$('prev').disabled=t===0;$('next').disabled=t===last;
 $('channel').value=selected;$('zoom').setAttribute('aria-pressed',zoom);
 $('overview').innerHTML=chart([[s,blue]],'전체 이상 점수',0,last,threshold);
 const flag=s[t]>threshold,k=selected;
 const verdict=t<train?'학습 구간':lab[t]?(flag?'검출':'미검출'):(flag?'오경보':'정상 판정');
 $('values').innerHTML=stats([['실제 상태',lab[t]?'이상':'정상'],['점수',F(s[t],3)],['임계치',F(threshold,3)],['평가 결과',verdict]]);
 const lo=zoom?Math.max(0,t-45):0,hi=zoom?Math.min(last,t+45):last;
 $('graphs').innerHTML='<b style="color:'+blue+'">━ 관측값</b>　<b style="color:'+orange+'">┅ 재구성값</b>　<small>'+sensors[k]+'</small>'+
 chart([[z.map(a=>a[k]),blue],[est.map(a=>a[k]),orange,true]],labels[k]+' · 표준화 값',lo,hi)+
 chart([[rn.map(a=>a[k]),green]],'정규화 잔차 (σ)',lo,hi);
 const mx=rn[t].map(Math.abs),lead=mx.indexOf(Math.max(...mx));
 $('text').innerHTML=t+'번의 '+labels[k]+' 관측값은 '+F(z[t][k],3)+', 재구성값은 '+F(est[t][k],3)+'이다. 현재 절대 잔차가 가장 큰 센서는 <b>'+labels[lead]+' ('+F(rn[t][lead])+'σ)</b>다. '+(t<train?'이 시점은 정상 기준을 만드는 데 사용해 성능 평가에서 제외한다.':'센서를 바꿔도 전체 점수는 여섯 센서를 함께 쓰므로 그대로다.');
 $('detail').innerHTML='<p><b>'+t+'번 · '+labels[k]+'</b>　('+F(z[t][k],3)+' − '+F(est[t][k],3)+') ÷ '+F(sd[k],4)+' ≈ <b>'+F(rn[t][k])+'σ</b></p>'+
 '<div class="scroll"><table><thead><tr><th>센서</th><th>관측</th><th>재구성</th><th>정규화 잔차</th><th>잔차 제곱</th></tr></thead><tbody>'+
 labels.map((v,j)=>'<tr'+(k===j?' style="background:#e8f3fb"':'')+'><td>'+v+'</td><td>'+F(z[t][j])+'</td><td>'+F(est[t][j])+'</td><td>'+F(rn[t][j])+'σ</td><td>'+F(rn[t][j]**2)+'</td></tr>').join('')+'</tbody></table></div><p class="note">전체 점수 = √('+F(rn[t].reduce((a,b)=>a+b*b,0),4)+' ÷ 6) ≈ <b>'+F(s[t],3)+'</b>. 임계치 '+F(threshold,3)+'을 '+(flag?'초과해 경보를 낸다.':'넘지 않아 경보를 내지 않는다.')+' 표에는 반올림한 값을 표시했다.</p>';
}
function source(){
 const j=Number($('raw').value),a=raw.map(v=>v[j]),d=j<2?5:2;
 $('source').innerHTML=chart([[a,purple]],names[j]+' · 원신호',0,last,null,null)+
 '<p>'+words[j]+'의 처음 50점 평균은 '+F(mean(a.slice(0,50)),d)+', 마지막 50점 평균은 '+F(mean(a.slice(-50)),d)+'이다. '+(sensors.includes(names[j])?'이 센서는 감시에 포함했다.':'이 센서는 감시에서 제외했다.')+'</p>';
}
$('order').innerHTML=[...dev.keys()].sort((a,b)=>dev[b]-dev[a]).map(k=>'<div style="margin:10px 0"><div class="flexlabel"><span>'+labels[k]+' · '+sensors[k]+'</span><b>'+F(dev[k])+'σ</b></div><span class="bar"><i style="width:'+100*dev[k]/Math.max(...dev)+'%;background:'+(k===5?orange:blue)+'"></i></span></div>').join('');
function changeThreshold(v){threshold=v;$('th').value=v;results();draw()}
function jump(j){if(j>=0&&j<=last){t=j;draw()}}
$('max').onclick=()=>jump(s.indexOf(Math.max(...s)));
$('firstbad').onclick=()=>jump(lab.indexOf(1));
$('healthy').onclick=()=>jump(s.findIndex((v,j)=>j>=train&&!lab[j]&&v<=threshold));
$('fn').onclick=()=>jump(s.findIndex((v,j)=>j>=train&&lab[j]&&v<=threshold));
$('fp').onclick=()=>jump(s.findIndex((v,j)=>j>=train&&!lab[j]&&v>threshold));
$('time').oninput=e=>jump(+e.target.value);
$('prev').onclick=()=>jump(t-1);$('next').onclick=()=>jump(t+1);
$('zoom').onclick=()=>{zoom=!zoom;draw()};
$('channel').onchange=e=>{selected=+e.target.value;draw()};
$('raw').onchange=source;
$('first').onclick=e=>{
 const svg=e.target.closest('svg[data-lo]');if(!svg)return;
 const p=svg.createSVGPoint();p.x=e.clientX;p.y=e.clientY;
 const xx=p.matrixTransform(svg.getScreenCTM().inverse()).x;
 const lo=+svg.dataset.lo,hi=+svg.dataset.hi;
 jump(Math.round(lo+Math.max(0,Math.min(1,(xx-56)/(svg.viewBox.baseVal.width-77)))*(hi-lo)));
};
$('th').oninput=e=>changeThreshold(+e.target.value);
$('baseline').onclick=()=>changeThreshold(th);
$('reset').onclick=()=>{t=s.indexOf(Math.max(...s));selected=5;zoom=true;$('raw').value=4;source();changeThreshold(th)};
$('reset').onclick();
})();
