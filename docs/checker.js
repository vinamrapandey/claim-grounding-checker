const commonWords = new Set(
  "a an and are as at be by for from in is it of on or that the to was were with you your".split(" "),
);

function splitClaims(text) {
  return text.split(/^[ \t]*(?:[-*•]|\p{Nd}+[.)])[ \t]+/mu)
    .map(block => block.trim().replace(/\s+/g, " "))
    .filter(Boolean)
    .flatMap(block => block.split(/(?<=[.!?]) /));
}

function normalize(text) {
  return text.toLowerCase().replace(/[.!?]+$/, "");
}

function meaningfulWords(text) {
  const words = text.match(/[\p{L}\p{N}_]+(?:['’][\p{L}\p{N}_]+|\.\p{Nd}+)*/gu) ?? [];
  return new Set(words.filter(word => !commonWords.has(word)));
}

export function checkGrounding(reference, answer) {
  const sentences = splitClaims(reference).map(text => {
    const key = normalize(text);
    return { text, key, words: meaningfulWords(key) };
  });

  return splitClaims(answer).map(claim => {
    const key = normalize(claim);
    const exact = sentences.find(sentence => sentence.key === key);
    if (exact) return { claim, verdict: "supported", evidence: exact.text };

    const words = meaningfulWords(key);
    let evidence = null;
    let bestScore = 0;
    for (const sentence of sentences) {
      const shared = [...words].filter(word => sentence.words.has(word)).length;
      if (shared < 2 || shared * 2 < words.size) continue;
      const score = shared / (words.size + sentence.words.size - shared);
      if (score > bestScore) {
        bestScore = score;
        evidence = sentence.text;
      }
    }
    return { claim, verdict: evidence === null ? "unsupported" : "unclear", evidence };
  });
}
