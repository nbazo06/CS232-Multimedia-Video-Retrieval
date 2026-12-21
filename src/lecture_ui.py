"""Presentation helpers for the lecture library and search results."""
from base64 import b64encode
from functools import lru_cache
from html import escape
from math import sin, cos, pi
import re

import streamlit as st
from demo_backend import project_path, timestamp

PALETTES = [
    ("4130ac", "9675ff", "bdfffa"), ("075569", "1eb4a7", "bcffdf"),
    ("9b401a", "ff9954", "fff5a3"), ("154394", "528cff", "a3f6ff"),
    ("802060", "e968a4", "ffd9a9"), ("214886", "1da7c7", "acfffd"),
    ("105a49", "40b78b", "deffad"), ("40218e", "9864e3", "ffcaec"),
]


def short_title(title):
    if "|" in title:
        return re.sub(r"^[\d.]+\s+", "", title.split("|")[1].strip())
    if title.startswith("TỔNG QUAN VỀ MULTIMEDIA"):
        return "Tổng quan về Multimedia"
    return title


@lru_cache(maxsize=16)
def cover(index):
    """Draw a small topic illustration in a 320 x 132 viewBox."""
    dark, light, accent = PALETTES[index % len(PALETTES)]
    ink = "#" + accent
    parts = []

    def line(points, color="white", w=1.6, opacity=1):
        coords = " ".join(f"{x:.1f},{y:.1f}" for x, y in points)
        parts.append(f'<polyline points="{coords}" fill="none" stroke="{color}" stroke-width="{w}" opacity="{opacity}"/>')

    def dot(x, y, r=4, color="white"):
        parts.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r}" fill="{color}"/>')

    if index == 0:
        for j in range(21):
            line([(x, 64 + (j-10)*2 + 32*sin(x/37+j/11)*cos(x/62+j/15))
                  for x in range(-5, 328, 3)], ink, 1, .65)
        for j in range(29):
            h = 4 + 37 * abs(sin(j*.49)*sin(pi*j/28))
            line([(76+6*j, 64-h), (76+6*j, 64+h)], "white", 3.3)
    elif index == 1:
        layers = [[(84+i*52, 64+(j-(n-1)/2)*25) for j in range(n)]
                  for i,n in enumerate([3,5,4,2])]
        for left,right in zip(layers,layers[1:]):
            for x in left:
                for y in right:
                    line([x,y], ink, 1, .6)
        for i,layer in enumerate(layers):
            for x,y in layer:
                dot(x,y,5.4,ink if i%2 else "white")
    elif index == 2:
        for i in range(6):
            for j in range(6):
                dot(65+10*i+6*sin(i+j), 29+j*14+6*cos(4*i+j), 2.7, ink if i%2 else "white")
                dot(204+10*i, 39+j*10, 3, ink if j%2 else "white")
        for i in range(5):
            line([(128,32+i*16),(153,49+i*8),(171,49+i*8),(192,39+i*13)], "white", 1.5,.8)
    elif index == 3:
        line([(72,18),(72,108),(250,108)],ink,1.4,.75)
        for j in range(32):
            x=83+j*5
            y=94-2.15*j+14*sin(5*j)+7*cos(1.4*j)
            dot(x,y,3.4,ink)
        line([(74,98),(251,21)],"white",3)
    elif index in (4,5):
        for i,(cx,cy,c) in enumerate([(108,47,ink),(210,45,"white"),(157,92,"#ffee93")]):
            for j in range(18):
                radius=6+j*1.6
                dot(cx+radius*cos(j*2.4),cy+.72*radius*sin(j*2.4),3.2,c)
            if index==4:
                line([(cx-5,cy),(cx+5,cy)],"white",3)
                line([(cx,cy-5),(cx,cy+5)],"white",3)
            else:
                line([(158,57),(cx,cy)],"white",1.3,.85)
        if index==5:
            parts.append('<circle cx="158" cy="57" r="42" stroke="white" fill="none" stroke-dasharray="4 4"/>')
            dot(158,57,6)
    elif index == 6:
        for level,n in enumerate([1,2,4,8]):
            for i in range(n):
                x,y=160+(i-(n-1)/2)*200/n,22+level*27
                if n>1:
                    px=160+(i//2-(n/2-1)/2)*400/n
                    line([(px,y-27),(px,y-14),(x,y-14),(x,y)],ink,2)
                dot(x,y,5 if n==8 else 7,ink if level%2 else "white")
    else:
        for j in range(2):
            for i in range(25):
                x=106+110*j+38*cos(i*2.4)
                y=49+33*j+24*sin(i*3.7)
                if (x+.65*(y-65)-160)*(2*j-1)>27:
                    dot(x,y,3.8,ink if j else "white")
        for j in [-26,0,26]:
            line([(125+j,120),(195+j,10)],"white",1.3 if j else 3,.55 if j else 1)
    svg=f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 320 132">
    <defs><linearGradient id="g" x2="1" y2=".6"><stop stop-color="#{dark}"/><stop offset="1" stop-color="#{light}"/></linearGradient>
    <pattern id="d" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="2" cy="2" r=".9" fill="white" opacity=".24"/></pattern></defs>
    <path fill="url(#g)" d="M0 0h320v132H0z"/><path fill="url(#d)" d="M0 0h320v132H0z"/>
    <g stroke-linecap="round">{''.join(parts)}</g></svg>"""
    return "data:image/svg+xml;base64,"+b64encode(svg.encode()).decode()


@st.dialog("Xem bài giảng", width="large")
def watch(item):
    st.write(item["title"])
    try:
        st.video(str(project_path(item["video_path"])))
    except (OSError, ValueError) as error:
        st.error(f"Không mở được video. {error}")


def library(metadata, ids):
    st.html(f'<div class="section"><strong>Thư viện bài giảng</strong><span>{len(ids)} video</span></div>')
    for start in range(0,len(ids),4):
        with st.container(key=f"grid_{start}"):
            for col,vid in zip(st.columns(4),ids[start:start+4]):
                item=metadata[vid]
                title=short_title(item["title"])
                with col, st.container(key=f"tile_{vid}"):
                    st.html(f"""<div class="art"><img alt="" src="{cover(int(vid[1:])-1 if vid[1:].isdigit() else 0)}">
                    <span class="play">▶</span><time>{timestamp(item['duration_seconds'])}</time></div>
                    <div class="lesson" title="{escape(item['title'])}"><em>{escape(vid.upper())}</em>{escape(title)}</div>""")
                    if st.button(f"Xem {title}",key=f"open_{vid}",width="stretch"):
                        watch(item)
