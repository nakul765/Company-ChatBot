
import pandas as pd
from pathlib import Path


def load_employee_data():

    file_path = Path("data/Employee.csv")

    if not file_path.exists():
        raise FileNotFoundError(
            f"Employee dataset not found: {file_path}"
        )

    df = pd.read_csv(file_path, encoding="utf-8-sig")

    print("\nEmployee dataset loaded successfully!")

    return df
