import streamlit as st
from html import escape

CSS = """<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@600;800&family=DM+Sans:wght@400;500;700&display=swap');
@property --n{syntax:'<integer>';initial-value:0;inherits:false}
html,body,.stApp{font-family:'DM Sans',sans-serif}
h1,h2,h3{font-family:'Sora',sans-serif!important;letter-spacing:-.02em}
.stApp{background:radial-gradient(900px 420px at 85% -10%,#1b2f6e66 0,transparent 70%),radial-gradient(700px 380px at 0% 0%,#5a0f2166 0,transparent 70%),#060a17}
[data-testid="stSidebar"]{background:#050816;border-right:1px solid #16214a}
[data-testid="stMetric"],.stPlotlyChart,[data-testid="stExpander"]{background:#0d1530;border:1px solid #1c2a55;border-radius:16px;padding:14px 16px}
.stButton>button{border-radius:999px;border:1px solid #27407f;background:#0d1530;font-weight:700;transition:all .2s}
.stButton>button:hover{border-color:#ff3b4e;color:#ff3b4e;transform:translateY(-1px)}
button[kind="primary"],[data-testid="stBaseButton-primary"]{background:linear-gradient(90deg,#ff3b4e,#3d8bff)!important;border:0!important;color:#fff!important}
footer{visibility:hidden}
.hero h1{font-size:2.5rem;font-weight:800;margin:6px 0 0}
.hero p{color:#8d9bc4;margin:0}
.chip{display:inline-block;padding:3px 12px;border-radius:999px;background:#3d8bff22;color:#8ec5ff;font-weight:700;font-size:.78rem;letter-spacing:.06em;text-transform:uppercase}
.photo{position:relative;max-width:440px;margin:12px 0;border-radius:20px;overflow:hidden;border:1px solid #27407f;box-shadow:0 0 0 1px #0003,0 18px 50px #3d8bff22}
.photo img{display:block;width:100%}
.beam{position:absolute;left:0;right:0;top:0;height:4px;background:linear-gradient(90deg,transparent,#ff3b4e,#3d8bff,transparent);box-shadow:0 0 22px 6px #3d8bff99;animation:sweep 1.5s ease-in-out infinite alternate}
.scan::after{content:"";position:absolute;inset:12px;border:2px solid #8ec5ff88;border-radius:14px;animation:pulse 1.1s ease-in-out infinite alternate}
.tag{position:absolute;left:14px;bottom:14px;background:#060a17cc;backdrop-filter:blur(6px);padding:6px 14px;border-radius:999px;font-weight:700;font-size:.85rem;border:1px solid #27407f}
.scan .tag{color:#ff7a86;animation:pulse 1s ease-in-out infinite alternate}
.done .tag{color:#8ec5ff}
.done .beam{display:none}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px;margin:14px 0}
.tile{background:linear-gradient(160deg,#101b3d,#0b1330);border:1px solid #1c2a55;border-top:3px solid var(--c);border-radius:16px;padding:14px 16px;animation:up .55s ease both;animation-delay:calc(var(--i) * .1s)}
.tile small{color:#8d9bc4;text-transform:uppercase;letter-spacing:.08em;font-size:.72rem}
.tile .val{font-family:'Sora',sans-serif;font-size:2.2rem;font-weight:800;color:var(--c);line-height:1.15}
.tile .val span{font-size:.9rem;color:#8d9bc4;font-weight:500}
.tile em{display:block;color:#8d9bc4;font-style:normal;font-size:.8rem}
.count{--n:0;animation:count 1.3s cubic-bezier(.2,.8,.2,1) forwards;counter-reset:n var(--n)}
.count::after{content:counter(n)}
@keyframes count{from{--n:0}to{--n:var(--v)}}
.split{display:flex;height:14px;border-radius:14px;overflow:hidden;background:#16224a;margin:6px 0 4px}
.split div{animation:grow 1.1s ease-out}
.legend{display:flex;gap:16px;color:#8d9bc4;font-size:.85rem;margin-bottom:10px}
.legend b{display:inline-block;width:10px;height:10px;border-radius:50%;margin-right:6px}
.fcard{display:flex;align-items:center;gap:14px;background:#0d1530;border:1px solid #1c2a55;border-left:4px solid #ff3b4e;border-radius:14px;padding:11px 16px;margin-top:9px;animation:up .5s ease both;animation-delay:calc(var(--i) * .12s)}
.fcard span{flex:1;font-weight:700}
.fcard small{color:#8d9bc4;font-weight:400}
.fcard em{font-style:normal;font-weight:800;color:#ff7a86}
.fcard u{text-decoration:none;color:#8ec5ff;font-weight:700}
.ring{width:230px;height:230px;border-radius:50%;margin:8px auto;display:grid;place-items:center;background:conic-gradient(var(--c) calc(var(--p) * 1%),#16224a 0)}
.ring>div{width:186px;height:186px;border-radius:50%;background:#080e22;display:flex;flex-direction:column;align-items:center;justify-content:center}
.ring b{font-family:'Sora',sans-serif;font-size:2.8rem;line-height:1}
.ring span{color:#8d9bc4;font-size:.85rem}
.ring i{color:var(--c);font-style:normal;font-weight:800;margin-top:4px}
.mbar{margin:0 0 14px}
.mtop{display:flex;justify-content:space-between;font-size:.9rem;margin-bottom:5px}
.mtop span:last-child{color:#8d9bc4}
.track{height:10px;background:#16224a;border-radius:10px;overflow:hidden}
.track div{height:100%;border-radius:10px;animation:grow .9s ease-out}
.meal{display:flex;gap:12px;align-items:center;background:#0d1530;border:1px solid #1c2a55;border-left:4px solid #3d8bff;border-radius:12px;padding:10px 14px;margin-top:8px}
.meal span{flex:1}
.meal em{color:#ff7a86;font-style:normal;font-weight:800}
@keyframes sweep{from{top:0}to{top:calc(100% - 4px)}}
@keyframes pulse{from{opacity:.45}to{opacity:1}}
@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}
@keyframes grow{from{width:0}}
@media(prefers-reduced-motion:reduce){*{animation:none!important}.count{--n:var(--v)}}
</style>"""

def setup():
    st.set_page_config(page_title="NutriFit AI", page_icon="🥗")
    st.markdown(CSS, unsafe_allow_html=True)

def photo_html(b64, scanning):
    label = "Scanning your food..." if scanning else "Analysis complete"
    return (f'<div class="photo {"scan" if scanning else "done"}"><img src="data:image/jpeg;base64,{b64}">'
            f'<div class="beam"></div><div class="tag">{label}</div></div>')

def stat(label, value, unit, color, note="", i=0):
    return (f'<div class="tile" style="--c:{color};--i:{i}"><small>{label}</small>'
            f'<div class="val"><b class="count" style="--v:{value:.0f}"></b> <span>{unit}</span></div>'
            f'<em>{escape(note)}</em></div>')

def split_bar(protein, carbs, fat):
    parts = [("Protein", protein * 4, "#3d8bff"), ("Carbs", carbs * 4, "#8ec5ff"), ("Fat", fat * 9, "#ff3b4e")]
    total = sum(p[1] for p in parts) or 1
    bar_html = "".join(f'<div style="width:{v / total * 100:.1f}%;background:{c}"></div>' for _, v, c in parts)
    legend = "".join(f'<span><b style="background:{c}"></b>{n} {v / total:.0%}</span>' for n, v, c in parts)
    return f'<div class="split">{bar_html}</div><div class="legend">{legend}</div>'

def food_card(i, name, grams, kcal, protein):
    return (f'<div class="fcard" style="--i:{i}"><span>{escape(str(name))} <small>{grams:.0f} g</small></span>'
            f'<u>{protein:.0f} g protein</u><em>{kcal:.0f} kcal</em></div>')

def ring(value, goal, color="#3d8bff", unit="kcal"):
    pct = min(value / goal, 1) * 100 if goal else 0
    if value > goal:
        color = "#ff3b4e"  # over target
    left = f"{max(goal - value, 0):.0f} left" if value <= goal else f"{value - goal:.0f} over"
    return (f'<div class="ring" style="--p:{pct:.1f};--c:{color}"><div><b>{value:.0f}</b>'
            f'<span>of {goal:.0f} {unit}</span><i>{left}</i></div></div>')

def bar(label, value, goal, color, unit="g"):
    pct = min(value / goal, 1) * 100 if goal else 0
    return (f'<div class="mbar"><div class="mtop"><span>{label}</span>'
            f'<span>{value:.0f} / {goal:.0f} {unit}</span></div>'
            f'<div class="track"><div style="width:{pct:.1f}%;background:{color}"></div></div></div>')