# Phase 1.3 · Processing queries from postings

## Problem

Use the index to reduce the document set for a query and use positions to tell when tokens match in order.

## Solution

Load the archived token records, build postings and intersect the document IDs of the query terms. Use position lists to constrain phrase matches. With postings for the first word at position 3 and the second at position 4 in the same document, an ordered two-word phrase can match. The root README has a runnable query on the synthetic corpus.

[Source](submitted.py) · [Original notebook](submission.ipynb) · [Runnable project examples](../../)
