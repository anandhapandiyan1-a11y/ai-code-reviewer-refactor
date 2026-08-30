import sys
import os
import time
from pathlib import Path
import streamlit as st

# Add root directory to sys.path so 'src' can be found properly
sys.path.insert(0, str(Path(__file__).resolve().parent))

from src.validator import validate_env
from src.reviewer import CodeReviewer

# Streamlit Page Config with Modern Wide Layout
st.set_page_config(
    page_title="AI Code Reviewer & Refactor",
    page_icon="⚡",
    layout="wide"
)

# Custom CSS for Next-Gen UI, Glassmorphism, and Smooth Animations
st.markdown("""
    <style>
    /* Global Theme Styles */
    .main {
        background: linear-gradient(135deg, #0b0f19 0%, #111827 100%);
        color: #f3f4f6;
    }
    
    /* Header Animation */
    @keyframes slideDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    .hero-container {
        animation: slideDown 0.6s ease-out;
        padding: 1.5rem 0;
        border-bottom: 1px solid rgba(255, 255, 255, 0.08);
        margin-bottom: 2rem;
    }

    /* Glassmorphism Card Containers */
    .glass-card {
        background: rgba(17, 24, 39, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        padding: 20px;
        box-shadow: 0 8px 32px 0 rgba(0, 0, 0, 0.37);
        margin-bottom: 20px;
        transition: transform 0.3s ease, border-color 0.3s ease;
    }
    .glass-card:hover {
        border-color: rgba(59, 130, 246, 0.4);
        transform: translateY(-2px);
    }

    /* Modern Styled Buttons */
    .stButton>button {
        width: 100%;
        background: linear-gradient(135deg, #3b82f6 0%, #1d4ed8 100%);
        color: white;
        border: none;
        border-radius: 10px;
        font-weight: 600;
        padding: 0.6rem 1rem;
        box-shadow: 0 4px 15px rgba(59, 130, 246, 0.4);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .stButton>button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #1e40af 100%);
        box-shadow: 0 6px 20px rgba(59, 130, 246, 0.6);
        transform: translateY(-3px);
    }

    /* Smooth Fade In Animation */
    .fade-in {
        animation: fadeIn 0.6s cubic-bezier(0.16, 1, 0.3, 1) forwards;
    }
    @keyframes fadeIn {
        from { opacity: 0; transform: translateY(15px); }
        to { opacity: 1; transform: translateY(0); }
    }

    /* Custom Scrollbars */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #0b0f19;
    }
    ::-webkit-scrollbar-thumb {
        background: #374151;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #4b5563;
    }
    </style>
""", unsafe_allow_html=True)

# Hero Header
st.markdown("""
    <div class="hero-container">
        <h1 style="font-size: 2.5rem; font-weight: 800; background: linear-gradient(90deg, #60a5fa, #a78bfa); -webkit-background-clip: text; -webkit-text-fill-color: transparent; margin-bottom: 0.2rem;">
            ⚡ AI-Powered Code Reviewer & Auto-Fixer
        </h1>
        <p style="color: #9ca3af; font-size: 1.1rem; margin-top: 0;">
            Elevate your code quality with advanced AI audit, bug detection, and instant lightning-fast refactoring.
        </p>
    </div>
""", unsafe_allow_html=True)

# Validate API key silently
try:
    api_key = validate_env()
except Exception as e:
    st.error(f"Environment Error: {e}")
    st.stop()

# Sidebar options
st.sidebar.markdown("### ⚙️ Control Center")
model_choice = st.sidebar.selectbox(
    "Select Gemini Model",
    options=["gemini-3.6-flash"],
    index=0
)

st.sidebar.divider()
st.sidebar.markdown("### 💡 Pro Tips")
st.sidebar.info("Upload any `.py` file or paste code directly to receive a comprehensive diagnostic audit and production-ready refactoring.")

# Input Section inside a clean layout container
col_up, col_paste = st.columns(2, gap="medium")
with col_up:
    st.markdown("<p style='font-weight: 600; color: #e5e7eb;'>📂 Upload Python File</p>", unsafe_allow_html=True)
    uploaded_file = st.file_uploader("", type=["py"], label_visibility="collapsed")
with col_paste:
    st.markdown("<p style='font-weight: 600; color: #e5e7eb;'>✍️ Or Paste Code Snippet</p>", unsafe_allow_html=True)
    code_input = st.text_area("", height=160, placeholder="import math\n\ndef calculate_area(r):\n    return math.pi * r**2", label_visibility="collapsed")

final_code = ""
file_name = "code_snippet.py"

if uploaded_file:
    final_code = uploaded_file.read().decode("utf-8")
    file_name = uploaded_file.name
elif code_input.strip():
    final_code = code_input

st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

# Review Button
if st.button("🚀 Run Deep Analysis & Auto-Fix", type="primary"):
    if not final_code.strip():
        st.warning("Please upload a file or paste code snippets before running analysis!")
    else:
        # Smooth animated loader container
        with st.status("✨ Orchestrating AI Audit & Refactoring...", expanded=True) as status:
            st.write("🔍 Initializing static parser and structural scan...")
            try:
                reviewer = CodeReviewer(model=model_choice)
                
                st.write("🛠️ Executing deep code evaluation matrix...")
                review_result = reviewer.review_code(final_code, file_name)

                st.write("⚡ Synthesizing production-grade refactored code...")
                prompt = f"""
                You are an elite Python architect. 
                Here is a Python code file named '{file_name}':
                ```python
                {final_code}
                ```
                Based on the review findings, rewrite and provide the fully corrected, clean, and production-ready Python code.
                Return ONLY the executable python code inside a markdown code block. No extra fluff text.
                """
                
                # Automatic Retry Mechanism for 503 / Service Unavailable errors
                fixed_code_raw = ""
                max_retries = 3
                for attempt in range(max_retries):
                    try:
                        response = reviewer.client.models.generate_content(
                            model=reviewer.model,
                            contents=prompt,
                        )
                        fixed_code_raw = response.text
                        break
                    except Exception as api_err:
                        if attempt == max_retries - 1:
                            fixed_code_raw = f"# Error: Could not generate auto-fix after multiple attempts.\n# Original Code:\n{final_code}"
                        else:
                            time.sleep(2)

                # Clean markdown blocks if present
                if "```python" in fixed_code_raw:
                    fixed_code = fixed_code_raw.split("```python")[1].split("```")[0].strip()
                elif "```" in fixed_code_raw:
                    fixed_code = fixed_code_raw.split("```")[1].split("```")[0].strip()
                else:
                    fixed_code = fixed_code_raw.strip()

                status.update(label="✅ Analysis & Refactoring Successfully Completed!", state="complete", expanded=False)

            except Exception as e:
                status.update(label="❌ Error during execution pipeline", state="error")
                st.error(f"Processing failed: {str(e)}")
                st.stop()

        # Display Results with Smooth Fade-In Animation Container
        st.markdown('<div class="fade-in">', unsafe_allow_html=True)
        st.divider()

        tab1, tab2 = st.tabs(["📋 Code Review Report", "✨ Corrected & Refactored Code"])

        with tab1:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.subheader("📌 Executive Summary")
            summary_text = "N/A"
            if isinstance(review_result, dict):
                summary_text = review_result.get("summary", "N/A")
            else:
                summary_text = str(review_result)
            st.info(summary_text)
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.subheader("⚠️ Detected Issues & Recommendations")
            issues = review_result.get("issues", []) if isinstance(review_result, dict) else []
            if issues:
                for issue in issues:
                    sev = issue.get("severity", "info").upper()
                    line = issue.get("line", "?")
                    desc = issue.get("description", "")
                    sugg = issue.get("suggestion", "")

                    if sev == "ERROR":
                        st.error(f"**ERROR (Line {line}):** {desc}\n\n💡 **Recommendation:** {sugg}")
                    elif sev == "WARNING":
                        st.warning(f"**WARNING (Line {line}):** {desc}\n\n💡 **Recommendation:** {sugg}")
                    else:
                        st.info(f"**INFO (Line {line}):** {desc}\n\n💡 **Recommendation:** {sugg}")
            else:
                st.success("No critical issues or anti-patterns detected. Excellent implementation!")
            st.markdown("</div>", unsafe_allow_html=True)

            col_s1, col_s2 = st.columns(2, gap="medium")
            with col_s1:
                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.subheader("✅ Code Strengths")
                strengths = review_result.get("strengths", []) if isinstance(review_result, dict) else []
                if strengths:
                    for s in strengths:
                        st.markdown(f"- {s}")
                else:
                    st.caption("No specific strengths logged.")
                st.markdown("</div>", unsafe_allow_html=True)

            with col_s2:
                st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
                st.subheader("💡 General Optimization Tips")
                suggestions = review_result.get("suggestions", []) if isinstance(review_result, dict) else []
                if suggestions:
                    for s in suggestions:
                        st.markdown(f"- {s}")
                else:
                    st.caption("No general suggestions logged.")
                st.markdown("</div>", unsafe_allow_html=True)

        with tab2:
            st.markdown("<div class='glass-card'>", unsafe_allow_html=True)
            st.subheader("✨ AI-Optimized Refactored Code")
            st.caption("Production-ready, clean, and optimized implementation ready for deployment.")
            st.code(fixed_code, language="python")
            st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('</div>', unsafe_allow_html=True)