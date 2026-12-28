(function(){
'use strict'
const $=s=>document.getElementById(s),lesson=$('lesson'),all=D.y.map((_,i)=>i),rf=D.models[1].pred,test=new Set(D.test),rpm=[1797,1772,1750,1730],cols=['정상','내륜 7','내륜 14','내륜 21','외륜 7','외륜 14','외륜 21','볼 7','볼 14','볼 21']
const pct=(a,b)=>`${(a/b*100).toFixed(2)}%`,key=i=>D.hp[i]*10+(D.y[i]?(D.y[i]-1)*3+Math.round(D.size[i]*1000/7):0)
const files=Array.from({length:40},(_,k)=>all.filter(i=>key(i)===k))
const chosen=Number(new URLSearchParams(location.search).get('row')??1066)
let row=all.includes(chosen)?chosen:1066,load=D.hp[row],file=key(row),byLoad=true
function evaluate(list,pred){
 const mat=Array.from({length:4},()=>[0,0,0,0]),wrong=[]
 list.forEach(i=>{mat[D.y[i]][pred[i]]++;if(D.y[i]!==pred[i])wrong.push(i)})
 const f1=mat.reduce((v,r,k)=>v+2*r[k]/(r.reduce((a,b)=>a+b,0)+mat.reduce((a,b)=>a+b[k],0)),0)/4
 return {mat,wrong,total:list.length,ok:list.length-wrong.length,acc:pct(list.length-wrong.length,list.length),f1:f1.toFixed(4)}
}
const rand=evaluate(D.test,rf),pool=evaluate(all,D.group),folds=rpm.map((_,i)=>evaluate(all.filter(j=>D.hp[j]===i),D.group))
const stats=arr=>`<div class="stats">${arr.map(([s,n])=>`<div><small>${s}</small><strong>${n}</strong></div>`).join('')}</div>`
const table=(head,body)=>`<div class="scroll"><table><thead><tr>${head.map(v=>`<th>${v}</th>`).join('')}</tr></thead><tbody>${body.map(r=>`<tr>${r.map(v=>`<td>${v}</td>`).join('')}</tr>`).join('')}</tbody></table></div>`
lesson.innerHTML=`<style>
 .g9 .g9map{display:grid;grid-template-columns:64px repeat(10,minmax(44px,1fr));gap:6px;align-items:center;min-width:629px;font-size:.88em;text-align:center;margin:9px 4px}
 .g9 .g9map button{height:44px;padding:0;color:#193751;font-size:.95em;font-weight:700;border:1px solid #bacbdb;border-radius:6px}
 .g9 .g9map button[aria-pressed=true]{outline:3px solid #1f3446;outline-offset:1px}
 .g9 a{display:inline-block}.g9 .tag9{display:inline-block;border-radius:4px;padding:1px 9px;color:#23384b;font-weight:bold}
 .g9 .g9raw{display:flex;flex-wrap:wrap;gap:3px;margin:12px 0}
 .g9 .g9raw button{width:20px;height:26px;font-size:.75em;padding:0;border:1px solid #afc2d0;border-radius:3px;color:#142637}
 .g9 .g9raw button[aria-pressed=true]{outline:2px solid #152639}
 .g9 .g9raw button:hover{border-color:#152639}
 .g9 .g9sel{font-weight:bold;color:#005d87}
 .g9 .g9t td{min-width:52px;text-align:center}
 .g9 .g9t th{text-align:center}
 .g9 .g9t td:first-child{text-align:left;font-weight:bold}
 </style>
 <section class="card try g9"><h2>직접 해보기 · 한 파일의 진동을 어느 쪽에 둘까요?</h2>
 <p>같은 베어링의 연속된 구간에는 운전 조건이 비슷하게 남습니다. 먼저 무작위 분할로 바꿔 한 파일 안에 학습과 시험이 모두 들어가는지 확인하고, 부하별 분할로 돌아와 차이를 살펴보세요.</p>
 <div class="ctl"><button id="gr">구간 무작위 분할</button><button id="gh">부하 하나씩 제외</button><label id="glabel">시험 부하 <select id="gload">${rpm.map((v,k)=>`<option value="${k}">${k} hp · ${v} rpm</option>`).join('')}</select></label><button id="grestart">처음 설정</button></div>
 <div id="gstats"></div>
 <h3>파일 40개를 학습과 시험에 배정하기</h3>
 <p class="muted"><span class="tag9" style="background:#cde7f9">학습</span> <span class="tag9" style="background:#ffe0b2">시험</span> 각 칸에 <b>시험 구간 수 / 파일의 사용 구간 수</b>를 표시합니다. 열 이름의 7·14·21은 0.001 inch 단위입니다.</p>
 <div class="scroll"><div id="gmap" class="g9map"></div></div>
 <p class="muted">파일을 누르면 구간별 배치가 열립니다. 좁은 화면에서는 표를 옆으로 움직여 보세요.</p>
 <div id="gfile" class="note"></div>
 <div id="gexplain"></div></section>
 <section class="card g9"><h2>오류 확인 · 어떤 상태끼리 혼동했을까?</h2>
 <div class="row"><div class="g9t" id="gmat"></div><div id="gwrong"></div></div>
 <p class="muted">혼동행렬에서 행은 실제 상태, 열은 예측 상태입니다. 대각선은 맞힌 구간이고 주황 칸은 다른 상태로 판정한 구간입니다.</p></section>
 <section class="card g9"><h2>작은 숫자 예제 · 네 번의 시험을 어떻게 합칠까?</h2>
 <p>한 번에 한 부하의 10개 파일을 시험에 쓰고 나머지 30개 파일로 나무 300개의 Random Forest를 새로 학습했습니다. 네 번 반복하면 모든 구간이 시험에 한 번씩만 등장합니다.</p>
 ${table(['시험 조건','학습 수','정답 / 시험','오류','정확도','Macro F1'],[...folds.map((q,k)=>[`${k} hp`,1184-q.total,`${q.ok} / ${q.total}`,q.wrong.length,q.acc,q.f1]),['부하별 합산','매번 다름',`${pool.ok} / ${pool.total}`,pool.wrong.length,pool.acc,pool.f1],['무작위 분할',828,`${rand.ok} / ${rand.total}`,rand.wrong.length,rand.acc,rand.f1]])}
 <p class="note">정답 수를 더한 <b>273 + 299 + 296 + 291 = 1,159개</b>를 시험 구간 수 1,184개로 나누면 97.89%입니다. 각 시험의 크기가 다르므로 네 백분율을 단순 평균하지 않습니다. 합산 Macro F1도 이어 붙인 예측 전체에서 다시 계산합니다.</p>
 <h3>한눈에 비교 · 새 조건에서도 남은 혼동</h3>
 <div class="row"><div class="g9t" id="gsum"></div><div><p><b>총 25개 오류 중 23개</b>가 외륜과 볼 사이에 있습니다. 외륜을 볼로 13개, 볼을 외륜으로 10개 잘못 분류했습니다. 나머지 두 개는 내륜과 볼 사이의 오류입니다.</p>
 <p>무작위 시험보다 합산 정확도가 약 0.99%p 낮았습니다. 시험 표본 수와 학습 구성도 달라졌으므로 부하 변화만의 효과로 해석할 수 없습니다.</p></div></div>
 <p class="muted">무작위 분할은 P5 재현 결과이고 부하별 제외는 같은 자료와 모델을 활용한 추가 검증입니다. 부하와 회전수가 함께 바뀌고 같은 시험장치를 사용했습니다. 다른 설비나 자연 열화의 초기 단계까지 성능을 확인하려면 새 기록이 필요합니다.</p></section>`
const cm=q=>table(['실제 ↓',...D.labels],q.mat.map((r,i)=>[D.labels[i],...r.map((v,j)=>v?`<b class="tag9" style="background:${i===j?'#dff2e9':'#ffe0b2'}">${v}</b>`:'0')]))
$('gsum').innerHTML=cm(pool)
const isTest=i=>byLoad?D.hp[i]===load:test.has(i)
const bg=bool=>bool?'#ffe0b2':'#cde7f9'
function drawFile(){
 const list=files[file],k=file%10,h=Math.floor(file/10),P=byLoad?D.group:rf
 const n=list.filter(isTest).length
 $('gfile').innerHTML=`<b>${h} hp · ${rpm[h]} rpm · ${cols[k]} ${k?'(0.001 inch 단위)':''}</b>
 <p>이 기록에서 학습 ${list.length-n}개, 시험 ${n}개입니다. 왼쪽부터 시간순입니다. 한 칸을 골라 실제 예측을 확인하세요.</p>
 <div class="g9raw">${list.map(i=>`<button type="button" data-gr="${i}" title="${i}번 · ${isTest(i)?'시험':'학습'}" aria-label="${i}번 ${isTest(i)?'시험':'학습'}" aria-pressed="${i===row}" style="background:${bg(isTest(i))}">${isTest(i)?(P[i]!==D.y[i]?'×':'✓'):'·'}</button>`).join('')}</div>
 <p class="muted">· 학습　✓ 시험 정답　× 시험 오분류</p>
 <p><b>${row}번</b> · 실제 ${D.labels[D.y[row]]} · ${isTest(row)?'예측 '+D.labels[P[row]]+(P[row]===D.y[row]?' (정답)':' (오분류)'):'학습에 사용해 이 시험에서는 제외'}</p>
 <a href="${linkTo(1,row)}">이 행의 진동 파형</a> · <a href="${linkTo(8,row)}">PCA에서 위치 찾기</a>`
 $('gfile').querySelectorAll('[data-gr]').forEach(b=>b.onclick=()=>{row=+b.dataset.gr;drawFile();$('gfile').querySelector('[data-gr="'+row+'"]').focus({preventScroll:true})})
}
function draw(){
 const q=byLoad?folds[load]:rand
 $('gh').setAttribute('aria-pressed',byLoad);$('gr').setAttribute('aria-pressed',!byLoad);$('gload').value=load;$('gload').disabled=!byLoad
 $('gstats').innerHTML=stats([['학습 구간',1184-q.total+'개'],['시험 구간',q.total+'개'],['양쪽에 걸친 파일',byLoad?'0 / 40':'40 / 40'],['시험 정확도',q.acc]])
 let html='<b>부하</b>'+cols.map(s=>`<b>${s}</b>`).join('')
 files.forEach((list,k)=>{if(k%10===0)html+=`<b>${k/10} hp</b>`
 const n=list.filter(isTest).length,ratio=100*(1-n/list.length)
 html+=`<button data-gf="${k}" aria-label="${Math.floor(k/10)} hp ${cols[k]} 시험 ${n}개, 전체 ${list.length}개" aria-pressed="${file===k}" style="background:linear-gradient(to right,${bg(false)} ${ratio}%,${bg(true)} ${ratio}%)">${n}/${list.length}</button>`})
 $('gmap').innerHTML=html
 $('gmap').querySelectorAll('[data-gf]').forEach(b=>b.onclick=()=>{file=+b.dataset.gf;row=files[file].find(i=>isTest(i)&&D.y[i]!== (byLoad?D.group:rf)[i])??files[file].find(isTest)??files[file][0];$('gmap').querySelectorAll('[data-gf]').forEach(t=>t.setAttribute('aria-pressed',t===b));drawFile()})
 drawFile()
 $('gexplain').innerHTML=byLoad?`<p><b>${load} hp 조건은 학습에 전혀 쓰이지 않았습니다.</b> 같은 운전 기록이 양쪽에 걸치는 문제도 함께 피했습니다. 시험에 들어갈 부하를 바꾸면 모델과 예측이 모두 바뀝니다.</p>`:'<p><b>40개 파일 모두</b> 일부 구간이 양쪽에 나뉘었습니다. 구간끼리 겹치지 않아도 같은 기록에 속해 서로 닮을 수 있습니다. 이미 본 조건의 다른 구간을 분류하는 성능으로 해석합니다.</p>'
 $('gmat').innerHTML=`<h3>${byLoad?load+' hp 제외 시험':'구간 무작위 시험'} · ${q.total}개</h3>`+cm(q)
 $('gwrong').innerHTML=`<h3>오분류 ${q.wrong.length}개</h3><p>번호를 누르면 위 파일 지도에서 해당 구간이 열립니다.</p><div class="ctl">${q.wrong.map(i=>`<button data-go="${i}">${i} · ${D.labels[D.y[i]]} → ${D.labels[(byLoad?D.group:rf)[i]]}</button>`).join('')}</div>`
 $('gwrong').querySelectorAll('button').forEach(b=>b.onclick=()=>{row=+b.dataset.go;file=key(row);draw();$('gfile').scrollIntoView({block:'center'})})
}
$('gload').onchange=()=>{load=+$('gload').value;row=folds[load].wrong[0];file=key(row);draw()}
$('gh').onclick=()=>{byLoad=true;load=D.hp[row];draw()}
$('gr').onclick=()=>{byLoad=false;draw()}
$('grestart').onclick=()=>{byLoad=true;row=1066;load=D.hp[row];file=key(row);draw()}
draw()
})();
