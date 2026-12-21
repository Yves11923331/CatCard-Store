// 按印刷图纵坐标验证实体牌规则。数据直接从四份词表读取。
'use strict';
const assert = require('node:assert/strict');
const {execFileSync} = require('node:child_process');
const R = require('./rules.cjs');
const cards = JSON.parse(execFileSync('python3', [
  '-c', 'from build import words; import json; print(json.dumps(words(),ensure_ascii=False))'
],{cwd:__dirname,encoding:'utf8'}));
const paths = [[0]];
for (const p of paths) {
  if (p.length < 5) {
    for (const h of [-1,0,1]) if (h !== p.at(-1)) paths.push([...p,h]);
  }
}
assert.equal(paths.length,31);
const row = (...ids) => ids.map(n => cards[n-1]);
const reverse = s => [...s].reverse().join('');
const red = c => c.code[0]+c.code[2];
const blue = c => c.code[3]+c.code[1];

// 四缝依次为左朱、左青、右朱、右青，用实际高度比较。青信从右侧进入。
function joints([a,b,c]) {
  const y = card => [...card.code].map((ch,i) => (i%2 ? 1204 : 256)+(ch==='事' ? 160 : 0));
  const A=y(a), B=y(b), C=y(c);
  return [-1,0,1].map(h => [A[2],A[3],C[0],C[1]].map((end,i) => end === B[i]+160*h));
}
function byHand(j, path, wait, release=0) {
  let red=0, blue=0, whenHome=-1, whenSent=-1;
  const history=path.map((h,i) => {
    const [rl,bl,rr,br] = j[h+1];
    if (red===0 && rl) red=1;
    if (red===1 && rr) {red=2;whenHome=i;}
    if (!wait || (whenHome>=0 && i>=release)) {
      if (blue===0 && br) {blue=1;whenSent=i;}
      if (blue===1 && bl) blue=2;
    }
    return {h,red,blue};
  });
  const outcome=blue<2 ? '未归' : whenHome<0 || whenSent<whenHome ? '偶遇':'来回';
  return {history,red,blue,outcome,whenHome,whenSent};
}
const cache = new Map();
function checkTrips(triple,j) {
  const key = triple[0].code.slice(2)+triple[1].code+triple[2].code.slice(0,2);
  if (cache.has(key)) return cache.get(key);
  const shifts = j[1].map((_,i) => j.findIndex(s=>s[i])-1);
  assert.deepEqual(R.route(triple),[[shifts[0],shifts[2]],[shifts[3],shifts[1]]]);
  const stats = [];
  for (const mode of ['cross','reply']) {
    const ok=[];
    for (const path of paths) {
      const expected = byHand(j,path,mode==='reply');
      assert.deepEqual(R.trace(triple,path,mode),expected);
      if (expected.red===2 && expected.blue===2) ok.push(path);
      if (mode==='reply') {
        for (const at of [1,2,3,4,Infinity])
          assert.deepEqual(R.trace(triple,path,mode,at),byHand(j,path,true,at));
      }
    }
    assert(ok.length);
    const min = ok[0].length;
    assert.deepEqual(R.shortest(triple,mode),ok.filter(p=>p.length===min));
    stats.push(min-1);
  }
  const delivered = p => {
    const {red,blue}=byHand(j,p,false);
    return Number(red===2)*2+Number(blue===2);
  };
  stats.push(delivered([0,1,-1])!==delivered([0,-1,1]));
  cache.set(key,stats);
  return stats;
}

let triples=0,pairs=0,same=0,orderChanges=0,timingChanges=0;
const cross=[0,0,0,0], reply=[0,0,0,0,0], candidateCounts=[0,0,0,0];
for (const a of cards) for (const c of cards) {
  if (a===c) continue;
  pairs++;
  const rest=cards.filter(w=>w!==a && w!==c);
  const x={code:R.borrow(a,c)}, y={code:R.borrow(c,a)};
  assert.equal(red(x),red(a));assert.equal(blue(x),blue(c));
  assert.equal(red(y),red(c));assert.equal(blue(y),blue(a));
  assert.equal(R.borrow(x,y),a.code);assert.equal(R.borrow(y,x),c.code);
  const left=rest.filter(w=>w.code===x.code),right=rest.filter(w=>w.code===y.code);
  if (a.code===c.code) {
    same++;assert.equal(left.length,1);assert.deepEqual(left,right);
  } else {
    assert(left.length && right.length && left.every(w=>!right.includes(w)));
  }
  const groups = new Map();
  for (const b of rest) {
    const r=[a,b,c], j=joints(r), bits=j[1].map(Number).join('');
    assert.equal(R.seams(r),bits);
    assert.equal(R.required(a,c,bits),b.code);
    const turned=R.seat(r,true);
    assert.equal(R.seams(turned),reverse(bits));
    assert.deepEqual(turned.map(s=>s.name),[c.other,b.other,a.other]);
    assert.deepEqual(turned.map(s=>s.code),[c,b,a].map(w=>reverse(w.code)));
    assert.equal(turned[0].heart,c.desire);
    assert.equal(turned[1].hand,b.way);
    assert.equal(turned[2].show,a.reply);
    if (!groups.has(bits)) groups.set(bits,[]);
    groups.get(bits).push(b);
    const [n,m,changed]=checkTrips(r,j);
    cross[n]++; reply[m]++; orderChanges+=Number(changed); timingChanges+=Number(n!==m);
    triples++;
  }
  assert.equal(groups.size,16);
  for (const [bits,list] of groups) {
    assert(list.length>=1 && list.length<=3);
    assert.deepEqual(R.candidates(cards,a,c,bits),list);
    assert.equal(new Set(list.map(w=>w.code)).size,1);
    candidateCounts[list.length]++;
  }
}
assert.equal(pairs,2256);assert.equal(same,96);assert.equal(triples,103776);
assert.equal(cache.size,256);
assert.deepEqual(cross,[6504,27198,50064,20010]);
assert.deepEqual(reply,[6504,12402,36654,33282,14934]);
assert.equal(orderChanges,23436);assert.equal(timingChanges,45954);
assert.deepEqual(candidateCounts,[0,96,4320,31680]);
assert.equal(R.seams(row(28,19,13)),'1100');
assert.deepEqual(R.candidates(cards,cards[27],cards[12],'1100'),row(19,20,21));
assert.equal(R.seams(row(7,27,1)),'1111');
assert.deepEqual(R.shortest(row(9,19,13),'reply'),[[0,1,-1,1,-1]]);
assert.deepEqual(R.shortest(row(11,28,37),'reply'),[[0,1,0,1]]);
for (const [boat,result] of [[25,'来回'],[9,'来回'],[28,'偶遇']])
  assert.equal(R.trace(row(30,boat,37),[0,-1,1]).outcome,result);
console.log({pairs, same, triples, candidateCounts, cross, reply, orderChanges, timingChanges});
console.log('✓ 两席、反查、借耳与摆渡均通过。共复核 256 种内侧口形，逐形检查 31 条走法。');
