# Kashf Quick Start Guide

## 5-Minute Setup

### 1. Get Your OpenAI API Key
- Go to [OpenAI Platform](https://platform.openai.com/account/api-keys)
- Create a new API key
- Copy it (you'll need it in a moment)

### 2. Run Locally (Easiest)

```bash
# Clone or download the project
cd kashf

# Install dependencies
pip install -r requirements.txt

# Create .env file with your API key
echo "OPENAI_API_KEY=sk-your-key-here" > .env

# Run the app
streamlit run app.py
```

The app will open at `http://localhost:8501`

### 3. Deploy to Streamlit Cloud (Free)

1. Push your code to GitHub
2. Go to [Streamlit Cloud](https://streamlit.io/cloud)
3. Click "New app"
4. Select your repository and `app.py`
5. In Settings → Secrets, add:
   ```
   OPENAI_API_KEY = sk-your-key-here
   ```

Done! Your app is live.

---

## Using Kashf

### Tab 1: Source & Reach

1. **Select a role** from the dropdown (or paste a custom job description)
2. **Click "Launch Kashf ✨"**
3. **Get**:
   - Ideal candidate profile
   - Search strings for LinkedIn, GitHub, regional job boards
   - 10 realistic candidate personas
   - Outreach message templates
   - Interview questions
   - Complete job description

### Tab 2: Screen & Rank

1. **Paste candidate resume(s)** (separate multiple with `---`)
2. **Select the job role** (or paste the job description)
3. **Click "Screen Candidates 🔍"**
4. **Get**:
   - Match scores and verdicts for each candidate
   - Builder score (based on mal.ai's philosophy)
   - Culture fit assessment
   - Personalized interview questions
   - If multiple: comparison table and ranking

---

## File Structure

```
kashf/
├── app.py              # Main app
├── roles.py            # Pre-loaded job roles
├── sourcing.py         # Tab 1 logic
├── screening.py        # Tab 2 logic
├── system_prompt.py    # AI calibration
├── utils.py            # Helper functions
├── style.css           # Styling
├── requirements.txt    # Dependencies
└── README.md           # Full documentation
```

---

## Troubleshooting

| Problem | Solution |
|---------|----------|
| "Please enter your OpenAI API Key" | Add your API key in the sidebar |
| "Error generating output" | Check your API key and try again |
| App is slow | Give it more time or try with shorter input |
| CSS not loading | Clear browser cache and refresh |

---

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Check [DEPLOYMENT.md](DEPLOYMENT.md) for advanced deployment options
- Review [PROJECT_STRUCTURE.md](PROJECT_STRUCTURE.md) for architecture details

---

**Ready to source and screen talent like a builder? Let's go! 🚀**
