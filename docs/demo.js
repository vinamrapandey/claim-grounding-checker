import { checkGrounding } from "./checker.js";

const form = document.querySelector("#checker");
const reference = document.querySelector("#reference");
const answer = document.querySelector("#answer");
const results = document.querySelector("#results");

function showResults() {
  if (!reference.value.trim() || !answer.value.trim()) {
    results.textContent = "Enter a reference and an answer to check.";
    return;
  }

  const claims = checkGrounding(reference.value, answer.value);
  if (!claims.length) {
    results.textContent = "No claims found.";
    return;
  }

  results.replaceChildren(...claims.map(({ claim, verdict, evidence }) => {
    const card = document.createElement("article");
    card.className = "claim";
    const label = document.createElement("span");
    label.className = `verdict ${verdict}`;
    label.textContent = verdict;
    const text = document.createElement("p");
    text.textContent = claim;
    card.append(label, text);

    if (evidence !== null) {
      const excerpt = document.createElement("p");
      excerpt.className = "evidence";
      excerpt.textContent = `Reference: ${evidence}`;
      card.append(excerpt);
    }
    return card;
  }));
}

form.addEventListener("submit", event => {
  event.preventDefault();
  showResults();
});
showResults();
