"""BriefReady — AI-Powered Project Brief Generator (Streamlit MVP)."""

import os
import time
import json
import streamlit as st
import streamlit.components.v1 as components
from dotenv import load_dotenv

try:
    import pyperclip
except Exception:
    pyperclip = None

from core.analyzer import analyze_project_request, detect_language, generate_client_questionnaire, merge_client_responses, generate_risk_flags, estimate_cost_timeline, simulate_scope_change, generate_client_portal_link, generate_client_questionnaire_from_analysis, escape_html, escape_for_js
from core.brief_builder import build_editable_brief, markdown_to_plain_text, generate_pdf_brief, get_version_history, get_current_version
from core.samples import SAMPLE_REQUESTS
from core.scoring import calculate_completeness_score, get_improvement_suggestions

load_dotenv()

st.set_page_config(
    page_title="BriefReady | Scope Intelligence Platform",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- CUSTOM CSS: MODERN SAAS THEME WITH ANIMATIONS ---
CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

    /* CSS Variables for easy theming */
    :root {
        --primary: #3b82f6;
        --primary-dark: #2563eb;
        --primary-light: #93c5fd;
        --primary-bg: #eff6ff;
        --success: #10b981;
        --success-bg: #d1fae5;
        --warning: #f59e0b;
        --warning-bg: #fef3c7;
        --danger: #ef4444;
        --danger-bg: #fee2e2;
        --bg: #f8fafc;
        --bg-card: #ffffff;
        --bg-hover: #f1f5f9;
        --text: #1e293b;
        --text-muted: #64748b;
        --text-light: #94a3b8;
        --border: #e2e8f0;
        --border-focus: #3b82f6;
        --shadow-sm: 0 1px 2px rgba(0,0,0,0.05);
        --shadow: 0 4px 6px -1px rgba(0,0,0,0.1), 0 2px 4px -1px rgba(0,0,0,0.06);
        --shadow-lg: 0 10px 15px -3px rgba(0,0,0,0.1), 0 4px 6px -2px rgba(0,0,0,0.05);
        --shadow-xl: 0 20px 25px -5px rgba(0,0,0,0.1), 0 10px 10px -5px rgba(0,0,0,0.04);
        --radius-sm: 6px;
        --radius: 10px;
        --radius-lg: 16px;
        --radius-xl: 24px;
        --transition-fast: 150ms ease;
        --transition: 200ms ease;
        --transition-slow: 300ms ease;
    }

    /* Global Styles */
    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }

    .stApp {
        background: var(--bg);
        color: var(--text);
    }

    /* Animation Keyframes */
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeInLeft {
        from { opacity: 0; transform: translateX(-20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes fadeInRight {
        from { opacity: 0; transform: translateX(20px); }
        to { opacity: 1; transform: translateX(0); }
    }
    @keyframes slideDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes scaleIn {
        from { opacity: 0; transform: scale(0.95); }
        to { opacity: 1; transform: scale(1); }
    }
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.02); }
    }
    @keyframes shimmer {
        0% { background-position: -200% 0; }
        100% { background-position: 200% 0; }
    }
    @keyframes spin {
        to { transform: rotate(360deg); }
    }
    @keyframes countUp {
        from { opacity: 0; transform: translateY(10px); }
        to { opacity: 1; transform: translateY(0); }
    }
    @keyframes progressFill {
        from { width: 0%; }
        to { width: var(--progress-width); }
    }

    /* Staggered animation delays */
    .stagger-1 { animation-delay: 50ms; }
    .stagger-2 { animation-delay: 100ms; }
    .stagger-3 { animation-delay: 150ms; }
    .stagger-4 { animation-delay: 200ms; }
    .stagger-5 { animation-delay: 250ms; }
    .stagger-6 { animation-delay: 300ms; }
    .stagger-7 { animation-delay: 350ms; }
    .stagger-8 { animation-delay: 400ms; }

    /* Apply entrance animations */
    .animate-fade-in {
        animation: fadeIn var(--transition-slow) forwards;
        opacity: 0;
    }
    .animate-slide-down {
        animation: slideDown var(--transition-slow) forwards;
        opacity: 0;
    }
    .animate-scale-in {
        animation: scaleIn var(--transition) forwards;
        opacity: 0;
    }

    /* Hero Banner */
    .hero-container {
        background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
        border-radius: var(--radius-xl);
        padding: 3rem 2.5rem;
        margin-bottom: 2.5rem;
        box-shadow: var(--shadow-xl);
        color: white;
        position: relative;
        overflow: hidden;
    }
    .hero-container::before {
        content: '';
        position: absolute;
        top: -50%;
        right: -10%;
        width: 60%;
        height: 200%;
        background: radial-gradient(circle, rgba(255,255,255,0.1) 0%, transparent 70%);
        animation: pulse 8s ease-in-out infinite;
    }
    .hero-container::after {
        content: '';
        position: absolute;
        bottom: -30%;
        left: -20%;
        width: 50%;
        height: 150%;
        background: radial-gradient(circle, rgba(147,197,253,0.15) 0%, transparent 70%);
        animation: pulse 6s ease-in-out infinite reverse;
    }

    .hero-content {
        position: relative;
        z-index: 1;
        max-width: 800px;
    }

    .hero-pill {
        display: inline-block;
        background: rgba(255, 255, 255, 0.18);
        color: #fff;
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 8px 18px;
        border-radius: 999px;
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.06em;
        text-transform: uppercase;
        margin-bottom: 1rem;
        backdrop-filter: blur(10px);
        animation: fadeIn var(--transition-slow) forwards;
    }

    .hero-title {
        font-size: clamp(2rem, 5vw, 3rem);
        font-weight: 800;
        margin: 0 0 1rem 0;
        line-height: 1.1;
        background: linear-gradient(90deg, #ffffff 0%, #e0e7ff 50%, #f0fdf4 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: fadeIn var(--transition-slow) 100ms forwards;
        opacity: 0;
    }

    .hero-subtitle {
        color: rgba(255, 255, 255, 0.92);
        font-size: 1.15rem;
        margin: 0;
        max-width: 700px;
        font-weight: 400;
        line-height: 1.6;
        animation: fadeIn var(--transition-slow) 200ms forwards;
        opacity: 0;
    }

    .demo-badge {
        display: inline-flex;
        align-items: center;
        gap: 0.5rem;
        background: rgba(255, 255, 255, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.3);
        padding: 8px 16px;
        border-radius: 999px;
        font-size: 0.8rem;
        font-weight: 600;
        color: white;
        backdrop-filter: blur(10px);
        animation: fadeIn var(--transition-slow) 300ms forwards;
        opacity: 0;
    }

    /* Stepper Flow */
    .stepper-container {
        display: flex;
        align-items: center;
        justify-content: center;
        gap: 0.5rem;
        margin: 1.5rem 0;
        padding: 1rem;
        background: var(--primary-bg);
        border: 1px solid var(--primary-light);
        border-radius: var(--radius-lg);
    }
    .stepper-step {
        display: flex;
        align-items: center;
        gap: 0.5rem;
        padding: 0.5rem 1rem;
        background: white;
        border-radius: var(--radius);
        box-shadow: var(--shadow-sm);
        transition: all var(--transition);
    }
    .stepper-step.active {
        background: var(--primary);
        color: white;
        box-shadow: var(--shadow);
    }
    .stepper-step.completed {
        background: var(--success-bg);
        color: var(--success);
        border: 1px solid var(--success);
    }
    .stepper-step .step-number {
        width: 24px;
        height: 24px;
        border-radius: 50%;
        display: flex;
        align-items: center;
        justify-content: center;
        font-size: 0.75rem;
        font-weight: 700;
        background: var(--border);
        color: var(--text-muted);
    }
    .stepper-step.active .step-number {
        background: white;
        color: var(--primary);
    }
    .stepper-step.completed .step-number {
        background: var(--success);
        color: white;
    }
    .stepper-step .step-label {
        font-size: 0.8rem;
        font-weight: 600;
    }
    .stepper-arrow {
        color: var(--primary-light);
        font-size: 1.25rem;
    }

    /* Cards */
    .card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 1.75rem;
        margin-bottom: 1.25rem;
        box-shadow: var(--shadow-sm);
        transition: box-shadow var(--transition), transform var(--transition), border-color var(--transition);
        animation: fadeIn var(--transition-slow) forwards;
        opacity: 0;
    }
    .card:hover {
        box-shadow: var(--shadow);
        transform: translateY(-2px);
        border-color: var(--primary-light);
    }

    .card-header {
        font-size: 1.1rem;
        font-weight: 700;
        color: var(--text);
        margin-bottom: 1.25rem;
        padding-bottom: 0.75rem;
        border-bottom: 1px solid var(--border);
        display: flex;
        align-items: center;
        gap: 0.5rem;
    }

    /* Metric Cards */
    .metric-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 1.5rem;
        text-align: center;
        transition: all var(--transition);
        position: relative;
        overflow: hidden;
        animation: fadeIn var(--transition-slow) forwards;
        opacity: 0;
    }
    .metric-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, var(--primary), var(--success));
        transform: scaleX(0);
        transform-origin: left;
        transition: transform var(--transition-slow);
    }
    .metric-card:hover {
        box-shadow: var(--shadow-lg);
        transform: translateY(-4px);
        border-color: var(--primary-light);
    }
    .metric-card:hover::before {
        transform: scaleX(1);
    }

    .metric-value {
        font-size: 2.5rem;
        font-weight: 800;
        color: var(--primary);
        margin: 0.25rem 0;
        line-height: 1;
        font-variant-numeric: tabular-nums;
    }

    .metric-label {
        font-size: 0.75rem;
        color: var(--text-muted);
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
    }

    .metric-card.status-card .metric-value {
        font-size: 1rem;
        padding: 6px 16px;
        border-radius: 999px;
        display: inline-block;
        font-weight: 700;
    }

    /* Status Badges */
    .badge {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 4px 12px;
        border-radius: 999px;
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        border: 1px solid transparent;
        transition: all var(--transition-fast);
    }
    .badge-confirmed {
        background: var(--success-bg);
        color: #065f46;
        border-color: #a7f3d0;
    }
    .badge-ambiguous {
        background: var(--warning-bg);
        color: #92400e;
        border-color: #fde68a;
    }
    .badge-missing {
        background: var(--danger-bg);
        color: #991b1b;
        border-color: #fecaca;
    }
    .badge-info {
        background: var(--primary-bg);
        color: #1e40af;
        border-color: #bfdbfe;
    }

    .badge.dot::before {
        content: '';
        width: 6px;
        height: 6px;
        border-radius: 50%;
        background: currentColor;
    }

    /* Evidence Quote */
    .evidence-quote {
        margin-top: 0.75rem;
        padding: 0.875rem 1rem;
        border-left: 4px solid var(--primary);
        background: var(--primary-bg);
        border-radius: 0 var(--radius) var(--radius) 0;
        font-size: 0.875rem;
        color: #3730a3;
        font-style: italic;
        line-height: 1.6;
        animation: fadeIn var(--transition) forwards;
        opacity: 0;
    }

    /* Requirement Items */
    .req-item {
        background: var(--bg);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1.25rem;
        margin-bottom: 0.875rem;
        transition: all var(--transition);
        animation: fadeIn var(--transition-slow) forwards;
        opacity: 0;
    }
    .req-item:hover {
        border-color: var(--primary-light);
        box-shadow: var(--shadow-sm);
        transform: translateX(4px);
    }

    .req-title {
        font-weight: 600;
        color: var(--text);
        margin-bottom: 0.5rem;
        font-size: 0.95rem;
    }

    .req-category {
        font-size: 0.7rem;
        font-weight: 600;
        padding: 3px 10px;
        border-radius: 999px;
        display: inline-block;
        margin-bottom: 0.625rem;
        text-transform: uppercase;
        letter-spacing: 0.03em;
    }
    .cat-deliverable { background: var(--primary-bg); color: #1e40af; border: 1px solid #bfdbfe; }
    .cat-feature { background: #e0e7ff; color: #3730a3; border: 1px solid #c7d2fe; }
    .cat-timeline { background: var(--warning-bg); color: #92400e; border: 1px solid #fde68a; }
    .cat-audience { background: #fce7f3; color: #9d174d; border: 1px solid #fbcfe8; }
    .cat-constraint { background: #f3f4f6; color: #374151; border: 1px solid #e5e7eb; }
    .cat-content { background: var(--success-bg); color: #065f46; border: 1px solid #a7f3d0; }
    .cat-general { background: #f1f5f9; color: #475569; border: 1px solid #e2e8f0; }

    /* Questions */
    .question-item {
        background: var(--bg);
        border: 1px solid var(--border);
        border-left: 4px solid var(--primary);
        border-radius: var(--radius);
        padding: 1.25rem;
        margin-bottom: 0.875rem;
        transition: all var(--transition);
        animation: fadeIn var(--transition-slow) forwards;
        opacity: 0;
    }
    .question-item:hover {
        border-left-color: var(--success);
        box-shadow: var(--shadow-sm);
        background: var(--bg-card);
    }

    .question-header {
        display: flex;
        align-items: center;
        gap: 0.75rem;
        margin-bottom: 0.75rem;
        flex-wrap: wrap;
    }

    .question-priority {
        font-size: 0.65rem;
        font-weight: 700;
        padding: 4px 10px;
        border-radius: 999px;
        text-transform: uppercase;
        letter-spacing: 0.04em;
    }
    .priority-high { background: var(--danger-bg); color: #991b1b; border: 1px solid #fecaca; }
    .priority-medium { background: var(--warning-bg); color: #92400e; border: 1px solid #fde68a; }
    .priority-low { background: var(--success-bg); color: #065f46; border: 1px solid #a7f3d0; }

    .question-category {
        font-size: 0.7rem;
        font-weight: 500;
        padding: 3px 10px;
        border-radius: 999px;
        background: var(--primary-bg);
        color: #1e40af;
        border: 1px solid #bfdbfe;
        text-transform: uppercase;
        letter-spacing: 0.02em;
    }

    .question-text {
        font-size: 0.95rem;
        color: var(--text);
        line-height: 1.6;
    }

    /* Primary Button */
    .stButton > button[kind="primary"] {
        background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
        border: none;
        border-radius: var(--radius);
        font-weight: 600;
        padding: 1rem 2.5rem;
        font-size: 1.05rem;
        box-shadow: 0 4px 14px rgba(59, 130, 246, 0.35);
        transition: all var(--transition);
        position: relative;
        overflow: hidden;
    }
    .stButton > button[kind="primary"]::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.2), transparent);
        transition: left var(--transition-slow);
    }
    .stButton > button[kind="primary"]:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 24px rgba(59, 130, 246, 0.45);
    }
    .stButton > button[kind="primary"]:hover::before {
        left: 100%;
    }
    .stButton > button[kind="primary"]:active {
        transform: translateY(0);
    }
    .stButton > button[kind="primary"]:disabled {
        opacity: 0.5;
        cursor: not-allowed;
        transform: none;
    }

    /* Secondary Button */
    .stButton > button:not([kind="primary"]) {
        background: var(--bg-card);
        border: 1px solid var(--border);
        color: var(--text);
        border-radius: var(--radius);
        font-weight: 500;
        padding: 0.75rem 1.5rem;
        font-size: 0.95rem;
        transition: all var(--transition);
    }
    .stButton > button:not([kind="primary"]):hover {
        background: var(--bg-hover);
        border-color: var(--primary);
        color: var(--primary);
        transform: translateY(-1px);
    }

    /* Input Area */
    .stTextArea textarea {
        border-radius: var(--radius) !important;
        border: 2px solid var(--border) !important;
        font-family: 'Inter', 'Monospace' !important;
        font-size: 0.95rem !important;
        line-height: 1.6 !important;
        transition: all var(--transition) !important;
        background: var(--bg-card) !important;
    }
    .stTextArea textarea:focus {
        border-color: var(--border-focus) !important;
        box-shadow: 0 0 0 4px var(--primary-bg) !important;
    }

    .stTextArea label {
        font-weight: 600 !important;
        color: var(--text) !important;
    }

    /* Selectbox */
    .stSelectbox > div > div {
        border-radius: var(--radius) !important;
        border: 2px solid var(--border) !important;
        transition: all var(--transition) !important;
    }
    .stSelectbox > div > div:focus-within {
        border-color: var(--border-focus) !important;
        box-shadow: 0 0 0 4px var(--primary-bg) !important;
    }

    /* Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 6px;
        background: transparent;
        padding: 4px;
        border-radius: var(--radius);
        background: var(--bg);
        border: 1px solid var(--border);
    }
    .stTabs [data-baseweb="tab"] {
        background: transparent !important;
        border: none !important;
        border-radius: var(--radius) !important;
        padding: 0.875rem 1.5rem !important;
        font-weight: 600 !important;
        color: var(--text-muted) !important;
        transition: all var(--transition) !important;
    }
    .stTabs [data-baseweb="tab"]:hover {
        color: var(--text) !important;
        background: var(--bg-hover) !important;
    }
    .stTabs [aria-selected="true"] {
        background: var(--primary) !important;
        color: white !important;
        box-shadow: var(--shadow) !important;
    }

    /* Download Buttons */
    .stDownloadButton > button {
        background: var(--bg-card) !important;
        border: 1px solid var(--border) !important;
        color: var(--primary) !important;
        border-radius: var(--radius) !important;
        font-weight: 600 !important;
        padding: 0.75rem 1.25rem !important;
        transition: all var(--transition) !important;
    }
    .stDownloadButton > button:hover {
        background: var(--primary-bg) !important;
        border-color: var(--primary) !important;
        transform: translateY(-1px) !important;
        box-shadow: var(--shadow-sm) !important;
    }

    /* Progress Bar Enhancement */
    .stProgress > div > div {
        border-radius: 999px !important;
        background: linear-gradient(90deg, var(--primary), var(--success)) !important;
        height: 10px !important;
        position: relative;
        overflow: hidden;
    }
    .stProgress > div > div::after {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        bottom: 0;
        right: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.3), transparent);
        animation: shimmer 2s infinite;
    }

    /* Spinner */
    .stSpinner > div {
        border-top-color: var(--primary) !important;
    }

    /* Alert/Info */
    .stAlert {
        border-radius: var(--radius) !important;
        border: 1px solid !important;
    }
    .stAlert[data-baseweb="notification"] {
        background: var(--primary-bg) !important;
        border-color: var(--primary-light) !important;
    }

    /* Sidebar */
    .css-1d391kg, [data-testid="stSidebar"] {
        background: var(--bg-card) !important;
        border-right: 1px solid var(--border) !important;
    }
    [data-testid="stSidebar"] .stMarkdown {
        color: var(--text) !important;
    }

    /* Divider */
    hr {
        border: none;
        border-top: 1px solid var(--border);
        margin: 2rem 0;
    }

    /* Scrollbar */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: var(--bg);
    }
    ::-webkit-scrollbar-thumb {
        background: var(--border);
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: var(--text-light);
    }

    /* Empty State */
    .empty-state {
        text-align: center;
        padding: 3rem 2rem;
        color: var(--text-muted);
    }
    .empty-state-icon {
        font-size: 3rem;
        margin-bottom: 1rem;
        opacity: 0.5;
    }

    /* Loading Skeleton */
    .skeleton {
        background: linear-gradient(90deg, var(--border) 25%, var(--bg-hover) 50%, var(--border) 75%);
        background-size: 200% 100%;
        animation: shimmer 1.5s infinite;
        border-radius: var(--radius);
    }

    /* Copy Button */
    #copy-btn {
        transition: all var(--transition) !important;
    }
    #copy-btn:hover {
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 16px rgba(16, 185, 129, 0.4) !important;
    }
    #copy-btn:active {
        transform: translateY(0) !important;
    }

    /* Animations for results view */
    .results-enter {
        animation: fadeIn var(--transition-slow) forwards;
    }

    /* Sample card */
    .sample-card {
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1rem;
        margin-bottom: 0.75rem;
        cursor: pointer;
        transition: all var(--transition);
    }
    .sample-card:hover {
        border-color: var(--primary);
        background: var(--primary-bg);
        transform: translateX(4px);
    }
    .sample-card.selected {
        border-color: var(--primary);
        background: var(--primary-bg);
        box-shadow: 0 0 0 2px var(--primary-bg);
    }

    /* Toast/Notification */
    .toast {
        position: fixed;
        bottom: 2rem;
        right: 2rem;
        background: var(--bg-card);
        border: 1px solid var(--border);
        border-radius: var(--radius);
        padding: 1rem 1.5rem;
        box-shadow: var(--shadow-xl);
        z-index: 1000;
        animation: slideInRight 0.3s ease;
        display: flex;
        align-items: center;
        gap: 0.75rem;
    }
    @keyframes slideInRight {
        from { opacity: 0; transform: translateX(100px); }
        to { opacity: 1; transform: translateX(0); }
    }

    /* Responsive */
    @media (max-width: 768px) {
        .hero-container {
            padding: 2rem 1.5rem;
        }
        .metric-value {
            font-size: 2rem;
        }
        .stTabs [data-baseweb="tab"] {
            padding: 0.75rem 1rem !important;
            font-size: 0.875rem !important;
        }
    }

    /* Reduced Motion */
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation-duration: 0.01ms !important;
            animation-iteration-count: 1 !important;
            transition-duration: 0.01ms !important;
        }
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)

# --- SESSION STATE INITIALIZATION ---
def clear_analysis_state():
    """Clear all analysis-related session state for a fresh start."""
    keys_to_clear = [
        "analysis_result", "editable_brief", "score_data", "tier", "breakdown",
        "suggestions", "show_results", "questionnaire", "client_responses",
        "questionnaire_submitted", "risk_flags", "cost_estimate", "scope_simulation",
        "client_portal", "client_questionnaire", "base_analysis"
    ]
    for key in keys_to_clear:
        if key in st.session_state:
            del st.session_state[key]


if "request_input" not in st.session_state:
    st.session_state.request_input = ""
if "analysis_result" not in st.session_state:
    st.session_state.analysis_result = None
if "editable_brief" not in st.session_state:
    st.session_state.editable_brief = ""
if "score_data" not in st.session_state:
    st.session_state.score_data = None
if "tier" not in st.session_state:
    st.session_state.tier = ""
if "breakdown" not in st.session_state:
    st.session_state.breakdown = []
if "suggestions" not in st.session_state:
    st.session_state.suggestions = []
if "show_results" not in st.session_state:
    st.session_state.show_results = False
if "selected_sample" not in st.session_state:
    st.session_state.selected_sample = None
if "toast" not in st.session_state:
    st.session_state.toast = None
# New: Questionnaire system state
if "questionnaire" not in st.session_state:
    st.session_state.questionnaire = None
if "client_responses" not in st.session_state:
    st.session_state.client_responses = {}
if "questionnaire_submitted" not in st.session_state:
    st.session_state.questionnaire_submitted = False
# New: Risk flags state
if "risk_flags" not in st.session_state:
    st.session_state.risk_flags = []


def load_sample_callback(sample_key: str) -> None:
    st.session_state.request_input = SAMPLE_REQUESTS[sample_key]
    st.session_state.selected_sample = sample_key
    st.session_state.toast = ("✨ Sample loaded!", "success")


def show_toast(message: str, type_: str = "info"):
    st.session_state.toast = (message, type_)


def render_copy_button(text_to_copy: str, button_label: str = "📋 Copy Brief to Clipboard") -> None:
    """Render reliable browser-side clipboard copy button."""
    js_text = json.dumps(text_to_copy).replace("<", "\\u003c")
    html_code = f"""
    <div style="display:flex;align-items:center;gap:10px;">
        <button id="copy-btn" onclick="copyBrief()" style="
            background: linear-gradient(135deg, var(--success) 0%, #059669 100%);
            color: white;
            border: none;
            border-radius: 10px;
            padding: 10px 20px;
            font-family: Inter, sans-serif;
            font-size: 14px;
            font-weight: 600;
            cursor: pointer;
            box-shadow: 0 4px 14px rgba(16, 185, 129, 0.35);
            transition: all 200ms ease;
        ">{button_label}</button>
        <span id="copy-status" style="color:var(--success);font-family:Inter,sans-serif;font-size:13px;font-weight:500;"></span>
    </div>
    <script>
        function copyBrief() {{
            const text = {js_text};
            const btn = document.getElementById('copy-btn');
            const status = document.getElementById('copy-status');
            const original = btn.innerText;
            navigator.clipboard.writeText(text).then(() => {{
                btn.style.transform = 'scale(0.98)';
                status.innerText = 'Copied! ✓';
                setTimeout(() => {{
                    btn.style.transform = '';
                    status.innerText = '';
                }}, 2500);
            }}).catch(err => {{
                status.innerText = 'Failed';
                console.error(err);
            }});
        }}
    </script>
    """
    components.html(html_code, height=52)


# --- QUESTIONNAIRE HELPER FUNCTIONS ---
def _get_select_options(category: str) -> list:
    """Get select options for a category."""
    options_map = {
        "Constraints": ["₹50K-1L", "₹1L-3L", "₹3L-5L", "₹5L-10L", "₹10L+", "$1K-5K", "$5K-15K", "$15K-30K", "$30K+"],
        "Technical": ["React/Next.js", "Vue/Nuxt", "Flutter", "React Native", "WordPress", "Shopify", "Custom Backend", "No Preference"],
        "Budget": ["Under ₹50K / $500", "₹50K-1L / $500-1K", "₹1L-3L / $1K-3K", "₹3L-5L / $3K-5K", "₹5L+ / $5K+"],
        "Design": ["Minimalist", "Modern/Trendy", "Corporate/Professional", "Creative/Bold", "Follow Brand Guidelines"],
        "Timeline": ["ASAP (1-2 weeks)", "1 Month", "2-3 Months", "3-6 Months", "Flexible"],
        "Platform": ["Web Only", "iOS App", "Android App", "Both iOS & Android", "Cross-platform (Flutter/React Native)", "Progressive Web App"]
    }
    return options_map.get(category, ["Option 1", "Option 2", "Option 3"])


def _get_multiselect_options(category: str) -> list:
    """Get multiselect options for a category."""
    options_map = {
        "Deliverables": ["Responsive Website", "Mobile App (iOS)", "Mobile App (Android)", "Admin Dashboard", "API/Backend", "Design System", "Documentation", "Deployment Setup"],
        "Features": ["User Authentication", "Payment Gateway", "Booking System", "Real-time Chat", "Notifications", "Analytics Dashboard", "Multi-language", "Offline Mode", "Social Login", "Search/Filter"],
        "Constraints": ["GDPR Compliance", "HIPAA Compliance", "PCI DSS", "Accessibility (WCAG)", "Multi-region", "Data Residency"],
        "Technical": ["REST API", "GraphQL", "WebSockets", "Serverless", "Containerized (Docker)", "CI/CD Pipeline", "Monitoring/Logging"]
    }
    return options_map.get(category, ["Feature 1", "Feature 2", "Feature 3"])


def _get_checkbox_options(category: str) -> list:
    """Get checkbox options for a category."""
    options_map = {
        "Responsibilities": ["Client provides copy/content", "Client provides images/assets", "Client provides brand guidelines", "Agency writes copy", "Agency designs UI/UX", "Agency handles hosting setup", "Agency manages domain/DNS", "Client approves designs at each stage", "Client provides test accounts/data"],
        "Content": ["We have all content ready", "Need help writing copy", "Need product photography", "Need translation/localization", "Content will be provided in phases"],
        "Design": ["Have brand guidelines", "Have logo files", "Have color palette", "Have typography preferences", "Need design from scratch", "Have reference sites", "Need mobile-first design"]
    }
    return options_map.get(category, ["Option 1", "Option 2", "Option 3"])


# --- SIDEBAR NAVIGATION & CONFIGURATION ---
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:1.5rem 1rem 2rem;">
        <div style="font-size:2rem;margin-bottom:0.5rem;">⚡</div>
        <div style="font-size:1.5rem;font-weight:800;background:linear-gradient(135deg,#3b82f6,#10b981);-webkit-background-clip:text;-webkit-text-fill-color:transparent;">BriefReady</div>
        <div style="color:#64748b;font-size:0.85rem;margin-top:0.25rem;">Scope Intelligence Platform</div>
        <div style="margin-top:1rem;padding-top:1rem;border-top:1px solid var(--border);font-size:0.75rem;color:var(--text-light);">
            Transform vague requests → Structured scope intelligence
        </div>
    </div>
    """, unsafe_allow_html=True)
    st.markdown("---")

    nav_section = st.radio(
        "Navigation",
        ["🚀 Brief Generator", "🏗️ Architecture & Tech", "🧪 User Testing & Docs"],
        index=0,
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("### 🔑 Gemini API Setup")
    
    # Load key from .env or Streamlit secrets (never expose in UI)
    env_key = ""
    try:
        env_key = st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        env_key = os.getenv("GEMINI_API_KEY", "")
    
    # Show status only, not the key
    if env_key:
        st.success("✅ API Key loaded from environment")
    else:
        st.warning("⚠️ No API key found in .env or secrets")
    
    # Optional override - empty by default for security
    user_api_key = st.text_input(
        "Override API Key (optional)",
        value="",
        type="password",
        placeholder="Enter to override environment key...",
        help="Leave empty to use key from .env file or Streamlit secrets.",
    )
    
    # Use env key if no override provided
    effective_api_key = user_api_key.strip() if user_api_key.strip() else env_key

    st.markdown("---")
    st.markdown("### 🛡️ Anti-Assumption Rule")
    st.info(
        "BriefReady **never** presents guesses as confirmed facts. "
        "Every confirmed item is backed by a verbatim quote from the client."
    )

    if st.session_state.analysis_result:
        st.markdown("---")
        st.markdown("### 📊 Quick Stats")
        confirmed = len(st.session_state.analysis_result.get("confirmed_requirements", []))
        ambiguous = len(st.session_state.analysis_result.get("ambiguous_requirements", []))
        missing = len(st.session_state.analysis_result.get("missing_information", []))
        questions = len(st.session_state.analysis_result.get("client_questions", []))
        c1, c2 = st.columns(2)
        c1.metric("✅ Confirmed", confirmed)
        c1.metric("⚠️ Ambiguous", ambiguous)
        c2.metric("❌ Missing", missing)
        c2.metric("❓ Questions", questions)

    # Version History
    st.markdown("---")
    st.markdown("### 📜 Version History")
    current_version = get_current_version()
    st.caption(f"Current: **v{current_version}**")

    with st.expander("📋 View Changelog", expanded=False):
        history = get_version_history(10)
        for entry in history:
            st.markdown(f"""
            **v{entry['version']}** — {entry['date']}  
            *by {entry['author']}*
            """)
            for change in entry.get('changes', []):
                st.markdown(f"- {change}")
            st.markdown("---")


# --- TOAST NOTIFICATION ---
if st.session_state.toast:
    message, type_ = st.session_state.toast
    bg_color = {"success": "#d1fae5", "error": "#fee2e2", "info": "#dbeafe"}.get(type_, "#dbeafe")
    border_color = {"success": "#a7f3d0", "error": "#fecaca", "info": "#bfdbfe"}.get(type_, "#bfdbfe")
    text_color = {"success": "#065f46", "error": "#991b1b", "info": "#1e40af"}.get(type_, "#1e40af")
    icon = {"success": "✅", "error": "❌", "info": "ℹ️"}.get(type_, "ℹ️")
    st.markdown(f"""
    <div class="toast" style="background:{bg_color};border-color:{border_color};color:{text_color};">
        <span style="font-size:1.25rem;">{icon}</span>
        <span style="font-weight:500;">{message}</span>
    </div>
    <script>
        setTimeout(() => {{
            const toast = document.querySelector('.toast');
            if (toast) toast.style.display = 'none';
        }}, 3000);
    </script>
    """, unsafe_allow_html=True)
    st.session_state.toast = None


# --- HERO HEADER ---
st.markdown(
    """
    <div class="hero-container">
        <div class="hero-content">
            <div class="hero-pill">Scope Intelligence Platform • Powered by Gemini Flash</div>
            <h1 class="hero-title">BriefReady</h1>
            <p class="hero-subtitle">
                Transform vague client conversations into structured scope intelligence.
                From raw messages to verified requirements, risk flags, cost estimates & actionable briefs.
            </p>
            <div style="margin-top: 1.5rem; display: flex; gap: 0.75rem; flex-wrap: wrap; justify-content: center;">
                <span class="demo-badge">🎯 Live Demo: Enter Message → AI Analysis → Export Brief</span>
            </div>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

# =========================================================
# VIEW 1: MAIN BRIEF GENERATOR WORKSPACE
# =========================================================
if nav_section == "🚀 Brief Generator":
    if not st.session_state.show_results:
        # --- INPUT VIEW ---
        # Stepper flow indicator
        st.markdown("""
        <div class="stepper-container">
            <div class="stepper-step active">
                <span class="step-number">1</span>
                <span class="step-label">Enter Message</span>
            </div>
            <span class="stepper-arrow">→</span>
            <div class="stepper-step">
                <span class="step-number">2</span>
                <span class="step-label">AI Analysis</span>
            </div>
            <span class="stepper-arrow">→</span>
            <div class="stepper-step">
                <span class="step-number">3</span>
                <span class="step-label">Review & Export</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col_input, col_samples = st.columns([2.2, 1], gap="large")

        with col_input:
            st.markdown('<div class="card animate-fade-in stagger-1">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">📝 Step 1: Enter Client Message</div>', unsafe_allow_html=True)
            st.caption("Paste the raw, unstructured client message (email, WhatsApp, Slack, meeting notes, etc.)")

            request_text = st.text_area(
                "Project Request",
                value=st.session_state.request_input,
                height=220,
                placeholder="e.g., Hi! We need a modern, simple website for our consulting firm ASAP. It should look professional and user-friendly, work fast on phones, and have a contact form so clients can reach out. Let me know how soon you can launch this.",
                label_visibility="collapsed",
                key="request_text_area",
            )

            # Character counter with visual feedback
            char_count = len(request_text)
            if char_count < 10:
                st.caption(f"🔴 {char_count} characters — need at least 10")
            elif char_count < 100:
                st.caption(f"🟡 {char_count} characters — could use more detail")
            else:
                st.caption(f"🟢 {char_count} characters — great detail!")

            # Update session state
            st.session_state.request_input = request_text

            col_btn1, col_btn2 = st.columns([1, 3])
            with col_btn1:
                analyze_clicked = st.button(
                    "🔍 Analyze Requirements",
                    type="primary",
                    use_container_width=True,
                    disabled=not request_text.strip() or char_count < 10,
                )
            with col_btn2:
                if st.button("🗑️ Clear Input", use_container_width=True):
                    st.session_state.request_input = ""
                    st.session_state.analysis_result = None
                    st.session_state.show_results = False
                    st.rerun()

            st.markdown('</div>', unsafe_allow_html=True)

        with col_samples:
            st.markdown('<div class="card animate-fade-in stagger-2">', unsafe_allow_html=True)
            st.markdown("#### 🎯 Quick Demo Samples")
            st.caption("Load a real-world vague inquiry in one click:")

            # Custom styled sample selection
            for i, (key, val) in enumerate(SAMPLE_REQUESTS.items()):
                is_selected = st.session_state.selected_sample == key
                card_class = "sample-card selected" if is_selected else "sample-card"
                preview = val[:100] + "..." if len(val) > 100 else val
                if st.button(f"{key}\n\n{preview}", key=f"sample_{i}", use_container_width=True):
                    load_sample_callback(key)
                    st.rerun()

            st.markdown("---")
            st.markdown("**How Completeness is Scored:**")
            st.markdown(
                "- **Timeline** (20%)\n"
                "- **Deliverables** (25%)\n"
                "- **Core Features** (25%)\n"
                "- **Responsibilities** (15%)\n"
                "- **Constraints** (15%)"
            )
            st.markdown('</div>', unsafe_allow_html=True)

        # --- ANALYZE BUTTON HANDLER ---
        if analyze_clicked:
            if not request_text or len(request_text.strip()) < 10:
                st.error("Please enter a project request with at least 10 characters.")
            else:
                resolved_key = effective_api_key.strip()
                if not resolved_key:
                    st.error("⚠️ Missing Gemini API Key. Add it to .env file or Streamlit secrets.")
                else:
                    # CLEAR ALL PREVIOUS STATE before new analysis
                    clear_analysis_state()
                    
                    # Show loading animation with step progress
                    progress_placeholder = st.empty()
                    status_placeholder = st.empty()
                    
                    steps = [
                        ("🔍", "Analyzing client message with Gemini Flash..."),
                        ("📋", "Extracting requirements & evidence..."),
                        ("📊", "Scoring completeness & detecting risks..."),
                        ("💰", "Estimating cost & timeline..."),
                        ("📄", "Generating professional brief..."),
                    ]
                    
                    for i, (icon, text) in enumerate(steps):
                        progress_placeholder.markdown(f"""
                        <div style="text-align:center;padding:3rem;">
                            <div style="font-size:3rem;margin-bottom:1rem;">{icon}</div>
                            <div style="font-size:1.25rem;font-weight:600;margin-bottom:0.5rem;">Step {i+1} of {len(steps)}</div>
                            <div style="color:#64748b;">{text}</div>
                            <div style="margin-top:1.5rem;">
                                <div style="background:#e2e8f0;border-radius:999px;height:8px;width:100%;overflow:hidden;">
                                    <div style="background:linear-gradient(90deg,#3b82f6,#10b981);height:100%;width:{(i+1)*100//len(steps)}%;transition:width 0.5s ease;"></div>
                                </div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                        time.sleep(0.3)  # Small delay for visual effect
                    
                    try:
                        analysis = analyze_project_request(request_text, api_key=resolved_key)
                        
                        # Generate risk flags
                        risk_flags = generate_risk_flags(analysis)
                        
                        score, tier, breakdown = calculate_completeness_score(analysis)
                        suggestions = get_improvement_suggestions(breakdown)
                        
                        st.session_state.analysis_result = analysis
                        st.session_state.base_analysis = analysis
                        st.session_state.risk_flags = risk_flags
                        st.session_state.score_data = score
                        st.session_state.tier = tier
                        st.session_state.breakdown = breakdown
                        st.session_state.suggestions = suggestions
                        
                        # Store original request for display
                        analysis["original_request"] = request_text
                        
                        # Build brief
                        brief = build_editable_brief(analysis, score, tier, breakdown, suggestions)
                        st.session_state.editable_brief = brief
                        
                        st.session_state.show_results = True
                        st.rerun()
                    
                    except ValueError as e:
                        st.error(f"❌ Input Error: {e}")
                    except RuntimeError as e:
                        st.error(f"❌ API Error: {e}")
                    except Exception as e:
                        st.error(f"❌ Unexpected Error: {type(e).__name__}: {e}")

    else:
        # --- RESULTS VIEW WITH TABS ---
        analysis = st.session_state.analysis_result
        score = st.session_state.score_data
        tier = st.session_state.tier
        breakdown = st.session_state.breakdown
        suggestions = st.session_state.suggestions
        brief = st.session_state.editable_brief

        # Tier styling
        tier_styles = {
            "Ready for Review": {"color": "#065f46", "bg": "#d1fae5", "icon": "✅"},
            "Nearly Ready": {"color": "#1e40af", "bg": "#dbeafe", "icon": "🟢"},
            "Needs Clarification": {"color": "#92400e", "bg": "#fef3c7", "icon": "🟡"},
            "Not Ready": {"color": "#991b1b", "bg": "#fee2e2", "icon": "🔴"},
        }
        ts = tier_styles.get(tier, {"color": "#374151", "bg": "#f3f4f6", "icon": "⚪"})

        # Top metric row with animated entrance
        cols = st.columns(6)
        metric_data = [
            ("Overall Readiness", f"{score}%", "📊", f"{ts['color']}", ts['bg']),
            ("Confirmed", str(len(analysis.get("confirmed_requirements", []))), "✅", "#059669", "#d1fae5"),
            ("Ambiguous", str(len(analysis.get("ambiguous_requirements", []))), "⚠️", "#d97706", "#fef3c7"),
            ("Missing", str(len(analysis.get("missing_information", []))), "❌", "#dc2626", "#fee2e2"),
            ("Questions", str(len(analysis.get("client_questions", []))), "❓", "#2563eb", "#dbeafe"),
            ("Status", f"{ts['icon']} {tier}", "🏷️", ts['color'], ts['bg']),
        ]
        for i, (label, value, icon, color, bg) in enumerate(metric_data):
            with cols[i]:
                st.markdown(f"""
                <div class="metric-card animate-fade-in stagger-{i+1}" style="--progress-width: {score}%;">
                    <div class="metric-value" style="color: {color};">{value}</div>
                    <div class="metric-label">{label}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("---")

        # Original Client Message Section
        st.markdown('<div class="card animate-fade-in stagger-1">', unsafe_allow_html=True)
        st.markdown('<div class="card-header">📄 Original Client Message</div>', unsafe_allow_html=True)
        original_text = escape_html(analysis.get("original_request", ""))
        st.markdown(f"""
        <div style="background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.5rem; font-family: 'Inter', sans-serif; line-height: 1.7; color: var(--text); white-space: pre-wrap;">
            {original_text}
        </div>
        """, unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown("---")

        # Tabs with animation
        tab1, tab2, tab3, tab4, tab5, tab6, tab7, tab8, tab9, tab10, tab11, tab12 = st.tabs([
            "📊 Overview",
            "✅ Confirmed",
            "⚠️ Ambiguous",
            "❌ Missing",
            "❓ Questions",
            "📋 Deliverables",
            "📄 Final Brief",
            "💬 Client Q&A",
            "🚩 Risk Flags",
            "💰 Cost & Timeline",
            "🔮 Scope Drift Simulator",
            "🔗 Client Portal",
        ])

        # --- TAB 1: OVERVIEW DASHBOARD ---
        with tab1:
            col_left, col_right = st.columns([2, 1], gap="large")

            with col_left:
                st.markdown('<div class="card animate-fade-in stagger-1">', unsafe_allow_html=True)
                st.markdown('<div class="card-header">📈 Category Scores</div>', unsafe_allow_html=True)

                for i, item in enumerate(breakdown):
                    cat_name = item["Category"]
                    status = item["Status"]
                    earned = item["Earned"]
                    max_val = item["Max"]
                    pct = (earned / max_val * 100) if max_val > 0 else 0

                    status_badge_map = {
                        "Complete": '<span class="badge badge-confirmed dot">Complete</span>',
                        "Partial": '<span class="badge badge-ambiguous dot">Partial</span>',
                        "Missing": '<span class="badge badge-missing dot">Missing</span>',
                    }
                    status_badge = status_badge_map.get(status, status)

                    st.markdown(f"**{cat_name}** {status_badge}", unsafe_allow_html=True)
                    st.progress(pct / 100, text=f"{earned}/{max_val} pts ({pct:.0f}%)")
                    st.caption(item["Reason"])
                    st.markdown("")

                st.markdown('</div>', unsafe_allow_html=True)

            with col_right:
                st.markdown('<div class="card animate-fade-in stagger-2">', unsafe_allow_html=True)
                st.markdown('<div class="card-header">💡 Improvement Suggestions</div>', unsafe_allow_html=True)

                if suggestions:
                    for i, s in enumerate(suggestions, 1):
                        st.markdown(f"""
                        <div class="req-item animate-fade-in stagger-{min(i, 8)}" style="margin-bottom: 0.5rem; padding: 0.875rem;">
                            <div style="display:flex;align-items:flex-start;gap:0.75rem;">
                                <span style="background:var(--primary-bg);color:var(--primary);border-radius:50%;width:24px;height:24px;display:flex;align-items:center;justify-content:center;font-size:0.75rem;font-weight:700;flex-shrink:0;">{i}</span>
                                <span style="color:var(--text);line-height:1.5;">{s}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                else:
                    st.success("🎉 All categories are complete!")

                st.markdown('</div>', unsafe_allow_html=True)

                st.markdown('<div class="card animate-fade-in stagger-3">', unsafe_allow_html=True)
                st.markdown('<div class="card-header">📋 Project Summary</div>', unsafe_allow_html=True)
                st.write(analysis.get("project_summary", "_No summary available._"))
                st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 2: CONFIRMED REQUIREMENTS ---
        with tab2:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">✅ Confirmed Requirements (Fact-Verified)</div>', unsafe_allow_html=True)

            confirmed = analysis.get("confirmed_requirements", [])
            if confirmed:
                for idx, item in enumerate(confirmed, 1):
                    cat = item.get("category", "General").lower()
                    cat_class = f"cat-{cat}" if cat in ["deliverable", "feature", "timeline", "audience", "constraint", "content"] else "cat-general"
                    evidence = escape_html(item.get("evidence", ""))
                    item_text = escape_html(item.get("item", ""))
                    verified = item.get("evidence_verified", False)
                    verified_badge = '<span class="badge badge-confirmed">✓ Verified</span>' if verified else '<span class="badge badge-missing">⚠ Unverified</span>'
                    st.markdown(
                        f'<div class="req-item animate-fade-in stagger-{min(idx, 8)}">'
                        f'<div class="req-title">{idx}. {item_text} {verified_badge}</div>'
                        f'<span class="req-category {cat_class}">{escape_html(item.get("category", "General"))}</span>'
                        f'<div class="evidence-quote">"{evidence}"</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown("""
                <div class="empty-state">
                    <div class="empty-state-icon">📝</div>
                    <div style="font-weight:600;margin-bottom:0.5rem;">No confirmed requirements yet</div>
                    <div style="font-size:0.9rem;">The client's message may be too vague. Try adding more specific details.</div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 3: AMBIGUOUS REQUIREMENTS ---
        with tab3:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">⚠️ Ambiguous Requirements (Need Clarification)</div>', unsafe_allow_html=True)

            ambiguous = analysis.get("ambiguous_requirements", [])
            if ambiguous:
                for idx, item in enumerate(ambiguous, 1):
                    item_text = escape_html(item.get("item", ""))
                    evidence = escape_html(item.get("evidence", ""))
                    why_ambiguous = escape_html(item.get("why_ambiguous", ""))
                    verified = item.get("evidence_verified", False)
                    verified_badge = '<span class="badge badge-confirmed">✓ Quote Verified</span>' if verified else '<span class="badge badge-missing">⚠ Quote Unverified</span>'
                    st.markdown(
                        f'<div class="req-item animate-fade-in stagger-{min(idx, 8)}">'
                        f'<div class="req-title">{idx}. {item_text} {verified_badge}</div>'
                        f'<div class="evidence-quote">Quote: "{evidence}"</div>'
                        f'<div style="margin-top:0.5rem;color:#475569;"><strong>Why ambiguous:</strong> {why_ambiguous}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown("""
                <div class="empty-state">
                    <div class="empty-state-icon">✅</div>
                    <div style="font-weight:600;margin-bottom:0.5rem;">No ambiguous statements detected!</div>
                    <div style="font-size:0.9rem;">Great job — the client was clear on all points.</div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 4: MISSING INFORMATION ---
        with tab4:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">❌ Missing Critical Information</div>', unsafe_allow_html=True)

            missing = analysis.get("missing_information", [])
            if missing:
                for idx, item in enumerate(missing, 1):
                    item_text = escape_html(item.get("item", ""))
                    category = escape_html(item.get("category", "Scope"))
                    impact = escape_html(item.get("impact", ""))
                    st.markdown(
                        f'<div class="req-item animate-fade-in stagger-{min(idx, 8)}">'
                        f'<div class="req-title">{idx}. {item_text}</div>'
                        f'<span class="req-category cat-general">{category}</span>'
                        f'<div style="margin-top:0.5rem;color:#475569;"><strong>Impact:</strong> {impact}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.markdown("""
                <div class="empty-state">
                    <div class="empty-state-icon">🎯</div>
                    <div style="font-weight:600;margin-bottom:0.5rem;">No critical missing information!</div>
                    <div style="font-size:0.9rem;">All key areas have been addressed by the client.</div>
                </div>
                """, unsafe_allow_html=True)
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 5: CLIENT QUESTIONS ---
        with tab5:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">❓ Client Clarification Questions</div>', unsafe_allow_html=True)

            questions = analysis.get("client_questions", [])
            if questions:
                for idx, q in enumerate(questions, 1):
                    priority = q.get("priority", "High").lower()
                    prio_class = f"priority-{priority}" if priority in ["high", "medium", "low"] else "priority-high"
                    category = escape_html(q.get("category", "Scope"))
                    question_text = escape_html(q.get("question", ""))
                    question_id = escape_html(q.get("id", ""))
                    id_badge = f'<span class="question-category" style="background:#f1f5f9;color:#475569;">ID: {question_id}</span>' if question_id else ""
                    st.markdown(
                        f'<div class="question-item animate-fade-in stagger-{min(idx, 8)}">'
                        f'<div class="question-header">'
                        f'<span class="question-priority {prio_class}">{escape_html(q.get("priority", "High"))} Priority</span>'
                        f'<span class="question-category">{category}</span>'
                        f'{id_badge}'
                        f'</div>'
                        f'<div class="question-text">{question_text}</div>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No questions generated.")
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 6: DELIVERABLES ---
        with tab6:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">📋 Deliverables Checklist</div>', unsafe_allow_html=True)

            checklist = analysis.get("deliverables_checklist", [])
            if checklist:
                for idx, item in enumerate(checklist):
                    status = item.get("status", "Needs Confirmation")
                    badge_class = "badge-confirmed" if status == "Confirmed" else "badge-ambiguous"
                    icon = "✅" if status == "Confirmed" else "⏳"
                    deliverable = escape_html(item.get("deliverable", ""))
                    st.markdown(
                        f'<div class="req-item animate-fade-in stagger-{min(idx, 8)}" style="display:flex;align-items:center;gap:1rem;">'
                        f'<span style="font-size:1.5rem;">{icon}</span>'
                        f'<span class="badge {badge_class}" style="font-size:0.7rem;">{escape_html(status)}</span>'
                        f'<span style="font-weight:500;color:var(--text);">{deliverable}</span>'
                        f'</div>',
                        unsafe_allow_html=True,
                    )
            else:
                st.info("No deliverables identified yet.")
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 7: FINAL BRIEF ---
        with tab7:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">📄 Final Project Brief (Editable)</div>', unsafe_allow_html=True)

            # Editable brief
            edited_brief = st.text_area(
                "Brief Content (Markdown)",
                value=brief,
                height=500,
                key="editable_brief_area",
            )

            # Update session state if edited
            if edited_brief != brief:
                st.session_state.editable_brief = edited_brief
                brief = edited_brief

            st.markdown("---")

            # Export buttons
            col_export1, col_export2, col_export3, col_export4 = st.columns(4)

            with col_export1:
                st.download_button(
                    "📥 Download .md",
                    data=brief,
                    file_name=f"brief_{analysis.get('project_title', 'project').lower().replace(' ', '_')}.md",
                    mime="text/markdown",
                    use_container_width=True,
                )

            with col_export2:
                plain_text = markdown_to_plain_text(brief)
                st.download_button(
                    "📥 Download .txt",
                    data=plain_text,
                    file_name=f"brief_{analysis.get('project_title', 'project').lower().replace(' ', '_')}.txt",
                    mime="text/plain",
                    use_container_width=True,
                )

            with col_export3:
                try:
                    pdf_bytes = generate_pdf_brief(
                        analysis=analysis,
                        score=score,
                        tier=tier,
                        breakdown=breakdown,
                        suggestions=suggestions,
                        risk_flags=st.session_state.risk_flags
                    )
                    st.download_button(
                        "📥 Download PDF",
                        data=pdf_bytes,
                        file_name=f"brief_{analysis.get('project_title', 'project').lower().replace(' ', '_')}.pdf",
                        mime="application/pdf",
                        use_container_width=True,
                    )
                except Exception as e:
                    st.button("📥 Download PDF", disabled=True, use_container_width=True, help=f"PDF generation failed: {e}")

            with col_export4:
                render_copy_button(brief, "📋 Copy to Clipboard")

            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 8: CLIENT Q&A ---
        with tab8:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">💬 Client Questionnaire — Fill Missing Details</div>', unsafe_allow_html=True)
            
            # Generate questionnaire if not exists
            if st.session_state.questionnaire is None and st.session_state.analysis_result:
                st.session_state.questionnaire = generate_client_questionnaire(st.session_state.analysis_result)
            
            questionnaire = st.session_state.questionnaire
            
            if questionnaire:
                st.markdown(f"""
                <div style="background: var(--primary-bg); border: 1px solid var(--primary-light); border-radius: var(--radius); padding: 1.5rem; margin-bottom: 1.5rem;">
                    <h4 style="margin: 0 0 0.5rem; color: var(--primary-dark);">{escape_html(questionnaire['project_title'])}</h4>
                    <p style="margin: 0; color: var(--text-muted);">{escape_html(questionnaire['intro_message'])}</p>
                </div>
                """, unsafe_allow_html=True)
                
                if not st.session_state.questionnaire_submitted:
                    # Render form
                    with st.form("client_questionnaire_form", clear_on_submit=False):
                        all_responses = {}
                        
                        for section in questionnaire.get("sections", []):
                            st.markdown(f"#### {section['title']}")
                            st.caption(section.get("description", ""))
                            
                            for field in section.get("fields", []):
                                field_id = field["id"]
                                label = field["label"]
                                field_type = field["type"]
                                required = field.get("required", False)
                                help_text = field.get("help_text", "")
                                placeholder = field.get("placeholder", "")
                                validation = field.get("validation", {})
                                
                                required_mark = " *" if required else ""
                                
                                if field_type == "textarea":
                                    value = st.text_area(
                                        f"{label}{required_mark}",
                                        value=st.session_state.client_responses.get(field_id, ""),
                                        placeholder=placeholder,
                                        help=help_text,
                                        key=f"form_{field_id}"
                                    )
                                elif field_type == "text":
                                    value = st.text_input(
                                        f"{label}{required_mark}",
                                        value=st.session_state.client_responses.get(field_id, ""),
                                        placeholder=placeholder,
                                        help=help_text,
                                        key=f"form_{field_id}"
                                    )
                                elif field_type == "date":
                                    value = st.date_input(
                                        f"{label}{required_mark}",
                                        value=st.session_state.client_responses.get(field_id, None),
                                        help=help_text,
                                        key=f"form_{field_id}"
                                    )
                                    value = str(value) if value else ""
                                elif field_type == "number":
                                    value = st.number_input(
                                        f"{label}{required_mark}",
                                        value=int(st.session_state.client_responses.get(field_id) or 0),
                                        min_value=validation.get("min", 0),
                                        help=help_text,
                                        key=f"form_{field_id}"
                                    )
                                    value = str(value) if value else ""
                                elif field_type == "select":
                                    options = _get_select_options(field.get("source_category", ""))
                                    value = st.selectbox(
                                        f"{label}{required_mark}",
                                        options=[""] + options,
                                        index=0 if not st.session_state.client_responses.get(field_id) else options.index(st.session_state.client_responses.get(field_id)) + 1,
                                        help=help_text,
                                        key=f"form_{field_id}"
                                    )
                                elif field_type == "multiselect":
                                    options = _get_multiselect_options(field.get("source_category", ""))
                                    value = st.multiselect(
                                        f"{label}{required_mark}",
                                        options=options,
                                        default=[o for o in options if o in st.session_state.client_responses.get(field_id, "")],
                                        help=help_text,
                                        key=f"form_{field_id}"
                                    )
                                    value = ", ".join(value) if value else ""
                                elif field_type == "checkbox":
                                    options = _get_checkbox_options(field.get("source_category", ""))
                                    value = []
                                    for opt in options:
                                        checked = st.checkbox(
                                            opt,
                                            value=opt in st.session_state.client_responses.get(field_id, []),
                                            key=f"form_{field_id}_{opt}"
                                        )
                                        if checked:
                                            value.append(opt)
                                    value = ", ".join(value) if value else ""
                                else:
                                    value = st.text_input(
                                        f"{label}{required_mark}",
                                        value=st.session_state.client_responses.get(field_id, ""),
                                        placeholder=placeholder,
                                        help=help_text,
                                        key=f"form_{field_id}"
                                    )
                                
                                all_responses[field_id] = value
                        
                        submitted = st.form_submit_button(
                            questionnaire.get("submit_button_text", "Submit & Get Quote"),
                            type="primary",
                            use_container_width=True
                        )
                        
                        if submitted:
                            # Validate required fields
                            missing_required = []
                            for field_id, value in all_responses.items():
                                field = next((f for s in questionnaire["sections"] for f in s["fields"] if f["id"] == field_id), None)
                                if field and field.get("required", False) and not value:
                                    missing_required.append(field["label"])
                            
                            if missing_required:
                                st.error(f"Please fill required fields: {', '.join(missing_required)}")
                            else:
                                st.session_state.client_responses = all_responses
                                st.session_state.questionnaire_submitted = True
                                st.success("✅ Responses submitted! Analysis updated.")
                                st.rerun()
                else:
                    # Show submitted responses with option to edit
                    thank_you_msg = questionnaire.get('thank_you_message', "Thank you! We'll review and send a proposal soon.")
                    st.success(f"✅ {thank_you_msg}")
                    
                    with st.expander("📋 View Submitted Responses", expanded=True):
                        for section in questionnaire.get("sections", []):
                            st.markdown(f"**{section['title']}**")
                            for field in section.get("fields", []):
                                field_id = field["id"]
                                value = st.session_state.client_responses.get(field_id, "")
                                if value:
                                    st.markdown(f"- **{field['label']}:** {value}")
                    
                    col1, col2 = st.columns(2)
                    with col1:
                        if st.button("🔄 Update Responses", use_container_width=True):
                            st.session_state.questionnaire_submitted = False
                            st.rerun()
                    with col2:
                        if st.button("📄 Regenerate Brief with Updates", type="primary", use_container_width=True):
                            # Merge responses and regenerate
                            if "base_analysis" not in st.session_state:
                                st.session_state.base_analysis = st.session_state.analysis_result
                            updated_analysis = merge_client_responses(
                                st.session_state.base_analysis,
                                st.session_state.client_responses,
                                st.session_state.questionnaire
                            )
                            st.session_state.analysis_result = updated_analysis
                            
                            # Recalculate score and brief
                            score, tier, breakdown = calculate_completeness_score(updated_analysis)
                            suggestions = get_improvement_suggestions(breakdown)
                            brief = build_editable_brief(updated_analysis, score, tier, breakdown, suggestions)
                            
                            st.session_state.score_data = score
                            st.session_state.tier = tier
                            st.session_state.breakdown = breakdown
                            st.session_state.suggestions = suggestions
                            st.session_state.editable_brief = brief
                            
                            # Regenerate risk flags and clear cost estimate
                            st.session_state.risk_flags = generate_risk_flags(updated_analysis)
                            st.session_state.pop("cost_estimate", None)
                            
                            show_toast("✅ Brief updated with client responses!", "success")
                            st.rerun()
            else:
                st.info("No questionnaire needed — all critical information was provided!")
            
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 9: RISK FLAGS ---
        with tab9:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">🚩 Risk Flags — Automated Project Risk Detection</div>', unsafe_allow_html=True)
            
            risk_flags = st.session_state.risk_flags
            
            if risk_flags:
                # Summary metrics
                high_count = len([r for r in risk_flags if r.get("severity") == "HIGH"])
                medium_count = len([r for r in risk_flags if r.get("severity") == "MEDIUM"])
                low_count = len([r for r in risk_flags if r.get("severity") == "LOW"])
                
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid #ef4444;">
                        <div class="metric-value" style="color: #ef4444;">{high_count}</div>
                        <div class="metric-label">HIGH</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid #f59e0b;">
                        <div class="metric-value" style="color: #f59e0b;">{medium_count}</div>
                        <div class="metric-label">MEDIUM</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c3:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid #3b82f6;">
                        <div class="metric-value" style="color: #3b82f6;">{low_count}</div>
                        <div class="metric-label">LOW</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c4:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid #10b981;">
                        <div class="metric-value" style="color: #10b981;">{len(risk_flags)}</div>
                        <div class="metric-label">TOTAL</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Group by severity
                for severity, label, color, bg in [
                    ("HIGH", "🔴 HIGH SEVERITY", "#ef4444", "#fef2f2"),
                    ("MEDIUM", "🟡 MEDIUM SEVERITY", "#f59e0b", "#fffbeb"),
                    ("LOW", "🔵 LOW SEVERITY", "#3b82f6", "#eff6ff")
                ]:
                    severity_risks = [r for r in risk_flags if r.get("severity") == severity]
                    if not severity_risks:
                        continue
                    
                    st.markdown(f"""
                    <div style="background: {bg}; border: 1px solid {color}; border-radius: var(--radius); padding: 1rem; margin: 1rem 0;">
                        <h4 style="margin: 0 0 1rem; color: {color};">{label} ({len(severity_risks)})</h4>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for risk in severity_risks:
                        severity_color = {"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#3b82f6"}.get(risk.get("severity"), "#64748b")
                        severity_bg = {"HIGH": "#fef2f2", "MEDIUM": "#fffbeb", "LOW": "#eff6ff"}.get(risk.get("severity"), "#f8fafc")
                        
                        title = escape_html(risk.get('title', 'Risk'))
                        category = escape_html(risk.get('category', 'General'))
                        risk_id = escape_html(risk.get('id', 'N/A'))
                        description = escape_html(risk.get('description', ''))
                        evidence = escape_html(risk.get('evidence', 'N/A'))
                        mitigation = escape_html(risk.get('mitigation', 'No mitigation provided'))
                        impact = escape_html(risk.get('impact', 'No impact assessment'))
                        
                        st.markdown(f"""
                        <div class="req-item" style="border-left: 4px solid {severity_color}; background: {severity_bg};">
                            <div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 0.5rem;">
                                <div class="req-title">{title}</div>
                                <span class="badge" style="background: {severity_bg}; color: {severity_color}; border-color: {severity_color};">{risk.get('severity', 'MEDIUM')}</span>
                            </div>
                            <div style="color: var(--text-muted); margin-bottom: 0.75rem;">
                                <strong>Category:</strong> {category} | 
                                <strong>ID:</strong> {risk_id}
                            </div>
                            <div style="color: var(--text); margin-bottom: 0.75rem;">
                                <strong>Description:</strong> {description}
                            </div>
                            <div style="color: var(--text-muted); margin-bottom: 0.75rem; font-size: 0.875rem;">
                                <strong>Evidence:</strong> {evidence}
                            </div>
                            <div style="background: var(--bg); border-radius: var(--radius-sm); padding: 0.75rem; margin-bottom: 0.5rem;">
                                <strong style="color: {severity_color};">🛡️ Mitigation:</strong> 
                                <span style="color: var(--text);">{mitigation}</span>
                            </div>
                            <div style="background: var(--warning-bg); border-radius: var(--radius-sm); padding: 0.75rem;">
                                <strong style="color: #92400e;">⚠️ Impact if Ignored:</strong> 
                                <span style="color: var(--text);">{impact}</span>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.markdown("""
                <div class="empty-state">
                    <div class="empty-state-icon">✅</div>
                    <div style="font-weight:600;margin-bottom:0.5rem;">No Risk Flags Detected</div>
                    <div style="font-size:0.9rem;color:var(--text-muted);">The project request appears well-scoped with no major risk indicators.</div>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 10: COST & TIMELINE ESTIMATOR ---
        with tab10:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">💰 Cost & Timeline Estimator</div>', unsafe_allow_html=True)
            
            if st.session_state.analysis_result:
                # Generate estimate
                if "cost_estimate" not in st.session_state:
                    st.session_state.cost_estimate = estimate_cost_timeline(st.session_state.analysis_result)
                
                estimate = st.session_state.cost_estimate
                
                # Tier badge
                tier_colors = {
                    "Simple": ("#10b981", "#d1fae5"),
                    "Standard": ("#3b82f6", "#dbeafe"),
                    "Complex": ("#f59e0b", "#fef3c7"),
                    "Enterprise": ("#ef4444", "#fee2e2")
                }
                tier_color, tier_bg = tier_colors.get(estimate["complexity_tier"], ("#64748b", "#f1f5f9"))
                
                st.markdown(f"""
                <div style="background: {tier_bg}; border: 2px solid {tier_color}; border-radius: var(--radius); padding: 1.5rem; margin-bottom: 1.5rem; text-align: center;">
                    <h3 style="margin: 0; color: {tier_color};">Complexity: {estimate['complexity_tier']}</h3>
                    <p style="margin: 0.5rem 0 0; color: var(--text-muted);">Score: {estimate['complexity_score']} | Team: {estimate['team_size']} person(s)</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Key metrics
                c1, c2, c3, c4 = st.columns(4)
                with c1:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid {tier_color};">
                        <div class="metric-value" style="color: {tier_color};">{estimate['estimated_weeks']['min']}–{estimate['estimated_weeks']['max']}</div>
                        <div class="metric-label">Timeline (Weeks)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c2:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid {tier_color};">
                        <div class="metric-value" style="color: {tier_color};">${estimate['estimated_cost_usd']['min']:,}–{estimate['estimated_cost_usd']['max']:,}</div>
                        <div class="metric-label">Cost (USD)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c3:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid {tier_color};">
                        <div class="metric-value" style="color: {tier_color};">₹{estimate['estimated_cost_inr']['min']:,}–{estimate['estimated_cost_inr']['max']:,}</div>
                        <div class="metric-label">Cost (INR)</div>
                    </div>
                    """, unsafe_allow_html=True)
                with c4:
                    st.markdown(f"""
                    <div class="metric-card" style="border-left: 4px solid {tier_color};">
                        <div class="metric-value" style="color: {tier_color};">{estimate['team_size']}</div>
                        <div class="metric-label">Team Size</div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Phase breakdown
                st.markdown("### 📅 Phase Breakdown")
                for i, phase in enumerate(estimate["phases"], 1):
                    st.markdown(f"""
                    <div class="req-item animate-fade-in stagger-{min(i, 8)}">
                        <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 0.5rem;">
                            <div class="req-title">{i}. {phase['name']}</div>
                            <span class="badge badge-info">{phase['weeks']} week(s)</span>
                        </div>
                        <div style="color: var(--text-muted); font-size: 0.9rem;">
                            {' • '.join(phase['deliverables'])}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Team composition
                st.markdown("### 👥 Suggested Team Composition")
                roles_html = "".join([f'<span class="badge badge-confirmed">{role}</span>' for role in estimate["team_roles"]])
                st.markdown(f'<div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">{roles_html}</div>', unsafe_allow_html=True)
                
                st.markdown("---")
                
                # Assumptions & Risk Factors
                col1, col2 = st.columns(2)
                with col1:
                    st.markdown("### ✅ Key Assumptions")
                    for a in estimate["assumptions"]:
                        st.markdown(f"- {a}")
                
                with col2:
                    st.markdown("### ⚠️ Risk Factors")
                    for r in estimate["risk_factors"]:
                        if r:
                            st.markdown(f"- {r}")
                
                st.markdown("---")
                
                # Download estimate as JSON
                import json
                estimate_json = json.dumps(estimate, indent=2)
                st.download_button(
                    "📥 Download Estimate (JSON)",
                    data=estimate_json,
                    file_name=f"estimate_{st.session_state.analysis_result.get('project_title', 'project').lower().replace(' ', '_')}.json",
                    mime="application/json",
                    use_container_width=True
                )
            else:
                st.info("Run an analysis first to generate cost & timeline estimates.")
            
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 11: SCOPE DRIFT SIMULATOR ---
        with tab11:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">🔮 Scope Drift Simulator — What-If Analysis</div>', unsafe_allow_html=True)
            
            if st.session_state.analysis_result:
                st.markdown("""
                <div style="background: var(--primary-bg); border: 1px solid var(--primary-light); border-radius: var(--radius); padding: 1.5rem; margin-bottom: 1.5rem;">
                    <h4 style="margin: 0 0 0.5rem; color: var(--primary-dark);">🔮 Scope Drift Simulator</h4>
                    <p style="margin: 0; color: var(--text-muted);">Simulate the impact of scope changes on timeline, cost, team, and risks before committing.</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Change input
                change_input = st.text_area(
                    "Describe the scope change:",
                    placeholder="e.g., Add mobile app with push notifications, Add AI chatbot, Add real-time chat",
                    height=100,
                    key="scope_change_input"
                )
                
                col_sim1, col_sim2 = st.columns([1, 3])
                with col_sim1:
                    if st.button("🔮 Simulate Impact", type="primary", use_container_width=True, disabled=not change_input.strip()):
                        with st.spinner("Simulating scope change impact..."):
                            simulation = simulate_scope_change(st.session_state.analysis_result, change_input)
                            st.session_state.scope_simulation = simulation
                            st.rerun()
                
                with col_sim2:
                    if st.session_state.get("scope_simulation"):
                        sim = st.session_state.scope_simulation
                        risk_colors = {"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#10b981"}
                        risk_color = risk_colors.get(sim["risk_level"], "#64748b")
                        st.markdown(f"""
                        <div style="background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius); padding: 1rem; margin-top: 1rem;">
                            <span style="background: {risk_color}; color: white; padding: 4px 12px; border-radius: 999px; font-size: 0.75rem; font-weight: 700;">{sim['risk_level']} IMPACT</span>
                        </div>
                        """, unsafe_allow_html=True)
                
                # Display simulation results
                if st.session_state.get("scope_simulation"):
                    sim = st.session_state.scope_simulation
                    risk_colors = {"HIGH": "#ef4444", "MEDIUM": "#f59e0b", "LOW": "#10b981"}
                    risk_color = risk_colors.get(sim["risk_level"], "#64748b")
                    
                    st.markdown("---")
                    
                    # Impact metrics
                    c1, c2, c3, c4 = st.columns(4)
                    with c1:
                        st.markdown(f"""
                        <div class="metric-card" style="border-left: 4px solid {risk_color};">
                            <div class="metric-value" style="color: {risk_color};">+{sim['impact']['timeline_increase_pct']}%</div>
                            <div class="metric-label">Timeline Increase</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with c2:
                        st.markdown(f"""
                        <div class="metric-card" style="border-left: 4px solid {risk_color};">
                            <div class="metric-value" style="color: {risk_color};">+{sim['impact']['cost_increase_pct']}%</div>
                            <div class="metric-label">Cost Increase</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with c3:
                        st.markdown(f"""
                        <div class="metric-card" style="border-left: 4px solid {risk_color};">
                            <div class="metric-value" style="color: {risk_color};">+{sim['impact']['additional_team_members']}</div>
                            <div class="metric-label">New Team Members</div>
                        </div>
                        """, unsafe_allow_html=True)
                    with c4:
                        st.markdown(f"""
                        <div class="metric-card" style="border-left: 4px solid {risk_color};">
                            <div class="metric-value" style="color: {risk_color};">{sim['risk_level']}</div>
                            <div class="metric-label">Risk Level</div>
                        </div>
                        """, unsafe_allow_html=True)
                    
                    st.markdown("---")
                    
                    # Recommendation
                    recommendation = escape_html(sim['recommendation'])
                    st.markdown(f"""
                    <div style="background: var(--primary-bg); border-left: 4px solid var(--primary); border-radius: var(--radius); padding: 1rem; margin: 1rem 0;">
                        <strong style="color: var(--primary);">💡 Recommendation:</strong>
                        <span style="color: var(--text);">{recommendation}</span>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # New risks
                    if sim["new_risks"]:
                        st.markdown("### ⚠️ New Risks Introduced")
                        for risk in sim["new_risks"]:
                            st.markdown(f"- ⚠️ {escape_html(risk)}")
                    
                    # Team additions
                    if sim["impact"]["new_team_roles"]:
                        st.markdown("### 👥 Additional Team Roles Needed")
                        roles_html = "".join([f'<span class="badge badge-confirmed">{escape_html(role)}</span>' for role in sim["impact"]["new_team_roles"]])
                        st.markdown(f'<div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">{roles_html}</div>', unsafe_allow_html=True)
                    
                    # Additional phases
                    if sim["impact"]["additional_phases"]:
                        st.markdown("### 📅 Additional Phases Required")
                        for phase in sim["impact"]["additional_phases"]:
                            phase_name = escape_html(phase['name'])
                            deliverables = " • ".join([escape_html(d) for d in phase['deliverables']])
                            st.markdown(f"""
                            <div class="req-item">
                                <div class="req-title">{phase_name} ({phase['weeks']} weeks)</div>
                                <div style="color: var(--text-muted); font-size: 0.9rem;">{deliverables}</div>
                            </div>
                            """, unsafe_allow_html=True)
                    
                    # Change Order Template
                    st.markdown("---")
                    st.markdown("### 📄 Change Order Template")
                    st.code(sim["change_order_template"], language="markdown")
                    
                    # Download change order
                    st.download_button(
                        "📥 Download Change Order (Markdown)",
                        data=sim["change_order_template"],
                        file_name=f"change_order_{change_input.lower().replace(' ', '_')[:30]}.md",
                        mime="text/markdown",
                        use_container_width=True
                    )
            else:
                st.info("Run an analysis first to enable scope drift simulation.")
            
            st.markdown('</div>', unsafe_allow_html=True)

        # --- TAB 12: CLIENT PORTAL ---
        with tab12:
            st.markdown('<div class="card animate-fade-in">', unsafe_allow_html=True)
            st.markdown('<div class="card-header">🔗 Client Portal — Shareable Read-Only View</div>', unsafe_allow_html=True)
            
            if st.session_state.analysis_result and st.session_state.editable_brief:
                col_portal1, col_portal2 = st.columns([2, 1])
                
                with col_portal1:
                    if st.button("🔗 Generate Client Portal Link", type="primary", use_container_width=True):
                        with st.spinner("Generating portal link..."):
                            portal = generate_client_portal_link(
                                st.session_state.analysis_result,
                                st.session_state.editable_brief
                            )
                            st.session_state.client_portal = portal
                            st.rerun()
                    
                    if st.session_state.get("client_portal"):
                        portal = st.session_state.client_portal
                        status = portal.get("status", "ready")
                        
                        if status == "coming_soon":
                            st.warning("🚧 **Client Portal: Coming Soon**")
                            st.info(portal.get("message", "This feature requires backend infrastructure."))
                            st.markdown("### 📋 Implementation Note")
                            st.code(portal.get("implementation_note", ""))
                            
                            # Still allow questionnaire generation for local use
                            if st.button("📋 Generate Client Questionnaire (Local)", use_container_width=True):
                                questionnaire = generate_client_questionnaire_from_analysis(st.session_state.analysis_result)
                                st.session_state.client_questionnaire = questionnaire
                                st.success("Questionnaire generated! Download below.")
                        else:
                            st.markdown(f"""
                            <div style="background: var(--success-bg); border: 1px solid var(--success); border-radius: var(--radius); padding: 1.5rem; margin-bottom: 1.5rem;">
                                <h4 style="margin: 0 0 0.5rem; color: var(--success);">🔗 Client Portal Ready</h4>
                                <p style="margin: 0; color: var(--text-muted);">Generate a secure, read-only link to share with your client. They can review the brief, answer questions, and sign off — all without an account.</p>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.markdown(f"""
                            <div style="background: var(--bg); border: 1px solid var(--border); border-radius: var(--radius); padding: 1.5rem; margin-top: 1rem;">
                                <h5 style="margin: 0 0 1rem; color: var(--text);">🔗 Portal Link</h5>
                                <code style="background: var(--bg); padding: 0.75rem; border-radius: var(--radius); display: block; word-break: break-all; font-size: 0.85rem;">{escape_html(portal['portal_url'])}</code>
                                <div style="margin-top: 1rem; display: flex; gap: 1rem; flex-wrap: wrap;">
                                    <span class="badge badge-confirmed">⏱️ Expires in {portal['expires_in_days']} days</span>
                                    <span class="badge badge-info">🔒 Read-only access</span>
                                </div>
                            </div>
                            """, unsafe_allow_html=True)
                            
                            st.markdown("### 🎯 Client Can:")
                            actions_html = "".join([f'<span class="badge badge-confirmed">{escape_html(action)}</span>' for action in portal["client_actions"]])
                            st.markdown(f'<div style="display: flex; flex-wrap: wrap; gap: 0.5rem;">{actions_html}</div>', unsafe_allow_html=True)
                        
                        # Generate questionnaire for client (works locally)
                        if st.button("📋 Generate Client Questionnaire", use_container_width=True):
                            questionnaire = generate_client_questionnaire_from_analysis(st.session_state.analysis_result)
                            st.session_state.client_questionnaire = questionnaire
                            st.success("Questionnaire generated!")
                    
                    if st.session_state.get("client_questionnaire"):
                        q = st.session_state.client_questionnaire
                        st.markdown("---")
                        st.markdown(f"### 📋 {escape_html(q['title'])}")
                        st.caption(escape_html(q['intro']))
                        
                        # Show questionnaire preview
                        for section in q["sections"]:
                            st.markdown(f"#### {escape_html(section['title'])}")
                            st.caption(escape_html(section.get("description", "")))
                            for field in section["fields"]:
                                req = " *" if field.get("required") else ""
                                st.text_input(f"{escape_html(field['label'])}{req}", key=f"preview_{field['id']}", placeholder=escape_html(field.get("placeholder", "")))
                        
                        st.download_button(
                            "📥 Download Questionnaire (JSON)",
                            data=json.dumps(q, indent=2),
                            file_name=f"questionnaire_{st.session_state.analysis_result.get('project_title', 'project').lower().replace(' ', '_')}.json",
                            mime="application/json",
                            use_container_width=True
                        )
                
                with col_portal2:
                    st.markdown("### 📊 Portal Status")
                    if st.session_state.get("client_portal"):
                        portal = st.session_state.client_portal
                        if portal.get("status") == "coming_soon":
                            st.markdown("""
                            <div class="metric-card" style="border-left: 4px solid var(--warning);">
                                <div class="metric-value" style="color: var(--warning);">🚧</div>
                                <div class="metric-label">Coming Soon</div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown("""
                            <div class="metric-card" style="border-left: 4px solid var(--primary);">
                                <div class="metric-value" style="color: var(--primary);">📋</div>
                                <div class="metric-label">Questionnaire Works</div>
                            </div>
                            """, unsafe_allow_html=True)
                        else:
                            st.markdown("""
                            <div class="metric-card" style="border-left: 4px solid var(--success);">
                                <div class="metric-value" style="color: var(--success);">30 days</div>
                                <div class="metric-label">Link Expires</div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown("""
                            <div class="metric-card" style="border-left: 4px solid var(--primary);">
                                <div class="metric-value" style="color: var(--primary);">🔒</div>
                                <div class="metric-label">Secure Token</div>
                            </div>
                            """, unsafe_allow_html=True)
                            st.markdown("""
                            <div class="metric-card" style="border-left: 4px solid var(--warning);">
                                <div class="metric-value" style="color: var(--warning);">📱</div>
                                <div class="metric-label">Mobile Friendly</div>
                            </div>
                            """, unsafe_allow_html=True)
                    else:
                        st.info("Generate portal to see status.")
            else:
                st.info("Run an analysis first to generate a client portal link.")
            
            st.markdown('</div>', unsafe_allow_html=True)

        # Back button
        st.markdown("---")
        if st.button("← Back to Input", use_container_width=False):
            st.session_state.show_results = False
            st.rerun()

# =========================================================
# VIEW 2: ARCHITECTURE & TECH
# =========================================================
elif nav_section == "🏗️ Architecture & Tech":
    st.markdown('<div class="card animate-fade-in stagger-1">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">🏗️ Product Architecture</div>', unsafe_allow_html=True)

    st.markdown("""
    ```text
    User
     ↓
    Streamlit UI (Modern SaaS Theme + Animations + 12 Tabs)
     ↓
    Gemini Analysis Engine (Gemini Flash + Structured JSON)
     ↓
    Requirement Classifier (Confirmed / Ambiguous / Missing + Evidence)
     ↓
    Deterministic Scoring (5-Pillar Rubric + Suggestions)
     ↓
    Risk Engine (10 Detectors + Contradiction Detection)
     ↓
    Cost & Timeline Estimator (Complexity-Based)
     ↓
    Scope Drift Simulator (What-If Analysis)
     ↓
    Client Portal (Shareable Read-Only View + Questionnaire)
     ↓
    Brief Generator (Markdown + Plain Text + PDF)
     ↓
    Output Dashboard (Interactive Tabs + Clipboard / MD / TXT / PDF Export)
    ```
    """)

    st.markdown("---")
    st.markdown("### ⚙️ Technical Decisions")

    st.markdown("""
    | Decision | Choice | Rationale |
    | :--- | :--- | :--- |
    | **Framework** | Streamlit | Python-native reactive framework; rapid polished dashboard |
    | **AI Model** | Google Gemini Flash (`google-genai` SDK) | Fast, low-latency with native JSON output |
    | **Scoring** | Deterministic Python 5-pillar rubric | No AI hallucination; transparent weights |
    | **Data Storage** | `st.session_state` (stateless) | Privacy-first; no data retention |
    | **Export** | Markdown + Plain Text + Clipboard | Multiple formats for different workflows |
    | **Animations** | CSS keyframes + stagger delays | Smooth, performant, respects reduced-motion |
    """)

    st.markdown("---")
    st.markdown("### 🤖 AI & External Services Disclosure")
    st.markdown("""
    - **AI Model:** Google `gemini-flash-latest`
    - **SDK:** `google-genai` (new generation SDK)
    - **Libraries:** `streamlit`, `pandas`, `pyperclip`, `python-dotenv`
    - **External Services:** Google Gemini API, Streamlit Community Cloud
    - **Datasets:** No external datasets. All analysis operates on user-provided requests in real time.
    """)
    st.markdown('</div>', unsafe_allow_html=True)

# =========================================================
# VIEW 3: USER TESTING & DOCS
# =========================================================
elif nav_section == "🧪 User Testing & Docs":
    st.markdown('<div class="card animate-fade-in stagger-1">', unsafe_allow_html=True)
    st.markdown('<div class="card-header">🧪 User Testing & Documentation</div>', unsafe_allow_html=True)

    st.markdown("### Test Scenarios")
    st.markdown("""
    | Scenario | Input Type | Expected Behavior |
    | :--- | :--- | :--- |
    | **Vague Website** | "Modern website ASAP" | Low score (0-39%), many ambiguous/missing, high-priority questions |
    | **Partial Mobile App** | Fitness studio app with some features | Medium score (40-69%), some confirmed, timeline missing |
    | **Detailed E-Commerce** | 25 products, payments, specific needs | High score (70-100%), most confirmed, few questions |
    | **Contradictory** | "ASAP but also no rush" | Contradiction flagged in risks/notes |
    | **Empty Input** | "" | Validation error, no API call |
    """)

    st.markdown("---")
    st.markdown("### Verification Checklist")
    st.markdown("""
    - [ ] Evidence quotes exactly match original message (verbatim)
    - [ ] No invented confirmed requirements
    - [ ] Correct classification: Confirmed / Ambiguous / Missing
    - [ ] Five-category weighting: 20/25/25/15/15 = 100%
    - [ ] Readiness labels: 0-39% Not Ready, 40-69% Needs Clarification, 70-89% Nearly Ready, 90-100% Ready for Review
    - [ ] Sample loader works (one-click load)
    - [ ] Export buttons work (.md, .txt, clipboard)
    - [ ] No Python syntax or import errors
    - [ ] API key not exposed in UI
    - [ ] .env, venv, cache files in .gitignore
    - [ ] Animations smooth and respect reduced-motion
    - [ ] All micro-interactions provide feedback
    """)

    st.markdown("---")
    st.markdown("### 📚 Documentation Links")
    st.markdown("""
    - **README.md** — Complete architecture, setup, deployment guide
    - **USER_TESTING.md** — Structured evaluation across 5 project scenarios
    - **CONTRIBUTORS.md** — Team roles and contribution log
    """)
    st.markdown('</div>', unsafe_allow_html=True)

# --- FOOTER ---
st.markdown("---")
st.markdown("""
<div style="text-align:center;color:#64748b;padding:1.5rem;">
    <div style="font-weight:600;margin-bottom:0.5rem;">BriefReady v1.0</div>
    <div style="font-size:0.875rem;">Built for Hackathon MVP • Powered by Gemini Flash • Never assumes • Always cites evidence</div>
</div>
""", unsafe_allow_html=True)