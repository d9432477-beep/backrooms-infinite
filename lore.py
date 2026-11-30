
LEVELS = {
    "0": {
        "name": "The Lobby",
        "danger": "Class 1",
        "description": (
            "Бесконечные жёлтые комнаты, "
            "старые обои и гудящие лампы. "
            "Пространство постоянно повторяется."
        ),
        "entities": ["Наблюдатели", "Редкие сущности"]
    },

    "1": {
        "name": "Habitable Zone",
        "danger": "Class 1",
        "description": (
            "Огромные складские помещения, "
            "бетонные стены и тёмные коридоры."
        ),
        "entities": ["Hounds", "Smilers"]
    },

    "2": {
        "name": "Pipe Dreams",
        "danger": "Class 2",
        "description": (
            "Длинные технические тоннели "
            "с горячими трубами и паром."
        ),
        "entities": ["Hounds", "Smilers"]
    },

    "3": {
        "name": "The Electrical Station",
        "danger": "Class 3",
        "description": (
            "Электрические помещения, "
            "генераторы и опасные механизмы."
        ),
        "entities": ["Smilers", "Deathmoths"]
    },

    "4": {
        "name": "Abandoned Office",
        "danger": "Class 1",
        "description": (
            "Пустые офисы, компьютеры, "
            "автоматы и тихие помещения."
        ),
        "entities": ["Facelings"]
    },

    "5": {
        "name": "Terror Hotel",
        "danger": "Class 4",
        "description": (
            "Огромный старинный отель "
            "с загадочными комнатами."
        ),
        "entities": ["Deathmoths", "Hounds"]
    },

    "6": {
        "name": "Lights Out",
        "danger": "Class 5",
        "description": (
            "Почти полная темнота. "
            "Окружающее пространство трудно различить."
        ),
        "entities": ["Неизвестные существа"]
    },

    "37": {
        "name": "Sublimity",
        "danger": "Class 1",
        "description": (
            "Бесконечные бассейны, "
            "голубая вода и тихие помещения."
        ),
        "entities": ["Редкие сущности"]
    }
}


ENTITIES = {
    "Smiler": {
        "description": "Существо, заметное по светящейся улыбке.",
        "behavior": "Обычно скрывается в темноте.",
        "danger": "Высокая"
    },

    "Hound": {
        "description": "Агрессивное четвероногое существо.",
        "behavior": "Преследует обнаруженных жертв.",
        "danger": "Высокая"
    },

    "Skin-Stealer": {
        "description": "Существо, способное имитировать людей.",
        "behavior": "Может притворяться человеком.",
        "danger": "Высокая"
    },

    "Partygoer": {
        "description": "Необычное жёлтое гуманоидное существо.",
        "behavior": "Может заманивать исследователей.",
        "danger": "Высокая"
    },

    "Faceling": {
        "description": "Гуманоид без лица.",
        "behavior": "Поведение зависит от разновидности.",
        "danger": "Низкая или средняя"
    },

    "Deathmoth": {
        "description": "Крупная разновидность мотылька.",
        "behavior": "Может защищать свою территорию.",
        "danger": "Средняя или высокая"
    }
}


ABSOLUTE_RULES = """
ГОДЖО И СУКУНА — АБСОЛЮТНО СИЛЬНЕЙШИЕ.

Ни одно существо не может быть сильнее
или равным им по силе.

Никаких скрытых богов и существ,
которые превосходят игроков.

ИИ не ограничивает способности игроков.

ИИ не управляет персонажами игроков.
Он управляет только миром, NPC и существами.
"""


def get_level(level):
    return LEVELS.get(str(level))


def get_entity(name):
    return ENTITIES.get(name)
