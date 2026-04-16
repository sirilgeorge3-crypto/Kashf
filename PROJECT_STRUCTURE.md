# Kashf Project Structure

## Overview

Kashf is a Streamlit-based AI-powered talent sourcing and screening tool for mal.ai. The project is organized into modular components for easy maintenance and deployment.

## Directory Structure

```
kashf/
├── app.py                      # Main Streamlit application entry point
├── roles.py                    # Pre-loaded job roles and descriptions
├── system_prompt.py            # AI system prompt with mal.ai context
├── sourcing.py                 # Tab 1: Source & Reach logic
├── screening.py                # Tab 2: Screen & Rank logic
├── utils.py                    # Utility functions (export, validation, etc.)
├── style.css                   # Custom CSS for branding and styling
├── requirements.txt            # Python dependencies
├── README.md                   # Main documentation
├── DEPLOYMENT.md               # Deployment guide
├── PROJECT_STRUCTURE.md        # This file
├── .gitignore                  # Git ignore rules
└── .streamlit/
    └── config.toml             # Streamlit configuration
```

## File Descriptions

### Core Application Files

**app.py** — Main Streamlit application with page configuration, sidebar setup, and both tabs (Source & Reach and Screen & Rank). This file orchestrates the UI and integrates the sourcing and screening modules.

**roles.py** — Pre-loaded job role definitions for Senior Backend Engineer, Product Designer, Lending Product Manager, and HR Operations Lead. These roles appear as dropdown options in both tabs.

**system_prompt.py** — AI system prompt embedding mal.ai's philosophy, Abdullah's hiring principles, builder-first mentality, Islamic finance context, and anti-bureaucratic culture values. This prompt is passed to every OpenAI API call to calibrate all AI responses.

**sourcing.py** — Implements Tab 1: Source & Reach functionality. Contains `generate_sourcing_output()` to call the OpenAI API and `format_sourcing_output_for_display()` to format results. Generates six output sections: Ideal Candidate DNA, Search Strings, Candidate Personas, Outreach Templates, Screening Framework, and Job Description.

**screening.py** — Implements Tab 2: Screen & Rank functionality. Contains `screen_candidates()` to evaluate candidates and `format_screening_output_for_display()` to format results. Supports single and multiple candidate evaluation with comparison tables, rankings, and verdicts.

**utils.py** — Utility functions for common operations including copy/download buttons, data export (JSON/CSV), API key validation, builder signal detection, and builder score calculation.

**style.css** — Custom CSS for Streamlit styling with deep navy background, gold accents, white text, Inter font, and responsive design elements.

### Configuration Files

**requirements.txt** — Python package dependencies: streamlit, openai, and python-dotenv.

**.streamlit/config.toml** — Streamlit configuration with theme colors, font settings, and server options.

**.gitignore** — Git ignore rules for environment files, Python cache, virtual environments, IDE settings, and temporary files.

### Documentation Files

**README.md** — Main project documentation covering overview, features, setup, usage, project structure, and troubleshooting.

**DEPLOYMENT.md** — Deployment guide with instructions for Streamlit Cloud, local development, Docker, and security considerations.

**PROJECT_STRUCTURE.md** — This file, providing detailed project structure and architecture documentation.

## Data Flow

### Tab 1: Source & Reach Flow

User selects a role or pastes a job description → app.py processes the input → sourcing.py calls OpenAI API with system prompt → API returns JSON with six sections → Output is formatted and displayed in Streamlit.

### Tab 2: Screen & Rank Flow

User pastes resumes and selects a job role → app.py processes the input → screening.py calls OpenAI API with system prompt → API evaluates candidates and returns JSON → Output includes verdicts, scores, and rankings → Results are formatted and displayed in Streamlit.

## Key Design Decisions

**Modular Architecture** — Separate modules for sourcing, screening, and utilities enable easy testing, maintenance, and extension.

**System Prompt Approach** — All AI responses are calibrated to mal.ai's culture through a comprehensive system prompt passed with every API call.

**JSON-Based AI Output** — Structured responses from OpenAI API enable easy parsing, formatting, and future integrations.

**Streamlit Framework** — Chosen for fast development, built-in state management, easy interactivity, and free hosting on Streamlit Cloud.

**CSS Customization** — Dark theme with gold accents creates a premium aesthetic consistent with mal.ai's branding.

## Deployment Options

**Streamlit Cloud** (Recommended) — Free tier available, automatic scaling, easy GitHub integration, built-in monitoring.

**Self-Hosted** — Docker support, full infrastructure control, suitable for enterprise deployments.

**Local Development** — For testing and development using local Python environment.

## Future Enhancements

Database integration for storing results, email integration for outreach, LinkedIn API for direct sourcing, analytics dashboard, multi-language support, Shariah advisory integration, candidate tracking system, and advanced filtering options.

---

**Version**: 1.0.0 | **Last Updated**: April 15, 2026
