
from database.vector_db import VectorDatabase


def main():

    vector_db = VectorDatabase()

    results = vector_db.get_all_metadata()

    print("\nTotal stored records:")
    print(len(results["metadatas"]))

    print("\nFirst 10 employee metadata records")
    print("=" * 50)

    for index, metadata in enumerate(
        results["metadatas"][:10],
        start=1
    ):

        print(f"\nRecord {index}:")
        print(metadata)


if __name__ == "__main__":

    main()
