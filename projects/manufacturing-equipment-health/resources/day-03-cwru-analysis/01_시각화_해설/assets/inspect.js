(()=>{
const $=s=>document.getElementById(s), rows=D.y.map((_,i)=>i),fault=rows.filter(i=>D.y[i]),ev=D.hold.concat(fault),s=D.scores[0],req=Number(new URLSearchParams(location.search).get('row')??1066),init=rows.includes(req)?req:1066,lab=D.labels,blue='#0072B2',orange='#D55E00',pct=(n,d)=>d?(n*100/d).toFixed(1)+'%':'—';
const th=(sc,p=99.7)=>{const a=D.fit.map(i=>sc[i]).sort((x,y)=>x-y),k=p*(a.length-1)/100,j=Math.floor(k);return a[j]+(k-j)*(a[Math.ceil(k)]-a[j])};
function stats(a){return '<div class="stats">'+a.map(([k,v])=>'<div><small>'+k+'</small><strong>'+v+'</strong></div>').join('')+'</div>'}
function table(head,arr){return '<div class="scroll"><table><thead><tr>'+head.split('|').map(k=>'<th>'+k+'</th>').join('')+'</tr></thead><tbody>'+arr.map(row=>'<tr>'+row.map(v=>'<td>'+v+'</td>').join('')+'</tr>').join('')+'</tbody></table></div>'}
function bar(v,k=blue){return '<span class="bar"><i style="background:'+k+';width:'+Math.min(100,Math.abs(v))+'%"></i></span>'}
function txt(x,y,t,c='#526579',a='middle'){return '<text x="'+x+'" y="'+y+'" text-anchor="'+a+'" fill="'+c+'" font-size="15">'+t+'</text>'}
function line(x,y,u,v,c='#d8e0e7',extra=''){return '<line x1="'+x+'" y1="'+y+'" x2="'+u+'" y2="'+v+'" stroke="'+c+'" '+extra+'/>'}
function svg(w,h,t,desc){return '<svg class="sChart" viewBox="0 0 '+w+' '+h+'" role="img" aria-label="'+desc+'">'+t+'</svg>'}
function links(i,targets){return '<div class="ctl">'+targets.map(([n,t])=>'<a class="btn" href="'+linkTo(n,i)+'">'+t+' ↗</a>').join('')+'</div>'}
function info(i){return i+'번 · 실제 '+lab[D.y[i]]+' · '+D.hp[i]+' hp'+(D.size[i]?' · '+D.size[i].toFixed(3)+' inch':'')}
function heat(cm,r,c,click=false,ratio=false){
 const labels=cm.length===2?['정상','고장']:lab
 return '<div class="scroll"><table class="heat"><thead><tr><th>실제 ↓<br>예측 →</th>'+labels.map(t=>'<th>'+t+'</th>').join('')+'</tr></thead><tbody>'+cm.map((a,i)=>'<tr><th>'+labels[i]+'</th>'+a.map((v,j)=>{let q=v/a.reduce((x,y)=>x+y,0),text=ratio?pct(v,a.reduce((x,y)=>x+y,0)):v,style='background:'+(i===j?'rgba(0,114,178,'+(0.06+0.88*q)+')':v?'#ffe3ca':'#f5f6f8')+';color:'+(i===j&&q>.55?'white':'#18344a');return click?'<td><button aria-label="실제 '+labels[i]+' 예측 '+labels[j]+' '+text+'" data-cell="'+i+j+'" aria-pressed="'+(r===i&&c===j)+'" style="'+style+'">'+text+'</button></td>':'<td style="'+style+'">'+text+'</td>'}).join('')+'</tr>').join('')+'</tbody></table></div>'
}
if(page===4){
const ps=[95,99,99.5,99.7,99.9,100],a=[...ev].sort((i,j)=>s[j]-s[i]);let x=0,y=0,pts='45,193 ';
for(const i of a){D.y[i]?y++:x++;pts+=(45+x/114*285)+','+(193-y/900*170)+' '}
$('lesson').innerHTML=`<section class="card try"><h2>직접 해보기 · 경보 기준 옮기기</h2><p>원래 특성 10개로 계산한 마할라노비스 거리입니다. 학습 정상의 백분위수를 선택하세요. 점수가 문턱을 <b>초과</b>할 때 경보를 냅니다.</p>
<div class="ctl" id="pButtons">${ps.map(p=>'<button data-p="'+p+'">'+p+'%</button>').join('')}<button id="restore">처음부터</button></div><div id="kpis" aria-live="polite"></div><div class="row"><div><h3>문턱 근처의 점수 분포</h3><div id="hist"></div><small>0~6 확대 · 0.2 간격 · 세로축은 구간 수<br><span style="color:#0072B2">■ 평가 정상</span>　<span style="color:#b24b00">■ 고장</span>　│ 임계치</small></div><div><h3>ROC 곡선 · AUC 0.997</h3><div id="roc"></div><small>주황 점은 현재 문턱에서 직접 센 비율입니다.</small></div></div><div id="why" class="note"></div></section>
<section class="card"><h2>한눈에 비교 · 어느 고장을 놓쳤을까?</h2><div class="row"><div id="types"></div><div id="matrix"></div></div><p class="muted">첫 표는 결함 크기(inch)와 유형별 검출 수입니다. 각 조합의 분모는 100개입니다. 두 번째 표는 평가 구간 1,014개를 모두 합한 혼동행렬입니다.</p><div id="miss"></div></section>
<section class="card"><h2>작은 숫자 예제 · 한 구간의 경보를 설명하는 특성</h2><div class="ctl"><label>구간 번호 <input id="sample" type="number" min="0" max="1183" value="${init}" style="width:95px"></label>${[1065,1066,384,1101,245].map(i=>'<button data-s="'+i+'">'+i+'번</button>').join('')}</div><div id="explain"></div></section>
<section class="card"><h2>정상 표본이 많아지면 무엇이 달라질까?</h2><p>정상에서 표본을 다시 뽑고 나머지 정상으로 오경보를 세는 실험을 크기마다 20회 반복했습니다. 아래 표는 99.7백분위수로 고정한 원 실습 결과입니다.</p>${table('학습 수|임계치 평균|표준편차|평균 오경보율',[[30,'2.97','0.38','10.3%'],[60,'3.41','0.42','3.0%'],[120,'3.71','0.42','1.6%'],[170,'3.92','0.25','0.5%']])}
<p>170개를 쓴 반복 평균 0.5%와 위 단일 분할의 5.3%는 표본 구성이 다릅니다. 한 번의 시험에서 정상 114개 중 하나만 틀려도 오경보율은 약 0.88%입니다.</p><details><summary>거리 계산과 원본 ROC 그림 읽기</summary><p>평균을 뺀 편차를 Δ로 두면 거리의 제곱은 ΔᵀΣ⁻¹Δ입니다. 학습 정상의 표본공분산에 평균 분산을 대각 원소로 갖는 행렬을 20% 섞어 역행렬 계산을 안정화했습니다. 각 축의 변동과 축 사이 관계를 함께 반영합니다.</p><p>원본 ROC 주석 99.2%는 곡선을 그릴 때 반환된 가장 가까운 임계치에서의 수치입니다. 이 화면은 선택한 문턱을 직접 적용하므로 기본값에서는 888/900인 98.7%가 표시됩니다.</p></details></section>`
let p=99.7
function render(){
 let t=th(s,p),fp=D.hold.filter(i=>s[i]>t).length,miss=fault.filter(i=>s[i]<=t),tp=900-miss.length;
 document.querySelectorAll('[data-p]').forEach(b=>b.setAttribute('aria-pressed',+b.dataset.p===p))
 $('kpis').innerHTML=stats([['임계치',t.toFixed(2)],['오경보 '+fp+'/114',pct(fp,114)],['검출 '+tp+'/900',pct(tp,900)],['미검출',miss.length+'개']])
 let bins=[D.hold,fault].map(arr=>Array.from({length:30},(_,j)=>arr.filter(i=>Math.floor(s[i]*5)===j).length)),max=Math.ceil(Math.max(...bins.flat())/4)*4,view=''
 for(let k=0;k<=4;k++){let h=215-k*42;view+=line(35,h,515,h)+txt(27,h+5,+(max*k/4).toFixed(1),'#526579','end')}
 bins.forEach((b,z)=>b.forEach((v,j)=>{let h=v/max*168;view+='<rect x="'+(36+16*j+z*7)+'" y="'+(215-h)+'" height="'+h+'" width="7" fill="'+(z?orange:blue)+'"><title>'+v+'개</title></rect>'}))
 for(let j=0;j<=6;j++)view+=txt(35+80*j,236,j)
 let u=35+80*t;view+=line(u,34,u,215,'#263642','stroke-width="2" stroke-dasharray="5 3"')+txt(u,23,'임계치 '+t.toFixed(2),'#173d57')
 $('hist').innerHTML=svg(540,250,view,'점수 히스토그램')+'<small>점수 6 이상인 고장 '+fault.filter(i=>s[i]>=6).length+'개는 오른쪽 범위 밖입니다.</small>'
 let roc=line(45,193,330,23,'#b2bec8','stroke-dasharray="5 4"')
 for(let j=0;j<=2;j++)roc+=line(45,193-j*85,330,193-j*85)+txt(35,198-j*85,j*50+'%','#526579','end')+txt(45+j*142.5,214,j*50+'%')
 roc+='<polyline points="'+pts+'" fill="none" stroke="'+blue+'" stroke-width="3"/><circle cx="'+(45+fp*285/114)+'" cy="'+(193-tp*170/900)+'" r="6" fill="'+orange+'"/>'+txt(186,238,'오경보율 →')+txt(125,14,'검출률 ↑')
 $('roc').innerHTML=svg(360,250,roc,'ROC와 선택한 임계치의 판정점')
 $('why').innerHTML='<b>'+p+'백분위수 선택</b>　'+(p===99.7?'평가 정상에서 6개를 잘못 경보했습니다. 99.9%를 눌러 오경보가 더 줄어드는지 살펴보세요.': '기본값과 비교해 오경보 '+(fp-6>0?'+':'')+(fp-6)+'개, 미검출 '+(miss.length-12>0?'+':'')+(miss.length-12)+'개입니다. 문턱을 넘나든 표본이 있어야 건수가 달라집니다.')
 $('types').innerHTML=table('유형|0.007|0.014|0.021|합계',[1,2,3].map(c=>[lab[c],...[.007,.014,.021].map(z=>100-miss.filter(i=>D.y[i]===c&&D.size[i]===z).length),300-miss.filter(i=>D.y[i]===c).length]))
 $('matrix').innerHTML=heat([[114-fp,fp],[900-tp,tp]])
 $('miss').innerHTML='<b>미검출 구간 살펴보기</b><div class="ctl">'+miss.map(i=>'<button data-s="'+i+'">'+i+'</button>').join('')+'</div>'
 detail()
}
function detail(){
 let i=+$('sample').value;if(!rows.includes(i))return
 let t=th(s,p),con=D.con[i];$('explain').innerHTML='<h3>'+info(i)+'</h3><p class="note">'+(D.fit.includes(i)?'학습 정상 · ':'평가 자료 · ')+'거리 <b>'+s[i].toFixed(3)+'</b> '+(s[i]>t?'&gt;':'≤')+' '+t.toFixed(3)+' → '+(s[i]>t?'이상':'정상')+' 판정</p><p>거리 제곱의 각 항을 전체로 나눈 기여율입니다. 절댓값이 큰 네 특성을 표시합니다. 공분산의 영향으로 일부 항은 음수가 될 수 있습니다.</p>'+D.names.map((n,j)=>[n,con[j]]).sort((a,b)=>Math.abs(b[1])-Math.abs(a[1])).slice(0,4).map(([n,v])=>'<div class="flexlabel"><b>'+n+'</b><span>'+v.toFixed(2)+'%</span></div>'+bar(v,v<0?orange:blue)).join('')+links(i,[[1,'원 파형'],[3,'특성 10개'],...(D.test.includes(i)?[[7,'진단 결과']]:[]),[8,'특성 공간']])
}
$('lesson').onclick=e=>{let d=e.target.dataset;if(d.p){p=+d.p;render()}if(d.s){$('sample').value=d.s;detail();$('sample').scrollIntoView({block:'center'})}}
$('restore').onclick=()=>{p=99.7;$('sample').value=1066;render()}
$('sample').onchange=()=>{if(!rows.includes(+$('sample').value))$('sample').value=1066;detail()};render()
}
if(page===7){
let mi=1,i=D.test.includes(init)?init:1066,r=D.y[i],c=D.models[mi].pred[i],ratio=false
$('lesson').innerHTML=`<section class="card try"><h2>직접 해보기 · 혼동행렬에서 구간 찾기</h2><p>행은 실제 상태, 열은 모델이 선택한 상태입니다. 주황색 칸을 눌러 어떤 구간에서 두 판단이 달라졌는지 확인하세요.</p>
<div class="ctl"><label>모델 <select id="model">${D.models.map((m,j)=>'<option value="'+j+'" '+(j===1?'selected':'')+'>'+m.name+'</option>').join('')}</select></label><button id="ratio" aria-pressed="false">행별 비율 보기</button><button id="resetcase">원 실습 설정으로 복원</button></div>
<div class="row"><div id="cm"></div><div id="totals"></div></div><div class="detail" id="cases"></div><div id="sampleinfo"></div></section>
<section class="card"><h2>작은 숫자 예제 · 같은 기록의 이웃한 두 구간</h2>
<p>두 행은 모두 3 hp · 0.014 inch 외륜 결함입니다. 아래 표는 선택한 모델과 관계없이 P2와 P5의 Random Forest(RF)를 대조합니다.</p>
${table('구간|P2 거리|이상탐지|RF 진단|실제 상태',[1065,1066].map(j=>['<button data-i="'+j+'">'+j+'번</button>',s[j].toFixed(3),s[j]>th(s)?'검출':'미검출',lab[D.models[1].pred[j]],'외륜']))}
<p class="note">1065번은 임계치 3.284에 못 미쳤지만 RF는 고장 부위를 맞혔습니다. 1066번은 경보가 울렸지만 RF는 볼로 분류했습니다. 두 실험은 독립적으로 수행했습니다.</p></section>
<section class="card"><h2>한눈에 비교 · 모델이 자주 활용한 특성</h2><p>각 모델의 전체 중요도 합을 100%로 맞췄습니다. 주파수 특성 중 BPFO·BPFI·BSF는 주황색으로 표시합니다.</p><div id="imps"></div><p class="muted">중요도는 전체 학습 결과의 요약입니다. 계산 방식이 모델별로 달라 순위와 반복적으로 등장하는 특성을 우선 비교합니다.</p></section>`
const sample=(idx)=>{let values=PV[idx],lim=Math.max(...values.map(Math.abs)),t=line(48,83,558,83)+txt(40,24,lim.toFixed(2),'#526579','end')+txt(40,88,'0','#526579','end')+txt(40,148,(-lim).toFixed(2),'#526579','end')
 for(let j=0;j<256;j++)t+=line(49+2*j,83-64*values[2*j]/lim,49+2*j,83-64*values[2*j+1]/lim,blue,'stroke-width="1.7"')
 for(let j=0;j<=3;j++)t+=txt(49+j*150,171,j*100)
 return svg(580,204,t+txt(300,198,'시간(ms)'),'선택한 구간의 가속도 최솟값과 최댓값')}
function render(){
 const model=D.models[mi],pr=model.pred,cm=lab.map((_,a)=>lab.map((_,b)=>D.test.filter(j=>D.y[j]===a&&pr[j]===b).length)),ok=D.test.filter(j=>D.y[j]===pr[j]).length
 $('cm').innerHTML=heat(cm,r,c,true,ratio)
 $('totals').innerHTML=stats([['정확도',(100*model.acc).toFixed(2)+'%'],['Macro F1',model.f1.toFixed(4)],['정답',ok+'개'],['오류',(356-ok)+'개']])+'<small>시험 356개 · 정상 86개와 내륜·외륜·볼 각 90개</small>'
 let list=D.test.filter(j=>D.y[j]===r&&pr[j]===c).sort((a,b)=>a-b)
 $('cases').innerHTML='<h3>실제 '+lab[r]+' → 예측 '+lab[c]+' · '+list.length+'개</h3>'+(list.length?'<div class="ctl"><label>시험 구간 <select id="pick">'+list.map(j=>'<option value="'+j+'" '+(j===i?'selected':'')+'>'+info(j)+'</option>').join('')+'</select></label></div>':'<p>이 조합으로 분류된 구간이 없습니다. 다른 칸을 선택하세요.</p>')
 if(list.length){
 if(!list.includes(i))i=list[0]
 $('pick').onchange=e=>{i=+e.target.value;render()}
 let avg=(k,a)=>{const ids=rows.filter(j=>D.y[j]===a);return ids.reduce((sum,j)=>sum+D.x[j][k],0)/ids.length}
 $('sampleinfo').innerHTML='<div class="row"><div><h3>'+i+'번 가속도(g)</h3>'+sample(i)+'<small>구간 4,096점 · 16점씩 묶어 최솟값과 최댓값 표시</small></div><div><h3>선택값과 상태별 평균</h3>'+table('특성|선택값|외륜|볼',[0,4,5,6,7].map(k=>[D.names[k]+(k>4?' %':' g'),D.x[i][k].toFixed(3),avg(k,2).toFixed(3),avg(k,3).toFixed(3)]))+'</div></div><p class="note"><b>'+model.name+'의 '+(r===c?'정분류':'오분류')+'</b>　'+(D.fit.includes(i)?'이 구간은 P2에서 정상 학습에 사용했습니다.':'P2의 거리 '+s[i].toFixed(3)+'은 임계치 '+th(s).toFixed(3)+(s[i]>th(s)?'보다 큽니다.':' 이하입니다.'))+(i===1066?' 이 구간의 BPFO는 외륜 전체 평균보다 작고 볼 평균과 가깝습니다. 다만 같은 크기의 외륜 결함 평균은 약 1.283%입니다.':'')+'</p>'+links(i,[[1,'파형'],[2,'포락선'],[3,'특성'],[4,'이상 점수'],[6,'트리 분기'],[8,'특성 공간']])
 }else $('sampleinfo').innerHTML=''
 $('imps').innerHTML=table('모델|1위|2위|3위',[1,4,5,6].map(j=>{let m=D.models[j];return [m.name,...m.imp.map((v,k)=>[k,v]).sort((a,b)=>b[1]-a[1]).slice(0,3).map(([k,v])=>D.names[k]+' '+(100*v).toFixed(2)+'%'+bar(100*v,k>=5&&k<=7?orange:blue))]}))
}
if(!D.test.includes(init))$('lesson').insertAdjacentHTML('afterbegin','<div class="note">'+init+'번은 P5의 학습 구간으로 시험 예측이 없습니다. 시험 사례인 1066번을 대신 표시합니다.</div>');function change(j){i=j;r=D.y[i];c=D.models[mi].pred[i];render()}
$('lesson').onclick=e=>{let d=e.target.dataset;if(d.cell){r=+d.cell[0];c=+d.cell[1];render()}if(d.i){mi=1;$('model').value='1';change(+d.i);$('cases').scrollIntoView({block:'start'})}}
$('model').onchange=e=>{mi=+e.target.value;change(i)}
$('ratio').onclick=()=>{ratio=!ratio;$('ratio').setAttribute('aria-pressed',ratio);$('ratio').innerText=ratio?'건수 보기':'행별 비율 보기';render()}
$('resetcase').onclick=()=>{mi=1;$('model').value='1';ratio=false;$('ratio').setAttribute('aria-pressed',false);$('ratio').innerText='행별 비율 보기';change(1066)}
render()
}
})()
