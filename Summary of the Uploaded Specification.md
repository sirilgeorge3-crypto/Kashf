# Summary of the Uploaded Specification

The uploaded text is a detailed product brief for a **Streamlit web application** called **Kashf (ﻛﺸﻒ — Discovery)**. The app is intended to be an **AI-powered talent sourcing and screening tool** built specifically for **mal.ai**, an Abu Dhabi-based AI-native Islamic fintech startup. The overall product philosophy is **“ask → act → done”**, meaning the experience should minimize clicks and automate as much of the hiring workflow as possible.

The brief embeds **mal.ai’s company context and CEO hiring philosophy** as core intelligence that should shape the application’s outputs. The company is described as mission-driven, ethical, Shariah-compliant, anti-bureaucratic, and strongly focused on **problem-solving ability, ownership, prototyping, and builder mentality** rather than prestige, credentials, or years of experience. The app is expected to reflect Abdullah’s stated rejection of generic HR filters and his preference for candidates who can build, deploy, and solve real problems.

| Topic | Key Requirement |
|---|---|
| App name | **Kashf (ﻛﺸﻒ — Discovery)** |
| Target company | **mal.ai** |
| Platform | **Streamlit** |
| Core purpose | Source candidates and screen resumes using AI |
| Product philosophy | **Minimal clicks, maximum output, one-trigger automation** |
| Model preference | **GPT-4o-mini** for cost efficiency |
| Deployment target | **Streamlit Cloud** |

## Core Company and Hiring Context

The brief insists that mal.ai context should be deeply embedded into the app’s system behavior rather than treated as cosmetic branding. The application should understand that mal.ai is an **AI-native Islamic fintech** serving underserved Muslims globally and that its values center on **integrity, ethical finance, people-first culture, anti-vanity, and real accountability**.

The CEO’s hiring philosophy is especially important. The ideal candidate is not someone with an impressive résumé on paper, but someone who can **prototype solutions, take ownership, show concrete impact, and align with the mission**. The brief repeatedly contrasts “builders” with “corporate tourists,” “logo-chasers,” and people who hide behind titles, HR language, or presentation-heavy but execution-light work styles.

## Required App Structure

The application should have **only two tabs**, both designed for high automation.

| Tab | Purpose | Main Input | Expected Output |
|---|---|---|---|
| **Source & Reach** | End-to-end sourcing workflow | Select a preloaded role or paste a custom job description | Complete sourcing package generated in one click |
| **Screen & Rank** | Candidate evaluation workflow | Paste one or more resumes/profiles and select job description | Match scores, verdicts, rankings, and interview guidance |

## Tab 1: Source & Reach

This tab is intended to generate a **complete hiring pipeline output in one action**. The user should be able to choose one of four preloaded mal.ai roles—**Senior Backend Engineer, Product Designer, Lending Product Manager, HR Operations Lead**—or paste a custom job description.

Once triggered, the app should automatically generate six major sections:

| Section | Expected Contents |
|---|---|
| **Ideal Candidate DNA** | Must-have and nice-to-have skills, ideal background, Islamic finance requirements, culture-fit markers, rejection red flags |
| **Ready-to-Use Search Strings** | LinkedIn Boolean strings, GitHub/StackOverflow queries for technical roles, regional job-board queries, niche communities to mine |
| **AI-Generated Candidate Personas** | 10 realistic fictional profiles with background, skills, Islamic finance exposure, builder score, fit rationale, and outreach angle |
| **Outreach Templates** | LinkedIn InMail drafts, follow-up message, nurture message in a mission-first, direct tone |
| **Screening Framework** | 8 interview questions across technical, problem-solving, Islamic finance, and culture fit, plus great vs red-flag answer guidance and salary benchmarks |
| **Job Description** | A full mal.ai-branded job description ready to post |

The brief also requires that each output section include **copy** and **download** controls.

## Tab 2: Screen & Rank

This tab is designed to evaluate one or more pasted resumes or LinkedIn profiles against a selected or pasted job description.

For a **single candidate**, the app should generate:

- An overall match score out of 100
- Strengths with evidence from the resume
- Gaps and concerns
- Islamic finance readiness level with evidence
- A **Builder Score** aligned to Abdullah’s philosophy
- Culture-fit assessment against mal.ai values
- A final verdict: **STRONG YES / YES / MAYBE / NO**
- Five personalized interview questions
- A personalized outreach message if the verdict is positive

For **multiple candidates**, the app should generate all of the above for each person plus a **side-by-side comparison table**, a **final ranking**, and a clear recommendation on **who to call first and why**.

## Evaluation Logic and Calibration

The screening logic must favor **evidence of building**, such as side projects, prototypes, open-source work, and zero-to-one execution. It must not overvalue prestigious employers, long tenure, or decorative résumé signals. The brief explicitly states that a candidate from a lesser-known background who built something meaningful should score higher than a prestige-profile candidate who mostly managed or presented.

At the same time, the brief explicitly forbids discrimination on **nationality, gender, age, or religion**. Evaluation should focus only on **skills, builder mentality, mission alignment, and relevant ethical or Islamic finance awareness**.

## Design and Technical Expectations

The brief includes a fairly specific visual and technical direction. It calls for a **premium dark theme** using deep navy and gold, a clean sans-serif font such as Inter, Islamic geometric accents, and crescent moon branding. The sidebar should include an **OpenAI API key input**, an about section, a privacy note, and a footer identifying the builder.

| Design / Tech Area | Requirement |
|---|---|
| Visual theme | Deep navy, gold accents, white text |
| Typography | Inter or similar sans-serif |
| Branding | Kashf name, Arabic subtitle, crescent icon, Islamic geometry accents |
| Sidebar | API key input, About section, privacy notice, footer |
| AI model | GPT-4o-mini |
| Demo readiness | Preloaded roles so the app works immediately |
| Deployment | Streamlit Cloud |

## Success Criteria

The benchmark for success is operational simplicity. A hiring manager should be able to open the app, choose a role such as **Lending Product Manager**, click once, and receive within about 30 seconds a complete sourcing strategy, candidate personas, outreach messages, screening questions, and a ready-to-post job description. Then, by pasting a real resume into the second tab, they should receive an immediate, nuanced, culturally calibrated screening verdict.

## Most Important Takeaways

| Priority | Insight |
|---|---|
| **1** | This is not just an app request; it is a **highly specific product specification** for an AI recruiting tool tailored to one company’s culture and leadership philosophy. |
| **2** | The strongest recurring theme is **builder-first hiring**: prototype ability, ownership, and mission alignment matter more than credentials. |
| **3** | The app is expected to produce **end-to-end hiring outputs automatically**, not isolated fragments. |
| **4** | The tool must be deeply calibrated to **mal.ai’s Islamic fintech context**, ethical framing, and CEO worldview. |
| **5** | The user is asking for something that is both **functional** and **presentation-ready**, with clear UX, branding, and deployment considerations. |

## Brief Assessment

This is a **well-scoped but demanding specification**. It is unusually detailed in terms of culture calibration, output structure, and user experience. Any implementation would need careful prompt design, strong output formatting, and an interface that keeps complexity hidden behind a very simple workflow.
