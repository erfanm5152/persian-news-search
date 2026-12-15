# Persian News Search

Information Retrieval coursework that progresses from Persian tokenization to inverted and positional indexes and ranked retrieval. The original scripts and notebooks are under [coursework](coursework/). They use Hazm and refer to the original news collection and token artifact.

The standalone demo reconstructs the phase-two ranking methods described in the submission. Its example articles were written for this repository. It rebuilds the postings in memory from JSON.

```powershell
python search.py "هوش مصنوعی" --phrase
python search.py "دانشگاه" --method jaccard --champions 2
```

Use `--data` with a UTF-8 JSON array of objects containing `title` and `content` to search a different collection. The two scoring choices are TF-IDF cosine similarity and Jaccard set similarity. Phrase matching uses the positional index, and `--champions N` bounds the candidates considered per query term.
