from flask import Flask, request, jsonify, render_template
import re

app = Flask(__name__)

# =========================================================
# STEP 2 — AI VOCABULARY DETECTION
# =========================================================

AI_TERMS = [
    "delve into", "navigate", "robust", "innovative",
    "innovative solutions", "transformative", "leverage",
    "streamline", "ecosystem", "cutting-edge",
    "unlock the potential", "enhance productivity",
    "seamless", "dynamic landscape",
    "in today's fast-paced world", "foster innovation",
    "game changer"
]


def detect_ai_vocabulary(text):
    text_lower = text.lower()
    found_terms = []

    for term in AI_TERMS:
        if term in text_lower:
            found_terms.append(term)

    distinct_matches = len(set(found_terms))
    score = min(distinct_matches * 5, 30)

    return {
        "matches": list(set(found_terms)),
        "count": distinct_matches,
        "score": score
    }


# =========================================================
# STEP 3 — STRUCTURAL PATTERNS
# =========================================================

def detect_rule_of_three(text):
    pattern = r'\b\w+,\s+\w+,\s+(and|or)\s+\w+\b'
    matches = re.findall(pattern, text, re.IGNORECASE)
    return {"count": len(matches), "score": min(len(matches) * 5, 20)}


def detect_negative_parallelism(text):
    matches = re.findall(r'not only .*? but also', text.lower())
    return {"count": len(matches), "score": min(len(matches) * 7, 20)}


def detect_outline_conclusions(text):
    matches = re.findall(r'despite .*?, .*? offers .*?', text.lower())
    return {"count": len(matches), "score": min(len(matches) * 10, 20)}


def detect_false_ranges(text):
    matches = re.findall(r'from .*? to .*?', text.lower())
    return {"count": len(matches), "score": min(len(matches) * 5, 15)}


def detect_structural_patterns(text):
    rule_three = detect_rule_of_three(text)
    parallelism = detect_negative_parallelism(text)
    conclusions = detect_outline_conclusions(text)
    ranges = detect_false_ranges(text)

    total = (
        rule_three["score"] +
        parallelism["score"] +
        conclusions["score"] +
        ranges["score"]
    )

    return {
        "rule_of_three": rule_three,
        "negative_parallelism": parallelism,
        "outline_conclusions": conclusions,
        "false_ranges": ranges,
        "score": min(total, 50)
    }


# =========================================================
# STEP 4 — IMPROVED VAGUENESS DETECTION (UPDATED)
# =========================================================

def is_vague_context(text, match):
    window = text[max(0, match.start()-60): match.end()+60]

    has_year = bool(re.search(r"\b20\d{2}\b", window))
    has_author = bool(re.search(r"\baccording to\b|et al", window))

    return not (has_year or has_author)


def detect_vague_attributions(text):
    pattern = r"(experts (agree|say|suggest|believe|argue)|studies (show|suggest|indicate|reveal)|research (shows|suggests|indicates|reveals))"

    matches = list(re.finditer(pattern, text.lower()))
    vague_hits = 0

    for m in matches:
        if is_vague_context(text.lower(), m):
            vague_hits += 1

    return {
        "count": vague_hits,
        "score": min(vague_hits * 6, 20)
    }


def detect_superficial_analysis(text):
    patterns = [
        r"\bit is worth noting\b",
        r"\bone could argue\b",
        r"\bsignificant developments\b",
        r"\bvarious sources (indicate|suggest|show)\b",
        r"\bit should be noted that\b",
        r"\barguably\b"
    ]

    matches = []
    text_lower = text.lower()

    for pattern in patterns:
        matches.extend(re.findall(pattern, text_lower))

    return {
        "count": len(matches),
        "score": min(len(matches) * 5, 15)
    }


def detect_overgeneralisation(text):
    patterns = [
        r"\beveryone knows\b",
        r"\bit is well established\b",
        r"\buniversal consensus\b",
        r"\ball experts agree\b"
    ]

    count = 0

    for pattern in patterns:
        count += len(re.findall(pattern, text.lower()))

    return {
        "count": count,
        "score": min(count * 5, 15)
    }


def detect_step4_vagueness(text):
    vague = detect_vague_attributions(text)
    superficial = detect_superficial_analysis(text)
    overgen = detect_overgeneralisation(text)

    total = vague["score"] + superficial["score"] + overgen["score"]

    return {
        "vague_attributions": vague,
        "superficial_analysis": superficial,
        "overgeneralisation": overgen,
        "score": min(total, 40)
    }


# =========================================================
# FEATURE EXTRACTION (STEP 1 BASELINE)
# =========================================================

def extract_features(text):
    sentences = re.split(r'[.!?]', text)
    sentences = [s.strip() for s in sentences if s.strip()]

    words = text.split()
    words_lower = text.lower().split()

    avg_sentence_length = len(words) / max(len(sentences), 1)
    vocab_diversity = len(set(words)) / max(len(words), 1)
    repetition = len(words_lower) - len(set(words_lower))

    sentence_lengths = [len(s.split()) for s in sentences]

    variation = 0
    if len(sentence_lengths) > 1:
        variation = max(sentence_lengths) - min(sentence_lengths)

    return {
        "avg_sentence_length": round(avg_sentence_length, 2),
        "vocab_diversity": round(vocab_diversity, 2),
        "repetition": repetition,
        "variation": variation,
        "word_count": len(words)
    }


# =========================================================
# FINAL SCORING ENGINE
# =========================================================

def calculate_score(features, ai_vocab, patterns, step4):
    score = 0
    reasons = []

    score += ai_vocab["score"]
    score += patterns["score"]
    score += step4["score"]

    if ai_vocab["count"] > 0:
        reasons.append("AI-style vocabulary detected")

    if patterns["score"] > 0:
        reasons.append("Structural AI writing patterns detected")

    if step4["score"] > 0:
        reasons.append("Vague or unsupported claims detected")

    if features["avg_sentence_length"] > 18:
        score += 15
        reasons.append("Long sentence structure")

    if features["vocab_diversity"] < 0.5:
        score += 15
        reasons.append("Low vocabulary diversity")

    if features["repetition"] > 5:
        score += 10
        reasons.append("High repetition detected")

    return {
        "score": min(score, 100),
        "reasons": reasons
    }


# =========================================================
# FLASK ROUTES
# =========================================================

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():
    data = request.json
    text = data.get("text", "")

    if not text.strip():
        return jsonify({"error": "No text provided"}), 400

    features = extract_features(text)
    ai_vocab = detect_ai_vocabulary(text)
    patterns = detect_structural_patterns(text)
    step4 = detect_step4_vagueness(text)

    result = calculate_score(features, ai_vocab, patterns, step4)

    return jsonify({
        "ai_score": result["score"],
        "features": features,
        "reasons": result["reasons"],
        "ai_vocabulary": ai_vocab,
        "structural_patterns": patterns,
        "step4": step4
    })


# =========================================================
# RUN SERVER
# =========================================================

if __name__ == "__main__":
    app.run(debug=True)