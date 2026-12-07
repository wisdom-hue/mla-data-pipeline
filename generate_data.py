import numpy as np, pandas as pd
rng = np.random.default_rng(42)
n = 1000
customers = pd.DataFrame({
    "customer_id": range(1, n + 1),
    "age": rng.integers(18, 80, n).astype(float),
    "region": rng.choice(["north", "south", "east", None], n),
    "income": rng.normal(35000, 12000, n).round(2),
})
customers.loc[rng.choice(n, 50), "age"] = np.nan
customers = pd.concat([customers, customers.sample(20, random_state=1)])  # duplicates
orders = pd.DataFrame({
    "customer_id": rng.integers(1, n + 50, 3000),  # some ids don't exist
    "amount": rng.exponential(80, 3000).round(2),
    "churned": rng.choice([0, 1], 3000, p=[0.8, 0.2]),
})
customers.to_csv("customers.csv", index=False)
orders.to_csv("orders.csv", index=False)

