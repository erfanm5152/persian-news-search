# Phase 1.1 · Text preprocessing

## Problem

Convert the Persian articles into term records suitable for indexing. Orthographic variants, punctuation and very frequent words can make a raw string comparison inconsistent.

## Solution

The archived script uses Hazm to normalize and tokenize each article. It removes punctuation, checks the small stop-word list used in the submission and lemmatizes retained words. The emitted records pair each retained term with its document ID. Examine the tokenization functions to follow the transformation on one document.

[Source](submitted.py) · [Original notebook](submission.ipynb)
