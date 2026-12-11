"""Shared presentation layer for the ColdPulse Streamlit frontend."""

import streamlit as st


def inject_theme() -> None:
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@600;700;800&display=swap');

        :root {
            --cp-navy: #17324a;
            --cp-navy-2: #28688f;
            --cp-accent: #63a7d4;
            --cp-accent-strong: #1f638c;
            --cp-accent-soft: #d9edf8;
            --cp-ink: #20384a;
            --cp-muted: #7a6c55;
            --cp-line: rgba(79, 64, 39, 0.20);
            --cp-surface: rgba(255, 244, 211, 0.90);
            --cp-surface-strong: rgba(255, 248, 224, 0.96);
            --cp-bg: #d8b86f;
            --cp-gold: #d6a92e;
            --cp-warm: #c89124;
            --cp-danger: #a84e52;
        }

        html, body, [class*="css"] {
            font-family: "DM Sans", sans-serif;
            color: var(--cp-ink);
        }

        [data-testid="stAppViewContainer"] {
            background:
                radial-gradient(circle at 82% 8%, rgba(255, 248, 211, 0.68), transparent 23rem),
                radial-gradient(circle at 12% 92%, rgba(186, 145, 67, 0.22), transparent 26rem),
                linear-gradient(145deg, #e5c98d 0%, #d8b86f 55%, #cda95f 100%);
            background-attachment: fixed;
        }

        [data-testid="stMain"] {
            background: transparent;
        }

        [data-testid="stMainBlockContainer"] {
            max-width: 1180px;
            padding-top: 2.25rem;
            padding-bottom: 4.5rem;
        }

        [data-testid="stHeader"] {
            background: rgba(216, 184, 111, 0.88);
            backdrop-filter: blur(18px);
            -webkit-backdrop-filter: blur(18px);
            border-bottom: 3px solid #d6a92e;
            height: 3.25rem;
        }

        [data-testid="stToolbar"] {
            right: 1rem;
        }

        [data-testid="stSidebar"] {
            background:
                linear-gradient(180deg, #78b8df 0%, #63a7d4 68%, #4d93c0 100%);
            backdrop-filter: blur(24px) saturate(130%);
            -webkit-backdrop-filter: blur(24px) saturate(130%);
            border-right: 7px solid #d6a92e;
            box-shadow: 16px 0 44px rgba(91, 68, 31, 0.22);
        }

        [data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
            color: rgba(255, 255, 255, 0.72);
        }

        [data-testid="stSidebar"] .block-container {
            padding-top: 1.35rem;
        }

        [data-testid="stSidebar"] [data-testid="stSidebarNav"] {
            padding-top: 0.25rem;
        }

        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a {
            border-radius: 10px;
            margin: 3px 0;
            padding: 0.78rem 0.82rem;
            color: #17324a !important;
            font-weight: 800;
            font-size: 0.92rem;
            line-height: 1.25;
            background: rgba(255, 255, 255, 0.10);
            border: 1px solid rgba(255, 255, 255, 0.28);
            transition: all 160ms ease;
        }

        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a:hover {
            color: #17324a !important;
            background: rgba(255, 248, 224, 0.78);
            border-color: #d6a92e;
            transform: translateX(2px);
        }

        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a[aria-current="page"] {
            color: #17324a !important;
            background: #fff3cb;
            border: 2px solid #d6a92e;
            box-shadow: inset 5px 0 0 #d6a92e, 0 12px 24px rgba(40, 89, 123, 0.20);
            text-shadow: none;
        }

        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a span,
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a div,
        [data-testid="stSidebar"] [data-testid="stSidebarNav"] a p {
            color: #17324a !important;
            font-weight: 800;
        }

        [data-testid="stSidebar"] [data-testid="stSidebarNavSeparator"] {
            display: none;
        }

        h1 {
            font-family: "Manrope", "DM Sans", sans-serif !important;
            color: var(--cp-navy) !important;
            font-size: clamp(2.15rem, 3.4vw, 2.95rem) !important;
            font-weight: 800 !important;
            line-height: 1.08 !important;
            letter-spacing: -0.045em !important;
            text-shadow: 0 2px 0 rgba(255, 248, 224, 0.72);
            margin: 0 0 0.45rem 0 !important;
            animation: cp-enter 420ms cubic-bezier(.2,.75,.25,1) both;
        }

        h2, h3 {
            font-family: "Manrope", "DM Sans", sans-serif !important;
            color: var(--cp-navy) !important;
            letter-spacing: -0.018em !important;
        }

        h2 {
            margin-top: 1.5rem !important;
            font-size: 1.38rem !important;
            font-weight: 800 !important;
        }

        h3 {
            font-size: 1.08rem !important;
            font-weight: 800 !important;
        }

        [data-testid="stCaptionContainer"] {
            color: var(--cp-muted) !important;
            line-height: 1.55;
        }

        [data-testid="stCaptionContainer"] code {
            color: var(--cp-accent-strong);
            background: rgba(221, 229, 242, 0.82);
        }

        [data-testid="stMarkdownContainer"] p,
        [data-testid="stMarkdownContainer"] li {
            line-height: 1.68;
        }

        [data-testid="stMarkdownContainer"] strong {
            color: var(--cp-navy);
        }

        [data-testid="stMetric"] {
            background: linear-gradient(145deg, rgba(255, 248, 224, 0.98), rgba(244, 220, 164, 0.88));
            border: 2px solid rgba(255, 255, 255, 0.82);
            border-bottom: 5px solid #d6a92e;
            border-radius: 18px;
            padding: 1.05rem 1.15rem 0.95rem;
            backdrop-filter: blur(18px) saturate(125%);
            -webkit-backdrop-filter: blur(18px) saturate(125%);
            box-shadow: 0 16px 36px rgba(105, 82, 42, 0.16), inset 0 1px 0 rgba(255, 255, 255, 0.92);
            transition: transform 180ms ease, box-shadow 180ms ease, border-color 180ms ease;
            animation: cp-enter 480ms cubic-bezier(.2,.75,.25,1) both;
        }

        [data-testid="stMetric"]:hover {
            transform: translateY(-3px);
            border-color: rgba(99, 167, 212, 0.70);
            box-shadow: 0 20px 40px rgba(105, 82, 42, 0.20), inset 0 1px 0 rgba(255, 255, 255, 0.96);
        }

        [data-testid="stMetricLabel"] {
            color: var(--cp-muted);
            font-size: 0.76rem;
            font-weight: 800;
            letter-spacing: 0.055em;
            text-transform: uppercase;
        }

        [data-testid="stMetricValue"] {
            color: var(--cp-navy);
            font-family: "Manrope", "DM Sans", sans-serif;
            font-weight: 800;
            letter-spacing: -0.035em;
        }

        [data-testid="stMetricDelta"] {
            font-weight: 800;
        }

        [data-testid="stDataFrame"],
        [data-testid="stTable"] {
            border: 2px solid rgba(255, 248, 224, 0.92);
            border-bottom: 5px solid #d6a92e;
            border-radius: 14px;
            overflow: hidden;
            background: rgba(255, 251, 239, 0.78);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            box-shadow: 0 12px 30px rgba(53, 78, 130, 0.08);
        }

        [data-testid="stDataFrame"] [role="table"] {
            border: none;
        }

        [data-testid="stDataFrame"] thead tr,
        [data-testid="stTable"] thead tr {
            background: #78b8df;
        }

        [data-testid="stDataFrame"] th,
        [data-testid="stTable"] th {
            color: var(--cp-navy) !important;
            font-size: 0.78rem;
            font-weight: 700;
            border-bottom-color: var(--cp-line) !important;
        }

        [data-testid="stTabs"] {
            border-bottom: 1px solid rgba(255, 255, 255, 0.72);
        }

        [data-testid="stTabs"] button {
            border-radius: 10px 10px 0 0;
            font-weight: 800;
            color: var(--cp-muted);
        }

        [data-testid="stTabs"] button[aria-selected="true"] {
            color: var(--cp-accent-strong);
        }

        [data-testid="stTabs"] [data-baseweb="tab-highlight"] {
            background-color: var(--cp-accent);
        }

        [data-testid="stButton"] button,
        [data-testid="stDownloadButton"] button {
            border: 2px solid #d6a92e;
            border-radius: 10px;
            min-height: 2.65rem;
            color: #17324a;
            background: linear-gradient(135deg, #78b8df, #4d93c0);
            font-weight: 800;
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            box-shadow: 0 8px 20px rgba(53, 78, 130, 0.22);
            transition: all 160ms ease;
        }

        [data-testid="stButton"] button:hover,
        [data-testid="stDownloadButton"] button:hover {
            border-color: #f1cf72;
            color: #17324a;
            background: linear-gradient(135deg, #a8d3ed, #78b8df);
            transform: translateY(-1px);
            box-shadow: 0 12px 26px rgba(53, 78, 130, 0.28);
        }

        [data-testid="stButton"] button:active,
        [data-testid="stDownloadButton"] button:active {
            transform: translateY(1px);
            box-shadow: 0 4px 12px rgba(53, 78, 130, 0.18);
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] > div,
        [data-testid="stTextInput"] input,
        [data-testid="stDateInput"] input,
        [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
            border-radius: 10px;
            border-color: rgba(255, 255, 255, 0.88);
            background: rgba(255, 252, 244, 0.82);
            backdrop-filter: blur(12px);
            -webkit-backdrop-filter: blur(12px);
            transition: border-color 160ms ease, box-shadow 160ms ease;
        }

        [data-testid="stSelectbox"] [data-baseweb="select"] > div:focus-within,
        [data-testid="stTextInput"] input:focus,
        [data-testid="stDateInput"] input:focus,
        [data-testid="stMultiSelect"] [data-baseweb="select"] > div:focus-within {
            border-color: var(--cp-accent);
            box-shadow: 0 0 0 3px rgba(53, 78, 130, 0.12);
        }

        [data-testid="stAlert"] {
            border-radius: 12px;
            border: 1px solid rgba(255, 255, 255, 0.78);
            background: rgba(255, 252, 244, 0.82) !important;
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
            box-shadow: 0 8px 24px rgba(71, 65, 92, 0.06);
        }

        [data-testid="stAlert"][kind="warning"] {
            border-left: 4px solid var(--cp-warm);
        }

        [data-testid="stAlert"][kind="error"] {
            border-left: 4px solid var(--cp-danger);
        }

        [data-testid="stExpander"] {
            border: 1px solid rgba(255, 255, 255, 0.78);
            border-radius: 14px;
            background: rgba(255, 252, 244, 0.72);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            overflow: hidden;
        }

        [data-testid="stExpander"] summary {
            font-weight: 700;
            color: var(--cp-navy);
        }

        [data-testid="stFileUploader"] section {
            border: 1.5px dashed rgba(53, 78, 130, 0.46);
            border-radius: 14px;
            background: rgba(255, 255, 255, 0.48);
            backdrop-filter: blur(14px);
            -webkit-backdrop-filter: blur(14px);
        }

        [data-testid="stHorizontalBlock"] {
            gap: 1rem;
        }

        [data-testid="stSlider"] [role="slider"] {
            background: var(--cp-accent) !important;
        }

        [data-testid="stToggle"] [data-baseweb="toggle"] {
            filter: saturate(120%);
        }

        [data-testid="stRadio"] [role="radiogroup"] label {
            border-radius: 9px;
            padding: 0.15rem 0.22rem;
        }

        [data-testid="stPlotlyChart"],
        [data-testid="stVegaLiteChart"],
        [data-testid="stArrowVegaLiteChart"] {
            border: 1px solid rgba(255, 255, 255, 0.82);
            border-radius: 14px;
            padding: 0.55rem;
            background: rgba(255, 252, 244, 0.74);
            backdrop-filter: blur(16px);
            -webkit-backdrop-filter: blur(16px);
            box-shadow: 0 10px 28px rgba(71, 65, 92, 0.06);
        }

        hr {
            border: none;
            border-top: 1px solid rgba(53, 78, 130, 0.12);
        }

        ::-webkit-scrollbar {
            width: 10px;
            height: 10px;
        }

        ::-webkit-scrollbar-track {
            background: rgba(246, 233, 199, 0.72);
        }

        ::-webkit-scrollbar-thumb {
            background: rgba(53, 78, 130, 0.52);
            border: 2px solid rgba(246, 233, 199, 0.72);
            border-radius: 999px;
        }

        .cp-brand {
            display: flex;
            align-items: center;
            gap: 0.72rem;
            margin: 0.15rem 0 1.15rem;
            padding: 0.15rem 0.1rem 0.9rem;
            border-bottom: 1px solid rgba(255, 255, 255, 0.10);
        }

        .cp-brand-mark {
            display: grid;
            place-items: center;
            width: 38px;
            height: 38px;
            border-radius: 11px;
            color: #17324a;
            font-size: 1.15rem;
            background: linear-gradient(135deg, #f0d57d, #d6a92e);
            border: 2px solid #fff3cb;
            box-shadow: 0 10px 24px rgba(40, 89, 123, 0.28);
        }

        .cp-brand-name {
            color: #17324a;
            font-family: "Manrope", sans-serif;
            font-size: 1.05rem;
            font-weight: 800;
            letter-spacing: -0.02em;
        }

        .cp-brand-sub {
            color: rgba(23, 50, 74, 0.72);
            font-size: 0.68rem;
            font-weight: 700;
            letter-spacing: 0.11em;
            text-transform: uppercase;
        }

        @keyframes cp-enter {
            from { opacity: 0; transform: translateY(7px); }
            to { opacity: 1; transform: translateY(0); }
        }

        @media (max-width: 900px) {
            [data-testid="stMainBlockContainer"] {
                padding: 1.35rem 1.1rem 3.5rem;
            }
            [data-testid="stSidebar"] {
                box-shadow: none;
            }
            h1 {
                font-size: 1.85rem !important;
            }
        }

        @media (prefers-reduced-motion: reduce) {
            *, *::before, *::after {
                animation-duration: 0.01ms !important;
                transition-duration: 0.01ms !important;
            }
        }
        </style>
        """,
        unsafe_allow_html=True,
    )
