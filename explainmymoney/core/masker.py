import re
import io
import pdfplumber
import pytesseract
from PIL import Image
import anthropic
import os
import pytesseract
# Add this line — Windows needs the exact path
pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'

# ── Step 1: Extract text from PDF or image ─────────────────────────────────

def extract_text(file) -> str:
    name = file.name.lower()

    if name.endswith('.pdf'):
        with pdfplumber.open(file) as pdf:
            pages = [page.extract_text() or "" for page in pdf.pages]
            text = "\n".join(pages).strip()
            if not text:
                raise ValueError("Could not extract text from PDF. Try uploading an image instead.")
            return text

    elif name.endswith(('.jpg', '.jpeg', '.png', '.webp')):
        image = Image.open(io.BytesIO(file.read()))
        text = pytesseract.image_to_string(image).strip()
        if not text:
            raise ValueError("Could not read text from image. Make sure the document is clear and well-lit.")
        return text

    else:
        raise ValueError("Unsupported file type. Please upload a PDF, JPG, or PNG.")


# ── Step 2: Mask all sensitive/personal data ───────────────────────────────

MASK_PATTERNS = [
    # PAN card — ABCDE1234F
    (r'\b[A-Z]{5}[0-9]{4}[A-Z]\b', '[PAN]'),

    # Aadhaar — 12 digits, sometimes with spaces
    (r'\b\d{4}\s?\d{4}\s?\d{4}\b', '[AADHAAR]'),

    # Indian phone numbers
    (r'\b(?:\+91[\s\-]?)?[6-9]\d{9}\b', '[PHONE]'),

    # Email addresses
    (r'\b[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}\b', '[EMAIL]'),

    # Dates — DD/MM/YYYY, DD-MM-YYYY, DD.MM.YYYY
    (r'\b\d{1,2}[\/\-\.]\d{1,2}[\/\-\.]\d{2,4}\b', '[DATE]'),

    # Bank account numbers — 9 to 18 digits
    (r'\b\d{9,18}\b', '[ACCOUNT_NO]'),

    # IFSC code
    (r'\b[A-Z]{4}0[A-Z0-9]{6}\b', '[IFSC]'),

    # Passport — Indian format
    (r'\b[A-Z][1-9]\d{7}\b', '[PASSPORT]'),

    # Name field — "Name: Rahul Sharma"
    (r'(?i)(name\s*:\s*)([A-Z][a-z]+(?:\s[A-Z][a-z]+)+)', r'\1[NAME]'),

    # Address field
    (r'(?i)(address\s*:\s*)(.+)', r'\1[ADDRESS]'),

    # Father/Mother name fields
    (r"(?i)(father'?s?\s+name\s*:\s*)(.+)", r'\1[NAME]'),
    (r"(?i)(mother'?s?\s+name\s*:\s*)(.+)", r'\1[NAME]'),
]


def mask_text(text: str) -> str:
    for pattern, replacement in MASK_PATTERNS:
        text = re.sub(pattern, replacement, text)
    return text


# ── Step 3: Count what was masked (for UI display) ─────────────────────────

def count_masked_items(original: str, masked: str) -> dict:
    counts = {}
    labels = {
        '[PAN]': 'PAN number',
        '[AADHAAR]': 'Aadhaar number',
        '[PHONE]': 'Phone number',
        '[EMAIL]': 'Email address',
        '[DATE]': 'Date',
        '[ACCOUNT_NO]': 'Account number',
        '[IFSC]': 'IFSC code',
        '[PASSPORT]': 'Passport number',
        '[NAME]': 'Name',
        '[ADDRESS]': 'Address',
    }
    for token, label in labels.items():
        count = masked.count(token)
        if count > 0:
            counts[label] = count
    return counts


# ── Step 4: Send masked text to Claude ────────────────────────────────────

def explain_document(masked_text: str) -> str:
    client = anthropic.Anthropic(api_key=os.environ.get("ANTHROPIC_API_KEY"))

    prompt = f"""You are a financial document explainer for everyday Indians.

A user has uploaded a financial document. All personal details have been removed for privacy and replaced with tokens like [NAME], [PAN], [AADHAAR] etc.

Explain this document in plain, simple English — like you're explaining to a friend who has never seen this document before. Be warm, clear, and helpful.

Return your response in exactly this format:

WHAT IS THIS
[One sentence saying what type of document this is]

SIMPLE SUMMARY
• [Point 1]
• [Point 2]
• [Point 3]
• [Point 4 if needed]

WATCH OUT FOR
• [Thing 1 to be careful about]
• [Thing 2 to be careful about]
• [Thing 3 to be careful about]

ACTION TO TAKE
[One clear action the user should take after reading this]

Document:
{masked_text}
"""

    message = client.messages.create(
        model="claude-opus-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    return message.content[0].text


# ── Step 5: Full pipeline ──────────────────────────────────────────────────

def process_document(file) -> dict:
    raw_text = extract_text(file)
    masked_text = mask_text(raw_text)
    masked_items = count_masked_items(raw_text, masked_text)
    explanation = explain_document(masked_text)

    return {
        "explanation": explanation,
        "masked_text": masked_text,
        "masked_items": masked_items,
        "char_count": len(masked_text),
    }
