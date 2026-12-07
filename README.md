# Лабораторная работа №3
Дисциплина: Введение в backend разработка
Выполнил: Ибрагимов Магомед Абдуллаевич
Группа: ПИЖ-б-о-25-2

Тема: Маршрутизация, параметры пути и query-параметры
**Цель работы**: Освоить различные способы передачи данных через
URL. Научиться строить гибкие маршруты с параметрами пути и queryпараметрами, комбинировать их, обрабатывать вложенные ресурсы и
валидировать входные данные. Понять разницу между req.params, req.query
и req.body.
<br><br>
<img width="743" height="659" alt="image" src="https://github.com/user-attachments/assets/fea7cc0c-f55c-4149-a007-86a20143a8df" />
<br>Рисунок 1 - Базовое задание общее
<br><br>
<img width="928" height="88" alt="image" src="https://github.com/user-attachments/assets/9f670dcb-daff-4c84-be46-ddd4b4f4ff32" />
<br>Рисунок 2 - Базовое задание для 11 варианта
<br><br>
<img width="786" height="580" alt="image" src="https://github.com/user-attachments/assets/850458ab-ea2d-4317-86b9-42326a71bf47" />
<br>Рисунок 3 - Среднее задание общее
<br><br>
<img width="930" height="52" alt="image" src="https://github.com/user-attachments/assets/629e2e2c-0210-4436-9e27-d129a8a06afc" />
<br>Рисунок 4 - Среднее задание для 11 варианта
<br><br>
<img width="676" height="770" alt="image" src="https://github.com/user-attachments/assets/db7c9301-6376-4be6-9675-9a64dc3da4bb" />
<br>Рисунок 5 - Продвинутое задание общее
<br><br>
<img width="938" height="48" alt="image" src="https://github.com/user-attachments/assets/4b2ad39c-ffd6-4501-b9ec-5a57244d27ab" />
<br>Рисунок 6 - Продвинутое задание для 11 варианта
<br><br>
Код:
```
from flask import Flask, request, jsonify
import time, math

app = Flask(__name__)

recipe_preparation_steps = {
    "carbonaro": [
        '1. Вскипятите подсоленную воду и отварите спагетти до состояния аль денте.',
        '2. Нарежьте бекон или грудинку небольшими кусочками и обжарьте на сковороде до румяной корочки.',
        '3. В миске взбейте яичные желтки с тёртым пармезаном и свежемолотым чёрным перцем.',
        '4. Переложите горячие спагетти в сковороду к бекону, снимите с огня и влейте яично-сырную смесь, быстро перемешивая.',
        '5. Добавьте пару ложек воды от варки пасты до получения кремового соуса и сразу подавайте.'
    ],
    'omlette': [
        '1. Разбейте яйца в глубокую миску, добавьте молоко, соль и перец по вкусу.',
        '2. Слегка взбейте смесь вилкой или венчиком до однородности без сильной пены.',
        '3. Разогрейте сковороду со сливочным маслом на среднем огне и вылейте яичную смесь.',
       ' 4. Накройте крышкой и готовьте 3–5 минут до схватывания верха, затем подавайте горячим.'
    ],
    'borscht': [
       ' 1. Сварите мясной бульон и достаньте готовое мясо, чтобы нарезать его на кусочки.',
        '2. Нарежьте картофель, нашинкуйте капусту и отправьте их вариться в кипящий бульон.',
        '3. Натрите свёклу и морковь, нарежьте лук и обжарьте всё на сковороде с томатной пастой.',
        '4. Переложите овощную зажарку и мясо в кастрюлю, посолите и варите ещё 10 минут.',
        '5. Добавьте измельчённый чеснок и лавровый лист, выключите огонь и дайте настояться 15–20 минут.'
    ]
}

class Recipe():
    def __init__(self, id, title, time, difficulty):
        self.id = id
        self.title = title
        self.time = time
        self.difficulty = difficulty
        self.steps = recipe_preparation_steps[self.title]

    def get_info(self):
        return {'id': self.id, 'title': self.title, 'time': self.time, 'difficulty': self.difficulty}

recipes = [Recipe('0', 'carbonaro', '00:20', '2').get_info(), 
           Recipe('1', 'omlette', '00:10', '1').get_info(),
           Recipe('2', 'borscht', '01:00', '2').get_info()]

class Chef():
    def __init__(self, name, skill):
        self.name = name
        self.skill = skill  # Показывает до какой сложности блюдо сможет приготовить

    def get_info(self):
        return {'name': self.name, 'skill': self.skill}

chefs = [Chef('Николай', '3').get_info(),
         Chef('Владимир', '1').get_info(),
         Chef('Аркадий', '10').get_info()]

@app.before_request
def log_request():
    print(f"[{time.strftime('%Y-%m-%d %H:%M:%S')}] {request.method}{request.path}" + '\n')

# Все элементы
@app.route('/recipes', methods=['GET'])
def get_items():
    if not request.args:
        return jsonify(recipes)

    search = request.args.get('search')
    if search:
        answer = []
        for recipe in recipes:
            if search in recipe['title']: answer.append(recipe)
        return jsonify(answer)

    sort = request.args.get('sort')
    if sort in ['id', 'title', 'time']:
        if sort not in recipes[0].keys(): return jsonify({"error": "incorrect_sort_parameter"})
        return jsonify(sorted(answer, key=lambda item: item(sort), reverse=(request.args.get('order')=='desc')))


    page = int(request.args.get('page'))
    limit = int(request.args.get('limit'))
    if page and limit:
        # count, page, limit, totalPages, items.
        return jsonify({
            'count': len(recipes),
            'page': page,
            'limit': limit,
            'totalPages': math.ceil(len(recipes) * page / limit),
            'items': recipes[(page-1)*limit:(page-1)*limit+limit]
        })

    # Фильтр
    field, value = (request.args.get('filter')).split(':')
    if field in ['difficulty', 'time'] and value:
        answer = []
        if field not in recipes[0].keys(): return jsonify({"error": "incorrect_field_parameter"})
        for recipe in recipes:
            if recipe[field] == value: answer.append(recipe)
        return answer


# Элемент по id
@app.route('/recipes/<int:id>', methods=['GET'])
def get_item_by_id(id):
    for recipe in recipes:
        if recipe["id"] == id:
            return jsonify(recipe)
    return jsonify({"error": "uncorrect_id"})

# Вложенный ресурс
@app.route('/recipes/<int:id>/steps', methods=['GET'])
def get_item_steps(id):
    for recipe in recipes:
        if recipe['id'] == id:
            return jsonify({recipe['title']: recipe_preparation_steps[recipe['title']]})
    return jsonify({"error": "incorrect_id"})

def time_convert(time:str):
    if ':' in time:
        hours, minutes = time.split(':')
        return int(hours) * 60 + int(minutes)
    hours, minutes = int(time) // 60, int(time) % 60
    return f'{hours}:{minutes}'

# Статистика
@app.route('/recipes/stats', methods=['GET'])
def get_stat():
    average_time = 0
    min_time, max_time = 100000, 0
    for recipe in recipes:
        average_time += time_convert(recipe['time'])
        if time_convert(recipe['time']) < min_time: min_time = time_convert(recipe['time'])
        elif time_convert(recipe['time']) > max_time: max_time = time_convert(recipe['time'])
    average_time //= len(recipes)
    return jsonify({'average_time': time_convert(str(average_time)),
                    'count': len(recipes),
                    'min_time': min_time,
                    'max_time': max_time})

@app.route('/chefs/<chef_name>/recipes')
def get_recipes_by_chef(chef_name):  # Получение рецептов, которые сможет приготовить шеф
    chef_skill = -1
    for chef in chefs:
        if chef_name == chef['name']:
            chef_skill = int(chef['skill'])
    
    if chef_skill == -1: 
        return jsonify({
            "error": "incorrect name of chef",
            'chef_name': chef_name
        })

    answer = []
    for recipe in recipes:
        if chef_skill >= int(recipe['difficulty']):
            answer.append(recipe)
    return jsonify(answer)

@app.route('/chefs/<chef_name>/recipes/<int:recipe_id>')
def get_recipes_by_chef_and_recipe_id(chef_name, recipe_id):  # Получение рецептов, которые сможет приготовить шеф
    chef_skill = -1
    for chef in chefs:
        if chef_name == chef['name']:
            chef_skill = int(chef['skill'])
    
    if chef_skill == -1: 
        return jsonify({
            "error": "incorrect name of chef",
            'chef_name': chef_name
        })

    for recipe in recipes:
        if chef_skill >= int(recipe['difficulty']):
            if recipe['id'] == str(recipe_id):
                return jsonify(recipe)
    return jsonify({'error': 'incorrect chef_name or recipe_id',
                    'chef_name': chef_name,
                    'recipe_id': recipe_id})

# Элементы категории
@app.route('/difficulty/<int:diff>/recipes')
def get_items_by_diff(diff):
    answer = []
    for recipe in recipes:
        if recipe['difficulty'] == diff:
            answer.append(recipe)
    return answer

# Элемент категории по id
@app.route('/difficulty/<int:diff>/recipes/<int:recipe_id>')
def get_item_by_diff_and_id(diff, recipe_id):
    for recipe in recipes:
        if recipe['difficulty'] == str(diff) and recipe['id'] == str(recipe_id):
            return jsonify(recipe)
    return jsonify({"error": "ho have recipe",
                    'difficulty': diff,
                    'recipe_id': recipe_id})

# Обработка 404
@app.errorhandler(404)
def not_found(error):
    return jsonify({ "error": "Маршрут не найден" }), 404

@app.errorhandler(500)
def internal_server_error(error):
    return jsonify({'error': 'Server error'}, 500)

if __name__ == '__main__':
    app.run(port = 3000, debug = True)

```
<br><br>
<img width="718" height="573" alt="image" src="https://github.com/user-attachments/assets/bb103daa-0580-46b6-916a-d64d46d289da" />
<br>Рисунок 7 - Поиск по id
<br><br>
<img width="720" height="643" alt="image" src="https://github.com/user-attachments/assets/9ea9ce1a-0501-4e8c-be61-98093aae05bb" />
<br>Рисунок 8 - Получение вложенного ресурса
<br><br>
<img width="712" height="725" alt="image" src="https://github.com/user-attachments/assets/0f6d55bd-c665-4832-83f4-e0e1f8cad9a4" />
<br>Рисунок 9 - Поиск по категориям
<br><br>
<img width="1257" height="637" alt="image" src="https://github.com/user-attachments/assets/60a8da9d-f0fa-4c09-8947-8cfbc714e4ba" />
<br>Рисунок 10 - Использование параметров сортировки (пагинация)
<br><br>
<img width="727" height="792" alt="image" src="https://github.com/user-attachments/assets/af693a9c-0ba0-45b0-bbc8-7e9240c4810e" />
<br>Рисунок 11 - Использование параметров сортировки (сортировка)
<br><br>
<img width="726" height="756" alt="image" src="https://github.com/user-attachments/assets/6e2fb88e-5839-4beb-a3b8-eecc77edb89c" />
<br>Рисунок 12 - Работа фильтра
<br><br>
<img width="723" height="559" alt="image" src="https://github.com/user-attachments/assets/dc4ca184-0079-4aa7-9622-a5ce2b267346" />
<br>Рисунок 13 - Вывод статистики (среднее время)
<br><br>
<img width="718" height="624" alt="image" src="https://github.com/user-attachments/assets/61793295-1497-43ef-bafa-c64087ceeb92" />
<br>Рисунок 14 - Реализация связи по сложности блюда
<br><br>
<img width="725" height="610" alt="image" src="https://github.com/user-attachments/assets/e38f5803-faa6-4fbe-a09a-c5767b20b0e9" />
<br>Рисунок 15 - Реализация связи по сложности и айди блюда
<br><br>

**Контрольная работа:**
1. Что такое маршрутизация? Как она работает в Express/Flask?
Маршрутизация — это сопоставление входящего HTTP-запроса (метод и путь URL) с функцией-обработчиком на сервере. В Express маршруты регистрируются на приложении или роутере (app.get, app.post и т.д.) и проверяются последовательно сверху вниз до первого подходящего обработчика. Во Flask маршруты задаются декоратором @app.route('/path', methods=['GET']) или add_url_rule, сопоставляются по карте правил URL, извлекают типизированные параметры пути и вызывают нужную функцию.
2. Чем отличаются req.params, req.query и req.body?
Параметры пути (req.params в Express, конвертеры пути во Flask) — это сегменты самого пути URL, обычно идентификаторы ресурсов. Query-параметры (req.query в Express, request.args во Flask) — пары ключ=значение после знака вопроса, обычно необязательные, для фильтрации, поиска, сортировки и пагинации. Тело запроса (req.body после express.json() в Express, request.json или request.get_json() во Flask) — данные в теле запроса (чаще всего JSON при POST, PUT, PATCH) для создания или изменения ресурсов. Параметры пути и query приходят из URL как строки, а тело запроса сохраняет структуры JSON.
3. Как получить параметр пути в Express? Во Flask?
В Express параметр пути берётся из объекта req.params, например const id = req.params.id для маршрута /recipes/:id. Во Flask параметр пути указывается в шаблоне маршрута, например @app.route('/recipes/'), и приходит как аргумент функции-обработчика с тем же именем.
4. Что произойдёт, если не преобразовать параметр пути в число?
Из URL параметр приходит строкой, поэтому при сравнении с числовым идентификатором в коллекции (например, "2" и 2) проверка вернёт ложь и ресурс не найдётся. В Express без преобразования и проверки на NaN нечисловая строка вроде abc пройдёт в логику и вызовет сбой или некорректный результат, а во Flask конвертер int отсекает нецелые значения сам.
5. Как обработать ситуацию, когда параметр пути отсутствует?
Если сегмент обязателен в пути, запрос без него не совпадёт с маршрутом и вернёт 404. Если параметр необязателен, в обработчик придёт undefined или None, и в коде проверяют наличие значения: либо возвращают список по умолчанию, либо отдают 400 или 404 в зависимости от логики маршрута.
6. Что такое вложенные маршруты? Приведите пример.
Вложенные маршруты показывают иерархию или связь между ресурсами, когда один ресурс рассматривается внутри другого. Пример: GET /recipes/1/steps для получения шагов рецепта с идентификатором 1 или GET /chefs/2/recipes/5 для рецепта 5 у шефа 2.
7. Какой код ответа возвращается, если ресурс не найден?
Возвращается код 404 Not Found.
8. Какой код ответа возвращается при невалидном параметре?
Возвращается код 400 Bad Request.
9. Как объявить необязательный параметр пути в Express?
В Express 4 используют вопросительный знак после имени параметра, например /items/:id?. В Express 5 синтаксис опциональных сегментов изменён (используются фигурные скобки вроде {/:id}), поэтому нужно учитывать версию Express.
10. Как работает порядок объявления маршрутов в Express? Почему он важен?
Express проверяет зарегистрированные маршруты и middleware сверху вниз в порядке добавления и запускает первый совпавший обработчик. Если поставить общий маршрут или wildcard раньше более конкретного пути (например, раньше /recipes/stats или /recipes/:id/steps), общий обработчик перехватит запрос и конкретный маршрут не сработает.
11. Как получить query-параметры в Express/Flask? Чем они отличаются от параметров пути?
В Express query-параметры читаются из req.query, во Flask — из request.args (например, request.args.get('search') или request.args.get('page', type=int)). От параметров пути они отличаются тем, что передаются после знака вопроса в строке запроса, чаще всего необязательны и управляют выборкой (поиск, фильтр, сортировка, пагинация), а не указывают позицию ресурса в иерархии пути.
12. Как задать значение по умолчанию для query-параметра?
В Express используют || или ?? при чтении из req.query, например const order = req.query.order || 'asc'. Во Flask передают аргумент default в request.args.get('order', default='asc').
13. Как реализовать поиск по подстроке через query-параметр?
Берут значение параметра search и фильтруют коллекцию по вхождению подстроки в нужное поле, обычно приводя строки к нижнему регистру через toLowerCase или lower. Если параметр не передан, фильтрацию по поиску пропускают.
14. Как реализовать сортировку по нескольким полям?
Передают несколько полей и направлений (например, sort=difficulty,title и order=asc,desc либо знак направления перед именем поля). В функции сравнения по очереди проверяют поля: если значения различаются, возвращают порядок с учётом направления, а если равны, переходят к следующему полю.
15. Как реализовать пагинацию с подсчётом общего количества страниц?
При корректных page и limit (не меньше 1) вычисляют начальный и конечный индексы среза: start = (page - 1) * limit и end = start + limit, после чего берут срез элементов. Общее число страниц находят округлением общего количества элементов вверх относительно limit: Math.ceil(total / limit) в JavaScript или (total + limit - 1) // limit в Python.
16. Как валидировать query-параметры? Какие коды ответов использовать?
Проверяют числовые значения на корректность приведения и диапазоны (page >= 1, limit от 1 до 100), а строковые параметры — на допустимые значения (order только asc или desc, sort и поля фильтрации только из белого списка) и длину. При любой ошибке валидации возвращают 400 Bad Request с понятным сообщением об ошибке.
17. Как реализовать фильтрацию по нескольким полям одновременно?
Применяют условия по каждому переданному полю последовательно к одному и тому же списку или массиву: каждый фильтр оставляет только элементы, подходящие под это условие, поэтому в итоге остаются записи, удовлетворяющие всем заданным фильтрам сразу.
18. Что произойдёт, если query-параметр передан несколько раз (?tag=js&tag=node)?
В Express req.query.tag превратится в массив строк ['js', 'node'], поэтому вызов строковых методов вроде toLowerCase без проверки на массив вызовет ошибку. Во Flask request.args.get('tag') вернёт только первое значение 'js', а все значения можно получить через request.args.getlist('tag').
19. Как ограничить максимальное значение limit?
После парсинга limit проверяют условие limit > maxLimit (например, больше 100) и либо отклоняют запрос с кодом 400 Bad Request, либо обрезают значение до максимума через min, если это предусмотрено правилами API.
20. Как использовать белый список полей для сортировки?
Задают фиксированный список или множество разрешённых ключей (например, id, title, time) и перед сортировкой проверяют, входит ли переданный sort в этот список. Это защищает от ошибок при обращении к несуществующим ключам и запрещает сортировку по произвольным или скрытым полям.
21. Как комбинировать параметры пути и query-параметры в одном запросе?
Сначала по параметру пути находят родительский ресурс или отбирают связанные с ним элементы (например, рецепты конкретного шефа или уровня сложности), а затем к полученному подмножеству применяют query-параметры поиска, фильтрации, сортировки и пагинации.
22. Как реализовать вложенные маршруты с несколькими уровнями?
Описывают несколько параметров подряд в пути, например /users/:userId/posts/:postId/comments/:commentId, извлекают каждый идентификатор и последовательно проверяют существование каждого уровня и принадлежность дочернего элемента родительскому, возвращая 400 при неверном формате параметра и 404 при отсутствии ресурса или связи.
23. Как обработать wildcard-маршрут и почему он должен быть последним?
В Express добавляют в самый конец обработчик для любых несовпавших путей (app.use((req, res) => ...)), а во Flask используют обработчик 404 или завершающее правило. Он должен быть последним, потому что перехватывает все запросы, не подошедшие под предыдущие маршруты; если поставить его выше, он заблокирует остальные эндпоинты.
24. Как реализовать глобальный обработчик ошибок?
В Express объявляют middleware с четырьмя параметрами (err, req, res, next) после всех маршрутов и ловят ошибки через next(err) или исключения, отдавая 500 Internal Server Error. Во Flask регистрируют обработчик на Exception или 500, логируют исключение и возвращают ответ со статусом 500.
25. Как логировать все запросы с IP-адресом клиента?
В промежуточном обработчике перед выполнением маршрута (app.use в Express или before_request во Flask) выводят время, метод HTTP, путь и IP клиента (req.ip или req.socket.remoteAddress в Express, request.remote_addr во Flask). При работе за прокси при необходимости учитывают заголовки вроде X-Forwarded-For с проверкой доверенных прокси.
26. Как защитить API от слишком больших значений limit?
Валидируют limit на входе и при превышении порога (например, больше 100) возвращают 400 Bad Request либо ограничивают верхнюю границу, чтобы клиент не мог запросить слишком большой объём данных за один раз и перегрузить сервер.
27. Как реализовать статистику по коллекции?
Делают отдельный маршрут (например, GET /recipes/stats, объявленный раньше маршрута с числовым идентификатором) и вычисляют по коллекции количество элементов, минимум, максимум и среднее по числовому показателю (например, длительности в минутах или сложности), а при необходимости — группировку по связанному признаку.
28. Как организовать структуру проекта при росте числа маршрутов?
Разделяют код по модулям и слоям: маршруты группируют в отдельные роутеры или Blueprint, бизнес-логику и валидацию выносят в сервисы или обработчики, работу с данными — в отдельный слой данных, а конфигурацию и обработку ошибок — в общие модули.
29. Как документировать параметры маршрутов (OpenAPI/Swagger)?
Описывают каждый эндпоинт в спецификации OpenAPI (в формате YAML или JSON): указывают путь, метод, параметры с расположением in: path или in: query, их типы, обязательность, ограничения значений, тело запроса и коды ответов, после чего подключают интерфейс Swagger UI или Redoc.
30. Как тестировать маршруты с параметрами в Postman?
Создают запросы с нужными методами, используют переменные пути вида :id (подставляя их во вкладке Params), задают параметры строки запроса в Query Params, проверяют коды статуса и JSON-ответы, добавляют проверки в вкладку Scripts / Tests и сохраняют запросы в коллекцию.
