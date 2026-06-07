# Examples

`build_rebuilt_smi_books.py` is a course-specific example used for a local Statistical Modelling and Inference PDF set.

It demonstrates how to:

- create two Thomas book projects from a known source set;
- copy and patch the Thomas-Tufte bilingual style file for local fonts;
- write textbook-style reconstructed chapters;
- write a companion worked-problems book;
- preserve source extracts and manifest entries.

It is not a generic converter. For general use, start with:

```bash
python ../scripts/convert_to_book.py /path/to/source-or-directory \
  --project-dir /path/to/output-book \
  --template-dir /path/to/Thomas-Latex-Book/Thomas-Book-Template/Chinese
```

Then perform GPT textbook reconstruction according to the skill references.
