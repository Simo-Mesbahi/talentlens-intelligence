'use strict';
const $=q=>document.querySelector(q), E=x=>String(x??'–').replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;'),
 N=x=>typeof x==='number'?x.toLocaleString(({fr:'fr-FR',de:'de-DE'})[currentLang()]||'en-GB',{maximumFractionDigits:3}):E(x),
 unique=a=>[...new Set(a)], panel=(t,h)=>'<section><h2>'+E(t)+'</h2>'+h+'</section>',
 cards=(...items)=>'<div class="cards">'+items.map(([k,v,t])=>'<section><label>'+E(k)+'</label><strong>'+N(v)+'</strong><span class="caption">'+E(t)+'</span></section>').join('')+'</div>';
let d,tab=0,downloads=[];
const cache={};let requestId=0;
async function load(k){if(!cache[k]){const a=await fetch('/'+k+'.json');if(!a.ok)throw Error(k);cache[k]=await a.json()}return cache[k]}
const tabs=['Overview','Europe','Exploration','Skills','Forecasts','Earnings','Segments','Econometrics','ESCO search','Product lab','Evidence'];
function table(cols,rows){
 const idx=downloads.push([cols.map(translate),...rows.map(r=>typeof r[0]==='string'&&/^[A-Z] - /.test(r[0])?[translate(r[0]),...r.slice(1)]:r)])-1;
 return '<div class="scroll"><table><thead><tr>'+cols.map(c=>'<th>'+E(c)+'</th>').join('')+'</tr></thead><tbody>'+rows.map(r=>'<tr>'+r.map(c=>'<td>'+N(c)+'</td>').join('')+'</tr>').join('')+'</tbody></table></div><button data-file="'+idx+'">Download CSV ↓</button>';
}
function save(blob,name){const a=document.createElement('a');a.href=URL.createObjectURL(blob);a.download=name;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
document.addEventListener('click',e=>{let id=e.target.dataset.file;if(id===undefined)return;let csv=downloads[id].map(r=>r.map(c=>'"'+(typeof c==='string'&&/^[=+@-]/.test(c)?"'":"")+String(c??'').replaceAll('"','""')+'"').join(',')).join('\r\n');save(new Blob(['\ufeff'+csv],{type:'text/csv'}),'TalentLens-'+tabs[tab]+'.csv')});
function chart(rows,leg){
 const w=Math.max(300,Math.min(1000,$('article').clientWidth-48)),ht=220,p=48;
 let nums=rows.flatMap(r=>r.slice(1)).filter(Number.isFinite),lo=Math.min(...nums),hi=Math.max(...nums),pad=(hi-lo||1)*.1;lo=Math.max(0,lo-pad);hi+=pad;
 let x=i=>p+(w-p-10)*i/(rows.length-1),y=v=>ht-24-(ht-42)*(v-lo)/(hi-lo),colors=['#007e72','#dc7538','#7268b6','#3278ae','#ae4668'];
 let o='<svg role="img" aria-label="'+E(leg.join(', '))+'" viewBox="0 0 '+w+' '+ht+'">';
 for(let i=0;i<=4;i++){let v=lo+(hi-lo)*i/4;o+='<path d="M'+p+' '+y(v)+' H'+w+'" stroke="#dde6e1"/><text font-size="10" fill="#455b63" x="0" y="'+(y(v)+4)+'">'+N(+v.toFixed(hi>100?0:1))+'</text>'}
 leg.forEach((name,j)=>{let pts=rows.map((r,i)=>[x(i),y(r[j+1])]);o+='<polyline fill="none" stroke="'+colors[j]+'" stroke-width="2.6" points="'+pts.join(' ')+'"/>';o+=pts.map(([a,b],i)=>'<circle r="2.3" fill="'+colors[j]+'" cx="'+a+'" cy="'+b+'"><title>'+E(rows[i][0])+' · '+E(name)+' '+N(rows[i][j+1])+'</title></circle>').join('')});
 return o+'</svg><div class="row"><span>'+E(rows[0][0])+'</span><span>'+leg.map((l,i)=>'<b style="color:'+colors[i]+'">'+E(l)+'</b>').join(' · ')+'</span><span>'+E(rows.at(-1)[0])+'</span></div>'
}
function bars(data){let m=Math.max(1,...data.map(x=>x[1]));return data.map(([a,b])=>'<div class="row"><span>'+E(a)+'</span><b>'+N(b)+'</b></div><div class="bar"><div style="width:'+100*b/m+'%"></div></div>').join('')}
function select(id,arr,val){let a=document.createElement('select');a.id=id;a.setAttribute('aria-label',id);arr.forEach(k=>a.add(new Option(id==='months'?k+' months':k,k)));if(val!=null)a.value=val;a.onchange=draw;$('#filters').append(a)}
const val=id=>$('#'+id)?.value;
function search(){let i=document.createElement('input');i.type='search';i.placeholder='Search terms…';i.id='query';i.oninput=draw;$('#filters').append(i)}
const objtable=(x,key)=>table([key,...Object.keys(Object.values(x)[0])],Object.entries(x).map(([n,v])=>[n,...Object.values(v)]));
async function openTab(i){
 const id=++requestId;
 $('#filters').replaceChildren();$('#content').textContent=translate('Loading…');
 const needed={0:['sectors'],3:['skills','jobs','pairs'],4:['forward'],5:['earnings'],8:['atlas','semantic','esco']}[i]||[];
 try{await Promise.all(needed.map(async key=>{d[key]=await load(key)}))}catch(e){if(id===requestId)$('#content').textContent=translate('Data unavailable. Select the tab to retry.');return}
 if(id!==requestId)return;
 if(i===4)d.models=d.forward;
 tab=i;document.querySelectorAll('nav button').forEach((b,n)=>b.classList.toggle('on',n===i));$('#filters').replaceChildren();
 if(i<3)select('months',[12,36,60,120,246],60);
 if(!i)select('indicator',['Vacancies','New positions','Jobseekers','Vacancies per 100 jobseekers']);
 if(i===1)select('country',['All','LU','FR','BE','DE','EU27_2020']);
 if(i===2)select('correlation',Object.keys(d.study.corr));
 if(i===3){select('view',['Most frequent','Rising','Declining','Pairs','Occupation']);select('occupation',unique(d.jobs.map(x=>x[0]+' · '+x[1])));search()}
 if(i===4)select('target',Object.keys(d.models));
 if(i===5)select('industry',unique(d.salary.map(r=>r[0])),'Industry and services (B-S)');
 if(i===6)select('method',d.clusters.models.map(m=>m.model));
 if(i===8)search();
 draw()
}
function draw(){
 downloads=[];let h='',sub='',m=d.market,s=d.study,latest=m.at(-1),n=+val('months'),q=(val('query')||'').trim().toLowerCase(),match=x=>String(x).toLowerCase().includes(q);
 if(tab===0){
 sub='Luxembourg · '+latest[0]+' · ADEM registered positions (Emploi only) and available resident jobseekers.';
 const labels=['Vacancies','New positions','Jobseekers','Vacancies per 100 jobseekers'],j=labels.indexOf(val('indicator'))+1;
 const change=i=>((latest[i]/m.at(-13)[i]-1)*100).toFixed(1)+'% year on year';
 h=cards(['Open positions',latest[2],change(2)],['New positions',latest[1],change(1)],['Jobseekers',latest[3],change(3)],['Market pressure',latest[4].toFixed(1),'Open per 100 seekers']);
 let a=m.slice(-n).map(r=>[r[0],r[j]]);
 h+=panel(val('indicator')+' · monthly',chart(a,[val('indicator')])+'<p>Change from previous month: '+N(latest[j]-m.at(-2)[j])+' · Stocks and monthly inflows are distinct. Pressure is a descriptive ratio, not a placement probability.</p>');
 let sectors=d.sectors.filter(r=>r[0]===latest[0]);
 h+=panel('Who declared the most new positions?',bars(sectors.slice(0,6).map(r=>[r[1],r[2]]))+table(['NACE','New','Open'],sectors.map(r=>r.slice(1))))+panel('Historical series',table(['Month',...labels],m.slice(-n).reverse()))
 }else if(tab===1){
 sub='Eurostat · Unemployment rate, % of active population, seasonally adjusted. Not the ADEM register.';
 let gs=val('country')==='All'?['LU','EU27_2020','DE','BE','FR']:[val('country')],a=d.eu.LU.slice(-n).map(([t])=>[t,...gs.map(g=>d.eu[g].find(x=>x[0]===t)?.[1])]).filter(r=>r.every(x=>x!=null));
 h=panel('Unemployment · common months only',chart(a,gs)+table(['Month',...gs],a.reverse()))
 }else if(tab===2){
 sub='Robust STL, 12-month seasonality. Summary and correlations use the full history; period controls the plot.';
 h=panel('Vacancies and trend',chart(m.map((r,i)=>[r[0],r[2],s.trend[i]]).slice(-n),['Stock','Trend']))+panel('Distribution · monthly levels',objtable(s.summary,'Series'))+panel('Correlations · annual percentage changes',objtable(s.corr[val('correlation')],'Series'))
 }else if(tab===3){
 let v=val('view');$('#occupation').hidden=v!=='Occupation';sub='ADEM · Jan 2022 to Jun 2026. Each vacancy counts once per skill, regardless of openings. '+N(d.quality.missing)+' rows have no skill label.';
 if(v==='Pairs')h=panel('Co-occurrence · top 100 skills', '<p>At least 300 joint ads, lift above 1.4. Group numbers are Louvain community IDs, not rankings.</p>'+table(['Skill A','Skill B','Ads','Lift','Group A','Group B'],d.pairs.filter(r=>match(r.slice(0,2)))));
 else if(v==='Occupation'){let a=d.jobs.filter(r=>r[0]===val('occupation').split(' ')[0]&&match(r[3]));h=panel('Top skills within occupation','<p>Top 10 with ≥10 ads, occupations with ≥50 ads.</p>'+bars(a.map(r=>[r[3],r[4]]))+table(['Skill','Mentions','All ads','Share %'],a.map(r=>[r[3],r[4],r[2],100*r[4]/r[2]])))}
 else {let a=d.skills.filter(r=>match(r[0]));if(v!=='Most frequent')a=a.filter(x=>x[2]+x[3]>=50&&x[4]*(v==='Rising'?1:-1)>0).sort((a,b)=>Math.abs(b[4])-Math.abs(a[4]));
 h=panel(v+' · skills','<p>At least 50 ads overall. Momentum compares first-half shares in percentage points (pp), not annual totals. No significance claim.</p>'+table(['Skill','All ads with skill','H1 2025','H1 2026','Δ pp'],a))}
 }else if(tab===4){
 let a=d.models[val('target')],b=a.scores.find(x=>x.model===a.selected),r=a.actual.map((v,i)=>[m.slice(-24)[i][0],v,a.predictions[a.scores.indexOf(b)][i]]);
 sub='One month ahead · 24 selection, 24 calibration and 24 rolling test months. Sector targets are newly declared positions.';
 h=cards(['Dec 2026 estimate',Math.round(b.forecast),a.selected+' · validation MAE winner'],['Nominal 80% band',Math.round(b.low)+'–'+Math.round(b.high),'Historical error quantiles'],['Test MAE',b.MAE.toFixed(1),'Absolute units'],['Test coverage',b.coverage.toFixed(1)+'%','24 observations'] )+panel('Rolling test · Dec 2024 to Nov 2026',chart(r,['Actual',b.model])+table(['Test month','Actual',b.model],r))+panel('Nine models · same origins',table(Object.keys(b),a.scores.map(x=>Object.values(x)))+'<p>WAPE and coverage in %. Revised vintage, not a live trial. Forecast intervals are empirical, not guaranteed.</p>')
 }else if(tab===5){
 sub='STATEC · Annual gross earnings for full-time workers, nominal EUR. Means, not medians or individual pay estimates.';
 let a=d.salary.filter(r=>r[0]===val('industry')).map(r=>r.slice(1)).reverse();
 h=panel(val('industry'),chart(a,['Total','Women','Men'])+table(['Year','Mean €','Women €','Men €','Raw difference %'],a.reverse().map(x=>[...x,100*(1-x[2]/x[3])]))+'<p>Difference relative to men, unadjusted for job mix. Groupings overlap; do not sum them.</p>')
 }else if(tab===6){
 let c=d.clusters,b=c.models.find(r=>r.model===val('method'));sub='NACE · Monthly profiles of new positions, 2014–2026. PCA coordinates show variation, not quality.';
 h=panel('How distinct are sector patterns?',table(['Method','Silhouette ↑','Davies–Bouldin ↓','Stability ARI ↑','Noise'],c.models.map(x=>[x.model,x.silhouette,x.DB,x.ARI,x.noise]))+'<p>Separation is weak. Treat clusters as exploratory. ARI: 20 sector subsamples, fixed PCA. HDBSCAN noise = −1.</p>')+panel('Sector assignments',table(['NACE','Cluster','PC1','PC2'],c.names.map((n,i)=>[n,b.labels[i],...c.points[i]]).sort((a,b)=>a[1]-b[1])))
 }else if(tab===7){
 sub='Monthly vacancy stock growth versus new positions and registered jobseeker growth. Changes are year on year (%).';
 h=panel('Associations, not causal effects',objtable(s.coeff,'Term')+'<p>OLS R² '+N(s.r2)+'. 95% HAC intervals (12 lags), median regression and sensitivity excluding 2020. Contemporaneous measures share accounting relationships.</p>')+panel('Candidate shifts in annual stock growth',s.breaks.join(' · ')+'<p>Binary segmentation with three imposed breaks and a minimum of 12 months per segment. Not formal event attribution.</p>')
 }else if(tab===8){
 sub='European Commission ESCO · '+d.esco.length+' skills retrieved from the top 120 ADEM URIs. Label lookup with precomputed MiniLM neighbours. Offline benchmarks use English aliases only.';
 h=panel('Multilingual skill lookup',table(['English','Français','Deutsch','Nederlands','URI'],d.esco.filter(r=>match(r.slice(1))).map(r=>[...r.slice(1),r[0]])))+panel('Restricted benchmark · 113 concepts · '+d.queries+' queries',objtable(d.search,'Method')+'<p>One positive concept per query. Lexical matching on a small subset, not a test of real user relevance.</p>')
 }else if(tab===9){
 let a=d.lab;sub='Synthetic Product Analytics Lab · Fictional users and simulated revenue only. Never included in labour statistics.';
 h=panel('Synthetic funnel',bars(['Acquired','Activated','Paid'].map((s,i)=>[s,a.funnel[i]])))+panel('Paid retention (%) · eight weeks',table(['Cohort',1,2,3,4,5,6,7,8],a.cohorts.map((r,i)=>[i+1,...r]))+'<p>Simulated revenue €'+N(a.revenue)+' · €'+N(a.value)+' per payer, eight weeks only. Not lifetime value.</p>')+panel('Synthetic A/B · activation','A: '+N(a.rates[0]*100)+'% · B: '+N(a.rates[1]*100)+'% · two-sided z-test p = '+N(a.p))
 }else{
 sub='Snapshot '+d.vintage+' · '+d.checked.slice(0,10)+' · Independent analysis by Mohammed El Mesbahi.';
 h=panel('Data checks',table(['Measure','Value'],Object.entries(d.quality))+'<p>Missing labels and duplicate skill rows excluded from counts by skill. Sector mismatch months compare aggregate stock and flow against national series. ESCO subset only. Cedefop not merged.</p>')+panel('Reproduce the study',Object.entries(d.sources).map(([k,v])=>'<p><a href="'+E(v.url)+'">'+E(k)+' ↗</a><br><code style="overflow-wrap:anywhere">'+v.sha256+'</code></p>').join('')+'<a href="/report.html">Open research report ↗</a> · <a href="/data.json" download>Evidence JSON ↓</a>')
 }
 $('h1').textContent=tab?tabs[tab]:'Luxembourg labour market';$('#sub').textContent=sub;$('#content').innerHTML=h;enhance();translateView()
}
load('data').then(x=>{d=x;tabs.forEach((t,i)=>{let b=document.createElement('button');b.innerHTML='<b>'+String(i+1).padStart(2,'0')+'</b>'+t;b.onclick=()=>{location.hash='view-'+i;if(i===tab)openTab(i);window.scrollTo(0,0)};$('nav').append(b)});
 const route=()=>{const i=Number(location.hash.slice(6));openTab(Number.isInteger(i)&&i>=0&&i<tabs.length?i:0)};
 window.addEventListener('hashchange',route);$('#language').onchange=()=>{if($('#content section'))draw();else openTab(tab)};route()
}).catch(()=>$('#content').textContent=translate('Snapshot unavailable. Please refresh.'))
