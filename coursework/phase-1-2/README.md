# Phase 1.2 · Positional index

## Problem

Find which documents contain a term and where it occurs within each document. A document-only posting cannot distinguish a phrase from two separated matches.

## Solution

The tokenizer emits a term, document ID and position. The index tracks how many documents contain each term, how often the term occurs within each document and its position list. Dictionary-backed and list-backed postings in the submission show two representations of the same fields. For example, a term at positions 2 and 5 contributes document frequency 1 and within-document frequency 2 in a one-document fixture.

[Source](submitted.py) · [Original notebook](submission.ipynb)
