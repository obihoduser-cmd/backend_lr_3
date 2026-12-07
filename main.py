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
    if sort:
        if sort not in ['id', 'title', 'time']: 
            return jsonify({"error": "incorrect_sort_parameter"})
        return jsonify(sorted(recipes, key=lambda item: item[sort], reverse=(request.args.get('order')=='desc')))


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
        if recipe["id"] == str(id):
            return jsonify(recipe)
    return jsonify({"error": "uncorrect_id"})

# Вложенный ресурс
@app.route('/recipes/<int:id>/steps', methods=['GET'])
def get_item_steps(id):
    for recipe in recipes:
        if recipe['id'] == str(id):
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
        if recipe['difficulty'] == str(diff):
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
