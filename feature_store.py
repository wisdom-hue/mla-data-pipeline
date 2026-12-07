import time
import boto3
from botocore.exceptions import ClientError
from config import REGION

sm = boto3.client("sagemaker", region_name=REGION)
fs_runtime = boto3.client("sagemaker-featurestore-runtime", region_name=REGION)


def wait_for_feature_group(name):
    status = sm.describe_feature_group(FeatureGroupName=name)["FeatureGroupStatus"]           # the line you just ran, using name
    while status == "Creating":
        print("Status:", status)
        time.sleep(10)
        status = sm.describe_feature_group(FeatureGroupName=name)["FeatureGroupStatus"]          # check again
    print("Final status:", status)
    return status



def row_to_record(row):
    record = []
    for name, value in row.items():
        dictionary = {"FeatureName" : name, "ValueAsString" : str(value)}
        record.append(dictionary)
    return record

def ingest(fg_name, rows):
    counter = 0
    for row in rows:
        record = row_to_record(row)
        try:
            fs_runtime.put_record(FeatureGroupName=fg_name, Record=record)
            
        except ClientError as e:
            print("AWS error:", e.response["Error"]["Code"])
        else:
            counter += 1
    return counter

def get_customer_features(fg_name, customer_id):
    try:
        resp = fs_runtime.get_record(FeatureGroupName=fg_name, RecordIdentifierValueAsString=str(customer_id))
    except ClientError as e:
        print("AWS error:", e.response["Error"]["Code"])
        return None
    features = {}
    for feature in resp.get("Record", []):
        features[feature["FeatureName"]]= feature["ValueAsString"]
    return features


def create_customer_feature_group(fg_name):
    try:
        sm.create_feature_group(
            FeatureGroupName=fg_name,
            RecordIdentifierFeatureName="customer_id",
            EventTimeFeatureName="event_time",
            FeatureDefinitions=[
                {"FeatureName": "customer_id", "FeatureType": "Integral"},
                {"FeatureName": "age",         "FeatureType": "Fractional"},
                {"FeatureName": "region",      "FeatureType": "String"},
                {"FeatureName": "income",      "FeatureType": "Fractional"},
                {"FeatureName": "event_time",  "FeatureType": "String"},
            ],
            OnlineStoreConfig={"EnableOnlineStore": True},
        )
        print("Creating feature group:", fg_name)
    except ClientError as e:
        code = e.response["Error"]["Code"]
        if code == "ResourceInUse":
            print("Feature group already exists, reusing it:", fg_name)
        else:
            print("AWS error:", code)
            raise
        
        
def delete_feature_group(fg_name):
    sm.delete_feature_group(FeatureGroupName=fg_name)
    print("Deleting feature group:", fg_name)
    while True:
        try:
            status = sm.describe_feature_group(FeatureGroupName=fg_name)["FeatureGroupStatus"]           # the line you just ran, using name
        except ClientError as e:
            if e.response["Error"]["Code"] == "ResourceNotFound":
                print("Deleted:", fg_name)
                return
            raise
        print("Status:", status)
        time.sleep(10)