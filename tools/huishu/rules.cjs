// 实体牌的接缝、转席与摆渡规则，供组合检验使用。
'use strict';
const height = port => Number(port === '事');
const invert = port => port === '言' ? '事' : '言';
const stops = [-1, 0, 1];                   // 从朱席看，上、平、下
// 四道口都从朱席记录。左缝朱青、右缝朱青。转席观察时整串倒读。
function seams([a, b, c]) {
  const fixed = a.code.slice(2) + c.code.slice(0, 2);
  return [...b.code].map((p, i) => p === fixed[i] ? '1' : '0').join('');
}

function required(a, c, bits) {
  if (!/^[01]{4}$/.test(bits)) throw new RangeError('需要四个通断');
  return [...(a.code.slice(2) + c.code.slice(0, 2))]
    .map((p, i) => bits[i] === '1' ? p : invert(p)).join('');
}

function candidates(pool, a, c, bits) {
  const code = required(a, c, bits);
  return pool.filter(w => w.id !== a.id && w.id !== c.id && w.code === code);
}

function borrow(a, b) {
  return a.code[0] + b.code[1] + a.code[2] + b.code[3];
}

function seat(row, green) {
  const line = green ? row.slice().reverse() : row;
  return line.map(w => green ? {
    raw: w, name: w.other, verse: w.echo, code: [...w.code].reverse().join(''),
    heart: w.desire, hand: w.way, show: w.reply, cost: w.risk, ask: w.hinge
  } : {
    raw: w, name: w.name, verse: w.verse, code: w.code,
    heart: w.heart, hand: w.hand, show: w.send, cost: w.cost, ask: w.ask
  });
}

// 每色按箭头顺序，先进入中牌，再送到对岸。
function route([a, b, c]) {
  const aa = [...a.code].map(height), bb = [...b.code].map(height), cc = [...c.code].map(height);
  return [[aa[2] - bb[0], cc[0] - bb[2]], [cc[1] - bb[3], aa[3] - bb[1]]];
}

function advance(route, progress, h) {
  let n = progress;
  while (n < 2 && route[n] === h) n++;
  return n;
}

// cross 用于两件已存在的事。reply 要等朱先达，release 为允许青启程的最早停点编号。
// release 为 Infinity 时没有回音。0 表示推演「朱一到就有答复」。
function trace(row, path, mode = 'cross', release = 0) {
  const r = route(row);
  let red = 0, blue = 0, whenSent = -1, whenHome = -1;
  const history = path.map((h, i) => {
    if (!stops.includes(h)) throw new RangeError('无此停点');
    red = advance(r[0], red, h);
    if (red === 2 && whenHome < 0) whenHome = i;
    if (mode === 'cross' || (red === 2 && i >= release)) blue = advance(r[1], blue, h);
    if (blue > 0 && whenSent < 0) whenSent = i;
    return { h, red, blue };
  });
  let outcome = '未归';
  if (blue === 2) outcome = whenHome >= 0 && whenHome <= whenSent ? '来回' : '偶遇';
  return { history, red, blue, outcome, whenHome, whenSent };
}

// 搜索最少停靠次数，保留并列走法。总共至多跨四道缝。
function shortest(row, mode = 'cross') {
  let paths = [[0]];
  for (let n = 0; n <= 4; n++) {
    const winners = paths.filter(path => {
      const {red, blue} = trace(row, path, mode);
      return red === 2 && blue === 2;
    });
    if (winners.length) return winners;
    paths = paths.flatMap(path => stops.filter(h => h !== path[path.length - 1]).map(h => path.concat(h)));
  }
  throw new Error('四缝未能走完');
}

module.exports = {seams,required,candidates,borrow,seat,route,trace,shortest};
