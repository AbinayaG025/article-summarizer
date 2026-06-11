import re
from collections import Counter

def summarize(text: str, num_sentences: int = 4) -> str:
    # Clean text first
    text = re.sub(r'\[\w+\]', '', text)       # remove [1], [a] citations
    text = re.sub(r'\s+', ' ', text).strip()

    # Split into sentences
    sentences = re.split(r'(?<=[.!?])\s+', text)
    sentences = [s.strip() for s in sentences if len(s.strip()) > 40]

    if not sentences:
        return "Could not generate a summary."
    if len(sentences) <= num_sentences:
        return " ".join(sentences[:num_sentences])

    stop_words = set([
        "the","a","an","is","it","in","on","at","to","of","and","or",
        "but","for","with","this","that","was","are","be","as","by",
        "from","has","have","had","its","their","they","he","she","we",
        "you","i","not","also","been","were","will","which","who","said",
        "can","may","would","could","should","than","then","when","where",
        "while","there","these","those","other","such","more","most",
        "some","any","all","both","each","few","into","over","after",
        "before","between","through","during","including","used","using"
    ])

    words = re.findall(r'\b[a-z]{3,}\b', text.lower())
    word_freq = Counter(w for w in words if w not in stop_words)

    def score(s):
        ws = re.findall(r'\b[a-z]{3,}\b', s.lower())
        return sum(word_freq.get(w, 0) for w in ws if w not in stop_words)

    scored = sorted([(score(s), i, s) for i, s in enumerate(sentences)], reverse=True)
    top = sorted(scored[:num_sentences], key=lambda x: x[1])
    result = " ".join(s for _, _, s in top)

    if len(result) > 700:
        result = result[:700].rsplit(' ', 1)[0] + "..."
    return result


def extract_keywords(text: str, num_keywords: int = 6) -> list:
    # Bad keywords to always exclude
    bad_words = set([
        "the","a","an","is","it","in","on","at","to","of","and","or",
        "but","for","with","this","that","was","are","be","as","by",
        "from","has","have","had","its","their","they","he","she","we",
        "you","i","not","also","been","were","will","which","who","said",
        "can","may","would","could","should","than","then","when","where",
        "while","there","these","those","other","such","more","most",
        "some","any","all","both","each","few","into","over","after",
        "before","between","through","during","including","used","using",
        # Wikipedia specific noise words
        "page","edit","section","jump","search","retrieved","article",
        "links","references","external","contents","wikipedia","redirect",
        "archived","original","cite","citation","source","sources",
        "however","although","therefore","furthermore","moreover",
        "example","examples","first","second","third","often","many",
        "about","based","known","called","named","given","since","well"
    ])

    # Clean text
    text = re.sub(r'\[\w+\]', '', text)
    words = re.findall(r'\b[a-zA-Z]{5,}\b', text.lower())
    freq = Counter(w for w in words if w not in bad_words)
    return [word for word, _ in freq.most_common(num_keywords)]


def run_agent(text: str) -> dict:
    return {
        "summary": summarize(text, num_sentences=4),
        "keywords": extract_keywords(text, num_keywords=6)
    }