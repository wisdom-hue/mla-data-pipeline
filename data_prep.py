import pandas as pd


def clean_customers(df: pd.DataFrame) -> pd.DataFrame:
    deduped = df.drop_duplicates()
    median_age = deduped["age"].median()
    deduped["age"] = deduped["age"].fillna(median_age)
    deduped["region"] = deduped["region"].fillna("unknown")
    assert deduped.isna().sum().sum() == 0, "nulls remain after cleaning"
    return deduped


def merge_orders(orders: pd.DataFrame, customers: pd.DataFrame) -> pd.DataFrame:
    return orders.merge(customers, on="customer_id", how="left",
                        indicator=True, validate="many_to_one")
    
    
    
    