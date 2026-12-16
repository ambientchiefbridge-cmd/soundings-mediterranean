'use strict';
const by=id=>document.getElementById(id);
const source='https://github.com/ambientchiefbridge-cmd/soundings-mediterranean/blob/main/BANKS.md';
const cases={
 north:["Giens · L’Almanarre","Earlier search","Three pits behind a ledge","The broad ridge is a sandstone shelf. At the starting line the elevation falls from about −3 m on its crest to −5.5 m in the hollow to the east.","A 2021 engineering report maps three sand extraction pits here. The original bowl report does not give its recovery coordinates. These pits illustrate how easily a search by depth could go wrong.","Numbers mark the three lows below −5.15 m.","https://fvane.fr/wp-content/uploads/2025/08/2021_12_14_rapport_ig_tombolo_ouest1.pdf#page=11"],
 south:["Giens · Shallow bank","Sea level test","Could this have been dry land?","Within the coastal strip tested, only 3,318 of 1,462,500 smoothed elevations reached −1.6 m or higher. The largest connected patch contains 2,053 samples. The letter A marks its vicinity.","A seagrass meadow is mapped here. Deposition, erosion and vegetation can change the surface. A modern depth contour cannot establish prehistoric occupation.","A marks the vicinity of the largest shallow patch.","https://www.ancientportsantiques.com/wp-content/uploads/Documents/PLACES/France/Frejus-Devillers2007.pdf#page=6"],
 cassis:["Cassis · Layered coast","New area","Parallel ledges at Cassis","A pair of narrow features runs southwest away from land. Switch between the historical and current photographs. Several bands follow the same curve as the rocky headland.","Layered rock is a plausible explanation. A long run of parallel lines can be a poor predictor of masonry.","Orange strokes show two neighbouring ridges.","https://boutique.brgm.fr/sites/default/files/media/documents/GEO050K_CART_1044_NOTICE.pdf#page=67"],
 giens:["Giens · Southern ridges","New area","A field of parallel ribs","On the marked line the raw laser returns place the centre 0.845 m above the higher flank. The grid and the points both come from the same 2010 campaign.","All 41 positions on this line fall in mapped Posidonia habitat. Seagrass and measurement effects remain plausible. Surface waves obscure the photographs.","The stroke marks the highest scoring line in the search.",source+"#southern-giens-and-cassis"],
 agde4:["Agde · Shallow ridge","Repeat survey","A rise in two surveys","This 18.8 m feature appears in the later grid. The earlier point cloud gives a median centre 0.31 m above the higher flank. Seven usable nearby comparisons stayed below 0.15 m.","Only three to five earlier points fell in each band. There is no independent indication of construction, an age or an association with a known site.","Orange marks the later fit. The aircraft photographs show little detail here.",source+"#repeat-surveys"],
 agde3:["Agde · Offshore group","Repeat survey","Three rises near one another","Three segments span about 40 m between their centres. The earlier data show rises of 0.25, 0.32 and 0.22 m above the higher sides.","These are nearby measurements in the same terrain. Their orientations differ and the surrounding relief looks similar. They do not outline a building.","Strokes mark three fits. Aerial layers here returned uniform images.",source+"#repeat-surveys"]
};
let id,frame,grid,layer,row,col,stamp=0;
const site=by('site'), line=by('line'),picture=by('photo');
for (const [i,k] of Object.keys(cases).entries())site.add(new Option('0'+(i+1)+'   /   '+cases[k][0],k));
function display(k){
 layer=k;picture.src='banks/'+id+(k==='terrain'?'':'-'+k)+'.jpg';
 for(const t of ['terrain','now','old']){
  by(t).setAttribute('aria-pressed',t===k);
  by(t).disabled=t!=='terrain'&&!frame.layers.includes(t);
 }
 picture.alt=cases[id][0]+' · '+by(k).textContent;
 by('layerNote').textContent=k==='terrain'?'Shom / IGN · Shaded terrain with elevation tint. Orange guides are overlays.':'IGN France · '+(k==='old'?'1950–1965 series':'Current mosaic')+'. Individual exposure dates unknown. Glare and refraction can shift or conceal features.';
}
function locate(){
 row=+line.value;
 const s=frame.size, last=s/2-1;
 const heights=grid.subarray(row*s/2,(row+1)*s/2);
 const z=v=>v===32767?null:v/100;
 const x=i=>39+427*i/last;
 const good=Array.from(heights).filter(v=>v!==32767).map(z);
 const low=Math.min(-4,2*Math.floor(Math.min(...good)/2)),high=Math.max(0,Math.min(2,Math.ceil(Math.max(...good))));
 const y=v=>13+135*(high-Math.min(v,high))/(high-low);
 let profile='',d='',on=false;
 for(let i=0;i<=last;i++){
  const v=z(heights[i]);
  if(v===null){on=false;continue}
  d+=(on?'L':'M')+x(i).toFixed(1)+','+y(v).toFixed(1);on=true;
 }
 for(let n=0;n<=4;n++){
  const t=high-(high-low)*n/4;
  profile+='<path d="M38 '+y(t)+'H467" stroke="#325463"/><text x="31" y="'+(y(t)+4)+'" text-anchor="end">'+t+'</text>';
 }
 profile+='<path d="'+d+'" stroke="#8aebd2" fill="none" stroke-width="2"/><text x="39" y="172">W</text><text x="466" y="172" text-anchor="end">E</text><text x="254" y="172" text-anchor="middle">'+s+' m window</text>';
 const v=z(heights[col]);
 if(v!==null)profile+='<path stroke="#ffc17a" stroke-dasharray="4 4" d="M'+x(col)+' 7V149"/><circle fill="#ffc17a" r="4" cx="'+x(col)+'" cy="'+y(v)+'"/>';
 by('profile').innerHTML='<g font-size="13" fill="#c6dada">'+profile+'</g>';
 by('readout').textContent=(v===null?'No return':v.toFixed(2)+' m')+'  ·  '+(col*2)+' m from west edge'+(high===2?'  ·  land clipped at +2 m':'');
 by('position').textContent='Lambert-93  N '+(frame.north-row);
 const svg=by('guide');svg.setAttribute('viewBox','0 0 '+s+' '+s);
 const sw=s/300;
 let shapes='<path d="M0 '+row+'H'+s+'" stroke="white" stroke-width="'+sw+'" stroke-dasharray="8 5"/><circle r="'+sw*3+'" fill="#ffc17a" stroke="#081d26" cx="'+(col*2)+'" cy="'+row+'"/>';
 for(const [mx,my,number,angle,len] of frame.marks){
  if(len)shapes+='<path transform="translate('+mx+' '+my+') rotate('+(-angle)+')" d="M-'+len/2+' 0H'+len/2+'" stroke="#ffac52" stroke-width="'+(sw*1.7)+'"/>';
  else shapes+='<circle cx="'+mx+'" cy="'+my+'" r="'+sw*7+'" fill="#08212e" stroke="#ffc17a" stroke-width="'+sw+'"/><text x="'+mx+'" y="'+(my+sw*2.6)+'" font-size="'+sw*8+'" fill="#fff" text-anchor="middle">'+number+'</text>';
 }
 svg.innerHTML=shapes;
}
function reset(){
 if(!grid)return;
 line.value=frame.row;col=Math.round(frame.marks[0][0]/2);locate();
}
async function select(){
 const version=++stamp;
 id=site.value;frame=frames[id];grid=null;line.disabled=true;
 const data=cases[id];['kind','title','evidence','take','marks'].forEach((k,i)=>by(k).textContent=data[i+1]);
 by('cite').href=data[6];by('scale').style.width=10000/frame.size+'%';
 by('guide').innerHTML='';by('profile').innerHTML='';by('readout').textContent='Loading section…';
 display('terrain');
 try{
  const res=await fetch('banks/'+id+'.bin');
  const values=await res.arrayBuffer();
  if(version!==stamp)return;
  if(!res.ok||values.byteLength!==frame.size**2)throw Error();
  grid=new Int16Array(values);line.max=frame.size-1;line.disabled=false;reset();
 }catch(e){if(version===stamp)by('readout').textContent='Section unavailable. Open this page through a web server.'}
}
for(const t of ['terrain','now','old'])by(t).onclick=()=>display(t);
site.onchange=()=>{history.replaceState(null,'','#'+site.value);select()};
by('reset').onclick=reset;line.oninput=locate;
by('map').onclick=e=>{
 if(!grid)return;
 const b=by('map').getBoundingClientRect();
 line.value=Math.round((e.clientY-b.top)/b.height*frame.size);
 col=Math.max(0,Math.min(frame.size/2-1,Math.floor((e.clientX-b.left)/b.width*frame.size/2)));locate();
};
by('profile').onclick=e=>{
 if(!grid)return;
 const b=by('profile').getBoundingClientRect();
 const t=((e.clientX-b.left)/b.width*480-39)/427;
 col=Math.max(0,Math.min(frame.size/2-1,Math.round(t*(frame.size/2-1))));locate();
};
site.value=Object.hasOwn(cases,location.hash.slice(1))?location.hash.slice(1):'north';select();
