# OCR_DL_PP: vehicle CR book reader (PaddleOCR)

A Streamlit app that reads a photo of a Sri Lankan vehicle registration (CR) book with
PaddleOCR and fills a form with the registration number, chassis and engine numbers,
owners, class, make, model and other fields. You can correct the fields before you submit.

> A newer version (`CR_BOOK8.py`) that also reads driving licences and passports is in
> the **COMMON_OCR** repository.

## Run it

```bash
pip install -r requirements.txt
streamlit run CR_BOOK7.py
```

The first run downloads the PaddleOCR models, so it takes a while. `paddleocr` is pinned
below 3.0 because version 3 changed the API this app uses. On Streamlit Community Cloud,
`packages.txt` installs the system libraries OpenCV needs.

## How it works

PaddleOCR returns each text line with its position. `cr_parser.py` finds a field label
(fuzzy match, so small OCR mistakes are fine) and takes the text on the lines just below it.

## Files

- `CR_BOOK7.py`: the Streamlit app
- `cr_parser.py`: field extraction from OCR positions (no OCR engine needed)
- `tests/`: tests for the parser

## Tests

```bash
python -m unittest discover -s tests -v
```
