# ExplainMyMoney

Upload any financial document → get a plain English explanation in seconds.
All personal data (PAN, Aadhaar, phone, email) is masked BEFORE sending to AI.

## Setup

```bash
# 1. Clone and enter project
cd explainmymoney

# 2. Create virtual environment
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Install tesseract (for image OCR)
# Ubuntu/WSL: sudo apt install tesseract-ocr
# Mac:        brew install tesseract
# Windows:    https://github.com/UB-Mannheim/tesseract/wiki

# 5. Add your API key
# Edit .env and replace: ANTHROPIC_API_KEY=your_api_key_here
# Get your key at: https://console.anthropic.com

# 6. Run migrations
python manage.py migrate

# 7. Start server
python manage.py runserver
```

Open http://127.0.0.1:8000 — done.

## What gets masked
- PAN card numbers
- Aadhaar numbers  
- Phone numbers
- Email addresses
- Dates
- Bank account numbers
- IFSC codes
- Passport numbers
- Name fields
- Address fields

## Deploy to Railway (free)
1. Push to GitHub
2. Connect repo at railway.app
3. Add ANTHROPIC_API_KEY as environment variable
4. Deploy — live in 2 minutes
5. Live Link to project : https://explainmymoney-production.up.railway.app/
