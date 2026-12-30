'use strict';
const locales={
 en:['Overview','Europe','Exploration','Skills','Forecasts','Earnings','Segments','Econometrics','ESCO search','Product lab','Evidence','Luxembourg labour market','Open positions','New positions','Jobseekers','Market pressure','year on year','Open per 100 seekers','Research note','Monthly','Download CSV','Search terms…'],
 fr:['Synthèse','Europe','Exploration','Compétences','Prévisions','Salaires','Segments','Économétrie','Recherche ESCO','Labo produit','Sources','Marché du travail au Luxembourg','Postes vacants','Nouveaux postes','Demandeurs','Tension','sur un an','Postes pour 100 inscrits','Note de recherche','Mensuel','Télécharger CSV','Rechercher…'],
 de:['Übersicht','Europa','Datenanalyse','Kompetenzen','Prognosen','Gehälter','Segmente','Ökonometrie','ESCO-Suche','Produktlabor','Quellen','Arbeitsmarkt in Luxemburg','Offene Stellen','Neue Stellen','Arbeitsuchende','Stellendichte','zum Vorjahr','Stellen pro 100 Suchende','Forschungsbericht','Monatlich','CSV laden','Suchen…'],
 lb:['Iwwersiicht','Europa','Datenanalys','Kompetenzen','Prognosen','Paien','Segmenter','Ekonometrie','ESCO-Sich','Produktlabo','Quellen','Aarbechtsmaart zu Lëtzebuerg','Fräi Plazen','Nei Plazen','Aarbechtssichend','Verhältnis','am Joresverglach','Plaze pro 100 Leit','Fuerschungsbericht','Mount','CSV eroflueden','Sichen…'],
 nl:['Overzicht','Europa','Verkenning','Vaardigheden','Prognoses','Lonen','Segmenten','Econometrie','ESCO zoeken','Productlab','Bronnen','Arbeidsmarkt in Luxemburg','Vacatures','Nieuwe banen','Werkzoekenden','Marktdruk','op jaarbasis','Per 100 werkzoekenden','Onderzoeksnota','Maandelijks','CSV downloaden','Zoeken…']
};
function localize(){
 const lang=$('#language').value,l=locales[lang];
 document.querySelectorAll('nav button').forEach((b,i)=>{b.lastChild.textContent=l[i];b.setAttribute('aria-current',i===tab?'page':'false')});
 $('h1').textContent=l[tab||11];$('#report').textContent=l[18];
 if(!tab){
 document.querySelectorAll('.cards label').forEach((b,i)=>b.textContent=l[i+12]);
 document.querySelectorAll('.caption').forEach((b,i)=>b.textContent=i===3?l[17]:b.textContent.replace('year on year',l[16]));
 }
 if($('#query'))$('#query').placeholder=l[21];
 document.querySelectorAll('button[data-file]').forEach(b=>b.textContent=l[20]+' ↓')
}
function enhance(){
 const area=$('#content');
 if(tab===0){
 const v=d.market.at(-1),old=d.market.at(-2),prev=d.market.at(-13);
 let notes={en:'Vacancy stock fell from October but remained above the same month last year.',fr:'Le stock de postes vacants a baissé depuis octobre, mais reste au-dessus de novembre 2025.',de:'Weniger offene Stellen als im Oktober, aber mehr als im November 2025.',lb:'Manner fräi Plaze wéi am Oktober, awer méi wéi am November 2025.',nl:'Minder vacatures dan in oktober, maar meer dan in november 2025.'};
 area.querySelector('.cards').insertAdjacentHTML('afterend','<div class="callout"><b>'+N(v[2]-old[2])+' MoM &nbsp; / &nbsp; +'+N(v[2]-prev[2])+' YoY</b><span>'+notes[$('#language').value]+'</span></div>');
 }
 if(tab===4){
 const a=d.models[val('target')],m=a.scores.find(t=>t.model===a.selected);
 const rows=a.scores.map((r,i)=>[r.model,r.MAE,r.coverage,r.gain,r.gainLow,r.gainHigh]);
 area.insertAdjacentHTML('afterbegin','<div class="callout"><b>'+E(a.selected)+'</b><span>MAE gain vs last value: '+N(m.gain)+' · 95% block interval ['+N(m.gainLow)+', '+N(m.gainHigh)+']. '+(m.gainLow<=0?'No clear advantage.':'Positive on this historical sample.')+'</span></div>');
 area.insertAdjacentHTML('beforeend',panel('Stability of the gain over persistence',table(['Model','MAE','Coverage %','Gain','Lower','Upper'],rows)+'<p>4,000 moving-block resamples · Four months per block. Sample size 24, revised vintage. Models with a negative lower bound may not beat persistence. Selection ended '+a.selectionEnd+'; separate calibration ended '+a.calibrationEnd+'. Optimiser convergence warnings: '+a.warnings+'.</p>'));
 }
 if(tab===5){
 let a=d.earnings;
 area.insertAdjacentHTML('beforeend',panel('European comparison · annual EUR',chart(a.rows,a.columns.slice(1))+table(a.columns,[...a.rows].reverse())+'<p><a href="'+E(a.url)+'">Eurostat nama_10_fte</a> · Average full-time adjusted salary per employee. Different definition from the STATEC series above. Do not subtract the two measures.</p>'))
 }
 if(tab===8){
 const q=val('query').trim().toLowerCase();
 let terms=d.atlas.map((r,i)=>[i,r[1].toLowerCase().indexOf(q)]).filter(r=>r[1]>=0).sort((a,b)=>a[1]-b[1]||d.atlas[b[0]][2]-d.atlas[a[0]][2]);
 let seed=terms[0]?.[0]??d.atlas.findIndex(r=>r[1].startsWith('Python ('));
 let alias=d.esco.find(r=>r.slice(1).some(x=>x.toLowerCase()===q));
 if(q&&alias){let i=d.atlas.findIndex(r=>r[0]===alias[0].split('/').at(-1));if(i>=0)seed=i}
 const result=(n)=>{
 let r=d.atlas[n];return '<p><a href="https://data.europa.eu/esco/skill/'+E(r[0])+'">'+E(r[1])+'</a> · '+(r[2]===null?translate('fewer than 10'):N(r[2]))+' '+translate('ads')+'</p>'+r[3].map(([k,v])=>'<button data-node="'+k+'">'+E(d.atlas[k][1])+' · '+N(+v.toFixed(2))+'</button>').join('')
 };
 const a=d.semantic;
 area.insertAdjacentHTML('afterbegin',panel('Semantic neighbours · 4,112 concepts','<p>Find an English skill by name, then follow its five closest MiniLM neighbours. Cosine similarity is not evidence of joint demand.</p><div id="near">'+(q&&!terms.length&&!alias?'No matching English label. See ESCO translations below.':result(seed))+'</div>')+panel('Retrieval study · 4,112 English skill labels',objtable(a.metrics,'Method')+'<p>'+a.queries+' English aliases from frequent skills; one positive URI each. 95% bootstrap intervals for NDCG@5. No evaluation of candidate matching.</p>'));
 $('#near').onclick=e=>{if(e.target.dataset.node)$('#near').innerHTML=result(+e.target.dataset.node)}
 }
 if(tab===7){
 area.insertAdjacentHTML('afterbegin',panel('Illustrative scenario · annual changes','<label>New positions <input id="flow" type="range" min="-30" max="30" value="0"></label> <label>Jobseekers <input id="seekers" type="range" min="-30" max="30" value="0"></label><p id="sim"></p>'));
 const calc=()=>{const c=d.study.coeff,x=+val('flow'),y=+val('seekers');$('#sim').textContent=translate('New positions')+' '+x+'% · '+translate('Jobseekers')+' '+y+'% → '+translate('fitted stock change')+' '+(c.const.OLS+x*c.flow.OLS+y*c.seekers.OLS).toLocaleString(({fr:'fr-FR',de:'de-DE'})[currentLang()]||'en-GB',{maximumFractionDigits:1})+'% · '+translate('Not a prediction.')};$('#flow').oninput=$('#seekers').oninput=calc;calc()
 }
 if(tab===10)area.insertAdjacentHTML('afterbegin',panel('Research files','<a href="/forward.json" download>Forecast traces</a> · <a href="/semantic.json" download>Retrieval benchmark</a> · <a href="/earnings.json" download>European earnings</a> · <a href="https://github.com/Simo-Mesbahi/talentlens-intelligence/blob/main/AUDIT.md">Audit</a>'));
 localize()
}
