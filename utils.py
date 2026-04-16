import json
import csv
import io
from datetime import datetime
from urllib.parse import urlencode

import streamlit.components.v1 as components

def generate_copy_button_html(content, button_id):
    """Generate HTML for a copy button."""
    return f"""
    <button onclick="navigator.clipboard.writeText('{content.replace(chr(39), chr(92) + chr(39))}'); alert('Copied to clipboard!');" 
            style="background-color: #c9a84c; color: #0f1328; border: none; padding: 8px 12px; border-radius: 4px; cursor: pointer; font-weight: 600;">
        📋 Copy
    </button>
    """

def generate_download_button_html(content, filename, button_id):
    """Generate HTML for a download button."""
    return f"""
    <button onclick="downloadFile('{content.replace(chr(39), chr(92) + chr(39))}', '{filename}');" 
            style="background-color: #c9a84c; color: #0f1328; border: none; padding: 8px 12px; border-radius: 4px; cursor: pointer; font-weight: 600;">
        📥 Download
    </button>
    """

def render_copy_button(content, button_id, label="📋 Copy"):
    """Render a client-side copy button using a small HTML/JS component."""
    js_content = json.dumps(content)
    js_label = json.dumps(label)
    html = f"""
    <button id="{button_id}"
            style="background-color: #c9a84c; color: #0f1328; border: none; padding: 8px 12px; border-radius: 4px; cursor: pointer; font-weight: 600;">
        {label}
    </button>
    <script>
    (function() {{
        const btn = document.getElementById("{button_id}");
        if (!btn) return;
        btn.addEventListener("click", async () => {{
            try {{
                await navigator.clipboard.writeText({js_content});
                const original = btn.textContent;
                btn.textContent = "Copied!";
                setTimeout(() => {{ btn.textContent = {js_label}; }}, 1200);
            }} catch (err) {{
                alert("Copy failed. Please copy manually.");
            }}
        }});
    }})();
    </script>
    """
    components.html(html, height=45)

def decode_csv_bytes(file_bytes):
    """Decode CSV bytes with common encodings used on Windows exports."""
    for encoding in ("utf-8-sig", "utf-16", "utf-8"):
        try:
            return file_bytes.decode(encoding)
        except UnicodeDecodeError:
            continue
    raise ValueError("Unable to decode CSV. Please export as UTF-8.")

def normalize_header(header):
    return header.strip().lower().replace(" ", "_").replace("-", "_")

def find_column(headers, keywords):
    normalized = {header: normalize_header(header) for header in headers}
    for header, normalized_header in normalized.items():
        for keyword in keywords:
            if keyword in normalized_header:
                return header
    return None

def detect_candidate_columns(headers):
    return {
        "name": find_column(headers, ["full_name", "name", "candidate_name"]),
        "first_name": find_column(headers, ["first_name", "firstname", "first"]),
        "last_name": find_column(headers, ["last_name", "lastname", "last"]),
        "title": find_column(headers, ["current_title", "title", "headline", "role"]),
        "company": find_column(headers, ["current_company", "company", "employer"]),
        "location": find_column(headers, ["location", "city", "region", "country"]),
        "summary": find_column(headers, ["summary", "about", "headline", "description", "notes"]),
        "skills": find_column(headers, ["skills", "skill"]),
        "profile_url": find_column(headers, ["profile_url", "linkedin_url", "public_profile", "url"])
    }

def parse_candidate_csv(file_bytes, max_rows=200):
    """Parse a CSV export into normalized candidate dictionaries."""
    decoded = decode_csv_bytes(file_bytes)
    reader = csv.DictReader(io.StringIO(decoded))
    if not reader.fieldnames:
        raise ValueError("CSV file has no headers.")

    mapping = detect_candidate_columns(reader.fieldnames)

    def safe_get(row, key):
        if not key:
            return ""
        value = row.get(key, "")
        return value.strip() if isinstance(value, str) else value

    candidates = []
    for index, row in enumerate(reader):
        if index >= max_rows:
            break

        name = safe_get(row, mapping.get("name"))
        if not name:
            first_name = safe_get(row, mapping.get("first_name"))
            last_name = safe_get(row, mapping.get("last_name"))
            name = " ".join(part for part in [first_name, last_name] if part)
        if not name:
            name = f"Candidate {index + 1}"

        candidates.append({
            "name": name,
            "title": safe_get(row, mapping.get("title")),
            "company": safe_get(row, mapping.get("company")),
            "location": safe_get(row, mapping.get("location")),
            "summary": safe_get(row, mapping.get("summary")),
            "skills": safe_get(row, mapping.get("skills")),
            "profile_url": safe_get(row, mapping.get("profile_url"))
        })

    return candidates, mapping

def build_unipile_search_url(base_url, account_id, limit=20, cursor=None):
    """Build Unipile linkedin search URL with required query parameters."""
    query = {
        "account_id": account_id,
        "limit": max(1, min(limit, 100))
    }
    if cursor:
        query["cursor"] = cursor
    return f"{base_url.rstrip('/')}/linkedin/search?{urlencode(query)}"

def normalize_unipile_people_results(items):
    """Normalize Unipile PEOPLE search results into candidate dictionaries."""
    candidates = []
    for item in items:
        if item.get("type") != "PEOPLE":
            continue

        current_positions = item.get("current_positions") or []
        primary_position = current_positions[0] if current_positions else {}
        skills_raw = item.get("skills") or []
        skill_names = []
        for skill in skills_raw:
            if isinstance(skill, dict):
                if skill.get("name"):
                    skill_names.append(skill.get("name"))
            elif isinstance(skill, str):
                skill_names.append(skill)

        summary_parts = []
        if item.get("headline"):
            summary_parts.append(item.get("headline"))
        if primary_position.get("description"):
            summary_parts.append(primary_position.get("description"))
        summary = " | ".join(summary_parts)

        profile_url = (
            item.get("public_profile_url")
            or item.get("profile_url")
            or ""
        )

        candidates.append({
            "name": item.get("name") or " ".join(
                p for p in [item.get("first_name"), item.get("last_name")] if p
            ) or "Unknown",
            "title": primary_position.get("role") or item.get("headline") or "",
            "company": primary_position.get("company") or "",
            "location": item.get("location") or "",
            "summary": summary,
            "skills": ", ".join(skill_names),
            "profile_url": profile_url,
            "public_identifier": item.get("public_identifier") or "",
            "provider_id": item.get("id") or ""
        })

    return candidates

def enrich_candidates_with_unipile_profile(candidates, profile_lookup):
    """Merge profile response details into normalized candidates."""
    enriched = []
    for candidate in candidates:
        profile = profile_lookup.get(candidate.get("provider_id")) or profile_lookup.get(candidate.get("public_identifier")) or {}
        headline = profile.get("headline") if isinstance(profile, dict) else None
        summary = profile.get("summary") if isinstance(profile, dict) else None

        updated = dict(candidate)
        if headline and not updated.get("title"):
            updated["title"] = headline

        if summary:
            base_summary = updated.get("summary", "")
            if base_summary:
                updated["summary"] = f"{base_summary} | {summary}"
            else:
                updated["summary"] = summary

        if isinstance(profile, dict):
            updated["profile_url"] = (
                updated.get("profile_url")
                or profile.get("public_profile_url")
                or profile.get("profile_url")
                or ""
            )

            if not updated.get("company"):
                work = profile.get("work_experience") or []
                if work and isinstance(work[0], dict):
                    updated["company"] = work[0].get("company") or ""

            if not updated.get("skills"):
                skills = profile.get("skills") or []
                skill_names = []
                for skill in skills:
                    if isinstance(skill, dict) and skill.get("name"):
                        skill_names.append(skill.get("name"))
                    elif isinstance(skill, str):
                        skill_names.append(skill)
                updated["skills"] = ", ".join(skill_names)

        enriched.append(updated)

    return enriched

def export_to_json(data, filename=None):
    """Export data to JSON format."""
    if filename is None:
        filename = f"kashf_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    
    json_str = json.dumps(data, indent=2)
    return json_str, filename

def export_to_csv(data_list, filename=None):
    """Export list of dictionaries to CSV format."""
    if filename is None:
        filename = f"kashf_export_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    
    if not data_list:
        return "", filename
    
    output = io.StringIO()
    writer = csv.DictWriter(output, fieldnames=data_list[0].keys())
    writer.writeheader()
    writer.writerows(data_list)
    
    return output.getvalue(), filename

def format_candidate_for_export(candidate_data):
    """Format candidate screening data for export."""
    return {
        "Name": candidate_data.get("name", "N/A"),
        "Overall Match Score": candidate_data.get("overall_match_score", "N/A"),
        "Islamic Finance Readiness": candidate_data.get("islamic_finance_readiness", "N/A"),
        "Builder Score": candidate_data.get("builder_score", "N/A"),
        "Culture Fit": candidate_data.get("culture_fit", "N/A"),
        "Verdict": candidate_data.get("verdict", "N/A"),
        "Strengths": "; ".join(candidate_data.get("strengths", [])),
        "Gaps": "; ".join(candidate_data.get("gaps_and_concerns", []))
    }

def create_sourcing_summary(sourcing_output):
    """Create a summary of sourcing output for quick reference."""
    summary = {
        "Must-Have Skills": ", ".join(sourcing_output.get("ideal_candidate_dna", {}).get("must_have_skills", [])),
        "Nice-to-Have Skills": ", ".join(sourcing_output.get("ideal_candidate_dna", {}).get("nice_to_have_skills", [])),
        "Number of Personas": len(sourcing_output.get("candidate_personas", [])),
        "Salary Range (AED/month)": sourcing_output.get("screening_framework", {}).get("salary_benchmark_aed_month", "N/A"),
        "LinkedIn Search Strings": 3,
        "Interview Questions": len(sourcing_output.get("screening_framework", {}).get("questions", []))
    }
    return summary

def validate_api_key(api_key):
    """Basic validation of Groq API key format."""
    if not api_key:
        return False, "API key is empty."
    if not api_key.startswith("gsk_"):
        return False, "Groq API keys should start with 'gsk_'."
    if len(api_key) < 20:
        return False, "API key seems too short."
    return True, "API key format looks valid."

def truncate_text(text, max_length=100):
    """Truncate text to a maximum length."""
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text

def highlight_builder_signals(resume_text):
    """Identify and highlight builder signals in a resume."""
    builder_signals = {
        "built": 0,
        "created": 0,
        "developed": 0,
        "launched": 0,
        "shipped": 0,
        "deployed": 0,
        "open source": 0,
        "side project": 0,
        "prototype": 0,
        "startup": 0,
        "founder": 0,
        "led": 0,
        "owned": 0
    }
    
    resume_lower = resume_text.lower()
    for signal in builder_signals:
        builder_signals[signal] = resume_lower.count(signal)
    
    total_signals = sum(builder_signals.values())
    return builder_signals, total_signals

def calculate_builder_score_from_signals(builder_signals):
    """Calculate a preliminary builder score based on detected signals."""
    total_signals = sum(builder_signals.values())
    
    # Weight certain signals more heavily
    weighted_score = (
        builder_signals.get("built", 0) * 2 +
        builder_signals.get("shipped", 0) * 2 +
        builder_signals.get("deployed", 0) * 2 +
        builder_signals.get("open source", 0) * 1.5 +
        builder_signals.get("side project", 0) * 1.5 +
        builder_signals.get("prototype", 0) * 1.5 +
        builder_signals.get("startup", 0) * 1.5 +
        builder_signals.get("founder", 0) * 2 +
        builder_signals.get("owned", 0) * 1.5 +
        builder_signals.get("led", 0) * 1 +
        builder_signals.get("created", 0) * 1 +
        builder_signals.get("developed", 0) * 1 +
        builder_signals.get("launched", 0) * 1
    )
    
    # Normalize to 0-10 scale
    builder_score = min(10, (weighted_score / 10))
    return builder_score
