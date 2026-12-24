"""write the Etsy listing file. usage: from listing import write"""
import json
def write(path,title,tags,desc,style,shots):
    while len(title)>140: title=title.rsplit(', ',1)[0]
    assert len(title)<=140 and len(tags)==13 and all(len(t)<=20 for t in tags),(len(title),[t for t in tags if len(t)>20])
    out=[]
    for i,(tab,scene,props,head,sub,call) in enumerate(shots,1):
        d={"product":{"type":style["type"],"name":style["name"],"screen_content":f"use the provided screenshot of the {tab} tab unchanged, no edits to text, colors or layout"},"scene":scene,"props":props,
           "typography":{"headline":head,"subline":sub,"font_style":"bold modern sans-serif","color":style["text"]},"photography":{"lighting":style["light"],"shadow_style":"soft realistic shadows","focus":"screen text sharp and fully legible"},
           "background":{"color":style["bg"]},"post_processing":{"color_grade":style["grade"]},"output":{"aspect_ratio":"4:3","resolution":"2000x1500"},"avoid":["brand logos","faces","changed screen text"]}
        if call: d["callouts"]=call
        out.append(f"{i}. {tab} tab\n{json.dumps(d,indent=2,ensure_ascii=False)}")
    open(path,'w').write("TITLE\n"+title+"\n\n13 TAGS\n"+", ".join(tags)+"\n\nDESCRIPTION\n"+desc.strip()+"\n\nIMAGE PROMPTS\n"+"\n\n".join(out)+"\n")
