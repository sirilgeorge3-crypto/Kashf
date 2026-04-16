# Kashf (ﻛﺸﻒ — Discovery)

## AI-Powered Talent Sourcing & Screening Tool for mal.ai

Kashf is a fully functional Streamlit web application custom-built for **mal.ai**, an AI-native Islamic digital financial platform based in Abu Dhabi. The app embodies mal.ai's core philosophy: **"ask → act → done"** — minimal clicks, maximum output, everything flows automatically.

### Core Philosophy

Kashf is deeply calibrated to Abdullah's (mal.ai CEO) hiring philosophy:

- **Builders over Credential-Collectors**: We value problem-solving ability, ownership mentality, and the ability to prototype solutions.
- **Prototyping Over Presentations**: Can you deploy a prototype of your solution? It's binary. You either can or cannot.
- **Mission-Aligned Talent**: We seek people tied to the problem statement, not mercenaries chasing logos or corporate comfort.
- **Anti-Bureaucratic Culture**: Real accountability, real ownership, real output — no corporate HR fluff.

### Features

#### Tab 1: Source & Reach
Generate a complete hiring pipeline in one click:

- **Ideal Candidate DNA**: Must-have and nice-to-have skills, ideal background, Islamic finance requirements, culture-fit markers, and red flags.
- **Ready-to-Use Search Strings**: LinkedIn Boolean searches, GitHub/StackOverflow queries, regional job board searches, and community mining strategies.
- **AI-Generated Candidate Personas**: 10 realistic profiles with background, skills, Islamic finance exposure, builder score, and outreach angles.
- **Outreach Templates**: Personalized LinkedIn InMail drafts, follow-up messages, and passive candidate nurture messages in a mission-first tone.
- **Screening Framework**: 8 interview questions ranked by priority, with guidance on great vs. red-flag answers, and salary benchmarks.
- **Job Description**: A complete mal.ai-branded job description ready to post.

#### Tab 2: Screen & Rank
Paste resumes and get instant verdicts:

- **Single Candidate Screening**: Overall match score, strengths, gaps, Islamic finance readiness, builder score, culture fit, verdict, and personalized interview questions.
- **Multiple Candidate Comparison**: Side-by-side comparison table, final ranking, and a clear recommendation on who to call first.
- **Builder-First Evaluation**: Candidates who built something from scratch score higher than those from prestigious companies who only managed existing systems.

### Design & Aesthetics

- **Color Scheme**: Deep navy (#0f1328), gold accents (#c9a84c), white text
- **Typography**: Inter or similar clean sans-serif
- **Branding**: "Kashf" with Arabic subtitle, crescent moon icon, Islamic geometric patterns
- **Premium Feel**: Dark theme with gold accents for a professional, modern look

### Setup & Installation

#### Prerequisites

- Python 3.8 or higher
- OpenAI API key (for GPT-4o-mini model)

#### Local Installation

1. **Clone or download the repository**:
   ```bash
   cd kashf
   ```

2. **Create a virtual environment** (optional but recommended):
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**:
   Create a `.env` file in the project root:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

5. **Run the Streamlit app**:
   ```bash
   streamlit run app.py
   ```

6. **Open in browser**:
   The app will open at `http://localhost:8501`

### Deployment on Streamlit Cloud

1. **Push your code to GitHub**
2. **Go to [Streamlit Cloud](https://streamlit.io/cloud)**
3. **Click "New app"** and select your repository
4. **Add your OpenAI API key** as a secret in the Streamlit Cloud dashboard:
   - Go to App settings → Secrets
   - Add: `OPENAI_API_KEY = your_key_here`

### Usage

#### Tab 1: Source & Reach

1. **Enter your OpenAI API Key** in the sidebar
2. **Select a pre-loaded role** (Senior Backend Engineer, Product Designer, Lending Product Manager, HR Operations Lead) or **paste a custom job description**
3. **Click "Launch Kashf ✨"**
4. **Receive**:
   - Ideal candidate profile
   - Ready-to-use search strings
   - 10 candidate personas
   - Outreach message templates
   - Screening framework with interview questions
   - Complete job description

#### Tab 2: Screen & Rank

1. **Paste candidate resume(s)** (separate multiple with `---`)
2. **Select the job role** or paste the job description
3. **Click "Screen Candidates 🔍"**
4. **Receive**:
   - Overall match score for each candidate
   - Strengths and gaps
   - Islamic finance readiness assessment
   - Builder score (based on mal.ai's philosophy)
   - Culture fit analysis
   - Verdict (STRONG YES / YES / MAYBE / NO)
   - Personalized interview questions
   - If multiple candidates: comparison table, ranking, and recommendation

### Project Structure

```
kashf/
├── app.py                 # Main Streamlit application
├── roles.py               # Pre-loaded job roles and descriptions
├── system_prompt.py       # AI system prompt with mal.ai context
├── sourcing.py            # Tab 1: Source & Reach logic
├── screening.py           # Tab 2: Screen & Rank logic
├── utils.py               # Utility functions
├── style.css              # Custom CSS for branding
├── requirements.txt       # Python dependencies
├── .streamlit/
│   └── config.toml        # Streamlit configuration
└── README.md              # This file
```

### Key Files Explained

- **app.py**: The main Streamlit application with UI structure and tab definitions.
- **roles.py**: Contains pre-loaded job descriptions for mal.ai's open positions.
- **system_prompt.py**: Embeds mal.ai's culture, Abdullah's hiring philosophy, and company values into the AI's responses.
- **sourcing.py**: Implements the "Source & Reach" tab logic, generating complete sourcing pipelines via OpenAI API.
- **screening.py**: Implements the "Screen & Rank" tab logic, evaluating candidates against job descriptions.
- **utils.py**: Helper functions for data export, validation, and formatting.
- **style.css**: Custom CSS for the dark theme, gold accents, and premium aesthetic.

### AI Model

The app uses **GPT-4o-mini** for cost efficiency while maintaining high-quality, contextually relevant outputs. The system prompt is deeply calibrated to mal.ai's culture and Abdullah's hiring philosophy, ensuring that:

- Builders are prioritized over credential-collectors
- Problem-solving ability is valued over prestigious logos
- Prototyping and ownership are key evaluation criteria
- Islamic finance context is considered where relevant
- Anti-corporate, mission-first tone is maintained throughout

### Important Notes

- **API Key Security**: Your OpenAI API key is used for processing requests and is not stored or shared.
- **No Discrimination**: The app never discriminates on nationality, gender, age, or religion — only on skills, builder mentality, and mission alignment.
- **Builder-First Philosophy**: Candidates who built something from scratch score higher than those from prestigious companies who only managed existing systems.
- **Prototyping Signals**: Open-source contributions, side projects, and evidence of rapid prototyping are positive signals.

### Troubleshooting

**Issue**: "Please enter your OpenAI API Key"
- **Solution**: Make sure you've entered a valid OpenAI API key in the sidebar. The key should start with `sk-`.

**Issue**: "Error generating output" or "Invalid JSON in response"
- **Solution**: This may be a temporary issue with the OpenAI API. Try again in a moment. If the issue persists, check your API key and ensure you have sufficient API credits.

**Issue**: App is slow or timing out
- **Solution**: The app may be processing a large amount of data. Give it more time, or try with a shorter job description or fewer candidates.

### Future Enhancements

- Integration with LinkedIn API for direct candidate sourcing
- Email integration for automated outreach
- Candidate database and tracking system
- Advanced analytics and hiring metrics
- Multi-language support (Arabic, Urdu, etc.)
- Integration with Shariah advisory services for Islamic finance validation

### Support & Feedback

For questions, issues, or feedback, please contact the development team or submit an issue on the project repository.

---

**Built for mal.ai by [Your Name] | HR Operations Lead Candidate**

*"ask → act → done" — minimal clicks, maximum output, everything flows automatically.*
