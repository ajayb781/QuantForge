from src.ingestion.service import sync_stock_data


TRAINING_STOCKS = {
    "SBIN.NS": "State Bank of India",
    "HDFCBANK.NS": "HDFC Bank",
    "ICICIBANK.NS": "ICICI Bank",
    "AXISBANK.NS": "Axis Bank",
    "TCS.NS": "Tata Consultancy Services",
    "INFY.NS": "Infosys",
    "MARUTI.NS": "Maruti Suzuki",
    "M&M.NS": "Mahindra & Mahindra",
    "ITC.NS": "ITC Limited",
    "HINDUNILVR.NS": "Hindustan Unilever",
    "RELIANCE.NS": "Reliance Industries",
    "POWERGRID.NS": "Power Grid Corporation",
    "SUNPHARMA.NS": "Sun Pharma",
    "DRREDDY.NS": "Dr Reddy's Laboratories",
    "TATASTEEL.NS": "Tata Steel",
    "HINDALCO.NS": "Hindalco Industries"
}


def bulk_sync():

    successful = []
    failed = []

    for index, (symbol, name) in enumerate(
        TRAINING_STOCKS.items(), start=1
    ):

        print(f"\n[{index}/{len(TRAINING_STOCKS)}] {symbol}")

        try:

            result = sync_stock_data(
            symbol=symbol,
            company_name=name,
            force_refresh=True,
            period="10y"
        )

            successful.append(symbol)

            print("Source:", result["source"])
            print("Candles:", result["total_candles"])

        except Exception as error:

            failed.append(symbol)
            print("FAILED:", error)

    print("\nBulk ingestion completed!")

    print("Successful:", len(successful))
    print("Failed:", len(failed))
    print("Failed symbols:", failed)


if __name__ == "__main__":
    bulk_sync()