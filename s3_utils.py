import boto3
import io
import pandas as pd
from pathlib import Path
from config import REGION
from botocore.exceptions import ClientError
from boto3.exceptions import S3UploadFailedError

s3 = boto3.client("s3", region_name = REGION)

def upload_to_s3(local_path, bucket, key):
    try:
        s3.upload_file(Filename=local_path,Bucket=bucket,Key=key)
    except ClientError as e:
        print("File error:", e.response["Error"]["Code"])
        return False
    
    except S3UploadFailedError as e:
        print("AWS error:", e)
        return False

    except FileNotFoundError as e:
        print("AWS error:", e)
        return False
    else:
        return True


def list_keys(bucket, prefix=""):
    response = s3.list_objects_v2(Bucket=bucket, Prefix=prefix)
    names = []
    objects = response.get("Contents", [])
    for key in objects:
        names.append(key["Key"])
    return names


def read_parquet_from_s3(bucket, obj):
    
    try:
        resp  = s3.get_object(Bucket=bucket, Key=obj)
        raw = resp["Body"].read()
        buffer = io.BytesIO(raw)
        df = pd.read_parquet(buffer)
    except ClientError as e:
        print("AWS error:", e.response["Error"]["Code"])
        return None
    else:
        return df
    
def upload_folder_to_s3(local_dir, bucket, prefix):
    file_path = Path(local_dir).rglob("*.parquet")
    count = 0
    for file in file_path:
        key = f"{prefix}/{file.relative_to(local_dir).as_posix()}"
        print(key)
        if upload_to_s3(file, bucket, key):
            count+= 1
    return count

def delete_prefix(bucket, prefix):
    count = 0
    for key in list_keys(bucket,prefix):                                   # every key under the prefix
        s3.delete_object(Bucket=bucket, Key=key)
        count += 1
    print(f"Deleted {count} objects under {prefix}")
    return count