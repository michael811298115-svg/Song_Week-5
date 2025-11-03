# -*- coding: utf-8 -*-
# Week5 — CSV Palette Manager + Interactive Poster (Streamlit Edition)
# Converted from the original notebook/widgets version to Streamlit.
# Core ideas preserved: CSV palette CRUD + palette-driven generative poster.
#
# How to run:
#   pip install streamlit numpy matplotlib pandas
#   streamlit run week5_streamlit_app.py

import os
import io
import math
import random
from typing import List, Tuple

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import hsv_to_rgb
import streamlit as st

PALETTE_FILE = "palette.csv"


# -----------------------------
# Blob function (same logic as original)
# -----------------------------
def blob(center=(0.5, 0.5), r=0.3, points=200, wobble=0.15):
    angles = np.linspace(0, 2 * math.pi, points, endpoint=False)
    radii = r * (1 + wobble * (np.random.rand(points) - 0.5))
    x = center[0] + radii * np.cos(angles)
    y = center[1] + radii * np.sin(angles)
    return x, y


# -----------------------------
# CSV Palette Helpers (CRUD)
# -----------------------------
def _init_palette_csv_if_missing():
    if not os.path.exists(PALETTE_FILE):
        df_init = pd.DataFrame(
            [
                {"name": "sky", "r": 0.4, "g": 0.7, "b": 1.0},
                {"name": "sun", "r": 1.0, "g": 0.8, "b": 0.2},
                {"name": "forest", "r": 0.2, "g": 0.6, "b": 0.3},
            ]
        )
        df_init.to_csv(PALETTE_FILE, index=False)


def read_palette_df() -> pd.DataFrame:
    _init_palette_csv_if_missing()
    return pd.read_csv(PALETTE_FILE)


def write_palette_df(df: pd.DataFrame):
    # basic validation and clamping
    df = df.copy()
    if "name" not in df.columns:
        df["name"] = [f"color_{i+1}" for i in range(len(df))]
    for ch in ["r", "g", "b"]:
        if ch not in df.columns:
            df[ch] = 0.5
        df[ch] = pd.to_numeric(df[ch], errors="coerce").fillna(0.5).clip(0.0, 1.0)
    df["name"] = df["name"].astype(str)
    df = df[["name", "r", "g", "b"]]
    df.to_csv(PALETTE_FILE, index=False)


def add_color(name: str, r: float, g: float, b: float):
    df = read_palette_df()
    new_row = pd.DataFrame([{"name": name, "r": r, "g": g, "b": b}])
    write_palette_df(pd.concat([df, new_row], ignore_index=True))


def update_color(name: str, r=None, g=None, b=None):
    df = read_palette_df()
    if name in df["name"].values:
        idx = df.index[df["name"] == name][0]
        if r is not None:
            df.at[idx, "r"] = r
        if g is not None:
            df.at[idx, "g"] = g
        if b is not None:
            df.at[idx, "b"] = b
        write_palette_df(df)


def delete_color(name: str):
    df = read_palette_df()
    df = df[df["name"] != name]
    write_palette_df(df)


def load_csv_palette() -> List[Tuple[float, float, float]]:
    df = read_palette_df()
    return [(float(row.r), float(row.g), float(row.b)) for row in df.itertuples()]


# -----------------------------
# Procedural palettes (pastel / vivid / mono / random)
# -----------------------------
def make_palette(k=6, mode="pastel", base_h=0.60):
    cols = []
    if mode == "csv":
        return load_csv_palette()

    for _ in range(k):
        if mode == "pastel":
            h = random.random()
            s = random.uniform(0.15, 0.35)
            v = random.uniform(0.9, 1.0)
        elif mode == "vivid":
            h = random.random()
            s = random.uniform(0.8, 1.0)
            v = random.uniform(0.8, 1.0)
        elif mode == "mono":
            h = base_h
            s = random.uniform(0.2, 0.6)
            v = random.uniform(0.5, 1.0)
        else:  # random
            h = random.random()
            s = random.uniform(0.3, 1.0)
            v = random.uniform(0.5, 1.0)
        cols.append(tuple(hsv_to_rgb([h, s, v])))
    return cols


# -----------------------------
# Poster drawing
# -----------------------------
def draw_poster(
    n_layers=8,
    wobble=0.15,
    palette_mode="pastel",
    seed=0,
    radius_min=0.15,
    radius_max=0.45,
    figsize=(6, 8),
    bg=(0.97, 0.97, 0.97),
    title="Interactive Poster",
    subtitle=None,
):
    random.seed(seed)
    np.random.seed(seed)

    fig, ax = plt.subplots(figsize=figsize)
    ax.axis("off")
    ax.set_facecolor(bg)

    palette = make_palette(6, mode=palette_mode)
    for _ in range(n_layers):
        cx, cy = random.random(), random.random()
        rr = random.uniform(radius_min, radius_max)
        x, y = blob((cx, cy), r=rr, wobble=wobble)
        color = random.choice(palette)
        alpha = random.uniform(0.3, 0.6)
        ax.fill(x, y, color=color, alpha=alpha, edgecolor=color, linewidth=1)

    ax.text(0.05, 0.95, f"{title} • {palette_mode}", transform=ax.transAxes, fontsize=12, weight="bold")
    if subtitle:
        ax.text(0.05, 0.91, subtitle, transform=ax.transAxes, fontsize=10)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    return fig


# -----------------------------
# Streamlit UI
# -----------------------------
st.set_page_config(page_title="Week5 — CSV Palette Manager + Poster", layout="wide")
st.title("Week5 — CSV Palette Manager + Interactive Poster (Streamlit Edition)")
st.caption("Manage a CSV color palette (CRUD) and use it to drive a generative poster.")

# ---- Sidebar: Poster Controls
with st.sidebar:
    st.header("Poster Controls")

    palette_mode = st.selectbox("Palette Mode", ["pastel", "vivid", "mono", "random", "csv"], index=0)
    k_base_h = st.slider("Mono Base Hue (for 'mono')", 0.0, 1.0, 0.60, 0.01)

    n_layers = st.slider("Layers", 3, 60, 12)
    wobble = st.slider("Wobble", 0.01, 2.0, 0.15, 0.01)
    radius_min, radius_max = st.slider("Radius Range", 0.05, 0.8, (0.15, 0.45), 0.01)

    seed = st.number_input("Seed", 0, 999999, 0)
    w, h = st.columns(2)
    with w:
        fig_w = st.number_input("Figure Width (in)", 3.0, 20.0, 6.0, 0.5)
    with h:
        fig_h = st.number_input("Figure Height (in)", 3.0, 20.0, 8.0, 0.5)

    bg_choice = st.selectbox("Background", ["Off-white", "White", "Black"], 0)
    bg = (0.97, 0.97, 0.97) if bg_choice == "Off-white" else ((1, 1, 1) if bg_choice == "White" else (0.05, 0.05, 0.05))
    title = st.text_input("Title", "Interactive Poster")
    subtitle = st.text_input("Subtitle", "Arts & Advanced Big Data")

# ---- Main layout: Palette Manager + Canvas
left, right = st.columns([1.15, 1.0])

with left:
    st.subheader("CSV Palette Manager")
    _init_palette_csv_if_missing()

    # Load + show palette as table
    df = read_palette_df()
    st.dataframe(df, use_container_width=True)

    st.markdown("**Add a color**")
    ca, cb, cc, cd = st.columns(4)
    with ca:
        new_name = st.text_input("name", value="new_color")
    with cb:
        new_r = st.number_input("r (0~1)", 0.0, 1.0, 0.5, 0.01)
    with cc:
        new_g = st.number_input("g (0~1)", 0.0, 1.0, 0.5, 0.01)
    with cd:
        new_b = st.number_input("b (0~1)", 0.0, 1.0, 0.5, 0.01)

    c1, c2, c3 = st.columns(3)
    with c1:
        if st.button("➕ Add"):
            add_color(new_name, new_r, new_g, new_b)
            st.experimental_rerun()
    with c2:
        st.markdown("**Update an existing color**")
        up_name = st.selectbox("Pick name", options=read_palette_df()["name"].tolist())
        ur = st.number_input("new r", 0.0, 1.0, 0.5, 0.01, key="ur")
        ug = st.number_input("new g", 0.0, 1.0, 0.5, 0.01, key="ug")
        ub = st.number_input("new b", 0.0, 1.0, 0.5, 0.01, key="ub")
        if st.button("✏️ Update"):
            update_color(up_name, ur, ug, ub)
            st.experimental_rerun()
    with c3:
        st.markdown("**Delete a color**")
        del_name = st.selectbox("Pick name ", options=read_palette_df()["name"].tolist(), key="delname")
        if st.button("🗑️ Delete"):
            delete_color(del_name)
            st.experimental_rerun()

    st.markdown("---")
    st.markdown("**Import / Export CSV**")
    col_ie1, col_ie2 = st.columns(2)
    with col_ie1:
        # Export
        if st.button("⬇️ Download palette.csv"):
            buf = io.StringIO()
            read_palette_df().to_csv(buf, index=False)
            st.download_button("Download Now", data=buf.getvalue(), file_name="palette.csv", mime="text/csv", use_container_width=True)
    with col_ie2:
        # Import
        up = st.file_uploader("Upload palette.csv", type=["csv"])
        if up is not None:
            try:
                df_up = pd.read_csv(up)
                write_palette_df(df_up)
                st.success("Palette imported.")
                st.experimental_rerun()
            except Exception as e:
                st.error(f"Failed to import: {e}")

    st.markdown("---")
    st.subheader("Palette Preview")
    pal = load_csv_palette() if palette_mode == "csv" else make_palette(6, mode=palette_mode)
    # simple swatch bar
    fig_pal, ax_pal = plt.subplots(figsize=(6, 1.2))
    ax_pal.axis("off")
    for i, c in enumerate(pal):
        ax_pal.fill_between([i, i + 1], 0, 1, color=c)
        ax_pal.text(i + 0.5, -0.15, f"{i+1}", ha="center", va="top", fontsize=8)
    ax_pal.set_xlim(0, max(6, len(pal)))
    st.pyplot(fig_pal)
    plt.close(fig_pal)


with right:
    st.subheader("Canvas")
    if palette_mode == "mono":
        # temporarily set mono base hue
        # (this modifies behavior of make_palette for 'mono' calls below)
        pass

    if st.button("Generate Poster", use_container_width=True):
        fig = draw_poster(
            n_layers=n_layers,
            wobble=wobble,
            palette_mode=palette_mode,
            seed=seed,
            radius_min=radius_min,
            radius_max=radius_max,
            figsize=(fig_w, fig_h),
            bg=bg,
            title=title,
            subtitle=subtitle,
        )
        st.pyplot(fig)

        # export
        import datetime
        ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        png_name = f"week5_poster_{palette_mode}_{ts}.png"
        buf = io.BytesIO()
        fig.savefig(buf, dpi=300, bbox_inches="tight", format="png")
        st.download_button("Download PNG (300 dpi)", data=buf.getvalue(), file_name=png_name, mime="image/png", use_container_width=True)
        plt.close(fig)
    else:
        st.info("Adjust controls on the left, then click **Generate Poster**.")
    
st.divider()
st.caption("© Week5 — CSV Palette Manager + Interactive Poster • Streamlit Edition")
