"""Shared Streamlit presentation styles."""

APP_CSS = """
<style>
:root { --navy: #10233f; --blue: #2374ab; --sky: #eaf4fb; --ink: #1b2b3c; }
html, body, [class*="css"] { font-family: 'Segoe UI', Aptos, sans-serif; }
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
.stApp p, .stApp li, .stApp label, .stApp small,
.stApp [data-testid="stMarkdownContainer"],
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stMetricLabel"],
.stApp [data-testid="stMetricValue"] {
  color: var(--text-color, #1b2b3c);
}
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6 {
  font-family: 'Segoe UI', Aptos, sans-serif;
}
.hero { background: linear-gradient(115deg,#10233f 0%,#1b4f78 100%); padding: 2.1rem 2.3rem; border-radius: 18px; color: white; margin: .25rem 0 1.4rem; }
.hero h1, .hero p { color: white; }
.hero .eyebrow { letter-spacing: .12em; text-transform: uppercase; color: #b9daf1; font-size: .78rem; font-weight: 700; }
.hero h1 { font-size: 2.25rem; margin: .45rem 0; }
.hero p { max-width: 760px; line-height: 1.6; opacity: .93; }
.info-card { background: var(--secondary-background-color, #f1f7fc); color: var(--text-color, #1b2b3c); border: 1px solid var(--border-color, #dceaf5); padding: 1rem 1.15rem; border-radius: 12px; min-height: 100px; }
.small-label { color: var(--text-color, #52728b); font-size: .78rem; text-transform: uppercase; letter-spacing: .07em; font-weight: 700; }
.section-kicker { color: var(--text-color, #2374ab); font-size: .75rem; letter-spacing: .1em; text-transform: uppercase; font-weight: 700; }
[data-testid="stSidebar"] { background: var(--secondary-background-color, #f4f8fb); color: var(--text-color, #1b2b3c); border-right: 1px solid var(--border-color, #e2ebf2); }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"],
[data-testid="stSidebar"] label,
[data-testid="stSidebar"] label p { color: var(--text-color, #1b2b3c); }
div[data-testid="stMetric"] { background: var(--secondary-background-color, #f1f7fc); color: var(--text-color, #1b2b3c); padding: .8rem; border-radius: 10px; border: 1px solid var(--border-color, #dceaf5); }
div[data-testid="stDataFrame"] { border: 1px solid var(--border-color, #e2ebf2); border-radius: 10px; overflow: hidden; }
.stApp input:not([type="checkbox"]):not([type="radio"]),
.stApp textarea { color: var(--text-color, #1b2b3c); background-color: var(--background-color, #ffffff); }
.stApp input::placeholder, .stApp textarea::placeholder { color: var(--text-color, #1b2b3c); opacity: .65; }
footer { visibility: hidden; }
</style>
"""

DARK_MODE_CSS = """
<style>
.stApp h1, .stApp h2, .stApp h3, .stApp h4, .stApp h5, .stApp h6,
.stApp [data-testid="stMetricValue"],
.stApp [data-testid="stExpander"] summary,
.stApp [data-testid="stAlert"] strong {
  color: #E2E8F0 !important;
}
.stApp p, .stApp li, .stApp small,
.stApp [data-testid="stCaptionContainer"],
.stApp [data-testid="stWidgetLabel"],
.stApp [data-testid="stWidgetLabel"] p,
.stApp [data-testid="stMetricLabel"],
.stApp [data-testid="stExpander"] [data-testid="stMarkdownContainer"],
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
  color: #AAB7C8 !important;
}
.stApp a, .stApp [data-testid="stMarkdownContainer"] a,
.stApp .small-label, .stApp .section-kicker,
.stApp .hero .eyebrow {
  color: #60A5FA !important;
}
.stApp .hero h1 { color: #E2E8F0 !important; }
.stApp .hero p { color: #AAB7C8 !important; }
.stApp .info-card,
.stApp div[data-testid="stMetric"] {
  background-color: #1E293B !important;
  border-color: #334155 !important;
}
.stApp .hero {
  background: #1E293B !important;
}
.stApp div[data-testid="stMetric"] [data-testid="stMetricValue"] {
  color: #E2E8F0 !important;
}
.stApp [data-testid="stSidebar"] {
  background-color: #1E293B !important;
  border-color: #334155 !important;
}
.stApp [data-testid="stSidebar"] [data-testid="stMarkdownContainer"],
.stApp [data-testid="stSidebar"] label,
.stApp [data-testid="stSidebar"] label p {
  color: #AAB7C8 !important;
}
.stApp [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked),
.stApp [data-testid="stSidebar"] [role="radiogroup"] label:has(input:checked) p {
  color: #60A5FA !important;
}
.stApp input:not([type="checkbox"]):not([type="radio"]),
.stApp textarea,
.stApp select {
  color: #E2E8F0 !important;
  background-color: #1E293B !important;
  border-color: #334155 !important;
}
.stApp input::placeholder, .stApp textarea::placeholder {
  color: #AAB7C8 !important;
  opacity: 1;
}
.stApp button[data-testid="stBaseButton-primary"],
.stApp button[kind="primary"] {
  color: #0F172A !important;
  background-color: #60A5FA !important;
  border-color: #60A5FA !important;
}
.stApp button:focus-visible,
.stApp input:focus-visible,
.stApp textarea:focus-visible,
.stApp select:focus-visible {
  outline: 2px solid #60A5FA !important;
  outline-offset: 2px;
}
.stApp [data-testid="stExpander"] summary {
  color: #E2E8F0 !important;
}
.stApp [data-testid="stExpander"] {
  background-color: #1E293B !important;
  border-color: #334155 !important;
}
.stApp [data-testid="stDataFrame"] {
  border-color: #334155 !important;
}
</style>
"""


def get_app_css(dark_mode: bool = False) -> str:
    """Return the unchanged light styles plus dark-only contrast overrides."""
    return APP_CSS + (DARK_MODE_CSS if dark_mode else "")
