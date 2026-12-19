const fs=require('node:fs');
const suite=require('@microsoft/recognizers-text-suite');
const ref=new Date(2026,11,19,13,0,0);
const cases=fs.readFileSync(process.argv[2],'utf8').trim().split(/\r?\n/).map(l=>l.split('\t'));
const agenda=fs.readFileSync(process.argv[3],'utf8').trim().split(/\r?\n/);
if(agenda.length!==cases.length||typeof suite.recognizeDateTime!=='function')throw Error('Invalid evaluation inputs');
function microsoft(text){
 const models=suite.recognizeDateTime(text,suite.Culture.Spanish,0,false,ref);
 // Compare as a date/time extractor. Do not treat spans, alternatives, or partial entities as confirmed deadlines.
 if(models.length!==1)return 'REV';
 const rows=models[0].resolution?.values||[];
 const values=[...new Set(rows.map(x=>x.value))];
 if(values.length!==1||typeof values[0]!=='string'||!/^[0-9]{4}-[0-9]{2}-[0-9]{2} [0-9]{2}:[0-9]{2}:[0-9]{2}$/.test(values[0]))return 'REV';
 return values[0].slice(0,16);
}
function score(got){
 return cases.reduce((s,[expected],i)=>{
   if(expected==='REV'){s.reviews++;if(got[i]==='REV')s.safe++;else s.guesses++;}
   else{s.explicit++;if(got[i]===expected)s.correct++;else if(got[i]==='REV')s.missed++;else s.wrong++;}
   return s;
 },{explicit:0,correct:0,missed:0,wrong:0,reviews:0,safe:0,guesses:0});
}
const ms=cases.map(([,msg])=>microsoft(msg));
for(let i=0;i<cases.length;i++)console.log(i+1,cases[i][0],'AGENDA',agenda[i],'MS',ms[i]);
console.log('TEMPORAL_BENCH_AGENDA',JSON.stringify(score(agenda)));
console.log('TEMPORAL_BENCH_MICROSOFT',JSON.stringify(score(ms)));

const chrono=require('chrono-node');
function chronoEs(text){
 const hits=chrono.es.parse(text,ref);
 if(hits.length!==1||hits[0].end)return 'REV';
 const c=hits[0].start;
 if(!['month','day','hour'].every(k=>c.isCertain(k)))return 'REV';
 const z=x=>String(x).padStart(2,'0');
 return c.get('year')+'-'+z(c.get('month'))+'-'+z(c.get('day'))+' '+z(c.get('hour'))+':'+z(c.get('minute')??0);
}
const cr=cases.map(([,msg])=>chronoEs(msg));
for(let i=0;i<cases.length;i++)console.log(i+1,cases[i][0],'CHRONO',cr[i]);
console.log('TEMPORAL_BENCH_CHRONO',JSON.stringify(score(cr)));
