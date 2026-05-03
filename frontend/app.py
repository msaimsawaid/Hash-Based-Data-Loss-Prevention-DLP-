"""
HushHash — Cryptographic Data Loss Prevention
Redesigned Frontend · Cinematic Dark Theme
"""

import streamlit as st
import requests
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import io

# ── Configuration ──────────────────────────────────────────────────────────────
BACKEND_URL = "http://localhost:8000"

# ── Page Setup ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HushHash DLP",
    page_icon="�",
    layout="wide",
    initial_sidebar_state="expanded"
)


# ── Load CSS ──────────────────────────────────────────────────────────────────
@st.cache_data
def local_css(file_name):
    with open(file_name, encoding="utf-8") as f:
        return f.read()

css_content = local_css("style.css")
st.markdown(f'<style>{css_content}</style>', unsafe_allow_html=True)

# ── Plotly theme ──────────────────────────────────────────────────────────────
PLOT_LAYOUT = dict(
    plot_bgcolor='rgba(0,0,0,0)',
    paper_bgcolor='rgba(0,0,0,0)',
    font=dict(family='JetBrains Mono, monospace', color='#8b949e', size=11),
    margin=dict(t=32, b=16, l=16, r=16),
    xaxis=dict(gridcolor='rgba(88,166,255,0.07)', linecolor='rgba(88,166,255,0.1)', zerolinecolor='rgba(88,166,255,0.08)'),
    yaxis=dict(gridcolor='rgba(88,166,255,0.07)', linecolor='rgba(88,166,255,0.1)', zerolinecolor='rgba(88,166,255,0.08)'),
    legend=dict(bgcolor='rgba(0,0,0,0)', font=dict(color='#8b949e')),
)

# ── API Helpers ───────────────────────────────────────────────────────────────
@st.cache_data(ttl=5)
def check_backend_health():
    try:
        r = requests.get(f"{BACKEND_URL}/health", timeout=1)
        return r.status_code == 200
    except:
        return False

def hash_file(file):
    files = {"file": (file.name, file, file.type)}
    return requests.post(f"{BACKEND_URL}/hash/file", files=files).json()

def hash_text(text):
    return requests.post(f"{BACKEND_URL}/hash/text", data={"text": text}).json()

def scan_file(file, user_id=None):
    files = {"file": (file.name, file, file.type)}
    data = {"user_id": user_id} if user_id else {}
    return requests.post(f"{BACKEND_URL}/scan/file", files=files, data=data).json()

def add_confidential(file, description=None, category=None):
    files = {"file": (file.name, file, file.type)}
    data = {}
    if description: data["description"] = description
    if category:    data["category"]    = category
    return requests.post(f"{BACKEND_URL}/confidential/add", files=files, data=data).json()

@st.cache_data(ttl=5)
def get_confidential_list():
    return requests.get(f"{BACKEND_URL}/confidential/list").json()

def delete_confidential(hash_id):
    return requests.delete(f"{BACKEND_URL}/confidential/{hash_id}").json()

@st.cache_data(ttl=5)
def get_scan_logs():
    return requests.get(f"{BACKEND_URL}/logs/scans").json()

@st.cache_data(ttl=5)
def get_security_events():
    return requests.get(f"{BACKEND_URL}/logs/security").json()

# ── Shared UI helpers ─────────────────────────────────────────────────────────
def page_header(icon, title, subtitle):
    st.markdown(f"""
        <div class="page-header">
            <div class="page-icon">{icon}</div>
            <div>
                <div class="page-title">{title}</div>
                <div class="page-subtitle">{subtitle}</div>
            </div>
        </div>
    """, unsafe_allow_html=True)

def section_label(text):
    st.markdown(f'<div class="section-label">{text}</div>', unsafe_allow_html=True)

def divider():
    st.markdown('<div class="hr-divider"></div>', unsafe_allow_html=True)

def format_json_display(data):
    """Format JSON data as clean HTML without jumbled characters"""
    html = "<div style='font-family: var(--font-mono); font-size: 0.85rem; line-height: 1.8; color: #8b949e; word-break: break-word;'>"
    for key, value in data.items():
        html += f"<div style='margin: 0.75rem 0; padding: 0.5rem 0; border-bottom: 1px solid rgba(88,166,255,0.1);'>"
        html += f"<span style='color: #58a6ff; font-weight: 600; display: inline-block; min-width: 120px;'>{key}:</span> "
        html += f"<span style='color: #f0f6fc;'>{value}</span>"
        html += "</div>"
    html += "</div>"
    return html

def display_scan_result(result, user_id=None):
    if result["is_confidential"]:
        st.markdown(f"""
            <div class='card' style='border-left: 3px solid #f85149;
                 background: linear-gradient(135deg, rgba(248,81,73,0.08) 0%, #161b22 60%);'>
                <div style='display:flex; align-items:center; gap:10px; margin-bottom:0.75rem;'>
                    <span style='font-size:1.3rem;'>🚨</span>
                    <span style='font-family:var(--font-display); font-size:1rem;
                          font-weight:700; color:#f85149; letter-spacing:-0.01em;'>
                        CONFIDENTIAL DATA DETECTED
                    </span>
                </div>
                <p style='color:#9db8d0; font-size:0.85rem; margin:0 0 0.75rem;'>
                    This file matches a protected document in the HushHash registry.
                </p>
                <div style='display:flex; gap:1.5rem; flex-wrap:wrap;'>
                    <div>
                        <span style='font-family:var(--font-mono); font-size:0.68rem;
                              color:#8b949e; letter-spacing:0.08em; text-transform:uppercase;'>
                            Matched Against
                        </span><br>
                        <span style='font-family:var(--font-mono); font-size:0.85rem;
                              color:#d29922;'>{result['matched_against']}</span>
                    </div>
                    <div>
                        <span style='font-family:var(--font-mono); font-size:0.68rem;
                              color:#8b949e; letter-spacing:0.08em; text-transform:uppercase;'>
                            Action
                        </span><br>
                        <span style='font-family:var(--font-mono); font-size:0.85rem;
                              color:#f85149;'>{result['action_taken']}</span>
                    </div>
                </div>
            </div>
        """, unsafe_allow_html=True)
    else:
        st.markdown(f"""
            <div class='card' style='border-left: 3px solid #3fb950;
                 background: linear-gradient(135deg, rgba(63,185,80,0.06) 0%, #161b22 60%);'>
                <div style='display:flex; align-items:center; gap:10px; margin-bottom:0.75rem;'>
                    <span style='font-size:1.3rem;'>✓</span>
                    <span style='font-family:var(--font-display); font-size:1rem;
                          font-weight:700; color:#3fb950; letter-spacing:-0.01em;'>
                        FILE CLEARED
                    </span>
                </div>
                <p style='color:#9db8d0; font-size:0.85rem; margin:0 0 0.75rem;'>
                    No confidential data detected. This file is safe to transmit.
                </p>
                <div>
                    <span style='font-family:var(--font-mono); font-size:0.68rem;
                          color:#8b949e; letter-spacing:0.08em; text-transform:uppercase;'>
                        Action
                    </span><br>
                    <span style='font-family:var(--font-mono); font-size:0.85rem;
                          color:#3fb950;'>{result['action_taken']}</span>
                </div>
            </div>
        """, unsafe_allow_html=True)

    # Custom collapsible section
    details_id = f"details_{result['hash_value'][:8]}"
    st.markdown(f"""
        <details class="custom-details" id="{details_id}" open>
            <summary class="custom-summary">Technical Details</summary>
            <div class="custom-details-content">
                {format_json_display({
                    "Filename": result["filename"],
                    "SHA-3 Hash": result["hash_value"],
                    "Timestamp": result["timestamp"],
                    "User ID": user_id or "—"
                })}
            </div>
        </details>
    """, unsafe_allow_html=True)

# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
        <div class='sidebar-logo'>Hush<span>Hash</span></div>
        <div class='sidebar-tag'>Cryptographic DLP · v1.0</div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="hr-divider"></div>', unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "◈  Dashboard",
            "⬡  Scanner",
            "◎  Hash Lab",
            "▣  Asset Registry",
            "◉  Forensic Logs",
            "⚙  System Status",
        ],
        label_visibility="collapsed"
    )

    st.markdown('<div class="hr-divider"></div>', unsafe_allow_html=True)

    # Mini status indicator
    backend_ok = check_backend_health()
    status_color = "#3fb950" if backend_ok else "#f85149"
    status_text  = "ONLINE"    if backend_ok else "OFFLINE"
    st.markdown(f"""
        <div style='display:flex; align-items:center; gap:8px; padding:0.5rem 0;'>
            <div style='width:7px; height:7px; border-radius:50%;
                 background:{status_color}; box-shadow:0 0 6px {status_color};
                 animation: pulse 2s infinite;'></div>
            <span style='font-family:var(--font-mono); font-size:0.7rem;
                  color:{status_color}; letter-spacing:0.1em;'>
                BACKEND · {status_text}
            </span>
        </div>
        <style>
        @keyframes pulse {{
            0%,100%{{opacity:1;transform:scale(1)}}
            50%{{opacity:0.5;transform:scale(0.8)}}
        }}
        </style>
    """, unsafe_allow_html=True)

    st.markdown(f"""
        <div class='sidebar-footer'>
            <span>HushHash</span> · SHA-3 Keccak<br>
            {datetime.now().strftime('%Y-%m-%d')}
        </div>
    """, unsafe_allow_html=True)


# ── Backend guard ─────────────────────────────────────────────────────────────
if not backend_ok:
    st.markdown("""
        <div style='display:flex; flex-direction:column; align-items:center;
             justify-content:center; min-height:60vh; text-align:center; gap:1rem;'>
            <div style='font-size:3rem;'>⚠</div>
            <div style='font-family:var(--font-display); font-size:1.8rem;
                 font-weight:800; color:#f85149;'>Backend Offline</div>
            <div style='font-family:var(--font-mono); font-size:0.82rem; color:#8b949e;'>
                Start the backend to continue:
            </div>
            <code style='font-family:var(--font-mono); font-size:0.85rem;
                  background:#161b22; border:1px solid rgba(88,166,255,0.2);
                  padding:0.6rem 1.2rem; border-radius:8px; color:#58a6ff;'>
                cd backend && python main.py
            </code>
        </div>
    """, unsafe_allow_html=True)
    st.stop()


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if page == "◈  Dashboard":
    page_header("◈", "Dashboard", "Real-time threat intelligence · HushHash DLP")

    try:
        conf_data  = get_confidential_list()
        scan_data  = get_scan_logs()
        event_data = get_security_events()

        blocked = sum(1 for log in scan_data["logs"] if log["is_confidential"])
        allowed = scan_data["count"] - blocked

        # ── Metric Row ───────────────────────────────────────────────────────
        c1, c2, c3, c4 = st.columns(4)
        with c1: st.metric("Assets", conf_data["count"])
        with c2: st.metric("Scans", scan_data["count"])
        with c3: st.metric("Blocked", blocked)
        with c4: st.metric("Cleared", allowed)

        divider()

        # ── Charts ──────────────────────────────────────────────────────────
        col1, col2 = st.columns([3, 1])

        with col1:
            section_label("Scan Activity · 24h")
            if scan_data["logs"]:
                df = pd.DataFrame(scan_data["logs"])
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                df['hour']      = df['timestamp'].dt.hour
                hourly = df.groupby(['hour', 'is_confidential']).size().reset_index(name='count')

                fig = go.Figure()
                clean   = hourly[hourly['is_confidential'] == False]
                blocked_df = hourly[hourly['is_confidential'] == True]

                fig.add_trace(go.Bar(
                    x=clean['hour'], y=clean['count'],
                    name='Cleared', marker_color='rgba(63,185,80,0.7)',
                    marker_line_color='rgba(63,185,80,0.3)', marker_line_width=1,
                ))
                fig.add_trace(go.Bar(
                    x=blocked_df['hour'], y=blocked_df['count'],
                    name='Blocked', marker_color='rgba(248,81,73,0.7)',
                    marker_line_color='rgba(248,81,73,0.3)', marker_line_width=1,
                ))
                fig.update_layout(
                    **PLOT_LAYOUT,
                    barmode='stack',
                    height=240,
                    showlegend=True,
                    title=None,
                )
                st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})
            else:
                st.markdown('<div class="card" style="text-align:center; padding:3rem; color:#484f58;">No scan data yet</div>', unsafe_allow_html=True)

        with col2:
            section_label("Security Health")
            health_score = 100 if blocked == 0 else max(0, 100 - (blocked * 10))
            health_color = "#3fb950" if health_score > 80 else "#d29922" if health_score > 50 else "#f85149"

            fig = go.Figure(go.Pie(
                values=[health_score, 100 - health_score],
                labels=['Healthy', 'At Risk'],
                hole=0.72,
                marker_colors=[health_color, '#21262d'],
                textinfo='none',
            ))
            fig.update_layout(
                **PLOT_LAYOUT,
                showlegend=False,
                height=200,
                annotations=[dict(
                    text=f'<b>{health_score}%</b>',
                    x=0.5, y=0.5,
                    font_size=28,
                    font_color=health_color,
                    font_family='Syne, sans-serif',
                    showarrow=False
                )]
            )
            st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})

        divider()

        # ── Live Scan Stream ─────────────────────────────────────────────────
        section_label("Live Scan Stream · Latest 8")

        if scan_data["logs"]:
            for log in scan_data["logs"][:8]:
                is_block   = log["is_confidential"]
                badge_cls  = "status-block" if is_block else "status-pass"
                badge_text = "BLOCKED" if is_block else "CLEARED"
                hash_prev  = (log['hash_value'] or '')[:20] + "…"
                ts_clean   = (log['timestamp'] or '')[:19]

                st.markdown(f"""
                    <div class='card' style='padding:0.9rem 1.25rem; margin-bottom:0.5rem;'>
                        <div style='display:flex; justify-content:space-between; align-items:center;'>
                            <div>
                                <span style='font-family:var(--font-body); font-size:0.88rem;
                                      color:#e8f4ff; font-weight:500;'>{log['filename']}</span><br>
                                <span style='font-family:var(--font-mono); font-size:0.7rem;
                                      color:#484f58;'>{hash_prev} &nbsp;·&nbsp; {ts_clean}</span>
                            </div>
                            <span class='{badge_cls}'>{badge_text}</span>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
                st.markdown('<div class="card" style="color:#484f58; text-align:center; padding:2rem;">No scans recorded yet.</div>', unsafe_allow_html=True)

        divider()

        # ── Security Events ──────────────────────────────────────────────────
        section_label("Security Events · Recent 5")

        if event_data:
            severity_colors = {"HIGH": "#f85149", "MEDIUM": "#d29922", "LOW": "#58a6ff", "INFO": "#8b949e"}
            for ev in event_data[:5]:
                sc = severity_colors.get(ev.get("severity", "INFO"), "#8b949e")
                st.markdown(f"""
                    <div class='card' style='border-left:2px solid {sc}; padding:0.9rem 1.25rem; margin-bottom:0.5rem;'>
                        <div style='display:flex; justify-content:space-between; align-items:flex-start;'>
                            <div>
                                <span style='font-family:var(--font-mono); font-size:0.8rem;
                                      color:{sc}; font-weight:600;'>{ev['event_type']}</span>
                                <span style='font-family:var(--font-mono); font-size:0.68rem;
                                      color:#484f58; margin-left:8px;'>[{ev['severity']}]</span><br>
                                <span style='font-size:0.85rem; color:#9db8d0;'>{ev['description']}</span><br>
                                <span style='font-family:var(--font-mono); font-size:0.7rem; color:#484f58;'>{ev['timestamp']}</span>
                            </div>
                        </div>
                    </div>
                """, unsafe_allow_html=True)
        else:
                st.markdown('<div class="card" style="color:#484f58; text-align:center; padding:2rem;">No security events recorded.</div>', unsafe_allow_html=True)

    except Exception as e:
        st.error(f"Dashboard error: {str(e)}")
# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SCANNER
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⬡  Scanner":
    page_header("⬡", "Multi-Vector Scanner", "File · Batch · Text · Directory")

    scan_mode = st.radio(
        "Scan Mode",
        ["Single File", "Batch Files", "Text / Clipboard", "Directory"],
        horizontal=True,
        label_visibility="collapsed"
    )

    user_id = st.text_input("User ID", placeholder="optional — for audit trail")

    divider()

    if scan_mode == "Single File":
        section_label("Upload File to Scan")
        uploaded = st.file_uploader(
            "Drop a file here",
            type=['txt','pdf','doc','docx','png','jpg','jpeg'],
            label_visibility="collapsed"
        )
        if uploaded and st.button("▶  Run Scan", type="primary"):
            with st.spinner("Analyzing…"):
                result = scan_file(uploaded, user_id or None)
                display_scan_result(result, user_id)

    elif scan_mode == "Batch Files":
        section_label("Upload Multiple Files")
        files = st.file_uploader(
            "Drop files here",
            type=['txt','pdf','doc','docx','png','jpg','jpeg'],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )
        if files and st.button("▶  Scan Batch", type="primary"):
            results, bar = [], st.progress(0)
            for i, f in enumerate(files):
                with st.spinner(f"Scanning {f.name}…"):
                    results.append(scan_file(f, user_id or None))
                bar.progress((i + 1) / len(files))

            section_label("Batch Results")
            blocked_n = sum(1 for r in results if r["is_confidential"])
            c1, c2, c3 = st.columns(3)
            c1.metric("Files Scanned", len(results))
            c2.metric("Violations", blocked_n)
            c3.metric("Cleared", len(results) - blocked_n)
            divider()
            for r in results:
                display_scan_result(r, user_id)

    elif scan_mode == "Text / Clipboard":
        section_label("Paste Text to Analyze")
        text_in = st.text_area(
            "Text",
            height=200,
            placeholder="Paste clipboard contents or type text…",
            label_visibility="collapsed"
        )
        if st.button("▶  Scan Text", type="primary") and text_in:
            with st.spinner("Computing hash & checking registry…"):
                result = hash_text(text_in)
                match  = requests.get(f"{BACKEND_URL}/confidential/list").json()
                is_hit = any(h['hash_value'] == result['hash_value'] for h in match.get('hashes', []))
                if is_hit:
                    st.markdown("""
                        <div class='card' style='border-left:3px solid #f85149;
                             background:linear-gradient(135deg,rgba(248,81,73,0.08),#161b22 60%);'>
                            <span style='font-family:var(--font-display);color:#f85149;
                                  font-weight:700;'>⚠ SENSITIVE CONTENT DETECTED</span>
                            <p style='color:#9db8d0;font-size:0.85rem;margin-top:0.5rem;'>
                                This text matches a protected document in the registry.
                            </p>
                        </div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown("""
                        <div class='card' style='border-left:3px solid #3fb950;
                             background:linear-gradient(135deg,rgba(63,185,80,0.06),#161b22 60%);'>
                            <span style='font-family:var(--font-display);color:#3fb950;
                                  font-weight:700;'>✓ TEXT CLEARED</span>
                            <p style='color:#9db8d0;font-size:0.85rem;margin-top:0.5rem;'>
                                No confidential data detected in this text.
                            </p>
                        </div>
                    """, unsafe_allow_html=True)
                # Custom collapsible section
                details_id = f"details_{result['hash_value'][:8]}"
                st.markdown(f"""
                    <details class="custom-details" id="{details_id}" open>
                        <summary class="custom-summary">Technical Details</summary>
                        <div class="custom-details-content">
                            {format_json_display(result)}
                        </div>
                    </details>
                """, unsafe_allow_html=True)

    elif scan_mode == "Directory":
        section_label("Directory Path")
        dir_path = st.text_input("Path", placeholder="/path/to/directory", label_visibility="collapsed")
        if st.button("▶  Scan Directory", type="primary") and dir_path:
            st.info("Directory scanning requires backend filesystem integration. In production, this would recursively scan all files in the specified path.")
            st.markdown(format_json_display({"mode": "directory_scan", "path": dir_path, "status": "simulation"}), unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: HASH LAB
# ══════════════════════════════════════════════════════════════════════════════
elif page == "◎  Hash Lab":
    page_header("◎", "Hash Lab", "SHA-3-256 Keccak · NIST FIPS 202")

    hash_type = st.radio("Input", ["Text", "File"], horizontal=True, label_visibility="collapsed")
    divider()

    if hash_type == "Text":
        section_label("Input Text")
        text_in = st.text_area(
            "Text",
            height=160,
            placeholder="Enter any text to compute its SHA-3-256 fingerprint…",
            label_visibility="collapsed"
        )
        if st.button("⬡  Generate Hash", type="primary") and text_in:
            with st.spinner("Computing…"):
                result = hash_text(text_in)
                st.markdown(f"""
                    <div style='margin-top:1rem;'>
                        <div style='font-family:var(--font-mono); font-size:0.68rem;
                              color:#8b949e; letter-spacing:0.1em; text-transform:uppercase;
                              margin-bottom:0.5rem;'>SHA-3-256 Fingerprint</div>
                        <div style='font-family:var(--font-mono); font-size:0.9rem;
                              color:#58a6ff; background:#21262d; border:1px solid rgba(88,166,255,0.2);
                              border-radius:10px; padding:1.25rem 1.5rem; word-break:break-all;
                              letter-spacing:0.04em; box-shadow:0 0 20px rgba(88,166,255,0.05);'>
                            {result['hash_value']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                # Custom collapsible section
                details_id = f"details_{result['hash_value'][:8]}"
                st.markdown(f"""
                    <details class="custom-details" id="{details_id}" open>
                        <summary class="custom-summary">Technical Details</summary>
                        <div class="custom-details-content">
                            {format_json_display(result)}
                        </div>
                    </details>
                """, unsafe_allow_html=True)

    else:
        section_label("Upload File")
        uploaded = st.file_uploader(
            "File",
            type=['txt','pdf','doc','docx','png','jpg','jpeg'],
            label_visibility="collapsed"
        )
        if uploaded and st.button("⬡  Generate Hash", type="primary"):
            with st.spinner("Computing…"):
                result = hash_file(uploaded)
                st.markdown(f"""
                    <div style='margin-top:1rem;'>
                        <div style='font-family:var(--font-mono); font-size:0.68rem;
                              color:#8b949e; letter-spacing:0.1em; text-transform:uppercase;
                              margin-bottom:0.5rem;'>SHA-3-256 Fingerprint · {uploaded.name}</div>
                        <div style='font-family:var(--font-mono); font-size:0.9rem;
                              color:#58a6ff; background:#21262d; border:1px solid rgba(88,166,255,0.2);
                              border-radius:10px; padding:1.25rem 1.5rem; word-break:break-all;
                              letter-spacing:0.04em; box-shadow:0 0 20px rgba(88,166,255,0.05);'>
                            {result['hash_value']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)
                # Custom collapsible section
                details_id = f"details_{result['hash_value'][:8]}"
                st.markdown(f"""
                    <details class="custom-details" id="{details_id}" open>
                        <summary class="custom-summary">Technical Details</summary>
                        <div class="custom-details-content">
                            {format_json_display(result)}
                        </div>
                    </details>
                """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ASSET REGISTRY
# ══════════════════════════════════════════════════════════════════════════════
elif page == "▣  Asset Registry":
    page_header("▣", "Asset Registry", "Protected confidential assets · HushHash")

    tab1, tab2 = st.tabs(["▸ Registry", "▸ Register New Asset"])

    with tab1:
        section_label("Protected Assets")
        try:
            conf_data = get_confidential_list()
            if conf_data["count"] > 0:
                df = pd.DataFrame(conf_data["hashes"])
                df.columns = ["ID", "Filename", "SHA-3 Hash", "Algorithm", "Size (B)", "Registered", "Description", "Category", "Active"]
                df['Active'] = df['Active'].apply(lambda x: '✓ Active' if x else '✗ Disabled')
                st.dataframe(df, use_container_width=True, hide_index=True)

                divider()
                section_label("Deactivate Asset")
                c1, c2 = st.columns([2, 1])
                with c1:
                    hash_id = st.number_input("Asset ID", min_value=1, label_visibility="collapsed")
                with c2:
                    if st.button("✕  Deactivate", type="primary"):
                        r = delete_confidential(hash_id)
                        st.success(r["message"])
                        st.rerun()
            else:
                st.markdown('<div class="card" style="text-align:center; padding:3rem; color:#484f58;">No assets registered yet.</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error loading registry: {str(e)}")

    with tab2:
        st.warning("Assets registered here will be flagged by the DLP scanner on detection.")
        section_label("Upload Confidential Document")
        uploaded = st.file_uploader(
            "Asset file",
            type=['txt','pdf','doc','docx','png','jpg','jpeg'],
            label_visibility="collapsed"
        )
        c1, c2 = st.columns(2)
        with c1:
            description = st.text_area("Description", placeholder="Describe the protected content…", height=100)
        with c2:
            category = st.selectbox("Category", ["Financial", "HR", "Legal", "Technical", "Strategic", "Other"])

        if uploaded and st.button("▣  Register Asset", type="primary"):
            with st.spinner("Hashing & registering…"):
                result = add_confidential(uploaded, description, category)
                st.success(f"Asset '{result['filename']}' registered successfully.")
                st.markdown(f"""
                    <div class='card' style='margin-top:0.5rem;'>
                        <span style='font-family:var(--font-mono); font-size:0.72rem;
                              color:#8b949e; letter-spacing:0.08em;'>ASSET ID</span><br>
                        <span style='font-family:var(--font-display); font-size:1.3rem;
                              font-weight:700; color:#58a6ff;'>#{result['id']}</span>
                        <div style='margin-top:0.75rem; font-family:var(--font-mono);
                              font-size:0.78rem; color:#58a6ff; word-break:break-all;
                              background:#21262d; border:1px solid rgba(88,166,255,0.15);
                              border-radius:6px; padding:0.75rem;'>
                            {result['hash_value']}
                        </div>
                    </div>
                """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: FORENSIC LOGS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "◉  Forensic Logs":
    page_header("◉", "Forensic Logs", "Immutable audit trail · SHA-3 verified")

    tab1, tab2 = st.tabs(["▸ Scan Logs", "▸ Security Events"])

    with tab1:
        c1, c2, c3 = st.columns([2, 1, 1])
        with c1: search   = st.text_input("Search", placeholder="filename or hash…", label_visibility="collapsed")
        with c2: filt     = st.selectbox("Filter", ["All", "Blocked", "Cleared"], label_visibility="collapsed")
        with c3: st.button("↓ Export CSV")

        try:
            scan_data = get_scan_logs()
            if scan_data["count"] > 0:
                df = pd.DataFrame(scan_data["logs"])
                if search:
                    df = df[df['filename'].str.contains(search, case=False, na=False) |
                            df['hash_value'].str.contains(search, case=False, na=False)]
                if filt == "Blocked": df = df[df['is_confidential'] == True]
                elif filt == "Cleared": df = df[df['is_confidential'] == False]
                df['status'] = df['is_confidential'].apply(lambda x: '⬛ BLOCKED' if x else '◎ CLEARED')
                st.dataframe(df, use_container_width=True, hide_index=True)

                divider()
                blocked_n = sum(1 for l in scan_data["logs"] if l["is_confidential"])
                c1, c2, c3 = st.columns(3)
                c1.metric("Blocked", blocked_n)
                c2.metric("Cleared", scan_data["count"] - blocked_n)
                c3.metric("Total",   scan_data["count"])
            else:
                st.markdown('<div class="card" style="text-align:center; padding:3rem; color:#2a3f54;">No scan logs yet.</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error loading scan logs: {str(e)}")

    with tab2:
        c1, c2 = st.columns(2)
        with c1: ev_search = st.text_input("Search Events", placeholder="event type or description…", label_visibility="collapsed")
        with c2: ev_filt   = st.selectbox("Severity", ["All", "HIGH", "MEDIUM", "LOW", "INFO"], label_visibility="collapsed")

        try:
            event_data = get_security_events()
            if event_data:
                df = pd.DataFrame(event_data)
                if ev_search:
                    df = df[df['event_type'].str.contains(ev_search, case=False, na=False) |
                            df['description'].str.contains(ev_search, case=False, na=False)]
                if ev_filt != "All":
                    df = df[df['severity'] == ev_filt]
                st.dataframe(df, use_container_width=True, hide_index=True)
            else:
                st.markdown('<div class="card" style="text-align:center; padding:3rem; color:#2a3f54;">No security events recorded.</div>', unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error loading events: {str(e)}")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SYSTEM STATUS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "⚙  System Status":
    page_header("⚙", "System Status", "Cryptographic compliance · HushHash")

    col1, col2 = st.columns([3, 2])

    with col1:
        section_label("Backend Health")
        try:
            health = requests.get(f"{BACKEND_URL}/health").json()
            st.markdown(f"""
                <div class='card' style='border-left:3px solid #3fb950;
                     background:linear-gradient(135deg,rgba(63,185,80,0.06),#161b22 60%);'>
                    <div style='font-family:var(--font-display);font-weight:700;
                          font-size:1rem;color:#3fb950;margin-bottom:1rem;'>
                        ✓ &nbsp; Backend Online
                    </div>
                    <div style='display:grid; grid-template-columns:1fr 1fr; gap:1rem;'>
                        <div>
                            <span style='font-family:var(--font-mono);font-size:0.68rem;
                                  color:#8b949e;letter-spacing:0.08em;text-transform:uppercase;'>Status</span><br>
                            <span style='font-family:var(--font-mono);font-size:0.85rem;color:#f0f6fc;'>{health['status']}</span>
                        </div>
                        <div>
                            <span style='font-family:var(--font-mono);font-size:0.68rem;
                                  color:#8b949e;letter-spacing:0.08em;text-transform:uppercase;'>Database</span><br>
                            <span style='font-family:var(--font-mono);font-size:0.85rem;color:#f0f6fc;'>{health['database']}</span>
                        </div>
                        <div>
                            <span style='font-family:var(--font-mono);font-size:0.68rem;
                                  color:#8b949e;letter-spacing:0.08em;text-transform:uppercase;'>Last Check</span><br>
                            <span style='font-family:var(--font-mono);font-size:0.85rem;color:#f0f6fc;'>{health['timestamp']}</span>
                        </div>
                    </div>
                </div>
            """, unsafe_allow_html=True)
        except:
            st.markdown("""
                <div class='card' style='border-left:3px solid #f85149;'>
                    <span style='font-family:var(--font-display);font-weight:700;color:#f85149;'>✕ Backend Offline</span>
                </div>
            """, unsafe_allow_html=True)

        divider()
        section_label("Cryptographic Compliance")

        try:
            conf_data = get_confidential_list()
            scan_data = get_scan_logs()
            blocked_n = sum(1 for l in scan_data["logs"] if l["is_confidential"])

            st.markdown(f"""
                <div class='card'>
                    <span style='font-family:var(--font-mono);font-size:0.68rem;
                          color:#8b949e;letter-spacing:0.1em;text-transform:uppercase;'>
                        Core Algorithm
                    </span>
                    <div style='font-family:var(--font-display);font-size:1.4rem;
                          font-weight:800;color:#58a6ff;margin:0.25rem 0;'>
                        SHA-3-256 (Keccak)
                    </div>
                    <span style='font-family:var(--font-mono);font-size:0.72rem;color:#484f58;'>
                        NIST FIPS 202 · ISO/IEC 10118-3
                    </span>
                </div>

                <div class='card'>
                    <span style='font-family:var(--font-mono);font-size:0.68rem;
                          color:#8b949e;letter-spacing:0.1em;text-transform:uppercase;'>
                        Runtime Statistics
                    </span>
                    <div style='display:grid;grid-template-columns:1fr 1fr 1fr;gap:1rem;margin-top:0.75rem;'>
                        <div>
                            <div style='font-family:var(--font-display);font-size:1.6rem;
                                  font-weight:800;color:#58a6ff;'>{conf_data['count']}</div>
                            <div style='font-family:var(--font-mono);font-size:0.68rem;color:#8b949e;'>PROTECTED</div>
                        </div>
                        <div>
                            <div style='font-family:var(--font-display);font-size:1.6rem;
                                  font-weight:800;color:#58a6ff;'>{scan_data['count']}</div>
                            <div style='font-family:var(--font-mono);font-size:0.68rem;color:#8b949e;'>SCANNED</div>
                        </div>
                        <div>
                            <div style='font-family:var(--font-display);font-size:1.6rem;
                                  font-weight:800;color:#f85149;'>{blocked_n}</div>
                            <div style='font-family:var(--font-mono);font-size:0.68rem;color:#8b949e;'>BLOCKED</div>
                        </div>
                    </div>
                </div>

                <div class='card'>
                    <span style='font-family:var(--font-mono);font-size:0.68rem;
                          color:#8b949e;letter-spacing:0.1em;text-transform:uppercase;'>
                        Audit Trail
                    </span>
                    <div style='margin-top:0.75rem; display:flex; flex-direction:column; gap:0.3rem;'>
                        {"".join([
                            f"<span style='font-family:var(--font-mono);font-size:0.8rem;color:#9db8d0;'>"
                            f"<span style='color:#3fb950;'>✓</span> &nbsp; {item}</span>"
                            for item in [
                                "All operations logged with UTC timestamp",
                                "Security violations recorded immutably",
                                "Database modifications tracked",
                                "Per-user activity monitoring"
                            ]
                        ])}
                    </div>
                </div>
            """, unsafe_allow_html=True)
        except Exception as e:
            st.error(f"Error: {str(e)}")

    with col2:
        section_label("Stack")
        stack = [
            ("System",     "HushHash DLP",       "#58a6ff"),
            ("Algorithm",  "SHA-3 Keccak",        "#58a6ff"),
            ("Backend",    "FastAPI",              "#58a6ff"),
            ("Frontend",   "Streamlit",            "#58a6ff"),
            ("Database",   "SQLite",               "#58a6ff"),
            ("Version",    "1.0.0",                "#d29922"),
        ]
        items_html = "".join([
            f"""<div style='display:flex;justify-content:space-between;
                 align-items:center;padding:0.6rem 0;
                 border-bottom:1px solid rgba(88,166,255,0.08);'>
                <span style='font-family:var(--font-mono);font-size:0.72rem;
                      color:#8b949e;letter-spacing:0.06em;text-transform:uppercase;'>{k}</span>
                <span style='font-family:var(--font-mono);font-size:0.82rem;
                      font-weight:500;color:{c};'>{v}</span>
            </div>"""
            for k, v, c in stack
        ])
        st.markdown(f'<div class="card">{items_html}</div>', unsafe_allow_html=True)

        divider()
        section_label("API Endpoints")
        endpoints = [
            ("POST", "/hash/file"),
            ("POST", "/hash/text"),
            ("POST", "/scan/file"),
            ("POST", "/confidential/add"),
            ("GET",  "/confidential/list"),
            ("DEL",  "/confidential/{id}"),
            ("GET",  "/logs/scans"),
            ("GET",  "/logs/security"),
            ("GET",  "/health"),
        ]
        method_colors = {"POST": "#58a6ff", "GET": "#3fb950", "DEL": "#f85149"}
        ep_html = "".join([
            f"""<div style='display:flex;align-items:center;gap:10px;
                 padding:0.45rem 0;border-bottom:1px solid rgba(88,166,255,0.08);'>
                <span style='font-family:var(--font-mono);font-size:0.65rem;
                      font-weight:600;color:{method_colors.get(m,"#8b949e")};
                      min-width:32px;'>{m}</span>
                <span style='font-family:var(--font-mono);font-size:0.78rem;
                      color:#9db8d0;'>{p}</span>
            </div>"""
            for m, p in endpoints
        ])
        st.markdown(f'<div class="card">{ep_html}</div>', unsafe_allow_html=True)
