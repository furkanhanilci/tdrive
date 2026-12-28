const fs=require('fs'),vm=require('vm'),assert=require('node:assert/strict');
class Element{
 constructor(){this.replaceChildren()}
 replaceChildren(){this.value='';this.options=[]}
 add(o){this.options.push(o.value);if(!this.value)this.value=o.value}
}
global.Option=class{constructor(c,v){this.value=v}};
const nodes={target:new Element()}; nodes.target.value='50';
global.document={getElementById:k=>nodes[k]??(nodes[k]=new Element())};
const src=fs.readFileSync('incele.html','utf8').split('<script>')[1].split('</script>')[0];
vm.runInThisContext(src);
let count=0;
for(const t of nodes.town.options){
 nodes.town.value=t;nodes.town.onchange();
 for(const idx of nodes.idx.options)for(const s of nodes.sc.options)for(const target of ['40','50']){
  nodes.idx.value=idx;nodes.sc.value=s;nodes.target.value=target;nodes.target.onchange();
  const a=nodes.curves.innerHTML;
  assert.equal(a.split('<polyline').length-1,12);
  assert(!/NaN|undefined/.test(a));
  assert.equal(nodes.values.innerHTML.split('<tr>').length-1,4);
  if(t==='Town04'&&idx==='107'&&target==='50'&&s==='occluded_ped')assert(nodes.values.innerHTML.includes('>128</td>'));
  count++;
 }
}
assert.equal(count,38);
console.log('38 matched sets, 152 traces OK');
