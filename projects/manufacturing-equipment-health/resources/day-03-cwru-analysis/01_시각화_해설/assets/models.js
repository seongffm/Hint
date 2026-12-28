(function(){
'use strict'
const M=window.CWRUModels,$=id=>document.getElementById(id),L=$('lesson')
let idx=Number(new URLSearchParams(location.search).get('row')??1066)
if(!Number.isInteger(idx)||!D.x[idx])idx=1066
const pct=(v,n=1)=>(100*v).toFixed(n)+'%',f=(v,n=3)=>Number(v).toFixed(n),
field=(id,lab,x,i=0)=>`<label>${lab} <select id="${id}">${x.map((t,j)=>`<option value="${j}" ${i===j?'selected':''}>${t}</option>`).join('')}</select></label>`,
stats=(...arr)=>`<div class="mstat">${arr.map(([a,b])=>`<div><small>${a}</small><strong>${b}</strong></div>`).join('')}</div>`,
table=(h,rs)=>`<div class="scroll"><table><thead><tr>${h.map(z=>`<th>${z}</th>`).join('')}</tr></thead><tbody>${rs.map(r=>`<tr>${r.map(c=>`<td>${c}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`,
bar=(v,c='#0072b2')=>`<span class="mbar"><i style="background:${c};width:${pct(v,2)}"></i></span>`,
pick=()=>`<label>행 번호 <input id="midx" type="number" min="0" max="1183" value="${idx}"></label><button id="mex">1066번 사례</button>`,
bind=fun=>{$('midx').onchange=e=>{idx=Math.max(0,Math.min(1183,Math.round(+e.target.value)));e.target.value=idx;fun()};$('mex').onclick=()=>{idx=1066;$('midx').value=idx;fun()}},
details=()=>`<b>${idx}번 · ${D.labels[D.y[idx]]}</b> · ${D.hp[idx]} hp · ${D.size[idx]===0?'결함 없음':f(D.size[idx])+' inch'}<br>RMS ${f(D.x[idx][0])} g · BPFO ${f(D.x[idx][5],2)}% · BPFI ${f(D.x[idx][6],2)}%`,
figure=()=>`<div><canvas id="mplot" width="1300" height="920" role="img" aria-label="선택한 조건의 세그먼트 분포"></canvas><div class="mlegend" id="mlegend"></div><div class="mread" id="mread" aria-live="polite"></div></div>`,
plot=(pts,xlab,ylab,fun,{lim,map,bg,sub=false,color=0,nonlin=false}={})=>{
 const can=$('mplot'),c=can.getContext('2d'),labels=[D.labels,[0,1,2,3].map(i=>i+' hp'),['정상','0.007 in','0.014 in','0.021 in']][color],p=D.colors
 let l,r,b,t
 if(lim)[l,r,b,t]=lim
 else{const x=pts.map(a=>a[0]),y=pts.map(a=>a[1]);l=Math.min(...x);r=Math.max(...x);b=Math.min(...y);t=Math.max(...y);const dx=(r-l)*.06,dy=(t-b)*.08;l-=dx;r+=dx;b-=dy;t+=dy}
 const w=564,h=390,u=63,v=12
 const X=x=>u+w*(x-l)/(r-l),Y=y=>v+h*(t-y)/(t-b)
 c.setTransform(2,0,0,2,0,0);c.clearRect(0,0,650,460)
 c.fillStyle='#fafcfe';c.fillRect(u,v,w,h)
 if(map){const cv=document.createElement('canvas');cv.width=300;cv.height=210;const ctx=cv.getContext('2d');let j=0
 for(let n of map){ctx.fillStyle=bg[n%4];let a=n>>2;while(a){const q=Math.min(a,300-j%300);ctx.fillRect(j%300,209-Math.floor(j/300),q,1);j+=q;a-=q}}
 c.imageSmoothingEnabled=false;c.drawImage(cv,u,v,w,h)}
 c.font='16px sans-serif';c.fillStyle='#425369';c.strokeStyle='#ccd9e2';c.strokeRect(u,v,w,h)
 for(let k=0;k<=4&&!nonlin;k++){let x=u+w*k/4,y=v+h-h*k/4;c.beginPath();c.moveTo(x,v);c.lineTo(x,v+h);c.moveTo(u,y);c.lineTo(u+w,y);c.stroke();c.textAlign='center';c.fillText(f(l+(r-l)*k/4,(r-l)<2?2:1),x,v+h+20);c.textAlign='right';c.fillText(f(b+(t-b)*k/4,1),u-6,y+5)}
 c.textAlign='center';c.font='bold 18px sans-serif';c.fillText(xlab,u+w/2,451);c.save();c.translate(16,v+h/2);c.rotate(-Math.PI/2);c.fillText(ylab,0,0);c.restore()
 const vis=[]
 pts.forEach(([x,y],i)=>{
 if((sub&&D.y[i]===3)||x<l||x>r||y<b||y>t)return
 const a=X(x),b0=Y(y),k=color===1?D.hp[i]:color===2?Math.round(D.size[i]*1000/7):D.y[i]
 vis.push([a,b0,i]);c.fillStyle=p[k];c.globalAlpha=.76;c.strokeStyle='#fff';c.lineWidth=.55;c.beginPath()
 if(k===0)c.arc(a,b0,3.65,0,Math.PI*2)
 if(k===1)c.rect(a-3.3,b0-3.3,6.6,6.6)
 if(k===2){c.moveTo(a,b0-4.2);c.lineTo(a+4,b0+3.4);c.lineTo(a-4,b0+3.4);c.closePath()}
 if(k===3){c.moveTo(a,b0-4.4);c.lineTo(a+4,b0);c.lineTo(a,b0+4.4);c.lineTo(a-4,b0);c.closePath()}
 c.fill();c.stroke()})
 c.globalAlpha=1
 const hit=vis.find(q=>q[2]===idx)
 if(hit){const [x,y]=hit;for(let [radius,col,width] of [[9,'#fff',6],[9,'#132336',2.8]]){c.strokeStyle=col;c.lineWidth=width;c.beginPath();c.arc(x,y,radius,0,2*Math.PI);c.stroke()}}
 $('mlegend').innerHTML=labels.slice(0,sub?3:4).map((s,k)=>`<span><i style="color:${p[k]}">${'●■▲◆'[k]}</i>${s}</span>`).join('')+(hit?'<span>◎ 선택한 행</span>':'')
 $('mread').innerHTML=details()+(hit?'':sub&&D.y[idx]===3?'<br>볼은 이 3분류 실험에서 제외됩니다.':'<br>선택한 행은 확대 범위 밖에 있습니다.')+`<br><a href="${linkTo(1,idx)}">원파형 보기</a> · <a href="${linkTo(7,idx)}">진단 결과 보기</a>`
 can.onclick=e=>{let rect=can.getBoundingClientRect(),x=650*(e.clientX-rect.left)/rect.width,y=460*(e.clientY-rect.top)/rect.height,min=22
 for(let [a,b,i] of vis){const d=Math.hypot(a-x,b-y);if(d<min){idx=i;min=d}}
 $('midx').value=idx;fun()}
}

if(page===5){
 const ranges=['기본 · ν 0.05 / γ 0.5','ν 0.01 / γ 0.3','ν 0.05 / γ 0.3','ν 0.05 / γ 2.0','ν 0.20 / γ 2.0'],ct=['0.01','0.05 · 기본','0.10','0.20']
 const titles=['마할라노비스','One-Class SVM','Isolation Forest']
 L.innerHTML=`<section class="card try mdl"><h2>직접 해보기 · 정상 영역이 얼마나 좁아질까?</h2>
 <p>첨도와 BPFO를 한 축씩 놓았습니다. 푸른 바탕이 정상 영역이고 연분홍 바탕이 이상 영역입니다. 점의 색은 실제 상태를 나타냅니다. 푸른 바탕에 들어간 고장 점을 찾아보세요.</p>
 <div class="ctl">${field('malg','모델',titles.slice(1))}<span id="moc">${field('mnu','경계 설정',ranges)}</span><span id="mif" hidden>${field('mct','contamination',ct,1)}</span>${field('mzoom','범위',['전체','정상 주변 확대'])}</div>
 <div class="row">${figure()}<div id="mres"></div></div>
 <div class="ctl">${pick()}<button id="mr">처음 설정</button></div>
 <p class="mfoot">그림의 점을 눌러 구간을 확인할 수 있습니다. 두 축은 log(1+x)를 적용하고 전체 자료로 표준화했습니다. 정상 170개로 학습한 모델의 결정함수 0을 기준으로 배경을 그렸습니다. 확대해도 오른쪽 수치는 전체 범위 기준입니다.</p></section>
 <section class="card mdl"><h2>한눈에 비교 · 10개 특성을 쓰면?</h2>
 <p>이제 주파수 5열만 로그 변환하고 학습 정상으로 10개 열의 표준화 기준을 정합니다. 각 모델에서 학습 정상 점수의 99.7백분위수를 구해 경보를 냅니다. 정상 114개와 고장 900개로 평가했습니다.</p>
 ${table(['모델','ROC AUC','임계치','오경보 / 114','검출 / 900','미검출'],[['마할라노비스','1.000','4.819725','4 (3.5%)','900 (100%)','0'],['One-Class SVM','1.000','0.000482','28 (24.6%)','900 (100%)','0'],['Isolation Forest','1.000','0.087385','0 (0%)','892 (99.1%)','8']])}
 <p class="note">세 모델 모두 평가 자료에서 모든 고장 점수가 정상 점수보다 높았습니다. 하지만 <b>학습 정상에서 정한 선</b>은 그 두 집단의 틈에 꼭 놓이지 않습니다. AUC는 점수 순서를, 오경보와 미검출은 선을 그은 뒤의 결과를 말합니다.</p>
 <h3>작은 숫자 예제 · 같은 한 구간의 세 가지 판정</h3><p id="msample"></p><div id="msct"></div>
 <p class="mfoot">각 모델은 점수 단위가 달라 자기 임계치와 비교합니다. OC-SVM과 IF는 결정함수에 음수를 곱해 값이 클수록 이상이 되도록 했습니다.</p></section>
 <section class="card mdl"><h2>어떤 실수가 더 큰 비용을 만들까?</h2><p>오경보 한 번의 비용을 1로 두고, 미검출 한 번이 몇 배 더 큰 손해인지 바꿔 보세요. 이 가정은 교육용이며 실제 비용은 설비마다 다릅니다.</p>
 <div class="ctl"><label>미검출 상대 비용 <input type="range" min="0" max="3" step=".25" id="mcost" value="1"> <output id="mcv"></output></label></div><div id="mcostres"></div>
 <p>IF의 미검출 8개는 0.007 inch 볼 5개와 0.014 inch 외륜 3개에 집중됐습니다. 전체 평균을 본 다음, 놓친 고장의 종류와 중요도를 따로 검토합니다.</p></section>`
 const go=()=>{
 let oc=+($('malg').value)===0,k=oc?+$('mnu').value:5+(+$('mct').value),m=M.ad[k],z=+$('mzoom').value
 $('moc').hidden=!oc;$('mif').hidden=oc
 plot(M.adpts,'첨도 · 로그 표준화','BPFO · 로그 표준화',go,{lim:M.adlims[z],map:m.maps[z],bg:['#d9eff9','#fbe3df']})
 $('mres').innerHTML=`<h3>${oc?'곡선으로 감싸는 정상 경계':'무작위 분할로 찾은 정상 경계'}</h3><p>${oc?'ν가 커지면 정상 중에서도 경계 밖으로 빠지는 점이 늘 수 있습니다. γ를 키우면 각 점이 영향을 미치는 범위가 좁아집니다.':'300개 트리에서 빠르게 홀로 분리되는 점에 높은 이상도를 줍니다. contamination을 높이면 더 많은 점을 이상으로 판정합니다.'}</p>${stats(['학습 정상 이탈률',pct(m.fp/170)],['고장 검출률',pct(m.tp/900)])}<div class="note">학습 정상 170개 중 <b>${m.fp}개</b>가 경계 밖에 있습니다. 고장 900개 중 <b>${m.tp}개</b>를 찾아내고 <b>${900-m.tp}개</b>를 놓쳤습니다.</div><p class="mfoot">학습 정상 이탈률은 아래 표의 별도 평가 정상 오경보율과 분모가 다릅니다.</p>`
 $('msample').textContent=`${idx}번 · 실제 ${D.labels[D.y[idx]]} · ${D.fit.includes(idx)?'학습 정상':'평가 자료'}`
 $('msct').innerHTML=table(['방법','점수','기준','판정'],titles.map((name,j)=>{
 const s=D.scores[j+1],a=D.fit.map(i=>s[i]).sort((a,b)=>a-b),q=.997*(a.length-1),th=a[Math.floor(q)]*(1-q%1)+a[Math.ceil(q)]*(q%1)
 return [name,f(s[idx],6),f(th,6),s[idx]>th?'이상':'정상']}))
 }
 for(const id of ['malg','mnu','mct','mzoom'])$(id).onchange=go
 const cost=()=>{let k=+$('mcost').value;$('mcv').textContent=k+'배';$('mcostres').innerHTML=table(['방법','상대 비용 계산','합계'],titles.map((s,i)=>{let a=[4,28,0][i],b=i===2?8:0;return [s,`${a} + ${b} × ${k}`,`${a+b*k}${a+b*k===Math.min(4,8*k)?' · 최소':''}`]}))}
 $('mcost').oninput=cost;cost()
 $('mr').onclick=()=>{$('malg').value=$('mnu').value=$('mzoom').value=0;$('mct').value=1;$('mex').click()}
 bind(go);go()
}
if(page===6){
 const names=['나무 · 깊이 1','나무 · 깊이 2','나무 · 깊이 4','나무 · 제한 없음','Random Forest','XGBoost','LightGBM']
 L.innerHTML=`<section class="card try mdl"><h2>직접 해보기 · 나무가 어떤 질문을 했을까?</h2>
 <p>10개 특성을 가지고 정상·내륜·외륜·볼을 고르는 나무입니다. 행 번호를 바꾸면 깊이 4인 실제 모델이 값을 어떤 순서로 비교했는지 볼 수 있습니다.</p>
 <div class="ctl">${pick()}<button id="mnormal">정상 예시</button><button id="minner">내륜 예시</button></div>
 <div class="row"><div id="mrule" class="mbranch"></div><div><h3>작은 숫자 예제 · 첫 질문</h3><p>학습 828개 중 RMS가 0.081 g 이하인 198개는 모두 정상이었습니다. 남은 630개에서 BPFI 2.54%를 기준으로 다시 나눴습니다.</p>
 <div id="mrf" class="note"></div><p class="mfoot">나무는 분기 후 각 집단에 한 종류의 상태가 더 많이 모이도록 지니 불순도를 줄입니다. 화면은 수치를 반올림하고 판정에는 원래 기준을 적용합니다.</p></div></div></section>
 <section class="card try mdl"><h2>경계를 그려 보기 · 깊이를 늘리면 늘 좋아질까?</h2>
 <p>이 그림에서는 볼 결함을 제외하고 BPFO와 BPFI만 씁니다. 푸른 배경은 정상, 연주황은 내륜, 연녹색은 외륜 예측입니다. 점은 실제 상태입니다.</p>
 <div class="ctl">${field('mdepth','모델과 깊이',names,2)}<button id="mr">처음 설정</button></div>
 <div class="row">${figure()}<div id="mres"></div></div>
 <p class="mfoot">점 하나를 누르면 위의 10특성 나무에서도 같은 행을 추적합니다. 2차원 예시는 전체 자료로 로그 변환한 두 축을 표준화한 뒤 세 유형만 남겼습니다. 학습 618개와 시험 266개로 별도 비교했습니다.</p></section>
 <section class="card mdl"><h2>한눈에 비교 · 10개 특성과 네 상태로 돌아오면?</h2>
 <p>여기서는 원래 특성 10개로 828개를 학습하고 356개로 시험했습니다. 모든 모델이 같은 시험 문제를 풀었습니다. 정렬 기준을 바꿔 점수와 학습 시간을 비교해 보세요.</p>
 <div class="ctl">${field('msort','정렬',['실습 순서','정확도 높은 순','학습 시간 짧은 순'])}</div><div id="msorted"></div>
 <p class="note"><b>RF와 LightGBM은 각각 352개 정답</b>으로 동률입니다. RF의 전체 자료 5겹 교차검증 정확도는 0.979 ± 0.016입니다. 시간은 원 실습에서 한 번 학습한 값으로 컴퓨터에 따라 달라집니다.</p>
 <div class="mgrid"><div><h3>여러 나무를 독립적으로 학습</h3><p>Random Forest는 표본을 복원추출하고 각 분기에서 후보 특성을 일부만 고릅니다. 서로 다른 300개 나무의 예측을 종합해 한 나무의 흔들림을 줄입니다.</p></div><div><h3>이전 예측의 약점을 차례로 보완</h3><p>AdaBoost는 틀린 표본의 가중치를 조정합니다. Gradient Boosting은 손실을 줄이는 방향으로 나무를 더합니다. XGBoost·LightGBM·CatBoost는 이 방식을 다르게 구현합니다.</p></div></div>
 </section>`
 const go=()=>{
 let n=0,a=''
 while(M.rules[n][0]>=0){
 const [j,th,left,right,,count]=M.rules[n],val=D.x[idx][j],u=j<5?' g':'%',ok=val<=th
 a+=`<div><b>${D.names[j]} ${f(val,5)}${u} ≤ ${f(th,5)}${u}?</b><br>${ok?'예 · 왼쪽':'아니요 · 오른쪽'}<span>이 분기의 학습 자료 ${count}개</span></div>`
 n=ok?left:right}
 const pred=M.rules[n][4],rf=D.models[1].pred[idx]
 $('mrule').innerHTML=a+`<div class="mout"><b>나무의 예측 · ${D.labels[pred]}</b> <span>실제 ${D.labels[D.y[idx]]}</span></div>`
 $('mrf').innerHTML=details()+`<br>이 행은 ${rf>=0?`시험 표본입니다. RF는 <b>${D.labels[rf]}</b>으로 판정했습니다.`:'학습에 쓰여 시험 점수에서 제외됩니다.'}`
 const k=+$('mdepth').value,m=M.trees[k]
 plot(M.trpts,'BPFO · 로그 표준화','BPFI · 로그 표준화',go,{lim:M.trlims,map:m.map,bg:['#d8edf9','#fbe2d6','#dbf3e7'],sub:true})
 $('mres').innerHTML=`<h3>${names[k]}</h3>${stats(['학습 정확도',pct(m.train)],['시험 정확도',pct(m.test)])}<p>${['한 번만 나누면 영역이 둘뿐이어서 세 상태를 모두 구별할 수 없습니다.','두 축을 활용하면서 정상과 외륜이 갈라집니다.','두 특성만 쓴 비교에서 시험 정확도가 가장 높습니다.','학습 자료는 전부 맞히지만 깊이 4보다 시험 정확도가 떨어집니다. 잘게 나뉜 영역에 주목하세요.','여러 나무의 판단이 합쳐져 계단 모양의 경계가 생깁니다.','오류를 줄이면서 작은 사각형 모양의 영역이 생깁니다.','복잡한 경계가 이 시험에서는 단순한 나무보다 유리하지 않았습니다.'][k]}</p>`+table(['깊이','학습','시험'],M.trees.slice(0,4).map((v,j)=>[[1,2,4,'무제한'][j],f(v.train),f(v.test)]))
 }
 const sort=()=>{let k=+$('msort').value,z=[...D.models]
 if(k)z.sort((a,b)=>k===1?b.acc-a.acc:a.time-b.time)
 $('msorted').innerHTML=table(['모델','정확도','오류 수','Macro F1','학습 시간'],z.map(v=>[v.name,pct(v.acc,2)+bar(v.acc),Math.round((1-v.acc)*356),f(v.f1,4),f(v.time,2)+'초'+bar(v.time/3.87,'#b95b15')]))}
 $('msort').onchange=sort;sort()
 $('mdepth').onchange=go;bind(go)
 $('mr').onclick=()=>{$('mdepth').value=2;$('mex').click()}
 $('mnormal').onclick=()=>{idx=D.test.find(i=>D.y[i]===0);$('midx').value=idx;go()}
 $('minner').onclick=()=>{idx=D.test.find(i=>D.y[i]===1);$('midx').value=idx;go()}
 go()
}
if(page===8){
 const pairs=[[0,1],[5,6],[1,7],[2,8]],ts=[5,15,30,50],us=[5,15,30,60]
 L.innerHTML=`<section class="card try mdl"><h2>직접 해보기 · 똑같은 1,184개 점을 다른 방식으로 펼쳐 보세요</h2>
 <p>점 하나가 진동 한 구간입니다. 검은 고리로 표시된 행을 따라가며, 외륜 점이 볼 점과 어느 그림에서 겹치는지 살펴보세요. ‘부하’나 ‘결함 크기’로 바꾸면 위치를 유지한 채 색과 기호만 바뀝니다.</p>
 <div class="ctl">${field('mmode','표현',['특성 두 개','PCA','t-SNE','UMAP'],1)}<span id="mopt"></span>${field('mcolor','구분',['상태','부하','결함 크기'])}</div>
 <div class="row">${figure()}<div id="mres"></div></div>
 <div class="ctl">${pick()}<button id="mr">처음 설정</button></div>
 <p class="mfoot">점 클릭 또는 행 입력으로 구간을 선택합니다. 특성 쌍은 원 단위를 쓰며 차원축소 세 방법은 전체 자료에서 10개 특성을 표준화한 후 계산했습니다. 정답 라벨은 좌표 계산에 넣지 않았습니다.</p></section>
 <section class="card mdl"><h2>작은 숫자 예제 · 주성분을 몇 개 남길까?</h2>
 <p>10개 특성에 담긴 분산의 합이 100이라고 합시다. PC1이 41.83, PC2가 18.54만큼 설명합니다. 주성분을 하나씩 더해 누적 분산이 90%를 처음 넘는 지점을 찾아보세요.</p>
 <div class="ctl"><label>남길 주성분 수 <input type="range" min="1" max="10" value="2" id="mnpc"></label><button id="m90">90% 넘기기</button></div>
 <div id="mvariance"></div><h3>두 축은 어떤 특성으로 만들었을까?</h3><p>표준화한 특성에 아래 계수를 곱해서 더합니다. 오른쪽 파랑은 양수, 왼쪽 주황은 음수입니다.</p>
 <div class="mgrid">${M.weights.map((a,j)=>`<div><b>PC${j+1} · ${j===0?'진폭과 충격성':'내륜 주파수와 회전 2X'}</b>${a.map((v,i)=>`<div class="mrank">${D.names[i]}<span class="mcoeff"><i style="background:${v<0?'#c65717':'#0072b2'};width:${Math.abs(v)*70}%;left:${50+Math.min(0,v)*70}%"></i></span><span>${v>0?'+':''}${f(v,2)}</span></div>`).join('')}</div>`).join('')}</div>
 <p class="note">PC1에는 Peak·RMS·Crest·첨도가, PC2에는 BPFI·2X가 크게 반영됩니다. 두 축에 보이지 않는 분산 39.6%만큼 진단 정확도가 떨어진다는 뜻은 아닙니다.</p></section>
 <section class="card mdl"><h2>한눈에 비교 · 어떤 그림을 신뢰할까?</h2>
 ${table(['방법','읽을 수 있는 것','주의할 점','새 점 투영'],[['PCA','선형 축과 설명 분산','두 축 밖의 변동이 사라짐','가능'],['t-SNE','가까운 점의 이웃 관계','군집 간 거리 해석에 제한','사용 구현에서 불가'],['UMAP','이웃 그래프의 연결 구조','이웃 수와 시드에 따라 모양 변화','가능']])}
 <p>비선형 그림에서 한 유형이 여러 무리로 갈라진 경우, 이웃 수를 바꾸고 부하·크기로 다시 색칠해 보세요. 반복되는 구조가 보이면 같은 행의 원파형과 실제 오류를 대조할 근거가 됩니다.</p>
 <p class="mfoot">실제 특성으로 설정별 좌표를 미리 계산해 저장했습니다. 시드 0, t-SNE는 PCA 초기화 및 1,000회 반복, UMAP은 min_dist 0.1입니다. 실행 환경에 따라 원본 그림과 위치가 다소 다를 수 있습니다.</p></section>`
 const go=()=>{
 const k=+$('mmode').value,j=+($('moptset')?.value||0),[a,b]=pairs[j],color=+$('mcolor').value
 const pts=k===0?D.x.map(x=>[x[a],x[b]]):k===1?M.PCA:k===2?M['t'+ts[j]]:M['u'+us[j]]
 const axis=j=>D.names[j]+(j===0?' (g)':j>=5?' (%)':'')
 plot(pts,k===0?axis(a):k===1?'PC1 · 41.83%':'가로 좌표',k===0?axis(b):k===1?'PC2 · 18.54%':'세로 좌표',go,{color,nonlin:k>1})
 const near=pts.map(([x,y],i)=>[Math.hypot(x-pts[idx][0],y-pts[idx][1]),i]).filter(q=>q[1]!==idx).sort((a,b)=>a[0]-b[0]).slice(0,10).map(a=>a[1])
 $('mres').innerHTML=`<h3>${['특성 두 개를 그대로 비교','분산이 큰 방향으로 투영',`t-SNE · perplexity ${ts[j]}`,`UMAP · 이웃 ${us[j]}개`][k]}</h3><p>${['두 특성의 측정값만 사용합니다. BPFO와 BPFI를 선택하고 정상과 볼이 어느 정도 포개지는지 보세요.','왼쪽의 정상, 위쪽의 내륜, 오른쪽 아래의 외륜을 살펴보세요. 일부 외륜은 볼과 겹칩니다.','이웃이 될 확률을 비슷하게 유지하도록 점을 배치합니다. 작은 값에서는 한 유형이 작은 무리로 나뉠 수 있습니다.','가까운 점을 연결한 그래프를 평면 위에 배치합니다. 이웃 수를 늘리면 더 넓은 범위의 연결이 반영됩니다.'][k]}</p><h3>이 평면에서 ${idx}번의 이웃 10개</h3>${D.labels.map((s,i)=>{let v=near.filter(j=>D.y[j]===i).length;return `<div class="mrank">${s}${bar(v/10,D.colors[i])}${v}개</div>`}).join('')}<p class="mfoot">표시 좌표의 유클리드 거리로 다시 센 상태별 개수입니다. 원 특성 두 개의 단위 차이도 영향을 줍니다. 분류기가 내린 예측과 구분하세요.</p>`
 }
 const mode=()=>{const k=+$('mmode').value;$('mopt').innerHTML=k===1?'':field('moptset',['축 조합','','perplexity','이웃 수'][k],k===0?pairs.map(([a,b])=>D.names[a]+' × '+D.names[b]):k===2?ts:us,k===0?1:2);if($('moptset'))$('moptset').onchange=go;go()}
 const variance=()=>{const n=+$('mnpc').value,v=Math.min(100,M.evr.slice(0,n).reduce((x,y)=>x+y,0));$('mvariance').innerHTML=stats([`${n}개 누적 분산`,f(v,2)+'%'],['남은 분산',f(100-v,2)+'%'])+bar(v/100,v>=90?'#00805c':'#0072b2')+`<p>${v>=90?'90%를 넘었습니다. 최소 개수는 5개입니다.':`90%를 넘기려면 ${5-n}개를 더 남겨야 합니다.`}</p>`}
 $('mnpc').oninput=variance;$('m90').onclick=()=>{$('mnpc').value=5;variance()}
 $('mmode').onchange=mode;$('mcolor').onchange=go;bind(go)
 $('mr').onclick=()=>{$('mmode').value=1;$('mcolor').value=0;$('mnpc').value=2;idx=1066;$('midx').value=idx;variance();mode()}
 variance();mode()
}
})();
