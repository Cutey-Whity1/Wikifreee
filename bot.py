import telebot
from main import wikifree, logging
from config import TOKEN

# Инициализация бота
bot = telebot.TeleBot(TOKEN)
wiki = wikifree()

@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Привет! Я Wikipedia бот. Просто напиши мне любой запрос, и я найду информацию о нем!")

@bot.message_handler(func=lambda message: True)
def search_wikipedia(message):
    try:
        chat_id = message.chat.id
        query = message.text
        
        # Показываем что бот печатает
        bot.send_chat_action(chat_id, 'typing')
        
        # Получаем информацию из Википедии
        page_data, search_results = wiki.import_info(query)
        
        if page_data:
            formatted_text = wiki.write_page(page_data)
            
            # Отправляем результат
            bot.send_message(chat_id, formatted_text)
            
            # Логируем
            search_count = len(search_results) if search_results else 0
            pages = page_data['query']['pages']
            page_id = list(pages.keys())[0] if pages else None
            wiki.log_info(query, search_count, page_id, formatted_text)
            
        else:
            bot.send_message(chat_id, "❌ К сожалению, я не смог найти информацию по вашему запросу.")
            
    except Exception as e:
        bot.send_message(message.chat.id, "❌ Произошла ошибка при поиске информации.")
        logging.error(f"Ошибка в боте: {e}")

if __name__ == "__main__":
    print("Бот запущен...")
    bot.polling()