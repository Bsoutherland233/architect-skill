"""Turn one checked review into a page the person can open in a browser. Python standard library only.

python make_page.py <review.json> <folder to save in>            the review: every item, with its choices
python make_page.py <review.json> <folder to save in> --after    before and after: only the fixes that got a yes

The design lives here, so every page looks the same. The words live in the review, which has to fit
schemas/page.schema.json. check.py looks at both the review and the page, and nothing is saved if either fails.
It never saves over a file: if the name is taken, the new page gets a number. The page sends nothing. It asks
Google Fonts for its typeface, and uses the computer's own when it is offline.
"""
import hashlib, html, json, re, sys
from pathlib import Path

sys.dont_write_bytecode = True  # leave nothing behind in the skill's folder
from check import ASK, DISCLAIMER, FONT, LAST, SAFE, WAYS, answered, check_page, check_review, decided, read, worst

ICON = {
 "list": '<path d="M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01"/>',
 "check": '<circle cx="10.5" cy="10.5" r="6.5"/><path d="m20 20-4.8-4.8M7.8 10.6l2 2 3.6-3.9"/>',
 "ask": '<path d="M4 5h16v11H11l-4.5 4v-4H4z"/><path d="M8.5 10.5h.01M12 10.5h.01M15.5 10.5h.01"/>',
 "sheet": '<path d="M4 4h16v16H4zM4 9.5h16M4 14.7h16M10 9.5V20"/>',
 "send": '<path d="M20.5 3.5 3.5 10.2l6.8 3.5 3.5 6.8zM20.5 3.5 10.3 13.7"/>',
 "read": '<path d="M6 3.5h8l4 4v13H6zM14 3.5v4h4M9 12h6M9 16h6"/>',
 "code": '<path d="m8.5 7-5 5 5 5M15.5 7l5 5-5 5"/>',
 "write": '<path d="M4 20h4L19.5 8.5l-4-4L4 16zM13 7l4 4"/>',
 "tick": '<path d="m5 12.5 4.5 4.5L19 7.5"/>', "plus": '<path d="M12 5v14M5 12h14"/>',
}
CSS = """
:root{--ink:#18231c;--soft:#526057;--line:#dfe5e0;--leaf:#d6f3bd;--leaf-deep:#2f6d14;--paper:#fff;
--red:#fde0da;--yellow:#fdf0b8;--blue:#d9e9fc;--face:"Schibsted Grotesk","Segoe UI",system-ui,sans-serif}
*{box-sizing:border-box}
html{scrollbar-color:#b9c4bc #fff;-webkit-text-size-adjust:100%;scroll-padding-top:1rem;scroll-padding-bottom:6rem}
body{margin:0;background:var(--paper);color:var(--ink);font:400 1.0625rem/1.55 var(--face);-webkit-font-smoothing:antialiased}
::selection{background:var(--leaf)}
:focus-visible{outline:3px solid var(--leaf-deep);outline-offset:3px;border-radius:6px}
.wrap{width:min(1040px,100% - 3rem);margin-inline:auto}
h1,h2,h3,p,ul,ol,dl,dd{margin:0}ul,ol{padding:0;list-style:none}
h1,h2,h3{text-wrap:balance;letter-spacing:-.02em;line-height:1.14}
p,dd,li{text-wrap:pretty}
h1{font-size:clamp(2.3rem,5.4vw,4rem);font-weight:700;max-width:17ch;letter-spacing:-.032em;line-height:1.06}
h2{font-size:clamp(1.6rem,3vw,2.15rem);font-weight:700}
svg{fill:none;stroke:currentColor;stroke-width:1.75;stroke-linecap:round;stroke-linejoin:round}
section{margin-top:clamp(3.5rem,8vw,6rem)}
.sub{margin-top:.75rem;color:var(--soft);max-width:60ch;font-size:1.125rem}
.top{display:flex;justify-content:space-between;gap:1rem;padding-block:1.5rem;color:var(--soft)}
.top b{color:var(--ink);font-weight:650}
.verdict{padding-top:clamp(1.5rem,5vw,3.5rem)}
mark{color:inherit;background:linear-gradient(var(--leaf),var(--leaf)) 0 82%/100% .42em no-repeat;animation:sweep .9s .25s cubic-bezier(.16,1,.3,1) backwards}
@keyframes sweep{from{background-size:0 .42em}}
.map{display:grid;grid-template-columns:repeat(var(--n),1fr);margin-top:clamp(2.25rem,5vw,3.5rem)}
.map li{position:relative;padding-right:1.25rem}
.map li:not(:last-child)::before{content:"";position:absolute;top:35px;left:72px;right:0;height:2px;background:var(--line)}
.node{position:relative;width:72px;height:72px;border-radius:50%;display:grid;place-items:center;border:2px solid var(--line);background:#fff}
.node svg{width:30px;height:30px}
.s-red .node{background:var(--red);border-color:var(--red)}.s-yellow .node{background:var(--yellow);border-color:var(--yellow)}
.s-blue .node{background:var(--blue);border-color:var(--blue)}.s-new .node{background:var(--leaf);border-color:var(--leaf)}
.map p{color:var(--soft);font-size:1rem;margin-top:.3rem}
.map .name{color:var(--ink);font-weight:650;letter-spacing:-.02em;margin-top:1.1rem;font-size:1.0625rem;line-height:1.25}
.s-red .st,.s-new .st{color:var(--ink);font-weight:650}
.facts{display:grid;grid-template-columns:repeat(3,1fr);gap:1.5rem 2.5rem;margin-top:clamp(2.5rem,5vw,3.75rem)}
dt{font-weight:650}
.facts dd{margin-top:.2rem}
.who{width:100%;border-collapse:collapse;margin-top:1.5rem;text-align:left}
.who th,.who td{padding:.95rem 1.1rem;vertical-align:top;border-bottom:1.5px solid var(--line);font-weight:400}
.who thead th{font-weight:650;padding-block:.6rem}
.who tbody th{font-weight:650;white-space:nowrap;padding-left:0}
.who td:last-child,.who thead th:last-child{background:var(--leaf);border-color:#c0e4a3}
.who thead th:last-child{border-radius:12px 12px 0 0}.who tbody tr:last-child td:last-child{border-radius:0 0 12px 12px;border-color:var(--leaf)}
.good{margin-top:1.5rem;display:grid;grid-template-columns:1fr 1fr;gap:.9rem 3rem}
.good li{display:flex;gap:.8rem}.good svg{flex:0 0 26px;height:26px;color:var(--leaf-deep);stroke-width:2.5}
.btn{display:inline-block;border:0;border-radius:999px;background:var(--ink);color:#fff;font:650 1.0625rem/1.2 var(--face);padding:.9rem 1.5rem;cursor:pointer;transition:background .2s}
.btn:hover{background:#33463a}
.start{margin-top:1.5rem}
.cat{margin-top:2.5rem}
.cat h3{font-size:1.25rem;font-weight:700;display:flex;justify-content:space-between;gap:1rem;padding:.8rem 1.1rem;border-radius:12px}
.cat h3 span:last-child{font-weight:400;letter-spacing:0;font-size:1.0625rem}
.red h3{background:var(--red)}.yellow h3{background:var(--yellow)}.blue h3{background:var(--blue)}
.item{border-bottom:1.5px solid var(--line)}
.item>summary{list-style:none;cursor:pointer;display:grid;grid-template-columns:2.2rem minmax(0,1fr) auto 24px;gap:.75rem;align-items:center;padding:1rem 1.1rem;font-weight:650;font-size:1.125rem;line-height:1.3}
summary::-webkit-details-marker{display:none}
.num{color:var(--soft);font-weight:400;font-variant-numeric:tabular-nums}
.ans{font-weight:650;font-size:1rem;color:var(--leaf-deep);text-align:right}
.item>summary svg{width:24px;height:24px;transition:transform .3s cubic-bezier(.16,1,.3,1)}
.item[open]>summary svg{transform:rotate(45deg)}
.item>summary:hover .t{text-decoration:underline;text-decoration-thickness:2px;text-underline-offset:.22em;text-decoration-color:var(--leaf-deep)}
.item[open]{border:1.5px solid var(--line);border-radius:16px;margin-block:1rem;overflow:clip}
.red .item[open]>summary{background:var(--red)}.yellow .item[open]>summary{background:var(--yellow)}.blue .item[open]>summary{background:var(--blue)}
.body{padding:1.5rem clamp(1.1rem,3.5vw,2.25rem) 2rem}
.where{color:var(--soft)}
.parts{display:grid;gap:1.15rem;margin-top:1rem;max-width:66ch}
.parts dd{margin-top:.1rem}
.more{margin-top:1.4rem}
.more>summary{cursor:pointer;list-style:none;width:fit-content;font-weight:650;text-decoration:underline;text-decoration-thickness:2px;text-decoration-color:#9bcf74;text-underline-offset:.28em;padding:.25rem 0}
.more>summary:hover{text-decoration-color:var(--ink)}
.pair{display:grid;grid-template-columns:1fr 1fr;gap:1rem;margin-top:1rem}
.pair>div{padding:1rem 1.2rem 1.1rem;border-radius:12px;border:1.5px solid var(--line)}
.pair>.to{background:var(--leaf);border-color:var(--leaf)}
.pair dd{margin-top:.15rem}
.slips{display:flex;align-items:center;gap:.65rem;flex-wrap:wrap;font-weight:650;margin-top:.9rem}
.slip{background:#fff;border:1.5px solid var(--ink);border-radius:6px;padding:.4rem .7rem;line-height:1.2}
.slip small{display:block;font-weight:400;font-size:.9375rem;color:var(--soft)}
.op{font-size:1.4rem;line-height:1}.res{white-space:nowrap}
.want{margin-top:1.75rem;padding-top:1.5rem;border-top:1.5px solid var(--line)}
.want p:first-child{font-weight:700;font-size:1.25rem;letter-spacing:-.02em}
.choices{display:flex;flex-wrap:wrap;gap:.6rem;margin-top:1.1rem}
.choices button{font:650 1rem/1.25 var(--face);color:var(--ink);background:#fff;border:1.5px solid #aab6ad;border-radius:999px;padding:.7rem 1.15rem;cursor:pointer;transition:background .2s,border-color .2s}
.choices button:hover{border-color:var(--ink)}
.choices .mine{background:var(--leaf);border-color:var(--leaf)}
.choices [aria-pressed=true]{background:var(--ink);border-color:var(--ink);color:#fff}
.out{margin-top:1.25rem;width:100%;min-height:15rem;border:1.5px solid #aab6ad;border-radius:12px;padding:1rem 1.2rem;font:400 1rem/1.6 var(--face);color:var(--ink);resize:vertical;caret-color:var(--leaf-deep)}
.bar{position:sticky;bottom:0;background:#fff;box-shadow:0 -1.5px 0 var(--line);margin-top:4rem;padding-block:.8rem;z-index:2}
.bar .wrap{display:flex;justify-content:space-between;align-items:center;gap:1rem}
.fine{color:var(--soft);margin-top:1.5rem;max-width:62ch}
.card{border:1.5px solid var(--line);border-radius:16px;overflow:clip;margin-top:1.5rem}
.card h3{font-size:1.2rem;font-weight:700;padding:1rem clamp(1.1rem,3.5vw,2.25rem)}
.card.red h3{background:var(--red)}.card.yellow h3{background:var(--yellow)}.card.blue h3{background:var(--blue)}
.card .body{padding-top:1.1rem;padding-bottom:1.6rem}
.final{border:2px solid var(--ink);border-radius:16px;padding:clamp(1.4rem,4vw,2.5rem);margin-block:clamp(3.5rem,8vw,6rem)}
.final .parts{margin-top:1.4rem}
.ways{margin-top:.9rem;display:grid;gap:.6rem;list-style:decimal;padding-left:1.4rem}
@media(max-width:760px){
.wrap{width:calc(100% - 2rem)}
.map{grid-template-columns:1fr}
.map li{display:grid;grid-template-columns:56px 1fr;column-gap:1.1rem;padding:0 0 1.4rem;align-content:start}
.map li:not(:last-child)::before{top:56px;bottom:0;left:27px;right:auto;width:2px;height:auto}
.node{width:56px;height:56px;grid-row:1/4}.node svg{width:25px;height:25px}
.map p{margin-top:.1rem}.map .name{margin-top:.3rem}
.facts,.good,.pair{grid-template-columns:1fr}.pair{gap:.6rem}
.who thead{display:none}.who tr{display:grid;padding-bottom:1rem}.who tbody th{border:0;padding:.9rem 0 .4rem}
.who td{border:1.5px solid var(--line);border-radius:12px;padding:.8rem 1rem}.who td+td{margin-top:.5rem;border-color:var(--leaf)!important;border-radius:12px!important}
.who td::before{content:attr(data-l);display:block;font-weight:650}
.item>summary{grid-template-columns:1.6rem minmax(0,1fr) 24px;padding-inline:.9rem;gap:.6rem}
.ans{grid-column:2;grid-row:2;text-align:left}.ans:empty{display:none}.item>summary svg{grid-column:3;grid-row:1}
.choices button{flex:1 1 100%;text-align:left}}
@media(prefers-reduced-motion:reduce){*{animation:none!important;transition:none!important}}
@media print{.bar,.choices,.start{display:none}}
"""
JS = """
(function(){
var items=[].slice.call(document.querySelectorAll('.item')),answers={},KEY='architect-'+document.body.dataset.review,
bar=document.getElementById('count'),out=document.getElementById('out'),calm=matchMedia('(prefers-reduced-motion: reduce)').matches;
try{answers=JSON.parse(localStorage.getItem(KEY))||{}}catch(e){}
if(typeof answers!=='object')answers={};
function show(el){el.scrollIntoView({behavior:calm?'auto':'smooth',block:'start'})}
function open(el){items.forEach(function(d){d.open=d===el});if(el){el.querySelector('summary').focus({preventScroll:true});requestAnimationFrame(function(){show(el)})}}
function draw(){
  var n=0,lines=[],left=[];
  items.forEach(function(d){var a=answers[d.id];d.querySelector('.ans').textContent=a||'';
    d.querySelectorAll('.choices button').forEach(function(b){b.setAttribute('aria-pressed',String(b.dataset.a===a))});
    if(a){n++;lines.push(d.dataset.line+': '+a)}else left.push(d.dataset.line)});
  bar.textContent=n+' of '+items.length+' answered';
  out.value=n?'My answers for the '+document.title+':\\n\\n'+lines.join('\\n')+(left.length?'\\n\\nNot answered yet: '+left.length:''):'Your answers will show up here.';
  try{localStorage.setItem(KEY,JSON.stringify(answers))}catch(e){}
}
items.forEach(function(d,k){
  d.querySelector('summary').addEventListener('click',function(e){e.preventDefault();if(d.open)d.open=false;else open(d)});
  d.querySelectorAll('.choices button').forEach(function(b){b.addEventListener('click',function(){
    answers[d.id]=b.dataset.a;draw();
    var next=items.slice(k+1).concat(items.slice(0,k)).filter(function(x){return !answers[x.id]})[0];
    setTimeout(function(){if(next)open(next);else{open(null);show(document.getElementById('answers'))}},calm?0:450)})})});
document.getElementById('start').addEventListener('click',function(){open(items.filter(function(x){return !answers[x.id]})[0]||items[0])});
document.getElementById('copy').addEventListener('click',function(){var b=this;
  function done(ok){b.textContent=ok?'Copied. Paste it in the chat.':'Select the text and copy it';if(!ok){show(document.getElementById('answers'));out.focus();out.select()}setTimeout(function(){b.textContent='Copy my answers'},3500)}
  function old(){out.focus({preventScroll:true});out.select();var ok=false;try{ok=document.execCommand('copy')}catch(e){}done(ok)}
  if(navigator.clipboard)navigator.clipboard.writeText(out.value).then(function(){done(true)},old);else old()});
draw();
})();
"""
WHO = {"ai": ("🤖", "AI"), "code": ("⚙️", "Code"), "you": ("👤", "You")}
TO = ' class="to"'
DOT = {"red": "🔴", "yellow": "🟡", "blue": "🔵"}
TOOL = {"red": ("Must-fix", "Must fix first"), "yellow": ("Fix-soon", "Fix soon"), "blue": ("Small cleanup", "Small cleanup")}
IDEA = {"red": ("Settle-first", "Settle first"), "yellow": ("Settle-soon", "Settle soon"), "blue": ("Nice-to-have", "Nice to have")}


def E(text):
    return html.escape(str(text), quote=True)


def icon(name):
    return f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICON[name]}</svg>'


def part(label, text):
    return f"<div><dt>{label}</dt><dd>{text}</dd></div>"


def slips(side):
    slip = lambda s: f'<span class="slip"><small>{E(s["label"])}</small>{E(s["value"])}</span>'
    return (f'<span class="slips">{slip(side["left"])}<span class="op">{E(side["sign"])}</span>{slip(side["right"])}'
            f'<span class="res">→&nbsp; {E(side["result"])}</span></span>')


def pair(item):
    if "today" not in item:
        return ""
    box = lambda key, label, css: (f'<div{css}><dt>{label}</dt><dd>{WHO[item[key]["who"]][0]} {E(item[key]["text"])}'
                                   f'{slips(item["picture"][key]) if "picture" in item else ""}</dd></div>')
    return f'<dl class="pair">{box("today", "Today", "")}{box("after", "After", TO)}</dl>'


def steps(review, after=False):
    """After the answers, a step keeps the color of the worst item that is still open. With none open, it is fixed."""
    out = ""
    for s in review["steps"]:
        state, text = s["state"], s["today"]
        if after and state != "ok":
            mine = [review["items"][n - 1] for n in s["items"]]
            still = [i for i in mine if answered(i) != "yes"]
            state = worst(still) if still else "new"
            text = s["after"] if not still else "Partly fixed" if len(still) < len(mine) else text
        who = "" if after else f'<p>{" and ".join(" ".join(WHO[w]) for w in s["who"])}</p>'
        out += (f'<li class="s-{state}"><div class="node">{icon(s["icon"])}</div><p class="name">{E(s["name"])}</p>'
                f'{who}<p class="st">{DOT[state] + " " if state in DOT else ""}{E(text)}</p></li>')
    return f'<ol class="map" style="--n:{len(review["steps"])}">{out}</ol>'


def card(k, item, label):
    options = item.get("options")
    first = options[0] if options else "Yes"
    rest = [*options[1:], "Explain it simpler", "Later"] if options else ["Explain it simpler", "Show me other options", "No or later"]
    button = lambda value, text, css: f'<button type="button" aria-pressed="false" class="{css}" data-a="{E(value)}">{E(text)}</button>'
    choices = button(first, f"🟢 {first} (my pick)", "mine") + "".join(button(r, r, "") for r in rest)
    better = f'<dl class="parts">{part("Why it&#x27;s better", E(item["better"]))}</dl>'
    return f"""<details class="item {item["color"]}" id="i{k}" data-line="{E(label + ", " + item["title"])}"><summary><span class="num">{label.split()[-3]}</span><span class="t">{E(item["title"])}</span><span class="ans"></span>{icon("plus")}</summary>
<div class="body"><p class="where">{label}</p>
<dl class="parts">{part("What&#x27;s happening", E(item["what"]))}{part("ELI5", E(item["eli5"]))}{part("The fix", E(item["fix"]))}</dl>
<details class="more"><summary>Why it matters{", and AI vs code" if "today" in item else ""}</summary><dl class="parts">{part("Why it matters", E(item["why"]))}</dl>{pair(item)}{better}</details>
<div class="want"><p>{"Which one do you want?" if options else "Want this fix?"}</p><p>🟢 <b>My pick:</b> {E(item["pick"])}</p><div class="choices">{choices}</div></div></div></details>"""


def shell(review, title, body, tail=""):
    key = hashlib.sha256(json.dumps(review, sort_keys=True).encode("utf-8")).hexdigest()[:16]
    return f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="{SAFE}">
<meta name="viewport" content="width=device-width, initial-scale=1"><meta name="referrer" content="no-referrer"><title>{E(title)}</title>
<link rel="stylesheet" href="{E(FONT)}">
<style>{CSS}</style></head><body data-review="{key}"><div class="wrap"><div class="top"><b>{E(review["name"])} review</b><span>{E(review["date"])}</span></div>
{body}</div>{tail}</body></html>
"""


def review_page(review):
    idea, items, name = review["kind"] == "idea", review["items"], E(review["name"])
    words = IDEA if idea else TOOL
    many = {c: sum(i["color"] == c for i in items) for c in DOT}
    groups, seen = {c: "" for c in DOT}, dict.fromkeys(DOT, 0)
    for k, item in enumerate(items):
        c = item["color"]
        seen[c] += 1
        groups[c] += card(k, item, f"{DOT[c]} {words[c][0]} {seen[c]} of {many[c]}")
    found = "".join(f'<div class="cat {c}"><h3><span>{DOT[c]} {words[c][1]}</span><span>{many[c]}</span></h3>{groups[c]}</div>' for c in DOT)
    notes = [review["opening"]["practices"]] if "practices" in review["opening"] else []
    notes += ["One run may not find everything."] if review["big"] else []
    if not review["second_look"]:
        notes.append("I could not take the second look for red items, so there may be more than these.")
    if "not_opened" in review:
        notes.append(f"Not opened: {review['not_opened']}")
    v, o = review["verdict"], review["opening"]
    facts = (part("What it would do" if idea else "What it does", E(" ".join(filter(None, (o["does"], o.get("settings")))))) + part("ELI5", E(o["eli5"]))
             + part("Is it worth building?" if idea else "Can you use it now?", E(o["use_now"])))
    late = "With the tool" if idea else "After the fixes"
    who = "".join(f'<tr><th scope="row">{" ".join(WHO[w])}</th><td data-l="Today">{E(review["who"][w]["today"])}</td>'
                  f'<td data-l="{late}">{E(review["who"][w]["after"])}</td></tr>' for w in WHO)
    good = "".join(f'<li>{icon("tick")}<span>{E(g)}</span></li>' for g in review["works"])
    end = v.get("end", "")
    end = E(end if end[:1] in tuple(",.;:!?") else f" {end}")
    body = f"""<header class="verdict"><h1>{E(v["start"])} <mark>{E(v["marked"])}</mark>{end}</h1>{steps(review)}
<dl class="facts">{facts}</dl></header>
<main><section><h2>{"Who would do what" if idea else "Who does what"}</h2><table class="who"><thead><tr><td></td><th scope="col">Today</th><th scope="col">{late}</th></tr></thead><tbody>{who}</tbody></table></section>
<section><h2>{"What&#x27;s already good" if idea else "What already works"}</h2><ul class="good">{good}</ul></section>
<section><h2>What I found</h2><p class="sub">Open an item, read the card and pick an answer. The next one opens by itself. Nothing changes from here.</p>
<button class="btn start" id="start" type="button">Start with the first one</button>{found}
<p class="fine">{E(" ".join(notes))}</p></section>
<section id="answers"><h2>Your answers</h2><p class="sub">Copy these and paste them in the chat. You'll go over any questions there, then get your before and after page.</p>
<textarea class="out" id="out" readonly aria-label="Your answers"></textarea></section></main>"""
    return shell(review, f"{review['name']} review", body, '<div class="bar"><div class="wrap"><span id="count" role="status"></span>'
                 f'<button class="btn" id="copy" type="button">Copy my answers</button></div></div><script>{JS}</script>')


def after_page(review):
    items = review["items"]
    title = lambda i: f'{DOT[i["color"]]} {E(i["title"])}'
    done = "".join(f'<article class="card {i["color"]}"><h3>{title(i)}</h3><div class="body">'
                   f'<p>{"You picked: " + E(i["answer"]) + ". " if "options" in i else ""}{E(i["fix"])}</p>{pair(i)}</div></article>'
                   for i in items if answered(i) == "yes")
    left = "".join(f'<section><h2>{head}</h2><ul class="good">{rows}</ul></section>' for key, head in (("later", "Saved for later"), ("no", "You said no"))
                   if (rows := "".join(f"<li>{title(i)}</li>" for i in items if answered(i) == key)))
    ways = "".join(f'<li>{"🟢 " if n == 0 else ""}{E(w)}</li>' for n, w in enumerate(WAYS))
    kind = "Skill" if review["kind"] == "skill" else review["kind"].capitalize()
    body = f"""<header class="verdict"><h1>{E(review["name"])}, <mark>before and after</mark></h1>
<p class="sub">These are the fixes you said yes to. Nothing has changed yet.</p>{steps(review, True)}</header>
<main><section><h2>What changes</h2>{done}</section>{left}
{LAST}<h2>🏁 FINAL PROCEDURES</h2><dl class="parts">{part(kind + " reviewed", E(review["name"]))}{part("What you decided", E(decided(review)))}{part("What gets better", E(review["end"]["better"]))}{part("ELI5", E(review["end"]["eli5"]))}
{part("⚠️ Disclaimer", E(DISCLAIMER))}{part("What happens now", E(ASK[0]) + "<br>" + E(ASK[1]))}</dl><ol class="ways">{ways}</ol><p class="fine">Tell me your pick in the chat.</p></section></main>"""
    return shell(review, f"{review['name']} before and after", body)


def save(folder, name, text):
    """Open with "x", so a file that is already there can never be replaced."""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', " ", name).strip(" .")
    for n in range(1, 1000):
        path = folder / f"{name}{f' {n}' if n > 1 else ''}.html"
        try:
            with open(path, "x", encoding="utf-8", newline="\n") as file:
                file.write(text)
            return path
        except FileExistsError:
            continue
    sys.exit("FAIL too many pages with that name")


def main():
    after = "--after" in sys.argv[1:]
    given = [a for a in sys.argv[1:] if a != "--after"]
    if len(given) != 2 or not Path(given[1]).is_dir():
        sys.exit("Give the review and a folder that is there: python make_page.py <review.json> <folder> [--after]")
    review = read(given[0])
    bad = check_review(review, after)
    if not bad:
        page = after_page(review) if after else review_page(review)
        bad = check_page(review, page, after)
    if bad:
        print("\n".join("FAIL " + b for b in bad), "\nNo page was saved.")
        return 1
    print("Saved:", save(Path(given[1]), f"{review['name']} {'before and after' if after else 'review'}", page))
    return 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
