import yfinance as yf


def search_stocks(query: str):

    search = yf.Search(
        query,
        max_results=20,
        news_count=0
    )

    results = []

    for quote in search.quotes:

        symbol = quote.get("symbol", "")

        if not symbol.endswith(".NS"):
            continue

        if quote.get("quoteType") != "EQUITY":
            continue

        results.append({
            "symbol": symbol,
            "company_name": (
                quote.get("longname")
                or quote.get("shortname")
                or symbol
            ),
            "exchange": "NSE"
        })

    return results