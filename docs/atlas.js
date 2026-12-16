"use strict";
const $=id=>document.getElementById(id), repo="https://github.com/ambientchiefbridge-cmd/soundings-mediterranean";
const moreSrc=id=>"time/"+id+".webp";
const src=id=>"tiles/"+id+".webp";
for(const [id,path] of Object.entries({git:"",paper:"/blob/main/FIELDNOTES.md",method:"/blob/main/METHODS.md",credit:"/blob/main/NOTICE.md",download:"/tree/main/data"}))$(id).href=repo+path;
$("how").onclick=()=>$("help").showModal();$("close").onclick=()=>$("help").close();
const {items,land}=atlas, byId=new Map(items.map(r=>[r.id,r])), fmt=n=>n.toLocaleString("en-US"), nameOf=r=>notes[r.id]?.[0]||(r.shape?"Near "+r.name:r.name);
const collections=[
 ["all","All records",r=>true],["tour","Start here",r=>paths.includes(r.id)],["history","Research trails",r=>archive.includes(r.id)],
 ["short","Shortlist",r=>r.short],["far","Five dates · distant",r=>r.five&&r.far],["five","All five dates",r=>r.five],
 ["three","All image matches",r=>r.shape],["near","Within 250 m",r=>r.dist<=250],["rs","Marked submerged",r=>r.rem==="rs"],["refs","All catalogue entries",r=>r.id[0]==="R"]];
const normalize=s=>s.normalize("NFD").replace(/[\u0300-\u036f]/g,"").toLowerCase();
const order=r=>paths.includes(r.id)?paths.indexOf(r.id):r.short?30:r.five?40:notes[r.id]?50:r.shape?60:70;
for(const r of items)r.search=normalize([r.id,r.name,r.port,r.sector,nameOf(r),r.tags?.join(" "),r.sector==="Türkiye"?"Turkey":"",r.pid].join(" "));
for(const [v,t,f] of collections)$("group").add(new Option(t+" · "+fmt(items.filter(f).length),v));
$("sector").add(new Option("All regions",""));for(const s of [...new Set(items.map(r=>r.sector))].sort())$("sector").add(new Option(s,s));
let current=byId.get(location.hash.slice(1))||byId.get("M841"), visible=[],day=0;
const canvas=$("chart"),ctx=canvas.getContext("2d");
let cx=15.6,cy=38.3,zoom=1,width,height,unit,points=[],mouse;
const project=(x,y)=>[(x-cx)*unit*.79+width/2,(cy-y)*unit+height/2];
function paint(){
 const ratio=window.devicePixelRatio||1;width=canvas.clientWidth;height=canvas.clientHeight;if(!width||!height)return;
 canvas.width=width*ratio;canvas.height=height*ratio;ctx.scale(ratio,ratio);unit=zoom*Math.min(width/35.4,height/16.9);
 ctx.strokeStyle="#1b3f4a";ctx.lineWidth=.65;ctx.beginPath();
 for(let x=-10;x<=40;x+=5){let p=project(x,0)[0];ctx.moveTo(p,0);ctx.lineTo(p,height)}
 for(let y=30;y<=50;y+=5){let p=project(0,y)[1];ctx.moveTo(0,p);ctx.lineTo(width,p)}ctx.stroke();
 ctx.fillStyle="#244651";ctx.strokeStyle="#41606a";ctx.lineWidth=.7;
 for(const ring of land){ctx.beginPath();ring.forEach(([x,y],i)=>{const [a,b]=project(x,y);i?ctx.lineTo(a,b):ctx.moveTo(a,b)});ctx.closePath();ctx.fill();ctx.stroke()}
 ctx.fillStyle="#a0b8b9";ctx.textAlign="center";ctx.font=(width>590?"11":"9")+"px system-ui";
 for(const [label,x,y] of [["SPAIN",-2,39.5],["ITALY",11.5,44.3],["TÜRKİYE",32.5,39.4],["LIBYA",17.4,30.3],["EGYPT",30.7,29.9],["ALGERIA",3,33.8],["FRANCE",3,45.5],["GREECE",21.8,39.8]])ctx.fillText(label,...project(x,y));
 points=[];for(const r of visible.slice().reverse()){let [x,y]=project(r.lon,r.lat);if(x<-10||y<-10||x>width+10||y>height+10)continue;
 points.push([x,y,r]);ctx.fillStyle=r.shape?"#ffae6dce":r.id==="L1"?"#fff":"#81e2c8b5";ctx.beginPath();if(r.id==="L1"){ctx.moveTo(x,y-6);ctx.lineTo(x+5,y);ctx.lineTo(x,y+6);ctx.lineTo(x-5,y);ctx.closePath()}else ctx.arc(x,y,Math.min(5,2.3+zoom*.22),0,2*Math.PI);ctx.fill()}
 if(current&&visible.length){let p=project(current.lon,current.lat);
 ctx.beginPath();ctx.arc(...p,9,0,Math.PI*2);ctx.strokeStyle="#03141f";ctx.lineWidth=4;ctx.stroke();ctx.strokeStyle="#fff5d5";ctx.lineWidth=2;ctx.stroke();ctx.fillStyle="#fff";ctx.beginPath();ctx.arc(...p,2,0,Math.PI*2);ctx.fill()}
}
new ResizeObserver(paint).observe(canvas);
function reset(){cx=15.6;cy=38.3;zoom=1;paint()}
function magnify(n,x=width/2,y=height/2){const z=Math.min(80,Math.max(1,zoom*n));cx+=(x-width/2)/(.79*unit)*(1-zoom/z);cy-=(y-height/2)/unit*(1-zoom/z);zoom=z;if(z===1)reset();else paint()}
$("plus").onclick=()=>{if(current){cx=current.lon;cy=current.lat}magnify(1.75)};$("minus").onclick=()=>magnify(.6);$("home").onclick=reset;
canvas.onwheel=e=>{e.preventDefault();magnify(e.deltaY<0?1.25:.8,e.offsetX,e.offsetY) };
function nearest(e){let best=null,d=15;for(const [x,y,r] of points){let z=Math.hypot(x-e.offsetX,y-e.offsetY);if(z<d){best=r;d=z}}return best}
canvas.onpointerdown=e=>{canvas.setPointerCapture(e.pointerId);mouse=[e.clientX,e.clientY,cx,cy];$("tip").hidden=true};
canvas.onpointermove=e=>{if(mouse){cx=mouse[2]-(e.clientX-mouse[0])/(unit*.79);cy=mouse[3]+(e.clientY-mouse[1])/unit;paint();return}
 const r=nearest(e);$("tip").hidden=!r;if(r)$("tip").textContent=r.id+" · "+nameOf(r)+" · "+r.sector};
canvas.onpointerleave=()=>{$("tip").hidden=true};canvas.onpointercancel=()=>{mouse=null};
canvas.onpointerup=e=>{if(mouse&&Math.hypot(e.clientX-mouse[0],e.clientY-mouse[1])<5){const r=nearest(e);if(r)select(r,true)}mouse=null};
function link(text,url){const a=document.createElement("a");a.href=url;a.target="_blank";a.rel="noopener";a.textContent=text;return a}
function showDay(i){
 day=i;const r=current,total=r.dates.length+1;
 const j=i-total;
 const display=j>=0?moreSrc(r.id):src(r.id);
 if($("scene").getAttribute("src")!==display)$("scene").src=display;
 $("scene").style.width=(j>=0?r.extra.length:total)*100+"%";
 [...$("extra").children].forEach((el,k)=>{el.classList.toggle("active",k===j);el.setAttribute("aria-pressed",String(k===j))});
 $("scene").style.transform="translateX("+(j>=0?-100*j/r.extra.length:-100*i/total)+"%)";
 [...$("dates").children].forEach((b,j)=>{b.classList.toggle("active",j===i);b.setAttribute("aria-pressed",String(j===i))});
 const s=j>=0?r.extra[j][1]:r.scores?.[i];
 let t=!i?"2025 median · three scenes":j>=0?r.extra[j][0]:r.dates[i-1];
 if(r.shape)t+=" · "+(i>=4&&(j>=0?r.extra[j][2]:r.samples[i-4])<7?"Too few water samples":s==null?"Weak or reversed edge":("Contrast "+s.toFixed(2)+(i>=4?(s>=8?" · pass":" · below 8"):"")));
 $("status").textContent=t+" · 10 m/px";
}
function describe(r){
 $("id").textContent=r.id+" · "+r.sector+" · "+(r.shape?(r.short?"shortlist":r.five?"five dates":"2025 match"):r.id==="L1"?"literature test":"catalogue");
 $("id").classList.toggle("peach",!!r.shape);$("title").textContent=nameOf(r);
 $("scene").style.width=(100*(r.dates.length+1))+"%";$("scene").src=src(r.id);
 $("scene").alt=nameOf(r)+" · false-colour Sentinel-2 observations";$("scale").style.width=(r.id==="L1"?200/1610:100/810)*100+"%";$("scale").textContent=r.id==="L1"?"200 m":"100 m";
 $("switch").hidden=!r.shape;$("shape").setAttribute("points",r.shape?.map(p=>p.join(",")).join(" ")||"");$("shape").style.display=$("toggle").checked?"":"none";
 $("dates").replaceChildren();["Median",...r.dates].forEach((d,i)=>{const b=document.createElement("button");
 b.textContent=i?d.slice(8)+" "+["Jun","Jul","Aug","Sep","Oct"][+d.slice(5,7)-6]:d;
 const y=document.createElement("small");y.textContent=i?d.slice(0,4):"2025";b.append(y);b.onclick=()=>showDay(i);$("dates").append(b)});
 $("timebox").hidden=!r.extra;$("timebox").open=false;$("extra").replaceChildren();
 if(r.extra){
  const n=r.extra.filter(d=>d[1]>=8).length, missing=r.extra.filter(d=>d[2]<7).length;
  $("timehead").textContent="Extra dates · "+n+"/"+r.extra.length+" pass"+(missing?" · "+missing+" low coverage":"");
  r.extra.forEach(([when,q,s],k)=>{const b=document.createElement("button");b.textContent=when;b.append(document.createElement("br"));let val=document.createElement(s<7?"small":q>=8?"span":"b");val.textContent=s<7?"—":q>=8?q.toFixed(1):"● "+(q==null?"weak":q.toFixed(1));b.append(val);b.onclick=()=>showDay(k+r.dates.length+1);$("extra").append(b)});
 }
 showDay(0);
 $("note").textContent=notes[r.id]?.[1]||(r.shape?(r.five?"Both older scenes pass at the original position and bearing.":"The 2025 fit did not pass both older scenes.")+" Reefs, seagrass and modern structures can all give this pattern. The nearest catalogue entry is a distance reference only.":"The catalogue supplied the location. The image shows the surrounding coast. The screen may miss buried remains or features smaller than the template.");
 let detail=[];
 if(r.shape){detail.push("Template "+r.width+" m wide · "+(r.five?r.hits+" of "+r.rot+" other usable rotations also passed":"Three-date selection"));
 detail.push("Nearest port record · "+r.port+" "+r.name+" · "+fmt(r.dist)+" m");detail.push("Nearest Pleiades point · "+fmt(r.pd)+" m"+(r.prec==="rough"?" · rough position":""))}
 else if(r.id!=="L1"){detail.push(r.rem==="rs"?"Listed as surviving submerged remains":r.rem==="r"?"Listed remains · submergence unspecified":"No remains flag in this entry");if(r.tags.length)detail.push(r.tags.join(" · "))}
 detail.push(r.lat.toFixed(5)+"° N  "+Math.abs(r.lon).toFixed(5)+"° "+(r.lon<0?"W":"E")+" · grid north up");
 $("details").replaceChildren(...detail.map(t=>{const div=document.createElement("div");div.textContent=t;return div}));
 const links=$("links");links.replaceChildren();
 for(const key of notes[r.id]?.slice(2)||[])links.append(link(...sources[key]));
 if(r.extra)links.append(link("Follow-up ↗",repo+"/blob/main/FOLLOWUP.md"));
 if(["M536","M993","M944","M522","M404","R3037.1","R3092","R3091","R3469.1","M453","M849","M137","M911","M869","M302","M966","M1486","M1086","M1159","M1262","M1368","M1565","M1629","M235","M320","M365","M418","M459","M594","M595","M656","M768","M880","M901","M922","M931","R3057.3","R3458","R3467"].includes(r.id))links.append(link("Compare photographs ↗","https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/archive.html#"+r.id));
 if(r.short)links.append(link("Finer imagery ↗","https://ambientchiefbridge-cmd.github.io/soundings-mediterranean/imagery.html#"+r.id));
 if(r.port&&byId.has(r.port)){const a=link("See "+r.port,"#"+r.port);a.target="_self";links.append(a)}
 if(r.pid)links.append(link("Pleiades ↗","https://pleiades.stoa.org/places/"+r.pid));
 links.append(link("Satellite map ↗","https://www.google.com/maps/@?api=1&map_action=map&center="+r.lat+","+r.lon+"&zoom=17&basemap=satellite"));
 if(!r.shape)links.append(link("Catalogue ↗","https://www.ancientportsantiques.com/docs-pdf/"));
}
$("toggle").onchange=()=>{$("shape").style.display=$("toggle").checked?"":"none"};
function select(r,focus=false){
 current=r;$("card").hidden=false;describe(r);
 if(location.hash!=="#"+r.id)history.replaceState(null,"","#"+r.id);
 const [x,y]=project(r.lon,r.lat);if(zoom>1&&(x<12||y<12||x>width-12||y>height-12)){cx=r.lon;cy=r.lat}
 const list=$("list");list.querySelector(".active")?.classList.remove("active");const el=list.children[visible.indexOf(r)];if(el){el.classList.add("active");const gap=el.getBoundingClientRect().top-list.getBoundingClientRect().top;if(gap<0||gap+el.offsetHeight>list.clientHeight)list.scrollTop+=gap}
 paint();if(focus&&innerWidth<=770)$("card").scrollIntoView({block:"start"});
}
function filter(keep=false){
 const group=$("group").value,sector=$("sector").value,q=normalize($("query").value.trim());
 const fn=collections.find(t=>t[0]===group)[2];
 visible=items.filter(r=>fn(r)&&(!sector||sector===r.sector)&&(!q||r.search.includes(q))).sort((a,b)=>group==="history"?archive.indexOf(a.id)-archive.indexOf(b.id):order(a)-order(b));
 $("count").textContent=fmt(visible.length)+" records";const list=$("list");list.replaceChildren();list.scrollTop=0;
 if(!visible.length){$("card").hidden=true;list.textContent="No records here. Clear the search or broaden the filters.";paint();return}
 for(const r of visible){const row=document.createElement("button");const id=document.createElement("span");id.className="code"+(r.shape?" peach":"");id.textContent=r.id;
 const label=document.createElement("span");label.className="place";label.textContent=nameOf(r);const area=document.createElement("small");area.textContent=r.sector;label.append(area);
 const tag=document.createElement("small");tag.textContent=r.short?"Shortlist":r.five?"5 dates":r.shape?"2025":r.id==="L1"?"Paper":r.rem==="rs"?"Submerged":"Record";
 row.append(id,label,tag);row.onclick=()=>select(r,true);list.append(row)}
 const exact=visible.find(r=>r.id.toLowerCase()===q);select(exact||(keep&&visible.includes(current)?current:visible[0]));
}
function step(n){if(visible.length)select(visible[(visible.indexOf(current)+visible.length+n)%visible.length])}
$("next").onclick=()=>step(1);$("prev").onclick=()=>step(-1);
$("sector").onchange=$("group").onchange=()=>{reset();filter()};$("query").oninput=()=>filter();
window.onhashchange=()=>{const r=byId.get(location.hash.slice(1));if(r){current=r;$("query").value="";$("group").value="all";$("sector").value="";filter(true)}};
window.onkeydown=e=>{if($("help").open||["INPUT","SELECT"].includes(e.target.tagName))return;if(e.key==="ArrowRight")step(1);if(e.key==="ArrowLeft")step(-1)};
reset();filter(true);
