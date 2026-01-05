import streamlit as st
import json
import os
from pathlib import Path
from dotenv import load_dotenv

from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser

# ================== LOAD ENV ==================
load_dotenv()

# ================== GROQ / LANGCHAIN ==================
llm = ChatGroq(
    model="llama-3.3-70b-versatile",
    temperature=0.3
)

json_parser = JsonOutputParser()

# ================== OUTPUT DIRS ==================
OUTPUT_DIR = Path("output")
SECTIONS_DIR = OUTPUT_DIR / "sections"


# ================== HELPERS ==================




def ensure_dirs():
    OUTPUT_DIR.mkdir(exist_ok=True)
    SECTIONS_DIR.mkdir(exist_ok=True)


def save_file(path, content):
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)


# ================== LANGCHAIN PROMPTS ==================

PLANNER_PROMPT = ChatPromptTemplate.from_template("""
You are a detailed website planner.

User Goal: {user_goal}
Target Audience: {target_audience}
Style Preference: {style}

Generate a page plan using this JSON schema strictly:
{{
  "page_type": "string",
  "design_constraints": {{
    "framework": "string",
    "responsive": true,
    "accessibility_level": "basic",
    "css_strategy": "scoped"
  }},
  "sections": [
    {{
      "id": "string",
      "purpose": "string",
      "priority": "high | medium | low",
      "allowed_elements": ["string"],
      "disallowed_elements": ["string"]
    }}
  ]
}}
""")

GENERATOR_PROMPT = ChatPromptTemplate.from_template("""
You are a Frontend Developer AI.

Rules:
- Generate ONLY one section
- Semantic HTML only
- No inline CSS
- Mobile-first
- Scoped CSS
- Output ONLY valid JSON

Global constraints:
{design_constraints}

Section spec:
{section}

Return JSON strictly in this format:
{{
  "section_id": "string",
  "html": "string",
  "css": "string"
}}
""")

EVALUATOR_PROMPT = ChatPromptTemplate.from_template("""
You are a strict frontend code reviewer.

Rules:
- Do NOT rewrite code
- Do NOT explain
- Output ONLY JSON

Global constraints:
{design_constraints}

Section plan:
{section}

HTML:
{html}

CSS:
{css}

Evaluate for:
- Semantic correctness
- Accessibility basics
- CSS scope isolation
- Responsiveness
- Alignment with purpose
- Disallowed elements

Return JSON strictly:
{{
  "approved": true | false,
  "issues": ["string"],
  "fix_suggestions": ["string"]
}}
""")


# ================== STREAMLIT UI ==================

st.set_page_config(page_title="PEV HTML Agent", layout="wide")
st.title(" HTML Generator")

user_goal = st.text_input("User Goal", "Landing page for an AI startup")
target_audience = st.text_input("Target Audience", "Enterprise users")
style = st.text_input("Style Preference", "Modern and clean")

if st.button("Generate Website"):
    ensure_dirs()

    # ---------- PLANNER (LANGCHAIN) ----------
    st.subheader("1️⃣ Planning Page Structure")

    planner_chain = PLANNER_PROMPT | llm | json_parser
    try:
        plan = planner_chain.invoke({
            "user_goal": user_goal,
            "target_audience": target_audience,
            "style": style
        })
    except Exception as e:
        st.error(f"Planning failed: {e}")
        st.stop()

    with st.expander("View Full Plan (Debug)", expanded=False):
        st.json(plan)

    design_constraints = plan["design_constraints"]
    sections = plan["sections"]

    compiled_html = []
    compiled_css = []

    # ---------- SECTION LOOP ----------
    for section in sections:
        st.subheader(f"2️⃣ Section: {section['id']}")


        approved = False
        html_content = ""
        css_content = ""
        feedback = []

        for attempt in range(3):
            # Formulate input for generation (include feedback if retry)
            gen_input = {
                "design_constraints": json.dumps(design_constraints),
                "section": json.dumps(section)
            }
           
            
            if attempt > 0:
                st.info(f"🔄 Attempt {attempt + 1}: Fixing issues from previous run...")
               
                pass

            gen_chain = GENERATOR_PROMPT | llm | json_parser
            generated = gen_chain.invoke(gen_input)
            
            html_content = generated["html"]
            css_content = generated["css"]

            # Evaluate
            eval_chain = EVALUATOR_PROMPT | llm | json_parser
            evaluation = eval_chain.invoke({
                "design_constraints": json.dumps(design_constraints),
                "section": json.dumps(section),
                "html": html_content,
                "css": css_content
            })

            # st.json(evaluation)

            if evaluation["approved"]:
                approved = True
                break
            else:
                feedback = evaluation["fix_suggestions"]
        
        # If still not approved after retries, show warning but proceed (don't stop)
        if not approved:
            st.warning(f" Section {section['id']} had issues but we are proceeding.")
            
        # ---- SAVE ----
        save_file(SECTIONS_DIR / f"{section['id']}.html", html_content)
        save_file(SECTIONS_DIR / f"{section['id']}.css", css_content)

        compiled_html.append(html_content)
        compiled_css.append(css_content)

    # ---------- COMPILE ----------
    st.subheader("3️⃣ Compiling Final Output")

    final_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{user_goal}</title>
  <link rel="stylesheet" href="styles.css">
</head>
<body>
{chr(10).join(compiled_html)}
</body>
</html>
"""

    save_file(OUTPUT_DIR / "index.html", final_html)
    save_file(OUTPUT_DIR / "styles.css", "\n\n".join(compiled_css))

    st.success(" Website generated successfully")
    
    col1, col2 = st.columns(2)
    with col1:
        st.subheader("index.html")
        st.code(final_html, language="html")
    with col2:
        st.subheader("styles.css")
        st.code("\n\n".join(compiled_css), language="css")
