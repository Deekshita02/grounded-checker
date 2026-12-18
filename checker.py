"""Small, dependency-free claim checker based on sentence-level token overlap."""

import argparse
import re


_STOP_WORDS = {
    "a", "an", "and", "are", "as", "at", "be", "been", "by", "for",
    "from", "in", "is", "it", "of", "on", "or", "the", "to", "was",
    "were", "with",
}
_NEGATIONS = {"not", "no", "never", "none", "non"}


def split_sentences(text):
    """Split text at sentence punctuation followed by whitespace or end."""
    return [part.strip() for part in re.split(r"(?<=[.!?])\s+", text.strip()) if part.strip()]


def _normalize_token(token):
    """Apply deliberately small suffix rules (including returned -> return)."""
    if token.isdigit() or len(token) <= 3:
        return token
    if token.endswith("ies") and len(token) > 4:
        return token[:-3] + "y"
    if token.endswith("ing") and len(token) > 5:
        return token[:-3]
    if token.endswith("ed") and len(token) > 4:
        return token[:-2]
    if token.endswith("s") and len(token) > 4:
        return token[:-1]
    return token


def _tokens(text):
    raw = re.findall(r"\b\w+\b", text.lower())
    return {_normalize_token(token) for token in raw if token not in _STOP_WORDS}


def _overlap(claim_tokens, reference_tokens):
    if not claim_tokens:
        return 0.0
    return len(claim_tokens & reference_tokens) / len(claim_tokens)


def check_claim(claim, reference):
    """Return (verdict, best_reference_sentence, score) for one claim.

    Scores are claim-token recall against each reference sentence. Contradiction
    requires at least 50% lexical overlap with that same best sentence.
    """
    claim_tokens = _tokens(claim)
    sentences = split_sentences(reference)
    if not sentences or not claim_tokens:
        return "unsupported", "", 0.0

    candidates = [(sentence, _tokens(sentence)) for sentence in sentences]
    best_sentence, best_tokens = max(
        candidates, key=lambda item: _overlap(claim_tokens, item[1])
    )
    score = _overlap(claim_tokens, best_tokens)
    substantial = score >= 0.5

    claim_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", claim))
    ref_numbers = set(re.findall(r"\b\d+(?:\.\d+)?\b", best_sentence))
    number_conflict = bool(claim_numbers - ref_numbers)

    claim_negated = bool(_tokens(claim) & _NEGATIONS)
    ref_negated = bool(_tokens(best_sentence) & _NEGATIONS)
    polarity_conflict = claim_negated != ref_negated

    if substantial and (number_conflict or polarity_conflict):
        verdict = "contradicted"
    elif score >= 0.8:
        verdict = "supported"
    elif score >= 0.4:
        verdict = "partial"
    else:
        verdict = "unsupported"
    return verdict, best_sentence, score


def check_answer(reference, answer):
    return [(claim, *check_claim(claim, reference)) for claim in split_sentences(answer)]


def main():
    parser = argparse.ArgumentParser(description="Check answer claims against a reference text.")
    parser.add_argument("--reference", required=True, help="Reference text")
    parser.add_argument("--answer", required=True, help="AI answer text")
    args = parser.parse_args()
    for claim, verdict, matched, score in check_answer(args.reference, args.answer):
        print(f"[{verdict}] ({score:.2f}) {claim}")
        if matched:
            print(f"  best reference: {matched}")


if __name__ == "__main__":
    main()
