"""Register the first block after the workstation GPU reservation was released."""

import json
from copy import deepcopy
from pathlib import Path

import w39_register as reg
from w39_selected_field import GATE, SIZES
from w39_source import COSO, SUPPORT, WAVES

DEST = reg.PUBLIC.parent / "block-04"
READ = lambda path: json.loads(path.read_bytes())


def register():
    week=reg.WEEK
    prior=READ(week/"blocks/4/block3-proof.json")
    if (week/"workstation-gpu-hold.json").exists() or (week/"blocks/4/armed.json").exists():
        raise ValueError("Reservation or previously armed block")
    hold=READ(week/"blocks/4/previous-workstation-gpu-hold.json")
    if reg.sha((week/"jobs/G18"/COSO/"W-need/rows.jsonl").read_bytes()) != hold["rowsPin"]:
        raise ValueError("G18 parked prefix differs")
    packet,bundle=reg.freeze(4,DEST)
    upstream=dict(prior["upstream"])
    old=READ(reg.PUBLIC.parent/"block-02/closure.json")
    upstream.update({"sources/"+s+".json":old["sources"]["source-"+s]["receiptPin"] for s in (SUPPORT,WAVES)})
    for job in ("Q37","Q39","Q41"):
        for s in (SUPPORT,WAVES):
            upstream[f"jobs/{job}/{s}/done.json"]=old["jobs"][job+"-"+s]["sourceReceiptPin"]
    upstream.update({"jobs/Q39/"+COSO+"/done.json":"71d33e7c68c2db1052408df5f468e2dc43426d191ea3f69d604f505510c71c94",
        "sources/"+COSO+".json":"f47e302ce3b998233945deffabc44ff93fed4ea32267b2f0a2394afdcdfbd81c",
        "jobs/Q37/"+COSO+"/done.json":"19838c604b73166d94629c92414aa8791061b4eeaa55ebdab1351a3b78599b84",
        "cards/TP92a/result.json":old["cards"]["TP92a"]["sourceReceiptPin"],
        "cards/TP94a/result.json":prior["cards"]["TP94a"]["result.json"],
        "cards/TP101/gate/gate.json":GATE})
    for name in ("spark_gpu","workstation_gpu","spark_cpu","workstation_cpu"):
        plan=reg.build(name,packet,bundle,4,DEST)
        registered={u["id"]:u for u in plan["units"]}
        pins=READ(DEST/(name.split("_")[0]+"-code.json"))
        base=plan["week"]+"/"
        units=[]
        def make(template,unit_id,args,module,expected,files=(),hours=None):
            u=deepcopy(registered[template])
            u.update(id=unit_id,cmd=u["cmd"][:4]+args,script="scripts/"+module+".py",
                     scriptPin=pins["scripts/"+module+".py"],needs=[],needs_files=[base+p for p in files],
                     inputPins={base+p:upstream[p] for p in files if p in upstream},
                     estimatedHours=hours,filler=False,expected=[base+expected],
                     report="docs/exchange/r48/R39-"+unit_id+".md")
            plan["code"][u["script"]]=u["scriptPin"]
            units.append(u)
            return u
        if name.endswith("_gpu"):
            local=name.startswith("workstation")
            if local:
                order=[("G18",s) for s in (COSO,SUPPORT,WAVES)]+[("G22",s) for s in (SUPPORT,WAVES)]+[("G21",WAVES)]
                for job,s in order:
                    u=registered[job+"-"+s]
                    file="copies/"+s+".json"
                    u["inputPins"]={base+file:reg.sha((week/file).read_bytes())}
                    if job=="G18" and s==COSO:
                        u["resume"]={"saved":hold["durable"],"rowsPin":hold["rowsPin"],"protocolPin":hold["protocolPin"]}
                    units.append(u)
            job="G19" if local else "Q42"
            for source,size in SIZES.items():
                origin={"ed":None,"envent":None}.get(source,"copies/"+source+".json")
                inputs=["cards/TP101/gate/gate.json","jobs/"+("G17" if local else "Q38")+"/done.json"]
                if origin:inputs.append(origin)
                make("G17" if local else "Q38",job+"-"+source,[job,source],"w39_selected_field",f"jobs/{job}/{source}/done.json",
                     inputs,hours=size*(10.4 if local else 8.8)/87258)
            units.extend([registered[k] for k in (("G13r",) if local else ("Q45","Q24b"))])
        elif name=="workstation_cpu":
            for j,sets in (("G18",(COSO,SUPPORT,WAVES)),("G22",(SUPPORT,WAVES)),("G21",(WAVES,)),("G19",tuple(SIZES))):
                for s in sets:
                    make("upload-G17",f"upload-{j}-{s}",["upload",f"{j}/{s}"],"w39_cpu",f"copies/{j}/{s}-uploaded.json",
                         [f"jobs/{j}/{s}/done.json"])
        else:
            for c in ("TP97a","TP97b","TP97c","TP97d","TP92b","TP92e","TP94h"):
                s=COSO if c.startswith("TP97") else WAVES if c=="TP94h" else SUPPORT
                op="cell_contrast" if c in ("TP97b","TP97d") else "own_cross"
                req=[f"replay/{op}.ok",f"sources/{s}.json",f"jobs/Q37/{s}/done.json"]
                mod="w39_social" if s==COSO else "w39_episodes" if s==SUPPORT else "w39_waves"
                if c in ("TP97a","TP97c"):req.append("cards/TP92a/result.json")
                if c in ("TP97a","TP97c","TP92b"):req.extend([f"jobs/{j}/{s}/done.json" for j in ("Q39","G18")])
                if c=="TP92e":req.extend([f"jobs/{j}/{s}/done.json" for j in ("Q41","G22")])
                if c=="TP94h":req.extend(["cards/TP94a/result.json",f"jobs/Q41/{s}/done.json"])
                make("card-TP92a","card-"+c,["card",c],mod,f"cards/{c}/result.json",req)
        plan["units"]=units
        reg.dump(DEST/(name+".json"),plan)


if __name__=="__main__":
    register()
