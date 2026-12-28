from core.storage import load_json, save_json

class GameManager:
    def __init__(self):
        self.games = load_json("games.json", [])

    def save(self):
        save_json("games.json", self.games)

    def add_or_update(self, game):
        key = (game.get("source"), game.get("app_id"), game.get("name"))
        for i, old in enumerate(self.games):
            old_key = (old.get("source"), old.get("app_id"), old.get("name"))
            if old_key == key:
                self.games[i] = {**old, **game}
                self.save()
                return
        self.games.append(game)
        self.save()

    def remove(self, game):
        self.games = [g for g in self.games if g != game]
        self.save()
