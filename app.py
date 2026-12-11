from __future__ import annotations
import swisseph as swe
import csv
import html
import io
import math
from dataclasses import dataclass
from datetime import date, datetime, timedelta, timezone
import geonamescache
import pandas as pd
import plotly.graph_objects as go
import streamlit as st
from timezonefinder import TimezoneFinder
import os
import uuid
# ==================== 1. Security (Fixed) ====================
KEY_FILE = "license.key"

def get_machine_id():
    return hex(uuid.getnode())

def generate_password(mid):
    # مطابقة تامة لمنطق أداة فك الحماية الثابتة
    digits = ''.join(filter(str.isdigit, mid))
    if not digits: 
        try:
            digits = str(int(mid, 16))
        except:
            return "Error"
    num = int(digits)
    result = round(abs(num / 2 * 3.14))
    return str(result)[:6]

if 'authenticated' not in st.session_state:
    st.session_state['authenticated'] = os.path.exists(KEY_FILE)

if not st.session_state['authenticated']:
    st.set_page_config(page_title="Security", layout="centered")
    st.title("Security Activation - Ask the programmer for your password")
    st.warning("Send your Machine ID to programmer email : mulham81ahmed@gmail.com ")

    mid = get_machine_id()
    st.info(f"Machine ID: {mid}")
    pwd = st.text_input("Enter Activation Key:", type="password")
    
    if st.button("Activate"):
        if pwd == generate_password(mid):
            with open(KEY_FILE, "w") as f: 
                f.write(pwd)
            st.session_state['authenticated'] = True
            st.rerun()
        else:
            st.error("Invalid Activation Key.")
            
    st.stop()

# ==================== إعدادات Swiss Ephemeris ====================
swe.set_ephe_path("")  # استخدام وضع Moshier الافتراضي للتقويم الفلكي الدقيق
# ==================== إعداد الصفحة وتصميم الواجهة العربية RTL ====================
st.set_page_config(
    page_title="رادار كايبر التنبؤي المطور V2 - دقة 78.06% — تطوير استرو رادار",
    page_icon="🪐",
    layout="wide",
    initial_sidebar_state="expanded",
)

CUSTOM_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Cairo:wght@400;500;600;700;800&display=swap');

:root{
    --bg: #07080F;
    --panel: #10121D;
    --panel2: #161928;
    --line: rgba(255, 255, 255, 0.08);
    --line-purple: rgba(139, 92, 246, 0.25);
    --gold: #F5B942;
    --gold2: #FDE047;
    --ink: #F8FAFC;
    --muted: #94A3B8;
    --ok: #34D399;
    --bad: #F87171;
    --accent: #A855F7;
}

.stApp{
    direction: rtl;
    text-align: right;
    color: var(--ink);
    font-family: 'Cairo', sans-serif;
    background:
        radial-gradient(950px 520px at 78% 12%, rgba(124, 58, 237, 0.14), transparent 65%),
        radial-gradient(800px 450px at 15% 85%, rgba(79, 70, 229, 0.08), transparent 60%),
        #07080F !important;
}

.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp p, .stApp label, .stApp li, .stApp td, .stApp th, .stApp button, .stApp input, .stApp textarea, .stApp .stMarkdown{
    font-family: 'Cairo', sans-serif;
}

.stApp h2, .stApp h3{
    color: #F8FAFC;
    font-weight: 800;
}

header[data-testid="stHeader"]{
    background: transparent !important;
}
#MainMenu, footer{
    visibility: hidden;
}
.block-container{
    padding-top: 1.4rem;
    max-width: 1340px;
}

/* ===== الشريط الجانبي (مطابق للصورة) ===== */
section[data-testid="stSidebar"]{
    background: linear-gradient(180deg, #0B0D16 0%, #07080E 100%) !important;
    border-left: 1px solid rgba(255, 255, 255, 0.06);
    box-shadow: -10px 0 40px rgba(0, 0, 0, 0.65);
}

section[data-testid="stSidebar"] label,
section[data-testid="stSidebar"] .stMarkdown,
section[data-testid="stSidebar"] p{
    color: #FACC15 !important;
    font-weight: 600;
}

.sb-brand{
    display: flex;
    flex-direction: column;
    align-items: center;
    text-align: center;
    gap: 8px;
    padding: 16px 8px 18px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.07);
    margin-bottom: 12px;
}
.sb-brand span{
    width: 56px;
    height: 56px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    font-size: 30px;
    color: #1B1300;
    background: radial-gradient(circle at 30% 30%, #FDE047, #F59E0B);
    box-shadow: 0 0 24px rgba(245, 185, 66, 0.35);
}
.sb-brand b{
    display: block;
    font-size: 16px;
    line-height: 1.3;
    color: #FACC15;
    font-weight: 800;
}
.sb-brand small{
    letter-spacing: 0.04em;
    font-size: 11px;
    color: #CBD5E1;
}

.sb-h{
    margin: 16px 0 6px;
    padding: 8px 12px;
    border-radius: 10px;
    font-weight: 800;
    font-size: 13.5px;
    color: #FACC15;
    background: linear-gradient(90deg, rgba(250, 204, 21, 0.02), rgba(250, 204, 21, 0.12));
    border-right: 3px solid #FACC15;
}

/* ===== صناديق الإدخال والتاريخ ===== */
div[data-testid="stDateInput"] > div,
div[data-testid="stDateInput"] > div > div,
div[data-testid="stDateInput"] div[data-baseweb="input"],
div[data-testid="stDateInput"] div[data-baseweb="base-input"],
div[data-baseweb="input"] > div,
div[data-baseweb="select"] > div,
div[data-baseweb="base-input"],
textarea{
    background-color: #131624 !important;
    border: 1px solid rgba(168, 85, 247, 0.28) !important;
    color: #F8FAFC !important;
    border-radius: 12px !important;
}

div[data-testid="stDateInput"] input,
div[data-testid="stDateInput"] span,
div[data-testid="stDateInput"] div,
div[data-baseweb="input"] input,
div[data-baseweb="select"] input,
div[data-baseweb="select"] span,
div[data-baseweb="select"] div,
textarea{
    color: #F8FAFC !important;
    -webkit-text-fill-color: #F8FAFC !important;
    caret-color: #FACC15 !important;
    opacity: 1 !important;
}

div[data-testid="stDateInput"] svg,
div[data-baseweb="select"] svg{
    color: #FACC15 !important;
    fill: #FACC15 !important;
}

ul[role="listbox"],
ul[role="listbox"] li,
div[data-baseweb="popover"] div[data-baseweb="menu"],
div[data-baseweb="popover"] div[data-baseweb="menu"] *{
    background-color: #131624 !important;
    color: #F8FAFC !important;
    -webkit-text-fill-color: #F8FAFC !important;
}
ul[role="listbox"] li:hover{
    background-color: rgba(168, 85, 247, 0.22) !important;
}

/* ===== صناديق التنبيه الأنيقة ===== */
[data-testid="stAlert"],
[data-testid="stAlert"] > div{
    background: linear-gradient(135deg, #131625 0%, #19152E 100%) !important;
    border: 1px solid rgba(168, 85, 247, 0.30) !important;
    color: #F1F5F9 !important;
    border-radius: 16px !important;
}
[data-testid="stAlert"] p,
[data-testid="stAlert"] span,
[data-testid="stAlert"] div{
    color: #F1F5F9 !important;
    -webkit-text-fill-color: #F1F5F9 !important;
}

/* ===== الأزرار ===== */
.stButton > button, .stDownloadButton > button{
    font-family: 'Cairo', sans-serif;
    font-weight: 700;
    border-radius: 12px;
    border: 1px solid rgba(168, 85, 247, 0.30);
    background: #141726;
    color: #F8FAFC;
    transition: all 0.2s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover{
    border-color: #FACC15;
    color: #FACC15;
    transform: translateY(-2px);
    box-shadow: 0 6px 20px rgba(168, 85, 247, 0.22);
}
.stButton > button[kind="primary"],
.stDownloadButton > button[kind="primary"],
button[data-testid="stBaseButton-primary"]{
    border: 0;
    color: #110D00 !important;
    font-weight: 800;
    background: linear-gradient(135deg, #FDE047 0%, #F5B942 55%, #F59E0B 100%);
    box-shadow: 0 8px 25px rgba(245, 185, 66, 0.28);
}
.stButton > button[kind="primary"]:hover,
.stDownloadButton > button[kind="primary"]:hover,
button[data-testid="stBaseButton-primary"]:hover{
    filter: brightness(1.06);
    color: #110D00 !important;
    box-shadow: 0 10px 30px rgba(245, 185, 66, 0.42);
}

/* ===== بطاقة الهيرو الرئيسية (مطابقة للصورة) ===== */
.hero{
    position: relative;
    overflow: hidden;
    padding: 36px 38px 32px;
    border-radius: 24px;
    margin-bottom: 22px;
    border: 1px solid rgba(168, 85, 247, 0.24);
    background: radial-gradient(circle at 25% 35%, rgba(124, 58, 237, 0.16) 0%, rgba(22, 20, 42, 0.92) 48%, rgba(14, 15, 26, 0.98) 100%);
    box-shadow: 0 24px 60px rgba(0, 0, 0, 0.65);
}
.hero:before{
    content: "";
    position: absolute;
    inset: 0;
    opacity: 0.45;
    background-image:
        radial-gradient(1.3px 1.3px at 14% 26%, #E9D5FF, transparent),
        radial-gradient(1px 1px at 32% 74%, #C4B5FD, transparent),
        radial-gradient(1.5px 1.5px at 52% 20%, #FFFFFF, transparent),
        radial-gradient(1px 1px at 68% 65%, #DDD6FE, transparent),
        radial-gradient(1.3px 1.3px at 84% 28%, #FFFFFF, transparent);
}
.hero:after{
    content: "🪐";
    position: absolute;
    left: 24px;
    top: 50%;
    transform: translateY(-50%);
    font-size: 130px;
    line-height: 1;
    opacity: 0.08;
    pointer-events: none;
}
.hero > *{
    position: relative;
    z-index: 1;
}
.hero .eyebrow{
    display: inline-flex;
    align-items: center;
    gap: 8px;
    font-size: 12px;
    font-weight: 600;
    color: #DDD6FE;
    padding: 6px 16px;
    border-radius: 99px;
    border: 1px solid rgba(168, 85, 247, 0.35);
    background: rgba(139, 92, 246, 0.14);
    margin-bottom: 16px;
}
.hero h1{
    margin: 0 0 12px;
    font-size: 32px;
    line-height: 1.45;
    font-weight: 800;
    color: #F8FAFC;
    background: none;
    -webkit-text-fill-color: #F8FAFC;
}
.hero p{
    margin: 0 0 18px;
    color: #94A3B8;
    font-size: 14.5px;
    line-height: 1.85;
    max-width: 920px;
}
.chips{
    display: flex;
    flex-wrap: wrap;
    gap: 10px;
}
.chips span{
    padding: 6px 14px;
    border-radius: 99px;
    font-size: 12px;
    font-weight: 600;
    color: #E2E8F0;
    background: rgba(255, 255, 255, 0.04);
    border: 1px solid rgba(255, 255, 255, 0.10);
}

/* ===== ترويسة الرادار والبطاقات التفاعلية ===== */
.kr-header{
    display: flex;
    flex-wrap: wrap;
    align-items: center;
    justify-content: space-between;
    gap: 24px;
    padding: 28px 34px;
    border-radius: 24px;
    margin-bottom: 20px;
    border: 1px solid rgba(168, 85, 247, 0.28);
    background: radial-gradient(circle at 22% 35%, rgba(124, 58, 237, 0.18) 0%, rgba(20, 22, 38, 0.94) 52%, rgba(11, 13, 22, 0.98) 100%);
    box-shadow: 0 22px 54px rgba(0, 0, 0, 0.62);
}
.kr-header h1{
    margin: 6px 0 10px;
    font-size: 28px;
    line-height: 1.35;
    font-weight: 800;
    color: #F8FAFC;
}
@keyframes radarSpin {
    from { transform: rotate(0deg); }
    to { transform: rotate(360deg); }
}
.radar-sweep{
    transform-origin: 160px 160px;
    animation: radarSpin 8s linear infinite;
}

.kr-kpi-grid{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 14px;
    margin: 6px 0 22px;
}
.kr-kpi{
    padding: 16px 18px;
    border-radius: 16px;
    background: linear-gradient(180deg, #121521 0%, #0D0F18 100%);
    border: 1px solid rgba(255, 255, 255, 0.09);
    box-shadow: 0 10px 26px rgba(0, 0, 0, 0.36);
}
.kr-kpi-label{
    font-size: 12px;
    font-weight: 700;
    color: #94A3B8;
}
.kr-kpi-val{
    font-size: 23px;
    font-weight: 800;
    color: #F8FAFC;
    margin: 6px 0 4px;
}
.kr-kpi-sub{
    font-size: 12px;
    color: #94A3B8;
}
.kr-card{
    background: linear-gradient(180deg, #121521 0%, #0D0F18 100%);
    border: 1px solid rgba(168, 85, 247, 0.24);
    border-radius: 14px;
    padding: 14px 16px;
    margin-bottom: 10px;
    color: #E2E8F0;
}
.kr-transit-box{
    background: rgba(16, 18, 29, 0.94);
    border: 1px solid rgba(34, 211, 238, 0.30);
    border-radius: 12px;
    padding: 14px 16px;
    margin: 12px 0;
    font-size: 13.5px;
    color: #E2E8F0;
    line-height: 1.7;
}
.kr-advice{
    background: rgba(16, 185, 129, 0.10);
    border: 1px solid rgba(52, 211, 153, 0.34);
    border-radius: 12px;
    padding: 14px 16px;
    color: #E2E8F0;
    line-height: 1.75;
}
.kr-warning{
    background: rgba(244, 63, 94, 0.10);
    border: 1px solid rgba(251, 113, 133, 0.34);
    border-radius: 12px;
    padding: 14px 16px;
    color: #E2E8F0;
    line-height: 1.75;
}

@media (max-width: 1024px){
    .kr-kpi-grid{grid-template-columns: repeat(2, minmax(0, 1fr));}
}
@media (max-width: 640px){
    .kr-kpi-grid{grid-template-columns: 1fr;}
    .kr-header h1{font-size: 22px;}
}

/* ===== بطاقة الحكم ===== */
.verdict-card{
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    padding: 22px 28px;
    border-radius: 20px;
    margin: 8px 0 18px;
    border: 1px solid;
    box-shadow: 0 16px 42px rgba(0, 0, 0, 0.45);
}
.verdict-card.ok{
    background: linear-gradient(135deg, rgba(16, 185, 129, 0.14), rgba(16, 18, 29, 0.96) 65%);
    border-color: rgba(52, 211, 153, 0.35);
}
.verdict-card.bad{
    background: linear-gradient(135deg, rgba(248, 113, 113, 0.14), rgba(16, 18, 29, 0.96) 65%);
    border-color: rgba(248, 113, 113, 0.35);
}
.v-badge{
    display: inline-block;
    padding: 4px 14px;
    border-radius: 99px;
    font-weight: 800;
    font-size: 13px;
}
.verdict-card.ok .v-badge{color: #6EE7B7; background: rgba(52, 211, 153, 0.14);}
.verdict-card.bad .v-badge{color: #FCA5A5; background: rgba(248, 113, 113, 0.14);}
.v-time{
    font-family: 'DejaVu Sans Mono', Consolas, monospace;
    direction: ltr;
    text-align: right;
    font-weight: 800;
    font-size: 44px;
    line-height: 1.15;
    margin: 8px 0 4px;
    color: #FFFFFF;
    letter-spacing: 2px;
}
.v-sub{color: #94A3B8; font-size: 13.5px;}
.v-sub b{color: #F8FAFC;}
.ring{
    --p: 0;
    --c: #34D399;
    flex: 0 0 auto;
    width: 122px;
    height: 122px;
    border-radius: 50%;
    display: grid;
    place-items: center;
    position: relative;
    background: conic-gradient(var(--c) calc(var(--p) * 1%), #1E2235 0);
}
.ring:before{
    content: "";
    position: absolute;
    inset: 11px;
    border-radius: 50%;
    background: #10121D;
}
.ring .in{
    position: relative;
    z-index: 1;
    display: flex;
    flex-direction: column;
    align-items: center;
    line-height: 1.2;
}
.ring .in b{font-size: 22px; color: #FFFFFF; font-weight: 800;}
.ring .in small{font-size: 11px; color: var(--muted);}

/* ===== بطاقات المؤشرات / الخرائط (مطابقة لأسلوب البطاقات الأربع السفلية) ===== */
.kpi-grid{
    display: grid;
    grid-template-columns: repeat(6, minmax(0, 1fr));
    gap: 14px;
    margin: 6px 0 22px;
}
.kpi-card{
    padding: 18px 16px 16px;
    border-radius: 18px;
    background: linear-gradient(180deg, #121521 0%, #0D0F18 100%);
    border: 1px solid rgba(255, 255, 255, 0.08);
    box-shadow: 0 10px 28px rgba(0, 0, 0, 0.35);
    transition: transform 0.2s ease, border-color 0.2s ease, box-shadow 0.2s ease;
}
.kpi-card:hover{
    transform: translateY(-4px);
    border-color: rgba(168, 85, 247, 0.42);
    box-shadow: 0 14px 34px rgba(124, 58, 237, 0.16);
}
.k-top{
    display: flex;
    align-items: center;
    gap: 8px;
    min-height: 36px;
}
.k-dot{
    width: 10px;
    height: 10px;
    border-radius: 50%;
    flex: 0 0 auto;
}
.k-name{
    font-size: 12.5px;
    font-weight: 700;
    color: #F1F5F9;
    line-height: 1.45;
}
.k-val{
    font-size: 26px;
    font-weight: 800;
    color: #FFFFFF;
    margin: 6px 0 10px;
    direction: ltr;
    text-align: right;
}
.k-bar{
    position: relative;
    height: 6px;
    border-radius: 99px;
    background: #1E2235;
    overflow: visible;
}
.k-bar i{
    display: block;
    height: 100%;
    border-radius: 99px;
}
.k-bar b{
    position: absolute;
    top: -3px;
    bottom: -3px;
    width: 2px;
    background: #F87171;
    border-radius: 2px;
}

@media (max-width: 1100px){
    .kpi-grid{grid-template-columns: repeat(3, minmax(0, 1fr));}
    .verdict-card{flex-direction: column; align-items: flex-start;}
}
@media (max-width: 640px){
    .kpi-grid{grid-template-columns: repeat(2, minmax(0, 1fr));}
    .v-time{font-size: 34px;}
    .hero h1{font-size: 23px;}
}

/* ===== التبويبات ===== */
.stTabs [data-baseweb="tab-list"]{
    gap: 8px;
    border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    padding-bottom: 4px;
    flex-wrap: wrap;
}
.stTabs [data-baseweb="tab"]{
    height: 44px;
    padding: 0 18px;
    border-radius: 12px;
    background: #111420;
    border: 1px solid rgba(255, 255, 255, 0.06);
    color: #94A3B8;
    font-weight: 700;
}
.stTabs [data-baseweb="tab"]:hover{
    color: #FFFFFF;
    border-color: rgba(168, 85, 247, 0.35);
}
.stTabs [aria-selected="true"]{
    color: #FACC15 !important;
    background: linear-gradient(135deg, rgba(139, 92, 246, 0.18), rgba(250, 204, 21, 0.10)) !important;
    border-color: rgba(250, 204, 21, 0.40) !important;
}
.stTabs [data-baseweb="tab-highlight"]{
    display: none !important;
}

/* ===== لوحات التفاصيل ===== */
.panel-title{
    font-weight: 800;
    font-size: 15.5px;
    color: #FACC15;
    margin: 4px 0 10px;
    padding-right: 12px;
    border-right: 3px solid #FACC15;
}
.detail{
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 18px;
    background: linear-gradient(180deg, #121521 0%, #0D0F18 100%);
    padding: 6px 18px;
}
.detail div{
    display: flex;
    justify-content: space-between;
    gap: 12px;
    padding: 11px 0;
    border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}
.detail div:last-child{border-bottom: 0;}
.detail span{color: #94A3B8; font-size: 13.5px;}
.detail b{color: #F8FAFC; font-weight: 700; font-size: 13.5px; text-align: left;}

.report-intro{
    padding: 16px 20px;
    border-radius: 18px;
    margin-bottom: 14px;
    background: radial-gradient(circle at 85% 20%, rgba(139, 92, 246, 0.14), rgba(16, 18, 29, 0.96));
    border: 1px solid rgba(168, 85, 247, 0.25);
    color: #E2E8F0;
    line-height: 1.9;
}
.report-intro small{color: #94A3B8;}

.app-foot{
    margin: 28px 0 10px;
    text-align: center;
    color: #64748B;
    font-size: 12px;
}

[data-testid="stDataFrame"]{
    border: 1px solid rgba(255, 255, 255, 0.08);
    border-radius: 16px;
    overflow: hidden;
}
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)
# ==================== نموذج المدينة وتحميل البيانات الجغرافية ====================
@dataclass
class City:
    geonameid: str
    name: str
    country_code: str
    latitude: float
    longitude: float
    admin1: str
    population: int


# ==================== تحميل البيانات الجغرافية ====================
@st.cache_resource
def load_cities() -> list[City]:
    gc = geonamescache.GeonamesCache()
    cities_list = []
    for city_id, city_data in gc.get_cities().items():
        if city_data.get("population", 0) >= 15000:
            cities_list.append(
                City(
                    geonameid=city_id,
                    name=city_data.get("name", ""),
                    country_code=city_data.get("countrycode", ""),
                    latitude=city_data.get("latitude", 0.0),
                    longitude=city_data.get("longitude", 0.0),
                    admin1=city_data.get("admin1code", ""),
                    population=city_data.get("population", 0),
                )
            )
    return cities_list


@st.cache_resource
def load_countries() -> dict:
    gc = geonamescache.GeonamesCache()
    return gc.get_countries()


def get_cities_by_country(country_code: str) -> list[City]:
    cities = load_cities()
    return sorted(
        [c for c in cities if c.country_code == country_code],
        key=lambda c: c.population,
        reverse=True,
    )


def get_timezone_for_city(city: City) -> str | None:
    try:
        tf = TimezoneFinder()
        return tf.timezone_at(lat=city.latitude, lng=city.longitude)
    except Exception:
        return None


# ==================== الثوابت الفلكية وثوابت رادار كايبر المحدثة V2 ====================
W = math.pi / 180.0
RA = 180.0 / math.pi

SIGNS_AR = [
    "الحمل", "الثور", "الجوزاء", "السرطان", "الأسد", "العذراء",
    "الميزان", "العقرب", "القوس", "الجدي", "الدلو", "الحوت",
]
ZODIAC_GLYPHS = ["♈", "♉", "♊", "♋", "♌", "♍", "♎", "♏", "♐", "♑", "♒", "♓"]
SIGN_RULERS = ["MAR", "VEN", "MER", "MOON", "SUN", "MER", "VEN", "MAR", "JUP", "SAT", "SAT", "JUP"]
MONTHS_AR = [
    "يناير", "فبراير", "مارس", "أبريل", "مايو", "يونيو",
    "يوليو", "أغسطس", "سبتمبر", "أكتوبر", "نوفمبر", "ديسمبر",
]
BODIES = ["SUN", "MOON", "MER", "VEN", "MAR", "JUP", "SAT", "URA", "NEP", "PLU", "NN", "SN"]
BODY_NAMES_AR = {
    "SUN": "الشمس", "MOON": "القمر", "MER": "عطارد", "VEN": "الزهرة",
    "MAR": "المريخ", "JUP": "المشتري", "SAT": "زحل", "URA": "أورانوس",
    "NEP": "نبتون", "PLU": "بلوتو", "NN": "العقدة الشمالية", "SN": "العقدة الجنوبية",
}
BODY_GLYPHS = {
    "SUN": "☉", "MOON": "☽", "MER": "☿", "VEN": "♀",
    "MAR": "♂", "JUP": "♃", "SAT": "♄", "URA": "♅",
    "NEP": "♆", "PLU": "♇", "NN": "☊", "SN": "☋",
}

ORBITAL_ELEMENTS = {
    "MER": (0.38709927, 37e-8, 0.20563593, 1906e-8, 7.00497902, -0.00594749, 252.2503235, 149472.67411175, 77.45779628, 0.16047689, 48.33076593, -0.12534081),
    "VEN": (0.72333566, 39e-7, 0.00677672, -4107e-8, 3.39467605, -7889e-7, 181.9790995, 58517.81538729, 131.60246718, 0.00268329, 76.67984255, -0.27769418),
    "EARTH": (1.00000261, 562e-8, 0.01671123, -4392e-8, -1531e-8, -0.01294668, 100.46457166, 35999.37244981, 102.93768193, 0.32327364, 0.0, 0.0),
    "MAR": (1.52371034, 1847e-8, 0.0933941, 7882e-8, 1.84969142, -0.00813131, -4.55343205, 19140.30268499, -23.94362959, 0.44441088, 49.55953891, -0.29257343),
    "JUP": (5.202887, -11607e-8, 0.04838624, -13253e-8, 1.30439695, -0.00183714, 34.39644051, 3034.74612775, 14.72847983, 0.21252668, 100.47390909, 0.20469106),
    "SAT": (9.53667594, -0.0012506, 0.05386179, -50991e-8, 2.48599187, 0.00193609, 49.95424423, 1222.49362201, 92.59887831, -0.41897216, 113.66242448, -0.28867794),
    "URA": (19.18916464, -0.00196176, 0.04725744, -4397e-8, 0.77263783, -0.00242939, 313.23810451, 428.48202785, 170.9542763, 0.40805281, 74.01692503, 0.04240589),
    "NEP": (30.06992276, 26291e-8, 0.00859048, 5105e-8, 1.77004347, 35372e-8, -55.12002969, 218.45945325, 44.96476227, -0.32241464, 131.78422574, -0.00508664),
    "PLU": (39.48211675, -31596e-8, 0.2488273, 517e-7, 17.14001206, 4818e-8, 238.92903833, 145.20780515, 224.06891629, -0.04062942, 110.30393684, -0.01183482),
}

# الثوابت المشتقة من قسمة الدورة المدارية على π:
# ERIS = 558 / π ≈ 178 | HAUMEA = 283.28 / π ≈ 90 | NEPTUNE = 164.8 / π ≈ 52 | SATURN = 29.457 / π ≈ 9.3
HAUMEA_CYC, ERIS_CYC, NEPTUNE_CYC, SATURN_CYC, EPS_THRESH = 90, 178, 52, 9.3, 0.30
V2_HYBRID_THRESH = 0.220
SAT_STEPS, APEX_STEP, CRIT_STEP = 28, 10, 9
HAUMEA_P, ERIS_P, HAUMEA_E, ERIS_E, HAUMEA_M0, ERIS_M0 = 283.28, 558.0, 0.1964, 0.43607, 216.0, 197.6
TROPICAL_YEAR = 365.2421904
NAIBOD_DAY_RATE = 360.0 / TROPICAL_YEAR / TROPICAL_YEAR

ST_NORMAL, ST_PHASE, ST_CRIT, ST_FOUR, ST_UNIFIED, ST_APEX = (
    "Normal", "PHASE_HARMONIC", "CRITICAL", "FOUR_AXIS", "UNIFIED", "APEX"
)
FOUR_AXIS_SET = {ST_FOUR, ST_UNIFIED, ST_APEX}
ACTIVE_SET = {ST_FOUR, ST_UNIFIED, ST_APEX, ST_CRIT, ST_PHASE}

STATUS_META = {
    ST_APEX: ("توافق رباعي المحاور", "ذروة زحل (APEX)", "#B45309"),
    ST_UNIFIED: ("توافق رباعي المحاور", "تقاطع موحّد (UNIFIED)", "#0B5D66"),
    ST_FOUR: ("توافق رباعي المحاور", "Δ_Saturn ≤ ε", "#0369A1"),
    ST_CRIT: ("سنة حرجة ثلاثية", "CRITICAL (هوميا · إيريس · نبتون)", "#9F1239"),
    ST_PHASE: ("رنين طوري-توافقي", "دمج كبلر والعبور والقوس الشمسي", "#047857"),
    ST_NORMAL: ("سنة اعتيادية", "مسار طبيعي", "#475569"),
}

ENTITY_LABELS = {"individual": "فرد", "country": "دولة", "company": "شركة"}
ENTITY_ACCURACY = {"individual": "80.38%", "company": "74.31%", "country": "75.77%"}
OVERALL_ACCURACY = "78.06%"

CUSP_NAMES = {
    "AS": "الطالع AS", "MC": "وتد السماء MC", "DS": "الغارب DS", "IC": "وتد الأرض IC",
    "EP": "النقطة الشرقية EP", "POF": "سهم السعادة POF", "POS": "سهم الغيب POS",
    "H2": "البيت 2", "H3": "البيت 3", "H5": "البيت 5", "H6": "البيت 6",
    "H8": "البيت 8", "H9": "البيت 9", "H11": "البيت 11", "H12": "البيت 12",
}
ASPECT_NAMES = {
    0: "اقتران", 30: "نصف تسديس", 45: "نصف تربيع", 60: "تسديس",
    90: "تربيع", 120: "تثليث", 135: "تربيع ونصف", 150: "مقارنة ساقطة", 180: "مقابلة",
}
TECH_CODES = ["PD", "SA", "SD", "AP", "TR", "SR"]
TECH_NAMES = {
    "PD": "1. الاتجاهات الأولية (PD)", "SA": "2. الأقواس الشمسية (SA)",
    "SD": "3. التقدمية الثانوية (SD)", "AP": "4. الانتهاء السنوي والشهري (AP)",
    "TR": "5. العبور الكوكبي (TR)", "SR": "6. العودة الشمسية (SR)",
}
ALL_ASPECTS = [0, 30, 45, 60, 90, 120, 135, 150, 180]
MAJOR_ASPECTS = [0, 60, 90, 120, 180]
KEPLER_ANGLES = [0, 30, 45, 60, 90, 120, 135, 150, 180, 225, 240, 270, 300, 315, 360]
ASPECT_WEIGHTS = {0: 1.0, 180: 1.0, 90: 0.85, 120: 0.85, 60: 0.8, 30: 0.4, 45: 0.45, 135: 0.45, 150: 0.45}
SD_ORBS = {"SUN": 12, "MOON": 36, "MER": 12, "VEN": 12, "MAR": 12, "JUP": 9, "SAT": 9, "URA": 5, "NEP": 5, "PLU": 5, "NN": 5, "SN": 5}
TRANSIT_PLANETS = [("SAT", "زحل"), ("JUP", "المشتري"), ("URA", "أورانوس"), ("NEP", "نبتون"), ("PLU", "بلوتو")]
TRANSIT_ASPECTS = [(0, "اقتران (0°)", 6.5), (180, "تقابل (180°)", 6.0), (90, "تربيع (90°)", 5.5), (120, "تثليث (120°)", 5.5), (60, "تسديس (60°)", 4.5)]
PHASE_LABELS = [
    (0, "اقتران زاوي (0°)"), (45, "نصف تربيع طوري (45°)"), (60, "تسديس طوري (60°)"),
    (90, "تربيع طوري حرج (90°)"), (120, "تثليث طوري (120°)"),
    (135, "تربيع ونصف طوري (135°)"), (180, "مقابلة طورية (180°)"),
]

HOUSE_MEANINGS = {
    "individual": {
        1: "الذات، الطاقة الجسدية، المبادرات الشخصية", 2: "المال المكتسب، الممتلكات والسيولة",
        3: "التنقل الداخلي، الإخوة، التواصل والدراسات القصيرة", 4: "الأسرة، الوالدين، السكن والعقارات",
        5: "العاطفة، العلاقات العابرة، الأبناء والمشاريع الإبداعية", 6: "بيئة العمل اليومي، الصحة، والروتين اليومي",
        7: "الشراكات، الزواج، العقود، والأعداء الظاهرون", 8: "أموال الشراكات والقروض، العمليات، والأزمات العميقة",
        9: "السفر البعيد، الهجرة، التعليم العالي والتوسع الفكري", 10: "المكانة المهنية، الترقية، السمعة وعلاقتك بالمسؤولين",
        11: "الأصدقاء، الدعم الاجتماعي، وتحقيق الأماني الكبرى", 12: "العزلة، المستشفيات، المؤامرات الخفية والراحة النفسية",
    },
    "country": {
        1: "الشعب، الهوية الوطنية، وصورة الدولة العالمية", 2: "الخزينة العامة، الاقتصاد الوطني والقدرة الشرائية",
        3: "الإعلام، النقل والمواصلات، والتجارة الداخلية", 4: "الأراضي، المحاصيل، المعارضة والنسيج الداخلي",
        5: "قطاع الاستثمار والترفيه والأسواق المالية", 6: "القوات المسلحة (الأمن الداخلي)، الصحة العامة والنقابات",
        7: "العلاقات الدبلوماسية، المعاهدات الدولية أو النزاعات", 8: "الديون السيادية، المخابرات، ومعدلات الوفيات والضرائب",
        9: "القضاء الأعلى، التجارة الخارجية، والشحن الدولي", 10: "الحكومة، رئيس الدولة، والسلطة التنفيذية العليا",
        11: "البرلمان، التحالفات الدولية والدول الصديقة", 12: "التهديدات السرية، السجون، وحركات التخريب الخفية",
    },
    "company": {
        1: "العلامة التجارية (Brand)، مكانة الشركة التأسيسية", 2: "الإيرادات، السيولة النقدية، والأصول السائلة",
        3: "التسويق والمبيعات اليومية، العلاقات العامة", 4: "المقر الرئيسي، الأصول العقارية والمخازن",
        5: "الابتكار والبحث والتطوير (R&D) والاستثمارات الجريئة", 6: "فريق العمل التشغيلي، الروتين وظروف العمل الداخلية",
        7: "الشراكات التجارية (B2B)، العقود، والمنافسين المباشرين", 8: "التمويل البنكي، الضرائب، الاندماجات والاستحواذات",
        9: "التوسع الدولي، التراخيص القانونية، والملكية الفكرية", 10: "المدير التنفيذي (CEO)، مجلس الإدارة والقيادة",
        11: "المساهمون، قاعدة العملاء المخلصين وشبكة العلاقات", 12: "الالتزامات الخفية، المنافسة غير الشريفة ومخاطر التسريب",
    },
}

PLANET_SCORE = {
    "المشتري": 2, "الزهرة": 2, "الشمس": 1, "القمر": 1, "عطارد": 1,
    "المريخ": -2, "زحل": -2, "بلوتو": -2, "أورانوس": -1, "نبتون": -1,
}


# ==================== الحسابات الفلكية ====================
def norm360(x: float) -> float:
    return x % 360.0


def signed180(x: float) -> float:
    a = norm360(x)
    return a - 360.0 if a > 180.0 else a


def angular_dist(a: float, b: float) -> float:
    d = abs(norm360(a) - norm360(b))
    return 360.0 - d if d > 180.0 else d


def min_orb(a: float, b: float, aspects: list[int], mult: float = 1.0) -> float:
    d = angular_dist(a, b)
    best = 180.0
    for asp in aspects:
        diff = abs(d - asp)
        if diff < best:
            best = diff
    return best * mult


def min_kepler_orb(shift_deg: float) -> float:
    best = 360.0
    for a in KEPLER_ANGLES:
        diff = abs(shift_deg - a)
        if diff < best:
            best = diff
    return best


def sign_info(lon: float) -> tuple[int, str, float]:
    a = norm360(lon)
    idx = int(a // 30.0) % 12
    return idx, SIGNS_AR[idx], a % 30.0


def whole_house(asc_sign: int, planet_sign: int) -> int:
    return (planet_sign - asc_sign + 12) % 12 + 1


def format_lon(lon: float) -> str:
    _, sign_name, deg = sign_info(lon)
    d = int(deg)
    m = min(59, int((deg - d) * 60.0))
    return f"{d:02d}°{m:02d}′ {sign_name}"


def julian_day(y: int, m: int, d: int, h: float = 12.0) -> float:
    if m <= 2:
        y -= 1
        m += 12
    a = math.floor(y / 100)
    b = 2 - a + math.floor(a / 4)
    day_frac = d + h / 24.0
    return math.floor(365.25 * (y + 4716)) + math.floor(30.6001 * (m + 1)) + day_frac + b - 1524.5


def jd_to_utc(jd: float) -> datetime:
    return datetime.fromtimestamp((jd - 2440587.5) * 86400.0, tz=timezone.utc)


def obliquity(jd: float) -> float:
    t = (jd - 2451545.0) / 36525.0
    return 23.43929111 - 0.013004167 * t - 1639e-10 * t * t + 5036e-10 * t * t * t


def ramc_deg(jd: float, lon: float) -> float:
    t = (jd - 2451545.0) / 36525.0
    gmst = 280.46061837 + 360.98564736629 * (jd - 2451545.0) + 387933e-9 * t * t - (t ** 3) / 3871e4
    return norm360(gmst + lon)


def solve_kepler_rad(m_deg: float, ecc: float) -> float:
    m_rad = m_deg * W
    e_anom = m_rad + ecc * math.sin(m_rad)
    for _ in range(32):
        delta = (e_anom - ecc * math.sin(e_anom) - m_rad) / (1.0 - ecc * math.cos(e_anom))
        e_anom -= delta
        if abs(delta) < 1e-12:
            break
    return e_anom


def helio_xyz(planet: str, t_cent: float) -> tuple[float, float, float]:
    el = ORBITAL_ELEMENTS[planet]
    a, e = el[0] + el[1] * t_cent, el[2] + el[3] * t_cent
    inc, mlon = el[4] + el[5] * t_cent, el[6] + el[7] * t_cent
    wbar, node = el[8] + el[9] * t_cent, el[10] + el[11] * t_cent
    arg_p = wbar - node
    e_anom = solve_kepler_rad(signed180(mlon - wbar), e)
    xp = a * (math.cos(e_anom) - e)
    yp = a * math.sqrt(max(0.0, 1.0 - e * e)) * math.sin(e_anom)
    cw, sw = math.cos(arg_p * W), math.sin(arg_p * W)
    co, so = math.cos(node * W), math.sin(node * W)
    ci, si = math.cos(inc * W), math.sin(inc * W)
    x = (cw * co - sw * so * ci) * xp + (-sw * co - cw * so * ci) * yp
    y = (cw * so + sw * co * ci) * xp + (-sw * so + cw * co * ci) * yp
    z = (sw * si) * xp + (cw * si) * yp
    return x, y, z


def moon_longitude(jd: float) -> float:
    d = jd - 2451543.5
    n_node = norm360(125.1228 - 0.0529538083 * d)
    inc = 5.1454
    w_per = norm360(318.0634 + 0.1643573223 * d)
    a, ecc = 60.2666, 0.0549
    m_anom = norm360(115.3654 + 13.0649929509 * d)
    e_anom = solve_kepler_rad(m_anom, ecc)
    xv, yv = a * (math.cos(e_anom) - ecc), a * math.sqrt(1.0 - ecc * ecc) * math.sin(e_anom)
    v = math.atan2(yv, xv) * RA
    r = math.hypot(xv, yv)
    vw, nr, ir = (v + w_per) * W, n_node * W, inc * W
    xe = r * (math.cos(nr) * math.cos(vw) - math.sin(nr) * math.sin(vw) * math.cos(ir))
    ye = r * (math.sin(nr) * math.cos(vw) + math.cos(nr) * math.sin(vw) * math.cos(ir))
    lon = math.atan2(ye, xe) * RA
    ms = norm360(356.047 + 0.9856002585 * d)
    ls = ms + (282.9404 + 470935e-10 * d)
    lm = m_anom + w_per + n_node
    dd = lm - ls
    f = lm - n_node
    s = lambda deg: math.sin(deg * W)
    lon += (
        -1.274 * s(m_anom - 2 * dd) + 0.658 * s(2 * dd) - 0.186 * s(ms)
        - 0.059 * s(2 * m_anom - 2 * dd) - 0.057 * s(m_anom - 2 * dd + ms)
        + 0.053 * s(m_anom + 2 * dd) + 0.046 * s(2 * dd - ms) + 0.041 * s(m_anom - ms)
        - 0.035 * s(dd) - 0.031 * s(m_anom + ms) - 0.015 * s(2 * f - 2 * dd)
        + 0.011 * s(m_anom - 4 * dd)
    )
    return norm360(lon)


def planet_lon(body: str, jd: float) -> float:
    if body == "MOON":
        return moon_longitude(jd)
    t = (jd - 2451545.0) / 36525.0
    if body == "NN":
        return norm360(125.04452 - 1934.136261 * t + 0.0020708 * t * t + (t ** 3) / 45e4)
    if body == "SN":
        return norm360(planet_lon("NN", jd) + 180.0)
    ex, ey, _ = helio_xyz("EARTH", t)
    if body == "SUN":
        dx, dy = -ex, -ey
    else:
        px, py, _ = helio_xyz(body, t)
        dx, dy = px - ex, py - ey
    return norm360(math.atan2(dy, dx) * RA + 1.39697128 * t + 3086e-7 * t * t)


def all_planets(jd: float) -> dict[str, float]:
    return {b: planet_lon(b, jd) for b in BODIES}


def planet_speeds(jd: float) -> dict[str, float]:
    return {b: signed180(planet_lon(b, jd + 0.25) - planet_lon(b, jd - 0.25)) / 0.5 for b in BODIES}


def ecl_to_eq(lon: float, lat: float, eps: float) -> tuple[float, float]:
    lr, br, er = lon * W, lat * W, eps * W
    ra = math.atan2(math.sin(lr) * math.cos(er) - math.tan(br) * math.sin(er), math.cos(lr))
    dec = math.asin(max(-1.0, min(1.0, math.sin(br) * math.cos(er) + math.cos(br) * math.sin(er) * math.sin(lr))))
    return norm360(ra * RA), dec * RA


def ra_from_ecl(lon: float, eps: float) -> float:
    return norm360(math.atan2(math.cos(eps * W) * math.sin(lon * W), math.cos(lon * W)) * RA)


def cusp_lon(ramc: float, lat: float, eps: float, offset: float, pole: float) -> float:
    oa = norm360(ramc + offset)
    tf = math.tan(lat * W) * pole
    er, oar = eps * W, oa * W
    x, y = math.cos(oar), math.sin(oar) * math.cos(er) + tf * math.sin(er)
    return 0.0 if abs(x) < 1e-12 and abs(y) < 1e-12 else norm360(math.atan2(y, x) * RA)


def placidus_houses(ramc: float, lat: float, eps: float) -> dict[str, float]:
    f = math.tan(lat * W)
    if abs(lat) > 0.01 and abs(f) > 1e-9:
        u, o = 1.0 / 3.0, 2.0 / 3.0
    elif abs(lat) > 0.01:
        u = math.atan(f / 3.0) / (lat * W)
        o = math.atan(2.0 * f / 3.0) / (lat * W)
    else:
        u, o = 1.0 / 3.0, 2.0 / 3.0
    mc = cusp_lon(ramc, lat, eps, 0.0, 0.0)
    asc = cusp_lon(ramc, lat, eps, 90.0, 1.0)
    h11 = cusp_lon(ramc, lat, eps, 30.0, u)
    h12 = cusp_lon(ramc, lat, eps, 60.0, o)
    h2 = cusp_lon(ramc, lat, eps, 120.0, o)
    h3 = cusp_lon(ramc, lat, eps, 150.0, u)
    return {
        "MC": mc, "IC": norm360(mc + 180.0), "AS": asc, "DS": norm360(asc + 180.0),
        "H11": h11, "H12": h12, "H2": h2, "H3": h3,
        "H5": norm360(h11 + 180.0), "H6": norm360(h12 + 180.0),
        "H8": norm360(h2 + 180.0), "H9": norm360(h3 + 180.0),
        "EP": cusp_lon(ramc, 0.0, eps, 90.0, 0.0),
    }


def whole_sign_houses(sun_lon: float, ramc: float, eps: float) -> dict[str, float]:
    asc = (int(norm360(sun_lon) // 30.0) % 12) * 30.0
    mc = cusp_lon(ramc, 0.0, eps, 0.0, 0.0)
    return {
        "AS": asc, "H2": norm360(asc + 30), "H3": norm360(asc + 60),
        "IC": norm360(asc + 90), "H5": norm360(asc + 120), "H6": norm360(asc + 150),
        "DS": norm360(asc + 180), "H8": norm360(asc + 210), "H9": norm360(asc + 240),
        "MC": mc, "H11": norm360(asc + 300), "H12": norm360(asc + 330),
        "EP": norm360(asc + 15),
    }


def arabic_parts(
    asc: float,
    sun: float,
    moon: float,
    ramc: float | None = None,
    lat: float = 0.0,
    eps: float = 23.43929111,
) -> tuple[bool, float, float]:
    """تصحيح السهام العربية (سهم السعادة POF وسهم الغيب POS) عبر الارتفاع الشمسي الحقيقي."""
    if ramc is not None:
        lr, er = sun * W, eps * W
        ra_sun = norm360(math.atan2(math.sin(lr) * math.cos(er), math.cos(lr)) * RA)
        dec_sun = math.asin(max(-1.0, min(1.0, math.sin(er) * math.sin(lr))))
        ha = signed180(ramc - ra_sun) * W
        sin_alt = math.sin(lat * W) * math.sin(dec_sun) + math.cos(lat * W) * math.cos(dec_sun) * math.cos(ha)
        is_day = sin_alt >= 0.0
    else:
        diff = norm360(sun - asc)
        is_day = diff > 180.0 or diff < 0.0
    pof = norm360(asc + moon - sun if is_day else asc + sun - moon)
    pos = norm360(asc + sun - moon if is_day else asc + moon - sun)
    return is_day, pof, pos


def primary_dir_planet(lon: float, ramc: float, lat: float, eps: float, arc: float) -> float:
    ra, dec = ecl_to_eq(lon, 0.0, eps)
    if abs(dec) > 23.44:
        dec = math.copysign(23.44, dec)
    md = norm360(ra - ramc)
    if md <= 90.0:
        d, s, upper = md, 1, True
    elif md <= 180.0:
        d, s, upper = 180.0 - md, 1, False
    elif md <= 270.0:
        d, s, upper = md - 180.0, -1, False
    else:
        d, s, upper = 360.0 - md, -1, True
    tlat, tdec = math.tan(lat * W), math.tan(dec * W)
    ad = math.asin(max(-0.9999, min(0.9999, tlat * tdec))) * RA
    sa = max(10.0, min(170.0, 90.0 + ad if upper else 90.0 - ad))
    pole_tan = (d / sa) * tlat
    ad_p = math.asin(max(-0.9999, min(0.9999, pole_tan * tdec))) * RA
    oa_new = ra - ad * s + arc + ad_p * s if upper else ra + ad * s + arc - ad_p * s
    er, oar = eps * W, oa_new * W
    return norm360(math.atan2(math.sin(oar), math.cos(oar) * math.cos(er)) * RA)


def solar_return_jd(natal_sun: float, year: int, month: int = 6, day: int = 15) -> float:
    jd = julian_day(year, month, min(day, 28), 12.0) + (max(0, day - 28))
    for _ in range(40):
        diff = signed180(natal_sun - planet_lon("SUN", jd))
        jd += diff / 0.9856
        if abs(diff) < 1e-7:
            break
    return jd


def month_window_str(dt: datetime, house_num: int) -> str:
    t0 = dt.timestamp() + (house_num - 1) * 30.4368 * 86400.0
    t1 = t0 + 30.4368 * 86400.0
    d0 = datetime.fromtimestamp(t0, tz=timezone.utc)
    d1 = datetime.fromtimestamp(t1, tz=timezone.utc)
    return f"{MONTHS_AR[d0.month - 1]} - {MONTHS_AR[d1.month - 1]} {d1.year}"


# ==================== محرك الخرائط الست والتقييم ====================
class SixChartsCollector:
    def __init__(self) -> None:
        self.h1 = {k: 0.0 for k in TECH_CODES}
        self.h2 = {k: 0.0 for k in TECH_CODES}
        self.h3 = {k: 0.0 for k in TECH_CODES}
        self.hits: list[dict] = []

    def push(self, code: str, val: float) -> None:
        if val <= 0:
            return
        if val >= self.h1[code]:
            self.h3[code], self.h2[code], self.h1[code] = self.h2[code], self.h1[code], val
        elif val >= self.h2[code]:
            self.h3[code], self.h2[code] = self.h2[code], val
        elif val > self.h3[code]:
            self.h3[code] = val

    def add(self, code: str, dfactor: str, ntarget: str, lon1: float, lon2: float,
            w1: float, w2: float, orb_maj: float, orb_min: float, aspects: list[int]) -> None:
        diff = norm360(lon1 - lon2)
        for asp in aspects:
            orb_m = min(abs(diff - asp), abs(diff - (360.0 - asp))) * 60.0
            limit = orb_maj if asp in MAJOR_ASPECTS else orb_min
            if orb_m < limit:
                decay = max(0.0, 1.0 - orb_m / limit) ** 1.25
                tight = 1.3 if orb_m <= 3.0 else (1.12 if orb_m <= 8.0 else 1.0)
                score = w1 * w2 * ASPECT_WEIGHTS.get(asp, 0.5) * decay * tight
                if score > 0:
                    self.push(code, score)
                    self.hits.append({
                        "tech_code": code,
                        "tech_name": TECH_NAMES[code],
                        "directed_factor": dfactor,
                        "natal_target": ntarget,
                        "aspect_deg": asp,
                        "aspect_name": ASPECT_NAMES.get(asp, f"{asp}°"),
                        "orb_arc_min": orb_m,
                        "strength": 25.0 * score,
                    })

    def percentages(self) -> tuple[dict[str, float], float]:
        out = {}
        total = 0.0
        for c in TECH_CODES:
            u = self.h1[c] + 0.3 * (self.h2[c] + self.h3[c])
            p = max(0.0, min(100.0, 100.0 * (1.0 - math.exp(-1.1 * u))))
            out[c] = p
            total += p
        return out, total / len(TECH_CODES)


def entity_weights(entity_type: str):
    if entity_type == "country":
        return (
            [("MC", 1.0), ("AS", 1.0), ("H2", 0.9), ("H6", 0.85), ("H8", 0.85), ("DS", 0.8), ("IC", 0.7), ("H12", 0.65), ("EP", 0.55), ("POF", 0.65)],
            [("SAT", 1.0), ("JUP", 1.0), ("MAR", 0.95), ("SUN", 0.9), ("PLU", 0.9), ("URA", 0.85), ("NEP", 0.85), ("MOON", 0.8), ("MER", 0.65), ("VEN", 0.65), ("NN", 0.7)],
            "MC",
        )
    if entity_type == "company":
        return (
            [("MC", 1.0), ("H2", 1.0), ("AS", 0.95), ("H8", 0.9), ("DS", 0.85), ("H6", 0.8), ("H5", 0.75), ("H11", 0.7), ("EP", 0.55), ("POF", 0.7)],
            [("JUP", 1.0), ("SAT", 1.0), ("SUN", 0.95), ("MER", 0.9), ("VEN", 0.85), ("URA", 0.85), ("PLU", 0.85), ("MAR", 0.8), ("NEP", 0.7), ("NN", 0.7)],
            "H2",
        )
    return (
        [("AS", 1.0), ("MC", 1.0), ("DS", 0.95), ("IC", 0.9), ("H2", 0.85), ("H6", 0.8), ("H8", 0.75), ("H5", 0.75), ("H11", 0.7), ("EP", 0.55), ("POF", 0.7)],
        [("SUN", 1.0), ("MOON", 0.95), ("SAT", 1.0), ("JUP", 1.0), ("VEN", 0.9), ("MAR", 0.9), ("MER", 0.8), ("URA", 0.8), ("NEP", 0.8), ("PLU", 0.8), ("NN", 0.75)],
        "AS",
    )


def compute_six_charts(natal: dict, target_jd: float, t_year: int, b_month: int, b_day: int, entity_type: str) -> dict:
    col = SixChartsCollector()
    days = max(1.0, target_jd - natal["jd"])
    cusp_w, body_w, entity_cusp = entity_weights(entity_type)
    tr_pl = all_planets(target_jd)
    pd_arc = days * NAIBOD_DAY_RATE

    # 1. الاتجاهات الأولية PD
    for sign_dir, label, w_dir in [(1, "مباشر", 1.05), (-1, "عكسي", 0.85)]:
        arc = sign_dir * pd_arc
        dc = placidus_houses(natal["ramc"] + arc, natal["lat"], natal["eps"])
        dc["POF"] = norm360(natal["pof"] + arc)
        for ck, cw in cusp_w:
            clon = dc.get(ck, norm360(natal["cusps"][ck] + arc))
            for bk, bw in body_w:
                col.add("PD", f"{CUSP_NAMES.get(ck, ck)} ({label})", f"{BODY_NAMES_AR[bk]} أصلي", clon, natal["pl"][bk], cw * bw, w_dir, 12, 6, ALL_ASPECTS)
        conv_lbl = "عكسي فلكي" if sign_dir == 1 else "مباشر فلكي"
        for bk, bw in body_w:
            pl_dir = primary_dir_planet(natal["pl"][bk], natal["ramc"], natal["lat"], natal["eps"], arc)
            for ck, cw in cusp_w:
                col.add("PD", f"{BODY_NAMES_AR[bk]} ({conv_lbl})", f"{CUSP_NAMES.get(ck, ck)} أصلي", pl_dir, natal["cusps"][ck], cw * bw, 0.9, 12, 6, ALL_ASPECTS)

    # 2. الأقواس الشمسية SA
    years_elapsed = days / TROPICAL_YEAR
    sa_arc = norm360(planet_lon("SUN", natal["jd"] + years_elapsed) - natal["pl"]["SUN"])
    for sgn, lbl, w_sa in [(1, "+قوس شمسي", 0.9), (-1, "-قوس عكسي", 0.65)]:
        arc = sgn * sa_arc
        for ck, cw in cusp_w:
            for bk, bw in body_w:
                col.add("SA", f"{CUSP_NAMES.get(ck, ck)} ({lbl})", f"{BODY_NAMES_AR[bk]} أصلي", norm360(natal["cusps"][ck] + arc), natal["pl"][bk], cw * bw, w_sa, 14, 7, ALL_ASPECTS)
                col.add("SA", f"{BODY_NAMES_AR[bk]} ({lbl})", f"{CUSP_NAMES.get(ck, ck)} أصلي", norm360(natal["pl"][bk] + arc), natal["cusps"][ck], cw * bw, w_sa * 0.9, 14, 7, ALL_ASPECTS)

    # 3. التقدمية الثانوية SD
    sun_ra0 = ra_from_ecl(natal["pl"]["SUN"], natal["eps"])
    for sd_jd, lbl, w_sd in [(natal["jd"] + years_elapsed, "تقدمي", 0.95), (natal["jd"] - years_elapsed, "تراجعي", 0.7)]:
        sd_pl = all_planets(sd_jd)
        d_ra = signed180(ra_from_ecl(sd_pl["SUN"], natal["eps"]) - sun_ra0)
        sd_c = placidus_houses(natal["ramc"] + d_ra, natal["lat"], natal["eps"])
        _, sd_pof, _ = arabic_parts(sd_c["AS"], sd_pl["SUN"], sd_pl["MOON"], natal["ramc"] + d_ra, natal["lat"], natal["eps"])
        sd_c["POF"] = sd_pof
        for bk, bw in body_w:
            omaj, omin = (36, 20) if bk == "MOON" else (SD_ORBS[bk], SD_ORBS[bk])
            for ck, cw in cusp_w:
                col.add("SD", f"{CUSP_NAMES.get(ck, ck)} ({lbl})", f"{BODY_NAMES_AR[bk]} أصلي", sd_c.get(ck, norm360(natal["cusps"][ck] + d_ra)), natal["pl"][bk], cw * bw, w_sd, omaj, omin, ALL_ASPECTS)
                col.add("SD", f"{BODY_NAMES_AR[bk]} ({lbl})", f"{CUSP_NAMES.get(ck, ck)} أصلي", sd_pl[bk], natal["cusps"][ck], cw * bw, w_sd * 0.95, omaj, omin, ALL_ASPECTS)

    # 4. الانتهاء السنوي والشهري AP
    age_floor = int(math.floor(years_elapsed))
    age_frac = years_elapsed - age_floor
    prof_yr_deg = norm360(years_elapsed * 30.0)
    prof_mo_deg = norm360(age_floor * 30.0 + age_frac * 360.0)
    p_as, p_mc, p_pof = norm360(natal["cusps"]["AS"] + prof_yr_deg), norm360(natal["cusps"]["MC"] + prof_yr_deg), norm360(natal["pof"] + prof_yr_deg)
    p_mo_as = norm360(natal["cusps"]["AS"] + prof_mo_deg)
    for bk, bw in body_w:
        col.add("AP", "انتهاء الطالع السنوي", f"{BODY_NAMES_AR[bk]} أصلي", p_as, natal["pl"][bk], bw, 0.95, 35, 18, MAJOR_ASPECTS)
        col.add("AP", "انتهاء العاشر السنوي", f"{BODY_NAMES_AR[bk]} أصلي", p_mc, natal["pl"][bk], bw, 0.85, 35, 18, MAJOR_ASPECTS)
        col.add("AP", "انتهاء سهم السعادة", f"{BODY_NAMES_AR[bk]} أصلي", p_pof, natal["pl"][bk], bw, 0.75, 35, 18, MAJOR_ASPECTS)
        if bk != "MOON":
            col.add("AP", "انتهاء الطالع السنوي", f"{BODY_NAMES_AR[bk]} عابر", p_as, tr_pl[bk], bw, 0.8, 35, 18, MAJOR_ASPECTS)
            col.add("AP", "انتهاء الطالع الشهري", f"{BODY_NAMES_AR[bk]} عابر", p_mo_as, tr_pl[bk], bw, 0.65, 35, 18, MAJOR_ASPECTS)

    prof_sign = (natal["sun_sign_idx"] + age_floor) % 12
    lord = SIGN_RULERS[prof_sign]
    ent_sign = int(natal["cusps"][entity_cusp] // 30.0) % 12
    ent_lord = SIGN_RULERS[ent_sign]
    col.add("AP", "رب السنة عابر", "الطالع الشمسي AS أصلي", tr_pl[lord], natal["cusps"]["AS"], 1.0, 0.95, 60, 60, MAJOR_ASPECTS)
    col.add("AP", "رب السنة عابر", "وتد السماء MC أصلي", tr_pl[lord], natal["cusps"]["MC"], 1.0, 0.85, 60, 60, MAJOR_ASPECTS)
    col.add("AP", "رب بيت الكيان عابر", "الطالع الشمسي AS أصلي", tr_pl[ent_lord], natal["cusps"]["AS"], 1.0, 0.9, 60, 60, MAJOR_ASPECTS)
    col.add("AP", "انتهاء الطالع السنوي", "رب السنة أصلي", p_as, natal["pl"][lord], 1.0, 1.0, 35, 18, MAJOR_ASPECTS)

    # 5. العبور الكوكبي TR
    prenatal_pl = all_planets(2.0 * natal["jd"] - target_jd)
    for lbl, pl_map, w_tr in [("مباشر", tr_pl, 0.9), ("ما قبل الولادة", prenatal_pl, 0.65)]:
        for bk, bw in body_w:
            if bk != "MOON":
                for ck, cw in cusp_w:
                    col.add("TR", f"{BODY_NAMES_AR[bk]} عابر ({lbl})", f"{CUSP_NAMES.get(ck, ck)} أصلي", pl_map[bk], natal["cusps"][ck], cw * bw, w_tr, 60, 60, MAJOR_ASPECTS)

    # 6. العودة الشمسية SR
    sr_jd = solar_return_jd(natal["pl"]["SUN"], t_year, b_month, b_day)
    sr_eps = obliquity(sr_jd)
    sr_ramc = ramc_deg(sr_jd, natal["lon"])
    sr_pl = all_planets(sr_jd)
    sr_sp = planet_speeds(sr_jd)
    sr_c = placidus_houses(sr_ramc, natal["lat"], sr_eps)
    _, sr_pof, _ = arabic_parts(sr_c["AS"], sr_pl["SUN"], sr_pl["MOON"], sr_ramc, natal["lat"], sr_eps)
    sr_c["POF"] = sr_pof
    for srk in ["AS", "MC", "DS", "IC", "POF"]:
        for ck, cw in cusp_w[:4]:
            col.add("SR", f"{CUSP_NAMES[srk]} عودة شمسية", f"{CUSP_NAMES.get(ck, ck)} أصلي", sr_c[srk], natal["cusps"][ck], cw, 1.0, 50, 25, MAJOR_ASPECTS)
        for bk, bw in body_w:
            col.add("SR", f"{CUSP_NAMES[srk]} عودة شمسية", f"{BODY_NAMES_AR[bk]} أصلي", sr_c[srk], natal["pl"][bk], bw, 0.9, 50, 25, ALL_ASPECTS)
    for bk, bw in body_w:
        for ck, cw in cusp_w[:4]:
            col.add("SR", f"{BODY_NAMES_AR[bk]} في العودة الشمسية", f"{CUSP_NAMES.get(ck, ck)} أصلي", sr_pl[bk], natal["cusps"][ck], cw * bw, 0.8, 50, 25, MAJOR_ASPECTS)

    sr_sun_idx, sr_sun_name, _ = sign_info(sr_pl["SUN"])
    planet_rows = []
    for b in BODIES:
        if b in ("NN", "SN"):
            continue
        lon = sr_pl[b]
        sidx, sname, deg = sign_info(lon)
        planet_rows.append({
            "code": b, "name_ar": BODY_NAMES_AR[b], "longitude": lon,
            "sign_index": sidx, "sign_name": sname, "deg_in_sign": deg,
            "house": whole_house(sr_sun_idx, sidx), "is_retrograde": sr_sp[b] < 0,
        })

    tech_pcts, mean_pct = col.percentages()
    hits_sorted = sorted(col.hits, key=lambda x: x["strength"], reverse=True)
    return {
        "tech_percents": tech_pcts, "mean_percent": mean_pct, "hits": hits_sorted,
        "profection_sign_index": prof_sign, "profection_sign_name": SIGNS_AR[prof_sign],
        "lord_of_year": lord, "lord_of_year_ar": BODY_NAMES_AR[lord],
        "solar_return": {
            "jd": sr_jd, "date_utc_iso": jd_to_utc(sr_jd).isoformat(),
            "solar_asc_deg": sr_sun_idx * 30.0,
            "solar_asc_sign": f"{sr_sun_name} (كل برج بيت - الطالع الشمسي)",
            "solar_asc_sign_index": sr_sun_idx, "solar_mc_deg": sr_c["MC"],
            "planet_rows": planet_rows,
        },
    }


def true_anomaly(mean_deg: float, ecc: float) -> float:
    m = norm360(mean_deg) * W
    e = m + ecc * math.sin(m)
    for _ in range(8):
        e -= (e - ecc * math.sin(e) - m) / (1.0 - ecc * math.cos(e))
    v = 2.0 * math.atan2(math.sqrt(1.0 + ecc) * math.sin(e / 2.0), math.sqrt(1.0 - ecc) * math.cos(e / 2.0))
    return norm360(v * RA)


def kepler_shift(jd0: float, jd1: float, period_yr: float, ecc: float, m0: float) -> float:
    t0, t1 = (jd0 - 2451545.0) / 365.25, (jd1 - 2451545.0) / 365.25
    return norm360(true_anomaly(m0 + (t1 / period_yr) * 360.0, ecc) - true_anomaly(m0 + (t0 / period_yr) * 360.0, ecc))


def harmonic_deviations_v2(age: int) -> tuple[float, float, float, float, float]:
    """حساب الانحرافات الطورية من ثوابت π المحدثة بإسقاطاتها التوافقية الحقيقية."""
    dh = abs((age * 12) / HAUMEA_CYC - round((age * 12) / HAUMEA_CYC))
    de = abs((age * 19) / ERIS_CYC - round((age * 19) / ERIS_CYC))
    dn = abs((age * 5) / NEPTUNE_CYC - round((age * 5) / NEPTUNE_CYC))
    ds = abs((age * 2) / SATURN_CYC - round((age * 2) / SATURN_CYC))
    h_rms = math.sqrt((dh * dh + de * de + dn * dn + ds * ds) / 4.0)
    return dh, de, dn, ds, h_rms


def compute_phase_resonance(
    jd0: float,
    jd1: float,
    pl0: dict[str, float],
    age: int,
    h_rms: float,
    entity_type: str,
) -> dict:
    pl = all_planets(jd1)
    if entity_type == "country":
        checks = [
            (pl["NEP"], pl0["NEP"], "نبتون العابر مع نبتون الأصلي", [0, 45, 60, 90, 120, 180], 0.88),
            (pl["SAT"], pl0["SAT"], "زحل العابر مع زحل الأصلي", [0, 90, 180], 0.96),
            (pl["NEP"], pl0["MOON"], "نبتون العابر مع القمر الأصلي", [0, 60, 90, 120, 180], 0.96),
            (pl["NEP"], pl0["SUN"], "نبتون العابر مع الشمس الأصلية", [0, 60, 90, 120, 180], 1.02),
            (pl["NN"], pl0["SUN"], "العقدة الشمالية العابرة مع الشمس", [0, 90, 180], 1.02),
        ]
    elif entity_type == "company":
        checks = [
            (pl["SAT"], pl0["SAT"], "زحل العابر مع زحل الأصلي", [0, 90, 180], 0.92),
            (pl["PLU"], pl0["PLU"], "بلوتو العابر مع بلوتو الأصلي", [0, 45, 60, 90, 120], 0.88),
            (pl["NEP"], pl0["MOON"], "نبتون العابر مع القمر الأصلي", [0, 60, 90, 120, 180], 0.96),
            (pl["NEP"], pl0["NEP"], "نبتون العابر مع نبتون الأصلي", [0, 45, 60, 90, 120, 180], 0.96),
            (pl["NN"], pl0["SUN"], "العقدة الشمالية العابرة مع الشمس", [0, 90, 180], 1.02),
            (pl["PLU"], pl0["SUN"], "بلوتو العابر مع الشمس الأصلية", [0, 60, 90, 120, 180], 1.02),
        ]
    else:
        checks = [
            (pl["NEP"], pl0["NEP"], "نبتون العابر مع نبتون الأصلي", [0, 45, 60, 90, 120, 180], 0.85),
            (pl["SAT"], pl0["SAT"], "زحل العابر مع زحل الأصلي", [0, 90, 180], 0.92),
            (pl["PLU"], pl0["PLU"], "بلوتو العابر مع بلوتو الأصلي", [0, 45, 60, 90, 120], 0.82),
            (pl["NEP"], pl0["MOON"], "نبتون العابر مع القمر الأصلي", [0, 60, 90, 120, 180], 0.95),
            (pl["JUP"], pl0["JUP"], "المشتري العابر مع المشتري الأصلي", [0, 90, 180], 1.05),
        ]

    best_w, best_orb, best_lbl = 90.0, 90.0, "طور مداري محايد"
    for p1, p2, desc, asps, mult in checks:
        d = angular_dist(p1, p2)
        for asp in asps:
            orb = abs(d - asp)
            w = orb * mult
            if w < best_w:
                best_w, best_orb = w, orb
                lbl = next((txt for deg, txt in PHASE_LABELS if deg == asp), f"{asp}°")
                best_lbl = f"{lbl} · {desc}"

    true_phase_dev = min(0.5, best_w / 18.0)
    h_shift = kepler_shift(jd0, jd1, HAUMEA_P, HAUMEA_E, HAUMEA_M0)
    e_shift = kepler_shift(jd0, jd1, ERIS_P, ERIS_E, ERIS_M0)
    k_shift = e_shift if entity_type == "company" else h_shift
    kepler_dev = min(0.35, min_kepler_orb(k_shift) / 18.0)
    sa_arc = norm360(planet_lon("SUN", jd0 + age) - pl0["SUN"])

    if entity_type == "country":
        sa_orb = min(
            min_orb(norm360(pl0["SUN"] + sa_arc), pl0["SAT"], [0, 90, 180], 1.0),
            min_orb(norm360(pl0["SUN"] + sa_arc), pl0["PLU"], [0, 60, 90, 120, 180], 1.0),
        )
        sa_dev = min(0.38, sa_orb / 22.0)
        sd_orb = min_orb(planet_lon("MOON", jd0 + age), pl0["SUN"], [0, 90, 120, 180], 1.0)
        sd_dev = min(0.38, sd_orb / 24.0)
        prof_bonus = -0.022 if (age % 12) in (0, 3, 6, 9) else 0.0
        hybrid_dev = 0.28 * h_rms + 0.34 * true_phase_dev + 0.16 * kepler_dev + 0.14 * sa_dev + 0.08 * sd_dev + prof_bonus
    elif entity_type == "company":
        sa_orb = min_orb(norm360(pl0["SUN"] + sa_arc), pl0["PLU"], [0, 60, 90, 120, 180], 1.0)
        sa_dev = min(0.38, sa_orb / 22.0)
        hybrid_dev = 0.29 * h_rms + 0.40 * true_phase_dev + 0.17 * kepler_dev + 0.14 * sa_dev
    else:
        sd_orb = min_orb(planet_lon("MOON", jd0 + age), pl0["SUN"], [0, 90, 120, 180], 1.0)
        sd_dev = min(0.38, sd_orb / 24.0)
        prof_bonus = -0.02 if (age % 12) in (0, 3, 6, 9) else 0.0
        hybrid_dev = 0.34 * h_rms + 0.38 * true_phase_dev + 0.18 * kepler_dev + 0.10 * sd_dev + prof_bonus

    return {
        "true_phase_dev": true_phase_dev,
        "kepler_dev": kepler_dev,
        "hybrid_dev": hybrid_dev,
        "best_orb_deg": best_orb,
        "phase_label": best_lbl,
        "haumea_kepler_shift": h_shift,
        "eris_kepler_shift": e_shift,
        "tr_pl": pl,
    }


def house_theme(entity_type: str, h: int) -> str:
    if entity_type == "individual":
        if h in (6, 12): return "ضغوط صحية أو جسدية تستدعي إعادة ضبط نمط الحياة والاستشفاء"
        if h in (10, 1): return "ترقية أو تغيّر في المسؤوليات والواجهة والمكانة الاجتماعية"
        if h == 4: return "تحولات عميقة في العائلة أو السكن أو الأهل"
        if h == 7: return "مرحلة مفصلية في الشريك والزواج والعقود"
        if h in (2, 8): return "إعادة ترتيب المال المكتسب أو الديون والموارد المشتركة"
        return "إعادة هيكلة عامة للمسار الشخصي والاجتماعي"
    if entity_type == "company":
        if h in (2, 8): return "تحولات اقتصادية في الأرباح والسيولة والتمويل"
        if h in (10, 1): return "تغيير هيكلي في الإدارة العليا أو العلامة التجارية"
        if h in (6, 12): return "إعادة هيكلة تشغيلية ومعالجة مخاطر كامنة"
        if h in (7, 11): return "شراكات استراتيجية أو تحالفات أو صفقات اندماج"
        return "إعادة تنظيم إداري واقتصادي شاملة"
    if h in (6, 8, 12): return "توترات في الوضع الأمني - العسكري وإعادة تقييم استراتيجي"
    if h in (11, 1, 7): return "حراك شعبي أو تحول في الرأي العام والعلاقات الدولية"
    if h in (2, 10): return "تحولات اقتصادية وإصلاحات في الخزينة والمؤسسات السيادية"
    return "تحولات شاملة في السياسات الوطنية والمجتمع"


def rate_houses(houses: list[int], planet_rows: list[dict]) -> str:
    sel = [p for p in planet_rows if p["house"] in houses]
    score = sum(PLANET_SCORE.get(p["name_ar"], 0) for p in sel)
    if score >= 2: return "إيجابي داعم"
    if score <= -2: return "ضاغط يتطلب حذراً"
    if any(p["code"] in ("PLU", "URA") for p in sel): return "تحوّل جوهري"
    return "متوازن"


def build_evaluations(entity_type: str, status: str, six_charts: dict) -> dict:
    rows = six_charts["solar_return"]["planet_rows"]
    dt = datetime.fromisoformat(six_charts["solar_return"]["date_utc_iso"])
    mw = lambda h: month_window_str(dt, h)
    in_h = lambda hs, names: any(p["house"] in hs and p["name_ar"] in names for p in rows)
    evals, adv, warn = [], [], []
    st_primary, st_sub, _ = STATUS_META[status]

    if entity_type == "individual":
        evals.append({"category": "العائلة", "rating": rate_houses([4, 5, 3], rows),
            "summary": "استقرار ووفرة عائلية وتحسين في السكن أو العقار" if in_h([4], ["المشتري", "الزهرة"]) else ("مسؤوليات عائلية مضاعفة واهتمام بصحة الوالدين وشؤون البيت" if in_h([4], ["زحل", "المريخ", "بلوتو"]) else "أجواء عائلية متوازنة مع تركيز على التواصل مع الأهل"),
            "period": f"{mw(4)} · {mw(5)}"})
        evals.append({"category": "المال", "rating": rate_houses([2, 8], rows),
            "summary": "فرص تدفق مالي ومكاسب أو موارد إضافية" if in_h([2, 8], ["المشتري", "الزهرة", "الشمس"]) else ("تقلبات مالية أو التزامات تتطلب ضبط النفقات وتجنب القروض" if in_h([2, 8], ["زحل", "المريخ", "أورانوس"]) else "تدفق مالي مستقر يحتاج إلى تخطيط وموازنة"),
            "period": f"{mw(2)} · {mw(8)}"})
        evals.append({"category": "العمل", "rating": rate_houses([10, 6], rows),
            "summary": "صعود مهني أو ترقية وتقدير في موقع المسؤولية" if in_h([10], ["المشتري", "الشمس"]) else ("تحول مفاجئ أو إعادة هيكلة في المسار الوظيفي" if in_h([10, 6], ["أورانوس", "بلوتو"]) else ("ضغط مهني وتحديات إدارية تتطلب الصبر والانضباط" if in_h([10, 6], ["زحل", "المريخ"]) else "انتظام في المهام المهنية وبناء تدريجي")),
            "period": f"{mw(6)} · {mw(10)}"})
        evals.append({"category": "الشريك", "rating": rate_houses([7, 5], rows),
            "summary": "انسجام في الشراكات أو فرص ارتباط رسمي وعقود مثمرة" if in_h([7], ["الزهرة", "المشتري"]) else ("اختبار حاسم للعلاقات الزوجية والمهنية يتطلب الهدوء وتجنب القطيعة" if in_h([7], ["المريخ", "أورانوس", "بلوتو"]) else "شراكات مستقرة تقوم على الوضوح والتفاهم"),
            "period": f"{mw(7)} · {mw(5)}"})
        evals.append({"category": "الوضع الاجتماعي", "rating": rate_houses([11, 1, 9], rows),
            "summary": "توسع شبكة العلاقات والدعم الاجتماعي وفرص سفر أو تعليم" if in_h([11, 9, 1], ["المشتري", "الشمس", "الزهرة"]) else "حركة اجتماعية انتقائية مع تركيز على جودة التحالفات",
            "period": f"{mw(11)} · {mw(9)}"})
        evals.append({"category": "التحولات العميقة", "rating": "تحوّل جوهري" if status != ST_NORMAL else rate_houses([8, 12], rows),
            "summary": f"{st_primary} ({st_sub}) بالتزامن مع رب السنة {six_charts['lord_of_year_ar']} ({six_charts['profection_sign_name']})",
            "period": f"{mw(8)} · {mw(12)}"})
        evals.append({"category": "الصحة", "rating": rate_houses([6, 8, 12], rows),
            "summary": "مؤشرات إجهاد تتطلب فحوصات دورية وتجنب الإرهاق البدني والنفسي" if in_h([6, 8, 12], ["المريخ", "زحل", "نبتون", "بلوتو"]) else "مؤشرات صحية مستقرة مع أهمية الحفاظ على اللياقة والنوم المنتظم",
            "period": f"{mw(6)} · {mw(12)}"})
        for p in rows:
            h = p["house"]
            if p["name_ar"] == "المشتري": adv.append(f"استثمر فرص التوسع والوفرة في شؤون البيت {h} ({HOUSE_MEANINGS['individual'][h]}) خلال {mw(h)}.")
            elif p["name_ar"] == "الزهرة": adv.append(f"وظّف الدبلوماسية والمصالحات لتحقيق مكاسب في البيت {h} خلال {mw(h)}.")
            elif p["name_ar"] == "زحل": warn.append(f"التزم بالصبر والانضباط وتجنب المجازفة في شؤون البيت {h} ({mw(h)}).")
            elif p["name_ar"] == "المريخ": warn.append(f"تجنب الانفعال والصدامات في البيت {h} خاصة أثناء {mw(h)}.")
            elif p["name_ar"] == "أورانوس": warn.append(f"احتفظ بخطط بديلة أمام التقلبات المفاجئة في البيت {h} ({mw(h)}).")
        adv.append(f"تفعيل برج الانتهاء السنوي ({six_charts['profection_sign_name']}) تحت قيادة {six_charts['lord_of_year_ar']} — ركّز على قرارات الحسم المدروسة.")
        if status in (ST_CRIT, ST_APEX, ST_UNIFIED):
            warn.append(f"سنة مفصلية في رادار زحل-نبتون-هوميا-إيريس ({status}): تجنب القرارات الاندفاعية غير القابلة للتراجع.")
    elif entity_type == "country":
        evals.append({"category": "الوضع الأمني - العسكري", "rating": rate_houses([6, 7, 8, 12], rows),
            "summary": "جاهزية أمنية وعسكرية قصوى مع تحديات حدودية أو سيبرانية تتطلب اليقظة الاستخباراتية" if in_h([6, 7, 8, 12], ["المريخ", "بلوتو", "أورانوس", "زحل"]) else "استقرار أمني ودفاعي وتوازن في الاتفاقيات الحدودية والعسكرية",
            "period": f"{mw(6)} · {mw(7)} · {mw(12)}"})
        evals.append({"category": "شامل", "rating": "تحوّل جوهري" if status != ST_NORMAL else rate_houses([10, 1, 9], rows),
            "summary": f"حالة الرادار ({st_primary}) مع طالع سنوي في {six_charts['solar_return']['solar_asc_sign'].split(' ')[0]} ورب السنة {six_charts['lord_of_year_ar']} ({six_charts['mean_percent']:.0f}% رنين الخرائط الست)",
            "period": f"{mw(1)} · {mw(10)}"})
        evals.append({"category": "شعبي", "rating": rate_houses([1, 4, 11], rows),
            "summary": "حراك وطني إيجابي وزيادة في الثقة الشعبية بالمشاريع التنموية" if in_h([1, 4, 11], ["المشتري", "الزهرة", "الشمس"]) else "مراقبة مطالب الرأي العام ومعالجة ضغوط المعيشة والخدمات",
            "period": f"{mw(1)} · {mw(4)}"})
        evals.append({"category": "اقتصادي", "rating": rate_houses([2, 5, 8, 9], rows),
            "summary": "نمو في الخزينة العامة وجذب للاستثمارات والتبادل التجاري" if in_h([2, 5], ["المشتري", "الزهرة"]) else "سياسات نقدية حذرة لحماية العملة ومكافحة التضخم وإدارة الديون السيادية",
            "period": f"{mw(2)} · {mw(8)}"})
        adv.append(f"تعزيز التحالفات الاقتصادية والإقليمية خلال {mw(11)} وإطلاق مشاريع البنية التحتية في {mw(10)}.")
        adv.append(f"دعم الاستقرار النقدي والخزينة العامة وتطوير التجارة الخارجية في {mw(2)} و{mw(9)}.")
        warn.append(f"رفع الجاهزية الأمنية ومواجهة الشائعات والحرب النفسية خلال {mw(12)} و{mw(8)}.")
        warn.append(f"تأمين سلاسل الإمداد الغذائي والطبي ومتابعة الجاهزية العسكرية في {mw(6)} و{mw(7)}.")
    else:
        evals.append({"category": "هيكلي", "rating": rate_houses([10, 6, 1, 7], rows),
            "summary": "إعادة هيكلة إدارية أو تحول رقمي وقيادي يغيّر موقع الشركة في السوق" if in_h([10, 1, 6], ["أورانوس", "بلوتو", "الشمس"]) else ("توسع مؤسسي وشراكات استراتيجية كبرى وتعزيز العلامة التجارية" if in_h([10, 7], ["المشتري", "الزهرة"]) else "ضبط الحوكمة التشغيلية ورفع كفاءة الفرق الداخلية"),
            "period": f"{mw(10)} · {mw(6)} · {mw(7)}"})
        evals.append({"category": "اقتصادي", "rating": rate_houses([2, 8, 5, 3], rows),
            "summary": "تحسن في الإيرادات والسيولة وفرص تمويل واستثمارات مجزية" if in_h([2, 8, 5], ["المشتري", "الزهرة"]) else "تشديد الرقابة المالية وحماية السيولة وإدارة التزامات الضرائب والتمويل",
            "period": f"{mw(2)} · {mw(8)}"})
        adv.append(f"تسريع الابتكار وإطلاق الحملات التسويقية وتطوير المنتجات خلال {mw(5)} و{mw(3)}.")
        adv.append(f"توسيع الشراكات التجارية (B2B) وإبرام العقود الاستراتيجية في {mw(7)} و{mw(11)}.")
        warn.append(f"الالتزام الصارم بإدارة المخاطر والامتثال المالي والضريبي خلال {mw(8)} و{mw(12)}.")
        warn.append(f"حماية الكوادر التشغيلية وتجنب الصدامات الإدارية أثناء التحولات في {mw(6)} و{mw(10)}.")

    if len(adv) < 2:
        adv.append(f"اعتماد التخطيط المرحلي المتدرج مع مراقبة تقاطعات الخرائط الست ({six_charts['mean_percent']:.1f}%).")
    if len(warn) < 2:
        warn.append("تجنب التسرع في القرارات الكبرى أثناء فترات المربعات والمقابلات الكوكبية.")
    return {
        "evaluations": evals,
        "overall_summary": " · ".join(f"{e['category']}: {e['rating']}" for e in evals),
        "advice_list": adv[:4],
        "warnings_list": warn[:4],
    }


def evaluate_houses(six_charts: dict, entity_type: str) -> list[dict]:
    buckets = {h: {"planets": [], "score": 0} for h in range(1, 13)}
    for p in six_charts["solar_return"]["planet_rows"]:
        buckets[p["house"]]["planets"].append(p["name_ar"])
        buckets[p["house"]]["score"] += PLANET_SCORE.get(p["name_ar"], 0)
    dt = datetime.fromisoformat(six_charts["solar_return"]["date_utc_iso"])
    out = []
    for h in range(1, 13):
        b = buckets[h]
        sc = b["score"]
        if not b["planets"]:
            st_txt = "مستقر واعتيادي (بؤرة هادئة)"
        elif sc >= 2:
            st_txt = "ممتاز ومبارك (وفرة وتسهيلات كبرى)"
        elif sc == 1:
            st_txt = "جيد ونشط (حركة بنّاءة)"
        elif sc == 0:
            st_txt = "مختلط (فرص وتحديات تتطلب التوازن)"
        elif sc == -1:
            st_txt = "متقلب (يتطلب التركيز واليقظة)"
        else:
            st_txt = "ضاغط ومليء بالتحديات (يتطلب الصبر والحكمة)"
        out.append({
            "house": h, "meaning": HOUSE_MEANINGS[entity_type][h],
            "planets": b["planets"], "score": sc, "status": st_txt,
            "month_window": month_window_str(dt, h),
        })
    return out


@st.cache_data(show_spinner=False)
def run_kuiper_radar(name: str, entity_type: str, birth_y: int, birth_m: int, birth_d: int,
                     city_label: str, lat: float, lon: float, tz_name: str) -> dict:
    max_age = 84 if entity_type == "individual" else 120
    jd0 = julian_day(birth_y, birth_m, birth_d, 12.0)
    eps0 = obliquity(jd0)
    ramc0 = ramc_deg(jd0, lon)
    pl0 = all_planets(jd0)
    sun_idx, sun_name, _ = sign_info(pl0["SUN"])
    cusps0 = whole_sign_houses(pl0["SUN"], ramc0, eps0)
    is_day, pof0, pos0 = arabic_parts(cusps0["AS"], pl0["SUN"], pl0["MOON"], ramc0, lat, eps0)
    cusps0["POF"], cusps0["POS"] = pof0, pos0
    natal = {
        "jd": jd0, "ramc": ramc0, "eps": eps0, "lat": lat, "lon": lon,
        "sun_sign_idx": sun_idx, "sun_sign_name": sun_name, "pl": pl0,
        "cusps": cusps0, "is_day": is_day, "pof": pof0, "pos": pos0,
    }
    natal_targets = [(pl0["SUN"], "الشمس الأصلية"), (pl0["SAT"], "زحل الأصلي"), (pl0["JUP"], "المشتري الأصلي")]

    all_years, active_years, serial_counter = [], [], 0
    for age in range(1, max_age + 1):
        dh, de, dn, ds, h_rms = harmonic_deviations_v2(age)
        triple = dh <= EPS_THRESH and de <= EPS_THRESH and dn <= EPS_THRESH

        sat_ratio = (age * 2) / SATURN_CYC
        sat_cyc = round(sat_ratio)
        sat_tag = "Normal"
        for k in range(1, SAT_STEPS + 1):
            if int(k * SATURN_CYC) == age:
                sat_tag = "Apex Resonance" if k == APEX_STEP else ("Critical" if k == CRIT_STEP else "Cycle Point")
                break

        if triple:
            base_st = ST_APEX if sat_tag == "Apex Resonance" else (ST_UNIFIED if sat_tag == "Critical" else (ST_FOUR if ds <= EPS_THRESH else ST_CRIT))
        else:
            base_st = ST_NORMAL

        # تثبيت السنة التقويمية للهدف (Anchor Fixed Year) لإلغاء القفزات الزمنية
        tyear = birth_y + age
        is_leap = (tyear % 4 == 0 and tyear % 100 != 0) or (tyear % 400 == 0)
        bm = 2 if (birth_m == 2 and birth_d == 29 and not is_leap) else birth_m
        bd = 28 if (birth_m == 2 and birth_d == 29 and not is_leap) else birth_d
        tdate = date(tyear, bm, bd)
        tjd = julian_day(tdate.year, tdate.month, tdate.day, 12.0)

        phase = compute_phase_resonance(jd0, tjd, pl0, age, h_rms, entity_type)
        hybrid = phase["hybrid_dev"]
        status = ST_PHASE if (base_st == ST_NORMAL and hybrid <= V2_HYBRID_THRESH and phase["true_phase_dev"] <= EPS_THRESH) else base_st
        is_active = status in ACTIVE_SET
        if is_active:
            serial_counter += 1

        six = compute_six_charts(natal, tjd, tdate.year, birth_m, birth_d, entity_type)
        tr_pl = phase["tr_pl"]
        if status in FOUR_AXIS_SET:
            s_idx, s_nm, s_deg = sign_info(tr_pl["SAT"])
            sh = whole_house(sun_idx, s_idx)
            prefix = f"ذروة زحل الدورة {APEX_STEP}" if status == ST_APEX else (f"تقاطع موحّد الدورة {CRIT_STEP}" if status == ST_UNIFIED else f"توافق رباعي المحاور (الدورة {sat_cyc} × {SATURN_CYC})")
            transit_details = f"{prefix} — زحل في {s_nm} ({s_deg:.1f}°) بالبيت {sh} | {house_theme(entity_type, sh)} | أقوى خريطة: رنين سداسي {six['mean_percent']:.1f}% (العودة: {six['solar_return']['solar_asc_sign'].split(' ')[0]})."
        else:
            best_score, best_info = -1.0, ("زحل", "الحمل", 0.0, 1, "")
            for pc, pn in TRANSIT_PLANETS:
                plon = tr_pl[pc]
                p_sidx, p_snm, p_deg = sign_info(plon)
                ph = whole_house(sun_idx, p_sidx)
                hw = 3.0 if ph in (1, 4, 7, 10) else (2.0 if ph in (2, 5, 8, 11) else 1.2)
                best_asp_s, asp_txt = 0.0, ""
                for nlon, nlbl in natal_targets:
                    adist = angular_dist(plon, nlon)
                    for adeg, aname, aorb in TRANSIT_ASPECTS:
                        diff_a = abs(adist - adeg)
                        if diff_a <= aorb:
                            sc_a = 1.0 - diff_a / aorb
                            if sc_a > best_asp_s:
                                best_asp_s, asp_txt = sc_a, f" ({aname} مع {nlbl}، جرم {diff_a:.1f}°)"
                tot = hw + best_asp_s * 4.5 + (0.45 if pc == "SAT" else 0.0)
                if tot > best_score:
                    best_score, best_info = tot, (pn, p_snm, p_deg, ph, asp_txt)
            ph_tag = "رنين طوري-توافقي · " if status == ST_PHASE else ""
            top_hit = six["hits"][0] if six["hits"] else None
            hit_str = f" | أبرز اتصال سداسي [{top_hit['tech_code']}]: {top_hit['directed_factor']} {top_hit['aspect_name']} {top_hit['natal_target']}" if top_hit else ""
            transit_details = f"{ph_tag}العبور الأقوى: {best_info[0]} في {best_info[1]} ({best_info[2]:.1f}°) بالبيت {best_info[3]}{best_info[4]} — {house_theme(entity_type, best_info[3])}{hit_str}."

        eval_bundle = build_evaluations(entity_type, status, six)
        h_evals = evaluate_houses(six, entity_type)
        r_pri, r_sub, r_col = STATUS_META[status]

        row = {
            "serial": serial_counter if is_active else age,
            "age": age, "target_year": tdate.year, "target_date_str": tdate.isoformat(),
            "entity_name": name, "entity_type": entity_type,
            "birth_date_str": f"{birth_y:04d}-{birth_m:02d}-{birth_d:02d}",
            "status": status, "radar_primary": r_pri, "radar_sub": r_sub, "status_color": r_col,
            "harmonic_rms": h_rms, "true_phase_dev": phase["true_phase_dev"],
            "kepler_dev": phase["kepler_dev"], "hybrid_dev": hybrid,
            "phase_label": phase["phase_label"], "phase_orb_deg": phase["best_orb_deg"],
            "haumea_kepler_shift": phase["haumea_kepler_shift"], "eris_kepler_shift": phase["eris_kepler_shift"],
            "six_charts": six, "evaluations": eval_bundle["evaluations"],
            "overall_summary": eval_bundle["overall_summary"], "transit_details": transit_details,
            "advice_list": eval_bundle["advice_list"], "warnings_list": eval_bundle["warnings_list"],
            "house_evaluations": h_evals,
        }
        all_years.append(row)
        if is_active:
            active_years.append(row)

    return {
        "entity_name": name, "entity_type": entity_type,
        "birth_date_str": f"{birth_y:04d}-{birth_m:02d}-{birth_d:02d}",
        "city_label": city_label, "lat": lat, "lon": lon, "timezone": tz_name,
        "max_age": max_age, "natal": natal, "all_years": all_years, "active_years": active_years,
    }


# ==================== الرسوم البيانية والتقارير ====================
def polar_xy(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    rad = deg * math.pi / 180.0
    return cx + r * math.cos(rad), cy - r * math.sin(rad)


def build_header_html() -> str:
    ticks = []
    for i in range(72):
        x1, y1 = polar_xy(160, 160, 152, i * 5)
        x2, y2 = polar_xy(160, 160, 144 if i % 6 == 0 else 148, i * 5)
        ticks.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#2f5a60" stroke-width="{"1.3" if i % 6 == 0 else "0.9"}"/>')
    glyphs = []
    for i, g in enumerate(ZODIAC_GLYPHS):
        gx, gy = polar_xy(160, 160, 135, 90 - i * 30 - 15)
        glyphs.append(f'<text x="{gx:.1f}" y="{gy:.1f}" fill="#8fd0d3" font-size="14" text-anchor="middle" dominant-baseline="central">{g}\uFE0E</text>')
    dots = "".join(f'<circle cx="{polar_xy(160,160,152*r,a)[0]:.1f}" cy="{polar_xy(160,160,152*r,a)[1]:.1f}" r="4" fill="#e9a820"/>' for r, a in [(0.62, 40), (0.35, 200), (0.78, 290), (0.48, 135)])
    sweep = []
    for i in range(14):
        s0, s1 = polar_xy(160, 160, 152, 90 + i * 4), polar_xy(160, 160, 152, 94 + i * 4)
        sweep.append(f'<path d="M160 160 L{s0[0]:.2f} {s0[1]:.2f} A152 152 0 0 0 {s1[0]:.2f} {s1[1]:.2f} Z" fill="#31c3cf" fill-opacity="{0.48*(1-i/14):.3f}"/>')
    circles = "".join(f'<circle cx="160" cy="160" r="{r}" fill="none" stroke="#2f5a60" stroke-width="1"/>' for r in [152, 118, 84, 50, 16])
    return f"""
    <div class="kr-header">
      <div style="flex:1; min-width:260px;">
        <div style="font-size:12px; color:#A78BFA; font-weight:700;">تطوير الفلكي استرو رادار · معادلات باي π المحدثة V2 · نظام كل برج بيت · نسخة ستريملايت</div>
        <h1>رادار كايبر التنبؤي المطور V2 - دقة {OVERALL_ACCURACY}</h1>
        <p style="font-size:14px; color:#CBD5E1; margin:0; max-width:760px; line-height:1.7;">
          دمج محرك نظرية زحل-نبتون-هوميا-إيريس (إيريس={ERIS_CYC} · هوميا={HAUMEA_CYC} · نبتون={NEPTUNE_CYC} · زحل={SATURN_CYC} · ε={EPS_THRESH:.2f}) مع الاتجاهات الأولية والأقواس الشمسية والتقدمية الثانوية والانتهاء السنوي والعبور والعودة الشمسية بهامش مجال التأثير (±1 سنة).
        </p>
        <div style="margin-top:12px; font-size:13px; color:#F5B942; font-weight:700;">
          الدقة التنبؤية الموثقة V2 (±1 سنة): الأفراد {ENTITY_ACCURACY["individual"]} · الدول {ENTITY_ACCURACY["country"]} · الشركات {ENTITY_ACCURACY["company"]}
        </div>
      </div>
      <div style="flex-shrink:0;">
        <svg viewBox="0 0 320 320" width="185" height="185" role="img" aria-label="قرص رادار كايبر">
          {circles}
          <line x1="8" y1="160" x2="312" y2="160" stroke="#2f5a60" stroke-width="1"/>
          <line x1="160" y1="8" x2="160" y2="312" stroke="#2f5a60" stroke-width="1"/>
          {"".join(ticks)}{"".join(glyphs)}{dots}
          <g class="radar-sweep">{"".join(sweep)}<line x1="160" y1="160" x2="160" y2="8" stroke="#8ff0f5" stroke-width="2"/></g>
        </svg>
      </div>
    </div>
    """


def build_zodiac_wheel_svg(row: dict) -> str:
    asc = row["six_charts"]["solar_return"]["solar_asc_deg"]
    pt = lambda r, deg: (220 + r * math.cos(deg * math.pi / 180.0), 220 + r * math.sin(deg * math.pi / 180.0))
    items = sorted(
        [{"pr": p, "raw": norm360(p["longitude"] - asc), "shown": norm360(p["longitude"] - asc)}
         for p in row["six_charts"]["solar_return"]["planet_rows"]],
        key=lambda x: x["raw"],
    )
    for _ in range(6):
        for i in range(1, len(items)):
            if items[i]["shown"] - items[i - 1]["shown"] < 13:
                items[i]["shown"] = items[i - 1]["shown"] + 13

    sectors = []
    for i in range(12):
        a = 180 - i * 30
        p1, p2 = pt(112, a), pt(205, a)
        pl = pt(188.5, 180 - (i * 30 + 15 - asc))
        hnum = (i - int(asc // 30) + 12) % 12 + 1
        ph = pt(96, 180 - (i * 30 + 15 - asc))
        sectors.append(
            f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="#c5d2cc" stroke-width="1"/>'
            f'<text x="{pl[0]:.1f}" y="{pl[1]+5:.1f}" text-anchor="middle" fill="#0d2b31" font-size="16">{ZODIAC_GLYPHS[i]}\uFE0E</text>'
            f'<text x="{ph[0]:.1f}" y="{ph[1]+4:.1f}" text-anchor="middle" fill="#4a6168" font-size="11" font-weight="700">{hnum}</text>'
        )

    planets_svg = []
    for it in items:
        pr, ra, sa = it["pr"], it["raw"], it["shown"]
        p1, p2 = pt(112, 180 - ra), pt(120, 180 - ra)
        pg, pd_xy = pt(141, 180 - sa), pt(159, 180 - sa)
        col = "#7b2d5f" if pr["is_retrograde"] else "#4a6168"
        r_mark = "R" if pr["is_retrograde"] else ""
        planets_svg.append(
            f'<line x1="{p1[0]:.1f}" y1="{p1[1]:.1f}" x2="{p2[0]:.1f}" y2="{p2[1]:.1f}" stroke="#0b5d66" stroke-width="1.4"/>'
            f'<text x="{pg[0]:.1f}" y="{pg[1]+5:.1f}" text-anchor="middle" fill="#0b5d66" font-size="16" font-weight="700">{BODY_GLYPHS[pr["code"]]}\uFE0E</text>'
            f'<text x="{pd_xy[0]:.1f}" y="{pd_xy[1]+3:.1f}" text-anchor="middle" fill="{col}" font-size="9.5" font-weight="700">{int(pr["deg_in_sign"])}°{r_mark}</text>'
        )

    ty = row["target_year"]
    return f"""
    <div dir="ltr" style="text-align:center;">
      <svg viewBox="0 0 440 440" style="width:100%; max-width:380px; height:auto; background:#fafcfa; border:1px solid #c5d2cc; border-radius:10px;" role="img">
        <circle cx="220" cy="220" r="205" fill="#fafcfa" stroke="#0d2b31" stroke-width="1.8"/>
        <circle cx="220" cy="220" r="172" fill="none" stroke="#0d2b31" stroke-width="1.2"/>
        <circle cx="220" cy="220" r="112" fill="#ffffff" stroke="#0d2b31" stroke-width="1.4"/>
        {"".join(sectors)}
        <line x1="108" y1="220" x2="15" y2="220" stroke="#e9a820" stroke-width="3.5"/>
        {"".join(planets_svg)}
        <text x="220" y="206" text-anchor="middle" fill="#0d2b31" font-size="12" font-weight="800">{html.escape(row["entity_name"])}</text>
        <text x="220" y="226" text-anchor="middle" fill="#8a5d00" font-size="12" font-weight="800">{ty-1}–{ty+1} (عمر {row["age"]})</text>
        <text x="220" y="244" text-anchor="middle" fill="#0b5d66" font-size="11" font-weight="700">{row["six_charts"]["mean_percent"]:.1f}% رنين الخرائط الست</text>
      </svg>
    </div>
    """


def build_curve_figure(all_years: list[dict], selected_age: int) -> go.Figure:
    ages = [r["age"] for r in all_years]
    years = [r["target_year"] for r in all_years]
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=ages, y=[r["hybrid_dev"] for r in all_years], mode="lines", name="الانحراف الهجين V2", line=dict(color="#22D3EE", width=2.4), customdata=years, hovertemplate="عمر %{x} (%{customdata})<br>هجيني V2: %{y:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=ages, y=[r["true_phase_dev"] for r in all_years], mode="lines", name="الطور الحقيقي", line=dict(color="#A855F7", width=1.8, dash="dash"), hovertemplate="طور حقيقي: %{y:.3f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=ages, y=[r["six_charts"]["mean_percent"] / 100.0 for r in all_years], mode="lines", name="متوسط الخرائط الست (نسبة)", line=dict(color="#F5B942", width=2.0), hovertemplate="سداسي: %{y:.3f}<extra></extra>"))
    fig.add_hline(y=EPS_THRESH, line_dash="dot", line_color="#94A3B8", annotation_text=f"تسامح ε = {EPS_THRESH:.2f}", annotation_position="top left")
    fig.add_hline(y=V2_HYBRID_THRESH, line_dash="dash", line_color="#34D399", annotation_text=f"عتبة V2 الهجينة = {V2_HYBRID_THRESH:.3f}", annotation_position="bottom left")
    fig.add_vline(x=selected_age, line_dash="dot", line_color="#FDE047")
    fig.update_layout(
        height=370,
        margin=dict(l=20, r=20, t=40, b=30),
        paper_bgcolor="#10121D",
        plot_bgcolor="#0B0D16",
        font=dict(color="#E2E8F0", family="Cairo"),
        yaxis=dict(range=[0, 1.02], title="القيمة", gridcolor="rgba(255,255,255,0.06)"),
        xaxis=dict(title="العمر (سنة)", gridcolor="rgba(255,255,255,0.06)"),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1),
    )
    return fig


def export_html_report(run: dict, rows: list[dict]) -> str:
    ent_lbl = ENTITY_LABELS[run["entity_type"]]
    acc = ENTITY_ACCURACY.get(run["entity_type"], OVERALL_ACCURACY)
    trs = []
    for o in rows:
        y = o["target_year"]
        eval_html = "".join(f'<div><b>{html.escape(r["category"])} ({html.escape(r["rating"])}):</b> {html.escape(r["summary"])}</div>' for r in o["evaluations"])
        adv_html = "".join(f"<li>{html.escape(x)}</li>" for x in o["advice_list"])
        wrn_html = "".join(f"<li>{html.escape(x)}</li>" for x in o["warnings_list"])
        trs.append(f"""
        <tr>
          <td class="num">{o["serial"]}</td>
          <td><b>{html.escape(o["entity_name"])}</b></td>
          <td class="num">{html.escape(o["birth_date_str"])}<br><small>عمر {o["age"]}</small></td>
          <td class="impact"><div>قبل الحدث: <b>{y-1}</b></div><div class="impact-core">سنة الحدث: <b>{y}</b></div><div>بعد الحدث: <b>{y+1}</b></div></td>
          <td><span style="color:{o["status_color"]};font-weight:800;">{html.escape(o["radar_primary"])}</span><br><small>{html.escape(o["radar_sub"])}</small><br><small>السداسي: {o["six_charts"]["mean_percent"]:.1f}%</small></td>
          <td>{eval_html}</td>
          <td>{html.escape(o["transit_details"])}</td>
          <td><ul>{adv_html}</ul></td>
          <td><ul>{wrn_html}</ul></td>
        </tr>""")
    return f"""<!doctype html>
<html lang="ar" dir="rtl"><head><meta charset="utf-8">
<title>رادار كايبر التنبؤي المطور V2 - {html.escape(run["entity_name"])}</title>
<style>
@page {{ size: A4 landscape; margin: 10mm; }}
body {{ font-family: "Segoe UI", Tahoma, sans-serif; background: #edf1ee; color: #0d2b31; margin: 0; padding: 20px; line-height: 1.65; }}
.paper {{ background: #fafcfa; padding: 24px; border-radius: 10px; border: 1px solid #c5d2cc; }}
.meta-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 10px; background: #edf1ee; border: 1px solid #c5d2cc; padding: 12px; border-radius: 8px; font-size: 13px; margin-bottom: 18px; }}
table {{ width: 100%; border-collapse: collapse; font-size: 11.5px; background: #fff; }}
th {{ background: #0d2b31; color: #eaf3f1; padding: 8px 6px; text-align: right; border: 1px solid #2f5a60; }}
td {{ padding: 7px 6px; border: 1px solid #c5d2cc; vertical-align: top; }}
tr:nth-child(even) td {{ background: #f6faf8; }}
td ul {{ margin: 0; padding-right: 16px; }}
.num {{ font-family: monospace; direction: ltr; text-align: right; }}
.impact {{ white-space: nowrap; font-size: 11px; }} .impact-core {{ color: #8a5d00; font-weight: 800; }}
</style></head><body><div class="paper">
<h1>رادار كايبر التنبؤي المطور V2 - دقة {OVERALL_ACCURACY} | التقرير الاستشاري الموحد ({html.escape(ent_lbl)})</h1>
<div class="meta-grid">
  <div><b>الاسم:</b> {html.escape(run["entity_name"])}</div>
  <div><b>تاريخ الميلاد / التأسيس:</b> {html.escape(run["birth_date_str"])}</div>
  <div><b>الموقع:</b> {html.escape(run["city_label"])} ({run["lat"]:.2f}°, {run["lon"]:.2f}°)</div>
  <div><b>الطالع الشمسي:</b> {html.escape(run["natal"]["sun_sign_name"])}</div>
  <div><b>مدى المسح:</b> حتى {run["max_age"]} سنة</div>
  <div><b>السنوات النشطة:</b> {len(run["active_years"])} سنة</div>
  <div><b>الدقة الموثقة V2 (±1 سنة):</b> {acc} (الأفراد {ENTITY_ACCURACY["individual"]} · الدول {ENTITY_ACCURACY["country"]} · الشركات {ENTITY_ACCURACY["company"]})</div>
  <div><b>ثوابت π المحدثة V2:</b> هوميا {HAUMEA_CYC} · إيريس {ERIS_CYC} · نبتون {NEPTUNE_CYC} · زحل {SATURN_CYC} · ε={EPS_THRESH:.2f} · عتبة V2={V2_HYBRID_THRESH:.3f}</div>
</div>
<table><thead><tr><th>#</th><th>الاسم</th><th>تاريخ الميلاد / التأسيس</th><th>مجال التأثير</th><th>حالة الرادار</th><th>التقييم العام للسنة</th><th>تفاصيل العبور</th><th>أهم النصائح</th><th>أهم التحذيرات</th></tr></thead>
<tbody>{"".join(trs)}</tbody></table></div></body></html>"""


def export_csv_bytes(rows: list[dict]) -> bytes:
    buf = io.StringIO()
    writer = csv.writer(buf)
    writer.writerow(["#", "الاسم", "تاريخ الميلاد / التأسيس", "العمر", "مجال التأثير", "حالة الرادار", "متوسط الخرائط الست (%)", "التقييم العام للسنة", "تفاصيل العبور", "أهم النصائح", "أهم التحذيرات"])
    for r in rows:
        y = r["target_year"]
        writer.writerow([
            r["serial"], r["entity_name"], r["birth_date_str"], r["age"],
            f"قبل الحدث: {y-1} | سنة الحدث: {y} | بعد الحدث: {y+1}",
            f"{r['radar_primary']} ({r['radar_sub']})",
            f"{r['six_charts']['mean_percent']:.1f}",
            " | ".join(f"{e['category']} ({e['rating']}): {e['summary']}" for e in r["evaluations"]),
            r["transit_details"],
            " • ".join(r["advice_list"][:2]),
            " • ".join(r["warnings_list"][:2]),
        ])
    return ("\ufeff" + buf.getvalue()).encode("utf-8")


# ==================== واجهة المستخدم التفاعلية ====================
def main() -> None:
    st.html(build_header_html())

    countries = load_countries()
    sorted_codes = sorted(countries.keys(), key=lambda c: (0 if c == "SY" else 1, countries[c].get("name", c)))

    with st.sidebar:
        st.subheader("معاملات المسح الفلكي")
        st.caption("تعمل الحسابات مباشرة باستخدام قاعدة بيانات GeoNames الجغرافية.")

        ent_options = {"individual": "فرد (84 سنة)", "country": "دولة (120 سنة)", "company": "شركة (120 سنة)"}
        entity_type = st.radio("نوع الكيان والمدى الزمني", options=list(ent_options.keys()), format_func=lambda k: ent_options[k], horizontal=True)

        name_lbl = "اسم الفرد" if entity_type == "individual" else ("اسم الدولة" if entity_type == "country" else "اسم الشركة / المؤسسة")
        date_lbl = "تاريخ الميلاد (ميلادي)" if entity_type == "individual" else "تاريخ التأسيس / الاستقلال"

        entity_name = st.text_input(name_lbl, value="دراسة حالة استشارية")
        birth_date = st.date_input(date_lbl, value=date(1981, 4, 17), min_value=date(1800, 1, 1), max_value=date(2035, 12, 31))

        st.divider()
        default_c_idx = sorted_codes.index("SY") if "SY" in sorted_codes else 0
        country_code = st.selectbox("الدولة (GeoNames)", options=sorted_codes, index=default_c_idx, format_func=lambda c: f"{countries[c].get('name', c)} ({c})")

        cities = get_cities_by_country(country_code)
        if cities:
            city = st.selectbox("المدينة (مرتبة حسب الكثافة السكانية)", options=cities, format_func=lambda c: f"{c.name} ({c.population:,})")
            tz_name = get_timezone_for_city(city) or "UTC"
            city_label = f"{city.name} ({country_code})"
            lat, lon = city.latitude, city.longitude
        else:
            st.warning("لا توجد مدن بتعداد ≥ 15,000 لهذه الدولة في قاعدة GeoNames؛ سيتم استخدام خط طول وعرض افتراضي (0°, 0°).")
            city_label, lat, lon, tz_name = f"{countries[country_code].get('name', country_code)} ({country_code})", 0.0, 0.0, "UTC"

        st.info(f"📍 الإحداثيات: `{lat:.3f}°, {lon:.3f}°` | المنطقة الزمنية: `{tz_name}`")
        run_clicked = st.button("▶ تشغيل رادار كايبر", type="primary", width="stretch")

    if "radar_params" not in st.session_state:
        st.session_state["radar_params"] = {
            "name": entity_name.strip() or "دراسة حالة استشارية",
            "entity_type": entity_type, "birth_y": birth_date.year, "birth_m": birth_date.month, "birth_d": birth_date.day,
            "city_label": city_label, "lat": lat, "lon": lon, "tz_name": tz_name,
        }

    if run_clicked:
        if not entity_name.strip():
            st.sidebar.error("يرجى إدخال الاسم قبل تشغيل الرادار.")
        else:
            st.session_state["radar_params"] = {
                "name": entity_name.strip(), "entity_type": entity_type,
                "birth_y": birth_date.year, "birth_m": birth_date.month, "birth_d": birth_date.day,
                "city_label": city_label, "lat": lat, "lon": lon, "tz_name": tz_name,
            }

    p = st.session_state["radar_params"]
    with st.spinner("جاري مسح الدورات المدارية والخرائط الست..."):
        run = run_kuiper_radar(**p)

    peak_row = max(run["active_years"], key=lambda r: r["six_charts"]["mean_percent"]) if run["active_years"] else None
    peak_win = f"{peak_row['target_year']-1}–{peak_row['target_year']+1}" if peak_row else "—"
    peak_sub = f"متوسط الخرائط الست: {peak_row['six_charts']['mean_percent']:.1f}%" if peak_row else "—"

    st.html(f"""
    <div class="kr-kpi-grid">
      <div class="kr-kpi">
        <div class="kr-kpi-label">الطالع الشمسي (كل برج بيت)</div>
        <div class="kr-kpi-val" style="color:#F5B942;">{html.escape(run["natal"]["sun_sign_name"])}</div>
        <div class="kr-kpi-sub">{html.escape(run["birth_date_str"])} · {html.escape(run["city_label"])}</div>
      </div>
      <div class="kr-kpi">
        <div class="kr-kpi-label">نطاق البحث السنوي</div>
        <div class="kr-kpi-val">{run["max_age"]} سنة</div>
        <div class="kr-kpi-sub" style="color:#34D399;font-weight:700;">دقة V2 الموثقة: {ENTITY_ACCURACY[run["entity_type"]]}</div>
      </div>
      <div class="kr-kpi">
        <div class="kr-kpi-label">السنوات النشطة بالرادار</div>
        <div class="kr-kpi-val" style="color:#38BDF8;">{len(run["active_years"])} سنة</div>
        <div class="kr-kpi-sub">من أصل {len(run["all_years"])} سنة مدروسة</div>
      </div>
      <div class="kr-kpi">
        <div class="kr-kpi-label">ذروة مجال التأثير (±1 سنة)</div>
        <div class="kr-kpi-val">{peak_win}</div>
        <div class="kr-kpi-sub" style="color:#22D3EE;font-weight:700;">{peak_sub}</div>
      </div>
    </div>
    """)

    c1, c2 = st.columns([2, 1])
    with c1:
        filter_opts = {
            "active": "السنوات النشطة بالرادار", "four_axis": "توافق رباعي المحاور",
            "phase": "رنين طوري-توافقي", "critical": "سنة حرجة ثلاثية",
            "all": f"كامل السجل (1–{run['max_age']})",
        }
        filter_mode = st.selectbox("تصفية مصفوفة السنوات:", options=list(filter_opts.keys()), format_func=lambda k: filter_opts[k])
    with c2:
        search_q = st.text_input("بحث بالسنة أو العبور:", placeholder="مثال: 2026 أو زحل...")

    rows = run["active_years"]
    if filter_mode == "all":
        rows = run["all_years"]
    elif filter_mode == "four_axis":
        rows = [r for r in run["active_years"] if r["status"] in FOUR_AXIS_SET]
    elif filter_mode == "phase":
        rows = [r for r in run["active_years"] if r["status"] == ST_PHASE]
    elif filter_mode == "critical":
        rows = [r for r in run["active_years"] if r["status"] == ST_CRIT]

    q = search_q.strip().lower()
    if q:
        rows = [
            r for r in rows
            if q in str(r["target_year"]) or q in str(r["target_year"] - 1) or q in str(r["target_year"] + 1)
            or q in str(r["age"]) or q in r["radar_primary"].lower()
            or q in r["transit_details"].lower() or q in r["overall_summary"].lower()
        ]

    st.subheader(f"مصفوفة التوقعات السنوية الشاملة ({len(rows)} سنة)")
    if not rows:
        st.info("لا توجد سنوات مطابقة لمعايير التصفية أو البحث الحالية.")
        inspect_pool = run["all_years"]
    else:
        inspect_pool = rows
        df_matrix = pd.DataFrame([{
            "#": r["serial"],
            "الاسم": r["entity_name"],
            "العمر": r["age"],
            "مجال التأثير (±1 سنة)": f"{r['target_year']-1} | {r['target_year']} | {r['target_year']+1}",
            "حالة الرادار": f"{r['radar_primary']} ({r['radar_sub']})",
            "السداسي %": round(r["six_charts"]["mean_percent"], 1),
            "التقييم العام للسنة": " | ".join(f"{e['category']} ({e['rating']})" for e in r["evaluations"]),
            "تفاصيل العبور": r["transit_details"],
            "أهم النصائح": " • ".join(r["advice_list"][:2]),
            "أهم التحذيرات": " • ".join(r["warnings_list"][:2]),
        } for r in rows])
        sel_evt = st.dataframe(df_matrix, width="stretch", hide_index=True, on_select="rerun", selection_mode="single-row", height=380)
        if sel_evt and sel_evt.selection and sel_evt.selection.rows:
            st.session_state["selected_age"] = rows[sel_evt.selection.rows[0]]["age"]

    valid_ages = [r["age"] for r in inspect_pool]
    if st.session_state.get("selected_age") not in valid_ages:
        st.session_state["selected_age"] = valid_ages[0]

    st.divider()
    chosen_age = st.selectbox(
        "اختر سنة للفحص التفصيلي التفاعلي:",
        options=valid_ages,
        index=valid_ages.index(st.session_state["selected_age"]),
        format_func=lambda a: next(
            f"مجال التأثير: {r['target_year']-1} · {r['target_year']} · {r['target_year']+1} (عمر {r['age']}) — {r['radar_primary']}"
            for r in inspect_pool if r["age"] == a
        ),
    )
    st.session_state["selected_age"] = chosen_age
    selected_row = next(r for r in inspect_pool if r["age"] == chosen_age)

    st.markdown(f"### الفحص التفصيلي — مجال التأثير `{selected_row['target_year']-1}–{selected_row['target_year']+1}` (عمر {selected_row['age']} · {selected_row['radar_primary']})")
    tab1, tab2, tab3, tab4 = st.tabs(["الخريطة والتقييم العام", "تحليل الخرائط الست والبيوت", "منحنى الرادار والطور الكبلري", "التقرير النهائي القابل للطباعة"])

    with tab1:
        col_w, col_e = st.columns([5, 7])
        with col_w:
            st.html(build_zodiac_wheel_svg(selected_row))
            st.caption(f"طالع العودة: {selected_row['six_charts']['solar_return']['solar_asc_sign']} | رب السنة: {selected_row['six_charts']['lord_of_year_ar']} · برج الانتهاء: {selected_row['six_charts']['profection_sign_name']}")
        with col_e:
            ec1, ec2 = st.columns(2)
            for idx, ev in enumerate(selected_row["evaluations"]):
                with (ec1 if idx % 2 == 0 else ec2):
                    st.html(f"""
                    <div class="kr-card">
                      <div style="display:flex;justify-content:space-between;font-weight:800;font-size:13px;margin-bottom:4px;">
                        <span style="color:#F8FAFC;">{html.escape(ev['category'])}</span><span style="color:#F5B942;">{html.escape(ev['rating'])}</span>
                      </div>
                      <div style="font-size:12.5px;color:#CBD5E1;">{html.escape(ev['summary'])}</div>
                      <div style="font-size:11px;color:#94A3B8;margin-top:6px;">فترة التفعيل: {html.escape(ev['period'])}</div>
                    </div>""")
        st.html(f'<div class="kr-transit-box"><b style="color:#22D3EE;">تفاصيل العبور:</b> {html.escape(selected_row["transit_details"])}</div>')
        ac1, ac2 = st.columns(2)
        with ac1:
            st.html('<div class="kr-advice"><b style="color:#34D399;">أهم النصائح</b><ul style="margin:6px 0 0;padding-right:18px;font-size:13px;">' + "".join(f"<li>{html.escape(x)}</li>" for x in selected_row["advice_list"]) + "</ul></div>")
        with ac2:
            st.html('<div class="kr-warning"><b style="color:#FB7185;">أهم التحذيرات</b><ul style="margin:6px 0 0;padding-right:18px;font-size:13px;">' + "".join(f"<li>{html.escape(x)}</li>" for x in selected_row["warnings_list"]) + "</ul></div>")

    with tab2:
        tc_cols = st.columns(3)
        for idx, tc in enumerate(TECH_CODES):
            pct = selected_row["six_charts"]["tech_percents"][tc]
            with tc_cols[idx % 3]:
                st.markdown(f"**{TECH_NAMES[tc]}** — `{pct:.1f}%`")
                st.progress(min(100, int(round(pct))))
        hc1, hc2 = st.columns(2)
        with hc1:
            st.markdown("**أقوى اتصالات الخرائط الست (أعلى 25 اتصالاً)**")
            df_hits = pd.DataFrame([{
                "الخريطة": h["tech_code"], "الدليل": h["directed_factor"],
                "الزاوية": f"{h['aspect_name']} ({h['aspect_deg']}°)",
                "النقطة الأصلية": h["natal_target"], "الفارق": f"{h['orb_arc_min']:.1f}′",
            } for h in selected_row["six_charts"]["hits"][:25]])
            st.dataframe(df_hits, width="stretch", hide_index=True, height=320)
        with hc2:
            st.markdown("**مواقع الكواكب في العودة الشمسية (كل برج بيت)**")
            df_pl = pd.DataFrame([{
                "الكوكب": pr["name_ar"], "الموقع": format_lon(pr["longitude"]),
                "البيت": f"البيت {pr['house']}", "الحركة": "متراجع" if pr["is_retrograde"] else "مباشر",
            } for pr in selected_row["six_charts"]["solar_return"]["planet_rows"]])
            st.dataframe(df_pl, width="stretch", hide_index=True, height=320)
        st.markdown("**تقييم البيوت الاثني عشر ونوافذ التفعيل الشهرية**")
        df_hs = pd.DataFrame([{
            "البيت": f"البيت {h['house']}", "الدلالة": h["meaning"],
            "الكواكب": "، ".join(h["planets"]) if h["planets"] else "—",
            "التقييم": h["status"], "النافذة الشهرية": h["month_window"],
        } for h in selected_row["house_evaluations"]])
        st.dataframe(df_hs, width="stretch", hide_index=True)

    with tab3:
        st.plotly_chart(build_curve_figure(run["all_years"], selected_row["age"]), width="stretch")
        mc1, mc2, mc3, mc4 = st.columns(4)
        mc1.metric("اقتران الطور الحقيقي", selected_row["phase_label"], f"جرم {selected_row['phase_orb_deg']:.2f}°")
        mc2.metric("الانحراف الهجيني V2", f"{selected_row['hybrid_dev']:.3f}", f"عتبة {V2_HYBRID_THRESH:.3f}")
        mc3.metric("إزاحة هوميا الكبلرية", f"{selected_row['haumea_kepler_shift']:.2f}°")
        mc4.metric("إزاحة إيريس الكبلرية", f"{selected_row['eris_kepler_shift']:.2f}°")

    with tab4:
        st.markdown("تصدير التقرير الاستشاري الموحد أو مصفوفة النتائج:")
        dl1, dl2 = st.columns(2)
        with dl1:
            st.download_button(
                "📄 تنزيل التقرير النهائي القابل للطباعة (HTML / PDF)",
                data=export_html_report(run, inspect_pool).encode("utf-8"),
                file_name=f"KuiperRadar_{run['entity_name']}.html",
                mime="text/html",
                width="stretch",
            )
        with dl2:
            st.download_button(
                "⬇ تنزيل مصفوفة النتائج (CSV)",
                data=export_csv_bytes(inspect_pool),
                file_name=f"KuiperRadar_Matrix_{run['entity_name']}.csv",
                mime="text/csv",
                width="stretch",
            )


if __name__ == "__main__":
    main()
