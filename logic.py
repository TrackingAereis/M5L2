import sqlite3
import matplotlib
import requests
from datetime import datetime, timedelta, timezone
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import cartopy.crs as ccrs
import cartopy.feature as cfeature

class DB_Map():
    def __init__(self, database):
        self.database = database

    def create_user_table(self):
        conn = sqlite3.connect(self.database)
        with conn:
            conn.execute('''CREATE TABLE IF NOT EXISTS users_cities (
                                user_id INTEGER,
                                city_id TEXT,
                                FOREIGN KEY(city_id) REFERENCES cities(id)
                            )''')
            conn.commit()

    # Fitur Baru: Memilih kota berdasarkan negara dan/atau populasi
    def select_cities_by_params(self, country=None, min_population=0):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            query = "SELECT city FROM cities WHERE population >= ?"
            params = [min_population]
            
            if country:
                query += " AND country = ?"
                params.append(country)
            
            cursor.execute(query, tuple(params))
            return [row[0] for row in cursor.fetchall()]

    def get_coordinates(self, city_name):
        conn = sqlite3.connect(self.database)
        with conn:
            cursor = conn.cursor()
            cursor.execute('SELECT lat, lng FROM cities WHERE city = ?', (city_name,))
            return cursor.fetchone()

    # Fitur Baru: Peta dengan warna benua dan lautan
    def create_graph(self, path, cities, marker_color='red'):
        plt.figure(figsize=(10, 5))
        ax = plt.axes(projection=ccrs.PlateCarree())
        
        # Mewarnai elemen geografis
        ax.add_feature(cfeature.OCEAN, facecolor='azure')
        ax.add_feature(cfeature.LAND, facecolor='ivory', edgecolor='gray')
        ax.add_feature(cfeature.BORDERS, linestyle=':', edgecolor='darkgray')
        ax.add_feature(cfeature.COASTLINE)

        for city in cities:
            coords = self.get_coordinates(city)
            if coords:
                lat, lng = coords
                plt.plot([lng], [lat], color=marker_color, marker='o', markersize=5, transform=ccrs.Geodetic())
                plt.text(lng + 1, lat + 1, city, fontsize=8, transform=ccrs.Geodetic())

        plt.savefig(path)
        plt.close()

    # Fitur Baru: Mendapatkan cuaca DAN waktu lokal
    def get_city_info(self, city_name):
        API_KEY = "f99c8a051af991021bcd114300531333"
        clean_name = city_name.strip().title().replace(" City", "")
        url = f"http://api.openweathermap.org/data/2.5/weather?q={clean_name}&appid={API_KEY}&units=metric"

        response = requests.get(url).json()
        if response.get("cod") == 200:
            temp = response['main']['temp']
            weather = response['weather'][0]['description']
            
            # Menghitung waktu lokal berdasarkan timezone offset dari API
            offset_seconds = response['timezone'] 
            local_time = datetime.now(timezone.utc) + timedelta(seconds=offset_seconds)
            time_str = local_time.strftime("%H:%M")
            
            return f"🌡️ Suhu: {temp}°C\n☁️ Kondisi: {weather}\n⏰ Waktu Lokal: {time_str}"
        return "Info kota tidak ditemukan."