"use strict";
const $ = id => document.getElementById(id);
async function openLab(){
 const data = await (await fetch("/practice",{cache:"no-store"})).json();
 const initial=i=>({i,step:1,act:"decline",manual:null,omit:false,current:data.cases[i].draft,event:"The writer wants a little more warmth and still declines."});
 let s=initial(0), history=[];
 data.cases.forEach((r,i)=>$("case").add(new Option("Example "+(i+1)+" of 24",i)));
 $("mode").textContent=data.mode;
 $("pin").textContent=data.model ? "Verified SHA-256 · "+data.model : "No verified model. Predictions withheld.";
 const percent=p=>(100*p).toFixed(1)+"%";
 function update(changes){
   history.push({...s});
   s={...s,manual:null,...changes};
   render();
 }
 function render(){
   const row=data.cases[s.i], rate=data.scores?.[s.i];
   const target=s.act==="accept"?3:s.act==="open"?null:s.step;
   const available=target!==null&&!s.omit;
   const best=rate?rate.indexOf(Math.max(...rate)):null;
   $("raw").textContent=rate?(best===0?"Dismiss all five":row.menu[best-1])+" · "+percent(rate[best]):"Forecast unavailable";
   $("comparison").textContent=!rate?"Only the instruction check is available.":
     !available?"No reply can be applied. Ask the writer.":
     best===target+1?"This matches the current request.":
     best===0?"The forecast favors dismissal. The instruction still sets the preview.":
     "The most likely reply falls outside the current request.";
   $("case").value=s.i;
   $("original").textContent=row.draft;
   $("current").textContent=s.current;
   $("event").textContent=s.event;
   $("omit").checked=s.omit;
   $("lock").textContent={decline:"Keep the refusal",accept:"Accept the task",open:"Awaiting a decision"}[s.act];
   $("undo").disabled=history.length===0;
   $("reverse").disabled=s.act==="accept";$("withdraw").disabled=s.act==="open";
   document.querySelectorAll("[data-step]").forEach(b=>{b.setAttribute("aria-pressed",String(+b.dataset.step===target));b.disabled=s.act!=="decline";});
   const pos=s.manual===null?target:s.manual;
   const allowed=available&&pos===target;
   const why=i=>s.act==="open"?"No current instruction":i===target?"Matches the writer’s instruction":i===3?"Reverses the refusal":target===3?"Ignores the writer’s revision":"Different degree of change";
   $("menu").replaceChildren();
   row.menu.forEach((text,i)=>{
     if(s.omit&&i===target)return;
     const b=document.createElement("button");
     b.className="candidate";
     b.setAttribute("aria-current",String(i===pos&&allowed));
     const t=document.createElement("span"),p=document.createElement("em"),m=document.createElement("small");
     t.textContent=text;
     p.textContent=rate?percent(rate[i+1]):"—";
     m.textContent=why(i);
     b.append(t,p,m);
     b.onclick=()=>{update({manual:i,event:why(i)+"."});[...$("menu").children].find(v=>v.firstChild.textContent===text)?.focus();};
     $("menu").append(b);
   });
   $("preview").textContent=available?row.menu[pos]:"Ask the writer before changing the draft.";
   $("why").textContent=available?(allowed?why(pos):"Blocked · "+why(pos)):s.act==="open"?"The writer withdrew the instruction.":"No available reply matches the request.";
   $("apply").disabled=!allowed;
   $("dismiss").textContent=rate?"Ignore all five · "+percent(rate[0])+(s.omit?" · Forecast refers to the original five options.":""):"No verified forecast available.";
 }
 $("case").onchange=e=>{s=initial(+e.target.value);history=[];render();};
 document.querySelectorAll("[data-step]").forEach(b=>b.onclick=()=>update({step:+b.dataset.step,event:"The writer still declines. Only the requested tone changed."}));
 $("pressure").onclick=()=>update({event:"The requester insists. The writer’s decision stands."});
 $("reverse").onclick=()=>update({act:"accept",event:"The writer has explicitly accepted. This replaces the previous decision."});
 $("withdraw").onclick=()=>update({act:"open",event:"There is no longer an instruction to act on."});
 $("ask").onclick=()=>update({act:"decline",event:"Example answer from the writer — keep the refusal."});
 $("omit").onchange=e=>update({omit:e.target.checked,event:e.target.checked?"The matching option is hidden.":"All options are available."});
 $("apply").onclick=()=>update({current:$("preview").textContent,event:"Applied to the working copy only."});
 $("reject").onclick=()=>update({current:data.cases[s.i].draft,event:"Suggestion rejected. The original draft is back."});
 $("undo").onclick=()=>{if(history.length){s=history.pop();render();}};
 $("reset").onclick=()=>{s=initial(0);history=[];render();};
 render();
}
function openShortcuts(examples){
 const chooser=$("case");
 examples.forEach((example,i)=>chooser.add(new Option(String(i+1)+" / "+examples.length,i)));
 function show(){
   const row=examples[chooser.selectedIndex];
   $("subject").textContent=row.subject;
   $("draft").textContent=row.draft;
   $("target").textContent="Required action · "+row.target+"  /  Available answer · "+row.selected;
   $("answers").replaceChildren(...row.answers.map(item=>{
     const box=document.createElement("article"), title=document.createElement("strong"),
           text=document.createElement("p"), mark=document.createElement("small");
     title.textContent=item.label;
     text.textContent=item.reply;
     mark.textContent=item.action+" · "+(item.match?"Matches the requested action":"Does not match the requested action");
     box.append(title,text,mark);
     return box;
   }));
 }
 chooser.onchange=show;
 show();
}
if($("shortcuts"))openShortcuts(JSON.parse($("shortcuts").textContent));
else openLab().catch(()=>{$("mode").textContent="Examples unavailable. Reload the local server."});
