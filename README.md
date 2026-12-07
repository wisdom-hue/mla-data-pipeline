# MLA Data Pipeline: S3 + SageMaker Feature Store

An end-to-end data preparation pipeline on AWS, built while preparing for the
AWS Certified Machine Learning Engineer – Associate (MLA-C02).

## What it does
1. Generates synthetic customer and order data, then cleans and merges it
2. Uploads raw data to S3 and verifies the round trip
3. Writes region-partitioned Parquet to S3 (`curated/region=…/`)
4. Creates a SageMaker Feature Store feature group and ingests 1,000 customer records
5. Reads features back from the online store, as a model would at inference time

## Architecture
![alt text](image.png)

## Project structure
| File | Purpose |
|---|---|
| `config.py` | Bucket, region and feature group name |
| `data_prep.py` | Cleaning and merging |
| `s3_utils.py` | Upload, list, read, partition upload, delete |
| `feature_store.py` | Create, wait, ingest, read and delete feature groups |
| `s3_pipeline.py` | Runs the full pipeline |
| `teardown.py` | Removes everything the pipeline created |

## How to run
```bash
pip install -r requirements.txt
aws login
python generate_data.py
python s3_pipeline.py
python teardown.py
```

## Design decisions
- **Idempotent:** running the pipeline twise leaves AWS in the same state as running it once.
- **Partitioned Parquet:** Saved by region so a reader can skip columns it dosen't need
- **Least privilege:** Root gives access to everything including credentials and this can do unlimited damage
- **Teardown:** cloud resources cost money while they exist, even when they are not in use.
