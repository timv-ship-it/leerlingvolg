window.DB=JSON.parse(sessionStorage.DB||'null')||{students:[{id:'s1',naam:'Sam',token:'a'.repeat(30),actief:true,kanaal:'whatsapp'},{id:'s2',naam:'Lotte',token:'b'.repeat(30),actief:true,kanaal:'mail'}],exercises:[{id:'e1',naam:'Fills met BD 2',cat:'Fills',pad:'x.pdf',created_at:'2020-01-01'}],sheets:[],exercise_requests:[],exercise_status:[],songs:[],lessons:[],lesson_private:[],lesson_items:[],catalog:[]};
window.UP=[];let n=0;const save=()=>sessionStorage.DB=JSON.stringify(DB);
class Q{constructor(t){this.t=t;this.f=[];this.op='select'}
 select(s){this.sel=s;return this}order(){return this}range(a,b){this.r=[a,b];return this}single(){this.one=1;return this}
 eq(k,v){this.f.push(r=>r[k]===v);return this}in(k,v){this.f.push(r=>v.includes(r[k]));return this}
 insert(d){this.op='insert';this.d=d;return this}update(d){this.op='update';this.d=d;return this}delete(){this.op='delete';return this}upsert(d,o){this.op='upsert';this.d=d;this.o=o||{};return this}
 then(a,b){return Promise.resolve(this.run()).then(a,b)}
 run(){if(window.FAIL===this.t+':'+this.op)return{data:null,error:{message:'nep fout'}};const T=DB[this.t];const m=r=>this.f.every(f=>f(r));let out;
  const pk={lesson_private:['lesson_id'],exercise_status:['student_id','exercise_id'],catalog:['bron']}[this.t];
  const add=d=>{const r={id:this.t+(++n)+Math.random().toString(36).slice(2),created_at:new Date().toISOString(),...(this.t==='catalog'?{zichtbaar:true,sheet_id:null}:{}),...d};T.push(r);return r};
  if(this.op==='insert')out=[].concat(this.d).map(add);
  else if(this.op==='upsert')out=[].concat(this.d).map(d=>{const e=T.find(r=>pk.every(k=>r[k]===d[k]));if(e){if(!this.o.ignoreDuplicates)Object.assign(e,d);return e}return add(d)});
  else if(this.op==='update'){out=T.filter(m);out.forEach(r=>Object.assign(r,this.d))}
  else if(this.op==='delete'){out=T.filter(m);DB[this.t]=T.filter(r=>!m(r))}
  else{out=T.filter(m).map(r=>({...r}));if(this.r)out=out.slice(this.r[0],this.r[1]+1);
   if(this.t==='lessons')out.reverse().forEach(l=>{l.lesson_private=DB.lesson_private.find(p=>p.lesson_id===l.id)||null;l.lesson_items=DB.lesson_items.filter(i=>i.lesson_id===l.id)});
   if(this.t==='songs')out.forEach(x=>x.students={naam:DB.students.find(s=>s.id===x.student_id).naam})}
  save();return{data:this.one?out[0]:out,error:null}}}
window.supabase={createClient:()=>({from:t=>new Q(t),auth:{getSession:async()=>({data:{session:{user:{email:'timvermulst@gmail.com'}}}}),onAuthStateChange(cb){setTimeout(()=>cb('SIGNED_IN'))},signOut:async()=>{}},
 storage:{from:()=>({upload:async(p,f)=>{UP.push([p,f.name]);return{error:null}},remove:async p=>{UP.push(['weg',p[0]])},createSignedUrl:async()=>({data:{signedUrl:'about:blank'}})})},
 rpc:async(f,a)=>{const s=DB.students.find(x=>x.token===a.p_token);if(f==='student_page')return{data:{naam:s.naam,lessen:DB.lessons.filter(x=>x.student_id===s.id).reverse().map(l=>({...l,items:[]})),nummers:DB.songs.filter(x=>x.student_id===s.id).map(x=>({...x,blad_pad:null})),oefeningen:[]}};
  if(f==='student_catalog')return{data:DB.catalog.filter(c=>c.zichtbaar).map(c=>({id:c.id,naam:c.naam,mijn:DB.songs.some(x=>x.student_id===s.id&&x.catalog_id===c.id)}))};
  if(f==='suggest_catalog'){const c=DB.catalog.find(c=>c.id===a.p_id);DB.songs.push({id:'w'+(++n),student_id:s.id,titel:c.naam,artiest:'',status:'wens',aangedragen:true,catalog_id:c.id});save();return{data:'ok'}}return{data:'ok'}}})};
window.showDirectoryPicker=async o=>{const r=await navigator.storage.getDirectory();return r.getDirectoryHandle(o.id==='bladmuziek'?'Nummers PDF':'Oefeningen PDF',{create:true})};
window.zet=async(map,pad)=>{let d=await(await navigator.storage.getDirectory()).getDirectoryHandle(map,{create:true});const p=pad.split('/');const f=p.pop();for(const x of p)d=await d.getDirectoryHandle(x,{create:true});const w=await(await d.getFileHandle(f,{create:true})).createWritable();await w.write('%PDF');await w.close()};
