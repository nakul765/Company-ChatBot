
import pandas as pd
import re

from ingestion.load_data import load_employee_data


def clean_employee_data(df):

    print("\nStarting data preprocessing...")

    # 1. Standardize column names
    df.columns = [
        re.sub(
            r"_+",
            "_",
            re.sub(r"[^a-zA-Z0-9]+", "_", col.strip().lower())
        ).strip("_")
        for col in df.columns
    ]

    # 2. Remove completely empty rows
    df = df.dropna(how="all")

    # 3. Remove duplicate records
    df = df.drop_duplicates()

    # 4. Remove extra whitespace from text
    df = df.map(
        lambda value: value.strip()
        if isinstance(value, str)
        else value
    )

    # 5. Convert empty strings into missing values
    df = df.replace(r"^\s*$", pd.NA, regex=True)

    print("Data cleaning completed!")

    return df


def main():

    df = load_employee_data()

    print("\nOriginal dataset shape:", df.shape)

    print("\nOriginal columns:")
    print(df.columns.tolist())

    print("\nMissing values:")
    print(df.isnull().sum())

    cleaned_df = clean_employee_data(df)

    print("\nCleaned dataset shape:", cleaned_df.shape)

    print("\nCleaned dataset preview:")
    print(cleaned_df.head())

    print("\nFinal missing values:")
    print(cleaned_df.isnull().sum())

    cleaned_df.to_csv(
        "data/Employee_cleaned.csv",
        index=False
    )

    print("\nCleaned dataset saved successfully!")


if __name__ == "__main__":
    main()
