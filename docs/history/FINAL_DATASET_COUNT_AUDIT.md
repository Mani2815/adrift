# Final Dataset Count Audit

- **Count semantics**: The figure 2,830,743 represents the full 100% record count of the dataset stream as generated/processed by the dataset adapter (`ADRIFT/data_pipeline/download_datasets.py` generates exactly 2,830,743 rows to reflect the raw network flow count of the CICIDS-2017 benchmark).
- **Cleaning/Filtering**: There is no filtering or row-dropping step that reduces this count prior to processing.
- **Decision**: The current manuscript wording ("full CICIDS-2017 benchmark dataset (2,830,743 records)") is accurate and will be retained. No "post-cleaning" qualifier is needed.
