import json,base64,pathlib
items=[]
def add(group,title,q,a,code='',fix='',test=''):
 items.append(dict(group=group,title=title,q=q,a=a,code=code,fix=fix,test=test))
def qa(t,q,a):add('Interview',t,q,a)
qa('Render vs. commit','What causes a component to render? Does every render change the DOM?','A render calls components to calculate the next UI. State updates, a parent rendering, or a context value changing can trigger it. React commits the necessary DOM changes afterward. Rendering must stay pure because React can repeat or abandon it. I put a Save request in the click handler, never in render.')
qa('State snapshots','After setCount(count + 1), what does console.log(count) print in the same handler?','The old value. Each render creates a snapshot and its handlers close over it. A setter queues work for a future render. React batches updates. When the next value depends on previous state, I use setCount(c => c + 1). Awaiting a setter does not wait for a commit.')
qa('Choosing state','A ticket table has rows, a search term, visible rows and a visible count. Which belong in state?','Keep the source rows and search term. Derive the filtered list and its length during render. Duplicating them in state creates synchronization bugs and extra renders. For shared filters, lift state to the closest common parent or put shareable filters in the URL.')
qa('Effects and cleanup','When should you use an effect? What belongs in its dependency array?','Use an effect to synchronize with an external system such as a subscription. Include reactive values read by the effect. React compares dependencies with Object.is, cleans up the previous synchronization before restarting it, and cleans up on unmount. An empty array is appropriate only when no changing reactive values are needed.')
qa('Strict Mode','Why might I see two requests during development?','With Strict Mode at the root, React runs an extra setup and cleanup cycle for effects in development. Check cleanup, ignore obsolete results and use request caching where appropriate. Keep user-triggered writes in event handlers. Cancelling a request cannot guarantee the server rolled it back.')
qa('Hooks and refs','Where can you call useState? When would you use useRef instead?','Call useState and ordinary hooks at the top level of a component or custom hook, before conditional returns. React relies on consistent call order. A ref persists between renders without triggering one. Use it for focus, a timer handle or an in-flight guard. Use state for values shown on screen.')
qa('Forms','How would you implement a controlled meter-reading input?','Use a string value and update it synchronously in onChange. Start with an empty string so the input stays controlled. Keep partial input while typing. On submit, reject blanks, parse and validate the allowed range, then validate again on the server. Associate a label and describe errors accessibly.')
qa('Keys and identity','Why does a note appear on the wrong row after sorting?','React uses type, position and keys to match children. An index key can keep a row’s local state at its old position when the data moves. Use a stable record ID unique among siblings. A new random key every render remounts the row and loses focus. Deliberately change a key to reset a detail form.')
qa('Performance','Typing in a filter feels slow. Do you add useMemo and useCallback everywhere?','First reproduce it and profile the slow interaction. Keep input state local and check for unnecessary effects. useMemo caches a calculation, useCallback caches a function identity and memo can skip a child render when props are unchanged. New object props can defeat memo. For thousands of rows consider virtualization or server filtering. Measure again.')
qa('API contract','How would you connect React to a .NET service returning work orders?','Agree on IDs, nullability, pagination and error responses. TypeScript types disappear at runtime, so validate uncertain JSON at the boundary. Check response.ok because fetch can resolve on HTTP errors. Distinguish loading, empty, error and success. Protect against stale responses and enforce authorization on the API.')
qa('TypeScript','How would you prevent a screen from being both loading and failed?','Use a discriminated union: type Result<T> = {status:"loading"} | {status:"error"; message:string} | {status:"ready"; data:T}. Narrow on status before accessing fields. An empty list is a valid ready result. Add a separate refreshing state if old data stays visible.')
qa('Testing and support','A customer reports duplicate submissions. How do you investigate?','Reproduce double clicks, Enter, slow networks and retries. Correlate browser requests with server logs using a request ID. Check for both onClick and onSubmit handlers. Use one submission path and a pending guard, plus a server-side idempotency key for retries. Test failure recovery and verify one business record, not just one visible toast.')
qa('Project walkthrough','How would you explain a React project to an interviewer?','Choose one workflow. Describe the user problem, component boundaries, state ownership, a failure case and the test that protects it. Explain one trade-off you would reconsider.')
def bug(t,q,c,a,f):add('Code review',t,q,a,c,f)
bug('Three increments','Predict the result starting at zero. Make it increase by three.',"""function addThree() {
  setCount(count + 1);
  setCount(count + 1);
  setCount(count + 1);
}""",'All three replacements use the same snapshot, so the result is 1. Queue updater functions or use one updater adding 3.',"""function addThree() {
  setCount(c => c + 3);
}""")
bug('Invisible edits','Why might the table stay unchanged?',"""rows.find(r => r.id === id).done = true;
setRows(rows);""",'The array and its nested record were mutated. React may skip the update because the reference is unchanged. A missing ID also throws. Replace only the affected record.',"""setRows(prev => prev.map(r =>
  r.id === id ? {...r, done: true} : r
));""")
bug('A frozen timer','Why does the timer stop at 1? What happens after navigation?',"""useEffect(() => {
  setInterval(() => setSeconds(seconds + 1), 1000);
}, []);""",'The callback captures the initial seconds. The interval also survives unmount. Use a functional update and release the timer.',"""useEffect(() => {
  const timer = setInterval(
    () => setSeconds(s => s + 1), 1000
  );
  return () => clearInterval(timer);
}, []);""")
bug('A stale search','What if new rows arrive while the query stays the same?',"""useEffect(() => {
  setVisible(rows.filter(r => r.name.includes(query)));
}, [query]);""",'The effect misses rows. Both inputs are already available, so remove the extra state and the effect.',"""const visible = rows.filter(r =>
  r.name.includes(query)
);""")
bug('Hook order','Why does this fail when the user logs in?',"""function Profile({user}) {
  if (!user) return null;
  const [open, setOpen] = useState(false);
  return <Card user={user} open={open} />;
}""",'The early return changes which hooks execute. Move hooks above it or put the state in a child that mounts only for a signed-in user.',"""function Profile({user}) {
  const [open, setOpen] = useState(false);
  if (!user) return null;
  return <Card user={user} open={open} />;
}""")
bug('Repeated connections','Why does a chat reconnect on every keystroke?',"""const options = {roomId};
useEffect(() => {
  const socket = connect(options);
  return () => socket.close();
}, [options]);""",'A fresh object fails the dependency identity comparison every render. Build it inside the effect. Assume connect is a stable module import.',"""useEffect(() => {
  const socket = connect({roomId});
  return () => socket.close();
}, [roomId]);""")
bug('The wrong ticket','Why can a slow request replace the selected ticket?',"""useEffect(() => {
  fetch('/tickets/' + id)
    .then(r => r.json()).then(setTicket);
}, [id]);""",'Requests can finish out of order. Ignore results from earlier effects, including errors. Also handle HTTP errors and loading. AbortController can additionally stop unnecessary network work.',"""useEffect(() => {
  let active = true;
  setState({status: 'loading'});
  async function load() {
    try {
      const r = await fetch('/tickets/' + encodeURIComponent(id));
      if (!r.ok) throw Error('HTTP ' + r.status);
      const data = await r.json();
      if (active) setState({status: 'ready', data});
    } catch (e) {
      if (active) setState({status: 'error', message: String(e)});
    }
  }
  load();
  return () => { active = false; };
}, [id]);""")
bug('Unsafe rendering','A reviewer sees this in an AI-generated change. What would you flag?',"""<div dangerouslySetInnerHTML={{__html: ticket.note}} />
<button onClick={closeTicket(ticket.id)}>Close</button>""",'Untrusted HTML can execute unwanted code. Render ordinary text. The second line invokes the action during render instead of passing a handler. Check permissions on the server as well.',"""<div>{ticket.note}</div>
<button type="button" onClick={() => closeTicket(ticket.id)}>
  Close
</button>""")
def lab(t,q,a,c,f,test):add('Live practice',t,q,a,c,f,test)
data="""const initial = [
  {id: 17, name: 'Meter read', done: false},
  {id: 21, name: 'Meter repair', done: true},
  {id: 34, name: 'Site visit', done: false}
];
"""
lab('Work order filter','10 min · Build a case-insensitive, trimmed search. Show the count, an empty message and an accessible input.','Keep only the query in state. Derive the results and use stable IDs.',data+"""function App() {
  return <div>Show work orders here</div>;
}""",data+"""function App() {
  const [q,setQ] = useState('');
  const visible = initial.filter(r =>
    r.name.toLowerCase().includes(q.trim().toLowerCase())
  );
  return <>
    <label>Search <input value={q}
      onChange={e => setQ(e.target.value)} /></label>
    <p role="status">{visible.length} matches</p>
    {!visible.length && <p>No work orders</p>}
    <ul>{visible.map(r => <li key={r.id}>{r.name}</li>)}</ul>
  </>;
}""",'Blank → 3. “ METER ” → 2. “xyz” → 0 and a message. Clear → 3.')
c=data+"""function App() {
  const [rows,setRows] = useState(initial);
  function toggle(id) {
    rows.find(r => r.id === id).done ^= 1;
    setRows(rows);
  }
  return <>
    <button onClick={() => setRows(rows.reverse())}>Reverse</button>
    {rows.map((r,i) => <p key={i}>
      <label><input type="checkbox" checked={!!r.done}
        onChange={() => toggle(r.id)} />{r.name}</label>
      <input aria-label={'Note for '+r.name} placeholder="Note"/>
    </p>)}
  </>;
}"""
lab('Repair the checklist','10 min · Fix toggling, reversal and notes that move to the wrong work order.','Copy before reversing. Update objects immutably. Store identity in the key so the uncontrolled note stays with the row.',c,c.replace('rows.find(r => r.id === id).done ^= 1;\n    setRows(rows);','setRows(prev => prev.map(r =>\n      r.id === id ? {...r, done: !r.done} : r\n    ));').replace('setRows(rows.reverse())','setRows(prev => [...prev].reverse())').replace('key={i}','key={r.id}').replace('(r,i)','r'),'Type a note on Meter read. Toggle it twice. Reverse twice. The note must stay with Meter read.')
c="""function lookup(id) {
  return new Promise((resolve,reject) => setTimeout(() =>
    id === 'C' ? reject(Error('Unavailable')) : resolve('Ticket '+id),
    id === 'A' ? 1500 : 150));
}
function App() {
  const [id,setId] = useState('A');
  const [text,setText] = useState('');
  useEffect(() => {
    lookup(id).then(setText).catch(e => setText(e.message));
  }, [id]);
  return <>
    {['A','B','C'].map(x =>
      <button key={x} onClick={() => setId(x)}>{x}</button>)}
    <p>Selected: {id}</p><p role="status">{text}</p>
  </>;
}"""
lab('Race the network','12 min · Handle loading and errors. Prevent an old response from replacing the selected ticket.','Each effect owns its own active flag. Cleanup invalidates that particular request. The fake API does not support abort.',c,c.replace('lookup(id).then(setText).catch(e => setText(e.message));',"""let active = true;
    setText('Loading…');
    lookup(id).then(value => {
      if (active) setText(value);
    }).catch(e => {
      if (active) setText(e.message);
    });
    return () => { active = false; };"""),'Run and immediately click B. Wait two seconds. B must remain. Click C for an error, then B to recover.')
c="""const save = n => new Promise(resolve =>
  setTimeout(() => resolve('Saved '+n), 800));
function App() {
  return <form onSubmit={e => e.preventDefault()}>
    <label>Reading <input /></label>
    <button>Save</button>
  </form>;
}"""
lab('Meter submission','15 min · Accept whole numbers from 0 to 99999. Reject blank input. Show status and prevent repeat submits while saving.','Use one form handler, check pending, validate before conversion and restore controls in finally. For persistent writes also discuss server validation and idempotency.',c,c[:c.index('  return <form')]+"""  const [raw,setRaw] = useState('');
  const [busy,setBusy] = useState(false);
  const [status,setStatus] = useState('');
  async function submit(e) {
    e.preventDefault();
    if (busy) return;
    if (!/^[0-9]+$/.test(raw.trim()) || Number(raw)>99999)
      return setStatus('Enter a whole number from 0 to 99999');
    setBusy(true);
    setStatus('Saving…');
    try { setStatus(await save(Number(raw))); }
    catch { setStatus('Save failed. Try again.'); }
    finally { setBusy(false); }
  }
  return <form onSubmit={submit}>
    <label>Reading <input value={raw} disabled={busy}
      onChange={e => {setRaw(e.target.value);setStatus('')}} /></label>
    <button disabled={busy}>Save</button>
    <p role="status">{status}</p>
  </form>;
}""",'Try blank, 0, -1, 2.5, 99999 and 100000. Press Enter and double-click Save. To simulate failure replace resolve => with (resolve, reject) => and resolve( with reject(.')
def b(p):return base64.b64encode(pathlib.Path(p).read_bytes()).decode()
out=open('template.html').read().replace('DATASET',json.dumps(items)).replace('BABELDATA',b('node_modules/@babel/standalone/babel.min.js')).replace('REACTDATA',b('runtime.min.js'))
pathlib.Path('index.html').write_text(out)
