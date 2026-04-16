import json
import os
import re
from typing import Any, Dict, List, Optional, Tuple

import requests
from groq import Groq

from system_prompt import SYSTEM_PROMPT

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

UNIPILE_API_BASE_URL = os.getenv("UNIPILE_API_BASE_URL", "https://api1.unipile.com:13111/api/v1")


def build_unipile_headers(unipile_secret: str, credential_type: str = "api_key", include_json_content_type: bool = True) -> Dict[str, str]:
    """Build auth headers for Unipile using either API key or access token."""
    headers: Dict[str, str] = {"Accept": "application/json"}
    if include_json_content_type:
        headers["Content-Type"] = "application/json"

    secret = (unipile_secret or "").strip()
    # Some users paste tokens with a Bearer prefix; normalize once.
    raw_secret = secret[7:].strip() if secret.lower().startswith("bearer ") else secret

    # Unipile's Access-Token security scheme uses X-API-KEY header.
    headers["X-API-KEY"] = raw_secret

    if credential_type == "access_token":
        bearer_value = f"Bearer {raw_secret}"
        headers["Authorization"] = bearer_value
        # Keep this fallback header for compatibility with older/internal docs.
        headers["Access-Token"] = raw_secret

    return headers


def is_token_limit_error(error_message: str) -> bool:
    lowered = (error_message or "").lower()
    return (
        "request too large" in lowered
        or "rate_limit_exceeded" in lowered
        or "tokens per minute" in lowered
        or "error code: 413" in lowered
    )


def extract_json_payload(response_text: str) -> str:
    cleaned = (response_text or "").strip()
    if not cleaned:
        return ""

    if cleaned.startswith("```"):
        lines = cleaned.splitlines()
        if lines and lines[0].strip().startswith("```"):
            lines = lines[1:]
        if lines and lines[-1].strip().startswith("```"):
            lines = lines[:-1]
        cleaned = "\n".join(lines).strip()

    if cleaned.startswith("{") and cleaned.endswith("}"):
        return cleaned

    start_idx = cleaned.find("{")
    end_idx = cleaned.rfind("}")
    if start_idx != -1 and end_idx > start_idx:
        return cleaned[start_idx:end_idx + 1].strip()

    return cleaned


def parse_json_response_text(response_text: str) -> Dict[str, Any]:
    candidate = extract_json_payload(response_text)
    if not candidate:
        raise json.JSONDecodeError("Empty response", "", 0)

    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        normalized = (
            candidate.replace("\u201c", '"')
            .replace("\u201d", '"')
            .replace("\u2019", "'")
            .replace("\u00a0", " ")
        )
        return json.loads(normalized)


def request_chat_completion(
    client: Groq,
    messages: List[Dict[str, str]],
    temperature: float,
    max_tokens: int,
    enforce_json: bool = True,
):
    request_kwargs = {
        "model": GROQ_MODEL,
        "messages": messages,
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    if enforce_json:
        try:
            return client.chat.completions.create(
                **request_kwargs,
                response_format={"type": "json_object"},
            )
        except Exception as exc:
            lowered = str(exc).lower()
            unsupported_json_mode = (
                "response_format" in lowered
                or "json mode" in lowered
                or "json_object" in lowered
            )
            if not unsupported_json_mode:
                raise

    return client.chat.completions.create(**request_kwargs)


def repair_json_with_model(
    client: Groq,
    malformed_text: str,
    schema_hint: str,
    max_tokens: int = 1200,
) -> Optional[Dict[str, Any]]:
    repair_messages = [
        {
            "role": "system",
            "content": "You repair malformed JSON. Return only a valid JSON object.",
        },
        {
            "role": "user",
            "content": (
                "Convert the malformed output below into valid JSON only. "
                "Do not add markdown or explanations. Keep existing meaning. "
                "If any field is missing, use empty strings/lists or null.\n\n"
                f"Schema hint:\n{schema_hint}\n\n"
                f"Malformed output:\n{(malformed_text or '')[:7000]}"
            ),
        },
    ]

    try:
        repair_response = request_chat_completion(
            client,
            repair_messages,
            temperature=0.0,
            max_tokens=max_tokens,
            enforce_json=True,
        )
        repaired_text = repair_response.choices[0].message.content or ""
        return parse_json_response_text(repaired_text)
    except Exception:
        return None

def generate_sourcing_output(job_description, api_key):
    """
    Generate complete sourcing pipeline output for a given job description.
    Returns a dictionary with all 6 sections.
    """
    client = Groq(api_key=api_key)
    
    compact_job_description = (job_description or "").strip()
    if len(compact_job_description) > 2200:
        compact_job_description = compact_job_description[:2200] + "..."

    prompt = f"""
    Based on the following job description for mal.ai, generate a complete, actionable sourcing strategy with all of the following sections:

    Job Description:
    {compact_job_description}

    Please generate output in the following JSON format (ensure valid JSON):
    {{
        "ideal_candidate_dna": {{
            "must_have_skills": ["skill1", "skill2", ...],
            "nice_to_have_skills": ["skill1", "skill2", ...],
            "ideal_background": "description",
            "islamic_finance_requirements": "description",
            "culture_fit_markers": ["marker1", "marker2", ...],
            "red_flags": ["flag1", "flag2", ...]
        }},
        "search_strings": {{
            "linkedin_broad": "search string",
            "linkedin_medium": "search string",
            "linkedin_narrow": "search string",
            "github_stackoverflow": "search string",
            "regional_job_boards": "search string",
            "communities": ["community1", "community2", ...]
        }},
        "candidate_personas": [
            {{
                "name": "Name",
                "current_company": "Company",
                "current_role": "Role",
                "key_skills": ["skill1", "skill2"],
                "years_experience": 5,
                "islamic_finance_exposure": "description",
                "unique_angle": "description",
                "builder_score": 8,
                "why_fit_mal_ai": "description",
                "best_approach_angle": "description"
            }},
            ...
        ],
        "outreach_templates": {{
            "linkedin_inmail_1": "template text",
            "linkedin_inmail_2": "template text",
            "linkedin_inmail_3": "template text",
            "follow_up_message": "template text",
            "passive_candidate_nurture": "template text"
        }},
        "screening_framework": {{
            "questions": [
                {{
                    "question": "question text",
                    "category": "technical/problem-solving/islamic_finance/culture",
                    "great_answer": "what a great answer sounds like",
                    "red_flag_answer": "what a red flag answer sounds like"
                }},
                ...
            ],
            "salary_benchmark_aed_month": "range e.g., 15000-25000"
        }},
        "job_description": "complete, mal.ai-branded job description ready to post"
    }}

        Strict output requirements:
        - must_have_skills: exactly 5 items.
        - nice_to_have_skills: exactly 5 items.
        - candidate_personas: exactly 10 realistic profiles.
        - screening_framework.questions: exactly 8 questions in this split:
            - 2 technical/skill
            - 2 problem-solving (prototype-oriented)
            - 2 islamic_finance awareness
            - 2 culture/values alignment
        - outreach_templates must include all 5 template keys.
        - Keep salary benchmark in AED/month for Abu Dhabi context.

        Candidate persona source mix requirements:
        - Include profiles inspired by competing fintechs (e.g., Tabby, Tamara, Careem).
        - Include profiles inspired by Islamic banks (e.g., ADIB, DIB, KFH, Al Rajhi).
        - Include profiles inspired by global tech (e.g., Stripe, Meta, Revolut).
        - Include 2-3 unconventional builder backgrounds to reflect anti-credentialism.

        Brevity requirements to keep JSON compact and valid:
        - Keep all narrative fields concise (target 8-20 words each).
        - Keep outreach templates under 90 words each.
        - Keep job_description section under 180 words.
        - Avoid long paragraphs.

    Remember: You are deeply calibrated to mal.ai's culture. Emphasize builders over credential-collectors. Focus on problem-solving ability, ownership, and prototyping. Be direct, mission-driven, and anti-corporate-fluff.
    """
    
    schema_hint = (
        "{ideal_candidate_dna, search_strings, candidate_personas, "
        "outreach_templates, screening_framework, job_description}"
    )

    # Retry with lower response budgets when Groq rejects large requests on TPM
    # or when model output is malformed JSON.
    last_token_error = None
    last_parse_error = None
    last_response_text = ""
    for max_token_budget in [2600, 2200, 1800]:
        try:
            response = request_chat_completion(
                client,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
                max_tokens=max_token_budget,
            )
            response_text = response.choices[0].message.content or ""
            last_response_text = response_text

            try:
                return parse_json_response_text(response_text)
            except json.JSONDecodeError as parse_exc:
                last_parse_error = parse_exc
                repaired = repair_json_with_model(
                    client,
                    response_text,
                    schema_hint=schema_hint,
                    max_tokens=1200,
                )
                if repaired is not None:
                    return repaired
                continue
        except Exception as exc:
            if is_token_limit_error(str(exc)):
                last_token_error = exc
                continue
            return {"error": f"Groq request failed: {exc}"}

    if last_token_error and not last_response_text:
        return {
            "error": "Groq request exceeded token limits. Try a shorter job description or rerun.",
            "details": str(last_token_error) if last_token_error else "No response text returned.",
        }

    return {
        "error": "Invalid JSON in response",
        "details": str(last_parse_error) if last_parse_error else "Could not parse JSON from response.",
        "raw_response": (last_response_text or "")[:1200],
    }


def rank_real_candidates(candidates, job_description, api_key, shortlist_size=20):
    """
    Rank real candidates and return a top shortlist calibrated to mal.ai.
    """
    client = Groq(api_key=api_key)

    def truncate_text(value, max_length=400):
        if not value:
            return ""
        return value[:max_length] + "..." if len(value) > max_length else value

    max_candidate_inputs = min(len(candidates), min(max(shortlist_size + 5, 10), 20))
    sanitized = []
    for candidate in candidates[:max_candidate_inputs]:
        sanitized.append({
            "name": truncate_text(candidate.get("name", ""), max_length=80),
            "title": truncate_text(candidate.get("title", ""), max_length=120),
            "company": truncate_text(candidate.get("company", ""), max_length=80),
            "location": truncate_text(candidate.get("location", ""), max_length=60),
            "summary": truncate_text(candidate.get("summary", ""), max_length=220),
            "skills": truncate_text(candidate.get("skills", ""), max_length=140),
            "profile_url": candidate.get("profile_url", "")
        })

    compact_job_description = truncate_text(job_description, max_length=1600)

    prompt = f"""
    You are Kashf, an AI-powered talent sourcing tool for mal.ai. You will be given a job description and a JSON array of real candidates. Select and rank the top {shortlist_size} candidates based on Abdullah's builder-first philosophy and mal.ai's culture.

    Job Description:
    {compact_job_description}

    Candidates (JSON array):
    {json.dumps(sanitized)}

    Return ONLY valid JSON in this format:
    {{
        "shortlist": [
            {{
                "rank": 1,
                "name": "candidate name",
                "title": "current title",
                "company": "current company",
                "location": "location",
                "profile_url": "profile url or N/A",
                "builder_score": 8,
                "islamic_finance_readiness": "High/Medium/Low/Unknown",
                "evidence": "specific evidence from the candidate summary or skills",
                "why_top": "why this person ranks here",
                "outreach_message": "short, mission-driven outreach message"
            }}
        ],
        "shortlist_notes": "any relevant notes or caveats"
    }}

    Rules:
    - Use ONLY the provided candidate data. Do not fabricate new candidates or credentials.
    - If data is missing, use "N/A".
    - Favor builders and prototypers over logo or tenure.
    - Return up to {shortlist_size} candidates sorted by ranking quality (best first).
    - Never discriminate on nationality, gender, age, or religion.
    - Keep each evidence/why_top/outreach_message concise (max ~20 words each).
    """

    schema_hint = "{shortlist: [{rank, name, title, company, location, profile_url, builder_score, islamic_finance_readiness, evidence, why_top, outreach_message}], shortlist_notes}"

    last_token_error = None
    last_parse_error = None
    last_response_text = ""
    for max_token_budget in [2000, 1500, 1000]:
        try:
            response = request_chat_completion(
                client,
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
                max_tokens=max_token_budget,
            )
            response_text = response.choices[0].message.content or ""
            last_response_text = response_text

            try:
                return parse_json_response_text(response_text)
            except json.JSONDecodeError as parse_exc:
                last_parse_error = parse_exc
                repaired = repair_json_with_model(
                    client,
                    response_text,
                    schema_hint=schema_hint,
                    max_tokens=900,
                )
                if repaired is not None:
                    return repaired
                continue
        except Exception as exc:
            if is_token_limit_error(str(exc)):
                last_token_error = exc
                continue
            return {"error": f"Groq request failed: {exc}"}

    if last_token_error and not last_response_text:
        return {
            "error": "Groq request exceeded token limits while ranking candidates.",
            "details": str(last_token_error) if last_token_error else "No response text returned.",
        }

    return {
        "error": "Invalid JSON in response",
        "details": str(last_parse_error) if last_parse_error else "Could not parse JSON from response.",
        "raw_response": (last_response_text or "")[:1200],
    }


def fetch_unipile_linkedin_candidates(
    unipile_secret: str,
    account_id: str,
    search_payload: Dict,
    limit: int = 20,
    cursor: str = None,
    credential_type: str = "api_key",
    base_url: str = UNIPILE_API_BASE_URL,
) -> Dict:
    """
    Fetch LinkedIn candidates from Unipile search endpoint.
    """
    from utils import build_unipile_search_url, normalize_unipile_people_results

    if not unipile_secret:
        return {"error": "Missing Unipile credential (API key or access token)."}
    if not account_id:
        return {"error": "Missing Unipile account id."}

    url = build_unipile_search_url(base_url, account_id=account_id, limit=limit, cursor=cursor)
    headers = build_unipile_headers(
        unipile_secret,
        credential_type=credential_type,
        include_json_content_type=True,
    )

    try:
        response = requests.post(url, headers=headers, json=search_payload, timeout=60)
    except requests.RequestException as exc:
        return {"error": f"Unipile request failed: {exc}"}

    if not response.ok:
        detail = ""
        error_type = ""
        title = ""
        raw_error = {}
        try:
            detail_json = response.json()
            raw_error = detail_json
            detail = detail_json.get("detail") or detail_json.get("message") or ""
            error_type = detail_json.get("type") or ""
            title = detail_json.get("title") or ""
        except Exception:
            detail = response.text[:500]
        return {
            "error": f"Unipile search error ({response.status_code}): {title or detail or 'Unknown error'}",
            "error_type": error_type,
            "error_detail": detail,
            "raw_error": raw_error,
        }

    data = response.json()
    items = data.get("items") or []
    candidates = normalize_unipile_people_results(items)

    return {
        "raw": data,
        "items": items,
        "candidates": candidates,
        "cursor": data.get("cursor") or data.get("paging", {}).get("cursor")
    }


def fetch_unipile_profiles_bulk(
    unipile_secret: str,
    account_id: str,
    identifiers: List[str],
    linkedin_api: str = None,
    include_sections: str = None,
    credential_type: str = "api_key",
    base_url: str = UNIPILE_API_BASE_URL,
) -> Tuple[Dict[str, Dict], List[str]]:
    """
    Retrieve user profiles from Unipile for a list of identifiers.
    Returns (profile_lookup, errors).
    """
    profile_lookup: Dict[str, Dict] = {}
    errors: List[str] = []

    if not identifiers:
        return profile_lookup, errors

    headers = build_unipile_headers(
        unipile_secret,
        credential_type=credential_type,
        include_json_content_type=False,
    )

    for identifier in identifiers:
        if not identifier:
            continue

        params = {"account_id": account_id}
        if linkedin_api:
            params["linkedin_api"] = linkedin_api
        if include_sections:
            params["linkedin_sections"] = include_sections

        url = f"{base_url.rstrip('/')}/users/{identifier}"
        try:
            response = requests.get(url, headers=headers, params=params, timeout=45)
        except requests.RequestException as exc:
            errors.append(f"{identifier}: request failed ({exc})")
            continue

        if not response.ok:
            errors.append(f"{identifier}: {response.status_code}")
            continue

        try:
            profile_lookup[identifier] = response.json()
        except Exception:
            errors.append(f"{identifier}: invalid JSON profile response")

    return profile_lookup, errors


def list_unipile_accounts(
    unipile_secret: str,
    credential_type: str = "api_key",
    base_url: str = UNIPILE_API_BASE_URL,
) -> Dict:
    """List accounts available for the provided Unipile credential."""
    if not unipile_secret:
        return {"error": "Missing Unipile credential (API key or access token)."}

    url = f"{base_url.rstrip('/')}/accounts"
    headers = build_unipile_headers(
        unipile_secret,
        credential_type=credential_type,
        include_json_content_type=False,
    )

    try:
        response = requests.get(url, headers=headers, timeout=30)
    except requests.RequestException as exc:
        return {"error": f"Unipile accounts request failed: {exc}"}

    if not response.ok:
        detail = ""
        error_type = ""
        title = ""
        raw_error = {}
        try:
            detail_json = response.json()
            raw_error = detail_json
            detail = detail_json.get("detail") or detail_json.get("message") or ""
            error_type = detail_json.get("type") or ""
            title = detail_json.get("title") or ""
        except Exception:
            detail = response.text[:500]

        return {
            "error": f"Unipile accounts error ({response.status_code}): {title or detail or 'Unknown error'}",
            "error_type": error_type,
            "error_detail": detail,
            "raw_error": raw_error,
        }

    data = response.json()
    accounts = []
    if isinstance(data, dict):
        if isinstance(data.get("items"), list):
            accounts = data.get("items")
        elif isinstance(data.get("accounts"), list):
            accounts = data.get("accounts")
    elif isinstance(data, list):
        accounts = data

    return {"accounts": accounts, "raw": data}


def _extract_location_from_query(natural_query: str) -> str:
    query = " ".join((natural_query or "").split())
    if not query:
        return ""

    match = re.search(
        r"\b(?:in|within|across|based in|located in)\s+([A-Za-z][A-Za-z\s]{1,40}?)(?=\s*(?:,|and|with|who|for|having|$))",
        query,
        flags=re.IGNORECASE,
    )
    if not match:
        return ""
    return " ".join(match.group(1).split()).strip()


def _extract_years_from_query(natural_query: str) -> str:
    query = natural_query or ""
    match = re.search(r"\b(\d{1,2})\s*\+?\s*(?:years?|yrs?)\b", query, flags=re.IGNORECASE)
    if not match:
        return ""
    return f"{match.group(1)}+ years"


def _extract_role_phrase_from_query(natural_query: str) -> str:
    query = " ".join((natural_query or "").split())
    if not query:
        return ""

    patterns = [
        r"\b(?:hire|hiring|looking for|need|seeking)\s+(?:an?\s+)?(.+?)(?=\s+(?:with|who|in|within|for|having)\b|[,.;]|$)",
        r"\b(?:for|need)\s+(?:an?\s+)?(.+?)(?=\s+(?:with|who|in|within|having)\b|[,.;]|$)",
    ]
    for pattern in patterns:
        match = re.search(pattern, query, flags=re.IGNORECASE)
        if not match:
            continue
        phrase = " ".join(match.group(1).split())
        phrase = re.sub(r"\b(top|best)\s+\d{1,2}\b", "", phrase, flags=re.IGNORECASE).strip()
        if phrase:
            return phrase

    return ""


def _extract_skills_from_query(natural_query: str) -> List[str]:
    query = (natural_query or "").lower()
    if not query:
        return []

    normalized = query.replace("/", ",").replace(" and ", ",")
    declared_skills: List[str] = []

    for pattern in [
        r"(?:skills? in|expertise in|strong skills? in|strong in)\s+([^.;]+)",
        r"(?:stack includes|must have)\s+([^.;]+)",
    ]:
        match = re.search(pattern, normalized, flags=re.IGNORECASE)
        if match:
            chunks = [c.strip() for c in match.group(1).split(",")]
            for chunk in chunks:
                clean = re.sub(r"[^a-z0-9+.#\-\s]", "", chunk).strip()
                if clean:
                    declared_skills.append(clean)

    known_skills = {
        "python": r"\bpython\b",
        "javascript": r"\bjavascript\b|\bjs\b",
        "backend": r"\bbackend\b|\bback-end\b",
        "node.js": r"\bnode(?:\.js)?\b",
        "django": r"\bdjango\b",
        "fastapi": r"\bfastapi\b",
        "flask": r"\bflask\b",
        "git": r"\bgit\b",
        "api": r"\bapi\b|\bapis\b",
        "microservices": r"\bmicroservices?\b",
    }
    for label, pattern in known_skills.items():
        if re.search(pattern, query, flags=re.IGNORECASE):
            declared_skills.append(label)

    unique = []
    seen = set()
    for skill in declared_skills:
        cleaned = " ".join(skill.split()).strip()
        if not cleaned:
            continue
        normalized_skill = cleaned.lower()
        if normalized_skill in seen:
            continue
        seen.add(normalized_skill)
        unique.append(cleaned)
    return unique


def _build_role_hint_keywords(role_text: str, selected_role: str) -> List[str]:
    keywords: List[str] = []
    if role_text and not role_text.startswith("select "):
        keywords.append(selected_role)

    if "backend" in role_text or "engineer" in role_text:
        keywords.extend(["senior python backend developer", "backend engineer", "python", "api"])
    elif "designer" in role_text:
        keywords.extend(["product designer", "ux", "ui", "conversational ui"])
    elif "lending" in role_text or "product manager" in role_text:
        keywords.extend(["lending product manager", "murabaha", "ijara", "musharakah"])
    elif "hr" in role_text or "operations" in role_text:
        keywords.extend(["hr operations", "people operations", "talent", "recruiting operations"])
    return keywords


def build_unipile_keyword_variants(selected_role, job_description, natural_query: str = "") -> List[str]:
    """Build strict-to-broad keyword variants from role, JD, and natural query."""
    role_text = (selected_role or "").strip().lower()
    natural_text = " ".join((natural_query or "").split())

    role_phrase = _extract_role_phrase_from_query(natural_text)
    location = _extract_location_from_query(natural_text)
    years = _extract_years_from_query(natural_text)
    skills = _extract_skills_from_query(natural_text)
    role_hints = _build_role_hint_keywords(role_text, selected_role)

    strict_parts: List[str] = []
    medium_parts: List[str] = []
    broad_parts: List[str] = []

    if role_phrase:
        strict_parts.append(role_phrase)
        medium_parts.append(role_phrase)
        broad_parts.append(role_phrase)

    if years:
        strict_parts.append(years)

    if location:
        strict_parts.append(location)
        medium_parts.append(location)

    if skills:
        strict_parts.extend(skills[:6])
        medium_parts.extend(skills[:4])
        broad_parts.extend(skills[:3])

    if role_hints:
        medium_parts.extend(role_hints[:4])
        broad_parts.extend(role_hints[:3])

    if natural_text and not role_phrase:
        compact_natural = re.sub(r"\b(?:i\s+want\s+to\s+hire|hire|hiring|please|give\s+me|top\s+\d+\s+candidates?)\b", " ", natural_text, flags=re.IGNORECASE)
        compact_natural = " ".join(compact_natural.split())
        if compact_natural:
            strict_parts.append(compact_natural)

    variants_raw: List[str] = []
    if strict_parts:
        variants_raw.append(" ".join(strict_parts))
    if medium_parts:
        variants_raw.append(" ".join(medium_parts))
    if broad_parts:
        variants_raw.append(" ".join(broad_parts))

    if job_description:
        jd_snippet = " ".join(job_description.split()[:20])
        if jd_snippet:
            variants_raw.append(jd_snippet)

    variants_raw.extend(role_hints)

    variants: List[str] = []
    seen = set()
    for keyword_line in variants_raw:
        cleaned = " ".join(str(keyword_line).split()).strip()
        if not cleaned:
            continue
        cleaned = " ".join(cleaned.split()[:24])
        normalized = cleaned.lower()
        if normalized in seen:
            continue
        seen.add(normalized)
        variants.append(cleaned)

    if not variants and job_description:
        fallback = " ".join(job_description.split()[:24]).strip()
        if fallback:
            variants.append(fallback)

    return variants[:6]


def build_unipile_search_payload_from_role(selected_role, job_description, natural_query: str = ""):
    """Create Unipile search payload using parsed natural-language intent."""
    keyword_variants = build_unipile_keyword_variants(selected_role, job_description, natural_query)
    primary_keywords = keyword_variants[0] if keyword_variants else ""

    return {
        "api": "recruiter",
        "category": "people",
        "keywords": primary_keywords,
    }


def fetch_unipile_candidates_with_variants(
    unipile_secret: str,
    account_id: str,
    selected_role: str,
    job_description: str,
    natural_query: str = "",
    desired_count: int = 20,
    per_variant_limit: int = 40,
    max_pages_per_variant: int = 2,
    credential_type: str = "api_key",
    base_url: str = UNIPILE_API_BASE_URL,
    api_mode: str = "classic",
) -> Dict:
    """Run strict-to-broad Unipile searches and aggregate unique candidates."""
    desired_count = max(1, min(100, desired_count))
    per_variant_limit = max(10, min(100, per_variant_limit))
    max_pages_per_variant = max(1, min(4, max_pages_per_variant))

    keyword_variants = build_unipile_keyword_variants(selected_role, job_description, natural_query)
    if not keyword_variants:
        return {"error": "No usable search keywords found from role/query."}

    aggregated: List[Dict] = []
    seen_keys = set()
    search_runs: List[Dict[str, Any]] = []
    first_error: Optional[Dict] = None

    for keywords in keyword_variants:
        cursor = None
        for page in range(max_pages_per_variant):
            payload = {
                "api": api_mode,
                "category": "people",
                "keywords": keywords,
            }
            result = fetch_unipile_linkedin_candidates(
                unipile_secret=unipile_secret,
                account_id=account_id,
                search_payload=payload,
                limit=per_variant_limit,
                cursor=cursor,
                credential_type=credential_type,
                base_url=base_url,
            )

            if "error" in result:
                search_runs.append(
                    {
                        "keywords": keywords,
                        "page": page + 1,
                        "status": "error",
                        "error": result.get("error", "Unknown error"),
                    }
                )
                if first_error is None:
                    first_error = result
                break

            page_candidates = result.get("candidates", [])
            added = 0
            for candidate in page_candidates:
                candidate_key = (
                    candidate.get("provider_id")
                    or candidate.get("public_identifier")
                    or candidate.get("profile_url")
                    or f"{candidate.get('name', '')}|{candidate.get('company', '')}|{candidate.get('title', '')}"
                )
                if candidate_key in seen_keys:
                    continue
                seen_keys.add(candidate_key)
                aggregated.append(candidate)
                added += 1

            search_runs.append(
                {
                    "keywords": keywords,
                    "page": page + 1,
                    "status": "ok",
                    "fetched": len(page_candidates),
                    "added": added,
                }
            )

            cursor = result.get("cursor")
            if not cursor or len(aggregated) >= desired_count:
                break

        if len(aggregated) >= desired_count:
            break

    if aggregated:
        return {
            "candidates": aggregated[:desired_count],
            "search_runs": search_runs,
            "keyword_variants": keyword_variants,
        }

    if first_error:
        merged_error = dict(first_error)
        merged_error["search_runs"] = search_runs
        merged_error["keyword_variants"] = keyword_variants
        return merged_error

    return {
        "candidates": [],
        "search_runs": search_runs,
        "keyword_variants": keyword_variants,
    }


def filter_candidates_by_natural_query(candidates: List[Dict], natural_query: str, min_results: int = 5) -> List[Dict]:
    """Score and prioritize candidates using role/skills/location signals from a natural query."""
    if not candidates:
        return candidates

    query = (natural_query or "").strip()
    if not query:
        return candidates

    parsed_skills = [skill.lower() for skill in _extract_skills_from_query(query)]
    parsed_location = _extract_location_from_query(query).lower()
    parsed_role = _extract_role_phrase_from_query(query).lower()

    role_tokens = []
    if parsed_role:
        role_tokens = [
            token
            for token in re.findall(r"[a-z]+", parsed_role)
            if len(token) > 2 and token not in {"with", "years", "experience", "candidate", "candidates"}
        ]

    scored = []
    for candidate in candidates:
        haystack = " ".join(
            [
                candidate.get("title", "") or "",
                candidate.get("summary", "") or "",
                candidate.get("skills", "") or "",
                candidate.get("company", "") or "",
                candidate.get("location", "") or "",
            ]
        ).lower()

        score = 0
        for skill in parsed_skills:
            if skill and skill in haystack:
                score += 2

        if parsed_location and parsed_location in haystack:
            score += 2

        if role_tokens:
            score += sum(1 for token in role_tokens if token in haystack)

        if re.search(r"\bconsult(?:ant|ancy|ing)\b", haystack):
            score -= 1

        updated = dict(candidate)
        updated["_query_match_score"] = score
        scored.append(updated)

    scored.sort(key=lambda item: item.get("_query_match_score", 0), reverse=True)

    strong_matches = [item for item in scored if item.get("_query_match_score", 0) >= 3]
    if len(strong_matches) >= max(1, min_results):
        return strong_matches
    return scored


def extract_top_n_from_query(natural_query: str, default_size: int = 10, min_size: int = 1, max_size: int = 30) -> int:
    """Extract target shortlist size from natural language query, e.g., 'top 10 candidates'."""
    query = (natural_query or "").strip().lower()
    if not query:
        return default_size

    patterns = [
        r"\btop\s+(\d{1,2})\b",
        r"\b(\d{1,2})\s+(?:top|best)\s+candidates?\b",
        r"\b(\d{1,2})\s+candidates?\b",
        r"\bshortlist\s+(\d{1,2})\b",
    ]
    for pattern in patterns:
        match = re.search(pattern, query)
        if match:
            try:
                parsed = int(match.group(1))
                return max(min_size, min(max_size, parsed))
            except Exception:
                continue

    return default_size


def format_sourcing_output_for_display(output):
    """
    Format the sourcing output for display in Streamlit.
    Returns HTML/markdown formatted sections.
    """
    if "error" in output:
        return f"<p style='color: red;'>Error: {output['error']}</p>"
    
    html = ""
    
    # Section 1: Ideal Candidate DNA
    if "ideal_candidate_dna" in output:
        dna = output["ideal_candidate_dna"]
        html += "<h3>📋 Section 1: Ideal Candidate DNA</h3>"
        html += "<p><b>Must-Have Skills:</b> " + ", ".join(dna.get("must_have_skills", [])) + "</p>"
        html += "<p><b>Nice-to-Have Skills:</b> " + ", ".join(dna.get("nice_to_have_skills", [])) + "</p>"
        html += "<p><b>Ideal Background:</b> " + dna.get("ideal_background", "") + "</p>"
        html += "<p><b>Islamic Finance Requirements:</b> " + dna.get("islamic_finance_requirements", "") + "</p>"
        html += "<p><b>Culture Fit Markers:</b> " + ", ".join(dna.get("culture_fit_markers", [])) + "</p>"
        html += "<p><b>Red Flags:</b> " + ", ".join(dna.get("red_flags", [])) + "</p>"
        html += "<hr>"
    
    # Section 2: Search Strings
    if "search_strings" in output:
        search = output["search_strings"]
        html += "<h3>🔍 Section 2: Ready-to-Use Search Strings</h3>"
        html += "<p><b>LinkedIn (Broad):</b> <code>" + search.get("linkedin_broad", "") + "</code></p>"
        html += "<p><b>LinkedIn (Medium):</b> <code>" + search.get("linkedin_medium", "") + "</code></p>"
        html += "<p><b>LinkedIn (Narrow):</b> <code>" + search.get("linkedin_narrow", "") + "</code></p>"
        html += "<p><b>GitHub/StackOverflow:</b> <code>" + search.get("github_stackoverflow", "") + "</code></p>"
        html += "<p><b>Regional Job Boards:</b> <code>" + search.get("regional_job_boards", "") + "</code></p>"
        html += "<p><b>Communities to Mine:</b> " + ", ".join(search.get("communities", [])) + "</p>"
        html += "<hr>"
    
    # Section 3: Candidate Personas
    if "candidate_personas" in output:
        html += "<h3>👥 Section 3: AI-Generated Candidate Personas (10 Profiles)</h3>"
        for i, persona in enumerate(output["candidate_personas"], 1):
            html += f"<div style='background-color: #1a1f36; padding: 15px; margin: 10px 0; border-left: 3px solid #c9a84c;'>"
            html += f"<p><b>{i}. {persona.get('name', 'N/A')}</b> | {persona.get('current_company', 'N/A')} - {persona.get('current_role', 'N/A')}</p>"
            html += f"<p><b>Skills:</b> {', '.join(persona.get('key_skills', []))}</p>"
            html += f"<p><b>Experience:</b> {persona.get('years_experience', 'N/A')} years</p>"
            html += f"<p><b>Islamic Finance Exposure:</b> {persona.get('islamic_finance_exposure', 'N/A')}</p>"
            html += f"<p><b>Unique Angle:</b> {persona.get('unique_angle', 'N/A')}</p>"
            html += f"<p><b>Builder Score:</b> {persona.get('builder_score', 'N/A')}/10</p>"
            html += f"<p><b>Why Fit mal.ai:</b> {persona.get('why_fit_mal_ai', 'N/A')}</p>"
            html += f"<p><b>Best Approach Angle:</b> {persona.get('best_approach_angle', 'N/A')}</p>"
            html += "</div>"
        html += "<hr>"
    
    # Section 4: Outreach Templates
    if "outreach_templates" in output:
        templates = output["outreach_templates"]
        html += "<h3>✉️ Section 4: Outreach Templates (Ready to Copy-Paste)</h3>"
        for key, template in templates.items():
            html += f"<p><b>{key.replace('_', ' ').title()}:</b></p>"
            html += f"<pre style='background-color: #0f1328; padding: 10px; border-radius: 5px; overflow-x: auto;'>{template}</pre>"
        html += "<hr>"
    
    # Section 5: Screening Framework
    if "screening_framework" in output:
        framework = output["screening_framework"]
        html += "<h3>❓ Section 5: Screening Framework</h3>"
        html += f"<p><b>Salary Benchmark (AED/month):</b> {framework.get('salary_benchmark_aed_month', 'N/A')}</p>"
        html += "<p><b>Interview Questions:</b></p>"
        for i, q in enumerate(framework.get("questions", []), 1):
            html += f"<div style='background-color: #1a1f36; padding: 10px; margin: 10px 0; border-left: 3px solid #c9a84c;'>"
            html += f"<p><b>Q{i} ({q.get('category', 'N/A')}):</b> {q.get('question', 'N/A')}</p>"
            html += f"<p><b>Great Answer:</b> {q.get('great_answer', 'N/A')}</p>"
            html += f"<p><b>Red Flag:</b> {q.get('red_flag_answer', 'N/A')}</p>"
            html += "</div>"
        html += "<hr>"
    
    # Section 6: Job Description
    if "job_description" in output:
        html += "<h3>📄 Section 6: Job Description (Ready to Post)</h3>"
        html += f"<pre style='background-color: #0f1328; padding: 15px; border-radius: 5px; overflow-x: auto;'>{output['job_description']}</pre>"
    
    return html
