
from database.employee_db import load_employee_records


def main():

    df = load_employee_records()

    print("\nACTUAL DATABASE COLUMNS")
    print("=" * 50)

    for column in df.columns:
        print(repr(column))

    print("\nFIRST 3 EMPLOYEE RECORDS")
    print("=" * 50)

    print(df.head(3).to_string(index=False))


if __name__ == "__main__":

    main()
