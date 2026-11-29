
import requests
from bs4 import BeautifulSoup
import sqlite3
from database import initialize_database, save_price_history
from urllib.parse import urlparse

products_urls = [
    "https://books.toscrape.com/catalogue/a-light-in-the-attic_1000/index.html",
    "https://books.toscrape.com/catalogue/tipping-the-velvet_999/index.html",
    "https://books.toscrape.com/catalogue/soumission_998/index.html",
    "https://books.toscrape.com/catalogue/sharp-objects_997/index.html",
    "https://books.toscrape.com/catalogue/sapiens-a-brief-history-of-humankind_996/index.html",
    "https://books.toscrape.com/catalogue/the-requiem-red_995/index.html",
    "https://books.toscrape.com/catalogue/the-dirty-little-secrets-of-getting-your-dream-job_994/index.html",
    "https://books.toscrape.com/catalogue/the-coming-woman-a-novel-based-on-the-life-of-the-infamous-feminist-victoria-woodhull_993/index.html",
    "https://books.toscrape.com/catalogue/the-boys-in-the-boat-nine-americans-and-their-epic-quest-for-gold-at-the-1936-berlin-olympics_992/index.html",
    "https://books.toscrape.com/catalogue/the-black-maria_991/index.html",
    "https://books.toscrape.com/catalogue/shakespeares-sonnets_989/index.html"
]

rating = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5
}


def scrape_product(url):
    if not url:
        print("Url cannot be empty")
        return None

    parsed_url = urlparse(url)

    if parsed_url.scheme not in ("http", "https") or not parsed_url.netloc:
        print("Invalid Url", url)
        return None

    try:
        result = requests.get(url, timeout=30)
        result.raise_for_status()
        response = result.text

    except requests.exceptions.Timeout:
        print("Request timeout:", url)
        return None

    except requests.exceptions.HTTPError as error:
        print("Facing Error:", error)
        return None

    except requests.exceptions.RequestException as error:
        print("Request Exception:", error)
        return None

    data = BeautifulSoup(response, "html.parser")

    # Finding the heading
    heading_element = data.find("h1")

    if heading_element:
        heading = heading_element.get_text(strip=True)

        if not heading:
            print("Heading has no name", url)
            return None
    else:
        print("Product heading not found", url)
        return None

    # Finding the price
    price_element = data.find("p", class_="price_color")

    if price_element:
        raw_price = price_element.get_text(strip=True)

        try:
            price = float(
                raw_price.replace("Â£", "£").replace("£", "")
            )

            if price <= 0:
                print("Price is invalid")
                return None

        except ValueError:
            print("Invalid Price", raw_price, url)
            return None

    else:
        print("Price is not found", url)
        return None

    # Finding availability
    Instock_Availability = data.find(
        "p", class_="instock availability"
    )

    Out_of_Stock_Availability = data.find(
        "p", class_="out-of-stock availability"
    )

    if Instock_Availability:
        Availability_check = Instock_Availability.get_text(strip=True)

        try:
            stock_count = int(
                Availability_check.split()[2].replace("(", "")
            )

        except (ValueError, IndexError):
            print("Invalid stock count:", url)
            return None

        if stock_count < 0:
            print("Invalid stock count. It cannot be negative:", url)
            return None

        if stock_count == 0:
            print("In Stock product cannot have zero stock:", url)
            return None

        Availability = " ".join(
            Availability_check.split()[:2]
        ).title()

        if Availability != "In Stock":
            print("Invalid availability status:", url)
            return None

    elif Out_of_Stock_Availability:
        Availability = "Out of Stock"
        stock_count = 0

    else:
        print("Availability does not exist")
        return None

    # Finding rating
    Rating_Elem = data.find("p", class_="star-rating")

    if Rating_Elem:
        Finding_rating_value = Rating_Elem.get("class", [])

        if len(Finding_rating_value) < 2:
            print("Rating class is incomplete", url)
            return None

        rating_name = Finding_rating_value[1]

        if rating_name in rating:
            rating_converted = rating[rating_name]
        else:
            print("Invalid rating")
            return None

    else:
        print("Rating value not found", url)
        return None

    product_data = {
        "Name": heading,
        "Url": url,
        "Price": price,
        "Availability": Availability,
        "Rating": rating_converted,
        "Stock_Count": stock_count
    }

    return product_data


def insert_products(allProducts):
    connection = sqlite3.connect("books_price_tracker.db")

    for product in allProducts:
        print(product["Name"])
        print(product["Price"])

        connection.execute("""
            INSERT INTO products(
                name, url, current_price, availability, rating, stock_count
            )
            VALUES(?,?,?,?,?,?)
            ON CONFLICT(url) DO UPDATE SET
                name = excluded.name,
                current_price = excluded.current_price,
                availability = excluded.availability,
                rating = excluded.rating,
                stock_count = excluded.stock_count,
                last_updated = CURRENT_TIMESTAMP
        """, (
            product["Name"],
            product["Url"],
            product["Price"],
            product["Availability"],
            product["Rating"],
            product["Stock_Count"]
        ))

    connection.commit()
    connection.close()


def main():
    initialize_database()

    allProducts = []

    for url in products_urls:
        print("Processing", url)

        product_data = scrape_product(url)

        if product_data is not None:
            allProducts.append(product_data)
        else:
            print("Product is not scraped. Skipping:", url)

    if allProducts:
        insert_products(allProducts)
        save_price_history()
    else:
        print("No products were scraped. Database was not updated.")

    print("Total products:", len(allProducts))


if __name__ == "__main__":
    main()
