const faces=[{"layout": "Single row", "corner": "None", "seconds": false, "label": "Time", "pixels": "0000000000000000000000000000000000000000000000000000000000000000010011100606066611001011060600060100101006060006010011100666000601001010000600600100101100060060111011100006006000000000000000000000000000000000000000000000000000000000000000000000000000000000"}, {"layout": "Single row", "corner": "None", "seconds": true, "label": "Time + seconds", "pixels": "0100111006060666110010110606000601001010060600060100111006660006010010100006006001001011000600601110111000060060000000000000000000000000000000000000000000000000000000000222022200000000000202000000000002220222000000000200020200000000022202220000000000000000"}, {"layout": "Single row", "corner": "Weather", "seconds": false, "label": "Weather", "pixels": "0100111006060666110010110606000601001010060600060100111006660006010010100006006001001011000600601110111000060060000000000000000000000000000000000000004000000000000040404000000000000444030000000000444433300000000004333330000000000333333000000000333333300000"}, {"layout": "Single row", "corner": "Weather", "seconds": true, "label": "Weather + seconds", "pixels": "0100111006060666110010110606000601001010060600060100111006660006010010100006006001001011000600601110111000060060000000000000000000000000000000000040000000000000404040000222022204440300000202004444333002220222043333300200020203333330022202223333333000000000"}, {"layout": "Single row", "corner": "Days", "seconds": false, "label": "Days", "pixels": "0100111006060666110010110606000601001010060600060100111006660006010010100006006001001011000600601110111000060060000000000000000000000000000000000000000000000000000000000000000000004040444000000000404000400000000044404440000000000040400000000000004044400000"}, {"layout": "Single row", "corner": "Days", "seconds": true, "label": "Days + seconds", "pixels": "0100111006060666110010110606000601001010060600060100111006660006010010100006006001001011000600601110111000060060000000000000000000000000000000000000000000000000000000000222022240404440000202004040004002220222444044400200020200404000022202220040444000000000"}, {"layout": "Stacked", "corner": "None", "seconds": false, "label": "Time", "pixels": "0000100011111000000110001000100000001000100010000000100011111000000010001000100000001000100010000011111011111000000000000000000000000000000000000060006066666000006000600000600000600060000060000066666000006000000000600006000000000060000600000000006000060000"}, {"layout": "Stacked", "corner": "None", "seconds": true, "label": "Time + seconds", "pixels": "0100111000000000110010100000000001001010000000000100111000000000010010100000000001001010022202221110111000020200000000000222022200000000020002026060666002220222606000600000000060600060000000006660006000000000006006000000000000600600000000000060060000000000"}, {"layout": "Stacked", "corner": "Weather", "seconds": false, "label": "Weather", "pixels": "0100111000000000110010100000000001001010000000000100111000000000010010100004000001001010040404001110111000444030000000000444433300000000004333336060666000333333606000600333333360600060000000006660006000000000006006000000000000600600000000000060060000000000"}, {"layout": "Stacked", "corner": "Weather", "seconds": true, "label": "Weather + seconds", "pixels": "0100111000040000110010100404040001001010004440300100111004444333010010100043333301001010003333331110111003333333000000000000000000000000000000006060666000000000606000600222022260600060000202006660006002220222006006000200020200600600022202220060060000000000"}, {"layout": "Stacked", "corner": "Days", "seconds": false, "label": "Days", "pixels": "0100111000000000110010100000000001001010000000000100111000000000010010100000000001001010000000001110111004040444000000000404000400000000044404446060666000040400606000600004044460600060000000006660006000000000006006000000000000600600000000000060060000000000"}, {"layout": "Stacked", "corner": "Days", "seconds": true, "label": "Days + seconds", "pixels": "0100111000000000110010100000000001001010040404440100111004040004010010100444044401001010000404001110111000040444000000000000000000000000000000006060666000000000606000600222022260600060000202006660006002220222006006000200020200600600022202220060060000000000"}];
function codeFor(x) {
  const n = (x?.name || "")
    .normalize("NFD")
    .replace(/[\u0300-\u036f]/g, "")
    .toUpperCase();
  return (
    x?.code ||
    {
      "NEW YORK": "NYC",
      "NEW YORK CITY": "NYC",
      BARCELONA: "BCN",
      BANGKOK: "BKK",
      AMSTERDAM: "AMS",
      LONDON: "LON",
      TOKYO: "TYO",
      MADRID: "MAD",
      PARIS: "PAR",
      BERLIN: "BER",
      VALENCIA: "VLC",
    }[n] ||
    n.replace(/[^A-Z]/g, "").slice(0, 3) ||
    "LOC"
  );
}
// Work on a private copy until the user applies the artwork.
// Nonnegative indices are slots, -1 is global, -2 and below are notifications.
function settingsAt(c,i) {
  return i < -1 ? c.notifications[-i-2] : i === -1 ? c : c.slots[i];
}

function countdownShade(slot, config) {
  if (slot.countdownColor) return slot.countdownColor;
  const style = slot.style === "Default" ? config.style : slot.style;
  return style === "Scroll" ? "#00e1ff" : slot.image ? "#00d2ff" : "#00c8ff";
}

const noticeFont={"0": "75557", "1": "26227", "2": "71747", "3": "71717", "4": "55711", "5": "74717", "6": "74757", "7": "71122", "8": "75757", "9": "75717", "A": "25755", "B": "65656", "C": "34443", "D": "65556", "E": "74647", "F": "74644", "G": "34553", "H": "55755", "I": "72227", "J": "11152", "K": "55655", "L": "44447", "M": "57755", "N": "57555", "O": "25552", "P": "65644", "Q": "25573", "R": "65655", "S": "34216", "T": "72222", "U": "55557", "V": "55552", "W": "55575", "X": "55255", "Y": "55222", "Z": "71247", "-": "00700", " ": "00000", ".": "00002", "!": "22202", "?": "71202", "/": "11244", ":": "02020", "+": "02720"};
const noticeIcons = {
  Gmail:["RR       YY","RRR     YYY","BBRR   RRYY","BB RRRRR GG","BB  RRR  GG","BB       GG","BB       GG","BB       GG","BB       GG"],
  Mail:["WWWWWWWWWWW","WW       WW","W W     W W","W  W   W  W","W   WWW   W","W         W","W         W","WWWWWWWWWWW"],
  Download:["    WW","    WW","    WW"," W  WW  W","  WWWWWW","   WWWW","    WW","W        W","W        W","WWWWWWWWWW"],
  Server:["WWWWWWWWWWW","W       G W","WWWWWWWWWWW","","WWWWWWWWWWW","W       G W","WWWWWWWWWWW"],
  Movie:["  WW  WW  W"," WW  WW  WW","WWWWWWWWWWW","W   W     W","W   WW    W","W   WWW   W","W   WW    W","W   W     W","WWWWWWWWWWW"],
  Bell:["    WW","  WWWWWW"," WW    WW"," W      W"," W      W"," W      W","WWWWWWWWWW","","    WW"],
  Check:["         GG","        GG","       GG","      GG","GG   GG"," GG GG","  GGG","   G"]
};
function noticeBitmap(name) {
  const palette={R:"ea4335",Y:"fbbc04",B:"4285f4",G:"34a853",W:"ffffff"};
  return Array.from({length:160},(_,i)=>palette[noticeIcons[name][i>>4]?.[i%16]]||"000000").join("");
}
function newNotice() {
  const icon="Bell";
  return {enabled:true,style:"Fixed",source:"",trigger:"On",match:"",duration:8,
    priority:true,quiet:false,start:"22:00",end:"07:00",counter:false,label:"",
    icon,image:noticeBitmap(icon),tint:false,iconColor:"#40deff",textColor:"#ffffff"};
}
function noticeImage(n){
  return n.tint?n.image.replace(/.{6}/g,p=>p==="000000"?p:n.iconColor.slice(1)):n.image;
}
function noticeText(ctx,n,value){
  let label=n.label.toUpperCase().slice(0,4);
  if(n.counter)label=Number.isInteger(value)&&value>=0?(value>9999?"999+":String(value)):"12";
  ctx.fillStyle=n.textColor;
  [...label].forEach((ch,j)=>[...(noticeFont[ch]||noticeFont["?"])].forEach((bits,y)=>{
    for(let x=0;x<3;x++)if(+bits & (4>>x))ctx.fillRect(17-label.length*4+j*4+x,11+y,1,1);
  }));
}
function ringView(n,phase){
  const view={...n};
  for(const part of ["text","icon"]){
    const mode=n[part+"Effect"];
    const blink=mode==="Blink"||mode==="Both";
    if(blink && phase%2)view[part+"Color"]="#000000";
    else if((mode==="Alternate"||mode==="Both") && Math.floor(phase/(blink?2:1))%2)
      view[part+"Color"]=n[part+"Alt"];
    else continue;
    if(part==="icon")view.tint=true;
  }
  return view;
}
function paintNotice(canvas,n,states){
  const ctx=canvas.getContext("2d");
  ctx.fillStyle="#000";ctx.fillRect(0,0,16,16);
  noticeImage(n).match(/.{6}/g).forEach((v,i)=>{
    ctx.fillStyle="#"+v;ctx.fillRect(i%16,i>>4,1,1);
  });
  noticeText(ctx,n,Number(states[n.source]?.state));
}

function pixelDesigner(root, image, countdownColor, apply, notice=null) {
  const d = document.createElement("dialog");
  d.className = "pixel-editor";
  d.setAttribute("aria-label", "Pixel designer");
  const colors = ["ffffff","ff384e","ff8a24","ffdc33","50ec70","00d2ff","547aff","be69ff","ff61bc","000000"];
  d.innerHTML = `
    <div class="bar"><h3 class="grow">Pixel designer · 16 × 10</h3><button data-do="cancel">Cancel</button></div>
    <div class="artwork">
      <canvas class="pad" width="512" height="320" aria-label="Drawing area"></canvas>
      <div><canvas class="sample" width="16" height="16" aria-label="Pixel preview"></canvas><small>${notice?"Notification preview":"Sample time"}</small></div>
    </div>
    <div class="bar palette"><input aria-label="Custom color" type="color" value="#00d2ff">
      ${colors.map(c=>`<button data-ink="${c}" aria-label="Color #${c}" style="background:#${c}"></button>`).join("")}</div>
    <div class="bar">${["Pen","Eraser","Fill","Pick","Undo","Redo","Clear"].map(t=>`<button data-do="${t}">${t}</button>`).join("")}</div>
    <div class="bar"><small class="grow">Drag to draw. Black turns a pixel off.<br>Save after applying.</small><button class="good" data-do="apply">Use image</button></div>`;
  root.querySelector("main").append(d);
  const q = sel => d.querySelector(sel);
  const pad = q(".pad"), color = q("input"), preview = q(".sample").getContext("2d");
  const ctx = pad.getContext("2d"), undo = [], redo = [];
  let pixels = (image || "000000".repeat(160)).toLowerCase().match(/.{6}/g);
  let mode = "Pen", pointer = null, last = null, before;
  function refresh() {
    ctx.fillStyle = "#344252";
    ctx.fillRect(0,0,512,320);
    preview.fillStyle = "#000";
    preview.fillRect(0,0,16,16);
    pixels.forEach((v,i)=>{
      const x=i%16, y=Math.floor(i/16);
      ctx.fillStyle=preview.fillStyle="#"+v;
      ctx.fillRect(x*32+1,y*32+1,30,30);
      preview.fillRect(x,y,1,1);
    });
    if(notice) noticeText(preview,notice,12);
    else {
    preview.fillStyle=countdownColor;
    ["010011101110110","110000100010101","010011101110101","010010001000101","111011101110110"].forEach((row,y)=>{
      [...row].forEach((bit,x)=>{if(bit==="1")preview.fillRect(x,y+11,1,1)});
    });
    }
    for(const name of ["Pen","Eraser","Fill","Pick"])
      q(`[data-do="${name}"]`).setAttribute("aria-pressed",mode===name);
    q('[data-do="Undo"]').disabled=!undo.length;
    q('[data-do="Redo"]').disabled=!redo.length;
    q('[data-do="apply"]').disabled=pixels.every(p=>p==="000000");
  }
  function remember(old) {
    if(old.some((v,i)=>pixels[i]!==v)){
      undo.push(old);
      if(undo.length>100)undo.shift();
      redo.length=0;
    }
    refresh();
  }
  function point(e) {
    const b=pad.getBoundingClientRect();
    const x=Math.floor(16*(e.clientX-b.left)/b.width);
    const y=Math.floor(10*(e.clientY-b.top)/b.height);
    return x>=0 && x<16 && y>=0 && y<10 ? [x,y] : null;
  }
  function draw(e) {
    const pos=point(e);
    if(!pos){last=null;return}
    const [x,y]=pos, index=y*16+x, ink=color.value.slice(1);
    if(mode==="Pick"){
      color.value="#"+pixels[index];
      mode="Pen";
    } else if(mode==="Fill"){
      const old=pixels[index], queue=[index];
      while(old!==ink && queue.length){
        const i=queue.pop();
        if(pixels[i]!==old)continue;
        pixels[i]=ink;
        if(i%16)queue.push(i-1);
        if(i%16<15)queue.push(i+1);
        if(i>=16)queue.push(i-16);
        if(i<144)queue.push(i+16);
      }
    } else {
      const [a,b]=last||pos;
      const n=Math.max(1,Math.abs(x-a),Math.abs(y-b));
      for(let j=0;j<=n;j++)
        pixels[Math.round(b+(y-b)*j/n)*16+Math.round(a+(x-a)*j/n)]=mode==="Eraser"?"000000":ink;
      last=pos;
    }
    refresh();
  }
  pad.onpointerdown=e=>{
    if(pointer!==null || e.button!==0)return;
    before=pixels.slice();
    if(mode==="Fill"||mode==="Pick"){draw(e);remember(before);return}
    pointer=e.pointerId;
    pad.setPointerCapture(pointer);
    draw(e);
  };
  pad.onpointermove=e=>{if(pointer===e.pointerId)draw(e)};
  pad.onlostpointercapture=pad.onpointercancel=pad.onpointerup=e=>{
    if(pointer!==e.pointerId)return;
    pointer=null;
    last=null;
    remember(before);
  };
  color.oninput=()=>{if(mode!=="Fill")mode="Pen";refresh()};
  d.onclick=e=>{
    e.stopPropagation();
    const {ink,do:action}=e.target.dataset;
    if(pointer!==null)return;
    if(ink){color.value="#"+ink;color.oninput();return}
    if(!action)return;
    if(action==="cancel"||action==="apply"){
      d.close();
      if(action==="apply")apply(pixels.join(""));
      return;
    }
    if(action==="Undo"){redo.push(pixels);pixels=undo.pop()}
    else if(action==="Redo"){undo.push(pixels);pixels=redo.pop()}
    else if(action==="Clear"){const old=pixels;pixels=Array(160).fill("000000");remember(old)}
    else mode=action;
    refresh();
  };
  d.onclose=()=>d.remove();
  refresh();
  d.showModal();
}

async function resizeImage(file, topLeft=false, height=10) {
  if (
    !file ||
    !["image/png", "image/jpeg", "image/webp"].includes(file.type) ||
    file.size > 12 * 1024 * 1024
  )
    throw Error("Choose a PNG, JPEG or WebP under 12 MB.");
  const bitmap = await createImageBitmap(file);
  const canvas = document.createElement("canvas");
  canvas.width = 16;
  canvas.height = height;
  const ctx = canvas.getContext("2d");
  ctx.fillStyle = "black";
  ctx.fillRect(0, 0, 16, height);
  ctx.imageSmoothingQuality = "high";
  const scale = Math.min(16 / bitmap.width, height / bitmap.height),
    w = Math.max(1, Math.round(bitmap.width * scale)),
    h = Math.max(1, Math.round(bitmap.height * scale));
  ctx.drawImage(
    bitmap,
    topLeft ? 0 : Math.floor((16 - w) / 2),
    topLeft ? 0 : Math.floor((height - h) / 2),
    w,
    h,
  );
  bitmap.close();
  return Array.from(ctx.getImageData(0, 0, 16, height).data)
    .filter((_, i) => i % 4 !== 3)
    .map((n) => n.toString(16).padStart(2, "0"))
    .join("");
}
const esc = (x) =>
  String(x ?? "").replace(/[&<>"']/g, (c) => "&#" + c.charCodeAt(0) + ";");
const btn = (a, t, i = "", cls = "") =>
  `<button class="${cls}" data-action="${a}" data-index="${i}">${t}</button>`;
const clock = () => ({
  kind: "Clock",
  duration: 15,
  enabled: true,
  color: "#26d9ff",
  tag: "",
  style: "Default",
});
const kinds = ["Clock", "World clock", "Weather", "Countdown", "Entities", "Transfer speed", "Sound level", "Effect", ["Power off","Display off"]];
const musicSamples=[["Levels", "000000 00df91 ffc133 ff4058", "0000000000000000000000000003000003000000000300000300000000330000030000000033000022200000002200002220000000222000222000200022200022200022002220021110001101111001111001110111100111110111111110011111011111111111111101111111111111111111111111111111111111111111"], ["Mirror", "000000 00deff 7764ff ff48bb", "0000000000000000030000000003000003000000003300003330000000333000222000220022200222200222022220021111011111111111111111111111111111111111111111111111011111111111222002220222200222200022002220023330000000333000030000000033000003000000000300000000000000000000"], ["Wave", "000000 1666ff 12dbfc eaffff", "0000000000000000000000000100000000000000121000000000000023200000000000013230000000000012213000000000012310110000000112320002000110023331000300023113321000021003323321000001201213311000000031210220000000003230011000000000133000000000000003100000000000000100"], ["Orbit", "000000 ff347d ff7e32 ffed84", "0000000000000000000000001100000000003000111200000003300011122000003333000122220000223000000233000222200000033330022200000000333001110000000000000111100000000000001100000001000000000030021111000000033322211000000003332221000000000033220000000000000000000000"], ["Rain", "000000 104bac 00e69d c8ffdc", "3011012100000002001101210000000200210221000000020122023100000103012202020000010001320302010011000103100201101100020010030110121002001000011012100200100002102210030020001220231000002000122020200000200013203020000030001031002010000000200100301000000020010000"], ["Pulse", "000000 6e30f7 f53dca ffd7fc", "0003322222233000003221111112230003221100001122303221000000001223321000333300012321100322223001122100322112230012210032100123001221003210012300122100322112230012211003222230011232100033330001233221000000001223032211000011223000322111111223000003322222233000"], ["K.I.T.T.", "000000 380303 ff1006 ffa12e", "0000001111000000000000222200000030111022220111033022202222022203002220222202220030222022220222033022202222022203001110222201110000000022220000000000001111000000200000000000000220000111111000020000000000000000200003333330000220000000000000020000011111100000"]];
const css = `
.speed-options{display:grid;grid-template-columns: minmax(0,1fr) minmax(0,2fr);gap:8px;align-items:end}
.speed-options label{min-width:0}
@media(max-width:760px){.grid>.speed-options{grid-column:1/-1}}
.effects{display:grid;grid-template-columns:repeat(auto-fit,minmax(104px,1fr));gap:8px;margin:12px 0}
.effects button{display:grid;justify-items:center;gap:7px;min-width:0}
.effects button[aria-pressed=true]{border-color:#21b89d;box-shadow:inset 0 0 0 1px #21b89d;background:#21b89d18}
.effects canvas{width:80px;height:80px;image-rendering:pixelated;border-radius:4px}
.effect-tools{margin:12px 0}
.effect-tools .upload{position:relative;overflow:hidden;padding:10px;border:1px solid var(--line);border-radius:9px}

.pixel-editor{background:var(--bg);color:inherit;border:1px solid var(--line);border-radius:16px;width:min(680px,96vw);padding:16px;max-height:92dvh;overflow:auto}
.pixel-editor::backdrop{background:#010710bc}
.pixel-editor .bar+.bar{margin-top:12px}
.pixel-editor .artwork{display:grid;grid-template-columns:1fr 22%;gap:12px;align-items:center;margin:14px 0;text-align:center}
.pixel-editor canvas{width:100%;height:auto;display:block;image-rendering:pixelated}
.pixel-editor .pad{touch-action:none;cursor:crosshair;user-select:none}
.pixel-editor .palette input{width:54px;margin:0}
.pixel-editor .palette button{width:34px;min-height:34px;border-radius:50%}
.pixel-editor button[aria-pressed=true]{color:#10252b;background:var(--accent)}
@media(max-width:540px){.pixel-editor{padding:10px}.pixel-editor .artwork{display:block}.pixel-editor .artwork>div{display:flex;align-items:center;gap:10px;margin-top:8px}.pixel-editor .sample{width:80px}}

.faces{display:grid;grid-template-columns:repeat(auto-fit,minmax(115px,1fr));gap:7px;margin:6px 0 12px}.faces button{display:grid;justify-items:center;gap:7px;align-content:start;font-size:12px;padding:8px 3px}.faces button[aria-pressed=true]{border:2px solid #23b99c;background:#1a897722}.faces canvas{width:80px;height:80px;max-width:100%;image-rendering:pixelated;background:#081217;border-radius:6px}.choose{grid-column:1/-1}.choose summary{font-size:14px}.choose details{margin:0;padding:10px}.choose .faces{grid-template-columns:repeat(6,1fr)}@media(max-width:850px){.choose .faces{grid-template-columns:repeat(3,1fr)}}@media(max-width:365px){.choose .faces{grid-template-columns:repeat(2,1fr)}}:host{display:block;color:var(--primary-text-color);font:15px/1.45 system-ui;--accent:#57e4c2;--line:var(--divider-color,#8885);--bg:var(--ha-card-background,var(--card-background-color,#fff))}
*{box-sizing:border-box}main{max-width:1080px;padding:14px;margin:auto}header,.bar{display:flex;align-items:center;gap:8px;flex-wrap:wrap}header{background:#10252b;color:white;padding:16px;border-radius:18px}h2,h3,p{margin:0}h2{font-size:21px}h3{font-size:16px}small,.hint{color:var(--secondary-text-color);font-size:13px}header small{color:#b4d7d4}.grow{flex:1}section,details{border:1px solid var(--line);border-radius:16px;background:var(--bg);padding:16px;margin:12px 0}summary{cursor:pointer;font-weight:600}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(190px,100%),1fr));gap:10px;margin:12px 0}label{display:block;font-size:13px;min-width:0}input,select,button{font:inherit;color:inherit;background:var(--bg);border:1px solid var(--line);border-radius:9px;padding:9px;min-height:42px}input,select{display:block;width:100%;margin-top:5px;font-size:15px}input[type=checkbox]{display:inline;width:18px;min-height:0;height:18px;vertical-align:middle;accent-color:#008b76;margin:0 6px 0 0}button{cursor:pointer;font-weight:550;font-size:14px}button:hover{border-color:#008b76}button.good{color:#0a2520;background:var(--accent);border:0}.bad{color:#db5847}.slot{border-left:4px solid #21b89d}.slot.muted{border-left-color:#888}.slot .bar button{padding:7px 10px}.n{border-radius:9px;background:#133e43;color:#75efcf;padding:6px 10px}#msg{color:#ffcca3;width:100%;overflow-wrap:anywhere}#msg:empty{display:none}.results{max-height:230px;overflow:auto}.results button{display:block;text-align:left;width:100%;overflow-wrap:anywhere}.entity{overflow-wrap:anywhere}a{color:inherit}.top{position:sticky;top:0;z-index:2}#save{font-weight:bold}footer{text-align:center;padding:15px}input[type=color]{padding:4px}button:disabled{opacity:.45} @media(max-width:540px){main{padding:6px}header,section,details{padding:12px}.bar{gap:5px}.grid{grid-template-columns:1fr 1fr}.wide{grid-column:1/-1}.slot .bar button{font-size:13px}.top{position:static}}
.grid>.entity{grid-column:1/-1;min-width:0}
.notice{border-left:4px solid #21b89d;container-type:inline-size}
.notice.muted{border-left-color:#888}
.notice .entity{margin-top:12px}
.notice .grid{grid-template-columns:repeat(auto-fit,minmax(min(180px,100%),1fr));align-items:end}
.notice .options{display:flex;flex-wrap:wrap;gap:12px 24px;margin:16px 0}
.notice .art{display:flex;align-items:center;gap:18px;border-top:1px solid var(--line);padding-top:16px}
.art canvas{width:128px;height:128px;image-rendering:pixelated;background:black;border-radius:6px}
.art .grow{min-width:0}
.art .grid{margin:0 0 12px}
.art .upload{position:relative;display:inline-flex;align-items:center;border:1px solid var(--line);border-radius:9px;min-height:42px;padding:9px;font-size:14px;font-weight:550;overflow:hidden}
.upload input{position:absolute;inset:0;opacity:0;margin:0;cursor:pointer}
.upload:is(:hover,:focus-within){border-color:#008b76}
@container(max-width:540px){.notice .art{flex-direction:column;align-items:stretch}.art canvas{align-self:center}.notice .grid{grid-template-columns:1fr}.notice .bar{gap:6px}.notice .bar button,.art .upload{font-size:13px;padding:7px}}
.entity .results{max-height:min(460px,55vh);max-height:min(460px,55dvh);overscroll-behavior:contain}
.entity .results button{padding:10px 12px;line-height:1.35;font-size:15px}
.entity .results button small{display:inline-block;max-width:100%;margin-top:3px;font-size:13px;font-weight:400;line-height:1.4;overflow-wrap:anywhere}
.entity .results button:is(:hover,:focus-visible){background:var(--secondary-background-color,var(--bg));border-color:#21b89d}
.grid:has(>.entity):has([data-search="a"]){grid-template-columns:repeat(4,minmax(0,1fr))}
.grid:has([data-search="a"])>.entity{grid-column:1/4}
.grid:has([data-search="a"])>label:has([data-k="kind"]){grid-column:span 2}
@media(max-width:760px){
.grid:has(>.entity):has([data-search="a"]){grid-template-columns:repeat(2,minmax(0,1fr))}
.grid:has([data-search="a"])>.entity,.grid:has([data-search="a"])>label:has([data-k="kind"]){grid-column:1/-1}
.grid:has([data-search="a"])>label:has([data-k="duration"]),.grid:has([data-search="a"])>label:has([data-k="aLabel"]){grid-column:1/-1}
.entity .results button{padding:9px 8px}
}

`;
const diskUnits=["B","kB","KiB","MB","MiB","GB","GiB","TB","TiB","PB","PiB","EB","EiB","ZB","ZiB","YB","YiB"];
const normalizeSearch=value=>value.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g,"");
const rateUnit=unit=>/^[kKmMgGtTpPeEzZyY]?[iI]?(?:bytes?|bits?|B|b)(?:\/|p|per)(?:s|sec|second)s?$/i.test(String(unit||"").replace(/\s+/g,""));
class PixooStudio extends HTMLElement {
  setConfig() {
    if (!this.shadowRoot) this.attachShadow({ mode: "open" });
  }
  getCardSize() {
    return 15;
  }
  set hass(h) {
    const previous=this.h;
    this.h = h;
    if(previous && this.c && h.states!==previous.states && this.shadowRoot){
      const list=this.shadowRoot.getElementById("alert-list");
      if(list && this.shadowRoot.activeElement?.getAttribute("list")==="alert-list") this.refreshSensors();
    }
    if (this.isConnected) this.init();
  }
  refreshSensors(){
    const list=this.$("alert-list");
    if(list)list.innerHTML=Object.keys(this.h.states).filter(k=>k.startsWith("binary_sensor.")).sort().map(k=>'<option value="'+esc(k)+'"></option>').join("");
  }
  connectedCallback() {
    this.init();
  }
  micUI(name,key,value){
    for(const node of this.shadowRoot.querySelectorAll("."+name))node[key]=value;
  }
  stopMic(){
    const mic=this.mic;
    if(!mic)return;
    this.mic=null;
    clearInterval(mic.interval);
    document.removeEventListener("visibilitychange",mic.hide);
    window.removeEventListener("pagehide",mic.stop);
    mic.stream?.getTracks().forEach(track=>track.stop());
    mic.context?.close().catch(()=>{});
    if(mic.sent)this.call("mic_stop").catch(()=>{});
    this.micUI("micToggle","textContent","Start microphone");
    this.micUI("micMeter","value",0);
  }
  async startMic(){
    if(!window.isSecureContext||!navigator.mediaDevices?.getUserMedia)
      throw Error("Open Home Assistant over HTTPS in a browser with microphone access.");
    const mic=this.mic={};
    mic.stop=()=>this.stopMic();
    mic.hide=()=>{if(document.hidden)this.stopMic()};
    document.addEventListener("visibilitychange",mic.hide);
    window.addEventListener("pagehide",mic.stop);
    this.micUI("micToggle","textContent","Cancel");
    try{
      mic.context=new AudioContext();
      await mic.context.resume();
      if(this.mic!==mic)return;
      const stream=await navigator.mediaDevices.getUserMedia({audio:{autoGainControl:false,noiseSuppression:false},video:false});
      if(this.mic!==mic){stream.getTracks().forEach(t=>t.stop());return}
      mic.stream=stream;
      stream.getAudioTracks()[0].onended=()=>{if(this.mic===mic)this.stopMic()};
      const analyser=mic.context.createAnalyser();
      analyser.fftSize=4096;
      mic.source=mic.context.createMediaStreamSource(stream);
      mic.source.connect(analyser);
      const samples=new Float32Array(analyser.fftSize);
      this.micUI("micToggle","textContent","Stop microphone");
      const sample=async()=>{
        if(this.mic!==mic||mic.busy)return;
        analyser.getFloatTimeDomainData(samples);
        let energy=0;
        for(const v of samples)energy+=v*v;
        const db=10*Math.log10(energy/samples.length+1e-12);
        const level=Math.round(Math.min(100,Math.max(0,(db+65)*2)));
        this.micUI("micMeter","value",level);
        mic.busy=mic.sent=true;
        try{await this.call("mic_level",{level})}
        catch(e){
          if(this.mic===mic){
            this.stopMic();
            this.micUI("micStatus","textContent",e.message||"Microphone connection lost");
          }
        }finally{mic.busy=false}
      };
      mic.interval=setInterval(sample,100);
      await sample();
    }catch(error){
      if(this.mic===mic)this.stopMic();
      throw error;
    }
  }
  disconnectedCallback() {
    this.stopMic();
    this.stopRingPreview?.();
    clearInterval(this.timer);
    this.timer = null;
  }
  call(op, payload = {}) {
    return this.h.callWS({ type: "pixoo_studio/manage", op, payload });
  }
  async init() {
    if (!this.h || !this.shadowRoot || this.timer) return;
    this.timer = setInterval(() => this.status(), 5000);
    if (this.c) {
      this.status();
      return;
    }
    this.shadowRoot.innerHTML = "<main>Loading Pixoo Studio…</main>";
    try {
      this.c = await this.call("load");
      this.c.fixedBrightness ??= 0;
      this.c.changeAfter ??= 0;
      this.c.changeTo ??= 10;
      this.devices = (await this.call("devices")) || {};
      const ids=Object.keys(this.devices);
      if(!this.c.displayId && ids.length===1)this.c.displayId=ids[0];
      const weatherIds=Object.keys(this.h.states).filter(k=>k.startsWith("weather."));
      if(this.c.weatherEntity===undefined && weatherIds.length===1)this.c.weatherEntity=weatherIds[0];
      this.render();
    } catch (e) {
      this.shadowRoot.innerHTML =
        "Pixoo Studio · " + esc(e.message) + " · Reload the dashboard.";
    }
  }
  $(id) {
    return this.shadowRoot.getElementById(id);
  }
  async status() {
    if (!this.$("state")) return;
    try {
      const x = await this.call("status");
      if (this.$("state"))
        this.$("state").textContent = [x.status, x.error]
          .filter(Boolean)
          .join(" · ");
    } catch {
      if (this.$("state")) this.$("state").textContent = "Reconnecting…";
    }
  }
  dirty() {
    this.$("msg").textContent = "Unsaved changes";
    this.$("save").textContent = "Save & apply";
  }
  render() {
    this.stopRingPreview?.();
    const r = this.shadowRoot,
      c = this.c,
      opened = r.querySelector("details:not([data-gallery]):not(#sources)[open]") != null;
    c.notifications ??= [];
    c.players ??= [];
    c.musicSeconds ??= 20;
    c.visual ??= 2;
    c.engine ??= "Mic";
    c.motion ??= 0;
    c.effectPhotos ??= {};
    const remote=c.engine==="Playback";
    c.family ??= remote?"Studio":"Native";
    c.liveMic ??= false;
    const studio=c.family==="Studio";
    if(!(c.music&&studio&&c.liveMic)&&!c.slots.some(s=>s.kind==="Effect"&&s.liveMic))this.stopMic();
    const micControls=`<div class="wide bar"><button class="micToggle" data-action="toggleMic">${this.mic?"Stop microphone":"Start microphone"}</button>
 <meter class="micMeter" aria-label="Microphone level" min="0" max="100" value="0"></meter>
 <small>Uses this phone or computer. Keep this panel visible over HTTPS. Only levels are sent to Home Assistant.</small><small class="micStatus" role="status"></small></div>`;
    c.effectCount = 12;
    c.visual %= 12;
    c.palettes ??= {};
    const palette=id=>c.palettes[id]??musicSamples[id][1].split(" ").slice(1).map(hex=>"#"+hex);
    const colorTools=id=>`<div class="bar wide">${palette(id).map((hex,j)=>
      `<label>${id===6?["Dim","Bars","Indicators"][j]:"Color "+(j+1)}<input type=color data-palette="${id}" data-swatch="${j}" value="${esc(hex)}" style="width:76px"></label>`).join("")}
      ${btn("resetColors","Reset colors",id)}</div>`;
    const choices=studio?musicSamples.map((x,i)=>[i,x[0]]):
      Array.from({length:c.effectCount},(_,i)=>[i,"Effect "+(i+1)]);
    const gallery=choices.map(([i,title])=>{
      const preview=studio||c.effectPhotos[i]?`<canvas width="16" height="16" data-effect="${i}"></canvas>`:"";
      return `<button data-action="pickEffect" data-index="${i}" aria-pressed="${i===(studio?c.motion:c.visual)}">${preview}${studio?(i+1)+" · ":""}${esc(title)}</button>`;
    }).join("");
    c.interval ??= "Slot";
    c.musicOnly ??= true;
    const playerIds=[...new Set([...c.players,...Object.keys(this.h.states).filter(id=>id.startsWith("media_player."))])];
    const playerName=id=>this.h.states[id]?.attributes?.friendly_name || id;
    playerIds.sort((a,b)=>playerName(a).localeCompare(playerName(b)));
    const playerOptions=playerIds.filter(id=>!c.players.includes(id)).map(id=>
      `<option value="${esc(id)}">${esc(playerName(id))} · ${esc(id)}</option>`).join("");
    const field = (i, k, t, options, type = "text", extra = "") => {
      let o = settingsAt(c,i),
        val = k === "countdownColor" ? countdownShade(o, c) : o[k] ?? "",
        at = `data-i="${i}" data-k="${k}"`;
      if (type === "checkbox")
        return `<label><input ${at} type=checkbox ${val ? "checked" : ""}>${t}</label>`;
      let box = options
        ? `<select ${at}>${options
            .map((x) => {
              let [v, label] = Array.isArray(x) ? x : [x, x];
              return `<option value="${esc(v)}" ${val === v ? "selected" : ""}>${esc(label)}</option>`;
            })
            .join("")}</select>`
        : `<input ${at} type="${type}" value="${esc(val)}" ${extra}>`;
      return `<label class="${type === "datetime-local" ? "wide" : ""}">${t}${box}</label>`;
    };
    const g = (...a) => field(-1, ...a),
      city = c.cities.map((x) => [x.id, x.name + " · " + x.region]);
    const picker = (i, k, title) =>
      `<div class="wide entity"><label>${title}<input autocomplete="off" data-search="${k}" data-i="${i}" placeholder="Search name, ID, integration or unit" value="${esc(settingsAt(c,i)[k])}"></label><div class="results" id="${k}${i}"></div></div>`;
    const notice = (n,index) => {
      n.repeat ??= "Auto";
      n.minutes ??= 15;
      const auto=n.trigger==="On"?"While on":n.trigger==="Equals"?"While matched":
        n.trigger==="Increase" && n.counter?"Above zero":"After trigger";
      const i=-2-index, f=(...args)=>field(i,...args);
      let effects="";
      if(n.trigger==="Doorbell"){
        const choices=[["Steady","Steady"],["Blink","Blink"],["Alternate","Alternate colors"],["Both","Blink + colors"]];
        n.ringSpeed??="Normal";
        for(const [part,title] of [["text","Text"],["icon","Icon"]]){
          const mode=n[part+"Effect"]??="Steady";
          n[part+"Alt"]??="#ffba00";
          effects+=f(part+"Effect",title+" effect",choices);
          if(mode==="Alternate" || mode==="Both")
            effects+=f(part+"Alt",title+" second color",null,"color");
        }
        if(n.textEffect!=="Steady"||n.iconEffect!=="Steady"){
          effects+=f("ringSpeed","Step interval",[["Slow","1 second"],["Normal","0.75 seconds"],["Fast","0.5 seconds"]]);
          effects+='<div class="bar">'+btn("ringPreview","Preview effect",i)+'</div>';
        }
      }
      return `<section class="notice ${n.enabled?"":"muted"}">
        <div class=bar><span class=n>${index+1}</span>${f("enabled","Enabled",null,"checkbox")}
        <small class=grow role=status id="test${i}"></small>${btn("testNotice","Test on Pixoo",i)}${btn("deleteNotice","Remove",i,"bad")}</div>
        ${picker(i,"source","Notification source")}
        <div class=grid>
        ${f("trigger","Trigger",[["Increase","Value increases"],["Decrease","Value decreases"],["On","Turns on"],["Doorbell","Doorbell press"],["Change","State changes"],["Equals","Changes to…"]])}
        ${n.trigger==="Equals"?f("match","Target state",null,"text",'placeholder="e.g. idle"'):""}
        ${n.trigger==="Doorbell" && n.source.startsWith("event.")?f("ringType","Ring event type",[["","Any event on this entity"],...new Set([...(this.h.states[n.source]?.attributes?.event_types||[]),n.ringType].filter(Boolean))]):""}
        ${n.trigger==="Doorbell"?'<small>Select the press sensor or ring event, not motion.</small>':""}
        ${f("duration","Minimum seconds",null,"number","min=1 max=600")}
        ${f("style","Display style",["Default","Fixed","Scroll"])}
        ${f("repeat","In rotation",[["Auto","Auto · "+auto],["Positive","Above zero"],["Recent","After trigger"],["Always","Always"],["Off","Off"]])}
        ${n.repeat==="Recent" || (n.repeat==="Auto" && auto==="After trigger")?f("minutes","Repeat for (min)",null,"number","min=1 max=1440"):""}</div>
        <div class=options>
        ${f("priority","Interrupt rotation",null,"checkbox")}
        ${f("counter","Show counter",null,"checkbox")}
        ${f("quiet","Quiet hours",null,"checkbox")}</div>
        ${n.quiet?'<div class=grid>'+f("start","Quiet from",null,"time")+f("end","Quiet until",null,"time")+'</div>':""}
        <div class=art>
        <canvas data-notice="${index}" width=16 height=16 aria-label="Notification preview"></canvas>
        <div class=grow><div class=grid>
        ${f("icon","Icon",[...Object.keys(noticeIcons),...(n.custom?["Custom"]:[])])}
        ${n.counter?"":f("label","Short label",null,"text",'maxlength="4" placeholder="Optional"')}
        ${f("textColor","Text color",null,"color")}
        ${n.tint?f("iconColor","Icon color",null,"color"):""}${effects}</div>
        <div class=bar>
        <label class=upload>Upload icon<input type=file accept="image/png,image/jpeg,image/webp" data-notice-upload="${index}"></label>
        ${btn("drawNotice","Draw icon",i)}${btn("editNotice","Edit icon",i)}
        ${f("tint","Single icon color",null,"checkbox")}</div></div>
        </div></section>`;
    };
    const slot = (s, i) => {
      let f = (...a) => field(i, ...a),
        body = "";
      const loc = c.cities.find((x) => x.id === s.place);
      if (s.kind === "World clock")
        body += f("place", "City", [["", "Choose a saved city"], ...city]);
      if (s.kind.endsWith("lock")) {
        const layout=s.layout||"Single row", sec=!!s.seconds
        const extra=s.faceVersion===1||(layout==="Single row"&&sec)?(s.corner||"None"):"None"
        const tile=extra!=="None"
        const selected=faces.findIndex(x=>x.layout===layout&&x.corner===extra&&x.seconds===sec)
        const buttons=(start)=>faces.slice(start,start+6).map((face,n)=>`<button data-action="face" data-index="${i}" data-face="${start+n}" aria-pressed="${selected===start+n}" aria-label="${face.layout} · ${face.label}"><canvas width="96" height="96" data-face="${start+n}" data-slot="${i}"></canvas>${face.label}</button>`).join('')
        body+=f("colorMode","Clock colors",[["Single","Single color"],["Separate","Separate colors"]])
        if(s.colorMode==="Separate"){
          body+=f("hourColor","Hours color",null,"color")+f("minuteColor","Minutes color",null,"color")
          if(sec)body+=f("secondColor","Seconds color",null,"color")
        }else body+=f("color","Clock color",null,"color")
        body+=
          `<label class="wide">Clock layout<select data-i="${i}" data-k="design">${faces.map((face,n)=>`<option value="${n}" ${n===selected?"selected":""}>${face.layout} · ${face.label}</option>`).join("")}</select></label>
          <div class="choose"><details ${this.showFaces===i?"open":""} data-gallery="${i}"><summary>Browse 12 designs</summary><p>Single row</p><div class="faces">${buttons(0)}</div><p>Stacked</p><div class="faces">${buttons(6)}</div><small>Examples at 18:47. Weather and days use sample values.</small></details></div>`
        if(!tile){
          body+=f("tag","Short label",null,"text",'maxlength="4" placeholder="Optional"')
          if(loc)body+=btn("useCode","Use "+esc(codeFor(loc)),i)
        }else{
          if(s.corner==="Days")body+=f("target","Countdown date",null,"date")+'<small class="wide">Amber = days left in the clock’s time zone. Above 99 days you will see +99. The event date shows 00.</small>'
          if(s.corner==="Weather"){
            if(s.kind==="Clock"){
              body+=f("weatherPlace","Weather location",[["home","Home Assistant home"],["phone","Follow GPS entity"],["ip","Home public IP · GeoJS"],...city])
              if(s.weatherPlace==="phone")body+=picker(i,"tracker","GPS entity")+f("fallback","If GPS is unavailable",[["skip","Show ?"],["home","Home Assistant home"],["ip","Home public IP · GeoJS"],...city])
            }
            body+='<small class="wide">Current conditions for '+(s.kind==="Clock"?"the selected location":esc(loc?.name||"the clock city"))+'. External weather uses rounded coordinates. Weather is cached for 30 minutes.</small>'
          }
          body+='<small class="wide">This layout hides the short label and keeps it saved.</small>'
        }
        if(s.seconds)body+='<small class="wide">Seconds update over Bluetooth while this slot is shown.</small>'
      }
      if (s.kind === "Countdown")
        body +=
          f(
            "name",
            "Event description",
            null,
            "text",
            'maxlength="80"',
          ) +
          f(
            "date",
            "Target · " + esc(this.h.config.time_zone),
            null,
            "datetime-local",
          ) +
          f(
            "tag",
            "Fixed label",
            null,
            "text",
            'maxlength="4"',
          );
      if (s.kind === "Countdown") {
        body += f("countdownColor", "Countdown color", null, "color");
        body +=
          '<div class="wide"><label>Countdown image · optional<input type=file accept="image/png,image/jpeg,image/webp" data-upload="' +
          i +
          '"></label><small>Fits a 16 × 10 area. Only the small pixel copy is saved. Fixed shows the image. Scroll keeps the image saved and shows the description and remaining time.</small></div>';
        body += '<div class="wide bar">' + btn("designImage", s.image ? "Edit image" : "Pixel designer", i, "good") + "</div>";
        if (s.image)
          body +=
            '<div class="wide bar"><canvas width="16" height="10" data-picture="' +
            i +
            '" style="width:128px;image-rendering:pixelated"></canvas>' +
            btn("dropImage", "Remove image", i) +
            "</div>";
      }
      if (s.kind === "Weather") {
        body +=
          f("place", "Location", [
            ["home", "Home Assistant home"],
            ["phone", "Follow GPS entity"],
            ["ip", "Home public IP · GeoJS"],
            ...city,
          ]) +
          f("day", "Forecast", [
            ["Now", "Now + today’s range"],
            "Today",
            "Tomorrow",
            ["Both", "Today + tomorrow"],
            ["All", "Now + today + tomorrow"],
          ]);
        if (s.place === "phone") {
          body +=
            picker(i, "tracker", "GPS entity · person or device tracker") +
            f("fallback", "If GPS is unavailable", [
              ["skip", "Skip this slot"],
              ["home", "Home Assistant home"],
              ["ip", "Home public IP · GeoJS"],
              ...city,
            ]);
        }
        s.tempUnit ??= "°C";
        body += f("tempUnit","Temperature unit",[["°C","Celsius (°C)"],["°F","Fahrenheit (°F)"]]);
        body += f("showCode", "Show city code", null, "checkbox");
        if (s.showCode)
          body += f(
            "code",
            "Code override",
            null,
            "text",
            'maxlength="3" placeholder="' +
              esc(
                loc
                  ? codeFor(loc)
                  : s.place === "phone"
                    ? "GPS"
                    : s.place === "ip"
                      ? "Auto"
                      : "HOM",
              ) +
              '"',
          );
        body +=
          '<small class="wide">City code on the right, icon on the left. Without a code the icon is centered. Blue low on the left · amber high on the right (°C). Multiple forecasts share the slot duration. Rounded coordinates go to Open-Meteo. Home public IP uses GeoJS on the Home Assistant server, even when your phone is away.</small>';
      }
      if (s.kind === "Effect"){
        s.family ??= "Studio";
        body+=f("family","Effect source",[["Native","Pixoo microphone"],["Studio","Studio animations"]]);
        if(s.family==="Native"){
          s.visual ??= c.visual;
          s.liveMic=false;
          body+=f("visual","Microphone effect",Array.from({length:12},(_,id)=>[id,"Effect "+(id+1)]));
          body+=`<div class="bar wide">${btn("testMotion","Test on Pixoo · 5s",i)}
            <small id="motionStatus${i}" role="status">Uses the built-in Pixoo microphone. You can close the panel.</small></div>`;
        }else{
          s.motion ??= 6;
          s.liveMic ??= false;
          body+=f("liveMic","Use panel microphone",null,"checkbox");
          if(s.liveMic)body+=micControls;
          body+=f("motion","Effect",musicSamples.map(([name],id)=>[id,name]))+colorTools(s.motion);
          body+=`<div class="bar wide"><canvas width="16" height="16" style="width:96px;height:96px;image-rendering:pixelated" data-motion="${s.motion}"></canvas>
            ${btn("testMotion","Test on Pixoo · 5s",i)}<small id="motionStatus${i}" role="status">${s.motion===6&&!s.liveMic?"Simulated speech rhythm":""}</small></div>`;
        }
      }
      if (s.kind === "Sound level"){
        delete s.animate;delete s.effect;
        s.schedule ??= "Always";
        s.continuous ??= false;
        body+=f("schedule","Schedule",[["Always","Every rotation"],["Daily","Daily"],["Timer","Timer"]]);
        if(s.schedule!=="Always"){
          const daily=s.schedule==="Daily";
          s.limitMinutes ??= daily?0:15;
          if(daily){
            s.soundStart ??= "08:00";
            s.soundEnd ??= "20:00";
            body+=f("soundStart","Start",null,"time")+f("soundEnd","End (optional)",null,"time");
          }
          body+=f("limitMinutes",daily?"Stop after (min) · 0 = off":"Run for (min)",null,"number",daily?"min=0 max=1440":"min=1 max=1440");
          body+=f("continuous","Continuous",null,"checkbox");
          const zone=this.h.config.time_zone;
          if(daily)body+=`<small>Daily · ${esc(zone)} · Earliest limit wins</small>`;
          else if(s.timerUntil){
            const until=new Date(s.timerUntil*1000);
            body+=`<div class=bar><small>${until.getTime()>Date.now()?"Ends "+esc(until.toLocaleTimeString("en-GB",{timeZone:zone})):"Finished"}</small>${btn("restartSound","Restart on save",i)}</div>`;
          }else body+="<small>Starts on save</small>";
        }
      }
      if (s.kind === "Transfer speed"){
        s.unit ??= "MB/s";
        s.hideIdle ??= true;
        for(const key of ["a","b"]){
          s[key+"Code"]??="";
          s[key+"Direction"]??="None";
          const attrs=this.h.states[s[key]]?.attributes;
          const missing=attrs?.device_class==="data_rate" && !rateUnit(attrs.unit_of_measurement);
          body+=picker(i,key,key==="a"?"Primary speed sensor":"Second speed sensor (optional)")+
            (missing?f(key+"InputUnit","Input unit",[["","Select unit"],"bit/s","kbit/s","Mbit/s","Gbit/s","B/s","kB/s","MB/s","GB/s","KiB/s","MiB/s","GiB/s"]):"")+
            `<div class="speed-options">${f(key+"Code","Code",null,"text",'maxlength="3"')}
            ${f(key+"Direction","Arrow",[["None","None"],["Download","↓ Download"],["Upload","↑ Upload"]])}</div>`;
        }
        body+=`<small class="wide">Both speeds use the same unit. Fixed mode shows the top and bottom readings together.</small>`+
          f("unit","Display unit",["MB/s","kB/s","MiB/s","KiB/s","GB/s","Mbit/s","Gbit/s","B/s"])+
          f("hideIdle","Hide when idle",null,"checkbox");
      }
      if (s.kind === "Entities") {
        const disk=(key,title)=>{
          const unit=this.h.states[s[key]]?.attributes?.unit_of_measurement;
          if(["°C","°F","℃","℉","K"].includes(unit) || (["C","F"].includes(unit) && this.h.states[s[key]]?.attributes?.device_class==="temperature") || s[key+"Temp"])
            return f(key+"Temp",key==="a"?"Primary temperature unit":"Secondary temperature unit",[["Original","Original"+(unit?" ("+unit+")":"")],["°C","Celsius (°C)"],["°F","Fahrenheit (°F)"]]);
          if(!diskUnits.includes(unit) && unit!=="KB" && !s[key+"Storage"])return "";
          return f(key+"Storage",title,[["Original","Original"+(unit?" ("+unit+")":"")],...diskUnits]);
        };
        body +=
          picker(i, "a", "Primary entity") +
          f("aLabel", "Primary label", null, "text", "maxlength=15") +
          disk("a","Primary storage unit") +
          picker(i, "b", "Second entity (optional)") +
          f("bLabel", "Secondary label", null, "text", "maxlength=15") +
          disk("b","Secondary storage unit");
      }
      if (s.kind !== "Power off" && s.kind!=="Sound level" && s.kind!=="Effect")
        body += f("style", "Display style", ["Default", "Fixed", "Scroll"]);
      return `<section class="slot ${s.enabled ? "" : "muted"}"><div class="bar"><span class="n">${i + 1}</span>${f("enabled", "Enabled", null, "checkbox")}<div class=grow></div>${i ? btn("up", "↑", i) : ""}${i < c.slots.length - 1 ? btn("down", "↓", i) : ""}${btn("copy", "Duplicate", i)}${c.slots.length > 1 ? btn("remove", "Remove", i, "bad") : ""}</div><div class="grid">${f("kind", "Type", kinds)}${s.kind === "Power off" ? f("offMinutes", "Display off after (minutes)", null, "number", "min=0 max=1440") + '<small class="wide">Screen only. The device stays powered. In Rotation, use 0 to blank the screen after a display slot. A delay starts on the first visit and keeps running across loops. Save & resume restarts rotation.</small>' : (s.kind==="Sound level" && s.schedule!=="Always" && s.continuous) ? "" : f("duration", "Minimum seconds", null, "number", "min=1 max=600")}${body}</div></section>`;
    };
    r.innerHTML = `<style>${css}</style><main><header class="top"><div class=grow><h2>Pixoo Studio</h2><small id=state>16 × 16 · Bluetooth</small></div>${g("active", "Automatic", null, "checkbox")}<button id=save data-action=save class=good>Save</button><button data-action=resume>Save & resume</button><button data-action=reconnect title="Restart the saved rotation without saving edits">Reconnect</button><small id=msg></small></header>
 <section><div class=grid>${g("mode", "Display mode", ["Rotation", "Clock only", "Data only"])}${g("style", "Default style", ["Fixed", "Scroll"])}</div>${g("alerts", "Priority alerts", null, "checkbox")}
<details id="sources" ${(!c.displayId||!this.devices[c.displayId]||r.querySelector("#sources[open]"))?"open":""}><summary>Device, weather &amp; priority sensors</summary><div class=grid>
${g("displayId","Divoom display",[["","Select a display"],...Object.entries(this.devices)])}
${g("weatherEntity","Home weather",[["","Automatic"],...Object.entries(this.h.states).filter(([id])=>id.startsWith("weather.")).map(([id,o])=>[id,(o.attributes.friendly_name||id)+" · "+id])])}
${g("external","Allow external lookups",null,"checkbox")}
<small class="wide">Off by default. Local weather uses Home Assistant. For city search, remote forecasts, GPS forecasts or IP lookup, enable and save. Open-Meteo receives searches or rounded coordinates. GeoJS sees the Home Assistant server IP only when IP lookup is used.</small>
${["1","2","3","4"].map(k=>g("alert"+k,"Alert "+k+" · binary sensor",null,"text",'list="alert-list" placeholder="Optional"')+g("label"+k,"Short label",null,"text",'maxlength="4" placeholder="A'+k+'"')).join("")}
</div><datalist id="alert-list">${Object.keys(this.h.states).filter(k=>k.startsWith("binary_sensor.")).sort().map(k=>'<option value="'+esc(k)+'"></option>').join("")}</datalist>
<small>When a selected sensor is on, its short code takes priority. Leave unused fields empty.</small></details></section>
 <details ${opened ? "open" : ""}><summary>Brightness & schedule</summary><div class=grid>
${g("fixedBrightness","Fixed brightness %",null,"number","min=0 max=100")}
${g("changeAfter","Change after (minutes)",null,"number","min=0 max=1440")}
${g("changeTo","New brightness %",null,"number","min=1 max=100")}
<small class="wide">Set fixed brightness to 0 for the day/night schedule. Set minutes to 0 to disable the timed change. Saving, powering on or restarting Home Assistant resets timers.</small>${["day", "night", "start", "end"].map((k, i) => g(k, ["Day %", "Night %", "Day starts (0–23)", "Night starts (0–23)"][i], null, "number")).join("")}</div></details>
 <section><div class=bar><h3 class=grow>Music visualizer</h3>${g("music","Enabled",null,"checkbox")}</div>
 ${c.music?`<div class=grid>
 ${remote?`<label class=wide>Add player<select data-player><option value="">Select a media player…</option>${playerOptions}</select></label>`:""}
 ${g("musicSeconds","Duration (seconds)",null,"number","min=1 max=86400")}
 ${g("interval","Show visualizer",[["Slot","Between slots"],["Cycle","Between full rotations"]])}
 ${g("engine","Start condition",[["Mic","In rotation"],["Playback","During playback"]])}
 ${g("family","Effects",[["Native","Pixoo microphone · 12"],["Studio","Studio animations · 7"]])}
 ${studio?g("liveMic","Use panel microphone",null,"checkbox"):""}
 ${studio&&c.liveMic?micControls:""}
 </div>
 ${studio?(c.liveMic?"":"<small>Animated independently of sound</small>"):"<small>Reacts to sound near the Pixoo</small>"}
 ${gallery?`<div class=effects>${gallery}</div>`:""}
 ${studio?colorTools(c.motion):""}
 <div class="bar effect-tools">${btn("testEffect","Test on Pixoo · 5s")}
 ${studio?"":`<label class=upload>Attach previews<input type=file multiple data-effect-photo accept="image/png,image/jpeg,image/webp"></label>
 ${btn("removePhoto","Remove preview")}`}
 <small id=effectStatus role=status></small></div>
 ${remote?` ${c.players.map((id,j)=>`<div class="bar entity"><span class=grow>${esc(playerName(id))} <small>${esc(id)}</small></span>${btn("removePlayer","Remove",j,"bad")}</div>`).join("")}
 <div class=bar style="margin-top:12px">${g("musicOnly","Music only",null,"checkbox")}</div>`:""}`:""}</section>
 <section><div class=bar><h3 class=grow>Notifications · ${c.notifications.length}</h3>
 ${btn("addNotice","+ Add notification","","good")}</div>
 ${c.notifications.map(notice).join("")}</section>
 <section><div class=bar><h3>Saved cities · ${city.length}</h3></div>${c.cities.map((x, i) => `<div class=bar><span class=grow>${esc(x.name)} · ${esc(x.region)} <small>${esc(x.zone)}</small></span><label>Code<input style="width:68px" maxlength=3 data-city="${i}" value="${esc(codeFor(x))}"></label>${btn("forget", "Remove", i)}</div>`).join("")}
 <div class=bar><input class=grow id=query style="min-width:140px" placeholder="Search a city">${btn("find", "Search")}</div><div style="margin-top:8px">${btn("ip", "Find my city by IP")}<br><small>One-time server lookup via GeoJS. It sees the server’s public IP. Verify the suggestion before adding it. A VPN may change the result.</small></div><div class=results id=found></div><small>Search sends the city name to <a href="https://open-meteo.com/" target="_blank" rel="noopener">Open-Meteo</a> · GeoNames. Saved cities work with weather and world clocks.</small></section>
 <div class=bar><h3 class=grow>Rotation · ${c.slots.length} slots</h3>${btn("add", "+ Add slot", "", "good")}</div>${c.slots.map(slot).join("")}<div class=bar>${btn("add", "+ Add slot", "", "good")}<span class=grow></span>${btn("save", "Save & apply", "", "good")}</div><footer><small>Pixoo Studio 1.12.0 · Changes apply after saving.</small></footer></main>`;
    const paintEffects=()=>{
    for(const canvas of r.querySelectorAll("canvas[data-effect],canvas[data-motion]")){
      const local=studio||canvas.dataset.motion!==undefined;
      const id=+(canvas.dataset.motion??canvas.dataset.effect), ctx=canvas.getContext("2d");
      const colors=local?["000000",...palette(id).map(hex=>hex.slice(1))]:null;
      for(let j=0;j<256;j++){
        ctx.fillStyle="#"+(local?colors[musicSamples[id][2][j]]:c.effectPhotos[id].slice(j*6,j*6+6));
        ctx.fillRect(j%16,Math.floor(j/16),1,1);
      }
    }
    };
    paintEffects();
    for(const canvas of r.querySelectorAll("canvas[data-notice]"))
      paintNotice(canvas,c.notifications[+canvas.dataset.notice],this.h.states);
    this.paintFaces=()=>{
      for(const canvas of r.querySelectorAll("canvas[data-face]")){
        const slot=c.slots[+canvas.dataset.slot]
        const shade=key=>(slot.colorMode==="Separate" && slot[key])||slot.color
        const colors=["#121e25",shade("hourColor"),shade("secondColor"),"#c2e7ff","#ffac1a","#2387ff",shade("minuteColor")]
        const ctx=canvas.getContext("2d")
        ctx.clearRect(0,0,96,96)
        const bitmap=faces[+canvas.dataset.face].pixels
        for(let j=0;j<256;j++){ctx.fillStyle=colors[bitmap[j]];ctx.fillRect((j%16)*6,Math.floor(j/16)*6,5,5)}
      }
    }
    this.paintFaces()
    for(const g of r.querySelectorAll("[data-gallery]"))g.ontoggle=()=>{if(g.open)this.showFaces=+g.dataset.gallery;else if(this.showFaces===+g.dataset.gallery)this.showFaces=null}
    for (const canvas of r.querySelectorAll("canvas[data-picture]")) {
      let hex = c.slots[+canvas.dataset.picture].image,
        ctx = canvas.getContext("2d");
      for (let j = 0; j < 160; j++) {
        ctx.fillStyle = "#" + hex.slice(j * 6, j * 6 + 6);
        ctx.fillRect(j % 16, Math.floor(j / 16), 1, 1);
      }
    }
    if (!this.bound) {
      this.bound = true;
      for (const ev of ["input", "focusin", "keydown", "click"])
        r.addEventListener(ev, (e) => this["handle" + ev](e));
    }
    this.handleinput = async (e) => {
      let t = e.target,
        k = t.dataset.k,
        i = +t.dataset.i;
      if (t.dataset.city !== undefined) {
        c.cities[+t.dataset.city].code = t.value
          .toUpperCase()
          .replace(/[^A-Z0-9]/g, "");
        t.value = c.cities[+t.dataset.city].code;
        this.dirty();
        return;
      }
      if(t.dataset.effectPhoto!==undefined){
        const id=c.visual;
        try{
          const files=Array.from(t.files);
          if(!files.length)return;
          if(id+files.length>c.effectCount)throw Error("Too many previews for the remaining effects");
          const photos={};
          for(const [j,file] of files.entries())photos[id+j]=await resizeImage(file,false,16);
          Object.assign(c.effectPhotos,photos);
          this.render();this.dirty();
        }catch(error){this.$("effectStatus").textContent=error.message}
        return;
      }
      if (t.dataset.noticeUpload !== undefined) {
        const rule=c.notifications[+t.dataset.noticeUpload];
        try{
          rule.custom=await resizeImage(t.files[0],true);
          Object.assign(rule,{image:rule.custom,icon:"Custom",tint:false});
          this.render();this.dirty();
        }catch(error){this.$("msg").textContent=error.message}
        return;
      }
      if (t.dataset.upload !== undefined) {
        let s = c.slots[+t.dataset.upload];
        try {
          s.image = await resizeImage(t.files[0]);
          this.render();
          this.dirty();
        } catch (e) {
          this.$("msg").textContent = e.message;
          this.$("msg").scrollIntoView();
        }
        return;
      }
      if (t.dataset.search) {
        this.results(t);
        return;
      }
      if(t.dataset.player!==undefined){
        if(t.value && !c.players.includes(t.value))c.players.push(t.value);
        this.render();this.dirty();return;
      }
      if(t.dataset.palette!==undefined){
        const id=+t.dataset.palette,j=+t.dataset.swatch;
        const colors=palette(id);
        colors[j]=t.value;
        c.palettes[id]=colors;
        for(const swatch of r.querySelectorAll(`input[data-palette="${id}"][data-swatch="${j}"]`))swatch.value=t.value;
        paintEffects();this.dirty();return;
      }
      if (!k) return;
      if(k==="aCode"||k==="bCode")t.value=t.value.toUpperCase().replace(/[^A-Z0-9]/g,"").slice(0,3);
      if(k==="design"){this.selectFace(i,+t.value);return}
      let o = settingsAt(c,i);
      o[k] =
        t.type === "checkbox"
          ? t.checked
          : t.type === "number"
            ? Number(t.value)
            : t.value;
      if(o.kind==="Sound level"){
        if(k==="schedule"){
          o.continuous=t.value==="Timer";
          if(t.value==="Timer" && !o.limitMinutes)o.limitMinutes=15;
          delete o.timerUntil;
        }
        if(k==="limitMinutes"||k==="enabled")delete o.timerUntil;
      }
      if(k==="family"&&i>=0&&o.family==="Native")o.liveMic=false;
      if(k==="visual"||k==="motion")o[k]=Number(t.value);
      if(i < -1){
        this.stopRingPreview?.();
        if(k==="trigger" && o.trigger==="Doorbell"){
          Object.assign(o,{priority:true,counter:false,repeat:"Off",label:o.label||"DOOR"});
          if(!/^(event|binary_sensor)\./.test(o.source))o.source="";
        }
        if(k==="icon"){
          o.image=o.icon==="Custom"?o.custom:noticeBitmap(o.icon);
          o.tint=false;
        }
        if(["icon","tint","trigger","quiet","counter","repeat","iconEffect","textEffect"].includes(k))this.render();
        else paintNotice(r.querySelector('canvas[data-notice="'+(-i-2)+'"]'),o,this.h.states);
        this.dirty();
        return;
      }
      if(k==="colorMode"){
        for(const key of ["hourColor","minuteColor","secondColor"])o[key]??=o.color;
        if(r.querySelector('details[data-gallery="'+i+'"][open]'))this.showFaces=i;
      }
      if(["color","hourColor","minuteColor","secondColor"].includes(k))this.paintFaces();
      if(k==="style") {
        for(const input of r.querySelectorAll('[data-k="countdownColor"]'))
          input.value=countdownShade(c.slots[+input.dataset.i],c);
      }
      if (k === "kind")
        c.slots[i] = {
          ...clock(),
          kind: t.value,
          ...(t.value==="Effect"?{family:"Native",visual:c.visual}:{}),
          enabled: o.enabled,
          duration: o.duration || 15,
          offMinutes: 30,
          place: t.value === "Weather" ? "home" : "",
          day: "Today",
          tag: "",
          a: "",
          b: "",
          aLabel: "",
          optionalLabels: true,
          bLabel: "",
        };
      if (k === "place") {
        o.code = "";
        o.fallback = "skip";
      }
      if (k === "code") {
        o.code = t.value.toUpperCase().replace(/[^A-Z0-9]/g, "");
        t.value = o.code;
      }
      if (["family","liveMic","motion","schedule","continuous","engine","music","colorMode","kind","place","showCode","seconds","layout","corner","weatherPlace"].includes(k)) this.render();
      this.dirty();
    };
    this.handlefocusin = (e) => {
      if(e.target.getAttribute("list")==="alert-list")this.refreshSensors();
      if (e.target.dataset.search) {
        for(const box of r.querySelectorAll(".entity .results"))box.replaceChildren();
        e.target.value=settingsAt(this.c,+e.target.dataset.i)[e.target.dataset.search]||"";
        e.target.select();
        this.results(e.target,0,true);
      }
    };
    this.handlekeydown = (e) => {
      if(e.key==="Escape" && e.target.dataset.search){
        e.target.value=settingsAt(this.c,+e.target.dataset.i)[e.target.dataset.search]||"";
        this.$(e.target.dataset.search+e.target.dataset.i).replaceChildren();
        e.target.blur();
      }
      if (e.target.id === "query" && e.key === "Enter") this.action("find");
    };
    this.handleclick = (e) => {
      let t = e.target.closest("button");
      if (t) this.action(t.dataset.action, Number(t.dataset.index), t);
    };
    this.status();
  }
  results(t, page=0, opening=false) {
    const i=+t.dataset.i, k=t.dataset.search, slot=settingsAt(this.c,i);
    const box=this.$(k+i), speed=slot.kind==="Transfer speed", states=this.h.states;
    const query=opening && t.value===slot[k] ? "" : t.value.trim();
    const words=normalizeSearch(query).split(/\s+/);
    const matches=[];
    for(const [id,state] of Object.entries(states)){
      const attrs=state.attributes||{}, unit=attrs.unit_of_measurement||"";
      if(k==="source" && slot.trigger==="Doorbell" && !/^(binary_sensor|event)\./.test(id))continue;
      if(speed && !rateUnit(unit) && attrs.device_class!=="data_rate")continue;
      if(k==="tracker" && !/^(person|device_tracker)\./.test(id))continue;
      const name=attrs.friendly_name||id;
      const platform=this.h.entities?.[id]?.platform||"";
      const haystack=normalizeSearch([id,name,platform,unit].join(" "));
      if(words.every(w=>haystack.includes(w)))matches.push({id,name,unit,state:state.state,platform});
    }
    matches.sort((a,b)=>a.name.localeCompare(b.name)||a.id.localeCompare(b.id));
    const total=matches.length, size=100;
    page=Math.max(0,Math.min(page,Math.ceil(total/size)-1));
    const start=page*size,end=Math.min(total,start+size);
    const nav=(label,n)=>'<button data-action="entityPage" data-index="'+i+'" data-key="'+k+'" data-page="'+n+'">'+label+'</button>';
    box.innerHTML=(k==="b"?btn("clear","Clear second entity",i):"")+
      '<small>'+(total?(start+1)+'–'+end+' of '+total:'No matching entities')+'</small>'+
      (page?nav("Previous 100",page-1):"")+
      matches.slice(start,end).map(({id,name,unit,state,platform})=>
        '<button data-index="'+i+'" data-action="pick" data-key="'+k+'" data-id="'+esc(id)+'">'+esc(name)+
        '<br><small>'+esc(id)+(platform?' · '+esc(platform):'')+
        (speed?' · '+esc(state)+' '+(rateUnit(unit)?esc(unit):'· Select input unit'):'')+'</small></button>').join("")+
      (end<total?nav("Next "+Math.min(size,total-end),page+1):"");
    box.scrollTop=0;
    
  }
  selectFace(i,n){
    const {layout,corner,seconds}=faces[n]
    Object.assign(this.c.slots[i],{layout,corner,seconds,faceVersion:1})
    this.render();this.dirty()
  }
  async action(a, i, t) {
    if(a==="entityPage"){
      const input=this.shadowRoot.querySelector('[data-search="'+t.dataset.key+'"][data-i="'+i+'"]');
      this.results(input,+t.dataset.page,true);
      this.$(t.dataset.key+i).querySelector('button[data-action="pick"]')?.focus({preventScroll:true});
      return;
    }
    if(a==="face"){this.showFaces=i;this.selectFace(i,+t.dataset.face);return}
    const c = this.c,
      l = c.slots;
    try {
      if(a==="resetColors")delete c.palettes[i];
      if(a==="toggleMic"){
        this.micUI("micStatus","textContent","");
        if(this.mic)this.stopMic();
        else try{await this.startMic()}catch(e){this.micUI("micStatus","textContent",e.message||"Microphone unavailable")}
        return;
      }
      if(a==="pickEffect")c[c.family==="Studio"?"motion":"visual"]=i;
      if(a==="removePhoto")delete c.effectPhotos[c.visual];
      if(a==="testMotion"){
        const slot=l[i];
        await this.call("test_effect",slot.family==="Native"
          ?{engine:"Mic",family:"Native",visual:slot.visual}
          :{engine:"Playback",family:"Studio",liveMic:slot.liveMic,motion:slot.motion,palettes:c.palettes});
        const feedback=this.$("motionStatus"+i);
        if(feedback)feedback.textContent="Test queued";
        return;
      }
      if(a==="testEffect"){
        const {engine,visual,motion,family,liveMic}=c;
        await this.call("test_effect",{engine,visual,motion,family,liveMic,effectCount:c.effectCount,palettes:c.palettes});
        const feedback=this.$("effectStatus");
        if(feedback)feedback.textContent="Test queued";
        return;
      }
      if(a==="ringPreview"){
        this.stopRingPreview?.();
        const n=settingsAt(c,i);
        const canvas=this.shadowRoot.querySelector('canvas[data-notice="'+(-i-2)+'"]');
        let phase=0;
        const timer=setInterval(()=>{
          if(++phase>=4){this.stopRingPreview();return}
          paintNotice(canvas,ringView(n,phase),this.h.states);
        },{Slow:1000,Normal:750,Fast:500}[n.ringSpeed]);
        this.stopRingPreview=()=>{
          clearInterval(timer);
          paintNotice(canvas,n,this.h.states);
          this.stopRingPreview=null;
        };
        return;
      }
      if (a === "testNotice") {
        const payload=settingsAt(c,i);
        const unknown=e=>e?.code==="unknown_command" || /unknown command/i.test(e?.message || String(e));
        try {
          await this.h.callWS({type:"pixoo_studio/test_notification",payload});
        } catch(e) {
          if(!unknown(e)) throw e;
          try {
            await this.call("test_notice",payload);
          } catch(old) {
            if(!unknown(old)) throw old;
            throw new Error("Update Pixoo Studio, restart Home Assistant and refresh this page.");
          }
        }
        const feedback=this.$("test"+i);
        if(feedback){
          feedback.textContent="Test queued";
          clearTimeout(feedback.timer);
          feedback.timer=setTimeout(()=>feedback.textContent="",3000);
        }
        return;
      }
      if (a === "drawNotice" || a === "editNotice") {
        const n=settingsAt(c,i);
        return pixelDesigner(this.shadowRoot,a==="drawNotice"?null:noticeImage(n),n.textColor,hex=>{
          Object.assign(n,{custom:hex,image:hex,icon:"Custom",tint:false});
          this.render();this.dirty();
        },n);
      }
      if (a === "removePlayer") c.players.splice(i,1);
      if (a === "addNotice") c.notifications.push(newNotice());
      if (a === "deleteNotice") c.notifications.splice(-i-2,1);
      if (a === "reconnect") {
        if (this.saving) return;
        this.saving = true;
        const active = c.active;
        try {
          const saved = await this.call("reconnect", {rev:c.rev});
          c.rev = saved.rev;
          if (c.active === active) {
            c.active = true;
            this.shadowRoot.querySelector('[data-k="active"]').checked = true;
          }
          this.$("msg").textContent = "Restarting saved rotation. Pending edits are not saved.";
          this.status();
        } finally {
          this.saving = false;
        }
        return;
      }
      if (a === "save" || a === "resume") {
        if (this.saving) return;
        this.saving = true;
        try {
          const copy = JSON.stringify(c),
            saved = await this.call(a, JSON.parse(copy));
          c.rev = saved.rev;
          const submitted=JSON.parse(copy);
          let armed=false;
          saved.slots?.forEach((slot,index)=>{
            const live=c.slots[index];
            if(slot.timerUntil && !submitted.slots[index]?.timerUntil && live?.schedule==="Timer"
               && !live.timerUntil && live.limitMinutes===slot.limitMinutes){
              live.timerUntil=slot.timerUntil;
              submitted.slots[index].timerUntil=slot.timerUntil;
              armed=true;
            }
          });
          if(armed)this.render();
          if (JSON.stringify({ ...c, rev: saved.rev - 1 }) === JSON.stringify(submitted)) {
            if (a === "resume") {
              c.active = true;
              this.shadowRoot.querySelector('[data-k="active"]').checked = true;
            }
            this.$("msg").textContent = "Saved";
            this.$("save").textContent = "Save";
          }
          this.status();
        } finally {
          this.saving = false;
        }
        return;
      }
      if (a === "useCode") l[i].tag = codeFor(c.cities.find(x=>x.id===l[i].place));
      if (a === "designImage") {
        const slot = l[i];
        return pixelDesigner(this.shadowRoot, slot.image, slot.countdownColor || "#00d2ff", hex => {
          slot.image = hex;
          this.render();
          this.dirty();
        });
      }
      if (a === "dropImage") delete l[i].image;
      if ((a==="ip"||a==="find")&&!c.external) {
        this.$("sources").open=true;
        this.$("found").textContent="Enable external lookups in Device, weather & priority sensors and save first.";
        return;
      }
      if (a === "ip") {
        this.$("found").textContent = "Checking this connection…";
        try {
          const x = await this.call("ip");
          if (!x.city || !x.timezone || x.latitude==null || x.longitude==null)
            throw Error();
          this.found = [
            {
              id: String(Date.now()),
              zone: x.timezone,
              name: x.city,
              region:
                [x.region, x.country].filter(Boolean).join(", ") +
                " · IP estimate",
              lat: +Number(x.latitude).toFixed(2),
              lon: +Number(x.longitude).toFixed(2),
            },
          ];
          this.$("found").innerHTML = btn(
            "city",
            "+ " + esc(x.city + " · " + this.found[0].region),
            0,
          );
        } catch {
          this.$("found").textContent =
            "IP estimate unavailable. Search by city name or use Home Assistant home.";
        }
        return;
      }
      if (a === "find") {
        this.$("found").textContent = "Searching…";
        this.found = await this.call("search", { q: this.$("query").value });
        this.$("found").innerHTML =
          this.found
            .map((x, n) =>
              btn("city", "+ " + esc(x.name + " · " + x.region), n),
            )
            .join("") || "No results";
        return;
      }
      if (a === "city" && !c.cities.some((x) => x.id === this.found[i].id))
        c.cities.push(this.found[i]);
      if (a === "forget") {
        if (
          l.some(
            (s) => s.weatherPlace === c.cities[i].id || s.place === c.cities[i].id || s.fallback === c.cities[i].id,
          )
        )
          throw Error("Change the slots using this city first.");
        c.cities.splice(i, 1);
      }
      if (a === "restartSound")delete l[i].timerUntil;
      if (a === "add") l.push(clock());
      if (a === "remove" && l.length > 1) l.splice(i, 1);
      if (a === "copy"){
        const clone={...l[i]};
        delete clone.timerUntil;
        l.splice(i+1,0,clone);
      }
      if (a === "up" || a === "down") {
        let j = i + (a === "up" ? -1 : 1);
        [l[i], l[j]] = [l[j], l[i]];
      }
      if (a === "pick") {
        const obj=settingsAt(c,i), key=t.dataset.key;
        if(obj[key]!==t.dataset.id){
          delete obj[key+"InputUnit"];
          delete obj[key+"Storage"];
          delete obj[key+"Temp"];
          if(key==="source")delete obj.ringType;
        }
        obj[key]=t.dataset.id;
      }
      if (a === "clear") {l[i].b = "";delete l[i].bInputUnit;delete l[i].bStorage;delete l[i].bTemp;}
      this.render();
      this.dirty();
      if (a==="addNotice")
        this.shadowRoot.querySelectorAll(".notice")[c.notifications.length-1]?.scrollIntoView({block:"center"});
      if (a === "add")
        this.shadowRoot
          .querySelectorAll(".slot")
          [l.length - 1].scrollIntoView({ block: "center" });
    } catch (e) {
      this.$("msg").textContent = e.message || String(e);
      if (a === "find") this.$("found").textContent = "Search failed";
      this.$("msg").scrollIntoView({ block: "nearest" });
    }
  }
}
if (!customElements.get("pixoo-studio"))
  customElements.define("pixoo-studio", PixooStudio);

class PixooStudioPanel extends PixooStudio {
  constructor() {
    super();
    this.setConfig();
  }
  connectedCallback() {
    this.style.cssText="display:block;height:100%;overflow:auto;background:var(--primary-background-color)";
    super.connectedCallback();
  }
}
if (!customElements.get("pixoo-studio-panel"))
  customElements.define("pixoo-studio-panel", PixooStudioPanel);
