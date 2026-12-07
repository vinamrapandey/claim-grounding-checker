import argparse
import re
import sys
from pathlib import Path


BULLET = re.compile(r"^[ \t]*(?:[-*•]|\d+[.)])[ \t]+", re.MULTILINE)
SENTENCE_BREAK = re.compile(r"(?<=[.!?])\s+")
WORD = re.compile(r"\w+(?:['’]\w+|\.\d+)*")
COMMON_WORDS = set(
    "a an and are as at be by for from in is it of on or that the to was were with you your".split()
)


def split_claims(text):
    claims = []
    for block in BULLET.split(text):
        block = " ".join(block.split())
        if block:
            claims.extend(SENTENCE_BREAK.split(block))
    return claims


def normalize(text):
    return text.casefold().rstrip(".!?")


def meaningful_words(text):
    return set(WORD.findall(text)) - COMMON_WORDS


def check_grounding(reference, answer):
    reference_sentences = split_claims(reference)
    normalized = {normalize(sentence): sentence for sentence in reversed(reference_sentences)}
    reference_words = [
        (sentence, meaningful_words(normalize(sentence))) for sentence in reference_sentences
    ]
    results = []

    for claim in split_claims(answer):
        key = normalize(claim)
        evidence = normalized.get(key)
        verdict = "supported"

        if evidence is None:
            claim_words = meaningful_words(key)
            best_score = 0
            verdict = "unsupported"

            for sentence, words in reference_words:
                shared = len(claim_words & words)
                if shared < 2 or shared * 2 < len(claim_words):
                    continue
                score = shared / len(claim_words | words)
                if score > best_score:
                    best_score = score
                    evidence = sentence
                    verdict = "unclear"

        results.append({"claim": claim, "verdict": verdict, "evidence": evidence})

    return results


def main():
    parser = argparse.ArgumentParser(description="Check an answer against a reference document.")
    parser.add_argument("reference", type=Path, help="UTF-8 reference file")
    parser.add_argument("answer", type=Path, help="UTF-8 answer file")
    args = parser.parse_args()

    try:
        reference = args.reference.read_text(encoding="utf-8-sig")
        answer = args.answer.read_text(encoding="utf-8-sig")
    except (OSError, UnicodeError) as error:
        parser.error(str(error))

    results = check_grounding(reference, answer)
    if not results:
        print("No claims found.")
    for result in results:
        print(f"[{result['verdict']}] {result['claim']}")
        if result["evidence"] is not None:
            print(f"  Reference: {result['evidence']}")


if __name__ == "__main__":
    if not sys.stdout.isatty():
        sys.stdout.reconfigure(encoding="utf-8")
    main()
