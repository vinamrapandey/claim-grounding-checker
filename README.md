# Grounded or not

The checker compares an answer with a reference document and gives a verdict for each sentence or bullet. It uses Python's standard library and runs locally without any setup beyond Python 3.

Try the mixed example:

```sh
python grounding.py examples/policy.txt examples/mixed.txt
```

To check your own answer, pass two UTF-8 text files in the same order: reference, then answer. Run the tests with `python -m unittest -v`. If Python is managed by `uv`, use `uv run python` in place of `python`.

## Verdicts

- `supported` means a reference sentence matches after ignoring case, extra whitespace, and closing sentence punctuation.
- `unclear` means a reference sentence shares at least two meaningful words and at least half of the claim's meaningful words. The checker prints the closest match so you can compare the details.
- `unsupported` means no reference sentence met either rule.

## Limitations

A faithful paraphrase can score `unclear` or `unsupported`. A changed number, condition, or negation can still earn `unclear` because the surrounding words match. The splitter can also break at abbreviations or keep multiple assertions in one claim. The checker compares one sentence at a time and does not look for missing facts.
