"use strict";
const $=id=>document.getElementById(id), root="/album-yonetimi/";
const E=(tag,text,cl)=>{const el=document.createElement(tag);if(text!=null)el.textContent=text;if(cl)el.className=cl;return el};
const fold=s=>String(s??"").toLocaleLowerCase("tr").replace(/ı/g,"i").normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const state=new Map(), selected=new Set(), groups=[];
let active="", page=0, results=[], busy=false, generation=0, operations=[], allLoaded=false, draft=null;
function button(label,handler){const b=E("button",label);b.type="button";b.onclick=handler;return b;}
function say(s,error=false){$("message").textContent=s;$("message").className=error?"error":"";}
function count(){return [...state.values()].reduce((n,a)=>n+a.count,0)}
async function load(a){
 if(a.rows) return a.rows;
 if(a.loading)return a.loading;
 a.loading=(async()=>{const chunks=await Promise.all((a.files||[]).map(async p=>{const r=await fetch(p,{cache:"no-store"});if(!r.ok)throw Error(a.name+" yüklenemedi");const d=await r.json();if(!Array.isArray(d))throw Error("Albüm verisi geçersiz");return d;}));const rows=chunks.flat();if(rows.length!==a.count)throw Error(a.name+" güncelleniyor; sayfayı yenile");a.rows=rows;return rows;})();
 try{return await a.loading}finally{a.loading=null}
}
async function loadAll(ticket){
 const al=[...state.values()];let next=0,done=0;
 const worker=async()=>{while(next<al.length){const a=al[next++];await load(a);done++;if(ticket===generation)$("albumMeta").textContent="Albümler taranıyor: "+done+" / "+al.length;}};
 await Promise.all(Array.from({length:5},worker));allLoaded=true;
}
function keyOf(a,i){return a.key+":"+i}
function pick(a,i){const key=keyOf(a,i);if(selected.has(key))selected.delete(key);else selected.add(key);renderSelection();}
function setButtons(){
 const has=state.has(active), any=selected.size>0;
 for(const id of ["rename","deleteAlbum","merge"])$(id).disabled=busy||!has;
 for(const id of ["move","copy","remove"])$(id).disabled=busy||!any;
 $("create").disabled=busy;$("all").disabled=busy||!results.length;$("pageAll").disabled=busy||!results.length;$("clear").disabled=!any;
 $("undo").disabled=busy||!groups.length;$("reset").disabled=busy||!groups.length;$("save").disabled=busy||!operations.length;
}
function renderSelection(){
 $("selection").textContent=selected.size.toLocaleString("tr-TR")+" fotoğraf seçili";
 for(const card of $("grid").children){const yes=selected.has(card.dataset.key);card.classList.toggle("selected",yes);card.querySelector("[data-tick]").textContent=yes?"✓":"";card.querySelector(".select-photo").setAttribute("aria-pressed",String(yes));}
 setButtons();
}
function renderAlbums(){
 const q=fold($("albumQuery").value), panel=$("albums");panel.replaceChildren();
 for(const a of state.values())if(fold(a.name+" "+a.place+" "+a.key).includes(q)){
  const b=button("",()=>choose(a.key));b.className="album"+(a.key===active?" active":"");b.append(E("span",a.name),E("strong",a.count.toLocaleString("tr-TR")));panel.append(b);}
 $("loadStatus").textContent=state.size.toLocaleString("tr-TR")+" albüm · "+count().toLocaleString("tr-TR")+" fotoğraf"+(operations.length?" · Taslak":"");
 for(const id of ["dest","mergeDest"]){
  const s=$(id),old=s.value;s.replaceChildren(E("option","Hedef albüm seç"));
  for(const a of state.values()){if(id==="mergeDest"&&a.key===active)continue;const o=E("option",a.name+" ("+a.count+")");o.value=a.key;s.append(o)}
  if([...s.options].some(o=>o.value===old))s.value=old;
 }
}
function choose(k){active=k;$("scope").value="album";$("query").value="";page=0;renderAlbums();draw();}
function view(r,a){$("large").src=r.full||r.src;$("original").href=r.full||r.src;$("details").textContent=[a.name,"No. "+r.id,r.date?"Çekim "+r.date:"",r.posted?"Paylaşım "+r.posted:"",r.caption].filter(Boolean).join(" · ");$("viewer").showModal()}
function pager(id,num){const n=$(id);n.replaceChildren();const prev=button("← Önceki",()=>go(-1)),next=button("Sonraki →",()=>go(1));prev.disabled=page===0;next.disabled=page>=num-1;n.append(prev,E("span","Sayfa "+(page+1)+" / "+num),next)}
function go(delta){page+=delta;renderGrid();$("pt").scrollIntoView({block:"nearest"})}
function renderGrid(){
 const g=$("grid"),size=Number($("size").value),pages=Math.max(1,Math.ceil(results.length/size));page=Math.min(pages-1,Math.max(0,page));const start=page*size;g.replaceChildren();
 for(const obj of results.slice(start,start+size)){
  const {a,r,i}=obj,k=keyOf(a,i),card=E("div",null,"photo");card.dataset.key=k;
  const select=button("",()=>pick(a,i));select.style.cssText="padding:0;border:0;border-radius:0;text-align:left;background:transparent;display:block;width:100%";select.className="select-photo";
  select.setAttribute("aria-label","Fotoğraf "+r.id+" seç");const img=E("img");img.src=r.src;img.loading="lazy";img.decoding="async";img.alt="";
  const tick=E("span",null,"check");tick.dataset.tick="1";const cap=E("div",null,"cap");cap.append(E("b",String(r.id)),E("div",[(r.posted||r.date||""),r.caption||($("scope").value==="all"?a.name:"")].filter(Boolean).join(" · ")));
  select.append(img,tick,cap);const prev=button("🔍",()=>view(r,a));prev.className="preview";prev.setAttribute("aria-label","Fotoğrafı büyüt "+r.id);card.append(select,prev);g.append(card)
 }
 const range=results.length?(start+1)+"–"+Math.min(start+size,results.length)+" / "+results.length.toLocaleString("tr-TR")+" fotoğraf":"Sonuç bulunamadı";
 $("albumMeta").textContent=range;pager("pt",pages);pager("pb",pages);renderSelection()
}
async function draw(){
 const ticket=++generation, isAll=$("scope").value==="all",a=state.get(active);
 $("title").textContent=isAll?"Tüm albümlerde fotoğraf ara":a?.name||"Bir albüm seç";
 if(!isAll&&!a){results=[];renderGrid();return}
 try{
  $("albumMeta").textContent="Fotoğraflar yükleniyor…";$("grid").replaceChildren();
  if(isAll&&!allLoaded)await loadAll(ticket);else if(!isAll)await load(a);
  if(ticket!==generation)return;
  const q=fold($("query").value), list=isAll?[...state.values()]:[a], out=[];
  for(const album of list){for(const [i,r] of (album.rows||[]).entries()){if(fold([r.id,r.caption,r.posted,r.date,album.name,album.place].join(" ")).includes(q))out.push({a:album,r,i});}}
  const sort=$("sort").value;if(sort!=="source")out.sort((x,y)=>String(x.r.posted||x.r.date||"").localeCompare(String(y.r.posted||y.r.date||""))*(sort==="asc"?1:-1));
  results=out;renderGrid()
 }catch(e){if(ticket===generation){results=[];renderGrid();say(e.message,true)}}
}
async function digest(a){
 const json=JSON.stringify([a.name,(await load(a)).map(p=>String(p.id))]);const bytes=await crypto.subtle.digest("SHA-256",new TextEncoder().encode(json));return [...new Uint8Array(bytes)].map(x=>x.toString(16).padStart(2,"0")).join("")
}
function ranges(indices){const arr=[...indices].sort((a,b)=>a-b),parts=[];for(let i=0;i<arr.length;){let j=i;while(j+1<arr.length&&arr[j+1]===arr[j]+1)j++;parts.push(j===i?String(arr[i]):arr[i]+"-"+arr[j]);i=j+1}return parts.join(",")}
function stageBegin(label){return {label,ops:[],back:new Map(),activeBefore:active,order:[...state.keys()]}}
function remember(g,key){if(!g.back.has(key)){const a=state.get(key);g.back.set(key,a?{...a,rows:[...a.rows],loading:null}:null)}}
function restore(g){for(const [key,a] of g.back){if(a)state.set(key,a);else state.delete(key)}const order=g.order.map(k=>[k,state.get(k)]).filter(x=>x[1]);for(const [k,a] of state)if(!g.order.includes(k))order.push([k,a]);state.clear();for(const [k,a] of order)state.set(k,a);active=g.activeBefore;if(!state.has(active))active=state.keys().next().value||""}
function commitGroup(g){if(!g.ops.length)return;groups.push(g);operations.push(...g.ops);selected.clear();page=0;renderAlbums();renderOps();draw()}
function renderOps(){$("pending").textContent=String(operations.length);$("operations").replaceChildren(...groups.map(g=>E("li",g.label)));setButtons()}
async function runMutation(label,fn){
 if(busy)return;busy=true;setButtons();const g=stageBegin(label);
 try{await fn(g);commitGroup(g);say(g.label+" · Taslakta")}catch(e){restore(g);renderAlbums();draw();say(e.message||"İşlem hazırlanamadı",true)}finally{busy=false;setButtons()}
}
function rowsUpdate(a,rows){a.rows=rows;a.count=rows.length}
function groupSelection(){const batches=new Map();for(const s of selected){const split=s.lastIndexOf(":"),k=s.slice(0,split),i=Number(s.slice(split+1));if(!batches.has(k))batches.set(k,new Set());batches.get(k).add(i)}return batches;}
async function transfer(action){
 const target=$("dest").value, batches=groupSelection(), n=selected.size;
 if(action!=="remove"&&!state.has(target))return say("Önce hedef albümü seç",true);
 if(action!=="remove"&&batches.has(target))return say("Hedef albümden seçilenleri çıkar",true);
 if(action==="remove"&&!confirm(n+" fotoğrafı yalnız seçildikleri albümlerden yayından kaldırmak üzere taslağa ekle? Asıl dosyalar korunur."))return;
 await runMutation(n+" fotoğraf "+({move:"taşıma",copy:"kopyalama",remove:"yayından kaldırma"}[action]),async g=>{
  for(const [key,indices] of batches){
   const a=state.get(key);if(!a)throw Error("Albüm değişti");await load(a);remember(g,key);
   const op={op:action,album:key,hash:await digest(a),rows:ranges(indices)};
   if(action!=="remove"){
    const b=state.get(target);await load(b);remember(g,target);op.target=target;op.targetHash=await digest(b);
    const ids=new Set(b.rows.map(p=>String(p.id))), newRows=[...b.rows];for(const i of [...indices].sort((x,y)=>x-y)){const p=a.rows[i];if(!p)throw Error("Geçersiz seçim");if(!ids.has(String(p.id))){newRows.push(p);ids.add(String(p.id))}}
    rowsUpdate(b,newRows);
   }
   if(action!=="copy")rowsUpdate(a,a.rows.filter((r,i)=>!indices.has(i)));g.ops.push(op)
  }
 })
}
async function albumAction(action){
 const a=state.get(active);if(!a)return;
 const name=action==="rename"?prompt("Yeni albüm adı",a.name):null;
 if(action==="rename"&&(!name||name.trim()===a.name))return;
 if(action==="deleteAlbum"&&!confirm(a.name+" albümünü ("+a.count+" fotoğraf) yayından kaldırmak üzere taslağa ekle? Asıl fotoğraf dosyaları korunur."))return;
 const target=$("mergeDest").value,b=state.get(target);if(action==="merge"&&(!b||a===b))return say("Farklı bir hedef albüm seç",true);
 if(action==="merge"&&!confirm(a.name+" albümünü "+b.name+" ile birleştir? Kaynak albüm taslakta kaldırılacak, başka albümlerdeki fotoğraflar korunacak."))return;
 await runMutation(action==="rename"?a.name+" → "+name.trim():action==="merge"?a.name+" → "+b.name+" (birleşim)":a.name+" albümü yayından kaldırma",async g=>{
  await load(a);remember(g,a.key);const op={op:action,album:a.key,hash:await digest(a)};
  if(action==="rename"){op.name=name.trim().slice(0,180);a.name=op.name;}
  else if(action==="merge"){await load(b);remember(g,b.key);op.target=b.key;op.targetHash=await digest(b);const ids=new Set(b.rows.map(p=>String(p.id))),rows=[...b.rows];for(const p of a.rows){if(!ids.has(String(p.id))){rows.push(p);ids.add(String(p.id))}}rowsUpdate(b,rows);state.delete(a.key);active=b.key}
  else{state.delete(a.key);active=state.keys().next().value||""}
  g.ops.push(op)
 })
}
function undo(){
 if(busy||!groups.length)return;
 const g=groups.pop();operations.splice(-g.ops.length);restore(g);selected.clear();renderAlbums();renderOps();draw();say("Son işlem geri alındı")
}
async function createAlbum(){
 const name=prompt("Yeni albüm adı");if(!name||!name.trim())return;const key="admin-"+crypto.randomUUID();await runMutation(name.trim()+" albümü oluşturma",async g=>{remember(g,key);const n=name.trim().slice(0,180);state.set(key,{key,name:n,place:"Objektifimden",count:0,rows:[],files:[]});g.ops.push({op:"create",album:key,name:n});active=key;});
}
function makeRequest(){
 if(!operations.length||busy)return;
 const now=new Date().toISOString().replace(/[-:.]/g,"");const filename=now+"-"+crypto.randomUUID().replaceAll("-","").slice(0,8)+".json";
 const content=JSON.stringify({schema:1,site:"mustafaunal",operations},null,0);draft={filename,content};
 const path="data/album-yonetim-istekleri/"+filename;
 $("requestPath").textContent=path;$("request").value=content;
 const base="https://github.com/MustafaUnalUs/mustafaunal/new/main/data/album-yonetim-istekleri?filename="+encodeURIComponent(filename);
 const url=base+"&value="+encodeURIComponent(content);
 $("commit").href=url.length<7000?url:base;
 $("saveHint").textContent=url.length<7000?"GitHub'da dosya otomatik doldurulur. Değişiklikleri kaydet (Commit changes) düğmesini seç.":"İstek büyük. İçeriği kopyala, GitHub'da açılan dosyaya yapıştırıp Commit changes ile kaydet.";
 $("saveDialog").showModal();
}
async function init(){
 try{const r=await fetch(root+"manifest.json",{cache:"no-store"});if(!r.ok)throw Error("Yönetim verisi henüz yayımlanmadı");const d=await r.json();
 for(const a of d.albums)state.set(a.key,a);
 const h=$("history");for(const req of (d.requests||[]).slice(-5).reverse()){h.append(E("p",(req.status==="applied"?"✓ İşlendi: ":"⚠ Uygulanmadı: ")+req.request+(req.reason?" · "+req.reason:""),req.status==="applied"?"small":"error"))}
 active=state.keys().next().value||"";renderAlbums();renderOps();await draw();
 }catch(e){$("loadStatus").textContent=e.message;say("Yönetim verisi yüklenemedi",true)}
}
$("albumQuery").oninput=renderAlbums;$("query").oninput=()=>{page=0;draw()};$("scope").onchange=()=>{page=0;draw()};$("sort").onchange=()=>{page=0;draw()};$("size").onchange=()=>{page=0;renderGrid()};
$("all").onclick=()=>{for(const {a,i} of results)selected.add(keyOf(a,i));renderSelection()};$("pageAll").onclick=()=>{const n=Number($("size").value);for(const {a,i} of results.slice(page*n,(page+1)*n))selected.add(keyOf(a,i));renderSelection()};$("clear").onclick=()=>{selected.clear();renderSelection()};
$("move").onclick=()=>transfer("move");$("copy").onclick=()=>transfer("copy");$("remove").onclick=()=>transfer("remove");$("rename").onclick=()=>albumAction("rename");$("deleteAlbum").onclick=()=>albumAction("deleteAlbum");$("merge").onclick=()=>albumAction("merge");$("create").onclick=createAlbum;$("undo").onclick=undo;
$("reset").onclick=()=>{if(confirm("Tüm taslağı geri al?"))while(groups.length)undo()};$("save").onclick=makeRequest;$("refresh").onclick=()=>{if(!operations.length||confirm("Taslak kaydedilmediyse kaybolur. Sayfayı yenile?"))location.reload()};
$("viewClose").onclick=()=>$("viewer").close();$("saveClose").onclick=()=>$("saveDialog").close();
$("copyRequest").onclick=async()=>{await navigator.clipboard.writeText(draft.content);$("saveHint").textContent="İstek içeriği kopyalandı."};
$("downloadRequest").onclick=()=>{const url=URL.createObjectURL(new Blob([draft.content],{type:"application/json"})),a=E("a");a.href=url;a.download=draft.filename;a.click();setTimeout(()=>URL.revokeObjectURL(url),1000)};
window.addEventListener("beforeunload",e=>{if(operations.length){e.preventDefault();e.returnValue=""}});
init();
