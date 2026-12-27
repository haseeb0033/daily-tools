"""Inspectable sentiment and review-routing tools for learning MCP."""
import re
from collections import Counter

POS = frozenset("good great excellent helpful useful fast clear happy love amazing reliable smooth".split())
NEG = frozenset("bad slow broken fail failed terrible confusing poor wrong hate error frustrating".split())
NEGATORS = {"not", "never", "no", "hardly"}
def sentiment(text: str) -> dict:
    """Analyze English sentiment using a small transparent lexicon, not a trained model."""
    if not isinstance(text, str) or not text.strip() or len(text) > 4000:
        raise ValueError("Enter 1-4000 characters of feedback.")
    tokens = re.findall(r"[A-Za-z]+|[.!?,;]", text.lower())
    hits=[]; sign=1; remaining=0
    for token in tokens:
        if token in ".!?,;":
            sign=1; remaining=0; continue
        if token in NEGATORS:
            sign=-1; remaining=3; continue
        if token in POS or token in NEG:
            hits.append((token, sign*(1 if token in POS else -1)))
        remaining-=1
        if remaining <= 0: sign=1
    score=sum(v for _,v in hits)
    mixed=any(v>0 for _,v in hits) and any(v<0 for _,v in hits)
    label = "review" if not hits or mixed else "positive" if score>0 else "negative" if score<0 else "review"
    return {"label":label,"evidence":[{"term":t,"direction":v} for t,v in hits],"score":score,
            "model":"transparent English lexicon v1","limitation":"Not calibrated; mixed, unsupported or no-evidence text needs review."}

def keywords(text: str, limit: int=5) -> dict:
    """Extract frequent English tokens, excluding a small stoplist."""
    if not isinstance(text,str) or not text.strip() or len(text)>4000: raise ValueError("Enter 1-4000 characters.")
    if type(limit) is not int or not 1<=limit<=20: raise ValueError("Limit must be between 1 and 20.")
    stop={"the","and","are","was","for","with","that","this","have","from","you","your","but","not"}
    words=[w for w in re.findall(r"[a-zA-Z]{3,}",text.lower()) if w not in stop]
    return {"keywords":[{"term":w,"count":c} for w,c in Counter(words).most_common(limit)]}

def textblob_baseline(text: str) -> dict:
    """Course-aligned TextBlob polarity/subjectivity baseline; English model only."""
    if not isinstance(text,str) or not text.strip() or len(text)>4000: raise ValueError("Enter 1–4000 characters.")
    from textblob import TextBlob
    s=TextBlob(text).sentiment
    return {"polarity":round(s.polarity,3),"subjectivity":round(s.subjectivity,3),
            "label":"positive" if s.polarity>0 else "negative" if s.polarity<0 else "neutral",
            "limitation":"Baseline score, not probability or measured real-world accuracy."}
