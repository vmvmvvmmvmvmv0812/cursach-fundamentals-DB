from api_client import APIClient
from db import DBManager


DB_CONFIG = {
    "dbname": "north",
    "user": "postgres",
    "password": "venom3172",
    "host": "localhost",
    "port": "5432"
}

COUNTRIES = ["Germany", "France", "Spain", "Italy", "United Kingdom"]

def main():
    print("Подключение к БД и создание таблиц...")
    db = DBManager(**DB_CONFIG)
    db.execute_schema("schema.sql")

    for country in COUNTRIES:
        print(f"Обработка страны: {country}...")
        
        bbox = APIClient.get_country_bounding_box(country)
        if not bbox:
            continue
        
        country_id = db.insert_country(country, bbox)
        planes = APIClient.get_aeroplanes_in_area(bbox[0], bbox[1], bbox[2], bbox[3])
        
        if planes:
            db.insert_aeroplanes(country_id, planes)
            print(f"  Загружено самолетов: {len(planes)}")
        else:
            print("  Самолетов не найдено.")

    print("\n--- Страны и количество самолетов ---")
    for row in db.get_countries_and_aeroplanes_count():
        print(f"{row[0]}: {row[1]}")

    print(f"\n--- Средняя скорость ---")
    avg = db.get_avg_speed()
    print(f"{avg:.2f} м/с" if avg else "Нет данных")

    print("\n--- Самолеты со скоростью выше средней (первые 5) ---")
    fast_planes = db.get_aeroplanes_with_higher_speed()
    for plane in fast_planes[:5]:
        print(f"Позывной: {plane[2]}, Скорость: {plane[10]}")

    print("\n--- Самолеты с ключевым словом 'ACA' ---")
    keyword_planes = db.get_aeroplanes_with_keyword("ACA")
    for plane in keyword_planes:
        print(f"Позывной: {plane[2]}, Страна: {plane[3]}")

    db.close()
    print("\nГотово!")

if __name__ == "__main__":
    main()
