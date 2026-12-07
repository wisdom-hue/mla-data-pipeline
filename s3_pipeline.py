import pandas as pd
import shutil
from config import BUCKET, FG_NAME
from data_prep import clean_customers, merge_orders
from s3_utils import upload_to_s3, read_parquet_from_s3, upload_folder_to_s3, list_keys , delete_prefix
from feature_store import (create_customer_feature_group, wait_for_feature_group,
                           ingest, get_customer_features)
from s3_utils import delete_prefix
import shutil   # at the top, with the built-in imports

                # delete old S3 partitions
def main():
    # 1. Load customers.csv and orders.csv, clean, merge
    customers = pd.read_csv("customers.csv")
    orders = pd.read_csv("orders.csv")
    clean = clean_customers(customers)
    merged = merge_orders(orders, clean)
    matched = merged[merged["_merge"] == "both"]
    
    # 2. Save merged.parquet locally, upload to raw/merged.parquet  
    merged.to_parquet("merged.parquet", index=False)
    upload_to_s3("merged.parquet", BUCKET, "raw/merged.parquet")
    
    # 3. Read it back from S3 and check it .equals() the local copy
    s3_df = read_parquet_from_s3(BUCKET,"raw/merged.parquet")
    local_df = pd.read_parquet("merged.parquet")
    print("Round trip equal:", local_df.equals(s3_df))
    
    # 4. Keep matched rows, drop _merge, write partitioned, upload to curated/
    shutil.rmtree("partitioned", ignore_errors=True)    # delete old local partitions
    delete_prefix(BUCKET, "curated/")   
    matched = s3_df[s3_df["_merge"] == "both"].drop(columns="_merge")
    matched.to_parquet("partitioned", partition_cols=["region"], index=False)
    print("Partitions uploaded:", upload_folder_to_s3("partitioned", BUCKET, "curated"))
    
    # 5. Create the feature group and wait until it's ready
    create_customer_feature_group(FG_NAME)
    wait_for_feature_group(FG_NAME)
    # 6. Add event_time to clean, convert to rows, ingest
    clean["event_time"] = pd.Timestamp.now(tz="UTC").strftime("%Y-%m-%dT%H:%M:%SZ")
    rows = clean.to_dict("records")
    print(ingest(FG_NAME, rows))

    # 7. Read customer 42 back and print it
    print(get_customer_features(FG_NAME, 42))
    
      


if __name__ == "__main__":
    main()