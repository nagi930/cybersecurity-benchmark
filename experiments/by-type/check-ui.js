const assert=require('node:assert/strict'),fs=require('node:fs');
let doc={};
class Node{
 constructor(kind){ this.kind=kind;this.children=[];this.style={};this.value=""; }
 get textContent(){return this.value0+this.children.map(e=>e.textContent).join(' ')}
 set textContent(x){this.value0=String(x)}
 replaceChildren(...ns){this.children=ns}
 append(...ns){this.children.push(...ns)}
 setAttribute(k,v){this[k]=v}
 scrollIntoView(){}
 showModal(){this.hidden=false}
 close(){this.hidden=true}
 add(x){this.append(x)}
}
const document={querySelectorAll:()=>[],createElement:t=>new Node(t),getElementById:id=>doc[id]};
class Option extends Node{constructor(v,k){super('option');this.value=k;this.textContent=v}}
const input=fs.readFileSync(process.argv[2],'utf-8')
for(let m of input.matchAll(/id="(\w+)"/g)){doc[m[1]]=new Node(m[1]);doc[m[1]].textContent=''}
doc.sort.value='count';
let code=input.split('<script>')[1].split('</script>')[0].split('boot().catch')[0];
eval(code+'\n;('+test.toString()+')()')
async function test(){
 await boot();
 assert.equal($('table').children.length,Math.min(25,data.length));
 const full=data.length===1000;
 console.log(data.length,$('items').textContent,$('scores').textContent);
 const choose=(id,v)=>{$(id).value=v;$(id).oninput()};
 const first=()=>$('table').children[0].children[0].children.find(x=>x.kind==='button').onclick();
 if(full){
  assert.equal(count(data,4),490);
  assert.equal(count(data,6),709);
  for(let i=0;i<6;i++){
   $('tabs').children[i].onclick();
   assert.equal(groups.length,[1000,20,6,137,490,5][i]);
   assert.equal(groups.reduce((s,g)=>s+g.rows.length,0),1000);
  }
  $('tabs').children[4].onclick();$('next').onclick();first();first();
  assert.equal($('detailbody').children.length,2);
  assert.equal($('detailbody').children[1].children.length,2);
  $('close').onclick();$('drill').children[0].onclick();assert.equal(page,1);
  $('reset').onclick();
  choose('area','EDR');choose('level','EL5');choose('subset','prior100');
  assert.ok(groups.length);
 }
 choose('search','non-existenteItem');assert.equal($('table').children.length,0);
 $('reset').onclick();
 const buttons=$('catalog').children.slice(2);
 assert.equal(buttons.length,20);
 for(const [j,tag] of Object.keys(types).entries()){
  buttons[j].children.at(-1).onclick();
  assert.equal($('type').value,tag);
  assert.equal(groups.length,data.filter(r=>r[28]===tag).length);
  choose('type',tag);
  assert.equal(groups.length,data.filter(r=>r[28]===tag).length);
 }
 $('reset').onclick();
 for(const baseLetter of ['a','b']){
  choose('compare',baseLetter);
  for(const sort of ['sol','luna','solup','lunaup']){
   choose('sort',sort);
   const scores=groups.map(g=>diff(g.rows[0],sort.startsWith('sol')?0:3));
   assert.deepEqual(scores,scores.slice().sort((a,b)=>sort.endsWith('up')?b-a:a-b));
   const r=groups[0].rows[0],cells=$('table').children[0].children;
   assert.equal(cells.length,11);
   for(const i of [0,3]){
    const o=i?7:3;
    for(let j=0;j<3;j++)assert.equal(+cells[o+j].textContent,r[14+i+j][0]);
    assert.equal(+cells[o+3].textContent,r[16+i][0]-r[14+i+Number(baseLetter==='b')][0]);
   }
  }
  choose('flag','both');assert.equal(groups.length,data.filter(r=>diff(r,0)<0&&diff(r,3)<0).length);
  choose('flag','ce');assert.equal(groups.length,data.filter(r=>r.slice(14,20).some(a=>a[2].length)).length);
  $('reset').onclick();
 }
 for(const r of data){
  view(r);
  for(let j=0;j<6;j++){
   $('detailnav').children[j].onclick();
   const text=$('detailbody').textContent;
   assert.ok(text.includes(r[9]));
   if(j===0)for(const a of r.slice(14,20))assert.ok(text.includes(a[5])&&text.includes(a[4]));
   if(j===2)assert.ok(text.includes(r[11]));
   if(j===3)for(const sid of r[24])assert.ok(text.includes(sources[sid][0]));
   if(j===4)assert.ok(text.includes(types[r[28]][2]+'\n\n[질문]\n'+r[9]+'\n\n[분석 자료]\n'+r[10]));
  }
  $('close').onclick();
 }
 console.log('Data, views, sorting, paired changes, filters, dialogs and reset passed.');
}
