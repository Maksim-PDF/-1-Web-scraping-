import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

session = requests.Session()

url = 'https://rp5.ru/%D0%94%D0%BD%D0%B5%D0%B2%D0%BD%D0%B8%D0%BA_%D0%BF%D0%BE%D0%B3%D0%BE%D0%B4%D1%8B_%D0%B2_%D0%9C%D0%BE%D1%81%D0%BA%D0%B2%D0%B5_(%D0%92%D0%94%D0%9D%D0%A5)'

headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': url
}

months_map = {
    1: "Январь", 2: "Февраль", 3: "Март", 4: "Апрель",
    5: "Май", 6: "Июнь", 7: "Июль", 8: "Август",
    9: "Сентябрь", 10: "Октябрь", 11: "Ноябрь", 12: "Декабрь"
}

year_map = {
    1: "2005", 2: "2006", 3: "2007", 4: "2008", 5: "2009", 6: "2010", 7: "2011", 8: "2012", 9: "2013", 10: "2014", 11: "2015", 12: "2016", 13: "2017", 14: "2018", 15: "2019", 16: "2020", 17: "2021", 18: "2022", 19: "2023", 20: "2024", 21: "2025"
}

weather_data = []

start_year = 2005
start_month = 2
end_year = 2025
end_month = 12

try:
    session.get(url, headers=headers, timeout=10)
except Exception as e:
    print(f"Ошибка начального подключения: {e}")

for year in range(start_year, end_year + 1):
    m_start = 1
    m_end = 12
    if year == start_year:
        m_start = start_month
    if year == end_year:
        m_end = end_month

    for month in range(m_start, m_end + 1):
        month_str = f"{month:02d}"
        
        print(f"Запрос: {months_map[month]} {year}")
        
        payload = {
            'id': '27612',      
            'ed1': month_str,     
            'ed2': str(year),     
            'lang': 'ru',
            'time_zone_add': '3'
        }
        
        try:
            response = session.post(url, data=payload, headers=headers, timeout=10)
            
            if response.status_code != 200:
                print(f" Ошибка сервера: {response.status_code}")
                time.sleep(1)
                continue

            soup = BeautifulSoup(response.text, "lxml")
            
            # Ищем таблицу
            diary_table = soup.find('table', id='diaryTable')
            
            if not diary_table:
                print(f"Таблица не найдена")

                continue

            rows = diary_table.find_all('tr')
            
            first_row_date = rows[0].find('td', class_='td_bot') if rows else None
            if first_row_date and months_map[month] not in first_row_date.text:
                 continue

            data_found_in_month = False

            for row in rows:
                date_tag = row.find('td', class_='td_bot')
                
                if date_tag:
                    data_found_in_month = True
                    day_str = date_tag.get_text(strip=True)
                    month_name = months_map[month]
                    full_date_str = f"{day_str}"
                    
                    morning_cells = row.find_all('td', class_="td_bl_w")
                    m_temp, m_pres, m_wind = "Нет данных", "Нет данных", "Нет данных"
                    #Температура день
                    if len(morning_cells) >= 5: 
                        t_div = morning_cells[0].find('div', class_='t_0')
                        if t_div: m_temp = t_div.text
                        #Давление день
                        p_div = morning_cells[1].find('div', class_='p_0')
                        if p_div: m_pres = p_div.text
                        #Ветер день
                        w_div = morning_cells[4].find('div', class_='wv_0')
                        if w_div: 
                            m_wind = w_div.get_text(separator=" ", strip=True)

                    evening_cells = row.find_all('td', class_="td_bl_gr")
                    e_temp, e_pres, e_wind = "Нет данных", "Нет данных", "Нет данных"
                    #Температура ночь
                    if len(evening_cells) >= 5:
                        t_div = evening_cells[0].find('div', class_='t_0')
                        if t_div: e_temp = t_div.text
                        #Температура ночь
                        p_div = evening_cells[1].find('div', class_='p_0')
                        if p_div: e_pres = p_div.text
                        #Температура ночь
                        w_div = evening_cells[4].find('div', class_='wv_0')
                        if w_div: 
                            e_wind = w_div.get_text(separator=" ", strip=True)

                    weather_data.append({
                        'Год': year,
                        'Дата': full_date_str,
                        'Темп день': m_temp,
                        'Давл день': m_pres,
                        'Ветер день': m_wind,
                        'Темп вечер': e_temp,
                        'Давл вечер': e_pres,
                        'Ветер вечер': e_wind,
                    })
            
            if not data_found_in_month:
                print(f"Пустая таблица данных.")

        except Exception as e:
            print(f"Ошибка при обработке {year}-{month_str}: {e}")
        
        # Пауза
        time.sleep(0.5)

print("Сбор данных завершен")

df = pd.DataFrame(weather_data)

file_name = 'weather_full_2005_2025.csv'

df.to_csv(file_name, index=False, encoding='utf-8-sig')
