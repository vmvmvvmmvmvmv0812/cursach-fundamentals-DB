import psycopg2
from typing import List, Tuple, Any, Optional

class DBManager:

    def __init__(self, dbname: str, user: str, password: str, host: str = "localhost", port: str = "5432"):
        self.conn = psycopg2.connect(
            dbname=dbname,
            user=user,
            password=password,
            host=host,
            port=port
        )
        self.cur = self.conn.cursor()

    def close(self):
        self.cur.close()
        self.conn.close()

    def execute_schema(self, schema_path: str):
        with open(schema_path, 'r', encoding='utf-8') as file:
            self.cur.execute(file.read())
        self.conn.commit()

    def insert_country(self, name: str, bbox: List[float]) -> int:
        query = '''
            INSERT INTO countries (name, lat_min, lat_max, lon_min, lon_max)
            VALUES (%s, %s, %s, %s, %s)
            ON CONFLICT (name) DO UPDATE SET name = EXCLUDED.name
            RETURNING id;
        '''
        self.cur.execute(query, (name, bbox[0], bbox[1], bbox[2], bbox[3]))
        self.conn.commit()
        return self.cur.fetchone()[0]

    def insert_aeroplanes(self, country_id: int, aeroplanes: List[List[Any]]):
        query = '''
            INSERT INTO aeroplanes (
                country_id, icao24, callsign, origin_country, time_position, 
                last_contact, longitude, latitude, baro_altitude, on_ground, 
                velocity, true_track, vertical_rate, sensors, geo_altitude, 
                squawk, spi, position_source
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s);
        '''
        for plane in aeroplanes:
            plane_data = plane[:18] 
            self.cur.execute(query, [country_id] + plane_data)
        self.conn.commit()

    def get_countries_and_aeroplanes_count(self) -> List[Tuple[str, int]]:
        query = '''
            SELECT c.name, COUNT(a.id)
            FROM countries c
            LEFT JOIN aeroplanes a ON c.id = a.country_id
            GROUP BY c.name
            ORDER BY COUNT(a.id) DESC;
        '''
        self.cur.execute(query)
        return self.cur.fetchall()

    def get_all_aeroplanes(self) -> List[Tuple]:
        query = "SELECT * FROM aeroplanes;"
        self.cur.execute(query)
        return self.cur.fetchall()

    def get_avg_speed(self) -> Optional[float]:
        query = "SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL;"
        self.cur.execute(query)
        result = self.cur.fetchone()[0]
        return result

    def get_aeroplanes_with_higher_speed(self) -> List[Tuple]:
        query = '''
            SELECT * FROM aeroplanes
            WHERE velocity > (SELECT AVG(velocity) FROM aeroplanes WHERE velocity IS NOT NULL);
        '''
        self.cur.execute(query)
        return self.cur.fetchall()

    def get_aeroplanes_with_keyword(self, keyword: str) -> List[Tuple]:
        query = "SELECT * FROM aeroplanes WHERE callsign ILIKE %s;"
        self.cur.execute(query, (f"%{keyword}%",))
        return self.cur.fetchall()
