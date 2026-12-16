"""Shared look: hero banner and feature cards. Only fixed strings are passed in as HTML."""
import streamlit as st

CSS = """<style>
.block-container{padding-top:2rem;max-width:1000px}
.hero{background:linear-gradient(135deg,#0f1b3d,#2f5bea);border-radius:18px;padding:36px 28px;color:#fff;margin-bottom:16px}
.hero h1{color:#fff;margin:0;padding:0;font-size:clamp(26px,5vw,40px)}
.hero p{margin:10px 0 0;opacity:.9;font-size:17px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(200px,1fr));gap:12px;margin-bottom:24px}
.card{border:1px solid #e4e7eb;border-radius:14px;padding:16px;background:#fff;box-shadow:0 2px 10px #0f1b3d12;color:#1f2933}
.card b{display:block;margin-bottom:4px}.card span{font-size:14px;color:#52606d}
.nav{display:flex;justify-content:space-between;flex-wrap:wrap;gap:8px;padding:6px 2px 14px;font-weight:700}
.nav span{font-weight:400;font-size:14px;opacity:.7}
.foot{margin-top:40px;padding:18px;text-align:center;border-top:1px solid #e4e7eb;font-size:13px;color:#7b8794}
.card{transition:transform .2s,box-shadow .2s}.card:hover{transform:translateY(-4px);box-shadow:0 10px 24px #0f1b3d22}
[data-testid="stMetric"]{border:1px solid #e4e7eb;border-radius:14px;padding:14px;box-shadow:0 2px 10px #0f1b3d12}
.stButton button,.stFormSubmitButton button{border-radius:999px}
</style>"""

def header(title, tagline, features):
    cards = "".join(f'<div class="card"><b>{name}</b><span>{text}</span></div>' for name, text in features)
    st.markdown(f'{CSS}<div class="nav">{title}<span>Built by Ankitkumar Oza</span></div><div class="hero"><h1>{title}</h1><p>{tagline}</p></div><div class="cards">{cards}</div>',
                unsafe_allow_html=True)

def footer(stack):
    st.markdown(f'<div class="foot">{stack}<br>Ankitkumar Oza</div>', unsafe_allow_html=True)
