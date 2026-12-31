(async()=>{const b=await require('playwright-core').chromium.launch({channel:'chrome'});try{let p=await b.newPage();p.on('pageerror',e=>console.log(e.message));await p.goto(require('node:url').pathToFileURL(__dirname + '/index.html').href);for(let i=21;i<25;i++){await p.evaluate(i=>draw(i),i);await p.click('#card summary');await p.click('#tryfix');await p.waitForTimeout(650);const f=p.frames()[1],check=async t=>{if(!(await f.locator('body').innerText()).includes(t))throw Error(t)};
if(i===21){await f.locator('input').fill(' METER ');await check('2 matches')}
if(i===22){let note=f.getByLabel('Note for Meter read');await note.fill('test');await f.getByText('Reverse').click();if(await note.inputValue()!=='test')throw Error('note')}
if(i===23){await f.getByText('B',{exact:true}).click();await p.waitForTimeout(1600);await check('Ticket B')}
if(i===24){await f.locator('input').fill('0');await f.locator('button').click();await p.waitForTimeout(1400);await check('Saved 0')}
console.log('passed',i)}}finally{await b.close()}})()
