"use strict";
// A silent test signal and an invented, timestamped transcript. Neither is captured.
const $ = id => document.getElementById(id);
const scenes = {
  offer: "I|want|to|try|a|change|um| |I|need|help| |can|we|look|together| |I|worry|the|old|plan|will|fail| |what|would|help|us|learn|more|together",
  debate: "I|heard|the|plan| |sure|yes| |but|it|feels|unfair| |I|want|a|choice| |uh|please|respect|my|time| |can|we|find|a|way|to|help"
};
const channels = ["SEEKING","PLAY","CARE","LUST","RAGE","SADNESS","SHAME","DISGUST","PRIDE","FEAR"];
const needs = ["Competence","Status","Belonging","Meaning"];
let key = "", timer, position = 0, rows = [], words = [], history = [], pending;
function meters(root, labels, signed) {
  for (const name of labels) {
    const line = document.createElement("div");
    line.className = "meter";
    line.innerHTML = '<span></span><svg viewBox="0 0 100 8" preserveAspectRatio="none" aria-hidden="true"><rect x="0" width="0" height="8"></rect>' +
      (signed ? '<line x1="50" x2="50" y1="-2" y2="10"></line>' : '') + '</svg><output>—</output>';
    line.firstChild.textContent = name;
    line.id = name;
    $(root).append(line);
  }
}
meters("channels", channels, false);
meters("needs", needs, true);
function meter(name, value, signed) {
  const el = $(name), bar = el.querySelector("rect");
  el.lastChild.textContent = value ?? "—";
  const size = Math.min(Math.abs(value || 0), 2) * (signed ? 25 : 50);
  bar.setAttribute("x", signed ? (value < 0 ? 50 - size : 50) : 0);
  bar.setAttribute("width", size);
  bar.classList.toggle("negative", value < 0);
}
function sample(i, word) {
  const samples = new DataView(new ArrayBuffer(4000));
  const hz = 178 + 40*Math.sin(.7*i) + (word === "unfair" ? 24 : 0);
  for (let n=0; n<2000; n++) {
    const t = n / 8000;
    const phase = 2*Math.PI*(hz*t - 60*t*t);
    const wave = Math.sin(phase) + .27*Math.sin(6*phase);
    samples.setInt16(2*n, word ? 9000*Math.sin(4*Math.PI*t)*wave : 0, true);
  }
  return {pcm:btoa(String.fromCharCode(...new Uint8Array(samples.buffer))),
          words:word ? [{word,endMs:250*(i+1)}] : []};
}
function message(text, error=false) {
  $("status").textContent = text;
  $("status").classList.toggle("error", error);
}
async function request(payload, signal) {
  const response = await fetch("/v1/hud/stream", {
    method:"POST", cache:"no-store", redirect:"error", signal,
    headers:{"Authorization":"Bearer "+key, "Content-Type":"application/json"},
    body:JSON.stringify({rate:8000,format:"s16le",...payload})
  });
  if (!response.ok) throw new Error(response.status===401 ? "Check the local session key." : "Frame rejected. Restart the fixture.");
  const reader = response.body.pipeThrough(new TextDecoderStream()).getReader();
  let text = "";
  while (true) {
    const {value,done} = await reader.read();
    if (done) break;
    text += value.replaceAll("\r","");
  }
  if (!text.startsWith("event: hud-frame\ndata: ")) throw new Error("Missing local frame.");
  return JSON.parse(text.split("data: ")[1]);
}
function display(row,frame=position) {
  const z=row.voice26;
  for (const k of channels) meter(k,row.channels[k],false);
  for (const k of needs) meter(k,row.needs[k],true);
  $("transition").textContent = (row.previous||"—")+" → "+(row.channel||"—");
  $("clock").textContent = (row.endMs/1000).toFixed(2).padStart(5,"0")+" / 08.00 s";
  $("pitch").textContent = z.pitchHz ? z.pitchHz.toFixed(1)+" Hz" : "Unvoiced";
  $("jump").textContent = row.levelJump.toFixed(4);
  $("load").textContent = row.planningLoad.toFixed(3);
  $("gap").textContent = row.discrepancy===null ? "—" : row.discrepancy.toFixed(3);
  $("flag").textContent = row.flag ? "Discrepancy flagged" : (z.voiced ? "No flag" : "No voiced frame");
  $("flag").classList.toggle("danger",row.flag);
  $("move").textContent = row.countermove;
  $("raw").replaceChildren();
  for(const [k,v] of Object.entries(z)){
    const term=document.createElement("dt"), val=document.createElement("dd");
    term.textContent=k;
    val.textContent=String(v);
    $("raw").append(term,val);
  }
  $("words").textContent=words.slice(Math.max(0,frame-5),frame+1).join(" ").trim() || "⋯";
  $("seek").value=frame+1;
  history=rows.slice(0,frame+1).map(x=>x.voice26.pitchHz);
  const xx=i=>i*900/31;
  $("path").setAttribute("d", history.map((hz,i)=>!hz ? "" :
    (history[i-1]?"L":"M")+xx(i)+" "+(45-(hz-180)*.4375)).join(" "));
}
function stop() {
  clearTimeout(timer);
  if (pending) pending.abort();
  pending=null;
  $("seek").disabled=position!==32;
  $("play").textContent=position===32 ? "Replay" : position ? "Resume" : "▶  Play";
}
function reset() {
  position=0;
  stop();
  history=[];
  rows=[];
  $("path").removeAttribute("d");
  $("seek").value=1;
  $("clock").textContent="00.00 / 08.00 s";
  $("words").textContent="Ready";
  $("move").textContent="Play a fixture to inspect a response.";
  $("flag").classList.remove("danger");
  $("flag").textContent="No reading yet";
  $("raw").replaceChildren();
  for(const k of ["transition","gap","jump","load","pitch"]) $(k).textContent="—";
  for(const k of channels.concat(needs)) meter(k,null,needs.includes(k));
  if(key) message("Synthetic input only. Each request stays on this machine.");
}
async function play() {
  if (pending) {stop();message("Paused. Resume to replay the prefix and continue.");return;}
  if(position===32)reset();
  const session=crypto.randomUUID().replaceAll("-","");
  const ctrl=pending=new AbortController();
  $("play").textContent="Pause";
  message("Quarter-second frames · Synthetic input · Silent replay");
  words=scenes[$("scene").value].split("|").map(t=>t.trim());
  async function tick(i) {
    const start=performance.now();
    try {
      const row=await request({session,startMs:i*250,finish:i===31,frames:[sample(i,words[i])]},ctrl.signal);
      if(ctrl.signal.aborted)return;
      if(i<position){
        if(JSON.stringify(rows[i])!==JSON.stringify(row)) throw new Error("Inconsistent replay.");
        return tick(i+1);
      }
      rows.push(row);
      display(row);
      position++;
      if(position===32){stop();message("Replay complete. Inspect the last frame or replay either fixture.");}
      else timer=setTimeout(()=>tick(i+1),Math.max(0,250-(performance.now()-start)));
    }catch(e){if(!ctrl.signal.aborted){stop();message(e.message,true);}}
  }
  await tick(0);
}
$("unlock").addEventListener("submit",async e=>{
  e.preventDefault();
  key=$("key").value;
  $("key").value="";
  try{
    await request({frames:[sample(0,"")]});
    $("unlock").hidden=true;
    $("online").hidden=false;
    $("play").disabled=$("reset").disabled=false;
    reset();
    $("play").focus();
  }catch(e){key="";message(e.message,true);}
});
$("scene").onchange=reset;
$("seek").oninput=()=>{const i=Number($("seek").value)-1;if(!pending && rows[i])display(rows[i],i);};
$("play").onclick=play;
$("reset").onclick=reset;
