from config import BUCKET, FG_NAME
from feature_store import delete_feature_group
from s3_utils import delete_prefix

def main():
    delete_feature_group(FG_NAME)
    delete_prefix(BUCKET, "raw/")
    delete_prefix(BUCKET, "curated/")
    
    
if __name__ == "__main__":
    main()
    