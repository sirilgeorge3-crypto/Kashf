import json
import os

from groq import Groq

from system_prompt import SYSTEM_PROMPT

GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-8b-instant")

def screen_candidates(candidates_text, job_description, api_key):
    """
    Screen one or more candidates against a job description.
    Returns screening results for each candidate and comparison if multiple.
    """
    client = Groq(api_key=api_key)
    
    # Split candidates if multiple are provided
    candidates = [c.strip() for c in candidates_text.split("---") if c.strip()]
    
    prompt = f"""
    You are Kashf, an AI-powered talent screening tool for mal.ai. Screen the following candidate(s) against the job description using mal.ai's builder-first hiring philosophy.

    Job Description:
    {job_description}

    Candidates to Screen:
    {candidates_text}

    For each candidate, provide a JSON response with the following structure:
    {{
        "candidates": [
            {{
                "name": "candidate name or 'Candidate 1' if not specified",
                "overall_match_score": 75,
                "strengths": ["strength1", "strength2", ...],
                "gaps_and_concerns": ["gap1", "gap2", ...],
                "islamic_finance_readiness": "High/Medium/Low/Unknown",
                "islamic_finance_evidence": "specific evidence from resume",
                "builder_score": 7,
                "builder_score_reasoning": "explanation based on ownership, impact, prototyping",
                "culture_fit": "High/Medium/Low",
                "culture_fit_reasoning": "explanation based on mal.ai values",
                "verdict": "STRONG YES / YES / MAYBE / NO",
                "verdict_reasoning": "clear reasoning for verdict",
                "personalized_interview_questions": [
                    {{
                        "question": "question text",
                        "why_important": "why this matters for this candidate"
                    }},
                    ...
                ],
                "personalized_outreach_message": "if verdict is YES, a personalized message"
            }},
            ...
        ],
        "comparison_table": {{
            "candidates": ["Candidate 1", "Candidate 2", ...],
            "technical_fit": [8, 6, ...],
            "islamic_finance_knowledge": [7, 5, ...],
            "startup_readiness": [8, 7, ...],
            "builder_score": [8, 6, ...],
            "culture_fit": [8, 7, ...],
            "overall_score": [7.8, 6.2, ...]
        }},
        "final_ranking": [
            {{
                "rank": 1,
                "candidate": "Best candidate name",
                "overall_score": 7.8,
                "reasoning": "why this candidate ranks first"
            }},
            ...
        ],
        "who_to_call_first": "candidate name and why"
    }}

    Remember:
    - A candidate from a no-name company who built something from scratch should score HIGHER on Builder Score than a candidate from Goldman Sachs who "managed a portfolio".
    - Prototyping ability, side projects, and open-source contributions are positive signals.
    - Resumes with only logos and titles with no evidence of building/impact should trigger a yellow flag.
    - If only one candidate is provided, return one candidate object and do not fabricate extra candidates.
    - If multiple candidates are provided, include comparison_table and final_ranking in descending order of quality.
    - Never discriminate on nationality, gender, age, or religion — only on skills, builder mentality, and mission alignment.
    - Be deeply calibrated to mal.ai's culture and Abdullah's hiring philosophy.
    """
    
    response = client.chat.completions.create(
        model=GROQ_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,
        max_tokens=4000
    )
    
    # Parse the response
    response_text = response.choices[0].message.content
    
    try:
        # Try to find JSON in the response
        start_idx = response_text.find('{')
        end_idx = response_text.rfind('}') + 1
        if start_idx != -1 and end_idx > start_idx:
            json_str = response_text[start_idx:end_idx]
            output = json.loads(json_str)
        else:
            output = {"error": "Could not parse JSON from response"}
    except json.JSONDecodeError:
        output = {"error": "Invalid JSON in response", "raw_response": response_text}
    
    return output


def format_screening_output_for_display(output, num_candidates):
    """
    Format the screening output for display in Streamlit.
    Returns HTML/markdown formatted sections.
    """
    if "error" in output:
        return f"<p style='color: red;'>Error: {output['error']}</p>"
    
    html = ""
    
    # Individual candidate results
    if "candidates" in output:
        for i, candidate in enumerate(output["candidates"], 1):
            html += f"<h3>Candidate {i}: {candidate.get('name', 'N/A')}</h3>"
            html += f"<p><b>Overall Match Score:</b> {candidate.get('overall_match_score', 'N/A')}/100</p>"
            
            html += "<p><b>Strengths:</b></p><ul>"
            for strength in candidate.get("strengths", []):
                html += f"<li>{strength}</li>"
            html += "</ul>"
            
            html += "<p><b>Gaps and Concerns:</b></p><ul>"
            for gap in candidate.get("gaps_and_concerns", []):
                html += f"<li>{gap}</li>"
            html += "</ul>"
            
            html += f"<p><b>Islamic Finance Readiness:</b> {candidate.get('islamic_finance_readiness', 'N/A')}</p>"
            html += f"<p><b>Evidence:</b> {candidate.get('islamic_finance_evidence', 'N/A')}</p>"
            
            html += f"<p><b>Builder Score:</b> {candidate.get('builder_score', 'N/A')}/10</p>"
            html += f"<p><b>Reasoning:</b> {candidate.get('builder_score_reasoning', 'N/A')}</p>"
            
            html += f"<p><b>Culture Fit:</b> {candidate.get('culture_fit', 'N/A')}</p>"
            html += f"<p><b>Reasoning:</b> {candidate.get('culture_fit_reasoning', 'N/A')}</p>"
            
            verdict = candidate.get("verdict", "N/A")
            verdict_color = {
                "STRONG YES": "green",
                "YES": "lightgreen",
                "MAYBE": "orange",
                "NO": "red"
            }.get(verdict, "gray")
            
            html += f"<p><b style='color: {verdict_color};'>Verdict: {verdict}</b></p>"
            html += f"<p><b>Reasoning:</b> {candidate.get('verdict_reasoning', 'N/A')}</p>"
            
            html += "<p><b>Personalized Interview Questions:</b></p>"
            for j, q in enumerate(candidate.get("personalized_interview_questions", []), 1):
                html += f"<div style='background-color: #1a1f36; padding: 10px; margin: 10px 0; border-left: 3px solid #c9a84c;'>"
                html += f"<p><b>Q{j}:</b> {q.get('question', 'N/A')}</p>"
                html += f"<p><b>Why Important:</b> {q.get('why_important', 'N/A')}</p>"
                html += "</div>"
            
            if candidate.get("verdict") in ["STRONG YES", "YES"]:
                html += "<p><b>Personalized Outreach Message:</b></p>"
                html += f"<pre style='background-color: #0f1328; padding: 10px; border-radius: 5px; overflow-x: auto;'>{candidate.get('personalized_outreach_message', 'N/A')}</pre>"
            
            html += "<hr>"
    
    # Comparison table (if multiple candidates)
    if num_candidates > 1 and "comparison_table" in output:
        comparison = output["comparison_table"]
        html += "<h3>📊 Candidate Comparison</h3>"
        html += "<table style='width: 100%; border-collapse: collapse;'>"
        html += "<tr style='background-color: #1a1f36;'>"
        html += "<th style='border: 1px solid #c9a84c; padding: 10px;'>Candidate</th>"
        html += "<th style='border: 1px solid #c9a84c; padding: 10px;'>Technical Fit</th>"
        html += "<th style='border: 1px solid #c9a84c; padding: 10px;'>Islamic Finance</th>"
        html += "<th style='border: 1px solid #c9a84c; padding: 10px;'>Startup Ready</th>"
        html += "<th style='border: 1px solid #c9a84c; padding: 10px;'>Builder Score</th>"
        html += "<th style='border: 1px solid #c9a84c; padding: 10px;'>Culture Fit</th>"
        html += "<th style='border: 1px solid #c9a84c; padding: 10px;'>Overall</th>"
        html += "</tr>"
        
        candidates = comparison.get("candidates", [])
        for i, candidate in enumerate(candidates):
            html += "<tr>"
            html += f"<td style='border: 1px solid #c9a84c; padding: 10px;'>{candidate}</td>"
            html += f"<td style='border: 1px solid #c9a84c; padding: 10px; text-align: center;'>{comparison.get('technical_fit', [])[i] if i < len(comparison.get('technical_fit', [])) else 'N/A'}</td>"
            html += f"<td style='border: 1px solid #c9a84c; padding: 10px; text-align: center;'>{comparison.get('islamic_finance_knowledge', [])[i] if i < len(comparison.get('islamic_finance_knowledge', [])) else 'N/A'}</td>"
            html += f"<td style='border: 1px solid #c9a84c; padding: 10px; text-align: center;'>{comparison.get('startup_readiness', [])[i] if i < len(comparison.get('startup_readiness', [])) else 'N/A'}</td>"
            html += f"<td style='border: 1px solid #c9a84c; padding: 10px; text-align: center;'>{comparison.get('builder_score', [])[i] if i < len(comparison.get('builder_score', [])) else 'N/A'}</td>"
            html += f"<td style='border: 1px solid #c9a84c; padding: 10px; text-align: center;'>{comparison.get('culture_fit', [])[i] if i < len(comparison.get('culture_fit', [])) else 'N/A'}</td>"
            html += f"<td style='border: 1px solid #c9a84c; padding: 10px; text-align: center;'><b>{comparison.get('overall_score', [])[i] if i < len(comparison.get('overall_score', [])) else 'N/A'}</b></td>"
            html += "</tr>"
        
        html += "</table>"
        html += "<hr>"
    
    # Final ranking (if multiple candidates)
    if num_candidates > 1 and "final_ranking" in output:
        html += "<h3>🏆 Final Ranking</h3>"
        for ranking in output["final_ranking"]:
            html += f"<div style='background-color: #1a1f36; padding: 15px; margin: 10px 0; border-left: 3px solid #c9a84c;'>"
            html += f"<p><b>Rank {ranking.get('rank', 'N/A')}:</b> {ranking.get('candidate', 'N/A')} (Score: {ranking.get('overall_score', 'N/A')}/10)</p>"
            html += f"<p>{ranking.get('reasoning', 'N/A')}</p>"
            html += "</div>"
        html += "<hr>"
    
    # Who to call first
    if "who_to_call_first" in output:
        html += "<h3>📞 Who to Call First</h3>"
        html += f"<p>{output['who_to_call_first']}</p>"
    
    return html
