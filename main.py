import pandas as pd


def main():
    df = pd.read_csv("leads.csv")
    print("Leads loaded successfully.")
    print(df)


if __name__ == "__main__":
    main()