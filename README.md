# Haraj Armenian periodicals — EAP180/3/2, 1906

Scraper and structured metadata dataset for the **Haraj** Armenian periodicals collection from the **British Library Endangered Archives Programme**, as part of the **Open Data Armenia**.

## About

This repository is part of Open Data Armenia, an initiative focused on collecting, structuring, and publishing open metadata about Armenian heritage collections worldwide.

## Source

- Collection: Haraj
- ID: EAP180/3/2
- Year: 1906
- Institution: British Library Endangered Archives Programme
- URL: https://eap.bl.uk/collection/EAP180-3-2/search

## Contents

- Python scraper for extracting metadata from the collection
- Cleaned datasets in CSV and JSONL formats
- Documentation for reuse and transparency

## Output

After running the scraper:

- eap180_3_2_clean.csv
- eap180_3_2_clean.jsonl

## Columns

The dataset includes:

- item_title
- item_url
- reference
- issue
- date

## Notes

Some fields were excluded because they are constant across the collection or not analytically useful.

Collection-wide properties:

- Language: Armenian
- Script: Armenian
- Material: paper

## Usage

Install dependencies:

pip install -r requirements.txt

Run the scraper:

python main.py

## Methodology

The scraper:

- iterates through collection search pages
- extracts item links
- collects visible metadata from search results
- separates issue and date into different columns
- saves cleaned data in CSV and JSONL

## Rights

All rights to the original materials, images, texts, and metadata belong to their respective owners and source institutions.

This repository is part of Open Data Armenia and does not claim ownership of the original content.
