"""Chạy thử: python scripts/try_file_reader.py data/theory_docs/ten_file.pdf"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))  # để import được package `ai`
from ai.tv1_parsing_quiz.file_reader import DocumentReadError, read_document

if len(sys.argv) < 2:
    sys.exit("Cách dùng: python scripts/try_file_reader.py <đường_dẫn_file>")
try:
    doc = read_document(sys.argv[1])
except DocumentReadError as e:
    sys.exit(f"LỖI: {e}")
print(f"{doc['filename']}: {doc['page_count']} trang"
      f"{' (ước lượng)' if doc['pages_estimated'] else ''}, {doc['word_count']} từ")
print("--- 300 ký tự đầu ---")
print(doc["text"][:300])