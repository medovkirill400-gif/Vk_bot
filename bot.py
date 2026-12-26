from datetime import datetime
from vkbottle import API as VkAPI
from vkbottle.bot import Bot, Message

# ================== НАСТРОЙКИ ==================
BOT_TOKEN = "ТОКЕН_СООБЩЕСТВА_VK"
OWNER_ID = 123456789                 # <-- ВСТАВЬ СВОЙ VK ID
EXTRA_TOKEN = "ТОКЕН_ДОП_АККАУНТА"   # токен пользователя (не сообщества!)
# ===============================================

bot = Bot(token=BOT_TOKEN)
extra_api = VkAPI(token=EXTRA_TOKEN)

# ---------- Хранилища (в памяти) ----------
servers = {}
_next_server_id = 1
chats = {}
admins = {}

CF_FUNCS = {
    1: "Беседа для администрации",
    2: "Беседа для хелперов",
    3: "Беседа для руководства",
    4: "Беседа для администрации тех. раздела",
    5: "Возможность отправлять и получать ответы из /tech",
    6: "Возможность отправлять /tech без получения ответов",
    7: "Дополнительное логирование ответов из /tech",
    8: "Техническая беседа (для разработчиков)",
    9: "Авто-кик при снятии с админки",
    10: "Авто-добавление хелперов [1-2]",
    11: "Авто-добавление администрации [3+]",
    12: "Получение и принятие форм выдачи неактивов",
    13: "Получение и принятие форм выдачи аццептов",
    14: "Получение логов регистраций на сайте",
    15: "Получение заполненных анкет будущих админов (/padm)",
    16: "Беседа для будущих администраторов",
    17: "Приветствовать при входе в беседу",
    18: "Отправка логов из админ-магазина 13 Admins",
}


def default_funcs():
    return {i: False for i in range(1, 19)}


def default_admin(server_id: int = 0):
    now = datetime.now()
    return {
        "level": 0, "post": "Стажёр", "server_id": server_id,
        "prefix": "—", "nick": "—",
        "date_appoint": now, "last_up": now,
        "rep_game": 0, "rep_extra": 0,
        "days_on_lvl": 0, "days_left_lvl": 0,
        "inactive": False, "inactive_lvl_days": 0,
        "appoint_type": "Обзвон",
        "vigs": 0, "warns": 0, "jb": 0,
    }


def get_server_name(server_id: int) -> str:
    for srv in servers.values():
        if srv["server_id"] == server_id:
            return srv["name"]
    return "Неизвестный сервер"


WELCOME_TEXT = (
    "👋 Привет! Это админский бот.\n\n"
    "Для начала работы выдайте права администратора этому боту "
    "и введите команду /help"
)

HELP_ADM_TEXT = """📗 Команды 13 Admins (/help adm):

1️⃣ /accept - Запрос доступа
1️⃣ /admins - Список администраторов в сети
1️⃣ /admlist - Список администрации сервера
1️⃣ /apass - Админ-пароли 1-4 уровня
1️⃣ /cfginfo - Информация о сервере из БД
1️⃣ /cnick - История смены никнеймов
1️⃣ /find - Найти администратора
1️⃣ /getadmins - Список администраторов сервера
1️⃣ /leaders - Список лидеров в сети
1️⃣ /me (или: myinfo) - Посмотреть информацию об администраторе
1️⃣ /myonline - Посмотреть свой онлайн (устарела)
1️⃣ /sendtech - Ответить на запрос в тех.разделе
1️⃣ /tech - Отправить запрос в тех.раздел
1️⃣ /techlist - Список открытых обращений в тех.разделе
1️⃣ /week - Посмотреть онлайн за текущую неделю
1️⃣ /weekago - Посмотреть онлайн за прошлую неделю
1️⃣ /zams - Список заместителей в сети
1️⃣ /jb+ (или: жб+) - Детальная статистика раздела жалоб на форуме
1️⃣ /jb (или: жб) - Статистика раздела жалоб на форуме
2️⃣ /online - Посмотреть онлайн администратора
3️⃣ /addadmlist - Вывод обязательных бесед администрации
3️⃣ /addhlist - Список обязательных бесед хелперов
3️⃣ /ahistory - Список повышений/снятий/назначений за текущую неделю
3️⃣ /hadm - История изменений администратора
3️⃣ /setpost - Установить должность пользователю
4️⃣ /activebutton - Вывод активных кнопок (Отключена)
4️⃣ /addadm - Добавление в беседу администрации 3-4 уровня
4️⃣ /addbutton - Добавить кнопку (Отключена)
4️⃣ /addh - Добавление в беседу хелперов
4️⃣ /admreg - Выдать доступ к регистрации
4️⃣ /checktech - Статистика закрытых обращений тех. раздела
4️⃣ /delbutton - Удалить кнопку (Отключена)
4️⃣ /invite - Пригласить пользователя в беседу
4️⃣ /msgadm - Оповещение в беседу администрации 3-4 лвл
4️⃣ /msgall - Оповещение в беседу всей администрации
4️⃣ /msghelp - Оповещение в беседу администрации 1-2 лвл
4️⃣ /padm - Выдача возможности доступа к форме
4️⃣ /setday - Установить количество дней до повышения
4️⃣ /setjb - Выдать/Снять жалобу администратору
4️⃣ /setlvl - Установить уровень пользователю (при понижении/корректировки)
4️⃣ /setrating - Установить рейтинг администратору
4️⃣ /setrep - Выдать дополнительную репутацию
4️⃣ /setvig - Выдать/Снять выговор администратору
4️⃣ /setwarn - Выдать/Снять варн администратору
4️⃣ /uplvl - Повысить администратора
5️⃣ /addbd - Добавить пользователя в беседу (через [id557658900|бота])
5️⃣ /archives - Открытые архивы
5️⃣ /cfaccess - Установка доступа в беседе
5️⃣ /cfreg - Зарегистрировать беседу в базе данных
5️⃣ /cfunreg - Удалить беседу из базы данных
5️⃣ /changeup - Отредактировать систему повышения
5️⃣ /checkregall - Статистика регистрации в системе Admins
5️⃣ /fire - Исключить из бесед (Снять администратора)
5️⃣ /regall - Выдать доступ к регистрации всей беседе (1 ур. доступа)
5️⃣ /setdostup - Установить доступ пользователю
5️⃣ /setnick - Сменить никнейм пользователю
5️⃣ /editcf - Изменить настройки беседы
6️⃣ /findcode - Найти код подтверждения с почты
6️⃣ /ratingall - Рейтинг всей администрации
6️⃣ /recovery - Восстановить снятого админа
6️⃣ /usercf - Список бесед, в которых состоит пользователь
6️⃣ /vlimit - Установить лимит наказаний (выговоры/варны/жб)
6️⃣ /ajoin - Вступить в беседу руководства

13 Admins"""


# ================== ПРИВЕТСТВИЕ ПРИ ВХОДЕ ==================
@bot.on.chat_message(chat_invite_user=True)
async def on_user_join(message: Message):
    if message.action and message.action.member_id == -message.group_id:
        await message.answer(WELCOME_TEXT)
        return
    if not message.action or message.action.member_id <= 0:
        return

    user_id = message.action.member_id
    chat_id = message.peer_id - 2000000000

    chat_data = chats.get(chat_id)
    if not chat_data or not chat_data["funcs"].get(17):
        return

    try:
        users = await bot.api.users.get(user_ids=user_id)
        user = users[0]
        full_name = f"{user.first_name} {user.last_name}"
    except Exception:
        full_name = str(user_id)

    adm = admins.get(user_id)
    lvl_str = f"{adm['level']} ур." if adm else "Не админ"
    server_name = get_server_name(chat_data["server_id"])
    nick_link = f"[id{user_id}|{full_name}]"

    await message.answer(
        f"👋 Приветствую, {nick_link}\n"
        f"[{lvl_str} | {server_name}]"
    )


# ================== /help (доступна ВСЕМ) ==================
@bot.on.message(text="/help")
async def cmd_help(message: Message):
    text = (
        "📗 Доступные разделы справки:\n\n"
        "• /help adm — команды 13 Admins\n"
    )

    # 👑 Команды владельца — видны ТОЛЬКО владельцу
    if message.from_id == OWNER_ID:
        text += (
            "\n👑 Команды владельца:\n"
            "• /createserver <название> — создать свой сервер\n"
            "• /meserver <id> <название> — передать/переименовать сервер\n"
            "• /cfreg <id_сервера> <название> — зарегистрировать беседу\n"
            "• /invite <id> — пригласить пользователя через доп. аккаунт\n"
            "• /invitebot — добавить доп. аккаунт в беседу\n"
            "• /editcf — настройки беседы\n"
        )

    text += "\nВведите /help adm чтобы увидеть список команд."
    await message.answer(text)


@bot.on.message(text="/help adm")
async def cmd_help_adm(message: Message):
    await message.answer(HELP_ADM_TEXT)


# ================== /createserver ==================
@bot.on.message(text="/createserver <name>")
async def cmd_create_server(message: Message, name: str):
    global _next_server_id
    if message.from_id != OWNER_ID:
        await message.answer("❌ Команда доступна только владельцу бота.")
        return
    name = name.strip()
    if not name:
        await message.answer("❌ Укажите название сервера: /createserver <название>")
        return
    server_id = _next_server_id
    _next_server_id += 1
    servers[message.from_id] = {"name": name, "server_id": server_id, "owner": message.from_id}
    await message.answer(
        f"✅ | Сервер «{name}» успешно создан.\n"
        f"🆔 ID сервера: {server_id}\n"
        f"👤 Владелец: @id{message.from_id}"
    )


# ================== /meserver ==================
@bot.on.message(text="/meserver <server_id:int> <name>")
async def cmd_me_server(message: Message, server_id: int, name: str):
    if message.from_id != OWNER_ID:
        await message.answer("❌ Команда доступна только владельцу бота.")
        return
    name = name.strip()
    if not name:
        await message.answer("❌ Укажите новое название: /meserver <id> <название>")
        return
    target = next((s for s in servers.values() if s["server_id"] == server_id), None)
    if not target:
        await message.answer(f"❌ Сервер с ID {server_id} не найден.")
        return
    old_name = target["name"]
    target["name"] = name
    await message.answer(
        f"✅ | Сервер пользователя «{old_name}» успешно изменен на «{name}» (ID: {server_id})"
    )


# ================== /cfreg ==================
@bot.on.message(text="/cfreg <server_id:int> <name>")
async def cmd_cfreg(message: Message, server_id: int, name: str):
    if message.from_id != OWNER_ID:
        await message.answer("❌ Команда доступна только владельцу бота.")
        return
    if message.peer_id < 2000000000:
        await message.answer("❌ Команда работает только в беседах.")
        return
    name = name.strip()
    if not name:
        await message.answer("❌ Укажите название беседы: /cfreg <id> <название>")
        return
    target = next((s for s in servers.values() if s["server_id"] == server_id), None)
    if not target:
        await message.answer(f"❌ Сервер с ID {server_id} не найден.")
        return
    chat_id = message.peer_id - 2000000000
    chats[chat_id] = {"server_id": server_id, "name": name, "access": False, "funcs": default_funcs()}
    await message.answer(
        f"✅ | Беседа с названием «{name}» (Сервер: {target['name']}) "
        f"успешно зарегистрирована в БД!\n"
        f"💡 Редактировать функции беседы: /editcf"
    )


# ================== /editcf ==================
def build_editcf_text(chat_id: int) -> str:
    c = chats[chat_id]
    server_name = get_server_name(c["server_id"])
    access_str = "Включено (/cfaccess)" if c.get("access") else "Отключено (/cfaccess)"
    lines = [
        f"⭐ Название беседы: «{c['name']}» [ID: {chat_id}]",
        f"🔗 Подключена к серверу: {server_name} ({c['server_id']})",
        f"🦾 Авто-доступ: {access_str}",
        "✅ Бот ссылка на дополнительный аккаунт для /invite функционирует",
        "🗑️ Отключить беседу: /cfunreg",
        "❔ Функции беседы: /editcf [1-18] [1/0 (вкл/выкл)]",
    ]
    for i in range(1, 19):
        mark = "✅" if c["funcs"].get(i) else "❌"
        lines.append(f"{mark} [№{i}] - {CF_FUNCS[i]}")
    lines.append("👇 Быстрая настройка беседы 👇")
    return "\n".join(lines)


@bot.on.message(text="/editcf")
async def cmd_editcf_show(message: Message):
    if message.from_id != OWNER_ID:
        await message.answer("❌ Команда доступна только владельцу бота.")
        return
    if message.peer_id < 2000000000:
        await message.answer("❌ Команда работает только в беседах.")
        return
    chat_id = message.peer_id - 2000000000
    if chat_id not in chats:
        await message.answer("❌ Беседа не зарегистрирована. Используйте /cfreg <id_сервера> <название>.")
        return
    await message.answer(build_editcf_text(chat_id))


@bot.on.message(text="/editcf <func:int> <value:int>")
async def cmd_editcf_set(message: Message, func: int, value: int):
    if message.from_id != OWNER_ID:
        await message.answer("❌ Команда доступна только владельцу бота.")
        return
    if message.peer_id < 2000000000:
        await message.answer("❌ Команда работает только в беседах.")
        return
    chat_id = message.peer_id - 2000000000
    if chat_id not in chats:
        await message.answer("❌ Беседа не зарегистрирована. Используйте /cfreg <id_сервера> <название>.")
        return
    if func < 1 or func > 18:
        await message.answer("❌ Номер функции должен быть от 1 до 18.")
        return
    if value not in (0, 1):
        await message.answer("❌ Значение должно быть 1 (вкл) или 0 (выкл).")
        return
    chats[chat_id]["funcs"][func] = bool(value)
    state = "включена" if value else "выключена"
    await message.answer(
        f"✅ Функция [№{func}] «{CF_FUNCS[func]}» {state}.\n\n" + build_editcf_text(chat_id)
    )


# ================== /me ==================
@bot.on.message(text=["/me", "/myinfo"])
async def cmd_me(message: Message):
    user_id = message.from_id
    adm = admins.get(user_id)
    if not adm:
        await message.answer("❌ Вы не являетесь администратором.\nИспользуйте /accept для запроса доступа.")
        return
    try:
        users = await bot.api.users.get(user_ids=user_id)
        user = users[0]
        full_name = f"{user.first_name} {user.last_name}"
    except Exception:
        full_name = str(user_id)
    now = datetime.now()
    days_appoint = (now - adm["date_appoint"]).days
    days_since_up = (now - adm["last_up"]).days
    server_name = get_server_name(adm["server_id"])
    inactive_str = "Да" if adm["inactive"] else "Нет"
    text = (
        f"🅰️ {full_name} — [id{user_id}|{full_name}]\n"
        f"🌍 Сервер: {server_name} ({adm['server_id']})\n"
        f"🏷️ Префикс: {adm['prefix']}\n"
        f"⭐ Уровень админки: {adm['level']}\n"
        f"🎖️ Должность: {adm['post']} [{adm['level']}]\n"
        f"🛌 Неактив: {inactive_str}\n"
        f"📅 Дата назначения: [{days_appoint}]\n"
        f"📅 Последнее повышение: [{days_since_up}]\n"
        f"⬆️ Игровая репутация: {adm['rep_game']}\n"
        f"⬆️ Дополнительная репутация: {adm['rep_extra']}\n"
        f"⌛ Дни на этом LVL: {adm['days_on_lvl']} / осталось {adm['days_left_lvl']}\n"
        f"💤 Неактив на этом LVL: {adm['inactive_lvl_days']} дней\n"
        f"📦 Тип назначения: {adm['appoint_type']}\n"
        f"‼️ Выговоры: {adm['vigs']}\n"
        f"⚠️ Предупреждения: {adm['warns']}\n"
        f"📜 Жалобы: {adm['jb']}"
    )
    await message.answer(text)


# ================== /invite (через доп. аккаунт) ==================
@bot.on.message(text="/invite <user_id:int>")
async def cmd_invite_extra(message: Message, user_id: int):
    if message.from_id != OWNER_ID:
        await message.answer("❌ Команда доступна только владельцу бота.")
        return
    if message.peer_id < 2000000000:
        await message.answer("❌ Команда работает только в беседах.")
        return
    chat_id = message.peer_id - 2000000000
    try:
        await extra_api.messages.add_chat_user(chat_id=chat_id, user_id=user_id)
        await message.answer(f"✅ Пользователь @id{user_id} добавлен в беседу через доп. аккаунт.")
    except Exception as e:
        code = getattr(e, "code", None)
        errors = {
            925: "Доп. аккаунт не является администратором этой беседы.",
            936: "Пользователь не найден.",
            947: "Пользователь не имеет доступа к сообществу.",
            981: "Пользователь запретил добавление в беседы.",
            984: "У доп. аккаунта ограничения (спам-бан).",
            5: "Ошибка авторизации — проверь токен доп. аккаунта.",
        }
        await message.answer(f"❌ {errors.get(code, f'Ошибка: {e}')}")


# ================== /invitebot ==================
@bot.on.message(text="/invitebot")
async def cmd_invite_extra_account(message: Message):
    if message.from_id != OWNER_ID:
        await message.answer("❌ Команда доступна только владельцу бота.")
        return
    if message.peer_id < 2000000000:
        await message.answer("❌ Команда работает только в беседах.")
        return
    chat_id = message.peer_id - 2000000000
    try:
        me = await extra_api.users.get()
        extra_id = me[0].id
    except Exception as e:
        await message.answer(f"❌ Не удалось получить ID доп. аккаунта: {e}")
        return
    try:
        await bot.api.messages.add_chat_user(chat_id=chat_id, user_id=extra_id)
        await message.answer(f"✅ Доп. аккаунт @id{extra_id} добавлен в беседу.")
    except Exception as e:
        await message.answer(f"❌ Не удалось добавить доп. аккаунт: {e}")


if __name__ == "__main__":
    bot.run_forever()