# Back Process Pipeline

This folder contains the backend data pipeline for collecting, cleaning, and classifying makeup product shade data for the personal color project. The scripts work together to scrape Ulta product pages, normalize product metadata, estimate swatch colors, and write validated records into Oracle database tables.

## Overview

The current workflow is a batch pipeline that does the following:

1. Scrapes lipstick and blush products from Ulta.
2. Stores raw product metadata in a CSV.
3. Removes duplicates and filters unusable products.
4. Normalizes brand, item, and color names.
5. Downloads product swatch images and crops them for analysis.
6. Detects a dominant color from the swatch image.
7. Saves cleaned records to `completed.csv`.
8. Inserts the data into Oracle tables and updates similar-color mappings.

---

## File-by-file overview

### `main.py`

Entry point for the full processing flow. It orchestrates the pipeline in sequence:

- initialize the Ulta crawler
- scrape product data
- write the raw CSV
- remove duplicates and rename records
- optionally download and crop product images
- estimate color codes
- filter manual-review records
- create `completed.csv`
- insert products into the database
- update similar-color data

This is the script that runs the whole backend pipeline.

### `ultaCrawlData.py`

Handles the browser-based product collection logic using Selenium and Chrome.

Key responsibilities:

- open the Ulta home page and navigate to lips/blush sections
- collect product links from category pages
- open each product page and read product metadata
- extract each shade name and swatch image URL
- build a dictionary shaped like:
  - `Lips/Blushes`
  - `SKU_num`
  - `Brands`
  - `Items_name`
  - `Color_name`
  - `Color_URL`
  - `Color_code`
- save the final result to a CSV file

It includes multiprocessing support and is designed to run in a WSL-friendly Chrome configuration.

### `csvFunctions.py`

This is the data-cleaning and normalization module.

It provides functions to:

- create and append CSVs
- remove duplicate rows based on SKU and category
- rename item/brand/color fields to safe folder names
- filter products that do not belong in the dataset
- create `handy_file.csv` for items that need manual color verification
- generate `completed.csv` from final valid rows
- push similar-color information into the database

The `filter_csv()` and `filter_handling()` logic are important: they flag entries with missing or ambiguous color codes and route them to manual review.

### `Database.py`

This module manages Oracle database interaction.

It includes:

- environment-based connection setup using `.env`
- duplicate checking helpers for product and color records
- product insertion into `LIP_PRODUCT_INFO` and `BLUSH_PRODUCT_INFO`
- similar-color record insertion into `all_similar_color_code`
- helper methods to inspect base colors and compare them against product colors

This is the layer that persists the final curated dataset.

### `SimilarColor.py`

A lightweight similarity check based on Euclidean distance between RGB values.

It converts two hex colors to RGB and measures their distance:

- if the distance is below a threshold, the colors are treated as similar
- this is used to relate makeup shades to base seasonal colors

### `color_convert.py`

Provides conversion helpers for color math and manipulation.

Included utilities:

- hex to RGB
- hex to HSL
- RGB to hex
- RGB to HSV
- RGB to CIELAB

This file acts as the shared color-processing utility for the project.

### `otherFunction.py`

Contains helper operations around product images and swatch analysis.

It can:

- download swatch images from product URL data
- create directories for each product category, brand, and item
- read product images from disk
- evaluate the center of a circular swatch to infer a dominant color
- write the inferred HEX value back to `Color_code` in the CSV

The `_check_circle_color()` function is core to the visual color assignment step.

### `crop_image.py`

Applies OpenCV masking and circular cropping to downloaded images.

It loops through image folders and crops each swatch to a centered circular region, then saves the result back to the file.

### `test.py`

A small utility script that executes the color-similarity update process against `completed.csv`.

### `.env`

Stores environment variables used by the database layer, including:

- `DB_USER`
- `DB_PASSWORD`
- `DB_HOST`
- `DB_PORT`
- `DB_SERVICE`

> [!NOTE]
> This file is required for database writes, but it should not be committed to shared source control if it contains real credentials.

---

## Typical execution flow

From the project root, the pipeline is started with:

```bash
python back_process/main.py
```

This will generally produce the following outputs:

- `product_info.csv`
- `product_info_non_duplicates.csv`
- `handy_file.csv`
- `completed.csv`
- Oracle database rows in product tables

---

## Data quality notes

A few implementation details are important when working with this pipeline:

- `filter_csv()` marks products with ambiguous colors as `filter` or `color gap`.
- `filter_handling()` creates a manual review list so uncertain entries can be corrected by hand.
- `rename_in_csv()` cleans names that contain special characters so they can be stored safely as folder names.
- `take_color_add_to_csv()` attempts to estimate the color from product swatch images rather than relying solely on text labels.

This means the project mixes automated processing with a manual validation layer for edge cases.

---

## Dependencies

This folder depends on packages such as:

- `pandas`
- `numpy`
- `opencv-python`
- `selenium`
- `webdriver-manager`
- `oracledb`
- `python-dotenv`
- `Pillow`
- `tensorflow` (used in the image pipeline context)

The exact environment is project-specific and is most likely managed through a conda environment or a Python virtual environment.

---

## Summary

The `back_process` directory is the data-engine part of the personal color project. It transforms raw Ulta catalog data into a cleaned and categorized product dataset suitable for personal color matching and database storage. The scripts are designed to be run in sequence, with `main.py` as the main orchestration entry point.
