"""Extract PDF text with pypdf, print 13.08 contexts and the reference entries whose numbers are cited there."""
import re, sys
from pypdf import PdfReader

path = sys.argv[1]
nums = sys.argv[2:]  # reference numbers to print from the reference list
r = PdfReader(path)
pages = [(p.extract_text() or "") for p in r.pages]
print("pages:", len(pages))
for i, t in enumerate(pages, 1):
    flat = re.sub(r"\s+", " ", t)
    for m in re.finditer(r"13\.08", flat):
        print(f"[page {i}] CTX:", flat[max(0, m.start() - 500): m.end() + 250])
full = re.sub(r"\s+", " ", " ".join(pages))
for n in nums:
    for m in re.finditer(rf"(?:\[{n}\]|(?<![\d.]){n}\. )\s*[A-Z][^\[]{{20,300}}", full):
        print(f"REF {n}:", m.group(0)[:320])
