import pypdf
import re
import os
from difflib import SequenceMatcher

# ==========================================
# 1. LIST OF PDF FILES
# ==========================================
PDF_FILES = [
    "SOFTWARE TESTING .pdf",
    "software quality assurance.pdf"
]

# ==========================================
# 2. SETTINGS
# ==========================================
OUTPUT_FOLDER = "Extracted_Questions"
OUTPUT_FILENAME = "SQA.txt"
SIMILARITY_THRESHOLD = 0.55 # Aggressive threshold for similar topics

def get_keywords(text):
    """Extract core keywords for semantic comparison"""
    text = re.sub(r'[^a-zA-Z0-9\s]', ' ', text.lower())
    # Expand filter to remove nearly all descriptive/filler verbs and adjectives
    fillers = {
        'explain', 'discuss', 'define', 'describe', 'list', 'what', 'is', 'the', 'a', 'and', 
        'with', 'suitable', 'example', 'in', 'detail', 'concept', 'structure', 'of', 'for', 
        'context', 'to', 'its', 'state', 'how', 'any', 'into', 'name', 'draw', 'write', 'short', 'note', 'on',
        'different', 'various', 'given', 'below', 'above', 'using', 'using', 'brief', 'briefly', 'phases', 'lifecycle', 'stlc'
    }
    # Special synonyms mapping
    synonyms = {
        'software testing lifecycle': 'stlc',
        'software testing life cycle': 'stlc',
        'v-model': 'vmodel',
        'v model': 'vmodel',
        'traceability matrix': 'rtm',
        'requirement traceability matrix': 'rtm'
    }
    
    processed = text
    for syn, target in synonyms.items():
        processed = processed.replace(syn, target)
        
    words = [w for w in processed.split() if w not in fillers and len(w) > 2]
    return set(words)

def normalize_for_comparison(text):
    words = sorted(list(get_keywords(text)))
    return " ".join(words)

def clean_display_text(text):
    """Clean the question for final display"""
    text = text.replace('\n', ' ').replace('\u2011', '-').replace('\u2013', '-').strip()
    text = re.sub(r'\s+', ' ', text)
    text = re.sub(r'^[Qq]?\d*[\.\s\-]+', '', text)
    
    if "Relationship between Quality and Productivity" in text:
        return "Explain the relationship between Quality and Productivity."
    
    if re.search(r'\b(me|tr|no|by|as)\.?$', text, re.I) and len(text) < 40:
        return ""
    if len(text.split()) > 35:
        return ""
        
    return text.strip()

def are_questions_same(q1, q2):
    """Multi-stage check for question similarity"""
    words1 = get_keywords(q1)
    words2 = get_keywords(q2)
    
    if not words1 or not words2:
        return False
        
    # 1. Direct Set Overlap (High confidence)
    intersection = words1.intersection(words2)
    smaller_size = min(len(words1), len(words2))
    if smaller_size > 0 and (len(intersection) / smaller_size) > 0.85:
        return True
    
    # 2. Fuzzy match on sorted keywords string
    norm1 = " ".join(sorted(list(words1)))
    norm2 = " ".join(sorted(list(words2)))
    return SequenceMatcher(None, norm1, norm2).ratio() > SIMILARITY_THRESHOLD

def extract_from_pdf(pdf_path):
    questions_by_unit = {i: [] for i in range(1, 6)}
    try:
        reader = pypdf.PdfReader(pdf_path)
        text = "\n".join([p.extract_text() for p in reader.pages])
    except Exception as e:
        print(f"Error reading {pdf_path}: {e}")
        return questions_by_unit

    unit_blocks = re.split(r'UNIT\s*([1-5])|Unit\s*([1-5])', text, flags=re.IGNORECASE)
    
    current_unit = 0
    for chunk in unit_blocks:
        if not chunk: continue
        if chunk.strip().isdigit():
            current_unit = int(chunk.strip())
            continue
        
        if current_unit in range(1, 6):
            # Format A: Q1. ... ANS
            qs_a = re.findall(r'Q\d+[\.\s\-]+(.*?)(?=\s*ANS|\s*Q\d+|$)', chunk, re.DOTALL)
            for q_text in qs_a:
                q = q_text.strip()
                if 20 < len(q) < 250:
                    questions_by_unit[current_unit].append(q)
            
            # Format B: 1. ... Appeared in:
            qs_b = re.findall(r'\n(\d+)\.\s+(.*?)(?=\s*Appeared in:|\s*Answer:)', chunk, re.DOTALL)
            for _, q_text in qs_b:
                q = q_text.strip()
                if 20 < len(q) < 250:
                    keywords_check = normalize_for_comparison(q)
                    # Filter noise
                    if not re.match(r'^(Category|Layer|Pillar|Pillar|Phase|Metric|Rule|Condition|Action|Level|Table|Module)', q, re.I):
                        if len(keywords_check.split()) >= 2:
                            questions_by_unit[current_unit].append(q)
    return questions_by_unit

def main():
    print(f"Starting Super-Intelligent Extraction for {len(PDF_FILES)} files...")
    
    if not os.path.exists(OUTPUT_FOLDER):
        os.makedirs(OUTPUT_FOLDER)

    global_unique_questions = []
    consolidated_qs = {i: [] for i in range(1, 6)}

    for pdf in PDF_FILES:
        if not os.path.exists(pdf):
            print(f"Warning: {pdf} not found.")
            continue
            
        print(f"Processing: {pdf}...")
        file_qs = extract_from_pdf(pdf)
        
        for u in range(1, 6):
            for raw_q in file_qs[u]:
                display = clean_display_text(raw_q)
                if not display: continue
                
                # Check against ALL previously found questions
                is_duplicate = False
                for existing in global_unique_questions:
                    if are_questions_same(display, existing):
                        is_duplicate = True
                        break
                
                if not is_duplicate:
                    consolidated_qs[u].append(display)
                    global_unique_questions.append(display)

    output_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILENAME)
    with open(output_path, "w", encoding="utf-8") as f:
        for u in range(1, 6):
            if consolidated_qs[u]:
                f.write(f"UNIT {u}\n")
                f.write("=" * 10 + "\n")
                for i, q in enumerate(consolidated_qs[u], 1):
                    if not (q.endswith('.') or q.endswith('?')): q += '.'
                    f.write(f"Q{i}. {q}\n")
                f.write("\n")
    
    print("-" * 30)
    print(f"ULTRA-CLEAN SUCCESS! No duplicate topics. Result: '{output_path}'")
    print("-" * 30)

if __name__ == "__main__":
    main()
