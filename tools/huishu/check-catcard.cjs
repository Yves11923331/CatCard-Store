// Temporary browser profile, simulated Android file picker. Opt in to read the published store.
'use strict';
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const {chromium}=require('playwright-core');
const root=path.resolve(__dirname,'../..');
const www=process.env.CATCARD_WWW;
if (!www) throw new Error('CATCARD_WWW should point to CatCard app/www');
const entry=JSON.parse(fs.readFileSync(path.join(root,'catalog.json'))).decks.find(d=>d.id==='huishu');
const deck=JSON.parse(fs.readFileSync(path.join(root,'decks/huishu/deck.json')));
const failures=[];
const live=process.env.CATCARD_STORE_LIVE==='1';
(async()=>{
const browser=await chromium.launch({executablePath:process.env.CHROMIUM,args:['--disable-dev-shm-usage','--no-sandbox','--disable-gpu']});
try {
  for (const how of ['shop','zip']) {
    const page=await browser.newPage({viewport:{width:390,height:844},isMobile:true,hasTouch:true,locale:'zh-CN',reducedMotion:'reduce'});
    const snap=async label=>{if(process.env.SHOT_DIR)await page.screenshot({path:path.join(process.env.SHOT_DIR,how+'-'+label+'.png')});};
    let offline=false,packages=0,catalogs=0;
    page.setDefaultTimeout(live?60000:16000);
    page.on('pageerror',e=>{failures.push(e.message);console.error(e.message);});
    await page.route('**/*',async r=>{
      const u=new URL(r.request().url());
      const shop=u.hostname==='yves11923331.github.io'&&u.pathname.startsWith('/CatCard-Store/');
      if (shop&&(offline||how==='zip')) return r.abort();
      if (!shop&&u.hostname!=='localhost')return r.abort();
      if(shop) {
        if(u.pathname.endsWith('/catalog.json'))catalogs++;
        if(u.pathname==='/CatCard-Store/'+entry.pack)packages++;
        if(live) {
          if(r.request().method()!=='GET')return r.abort();
          return r.continue();
        }
      }
      const base=shop?root:www;
      const file=path.resolve(base,decodeURIComponent(u.pathname.slice(shop?'/CatCard-Store/'.length:1))||'index.html');
      if(!file.startsWith(base+'/')||!fs.existsSync(file))return r.fulfill({status:404,body:''});
      return r.fulfill({path:file,headers:{'access-control-allow-origin':'*'}});
    });
    await page.addInitScript(()=>{
      ['moka.tut.pull.v1','moka.tut.pull.zhouyi.v1','moka.tut.zhouyi.v1','moka.tut.reset'].forEach(k=>localStorage.setItem(k,'1'));
      Object.defineProperty(navigator,'onLine',{get:()=>!localStorage.simOffline});
    });
    const boot=async()=>{
      await page.goto('http://localhost/');
      await page.waitForSelector('#crystal-dice .cr-roll',{state:'attached'});
      await page.waitForSelector('#splash',{state:'hidden'});
    };
    const go=v=>page.evaluate(v=>MoKa.app.gotoScene(v),v);
    try {
      await boot();
      if (how==='shop'){
        await go('shop');
        await page.waitForSelector('[data-shop-toggle="huishu"]');
        await page.click('[data-shop-refresh]');
        await page.waitForFunction(()=>!MoKa.shop._state.syncing);
        assert(catalogs>=2);
        await page.click('[data-shop-toggle="huishu"]');
        await page.locator('[data-shop-install="huishu"]').scrollIntoViewIfNeeded();
        await snap('preview');
        await page.click('[data-shop-install="huishu"]');
        await page.waitForFunction(()=>!MoKa.shop._state.syncing&&!MoKa.shop._state.busy);
      }else{
        await go('library');
        const b64=fs.readFileSync(path.join(root,entry.pack)).toString('base64');
        await page.evaluate(b=>{window.LotFile={pickImport:()=>true,getImportStatus:()=>'done',getImportBinaryBase64:()=>b};},b64);
        await page.click('#btn-new-deck');
        await page.getByText('导入',{exact:true}).filter({visible:true}).first().click();
      }
      await page.waitForFunction(()=>MoKa.data.listDeckSummaries().some(d=>d.name==='洄书'));
      const saved=await page.evaluate(()=>MoKa.data.flushPersist());
      assert(saved.ok&&!saved.unresolvedImgs);
      assert.equal(packages,+(how==='shop'));
      await page.evaluate(()=>{localStorage.simOffline='1';});
      offline=true;
      await boot();
      await page.waitForFunction(()=>{
        const d=MoKa.data.listDecks().find(d=>d.name==='洄书');
        return d&&d.cards.length===48&&d.cards.every(c=>c.image?.startsWith('data:image/'))&&d.backImage?.startsWith('data:image/');
      });
      const result=await page.evaluate(async ()=>{
        const d=MoKa.data.listDecks().find(d=>d.name==='洄书');
        const sizes=[];
        for (const src of [d.backImage,...d.cards.map(c=>c.image)]) {
          const i=new Image();i.src=src;await i.decode();sizes.push([i.naturalWidth,i.naturalHeight]);
        }
        return {id:d.id,count:d.cards.length,images:sizes,rev:d.useRev,store:d.storeId||null,
          border:[d.backEdge,d.faceEdge],names:d.cards.map(c=>[c.name,c.keyword,c.meaning,c.nameOn,c.kwOn])};
      });
      assert.equal(result.store,how==='shop'?'huishu':null);
      assert.deepEqual(result.images,Array(49).fill([1080,1620]));
      assert.equal(result.rev,false);
      assert.deepEqual(result.border,[false,false]);
      assert.deepEqual(result.names,deck.cards.map(c=>[c.name,c.keyword,c.meaning,false,false]));
      await go('table');
      await page.evaluate(id=>MoKa.table.playDeck(id),result.id);
      if(how==='shop'){
        await page.evaluate(()=>{
          const names=['留席','松线','合扇'];
          MoKa.random.pick=arr=>{const name=names.shift();return arr.find(c=>c.name===name);};
        });
      }
      for(let j=0;j<3;j++){
        await page.click('.pile-item.is-active');
        await page.waitForTimeout(410);
        const card=page.locator('#desk-canvas .tcard').last();
        const b=await card.boundingBox();
        await card.click();
        await page.waitForTimeout(355);
        const endX=195+(j-1)*b.width;
        await page.mouse.move(b.x+b.width/2,b.y+b.height/2);
        await page.mouse.down();await page.mouse.move(endX,345,{steps:10});await page.mouse.up();
        await page.waitForTimeout(300);
      }
      const table=await page.evaluate(()=>MoKa.table.snapshot_());
      assert.equal(table.tableCards,3);
      assert.equal(new Set(table.tableCardIds).size,3);
      assert.equal(await page.locator('#desk-canvas .tcard.flipped').count(),3);
      await snap('table');
      await page.locator('#desk-canvas .tcard').nth(1).click();
      await page.waitForSelector('#meaning-layer:not(.is-hidden)');
      const body=await page.textContent('.meaning-body');
      assert(body.includes('三张顶齐')&&body.includes('心愿')&&body.includes('同形'));
      if (how==='shop')assert.equal(await page.textContent('.mh-name'),'松线');
      await snap('meaning');
      await page.click('#mh-face');
      await page.waitForTimeout(370);await snap('zoom');
      console.log(how,live&&how==='shop'?'(Pages)':'(local)','✓ install, persistent offline reload, 49/49 image decodes, 48/48 texts, three draws, flip, drag, definition and zoom');
    }catch(error){
      console.error(error);
      if (page.isClosed()) throw error;
      await snap('error').catch(() => {});
      console.log((await page.locator('body').innerText().catch(() => '')).slice(-660));
      throw error;
    }finally{await page.close();}
  }
  assert.deepEqual(failures,[]);
}finally {await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
