# 🌿 GreenCompute AI Orchestrator - Environment Activation Guide

## ✅ Your Environment is Ready!

The virtual environment has been created and all dependencies have been installed.

---

## 🚀 How to Activate the Environment

### For macOS / Linux (zsh / bash)

```bash
cd /Users/swarajdudhe0501/Swaraj_Data/Projects/AMD_Hackethon
source .venv/bin/activate
```

### Verify Activation

Once activated, your terminal prompt should show `(.venv)` prefix:
```
(.venv) swarajdudhe0501@MacBook AMD_Hackethon %
```

---

## ✨ Installed Packages (Key Dependencies)

✅ **streamlit** (1.58.0) - Interactive dashboard framework  
✅ **pandas** (3.0.3) - Data analysis  
✅ **plotly** (6.8.0) - Interactive visualizations  
✅ **crewai** (1.14.7) - Multi-agent orchestration  
✅ **langchain** (1.3.9) - LLM chains  
✅ **pyyaml** (6.0.3) - Configuration files  
✅ **python-dotenv** (1.2.2) - Environment variables  

Plus 60+ additional dependencies for data processing, APIs, and utilities.

---

## 🎯 Quick Commands

### Start the Dashboard
```bash
# Make sure you're in the project directory and venv is activated
streamlit run app.py
```

The dashboard will open at: **http://localhost:8501**

### Deactivate Virtual Environment
```bash
deactivate
```

### Run Tests
```bash
python tests/test_calculations.py
```

### Check Environment
```bash
which python    # Should show .venv path
pip list        # Should show all packages
```

---

## 📁 Project Directory Structure

```
AMD_Hackethon/
├── .venv/                    # ← Your virtual environment (do not edit)
├── app.py                    # Main Streamlit application
├── requirements.txt          # Project dependencies
├── config/
│   ├── hardware.yaml        # AMD hardware specifications
│   └── settings.py          # Configuration settings
├── src/
│   ├── agents/              # AI agents
│   ├── core/                # Core orchestration
│   └── utils/               # Utilities & calculators
├── data/                     # Sample data
├── tests/                    # Unit tests
├── docs/                     # Documentation
├── README.md                # Full documentation
└── PROJECT_SUMMARY.md       # This project's summary
```

---

## 🔧 Troubleshooting

### Error: "command not found: streamlit"

**Solution**: Make sure the virtual environment is activated. You should see `(.venv)` in your prompt.

```bash
# Activate again
source .venv/bin/activate

# Verify
which python  # Should show .venv path
which streamlit
```

### Error: "ModuleNotFoundError"

**Solution**: Reinstall dependencies

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

### Port 8501 Already in Use

**Solution**: Use a different port

```bash
streamlit run app.py --server.port 8502
```

---

## 📚 Documentation Files

- **README.md** - Complete project documentation
- **docs/API.md** - API reference and usage patterns
- **PROJECT_SUMMARY.md** - Project overview and features
- **config/hardware.yaml** - Hardware specifications

---

## ⚡ Next Steps

1. **Activate the environment**
   ```bash
   source .venv/bin/activate
   ```

2. **(Optional) Configure API keys**
   ```bash
   cp .env.example .env
   nano .env  # Add OpenAI or Groq API key if using AI features
   ```

3. **Start the dashboard**
   ```bash
   streamlit run app.py
   ```

4. **Open in browser**
   Visit http://localhost:8501

---

## 🎯 Features to Explore

- 🏠 **Dashboard** - Real-time metrics and trends
- ⚡ **Workload Optimizer** - Submit tasks and get recommendations
- 📊 **Analytics** - Deep dive into energy and cost analysis
- 🎯 **Comparator** - Compare AMD devices side-by-side
- 📈 **Predictions** - AI-powered 30-day forecasting
- 📄 **Reports** - Export sustainability reports

---

## 💡 Pro Tips

- The app works without API keys (uses simulation mode by default)
- Sample data shows realistic energy savings
- All calculations are based on actual AMD hardware specs
- Charts are interactive - hover and click for details
- Export functionality includes Executive Summary, Analysis, and Carbon reports

---

## 🌍 Remember

This project demonstrates how intelligent workload orchestration can:
- **Reduce energy consumption** by 32-97%
- **Lower operational costs** by 30-70%
- **Cut carbon emissions** by 40-85%
- **Support Net-Zero goals** with actionable data

Every workload optimized = one step closer to sustainability! 🌱

---

**Happy optimizing!** 🚀

For questions, check the documentation files or review the code comments.
