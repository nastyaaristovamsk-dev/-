#pip install pyTelegramBotAPI
import sqlite3
import telebot
import random

bot = telebot.TeleBot("8347135988:AAGerTaaQT9scbseq01u7RwCYRQd6UBjfoQ")
conn = sqlite3.connect("victorina.db", check_same_thread=False)
cursor = conn.cursor()

def random1(max_num):    
    send_questions = []
    count = 0
    while count != max_num:
        a = random.randint(1, max_num)
        if a not in send_questions:
            count += 1
            send_questions.append(a)
    return send_questions

bot.set_my_commands([ 
    telebot.types.BotCommand('start', 'Старт'),
    telebot.types.BotCommand('help', 'Помощь'),
    telebot.types.BotCommand('quiz', 'Выбрать викторину'),
    telebot.types.BotCommand('rules', 'Правила')
    ]
)

def answer_message():
    keyboard = telebot.types.InlineKeyboardMarkup()
    ans1= telebot.types.InlineKeyboardButton(text="A", callback_data='ans_A')
    ans2 = telebot.types.InlineKeyboardButton(text="B", callback_data='ans_B')
    ans3= telebot.types.InlineKeyboardButton(text="C", callback_data='ans_C')
    keyboard.add(ans1)  
    keyboard.add(ans2)  
    keyboard.add(ans3)
    return keyboard
   
@bot.message_handler(commands = ['start'])
def start_message(message):
    bot.send_message(message.chat.id, "✨Здравствуйте, рады приветствовать вас в нашем телеграмм боте!✨\n"
                                      "Выберите одну из викторин:\n"
                                      "1. География\n"
                                      "2. История\n"
                                      "3. Биология\n"
                                      "4. Обществознание\n"
                                      "\n"
                                      "Удачи в викторине")

@bot.message_handler(commands = ['rules'])
def rules_message(message):
    bot.send_message(message.chat.id, "Правила:\n"
                                      "Вы можете выбрать одну из четырех викторин по темам:\n"
                                      "\n"
                                      "1. География\n"
                                      "2. История\n"
                                      "3. Биология\n"
                                      "4. Обществознание\n"
                                      "\n"
                                      "В каждой викторине по 10 вопросов и по 3 варианта ответов.\n"
                                      "\n"
                                      "В конце викторины вы сможете узнать количество баллов, кoторое вы получили")
@bot.message_handler(commands = ['help'])
def help_message(message):
    bot.send_message(message.chat.id, "Правила использования:\n"
                                      "1. Напишите /quiz и выбирайте одну из представленных вам викторин\n"
                                      "2. После того, как был задан вопрос и представлены варианты ответа, выбирайте число от 1 до 3, в зависимости от выбора варианта ответа\n"
                                      "3. В конце викторины вам выводиться количетво баллов, которые вы получили за всю викторину\n")

@bot.message_handler(commands = ['quiz'])
def startt_message(message):
    keyboard = telebot.types.InlineKeyboardMarkup()
    vic1= telebot.types.InlineKeyboardButton(text="География", callback_data='Geography')
    vic2 = telebot.types.InlineKeyboardButton(text="История", callback_data='History')
    vic3= telebot.types.InlineKeyboardButton(text="Обществознание", callback_data='Social_studies')
    vic4 = telebot.types.InlineKeyboardButton(text="Биология", callback_data='Biology')
    keyboard.add(vic1)  
    keyboard.add(vic2)  
    keyboard.add(vic3)  
    keyboard.add(vic4)  
    bot.send_message(message.chat.id,"Выберите одну из предложенных викторин",reply_markup=keyboard)
   
user_data = {} 

def quiz(call, table_name):
    user_id = call.message.chat.id
    user_data[user_id] = {
            'table': table_name,
            'sum_cout': 0,
            'sum_ids': 0,
            'index_question': [],
            'index': 0,
            'answer': None,
            'chat_id': user_id
        }     
    cursor.execute(f"SELECT COUNT(*) FROM {table_name}")
    all_ids = cursor.fetchone()[0] #количество индексов
    user_data[user_id]['index_question'] = random1(all_ids) #список от 1 до 10 в рандомном порядке
    user_data[user_id]['index'] = user_data[user_id]['index_question'][0]
    send_question(user_id)
    
def send_question(user_id):
    user = user_data.get(user_id)
    cursor.execute(f"SELECT question FROM {user['table']} WHERE id = {user['index']}")
    question = cursor.fetchone()[0]
    cursor.execute(f"SELECT options FROM {user['table']} WHERE id = {user['index']}")
    options = cursor.fetchone()[0]
    cursor.execute(f"SELECT answer FROM {user['table']} WHERE id = {user['index']}")
    user_data[user_id]['answer'] = cursor.fetchone()[0]    
    keyboard = answer_message()
    bot.send_message(user_id, f"{question}\n\n{options}\n\nВыберите ответ:", reply_markup=keyboard)
    
    
@bot.callback_query_handler(func=lambda call: call.data.startswith('ans_'))
def check_answer(call):
    user_id = call.message.chat.id
    user = user_data.get(user_id)    
    correct_letter = user['answer']
    parts = call.data.split('_') # к примеру, ans_A, делит на ans и A
    letter = parts[1] 
    if letter == correct_letter:
        bot.send_message(user_id, 'Правильно!')
        user['sum_cout'] += 1
    else:
        bot.send_message(user_id, 'Неправильно')
    user['sum_ids'] += 1
    if user['sum_ids'] < 10:
        user['index'] = user['index_question'][user['sum_ids']]
        send_question(user_id)
    else:
        bot.send_message(user_id, f"Викторина закончена\nВаши баллы:{user['sum_cout']}\nСпасибо, что приняли участие")
    
    
    
        
@bot.callback_query_handler(func=lambda call: call.data == 'Geography')
def geography_quiz(call):
    quiz(call, 'Geography')

@bot.callback_query_handler(func=lambda call: call.data == 'History')
def history_quiz(call):
    quiz(call, 'History')


@bot.callback_query_handler(func=lambda call: call.data == 'Social_studies')
def social_quiz(call):
    quiz(call, 'Social_science')

    
@bot.callback_query_handler(func=lambda call: call.data == 'Biology')
def biology_quiz(call):
    quiz(call, 'Biology')

bot.infinity_polling()



