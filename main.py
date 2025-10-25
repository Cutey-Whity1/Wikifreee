import requests
import json
import logging
from datetime import datetime
from urllib.parse import quote
import time
from config import AGENT_CARD

class wikifree():   
    def __init__(self) -> None:
        self.base_url = "https://ru.wikipedia.org/w/api.php"
        self.user_query = ""
        self.search_results = None
        self.selected_page = None
        self.log_file = "wiki_log.json"
        
        # Настраиваем сессию с правильными заголовками
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'WikiFree/1.0 (https://t.me/Wikifreee_bot; o45043257@gmail.com)',
            'Accept': 'application/json',
            'Accept-Encoding': 'gzip, deflate'
        })
        
    def connection(self, params):
        """Установка соединения с Wikipedia API"""
        try:
            # Добавляем задержку между запросами
            time.sleep(0.5)
            
            response = self.session.get(self.base_url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except requests.exceptions.HTTPError as e:
            if response.status_code == 403:
                logging.error(f"Доступ запрещен. Возможно, нужна смена User-Agent или IP")
            else:
                logging.error(f"HTTP ошибка: {e}")
            return None
        except requests.exceptions.RequestException as e:
            logging.error(f"Ошибка соединения: {e}")
            return None

    def search(self, query):
        """Поиск страниц по запросу"""
        self.user_query = query
        params = {
            'action': 'query',
            'format': 'json',
            'list': 'search',
            'srsearch': query,
            'srlimit': 5,
            'srprop': 'size|wordcount|snippet'  # Добавляем свойства для лучших результатов
        }
        
        self.search_results = self.connection(params)
        return self.search_results

    def get_page_content(self, page_id):
        """Получение содержимого страницы по ID"""
        params = {
            'action': 'query',
            'format': 'json',
            'prop': 'extracts|info',
            'pageids': page_id,
            'exintro': True,
            'explaintext': True,
            'inprop': 'url'
        }
        
        self.selected_page = self.connection(params)
        return self.selected_page
        
        self.selected_page = self.connection(params)
        return self.selected_page

    def import_info(self, query):
        """Основная функция для получения информации"""
        # Сначала ищем страницы
        search_data = self.search(query)
        if not search_data or 'query' not in search_data:
            return None, "Ничего не найдено"
        
        search_results = search_data['query']['search']
        if not search_results:
            return None, "Ничего не найдено"
        
        # Берем первую найденную страницу
        first_result = search_results[0]
        page_id = first_result['pageid']
        
        # Получаем содержимое страницы
        page_data = self.get_page_content(page_id)
        if not page_data or 'query' not in page_data:
            return None, "Ошибка при получении содержимого страницы"
        
        return page_data, search_results

    def write_page(self, page_data):
        """Компиляция информации в удобный формат"""
        if not page_data or 'query' not in page_data:
            return "Информация не найдена"
        
        pages = page_data['query']['pages']
        page_id = list(pages.keys())[0]
        page = pages[page_id]
        
        result = []
        
        # Заголовок
        result.append(f"📚 {page.get('title', 'Без названия')}")
        result.append("=" * 40)
        
        # Краткое описание
        extract = page.get('extract', '')
        if extract:
            # Обрезаем текст если слишком длинный
            if len(extract) > 1500:
                extract = extract[:1500] + "..."
            result.append(extract)
        else:
            result.append("Описание отсутствует")
        
        # Ссылка на страницу
        result.append("")
        result.append(f"🔗 Полная статья: {page.get('fullurl', '')}")
        
        return "\n".join(result)

    def log_info(self, query, search_count, selected_page_id, compilation_result):
        """Логирование информации в JSON файл"""
        log_entry = {
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'search_results_count': search_count,
            'selected_page_id': selected_page_id,
            'compilation_success': bool(compilation_result),
            'compilation_length': len(compilation_result) if compilation_result else 0
        }
        
        try:
            # Читаем существующие логи
            try:
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    logs = json.load(f)
            except (FileNotFoundError, json.JSONDecodeError):
                logs = []
            
            # Добавляем новую запись
            logs.append(log_entry)
            
            # Сохраняем обратно
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(logs, f, ensure_ascii=False, indent=2)
                
        except Exception as e:
            logging.error(f"Ошибка при логировании: {e}")

