import os

import streamlit as st
from dotenv import load_dotenv

from roles import ROLES
from screening import screen_candidates
from sourcing import (
    extract_top_n_from_query,
    filter_candidates_by_natural_query,
    fetch_unipile_candidates_with_variants,
    fetch_unipile_profiles_bulk,
    generate_sourcing_output,
    list_unipile_accounts,
    rank_real_candidates,
)
from utils import (
    enrich_candidates_with_unipile_profile,
    export_to_csv,
    parse_candidate_csv,
    render_copy_button,
    validate_api_key,
)

# Load environment variables
try:
    load_dotenv()
except UnicodeDecodeError:
    # Fallback for UTF-16 .env files created on Windows
    load_dotenv(encoding="utf-16")

# --- Page Configuration ---
st.set_page_config(
    page_title="Kashf (ﻛﺸﻒ — Discovery)",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded"
)

# --- Custom CSS for Branding ---
def load_css(file_name):
    with open(file_name, encoding="utf-8") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

def format_inline_list(items):
    cleaned = [item for item in items if item]
    return ", ".join(cleaned) if cleaned else "N/A"

def format_bullet_list(items):
    cleaned = [item for item in items if item]
    if not cleaned:
        return "- N/A"
    return "\n".join(f"- {item}" for item in cleaned)

def format_code_block(value):
    safe_value = value if value else "N/A"
    return f"```\n{safe_value}\n```"


def request_auto_launch_from_query():
    st.session_state["auto_launch_from_query"] = True

def render_section(title, body, section_id, filename, mime="text/plain"):
    st.markdown(f"### {title}")
    copy_col, download_col = st.columns([1, 1])
    with copy_col:
        render_copy_button(body, f"copy_{section_id}")
    with download_col:
        st.download_button(
            "📥 Download",
            data=body,
            file_name=filename,
            mime=mime,
            key=f"dl_{section_id}"
        )
    st.markdown(body)
    st.divider()

def build_real_shortlist_body(shortlist, notes=None):
    lines = []
    if notes:
        lines.append("**Notes**")
        lines.append(notes)
        lines.append("")

    for idx, candidate in enumerate(shortlist, 1):
        rank = candidate.get("rank", idx)
        name = candidate.get("name", "N/A")
        title = candidate.get("title", "N/A")
        company = candidate.get("company", "N/A")
        location = candidate.get("location", "N/A")
        profile_url = candidate.get("profile_url", "")
        builder_score = candidate.get("builder_score", "N/A")
        readiness = candidate.get("islamic_finance_readiness", "N/A")
        evidence = candidate.get("evidence", "N/A")
        why_top = candidate.get("why_top", "N/A")
        outreach = candidate.get("outreach_message", "")

        lines.append(f"**#{rank} {name}** — {title} | {company}")
        lines.append(f"- Location: {location}")
        if profile_url:
            lines.append(f"- Profile: {profile_url}")
        lines.append(f"- Builder Score: {builder_score}/10")
        lines.append(f"- Islamic Finance Readiness: {readiness}")
        lines.append(f"- Evidence: {evidence}")
        lines.append(f"- Why Top: {why_top}")
        if outreach:
            lines.append("- Outreach Message:")
            lines.append(format_code_block(outreach))
        lines.append("")

    return "\n".join(lines).strip() if lines else "N/A"

def build_sourcing_sections(output, real_shortlist=None, real_shortlist_notes=None):
    sections = []

    dna = output.get("ideal_candidate_dna", {})
    dna_body = (
        "**Must-Have Skills**\n"
        f"{format_bullet_list(dna.get('must_have_skills', []))}\n\n"
        "**Nice-to-Have Skills**\n"
        f"{format_bullet_list(dna.get('nice_to_have_skills', []))}\n\n"
        "**Ideal Background**\n"
        f"{dna.get('ideal_background', 'N/A')}\n\n"
        "**Islamic Finance Requirements**\n"
        f"{dna.get('islamic_finance_requirements', 'N/A')}\n\n"
        "**Culture Fit Markers**\n"
        f"{format_bullet_list(dna.get('culture_fit_markers', []))}\n\n"
        "**Red Flags**\n"
        f"{format_bullet_list(dna.get('red_flags', []))}"
    )
    sections.append({
        "id": "dna",
        "title": "📋 Section 1: Ideal Candidate DNA",
        "body": dna_body,
        "filename": "section_1_ideal_candidate_dna.txt"
    })

    search = output.get("search_strings", {})
    search_body = (
        "**LinkedIn (Broad)**\n"
        f"{format_code_block(search.get('linkedin_broad', ''))}\n\n"
        "**LinkedIn (Medium)**\n"
        f"{format_code_block(search.get('linkedin_medium', ''))}\n\n"
        "**LinkedIn (Narrow)**\n"
        f"{format_code_block(search.get('linkedin_narrow', ''))}\n\n"
        "**GitHub/StackOverflow**\n"
        f"{format_code_block(search.get('github_stackoverflow', ''))}\n\n"
        "**Bayt/Naukrigulf/GulfTalent**\n"
        f"{format_code_block(search.get('regional_job_boards', ''))}\n\n"
        "**Communities to Mine**\n"
        f"{format_bullet_list(search.get('communities', []))}"
    )
    sections.append({
        "id": "search",
        "title": "🔍 Section 2: Ready-to-Use Search Strings",
        "body": search_body,
        "filename": "section_2_search_strings.txt"
    })

    if real_shortlist:
        personas_body = build_real_shortlist_body(real_shortlist, real_shortlist_notes)
        personas_title = f"👥 Section 3: Real Candidate Shortlist (Top {len(real_shortlist)})"
        personas_filename = "section_3_real_candidates.txt"
    else:
        personas = output.get("candidate_personas", [])
        if personas:
            persona_blocks = []
            for i, persona in enumerate(personas, 1):
                persona_blocks.append(
                    f"**{i}. {persona.get('name', 'N/A')}** — {persona.get('current_company', 'N/A')} | {persona.get('current_role', 'N/A')}\n"
                    f"- Key Skills: {format_inline_list(persona.get('key_skills', []))}\n"
                    f"- Years of Experience: {persona.get('years_experience', 'N/A')}\n"
                    f"- Islamic Finance Exposure: {persona.get('islamic_finance_exposure', 'N/A')}\n"
                    f"- Unique Angle: {persona.get('unique_angle', 'N/A')}\n"
                    f"- Builder Score: {persona.get('builder_score', 'N/A')}/10\n"
                    f"- Why Fit mal.ai: {persona.get('why_fit_mal_ai', 'N/A')}\n"
                    f"- Best Approach Angle: {persona.get('best_approach_angle', 'N/A')}"
                )
            personas_body = "\n\n".join(persona_blocks)
        else:
            personas_body = "N/A"
        personas_title = "👥 Section 3: AI-Generated Candidate Personas (10 Profiles)"
        personas_filename = "section_3_candidate_personas.txt"
    sections.append({
        "id": "personas",
        "title": personas_title,
        "body": personas_body,
        "filename": personas_filename
    })

    templates = output.get("outreach_templates", {})
    template_order = [
        "linkedin_inmail_1",
        "linkedin_inmail_2",
        "linkedin_inmail_3",
        "follow_up_message",
        "passive_candidate_nurture"
    ]
    if templates:
        template_blocks = []
        for key in template_order:
            title = key.replace("_", " ").title()
            template_blocks.append(
                f"**{title}**\n{format_code_block(templates.get(key, ''))}"
            )
        templates_body = "\n\n".join(template_blocks)
    else:
        templates_body = "N/A"
    sections.append({
        "id": "outreach",
        "title": "✉️ Section 4: Outreach Templates (Ready to Copy-Paste)",
        "body": templates_body,
        "filename": "section_4_outreach_templates.txt"
    })

    framework = output.get("screening_framework", {})
    questions = framework.get("questions", [])
    framework_body = f"**Salary Benchmark (AED/month)**\n{framework.get('salary_benchmark_aed_month', 'N/A')}\n\n"
    if questions:
        for i, question in enumerate(questions, 1):
            framework_body += (
                f"**Q{i} ({question.get('category', 'N/A')})**\n"
                f"- Question: {question.get('question', 'N/A')}\n"
                f"- Great Answer: {question.get('great_answer', 'N/A')}\n"
                f"- Red Flag: {question.get('red_flag_answer', 'N/A')}\n\n"
            )
        framework_body = framework_body.rstrip()
    else:
        framework_body += "No interview questions returned."
    sections.append({
        "id": "framework",
        "title": "❓ Section 5: Screening Framework",
        "body": framework_body,
        "filename": "section_5_screening_framework.txt"
    })

    job_description = output.get("job_description", "")
    job_body = format_code_block(job_description)
    sections.append({
        "id": "job_description",
        "title": "📄 Section 6: Job Description (Ready to Post)",
        "body": job_body,
        "filename": "section_6_job_description.txt"
    })

    return sections

def build_candidate_body(candidate):
    strengths = format_bullet_list(candidate.get("strengths", []))
    concerns = format_bullet_list(candidate.get("gaps_and_concerns", []))
    questions = candidate.get("personalized_interview_questions", [])
    if questions:
        questions_body = "\n".join(
            f"- {q.get('question', 'N/A')} (Why: {q.get('why_important', 'N/A')})"
            for q in questions
        )
    else:
        questions_body = "- N/A"

    body = (
        f"**Overall Match Score:** {candidate.get('overall_match_score', 'N/A')}/100\n\n"
        "**Strengths**\n"
        f"{strengths}\n\n"
        "**Gaps and Concerns**\n"
        f"{concerns}\n\n"
        f"**Islamic Finance Readiness:** {candidate.get('islamic_finance_readiness', 'N/A')}\n\n"
        f"**Evidence:** {candidate.get('islamic_finance_evidence', 'N/A')}\n\n"
        f"**Builder Score:** {candidate.get('builder_score', 'N/A')}/10\n\n"
        f"**Builder Score Reasoning:** {candidate.get('builder_score_reasoning', 'N/A')}\n\n"
        f"**Culture Fit:** {candidate.get('culture_fit', 'N/A')}\n\n"
        f"**Culture Fit Reasoning:** {candidate.get('culture_fit_reasoning', 'N/A')}\n\n"
        f"**Verdict:** {candidate.get('verdict', 'N/A')}\n\n"
        f"**Verdict Reasoning:** {candidate.get('verdict_reasoning', 'N/A')}\n\n"
        "**Personalized Interview Questions**\n"
        f"{questions_body}"
    )

    outreach = candidate.get("personalized_outreach_message")
    if candidate.get("verdict") in ["STRONG YES", "YES"] and outreach:
        body += f"\n\n**Personalized Outreach Message**\n{format_code_block(outreach)}"

    return body

def build_comparison_rows(comparison):
    candidates = comparison.get("candidates", [])
    metrics = [
        ("Technical Fit", "technical_fit"),
        ("Islamic Finance Knowledge", "islamic_finance_knowledge"),
        ("Startup Readiness", "startup_readiness"),
        ("Builder Score", "builder_score"),
        ("Culture Fit", "culture_fit"),
        ("Overall Score", "overall_score")
    ]
    rows = []
    for i, name in enumerate(candidates):
        row = {"Candidate": name}
        for label, key in metrics:
            values = comparison.get(key, [])
            row[label] = values[i] if i < len(values) else "N/A"
        rows.append(row)
    return rows

def build_markdown_table(rows, headers):
    if not rows:
        return "N/A"
    header_line = "| " + " | ".join(headers) + " |"
    divider = "| " + " | ".join(["---"] * len(headers)) + " |"
    lines = [header_line, divider]
    for row in rows:
        lines.append("| " + " | ".join(str(row.get(h, "N/A")) for h in headers) + " |")
    return "\n".join(lines)


KNOWN_UNIPILE_BASE_URLS = [
    "https://api19.unipile.com:14923/api/v1",
    "https://api1.unipile.com:13111/api/v1",
]


def normalize_unipile_base_url(base_url):
    cleaned = (base_url or "").strip().rstrip("/")
    if not cleaned:
        return ""
    if "/api/v1" not in cleaned:
        if cleaned.endswith("/api"):
            cleaned = f"{cleaned}/v1"
        else:
            cleaned = f"{cleaned}/api/v1"
    return cleaned


def get_unipile_base_url_candidates(preferred_base_url):
    configured_base_url = os.getenv("UNIPILE_API_BASE_URL", "")
    raw_candidates = [preferred_base_url, configured_base_url]
    raw_candidates.extend(KNOWN_UNIPILE_BASE_URLS)

    candidates = []
    seen = set()
    for value in raw_candidates:
        normalized = normalize_unipile_base_url(value)
        if not normalized or normalized in seen:
            continue
        seen.add(normalized)
        candidates.append(normalized)

    return candidates


def extract_unipile_account_ids(accounts):
    ids = []
    for account in accounts:
        if not isinstance(account, dict):
            continue
        account_id = account.get("id") or account.get("account_id")
        if account_id:
            ids.append(account_id)
    return ids


def resolve_unipile_accounts(unipile_secret, credential_type, preferred_base_url):
    attempts = []
    for candidate_base_url in get_unipile_base_url_candidates(preferred_base_url):
        result = list_unipile_accounts(
            unipile_secret=unipile_secret,
            credential_type=credential_type,
            base_url=candidate_base_url,
        )
        attempts.append({"base_url": candidate_base_url, "result": result})
        if "error" not in result:
            return {
                "base_url": candidate_base_url,
                "result": result,
                "attempts": attempts,
            }

    return {
        "error": "Unable to connect to Unipile using known DSN endpoints.",
        "attempts": attempts,
    }

load_css("style.css")

# --- Sidebar ---
with st.sidebar:
    st.markdown("""
    <div class="sidebar-header">
        <h1>Kashf <span class="arabic-subtitle">ﻛﺸﻒ</span></h1>
        <p class="tagline">Discovery</p>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="sidebar-section">
        <h3>About Kashf</h3>
        <p>Kashf is an AI-powered talent sourcing and screening tool custom-built for mal.ai, an AI-native Islamic digital financial platform.</p>
        <p>Our philosophy: <b>ask → act → done</b> — minimal clicks, maximum output, everything flows automatically.</p>
    </div>
    """, unsafe_allow_html=True)

    default_api_key = os.getenv("GROQ_API_KEY", "")
    groq_api_key = st.text_input(
        "Groq API Key",
        value=default_api_key,
        type="password",
        help="Your key stays local — nothing stored."
    )
    if not groq_api_key:
        st.warning("Please enter your Groq API Key to proceed.")
    else:
        is_valid, message = validate_api_key(groq_api_key)
        if not is_valid:
            st.warning(message)

    st.markdown("#### Unipile Connection")
    default_unipile_secret = os.getenv("UNIPILE_ACCESS_TOKEN", "") or os.getenv("UNIPILE_API_KEY", "")
    unipile_credential_type_label = st.selectbox(
        "Unipile Credential Type",
        options=["Access Token", "API Key"],
        index=0,
        help="Use Access Token if you generated a token, or API Key if provided from your Unipile project settings."
    )
    unipile_secret = st.text_input(
        "Unipile Access Token / API Key",
        value=default_unipile_secret,
        type="password",
        help="Used only to fetch your connected LinkedIn candidates from Unipile."
    )

    default_unipile_base_url = normalize_unipile_base_url(
        os.getenv("UNIPILE_API_BASE_URL", KNOWN_UNIPILE_BASE_URLS[0])
    )
    if "unipile_api_base_url" not in st.session_state:
        st.session_state["unipile_api_base_url"] = default_unipile_base_url
    unipile_api_base_url = st.text_input(
        "Unipile API Base URL",
        key="unipile_api_base_url",
        help="Format: https://apiX.unipile.com:PORT/api/v1"
    )

    default_unipile_account_id = os.getenv("UNIPILE_LINKEDIN_ACCOUNT_ID", "EXb6C3YlQYum_tsFKI3cEQ")
    if "unipile_account_id" not in st.session_state:
        st.session_state["unipile_account_id"] = default_unipile_account_id
    unipile_account_id = st.text_input(
        "Unipile LinkedIn Account ID",
        key="unipile_account_id",
        help="Your connected LinkedIn account id in Unipile."
    )

    unipile_api_mode = st.selectbox(
        "Unipile LinkedIn API Mode",
        options=["recruiter", "sales_navigator", "classic"],
        index=2,
        help="Choose based on your LinkedIn subscription connected in Unipile. Trial accounts often work with classic mode first."
    )

    if st.button("Test Unipile Connection"):
        test_credential_type = "access_token" if unipile_credential_type_label == "Access Token" else "api_key"
        resolution = resolve_unipile_accounts(
            unipile_secret=unipile_secret,
            credential_type=test_credential_type,
            preferred_base_url=unipile_api_base_url,
        )

        if "error" in resolution:
            first_result = {}
            if resolution.get("attempts"):
                first_result = resolution["attempts"][0].get("result", {})

            st.error(first_result.get("error") or resolution["error"])
            if first_result.get("error_type") or first_result.get("error_detail"):
                st.caption(
                    f"Type: {first_result.get('error_type') or 'N/A'} | Detail: {first_result.get('error_detail') or 'N/A'}"
                )
            attempted_base_urls = [a.get("base_url") for a in resolution.get("attempts", []) if a.get("base_url")]
            if attempted_base_urls:
                st.caption("Tried base URLs: " + ", ".join(attempted_base_urls))
        else:
            resolved_base_url = resolution["base_url"]
            if normalize_unipile_base_url(unipile_api_base_url) != resolved_base_url:
                st.session_state["unipile_api_base_url"] = resolved_base_url
                st.info(f"Auto-switched to working Unipile base URL: {resolved_base_url}")

            test_result = resolution["result"]
            accounts = test_result.get("accounts", [])
            st.success(f"Connected successfully. Found {len(accounts)} Unipile account(s).")

            available_account_ids = extract_unipile_account_ids(accounts)
            if available_account_ids and unipile_account_id not in available_account_ids:
                st.session_state["unipile_account_id"] = available_account_ids[0]
                st.info(f"Auto-filled account id: {available_account_ids[0]}")

            found_current = any(
                (isinstance(a, dict) and (a.get("id") == unipile_account_id or a.get("account_id") == unipile_account_id))
                for a in accounts
            )
            if found_current:
                st.caption("The configured LinkedIn account id is visible to this credential.")
            else:
                st.warning("Connected, but the configured account id was not found in the returned accounts list.")
    
    st.markdown("""
    <div class="sidebar-footer">
        <p>Built for mal.ai by Siril | HR Operations Lead Candidate</p>
        <p>Privacy Notice: Your API key is used for processing requests and is not stored or shared.</p>
    </div>
    """, unsafe_allow_html=True)

# --- Main Application ---
st.title("Kashf (ﻛﺸﻒ — Discovery)")
st.markdown("<p class=\"app-subtitle\">AI-Powered Talent Sourcing & Screening for mal.ai</p>", unsafe_allow_html=True)

tab1, tab2 = st.tabs(["Source & Reach", "Screen & Rank"])

with tab1:
    st.header("Source & Reach: Full Hiring Pipeline in One Click")
    
    st.markdown("""
    <p class="tab-description">Select a pre-loaded role or paste a custom job description to generate a complete sourcing strategy, candidate personas, outreach messages, screening questions, and a ready-to-post job description.</p>
    """, unsafe_allow_html=True)

    role_options = list(ROLES.keys())
    role_options.insert(0, "Select a pre-loaded role...")
    
    selected_role = st.selectbox("Select a pre-loaded role", role_options)
    
    custom_job_description = st.text_area("Or paste a custom job description here", height=200)

    natural_hiring_query = st.text_area(
        "Natural language hiring query (optional)",
        key="natural_hiring_query",
        on_change=request_auto_launch_from_query,
        height=120,
        placeholder=(
            "Example: I want to hire a senior Python developer with 4+ years in UAE, "
            "strong in Python, JS, backend. Return top 10 candidates."
        ),
        help="Tip: press Ctrl+Enter after editing this query to auto-run in Unipile Live mode.",
    )
    if natural_hiring_query.strip():
        st.caption("Natural query will guide Unipile search keywords and top-N target.")

    st.markdown("#### Real Candidate Sourcing")
    st.caption("Choose Unipile live fetch (connected LinkedIn account) or upload a LinkedIn Recruiter CSV fallback.")

    source_mode = st.radio(
        "Candidate source",
        options=["Unipile Live", "LinkedIn Recruiter CSV"],
        horizontal=True,
    )

    unipile_fetch_limit = st.slider("Unipile fetch size", min_value=10, max_value=100, value=40)
    enrich_profiles = st.checkbox("Enrich with profile lookups (slower, richer data)", value=True)

    candidate_csv = st.file_uploader("Upload LinkedIn Recruiter CSV (optional)", type=["csv"])
    csv_shortlist_size = 20
    if source_mode == "LinkedIn Recruiter CSV":
        csv_shortlist_size = st.slider("Shortlist size", min_value=5, max_value=30, value=20)
    else:
        st.caption("Shortlist size is auto-managed for Unipile Live.")

    role_or_jd_context = ""
    if selected_role != "Select a pre-loaded role...":
        role_or_jd_context = ROLES[selected_role]
    elif custom_job_description:
        role_or_jd_context = custom_job_description

    job_description_to_use = role_or_jd_context
    if natural_hiring_query.strip():
        if job_description_to_use:
            job_description_to_use = (
                f"{job_description_to_use}\n\n"
                f"Specific natural-language hiring query:\n{natural_hiring_query.strip()}"
            )
        else:
            job_description_to_use = natural_hiring_query.strip()

    launch_button_clicked = st.button("Launch Kashf ✨", type="primary")
    auto_launch_requested = (
        source_mode == "Unipile Live"
        and bool((natural_hiring_query or "").strip())
        and bool(st.session_state.get("auto_launch_from_query", False))
    )

    if auto_launch_requested and not launch_button_clicked:
        st.info("Natural query submitted. Running sourcing automatically.")

    launch_requested = launch_button_clicked or auto_launch_requested

    if launch_requested:
        st.session_state["auto_launch_from_query"] = False
        if not groq_api_key:
            st.error("Please enter your Groq API Key in the sidebar to launch Kashf.")
        elif not job_description_to_use:
            st.error("Please select a role, paste a job description, or enter a natural hiring query.")
        else:
            with st.spinner("Generating your full hiring pipeline. This may take a moment..."):
                try:
                    real_shortlist = None
                    real_shortlist_notes = None
                    candidate_csv_valid = True
                    if source_mode == "Unipile Live":
                        unipile_credential_type = "access_token" if unipile_credential_type_label == "Access Token" else "api_key"
                        active_unipile_base_url = normalize_unipile_base_url(unipile_api_base_url)
                        active_unipile_account_id = unipile_account_id

                        if not unipile_secret:
                            st.error("Please enter your Unipile credential in the sidebar.")
                            candidate_csv_valid = False
                        else:
                            resolution = resolve_unipile_accounts(
                                unipile_secret=unipile_secret,
                                credential_type=unipile_credential_type,
                                preferred_base_url=active_unipile_base_url,
                            )

                            if "error" in resolution:
                                first_result = {}
                                if resolution.get("attempts"):
                                    first_result = resolution["attempts"][0].get("result", {})
                                st.error(first_result.get("error") or resolution["error"])
                                attempted_base_urls = [a.get("base_url") for a in resolution.get("attempts", []) if a.get("base_url")]
                                if attempted_base_urls:
                                    st.caption("Tried base URLs: " + ", ".join(attempted_base_urls))
                                candidate_csv_valid = False
                            else:
                                active_unipile_base_url = resolution["base_url"]
                                if normalize_unipile_base_url(unipile_api_base_url) != active_unipile_base_url:
                                    st.session_state["unipile_api_base_url"] = active_unipile_base_url
                                    st.info(f"Using working Unipile base URL: {active_unipile_base_url}")

                                connected_accounts = resolution["result"].get("accounts", [])
                                available_account_ids = extract_unipile_account_ids(connected_accounts)
                                if not active_unipile_account_id and available_account_ids:
                                    active_unipile_account_id = available_account_ids[0]
                                    st.session_state["unipile_account_id"] = active_unipile_account_id
                                    st.info(f"Using first available Unipile account id: {active_unipile_account_id}")
                                elif available_account_ids and active_unipile_account_id not in available_account_ids:
                                    active_unipile_account_id = available_account_ids[0]
                                    st.session_state["unipile_account_id"] = active_unipile_account_id
                                    st.info(f"Configured account id was not found. Switched to: {active_unipile_account_id}")

                                if not active_unipile_account_id:
                                    st.error("No usable Unipile account id found. Connect LinkedIn in Unipile first.")
                                    candidate_csv_valid = False

                        if candidate_csv_valid:
                            requested_top_n = extract_top_n_from_query(
                                natural_hiring_query,
                                default_size=10,
                                min_size=1,
                                max_size=30,
                            )
                            desired_candidate_pool = max(20, min(100, requested_top_n * 5))
                            effective_fetch_limit = max(unipile_fetch_limit, min(100, requested_top_n * 5))

                            mode_sequence = [
                                unipile_api_mode,
                                *[
                                    mode
                                    for mode in ["classic", "sales_navigator", "recruiter"]
                                    if mode != unipile_api_mode
                                ],
                            ]

                            live_result = {}
                            effective_unipile_api_mode = unipile_api_mode
                            attempted_modes = []

                            for mode in mode_sequence:
                                attempted_modes.append(mode)
                                mode_result = fetch_unipile_candidates_with_variants(
                                    unipile_secret=unipile_secret,
                                    account_id=active_unipile_account_id,
                                    selected_role=selected_role,
                                    job_description=role_or_jd_context or job_description_to_use,
                                    natural_query=natural_hiring_query,
                                    desired_count=desired_candidate_pool,
                                    per_variant_limit=effective_fetch_limit,
                                    max_pages_per_variant=2,
                                    credential_type=unipile_credential_type,
                                    base_url=active_unipile_base_url,
                                    api_mode=mode,
                                )

                                if (
                                    "error" in mode_result
                                    and mode_result.get("error_type") == "errors/feature_not_subscribed"
                                ):
                                    live_result = mode_result
                                    continue

                                live_result = mode_result
                                effective_unipile_api_mode = mode
                                if mode != unipile_api_mode and "error" not in mode_result:
                                    st.info(
                                        f"Selected mode '{unipile_api_mode}' is not subscribed. "
                                        f"Auto-switched to '{mode}' for this run."
                                    )
                                break

                            if "error" in live_result:
                                st.error(live_result["error"])
                                if live_result.get("error_type") or live_result.get("error_detail"):
                                    st.caption(
                                        f"Type: {live_result.get('error_type') or 'N/A'} | Detail: {live_result.get('error_detail') or 'N/A'}"
                                    )
                                if "401" in live_result.get("error", ""):
                                    st.info(
                                        "401 usually means wrong credential type, expired token/API key, incorrect account_id, or wrong Unipile base URL/DSN."
                                    )
                                if live_result.get("error_type") == "errors/feature_not_subscribed":
                                    st.info(
                                        "This Unipile workspace is not subscribed for the requested LinkedIn API mode. "
                                        "Try classic mode or use LinkedIn Recruiter CSV fallback."
                                    )
                                if len(attempted_modes) > 1:
                                    st.caption("Tried API modes: " + ", ".join(attempted_modes))
                                candidate_csv_valid = False
                            else:
                                candidates = live_result.get("candidates", [])
                                keyword_variants = live_result.get("keyword_variants", [])
                                if keyword_variants:
                                    st.caption(f"Natural-query keywords used: {keyword_variants[0]}")

                                if not candidates:
                                    st.warning("Unipile returned no PEOPLE results for this role/search. Try another API mode or broader role keywords.")
                                    candidate_csv_valid = False
                                else:
                                    st.info(f"Fetched {len(candidates)} candidates from Unipile search.")

                                    if natural_hiring_query.strip() and len(candidates) < requested_top_n:
                                        st.warning(
                                            "Found fewer candidates than requested in your query. "
                                            "Try broader wording (location/skills less strict) or increase Unipile fetch size."
                                        )

                                    if enrich_profiles:
                                        identifiers = [
                                            c.get("provider_id") or c.get("public_identifier")
                                            for c in candidates
                                        ]
                                        profile_lookup, profile_errors = fetch_unipile_profiles_bulk(
                                            unipile_secret=unipile_secret,
                                            account_id=active_unipile_account_id,
                                            identifiers=identifiers,
                                            linkedin_api=effective_unipile_api_mode,
                                            credential_type=unipile_credential_type,
                                            base_url=active_unipile_base_url,
                                        )
                                        candidates = enrich_candidates_with_unipile_profile(candidates, profile_lookup)
                                        if profile_errors:
                                            st.caption(f"Profile enrichment completed with {len(profile_errors)} non-blocking lookup errors.")

                                    if natural_hiring_query.strip():
                                        candidates = filter_candidates_by_natural_query(
                                            candidates,
                                            natural_hiring_query,
                                            min_results=min(requested_top_n, 8),
                                        )
                                        st.caption(
                                            f"Applied natural-query relevance scoring. Candidate pool for ranking: {len(candidates)}"
                                        )

                                    unipile_shortlist_size = max(1, min(len(candidates), requested_top_n))
                                    st.caption(
                                        f"Auto shortlist size for Unipile Live: {unipile_shortlist_size}"
                                    )

                                    shortlist_output = rank_real_candidates(
                                        candidates,
                                        job_description_to_use,
                                        groq_api_key,
                                        shortlist_size=unipile_shortlist_size,
                                    )
                                    if "error" in shortlist_output:
                                        st.error(f"Error ranking Unipile candidates: {shortlist_output['error']}")
                                        candidate_csv_valid = False
                                    else:
                                        real_shortlist = shortlist_output.get("shortlist", [])
                                        real_shortlist_notes = shortlist_output.get("shortlist_notes", "")
                    else:
                        if candidate_csv is not None:
                            try:
                                candidates, mapping = parse_candidate_csv(candidate_csv.getvalue(), max_rows=200)
                            except ValueError as exc:
                                st.error(str(exc))
                                candidate_csv_valid = False
                                candidates = []
                                mapping = {}

                            if candidate_csv_valid and not candidates:
                                st.error("No candidates found in the CSV file.")
                                candidate_csv_valid = False

                            if candidate_csv_valid:
                                mapping_summary = (
                                    f"Name: {mapping.get('name') or 'N/A'}, "
                                    f"Title: {mapping.get('title') or 'N/A'}, "
                                    f"Company: {mapping.get('company') or 'N/A'}, "
                                    f"Location: {mapping.get('location') or 'N/A'}, "
                                    f"Profile URL: {mapping.get('profile_url') or 'N/A'}"
                                )
                                st.info(f"Detected CSV columns -> {mapping_summary}")

                                shortlist_output = rank_real_candidates(
                                    candidates,
                                    job_description_to_use,
                                    groq_api_key,
                                    shortlist_size=csv_shortlist_size
                                )
                                if "error" in shortlist_output:
                                    st.error(f"Error ranking LinkedIn candidates: {shortlist_output['error']}")
                                    candidate_csv_valid = False
                                else:
                                    real_shortlist = shortlist_output.get("shortlist", [])
                                    real_shortlist_notes = shortlist_output.get("shortlist_notes", "")
                        else:
                            st.warning("Upload a CSV file or switch to Unipile Live.")
                            candidate_csv_valid = False

                    if source_mode == "LinkedIn Recruiter CSV" and candidate_csv is not None and not candidate_csv_valid:
                        st.warning("Fix the CSV format and relaunch to generate a real-candidate shortlist.")

                    if source_mode == "Unipile Live" and not candidate_csv_valid:
                        st.warning("Fix Unipile connection/search settings and relaunch.")

                    if candidate_csv_valid or real_shortlist is not None:
                        output = generate_sourcing_output(job_description_to_use, groq_api_key)
                        if "error" not in output:
                            st.success("✅ Generation complete!")
                            for section in build_sourcing_sections(output, real_shortlist, real_shortlist_notes):
                                render_section(
                                    section["title"],
                                    section["body"],
                                    f"source_{section['id']}",
                                    section["filename"]
                                )
                        else:
                            if real_shortlist:
                                st.warning(
                                    "Core sourcing JSON generation failed in this run, but your real-candidate shortlist is ready below."
                                )
                                shortlist_body = build_real_shortlist_body(real_shortlist, real_shortlist_notes)
                                render_section(
                                    f"👥 Section 3: Real Candidate Shortlist (Top {len(real_shortlist)})",
                                    shortlist_body,
                                    "source_personas_fallback",
                                    "section_3_real_candidates.txt",
                                )
                            st.error(f"Error generating output: {output['error']}")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")

with tab2:
    st.header("Screen & Rank: Paste Resumes, Get Instant Verdicts")
    
    st.markdown("""
    <p class="tab-description">Paste one or more candidate resumes/LinkedIn profiles and select the job description they are being evaluated against to get instant, nuanced screening verdicts and rankings.</p>
    """, unsafe_allow_html=True)

    candidate_input = st.text_area("Paste candidate resumes/LinkedIn profiles here (separate multiple with ---)", height=300)
    
    # Need to make sure the job description used for screening is consistent with what was used for sourcing
    # For now, let's allow selecting again or pasting
    screening_role_options = list(ROLES.keys())
    screening_role_options.insert(0, "Select a pre-loaded role for screening...")
    
    selected_screening_role = st.selectbox("Select the job role for screening", screening_role_options)
    custom_screening_job_description = st.text_area("Or paste the job description for screening here", height=150)

    job_description_for_screening = ""
    if selected_screening_role != "Select a pre-loaded role for screening...":
        job_description_for_screening = ROLES[selected_screening_role]
    elif custom_screening_job_description:
        job_description_for_screening = custom_screening_job_description

    if st.button("Screen Candidates 🔍", type="primary"):
        if not groq_api_key:
            st.error("Please enter your Groq API Key in the sidebar to screen candidates.")
        elif not candidate_input:
            st.error("Please paste at least one candidate resume/profile.")
        elif not job_description_for_screening:
            st.error("Please select or paste the job description for screening.")
        else:
            with st.spinner("Screening candidates. This may take a moment..."):
                try:
                    num_candidates = len([c.strip() for c in candidate_input.split("---") if c.strip()])
                    output = screen_candidates(candidate_input, job_description_for_screening, groq_api_key)
                    if "error" not in output:
                        st.success("✅ Screening complete!")

                        candidates = output.get("candidates", [])
                        for i, candidate in enumerate(candidates, 1):
                            name = candidate.get("name", f"Candidate {i}")
                            body = build_candidate_body(candidate)
                            render_section(
                                f"Candidate {i}: {name}",
                                body,
                                f"candidate_{i}",
                                f"candidate_{i}_screening.txt"
                            )

                        if num_candidates > 1 and "comparison_table" in output:
                            comparison_rows = build_comparison_rows(output["comparison_table"])
                            headers = ["Candidate", "Technical Fit", "Islamic Finance Knowledge", "Startup Readiness", "Builder Score", "Culture Fit", "Overall Score"]
                            comparison_md = build_markdown_table(comparison_rows, headers)
                            csv_data, _ = export_to_csv(comparison_rows, filename="candidate_comparison.csv")

                            st.markdown("### 📊 Candidate Comparison")
                            copy_col, download_col = st.columns([1, 1])
                            with copy_col:
                                render_copy_button(comparison_md, "copy_comparison")
                            with download_col:
                                st.download_button(
                                    "📥 Download",
                                    data=csv_data,
                                    file_name="candidate_comparison.csv",
                                    mime="text/csv",
                                    key="dl_comparison"
                                )
                            st.dataframe(comparison_rows, use_container_width=True)
                            st.divider()

                        if num_candidates > 1 and "final_ranking" in output:
                            ranking_lines = []
                            for ranking in output.get("final_ranking", []):
                                ranking_lines.append(
                                    f"- **Rank {ranking.get('rank', 'N/A')}**: {ranking.get('candidate', 'N/A')} "
                                    f"(Score: {ranking.get('overall_score', 'N/A')}/10) — {ranking.get('reasoning', 'N/A')}"
                                )
                            ranking_body = "\n".join(ranking_lines) if ranking_lines else "N/A"
                            render_section(
                                "🏆 Final Ranking",
                                ranking_body,
                                "final_ranking",
                                "final_ranking.txt"
                            )

                        if "who_to_call_first" in output:
                            who_body = output.get("who_to_call_first", "N/A")
                            render_section(
                                "📞 Who to Call First",
                                who_body,
                                "who_to_call_first",
                                "who_to_call_first.txt"
                            )
                    else:
                        st.error(f"Error screening candidates: {output['error']}")
                except Exception as e:
                    st.error(f"An error occurred: {str(e)}")

