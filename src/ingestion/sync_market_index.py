from src.ingestion.service import sync_stock_data


if __name__ == "__main__":

    result = sync_stock_data(
        symbol="^NSEI",
        company_name="Nifty 50 Index",
        force_refresh=True,
        period="10y"
    )

    print(result)