from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import datetime

app = Flask(__name__)
# Настройка базы данных SQLite
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///news.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)
CORS(app) # Разрешаем запросы с клиентской части

# --- МОДЕЛИ БАЗЫ ДАННЫХ ---
class Category(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50), nullable=False)
    news = db.relationship('News', backref='category', lazy=True)

class News(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    content = db.Column(db.Text, nullable=False)
    date = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    category_id = db.Column(db.Integer, db.ForeignKey('category.id'), nullable=False)

# --- API МАРШРУТЫ (CRUD) ---
@app.route('/api/categories', methods=['GET'])
def get_categories():
    categories = Category.query.all()
    return jsonify([{'id': c.id, 'name': c.name} for c in categories])

@app.route('/api/news', methods=['GET'])
def get_news():
    news = News.query.order_by(News.date.desc()).all()
    result = []
    for item in news:
        result.append({
            'id': item.id,
            'title': item.title,
            'content': item.content,
            'date': item.date.strftime('%d.%m.%Y %H:%M'),
            'category': item.category.name
        })
    return jsonify(result)

@app.route('/api/news/<int:id>', methods=['GET'])
def get_single_news(id):
    item = News.query.get_or_404(id)
    return jsonify({
        'id': item.id,
        'title': item.title,
        'content': item.content,
        'date': item.date.strftime('%d.%m.%Y %H:%M'),
        'category_id': item.category_id,
        'category': item.category.name
    })

@app.route('/api/news', methods=['POST'])
def add_news():
    data = request.get_json()
    if not data or not data.get('title') or not data.get('content') or not data.get('category_id'):
        return jsonify({'error': 'Не все поля заполнены'}), 400
    
    new_news = News(
        title=data['title'],
        content=data['content'],
        category_id=data['category_id']
    )
    db.session.add(new_news)
    db.session.commit()
    return jsonify({'message': 'Новость успешно добавлена'}), 201

# --- ИНИЦИАЛИЗАЦИЯ БАЗЫ ДАННЫХ И ТЕСТОВЫХ ДАННЫХ ---
def init_db():
    with app.app_context():
        db.create_all()
        # Если база пустая, добавляем тестовые данные
        if not Category.query.first():
            cat1 = Category(name='Происшествия')
            cat2 = Category(name='Городская жизнь')
            cat3 = Category(name='Технологии')
            cat4 = Category(name='Спорт')
            db.session.add_all([cat1, cat2, cat3, cat4])
            db.session.commit()

            news_data = [
                # Новости Партизанска
                {"title": "Авария на электросетях в Партизанске: без света остались несколько улиц", 
                 "content": "Вчера вечером в Партизанске произошла крупная коммунальная авария. Из-за обрыва линии электропередач без электричества остались жители нескольких центральных улиц. Специалисты аварийных бригад работали всю ночь. На данный момент подача ресурса полностью восстановлена, ведется проверка причин инцидента.", 
                 "cat": 1, "date": datetime.datetime(2024, 12, 3, 21, 30)},
                
                {"title": "В Партизанске приступили к ямочному ремонту дорог", 
                 "content": "Администрация города сообщила о начале планового ремонта дорожного покрытия. В первую очередь работы пройдут на участках с наиболее интенсивным движением. Автомобилистов просят учитывать временные неудобства и выбирать объездные маршруты.", 
                 "cat": 2, "date": datetime.datetime(2024, 12, 4, 10, 15)},
                 
                {"title": "Сильный ветер обрушил дерево на припаркованный автомобиль", 
                 "content": "В результате резкого ухудшения погоды в Партизанске пострадал легковой автомобиль. Из-за сильных порывов ветра на машину упало старое дерево. К счастью, никто из людей не пострадал. На месте работают сотрудники МЧС и коммунальных служб.", 
                 "cat": 1, "date": datetime.datetime(2024, 12, 2, 14, 0)},
                
                # Рандомные новости
                {"title": "Ученые создали новый алгоритм искусственного интеллекта", 
                 "content": "Международная группа исследователей представила новый алгоритм машинного обучения, который позволяет ИИ решать сложные логические задачи в два раза быстрее предыдущих моделей. Ожидается, что технология найдет применение в медицине и робототехнике.", 
                 "cat": 3, "date": datetime.datetime(2024, 12, 4, 9, 0)},
                 
                {"title": "Сборная России завоевала золото на международном турнире по фигурному катанию", 
                 "content": "Наши спортсмены показали блестящий результат в парном катании, обойдя сильнейших соперников из Китая и Канады. Победители отметили, что посвящают эту победу своим тренерам и болельщикам.", 
                 "cat": 4, "date": datetime.datetime(2024, 12, 1, 19, 45)},
                 
                {"title": "В Приморье открылась выставка современного искусства", 
                 "content": "Жители и гости края могут посетить уникальную экспозицию, где представлены работы молодых художников. Выставка продлится до конца месяца, вход для студентов и школьников свободный.", 
                 "cat": 2, "date": datetime.datetime(2024, 12, 3, 12, 0)},
                 
                {"title": "Ученые обнаружили новую экзопланету, похожую на Землю", 
                 "content": "Астрономы сделали сенсационное открытие. На расстоянии 40 световых лет от нас найдена планета с условиями, потенциально пригодными для жизни. Сейчас телескопы направлены на изучение её атмосферы.", 
                 "cat": 3, "date": datetime.datetime(2024, 11, 30, 8, 30)},
                 
                {"title": "Новый спортивный комплекс откроют в следующем году", 
                 "content": "В регионе завершается строительство масштабного физкультурно-оздоровительного комплекса. В нем будут бассейн, ледовая арена и тренажерные залы. Открытие запланировано на весну.", 
                 "cat": 4, "date": datetime.datetime(2024, 12, 2, 16, 20)},
                 
                {"title": "Квантовый компьютер установил новый рекорд вычислений", 
                 "content": "Инженерам удалось провести вычисления, на которые обычному суперкомпьютеру потребовались бы тысячи лет, всего за несколько минут. Это открывает новые горизонты в криптографии и разработке новых лекарств.", 
                 "cat": 3, "date": datetime.datetime(2024, 11, 28, 11, 0)},
                 
                {"title": "В Партизанске прошёл городской фестиваль уличной еды", 
                 "content": "На выходных центральная площадь города превратилась в большую гастрономическую площадку. Местные кафе и рестораны представили свои лучшие блюда. Гости фестиваля также насладились выступлениями местных музыкальных групп.", 
                 "cat": 2, "date": datetime.datetime(2024, 12, 1, 15, 0)},
                 
                {"title": "Синоптики предупреждают о гололеде на дорогах Приморья", 
                 "content": "В ближайшие дни в регионе ожидается резкое понижение температуры и осадки в виде мокрого снега. Водителей просят быть предельно внимательными и сменить летнюю резину на зимнюю.", 
                 "cat": 1, "date": datetime.datetime(2024, 12, 4, 7, 0)},
                 
                {"title": "Новая платформа для онлайн-обучения запущена в России", 
                 "content": "Отечественные разработчики представили платформу, которая использует нейросети для персонального подбора учебных материалов. Студенты смогут бесплатно опробовать сервис в течение месяца.", 
                 "cat": 3, "date": datetime.datetime(2024, 11, 29, 13, 0)}
            ]

            for item in news_data:
                news_item = News(
                    title=item['title'],
                    content=item['content'],
                    category_id=item['cat'],
                    date=item['date']
                )
                db.session.add(news_item)
            db.session.commit()
            print("База данных создана и заполнена реалистичными новостями!")

if __name__ == '__main__':
    init_db()
    app.run(debug=True)