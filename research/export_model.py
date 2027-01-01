"""Train the word model and write it as JavaScript for the live product (../model.js)."""
import json
from pathlib import Path

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

from thugcheck.data import make

X, y = make()
v = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)
m = LogisticRegression(C=2, max_iter=500).fit(v.fit_transform(X), y)
terms = {t: [round(float(v.idf_[i]), 3), round(float(m.coef_[0][i]), 3)] for t, i in sorted(v.vocabulary_.items())}
head = "// Word model exported by research/export_model.py: term -> [idf, weight]. Trained on templates written for this project.\n"
out = Path(__file__).parents[1] / "model.js"
out.write_text(f"{head}export const BIAS = {round(float(m.intercept_[0]), 4)};\nexport const TERMS = {json.dumps(terms, separators=(',', ':'), ensure_ascii=False)};\n")
