# Hills of Steel Clone — Kivy версия для сборки APK через GitHub Actions / Buildozer
# Без tkinter и subprocess: внутреннее мод-меню по коду 23082016 + автоопределение ПК/Android + экранные стрелки.

import json
import math
import random
from pathlib import Path

from kivy.app import App
from kivy.clock import Clock
from kivy.core.window import Window
from kivy.graphics import Color, Ellipse, Line, Polygon, Rectangle
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.checkbox import CheckBox
from kivy.uix.floatlayout import FloatLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.label import Label
from kivy.uix.modalview import ModalView
from kivy.uix.popup import Popup
from kivy.uix.scrollview import ScrollView
from kivy.uix.slider import Slider
from kivy.utils import platform

WIDTH, HEIGHT = 1040, 620
GRAVITY = 520.0
MAX_AMMO = 6
RELOAD_TIME = 1.45
SECRET_CODE = "23082016"

BIOME_COLORS = {
    "meadow": ((0.11, 0.21, 0.35, 1), (0.16, 0.62, 0.56, 1), (0.11, 0.26, 0.20, 1)),
    "canyon": ((0.24, 0.17, 0.18, 1), (0.79, 0.48, 0.29, 1), (0.36, 0.20, 0.09, 1)),
    "storm": ((0.09, 0.10, 0.18, 1), (0.29, 0.33, 0.41, 1), (0.18, 0.22, 0.28, 1)),
    "desert": ((0.29, 0.21, 0.15, 1), (0.87, 0.63, 0.37, 1), (0.38, 0.42, 0.22, 1)),
    "volcano": ((0.17, 0.04, 0.04, 1), (0.55, 0.17, 0.17, 1), (0.29, 0.05, 0.05, 1)),
    "swamp": ((0.11, 0.16, 0.12, 1), (0.30, 0.42, 0.26, 1), (0.15, 0.22, 0.13, 1)),
    "ice": ((0.11, 0.23, 0.29, 1), (0.45, 0.71, 0.85, 1), (0.17, 0.36, 0.48, 1)),
    "citadel": ((0.14, 0.00, 0.27, 1), (0.45, 0.04, 0.71, 1), (0.24, 0.04, 0.42, 1)),
}

DEFAULT_SAVE = {
    "coins": 500,
    "gems": 25,
    "owned_tanks": ["феликс"],
    "selected_tank": "феликс",
    "unlocked_level": 1,
    "completed_levels": [],
    "crates": {"common": 1, "rare": 0, "epic": 0},
}

DEFAULT_MODS = {
    "god_mode": False,
    "inf_ammo": False,
    "no_recoil": False,
    "speed_mult": 1.0,
    "damage_mult": 1.0,
    "unlock_all_levels": False,
    "unlock_all_tanks": False,
}

TANKS = [
    # Обычные (common)
    {"id": "феликс", "name": "Феликс", "rarity": "common", "hp": 100, "speed": 180, "damage": 24, "fire_rate": 0.28, "price_coins": 0, "price_gems": 0, "color": "#4cc9f0", "weapon": "cannon", "body": "classic"},
    {"id": "дюна", "name": "Дюна", "rarity": "common", "hp": 115, "speed": 215, "damage": 22, "fire_rate": 0.26, "price_coins": 350, "price_gems": 0, "color": "#e9c46a", "weapon": "cannon", "body": "buggy"},
    {"id": "батарея", "name": "Батарея", "rarity": "common", "hp": 120, "speed": 150, "damage": 30, "fire_rate": 0.36, "price_coins": 550, "price_gems": 0, "color": "#8ab17d", "weapon": "artillery", "body": "artillery"},
    {"id": "зенитка", "name": "Зенитка", "rarity": "common", "hp": 110, "speed": 175, "damage": 16, "fire_rate": 0.14, "price_coins": 750, "price_gems": 0, "color": "#90be6d", "weapon": "rapid", "body": "twin"},
    {"id": "котёнок", "name": "Котёнок", "rarity": "common", "hp": 95, "speed": 235, "damage": 20, "fire_rate": 0.20, "price_coins": 900, "price_gems": 0, "color": "#f8961e", "weapon": "rapid", "body": "mini"},

    # Редкие (rare)
    {"id": "джокер", "name": "Джокер", "rarity": "rare", "hp": 135, "speed": 205, "damage": 34, "fire_rate": 0.24, "price_coins": 1400, "price_gems": 20, "color": "#9b5de5", "weapon": "burst", "body": "joker"},
    {"id": "баллиста", "name": "Баллиста", "rarity": "rare", "hp": 140, "speed": 165, "damage": 48, "fire_rate": 0.45, "price_coins": 1800, "price_gems": 30, "color": "#f15bb5", "weapon": "rail", "body": "ballista"},
    {"id": "катюша", "name": "Катюша", "rarity": "rare", "hp": 145, "speed": 170, "damage": 28, "fire_rate": 0.32, "price_coins": 2300, "price_gems": 40, "color": "#e63946", "weapon": "rocket", "body": "rocket_rack"},
    {"id": "осадный_бак", "name": "Осадный бак", "rarity": "rare", "hp": 190, "speed": 135, "damage": 52, "fire_rate": 0.50, "price_coins": 2800, "price_gems": 50, "color": "#6c757d", "weapon": "artillery", "body": "heavy"},
    {"id": "чонк", "name": "Чонк", "rarity": "rare", "hp": 220, "speed": 125, "damage": 46, "fire_rate": 0.42, "price_coins": 3300, "price_gems": 60, "color": "#adb5bd", "weapon": "cannon", "body": "chonk"},
    {"id": "динамо", "name": "Динамо", "rarity": "rare", "hp": 150, "speed": 225, "damage": 32, "fire_rate": 0.19, "price_coins": 3900, "price_gems": 75, "color": "#00bbf9", "weapon": "tesla", "body": "tesla"},
    {"id": "скорпион", "name": "Скорпион", "rarity": "rare", "hp": 160, "speed": 215, "damage": 40, "fire_rate": 0.27, "price_coins": 4500, "price_gems": 90, "color": "#f77f00", "weapon": "rail", "body": "scorpion"},

    # Эпические (epic)
    {"id": "титан", "name": "Титан", "rarity": "epic", "hp": 260, "speed": 155, "damage": 65, "fire_rate": 0.36, "price_coins": 6000, "price_gems": 120, "color": "#3a86ff", "weapon": "artillery", "body": "heavy"},
    {"id": "башня_жнеца", "name": "Башня жнеца", "rarity": "epic", "hp": 230, "speed": 160, "damage": 58, "fire_rate": 0.28, "price_coins": 7000, "price_gems": 140, "color": "#2b2d42", "weapon": "rail", "body": "reaper"},
    {"id": "атлас", "name": "Атлас", "rarity": "epic", "hp": 280, "speed": 150, "damage": 62, "fire_rate": 0.34, "price_coins": 8000, "price_gems": 160, "color": "#4ea8de", "weapon": "cannon", "body": "twin"},
    {"id": "тесла", "name": "Тесла", "rarity": "epic", "hp": 210, "speed": 210, "damage": 50, "fire_rate": 0.16, "price_coins": 9000, "price_gems": 180, "color": "#00f5d4", "weapon": "tesla", "body": "tesla"},
    {"id": "мамонт", "name": "Мамонт", "rarity": "epic", "hp": 340, "speed": 120, "damage": 75, "fire_rate": 0.45, "price_coins": 10000, "price_gems": 200, "color": "#bc6c25", "weapon": "artillery", "body": "chonk"},
    {"id": "арахнид", "name": "Арахнид", "rarity": "epic", "hp": 225, "speed": 230, "damage": 45, "fire_rate": 0.18, "price_coins": 11000, "price_gems": 220, "color": "#7209b7", "weapon": "rocket", "body": "spider"},
    {"id": "конг", "name": "Конг", "rarity": "epic", "hp": 310, "speed": 175, "damage": 72, "fire_rate": 0.33, "price_coins": 12500, "price_gems": 250, "color": "#a47148", "weapon": "burst", "body": "heavy"},
    {"id": "кракен", "name": "Кракен", "rarity": "epic", "hp": 295, "speed": 180, "damage": 68, "fire_rate": 0.26, "price_coins": 14000, "price_gems": 280, "color": "#118ab2", "weapon": "rocket", "body": "spider"},
    {"id": "рекс", "name": "Рекс", "rarity": "epic", "hp": 300, "speed": 195, "damage": 74, "fire_rate": 0.30, "price_coins": 15500, "price_gems": 310, "color": "#d62828", "weapon": "burst", "body": "scorpion"},
    {"id": "сталкер", "name": "Сталкер", "rarity": "epic", "hp": 250, "speed": 225, "damage": 64, "fire_rate": 0.21, "price_coins": 17000, "price_gems": 340, "color": "#52b788", "weapon": "rail", "body": "ballista"},
    {"id": "бессмертный", "name": "Бессмертный", "rarity": "epic", "hp": 400, "speed": 170, "damage": 70, "fire_rate": 0.25, "price_coins": 20000, "price_gems": 400, "color": "#ffd166", "weapon": "tesla", "body": "reaper"},
    {"id": "валькирия", "name": "Валькирия", "rarity": "epic", "hp": 275, "speed": 240, "damage": 78, "fire_rate": 0.19, "price_coins": 23000, "price_gems": 460, "color": "#ff70a6", "weapon": "rocket", "body": "valkyrie"},
]

TANKS_BY_ID = {t["id"]: t for t in TANKS}

RARITY_LABELS = {"common": "Обычный", "rare": "Редкий", "epic": "Эпический"}

CRATES = {
    "common": {
        "name": "Обычный ящик",
        "price_coins": 400,
        "price_gems": 0,
        "weights": {"common": 0.78, "rare": 0.20, "epic": 0.02},
        "coins_range": (120, 320),
        "gems_range": (1, 5),
        "color": "#a8dadc",
    },
    "rare": {
        "name": "Редкий ящик",
        "price_coins": 1600,
        "price_gems": 25,
        "weights": {"common": 0.30, "rare": 0.56, "epic": 0.14},
        "coins_range": (350, 850),
        "gems_range": (5, 16),
        "color": "#4cc9f0",
    },
    "epic": {
        "name": "Эпический ящик",
        "price_coins": 4800,
        "price_gems": 80,
        "weights": {"common": 0.05, "rare": 0.35, "epic": 0.60},
        "coins_range": (900, 2200),
        "gems_range": (18, 45),
        "color": "#f72585",
    },
}

ADVENTURE_LEVELS = [
    {"level": 1, "title": "Холмы рассвета", "biome": "meadow", "boss_name": "Командир Дюны", "boss_body": "buggy", "boss_color": "#e9c46a", "boss_hp": 320, "boss_dmg": 18, "reward_coins": 450, "reward_gems": 10},
    {"level": 2, "title": "Каменный каньон", "biome": "canyon", "boss_name": "Осадный Колосс", "boss_body": "heavy", "boss_color": "#adb5bd", "boss_hp": 500, "boss_dmg": 22, "reward_coins": 700, "reward_gems": 14},
    {"level": 3, "title": "Грозовой хребет", "biome": "storm", "boss_name": "Генерал Тесла", "boss_body": "tesla", "boss_color": "#00f5d4", "boss_hp": 720, "boss_dmg": 26, "reward_coins": 1050, "reward_gems": 18},
    {"level": 4, "title": "Железные пески", "biome": "desert", "boss_name": "Император Мамонт", "boss_body": "chonk", "boss_color": "#bc6c25", "boss_hp": 960, "boss_dmg": 30, "reward_coins": 1450, "reward_gems": 24},
    {"level": 5, "title": "Лавовый разлом", "biome": "volcano", "boss_name": "Вулкан Рекс", "boss_body": "scorpion", "boss_color": "#d62828", "boss_hp": 1220, "boss_dmg": 34, "reward_coins": 1900, "reward_gems": 30},
    {"level": 6, "title": "Логово Арахнида", "biome": "swamp", "boss_name": "Мать Арахнидов", "boss_body": "spider", "boss_color": "#7209b7", "boss_hp": 1500, "boss_dmg": 38, "reward_coins": 2400, "reward_gems": 36},
    {"level": 7, "title": "Ледяной бастион", "biome": "ice", "boss_name": "Кракен Глубин", "boss_body": "twin", "boss_color": "#4ea8de", "boss_hp": 1800, "boss_dmg": 42, "reward_coins": 2950, "reward_gems": 42},
    {"level": 8, "title": "Ракетный полигон", "biome": "canyon", "boss_name": "Шторм Катюша", "boss_body": "rocket_rack", "boss_color": "#e63946", "boss_hp": 2150, "boss_dmg": 46, "reward_coins": 3600, "reward_gems": 50},
    {"level": 9, "title": "Трон Бессмертного", "biome": "storm", "boss_name": "Страж Бессмертный", "boss_body": "reaper", "boss_color": "#ffd166", "boss_hp": 2600, "boss_dmg": 52, "reward_coins": 4400, "reward_gems": 60},
    {"level": 10, "title": "Цитадель Валькирии", "biome": "citadel", "boss_name": "Королева Валькирия", "boss_body": "valkyrie", "boss_color": "#ff70a6", "boss_hp": 3200, "boss_dmg": 60, "reward_coins": 6000, "reward_gems": 80},
]


def hex_to_rgba(hex_color: str, alpha: float = 1.0):
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return (0.3, 0.8, 1.0, alpha)
    return (int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0, alpha)


def terrain_y(x: float, level_num: int = 1) -> float:
    amp = 40 + (level_num % 5) * 6
    return (
        435
        + math.sin(x * 0.0085 + level_num) * amp
        + math.cos(x * 0.021) * 18
        + math.sin(x * 0.003) * 26
    )


def terrain_slope(x: float, level_num: int = 1) -> float:
    dx = 2.0
    return (terrain_y(x + dx, level_num) - terrain_y(x - dx, level_num)) / (2 * dx)


class Bullet:
    def __init__(self, x, y, vx, vy, damage, owner="player", radius=5, color="#ffd166"):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.damage = damage
        self.owner = owner
        self.radius = radius
        self.color = color
        self.alive = True


class EnemyTank:
    def __init__(self, x: float, level: int, is_boss: bool = False, boss_cfg: dict | None = None):
        self.x = x
        self.is_boss = is_boss
        if is_boss and boss_cfg:
            self.name = boss_cfg["boss_name"]
            self.hp = boss_cfg["boss_hp"]
            self.max_hp = boss_cfg["boss_hp"]
            self.dmg = boss_cfg["boss_dmg"]
            self.speed = 62.0 + level * 2.0
            self.fire_cd = 1.2
            self.scale = 1.85
            self.color = boss_cfg.get("boss_color", "#ff006e")
            self.body = boss_cfg.get("boss_body", "heavy")
        else:
            self.name = "Танк врага"
            self.hp = 60 + (level - 1) * 22
            self.max_hp = self.hp
            self.dmg = 12 + level * 2
            self.speed = random.uniform(55, 92)
            self.fire_cd = random.uniform(1.5, 2.7)
            self.scale = 1.0
            self.color = random.choice(["#e76f51", "#d62828", "#6c757d", "#8d99ae"])
            self.body = random.choice(["classic", "buggy", "heavy", "twin", "mini"])
        self.y = terrain_y(x, level)


class ModMenuPopup(ModalView):
    def __init__(self, game_app, **kwargs):
        super().__init__(size_hint=(0.55, 0.85), auto_dismiss=True, **kwargs)
        self.game_app = game_app
        mods = self.game_app.mods

        root = BoxLayout(orientation="vertical", padding=14, spacing=8)
        with root.canvas.before:
            Color(0.10, 0.10, 0.18, 0.98)
            self._bg = Rectangle(pos=root.pos, size=root.size)
        root.bind(pos=lambda *a: setattr(self._bg, "pos", root.pos), size=lambda *a: setattr(self._bg, "size", root.size))

        root.add_widget(Label(text="MOD MENU (23082016)", size_hint_y=None, height=36, bold=True, color=(0, 0.83, 1, 1)))

        def add_toggle(label_text, key):
            row = BoxLayout(size_hint_y=None, height=34)
            row.add_widget(Label(text=label_text, halign="left", valign="middle"))
            cb = CheckBox(active=bool(mods.get(key, False)))
            cb.bind(active=lambda _inst, val, k=key: self._set_bool(k, val))
            row.add_widget(cb)
            root.add_widget(row)

        add_toggle("Бессмертие (God Mode)", "god_mode")
        add_toggle("Бесконечные снаряды", "inf_ammo")
        add_toggle("Без отдачи", "no_recoil")
        add_toggle("Открыть все уровни", "unlock_all_levels")
        add_toggle("Открыть все танки", "unlock_all_tanks")

        self.lbl_spd = Label(text=f"Скорость: {mods.get('speed_mult', 1.0):.1f}x", size_hint_y=None, height=24)
        root.add_widget(self.lbl_spd)
        s_spd = Slider(min=1.0, max=5.0, step=0.1, value=float(mods.get("speed_mult", 1.0)), size_hint_y=None, height=32)
        s_spd.bind(value=lambda _i, v: self._set_float("speed_mult", float(v), self.lbl_spd, "Скорость"))
        root.add_widget(s_spd)

        self.lbl_dmg = Label(text=f"Урон: {mods.get('damage_mult', 1.0):.1f}x", size_hint_y=None, height=24)
        root.add_widget(self.lbl_dmg)
        s_dmg = Slider(min=1.0, max=10.0, step=0.5, value=float(mods.get("damage_mult", 1.0)), size_hint_y=None, height=32)
        s_dmg.bind(value=lambda _i, v: self._set_float("damage_mult", float(v), self.lbl_dmg, "Урон"))
        root.add_widget(s_dmg)

        btns = BoxLayout(size_hint_y=None, height=44, spacing=8)
        btn_reset = Button(text="Сбросить", background_color=(0.91, 0.27, 0.38, 1))
        btn_reset.bind(on_release=lambda *a: self._reset())
        btn_close = Button(text="Закрыть", background_color=(0.16, 0.62, 0.56, 1))
        btn_close.bind(on_release=lambda *a: self.dismiss())
        btns.add_widget(btn_reset)
        btns.add_widget(btn_close)
        root.add_widget(btns)
        self.add_widget(root)

    def _set_bool(self, key, val):
        self.game_app.mods[key] = bool(val)
        self.game_app.save_mods()
        self.game_app.refresh_current_screen()

    def _set_float(self, key, val, lbl, prefix):
        self.game_app.mods[key] = val
        lbl.text = f"{prefix}: {val:.1f}x"
        self.game_app.save_mods()

    def _reset(self):
        self.game_app.mods = DEFAULT_MODS.copy()
        self.game_app.save_mods()
        self.dismiss()
        self.game_app.open_mod_menu()


class GameBoard(FloatLayout):
    def __init__(self, app_ref, **kwargs):
        super().__init__(**kwargs)
        self.app_ref = app_ref
        self.keys = set()
        self.touch_map = {}
        self.mode = "menu"
        self.current_level = 1
        self.status_msg = ""

        self.bullets = []
        self.enemies = []
        self.explosions = []
        self.player_x = 180.0
        self.player_y = 400.0
        self.player_hp = 100
        self.player_max_hp = 100
        self.ammo = MAX_AMMO
        self.reload_timer = 0.0
        self.fire_timer = 0.0
        self.turret_angle = -0.35
        self.recoil_offset = 0.0
        self.camera_x = 0.0
        self.spawn_timer = 1.0
        self.enemies_defeated = 0
        self.boss_spawned = False
        self.level_result = None

        self.overlay = BoxLayout(orientation="vertical", size_hint=(1, 1))
        self.add_widget(self.overlay)

        self.controls_layer = FloatLayout(size_hint=(1, 1))
        self.add_widget(self.controls_layer)
        self._build_touch_controls()

        Clock.schedule_interval(self._tick, 1.0 / 40.0)
        self.show_main_menu()

    def is_mobile_device(self) -> bool:
        if platform == "android":
            return True
        w, h = Window.size
        return w < 720 or h > w

    def _build_touch_controls(self):
        self.controls_layer.clear_widgets()
        if self.mode != "adventure" or self.level_result or not self.is_mobile_device():
            return

        pad_defs = [
            ("←", "left", (0.03, 0.06), (0.10, 0.14), (0.06, 0.35, 0.55, 0.72)),
            ("→", "right", (0.14, 0.06), (0.10, 0.14), (0.06, 0.35, 0.55, 0.72)),
            ("↑", "up", (0.71, 0.21), (0.09, 0.13), (0.06, 0.35, 0.55, 0.72)),
            ("↓", "down", (0.71, 0.06), (0.09, 0.13), (0.06, 0.35, 0.55, 0.72)),
            ("ОГОНЬ", "fire", (0.83, 0.08), (0.14, 0.22), (0.91, 0.27, 0.38, 0.85)),
        ]
        for label, action, pos_hint_xy, size_hint_xy, color in pad_defs:
            btn = Button(
                text=label,
                pos_hint={"x": pos_hint_xy[0], "y": pos_hint_xy[1]},
                size_hint=size_hint_xy,
                background_color=color,
            )
            btn.bind(on_press=lambda _b, act=action: self._press_action(act))
            btn.bind(on_release=lambda _b, act=action: self._release_action(act))
            self.controls_layer.add_widget(btn)

    def _press_action(self, action):
        self.keys.add(action)
        if action == "fire":
            self.fire_player()

    def _release_action(self, action):
        self.keys.discard(action)

    def _clear_overlay(self):
        self.overlay.clear_widgets()
        self.controls_layer.clear_widgets()

    def _top_bar(self, title, extra_btn=None):
        bar = BoxLayout(size_hint_y=None, height=54, padding=6, spacing=8)
        btn_menu = Button(text="← Меню", size_hint_x=None, width=110, background_color=(0.91, 0.27, 0.38, 1))
        btn_menu.bind(on_release=lambda *a: self.show_main_menu())
        bar.add_widget(btn_menu)
        bar.add_widget(Label(text=title, bold=True, color=(0, 0.83, 1, 1)))
        bar.add_widget(Label(text=f"Монеты: {self.app_ref.save['coins']} | Кристаллы: {self.app_ref.save['gems']}", color=(1, 0.82, 0.4, 1)))
        if extra_btn:
            lbl, cb, col = extra_btn
            b = Button(text=lbl, size_hint_x=None, width=170, background_color=col)
            b.bind(on_release=lambda *a: cb())
            bar.add_widget(b)
        return bar

    def show_main_menu(self):
        self.mode = "menu"
        self._clear_overlay()
        box = BoxLayout(orientation="vertical", padding=30, spacing=14)
        box.add_widget(Label(text="HILLS OF STEEL CLONE", font_size="32sp", bold=True, color=(0, 0.83, 1, 1)))
        cur = TANKS_BY_ID[self.app_ref.save["selected_tank"]]
        box.add_widget(Label(text=f"Танк: {cur['name']} | Монеты: {self.app_ref.save['coins']} | Кристаллы: {self.app_ref.save['gems']}"))

        items = [
            (f"Приключение ({len(ADVENTURE_LEVELS)} боссов)", self.show_levels, (0.16, 0.62, 0.56, 1)),
            ("Магазин", self.show_shop, (0.23, 0.52, 1.0, 1)),
            ("Ящики", self.show_crates, (0.97, 0.15, 0.52, 1)),
            (f"Гараж ({self.app_ref.owned_count()}/24)", self.show_garage, (0.91, 0.77, 0.41, 1)),
            ("Код / Мод-меню (23082016)", self.app_ref.open_mod_menu, (0.35, 0.35, 0.55, 1)),
        ]
        for txt, cb, col in items:
            b = Button(text=txt, size_hint_y=None, height=56, background_color=col)
            b.bind(on_release=lambda *a, fn=cb: fn())
            box.add_widget(b)

        mode_txt = "Мобильник (стрелки вкл)" if self.is_mobile_device() else "ПК (стрелки скрыты)"
        box.add_widget(Label(text=f"Режим: {mode_txt} • Код 23082016", size_hint_y=None, height=28, color=(0.65, 0.7, 0.78, 1)))
        self.overlay.add_widget(box)

    def show_levels(self):
        self.mode = "levels"
        self._clear_overlay()
        self.overlay.add_widget(self._top_bar("Уровни и боссы"))
        sv = ScrollView()
        grid = GridLayout(cols=1, spacing=8, padding=12, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        eff = self.app_ref.effective_unlocked_level()
        for cfg in ADVENTURE_LEVELS:
            lvl = cfg["level"]
            row = BoxLayout(size_hint_y=None, height=56, spacing=8)
            row.add_widget(Label(text=f"{lvl}. {cfg['title']} — {cfg['boss_name']} (HP {cfg['boss_hp']})"))
            btn = Button(text="Играть", size_hint_x=None, width=120, disabled=(lvl > eff))
            btn.bind(on_release=lambda *a, n=lvl: self.start_level(n))
            row.add_widget(btn)
            grid.add_widget(row)
        sv.add_widget(grid)
        self.overlay.add_widget(sv)

    def show_shop(self):
        self.mode = "shop"
        self._clear_overlay()
        self.overlay.add_widget(self._top_bar("Магазин"))
        sv = ScrollView()
        grid = GridLayout(cols=1, spacing=6, padding=12, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        for t in TANKS:
            owned = self.app_ref.is_tank_owned(t["id"])
            row = BoxLayout(size_hint_y=None, height=48, spacing=8)
            row.add_widget(Label(text=f"{t['name']} [{RARITY_LABELS[t['rarity']]}] HP:{t['hp']} DMG:{t['damage']}"))
            if owned:
                btn = Button(text="Выбрать", size_hint_x=None, width=120)
                btn.bind(on_release=lambda *a, tid=t["id"]: self._select_tank(tid, self.show_shop))
                row.add_widget(btn)
            else:
                btn = Button(text=f"Купить ({t['price_coins']})", size_hint_x=None, width=150)
                btn.bind(on_release=lambda *a, tk_item=t: self._buy_tank(tk_item))
                row.add_widget(btn)
            grid.add_widget(row)
        sv.add_widget(grid)
        self.overlay.add_widget(sv)

    def _select_tank(self, tid, refresh_cb):
        self.app_ref.save["selected_tank"] = tid
        self.app_ref.save_game()
        refresh_cb()

    def _buy_tank(self, tank):
        if self.app_ref.save["coins"] >= tank["price_coins"]:
            self.app_ref.save["coins"] -= tank["price_coins"]
            if tank["id"] not in self.app_ref.save["owned_tanks"]:
                self.app_ref.save["owned_tanks"].append(tank["id"])
            self.app_ref.save["selected_tank"] = tank["id"]
            self.app_ref.save_game()
            self.show_shop()

    def show_crates(self):
        self.mode = "crates"
        self._clear_overlay()
        self.overlay.add_widget(self._top_bar("Ящики"))
        box = BoxLayout(orientation="vertical", padding=18, spacing=12)
        box.add_widget(Label(text=self.status_msg or "Открой ящик!", size_hint_y=None, height=40, color=(0.45, 0.94, 0.86, 1)))
        cols = BoxLayout(spacing=12)
        for key in ("common", "rare", "epic"):
            cfg = CRATES[key]
            card = BoxLayout(orientation="vertical", spacing=8, padding=10)
            card.add_widget(Label(text=f"{cfg['name']}\nВ наличии: {self.app_ref.save['crates'][key]}"))
            b_buy = Button(text=f"Купить ({cfg['price_coins']})", size_hint_y=None, height=46)
            b_buy.bind(on_release=lambda *a, k=key: self._buy_crate(k))
            b_open = Button(text="Открыть", size_hint_y=None, height=46, background_color=(0.16, 0.62, 0.56, 1))
            b_open.bind(on_release=lambda *a, k=key: self._open_crate(k))
            card.add_widget(b_buy)
            card.add_widget(b_open)
            cols.add_widget(card)
        box.add_widget(cols)
        self.overlay.add_widget(box)

    def _buy_crate(self, key):
        price = CRATES[key]["price_coins"]
        if self.app_ref.save["coins"] >= price:
            self.app_ref.save["coins"] -= price
            self.app_ref.save["crates"][key] += 1
            self.app_ref.save_game()
            self.status_msg = f"Куплен {CRATES[key]['name']}!"
            self.show_crates()

    def _open_crate(self, key):
        if self.app_ref.save["crates"][key] <= 0:
            self.status_msg = "Нет ящика в инвентаре!"
            self.show_crates()
            return
        self.app_ref.save["crates"][key] -= 1
        cfg = CRATES[key]
        coins_drop = random.randint(*cfg["coins_range"])
        gems_drop = random.randint(*cfg["gems_range"])
        self.app_ref.save["coins"] += coins_drop
        self.app_ref.save["gems"] += gems_drop
        rarities = list(cfg["weights"].keys())
        weights = list(cfg["weights"].values())
        rolled = random.choices(rarities, weights=weights, k=1)[0]
        tank = random.choice([t for t in TANKS if t["rarity"] == rolled])
        if tank["id"] not in self.app_ref.save["owned_tanks"]:
            self.app_ref.save["owned_tanks"].append(tank["id"])
            t_msg = f"Новый танк: {tank['name']}!"
        else:
            self.app_ref.save["coins"] += 300
            t_msg = f"Дубликат {tank['name']} (+300)"
        self.app_ref.save_game()
        self.status_msg = f"+{coins_drop} монет, +{gems_drop} крист. | {t_msg}"
        self.show_crates()

    def show_garage(self):
        self.mode = "garage"
        self._clear_overlay()
        self.overlay.add_widget(self._top_bar("Гараж (24 машины)"))
        sv = ScrollView()
        grid = GridLayout(cols=3, spacing=8, padding=12, size_hint_y=None)
        grid.bind(minimum_height=grid.setter("height"))
        for t in TANKS:
            owned = self.app_ref.is_tank_owned(t["id"])
            sel = self.app_ref.save["selected_tank"] == t["id"]
            lbl = "ВЫБРАН" if sel else ("Выбрать" if owned else "Закрыт")
            b = Button(text=f"{t['name']}\n{lbl}", size_hint_y=None, height=70, disabled=(not owned and not sel))
            if owned:
                b.bind(on_release=lambda *a, tid=t["id"]: self._select_tank(tid, self.show_garage))
            grid.add_widget(b)
        sv.add_widget(grid)
        self.overlay.add_widget(sv)

    def start_level(self, level_num: int):
        self.mode = "adventure"
        self.current_level = level_num
        self._clear_overlay()
        tank = TANKS_BY_ID[self.app_ref.save["selected_tank"]]
        self.player_x = 180.0
        self.player_y = terrain_y(self.player_x, level_num)
        self.player_max_hp = tank["hp"]
        self.player_hp = tank["hp"]
        self.ammo = MAX_AMMO
        self.reload_timer = 0.0
        self.fire_timer = 0.0
        self.turret_angle = -0.35
        self.recoil_offset = 0.0
        self.camera_x = 0.0
        self.bullets.clear()
        self.enemies.clear()
        self.explosions.clear()
        self.enemies_defeated = 0
        self.boss_spawned = False
        self.spawn_timer = 1.0
        self.level_result = None
        self._build_touch_controls()

    def fire_player(self):
        if self.level_result or self.fire_timer > 0:
            return
        mods = self.app_ref.mods
        tank = TANKS_BY_ID[self.app_ref.save["selected_tank"]]
        if not mods["inf_ammo"]:
            if self.ammo <= 0:
                return
            self.ammo -= 1
            if self.ammo == 0:
                self.reload_timer = RELOAD_TIME
        self.fire_timer = tank["fire_rate"]
        slope = terrain_slope(self.player_x, self.current_level)
        angle = self.turret_angle + math.atan(slope) * 0.45
        dmg = tank["damage"] * mods["damage_mult"]
        speed = 580.0
        bx = self.player_x + math.cos(angle) * 38
        by = (self.player_y - 22) + math.sin(angle) * 38
        self.bullets.append(Bullet(bx, by, math.cos(angle) * speed, math.sin(angle) * speed, dmg, "player", 5, tank["color"]))
        if not mods["no_recoil"]:
            self.recoil_offset = 10.0
            self.player_x -= math.cos(angle) * 5.0

    def _tick(self, dt):
        if self.mode != "adventure":
            return
        if not self.level_result:
            self._update_adventure(dt)
        self._draw_adventure()

    def _update_adventure(self, dt):
        mods = self.app_ref.mods
        tank = TANKS_BY_ID[self.app_ref.save["selected_tank"]]
        lvl_cfg = ADVENTURE_LEVELS[self.current_level - 1]

        if self.fire_timer > 0:
            self.fire_timer = max(0.0, self.fire_timer - dt)
        if mods["god_mode"]:
            self.player_hp = self.player_max_hp
        if mods["inf_ammo"]:
            self.ammo = MAX_AMMO
            self.reload_timer = 0.0
        elif self.reload_timer > 0:
            self.reload_timer -= dt
            if self.reload_timer <= 0:
                self.ammo = MAX_AMMO
        if "fire" in self.keys:
            self.fire_player()

        move = (-1.0 if "left" in self.keys else 0.0) + (1.0 if "right" in self.keys else 0.0)
        self.player_x = max(40.0, self.player_x + move * tank["speed"] * mods["speed_mult"] * dt)
        self.player_y = terrain_y(self.player_x, self.current_level)
        if "up" in self.keys:
            self.turret_angle = max(-1.25, self.turret_angle - 1.7 * dt)
        if "down" in self.keys:
            self.turret_angle = min(0.15, self.turret_angle + 1.7 * dt)
        self.recoil_offset = max(0.0, self.recoil_offset - 35 * dt)

        target_cam = self.player_x - 240
        self.camera_x += (target_cam - self.camera_x) * 0.12

        self.spawn_timer -= dt
        if self.enemies_defeated >= 4 and not self.boss_spawned:
            self.boss_spawned = True
            self.enemies.append(EnemyTank(self.camera_x + WIDTH + 120, self.current_level, is_boss=True, boss_cfg=lvl_cfg))
        elif not self.boss_spawned and self.spawn_timer <= 0 and len(self.enemies) < 2:
            self.enemies.append(EnemyTank(self.camera_x + WIDTH + 90, self.current_level))
            self.spawn_timer = 2.0

        for en in self.enemies[:]:
            dist = en.x - self.player_x
            if dist > 320:
                en.x -= en.speed * dt
            elif dist < 170:
                en.x += en.speed * 0.4 * dt
            en.y = terrain_y(en.x, self.current_level)
            en.fire_cd -= dt
            if en.fire_cd <= 0 and abs(dist) < 820:
                en.fire_cd = 1.25 if en.is_boss else random.uniform(1.8, 2.9)
                self.bullets.append(Bullet(en.x - 26, en.y - 24, -random.uniform(300, 440), -random.uniform(190, 310), en.dmg, "enemy", 7 if en.is_boss else 4, "#ff595e"))

        for b in self.bullets[:]:
            b.vy += GRAVITY * dt
            b.x += b.vx * dt
            b.y += b.vy * dt
            if b.y >= terrain_y(b.x, self.current_level):
                self.explosions.append([b.x, terrain_y(b.x, self.current_level), 18, 0.25])
                b.alive = False
            elif b.owner == "player":
                for en in self.enemies[:]:
                    hit_r = 46 if en.is_boss else 28
                    if abs(b.x - en.x) < hit_r and abs(b.y - (en.y - 18 * en.scale)) < hit_r:
                        en.hp -= b.damage
                        b.alive = False
                        if en.hp <= 0:
                            self.enemies.remove(en)
                            self.app_ref.save["coins"] += 160 if en.is_boss else 65
                            if en.is_boss:
                                self.app_ref.save["coins"] += lvl_cfg["reward_coins"]
                                self.app_ref.save["gems"] += lvl_cfg["reward_gems"]
                                if self.current_level not in self.app_ref.save["completed_levels"]:
                                    self.app_ref.save["completed_levels"].append(self.current_level)
                                if self.current_level >= self.app_ref.save["unlocked_level"] and self.current_level < len(ADVENTURE_LEVELS):
                                    self.app_ref.save["unlocked_level"] = self.current_level + 1
                                self.app_ref.save_game()
                                self.level_result = "win"
                                self._build_touch_controls()
                            else:
                                self.enemies_defeated += 1
                        break
            else:
                if abs(b.x - self.player_x) < 28 and abs(b.y - (self.player_y - 18)) < 24:
                    if not mods["god_mode"]:
                        self.player_hp = max(0, self.player_hp - b.damage)
                    b.alive = False
                    if self.player_hp <= 0:
                        self.app_ref.save_game()
                        self.level_result = "lose"
                        self._build_touch_controls()
            if not b.alive or b.x < self.camera_x - 240 or b.x > self.camera_x + WIDTH + 360:
                if b in self.bullets:
                    self.bullets.remove(b)

        for ex in self.explosions[:]:
            ex[3] -= dt
            if ex[3] <= 0:
                self.explosions.remove(ex)

    def _to_kv_xy(self, wx, wy):
        sx = (wx - self.camera_x) / WIDTH * self.width
        sy = self.height - (wy / HEIGHT * self.height)
        return sx, sy

    def _draw_adventure(self):
        cfg = ADVENTURE_LEVELS[self.current_level - 1]
        sky_col, hill_col, edge_col = BIOME_COLORS[cfg["biome"]]
        self.canvas.clear()
        with self.canvas:
            Color(*sky_col)
            Rectangle(pos=self.pos, size=self.size)

            pts = []
            for sx in range(0, WIDTH + 24, 24):
                wx = sx + self.camera_x
                px, py = self._to_kv_xy(wx, terrain_y(wx, self.current_level))
                pts.extend([px, py])
            pts.extend([self.width, 0, 0, 0])
            Color(*hill_col)
            Polygon(points=pts)

            tank = TANKS_BY_ID[self.app_ref.save["selected_tank"]]
            self._draw_tank_kv(self.player_x, self.player_y, tank["color"], self.turret_angle, 1, 1.0)
            for en in self.enemies:
                self._draw_tank_kv(en.x, en.y, en.color, -0.45, -1, en.scale)

            for b in self.bullets:
                bx, by = self._to_kv_xy(b.x, b.y)
                Color(*hex_to_rgba(b.color))
                Ellipse(pos=(bx - b.radius, by - b.radius), size=(b.radius * 2, b.radius * 2))

            if self.level_result:
                Color(0, 0, 0, 0.6)
                Rectangle(pos=self.pos, size=self.size)

        if self.level_result and not self.overlay.children:
            box = BoxLayout(orientation="vertical", spacing=12, padding=40)
            txt = f"БОСС {cfg['boss_name'].upper()} ПОВЕРЖЕН!" if self.level_result == "win" else "ТАНК УНИЧТОЖЕН"
            box.add_widget(Label(text=txt, font_size="28sp", bold=True))
            b_retry = Button(text="К уровням" if self.level_result == "win" else "Заново", size_hint_y=None, height=54)
            b_retry.bind(on_release=lambda *a: self.show_levels() if self.level_result == "win" else self.start_level(self.current_level))
            box.add_widget(b_retry)
            self.overlay.add_widget(box)

    def _draw_tank_kv(self, wx, wy, color_hex, angle_base, facing, scale):
        sx, sy = self._to_kv_xy(wx, wy)
        w = 48 * scale
        h = 26 * scale
        Color(*hex_to_rgba(color_hex))
        Rectangle(pos=(sx - w / 2, sy), size=(w, h))
        tx = sx + math.cos(angle_base) * 34 * scale * facing
        ty = sy + h - math.sin(angle_base) * 34 * scale
        Color(0.92, 0.92, 0.92, 1)
        Line(points=[sx, sy + h * 0.75, tx, ty], width=max(2, 3 * scale))


class HillsOfSteelApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.save_path = None
        self.mods_path = None
        self.save = json.loads(json.dumps(DEFAULT_SAVE))
        self.mods = DEFAULT_MODS.copy()
        self._code_buf = ""
        self.board = None

    def build(self):
        data_dir = Path(self.user_data_dir)
        data_dir.mkdir(parents=True, exist_ok=True)
        self.save_path = data_dir / "player_save.json"
        self.mods_path = data_dir / "mod_state.json"
        self._load_files()
        Window.bind(on_key_down=self._on_key_down, on_key_up=self._on_key_up)
        self.board = GameBoard(self)
        return self.board

    def _load_files(self):
        try:
            data = json.loads(self.save_path.read_text(encoding="utf-8"))
            self.save = {**DEFAULT_SAVE, **data, "crates": {**DEFAULT_SAVE["crates"], **data.get("crates", {})}}
        except Exception:
            self.save = json.loads(json.dumps(DEFAULT_SAVE))
        try:
            mdata = json.loads(self.mods_path.read_text(encoding="utf-8"))
            self.mods = {**DEFAULT_MODS, **mdata}
        except Exception:
            self.mods = DEFAULT_MODS.copy()

    def save_game(self):
        if self.save_path:
            self.save_path.write_text(json.dumps(self.save, indent=2, ensure_ascii=False), encoding="utf-8")

    def save_mods(self):
        if self.mods_path:
            self.mods_path.write_text(json.dumps(self.mods, indent=2, ensure_ascii=False), encoding="utf-8")

    def effective_unlocked_level(self) -> int:
        return len(ADVENTURE_LEVELS) if self.mods.get("unlock_all_levels") else self.save["unlocked_level"]

    def is_tank_owned(self, tank_id: str) -> bool:
        return True if self.mods.get("unlock_all_tanks") else (tank_id in self.save["owned_tanks"])

    def owned_count(self) -> int:
        return len(TANKS) if self.mods.get("unlock_all_tanks") else len(self.save["owned_tanks"])

    def open_mod_menu(self):
        ModMenuPopup(self).open()

    def refresh_current_screen(self):
        if not self.board:
            return
        if self.board.mode == "menu":
            self.board.show_main_menu()
        elif self.board.mode == "levels":
            self.board.show_levels()
        elif self.board.mode == "garage":
            self.board.show_garage()
        elif self.board.mode == "shop":
            self.board.show_shop()

    def _on_key_down(self, _win, key, _scancode, codepoint, _mod):
        if codepoint and codepoint.isdigit():
            self._code_buf = (self._code_buf + codepoint)[-len(SECRET_CODE):]
            if self._code_buf == SECRET_CODE:
                self._code_buf = ""
                self.open_mod_menu()
                return
        if not self.board or self.board.mode != "adventure":
            return
        if key in (97, 276):
            self.board.keys.add("left")
        elif key in (100, 275):
            self.board.keys.add("right")
        elif key in (119, 273):
            self.board.keys.add("up")
        elif key in (115, 274):
            self.board.keys.add("down")
        elif key == 32:
            self.board.keys.add("fire")
            self.board.fire_player()
        elif key == 27:
            self.board.show_levels()

    def _on_key_up(self, _win, key, _scancode):
        if not self.board:
            return
        if key in (97, 276):
            self.board.keys.discard("left")
        elif key in (100, 275):
            self.board.keys.discard("right")
        elif key in (119, 273):
            self.board.keys.discard("up")
        elif key in (115, 274):
            self.board.keys.discard("down")
        elif key == 32:
            self.board.keys.discard("fire")


if __name__ == "__main__":
    HillsOfSteelApp().run()
