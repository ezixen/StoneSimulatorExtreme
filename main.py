import kivy
import os
import platform
import json
import random
import logging
import time
import math
import sys
import re
from kivy.app import App
from kivy.core.window import Window
from kivy.uix.widget import Widget
from kivy.uix.boxlayout import BoxLayout
from kivy.properties import (
	ObjectProperty,
	NumericProperty,
	ListProperty,
	StringProperty,
	BooleanProperty,
)
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.event import EventDispatcher
from kivy.core.audio import SoundLoader
from kivy.uix.screenmanager import ScreenManager, Screen, SwapTransition
from kivy.core.image import Image as CoreImage
from kivy.graphics import Rectangle, Color
from kivy.uix.label import Label
from kivy.core.text import LabelBase
from kivy.uix.image import Image
from kivy.uix.textinput import TextInput
from kivy.uix.button import Button
from kivy.utils import get_color_from_hex
from kivy.utils import hex_colormap
from kivy.utils import platform as kivy_platform
from kivy.metrics import sp
from kivy.resources import resource_add_path
from kivy.config import Config
from kivy.core.window import Window
from kivymd.app import MDApp
from kivymd.uix.screen import MDScreen
from kivymd.uix.label import MDLabel
from kivymd.uix.list import MDListItem, MDListItemHeadlineText, MDList
from kivymd.uix.selectioncontrol import MDCheckbox
from kivymd.uix.floatlayout import MDFloatLayout
from kivymd.uix.button import MDButton, MDButtonText, MDIconButton
from kivymd.uix.slider import MDSlider
from kivymd.font_definitions import fonts
from random import randint, sample, choice, shuffle
from math import sqrt
from markupsafe import Markup
from utils import load_scores_for_stone_and_map
from plyer import accelerometer, gyroscope
#from jnius import autoclass
from typing import List, Dict, Any

Window.show_profiler = True

logging.basicConfig(level=logging.DEBUG, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger('kivy')
logger.setLevel(logging.DEBUG)

kivy.require("2.3.1")

def sanitize_filename(filename):
	return re.sub(r'[^a-zA-Z0-9_\-]', '_', filename)

Builder.load_file("Stoner.kv")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
resource_add_path(os.path.join(BASE_DIR, "assets", "fonts"))

EmojiJsonPath = os.path.join(BASE_DIR, "assets", "emoji.json")
Courierpath = os.path.join(BASE_DIR, "assets", "fonts", "CourierNew-Regular.ttf")
#Notopath = os.path.join(BASE_DIR, "assets", "fonts", "NotoColorEmoji.ttf")
Segui3dpath = os.path.join(BASE_DIR, "assets", "fonts", "seguiemj-1.45-3d.ttf")
#SYSTEM_NOTO_PATH = "/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf"

LabelBase.register(name='Courier', fn_regular=Courierpath)
#LabelBase.register(name='NotoCE', fn_regular=Notopath)
LabelBase.register(name='Segui3d', fn_regular=Segui3dpath)
#LabelBase.register(name='Noto', fn_regular=SYSTEM_NOTO_PATH)

PLAYER_NAME_FILE = os.path.join(BASE_DIR, "player_name.json")

class SkipApp(MDApp):
    print("Starting the application")
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        print(f"Platform detected by kivy.utils.platform: {kivy_platform}")
        self.sensor_events = SensorEvent()
        self.sensor_data = SensorData()
        self.player_name = self.load_player_name()

    def build(self):
        
        self.theme_cls.primary_palette = "Red"
        self.theme_cls.secondary_palette = "Lawngreen"
        self.theme_cls.theme_style = "Dark"
        
        self.theme_cls.font_styles["Courier"] = {
            "large": {
                "line-height": 1.52,
                "font-name": "Courier",
                "font-size": sp(40),
            },
            "medium": {
                "line-height": 1.44,
                "font-name": "Courier",
                "font-size": sp(36),
            },
            "small": {
                "line-height": 1.36,
                "font-name": "Courier",
                "font-size": sp(24),
            },
        }

        self.theme_cls.font_styles["NotoCE"] = {
            "large": {
                "line-height": 1.52,
                "font-name": "NotoCE",
                "font-size": sp(40),
            },
            "medium": {
                "line-height": 1.44,
                "font-name": "NotoCE",
                "font-size": sp(36),
            },
            "small": {
                "line-height": 1.36,
                "font-name": "NotoCE",
                "font-size": sp(24),
            },
        }
        
        self.theme_cls.font_styles["Segui3d"] = {
            "large": {
                "line-height": 1.52,
                "font-name": "Segui3d",
                "font-size": sp(40),
            },
            "medium": {
                "line-height": 1.44,
                "font-name": "Segui3d",
                "font-size": sp(36),
            },
            "small": {
                "line-height": 1.36,
                "font-name": "Segui3d",
                "font-size": sp(24),
            },
        }
        
        self.background_music_files = [os.path.join(BASE_DIR, "assets", "sounds", f"background_music{i}.ogg") for i in range(1, 3)]
        self.current_music_index = 0
        self.background_music = None

        Clock.schedule_once(lambda dt: self.load_next_music(), 0.675)
        
        sm = ScreenManager()

        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(GameScreen(name="game"))
        sm.add_widget(ResultScreen(name="result"))
        sm.add_widget(SettingsScreen(name="settings"))
        sm.add_widget(HighScoresScreen(name="high_scores"))
        sm.add_widget(ScoreDisplay(name="score_display"))
        sm.add_widget(PondScoresScreen(name="pond_scores"))
        sm.add_widget(RiverScoresScreen(name="river_scores"))
        sm.add_widget(OceanScoresScreen(name="ocean_scores"))

        sm.transition = SwapTransition()

        if kivy_platform == 'android':
            game_screen = sm.get_screen('game')
            game_screen.register_event_type('on_accelerometer')
            game_screen.register_event_type('on_gyroscope')
            game_screen.bind(on_accelerometer=self.sensor_events.on_accelerometer)
            game_screen.bind(on_gyroscope=self.sensor_events.on_gyroscope)
        
        Window.rotation = 0
        layout = BoxLayout()
        return sm
     
    def load_player_name(self):
        if os.path.exists(PLAYER_NAME_FILE):
            try:
                with open(PLAYER_NAME_FILE, 'r') as file:
                    return json.load(file).get('name', 'ezixen')
            except json.JSONDecodeError:
                print("Error decoding player name JSON file. Using default name.")
        return "ezixen"

    def save_player_name(self, name):
        try:
            with open(PLAYER_NAME_FILE, 'w') as file:
                json.dump({'name': name}, file)
        except Exception as e:
            print(f"Failed to save player name: {e}")

    def on_request_permissions_result(self, permissions, results):
        for perm, result in zip(permissions, results):
            if result:
                print(f"Permission {perm} granted")
            else:
                print(f"Permission {perm} denied")

    def load_next_music(self):
        if self.background_music_files:
            if self.background_music:
                self.background_music.stop()

            self.current_music_index = random.randint(0, len(self.background_music_files) - 1)
            self.background_music = SoundLoader.load(self.background_music_files[self.current_music_index])
            if self.background_music:
                self.background_music.loop = True
                self.background_music.volume = 0.125
                self.background_music.play()

    def save_scores(self, scores, filename):
        sanitized_filename = sanitize_filename(filename)
        file_path = os.path.join(BASE_DIR, sanitized_filename)
        if not os.path.exists(file_path):
            try:
                with open(file_path, 'w') as file:
                    json.dump([], file)
            except Exception as e:
                print(f"Failed to create score file {sanitized_filename}: {e}")
                return
        try:
            with open(file_path, 'w') as file:
                json.dump(scores, file)
        except Exception as e:
            print(f"Failed to save scores to {sanitized_filename}: {e}")

    def load_scores(self, filename):
        sanitized_filename = sanitize_filename(filename)
        try:
            with open(sanitized_filename, 'r') as file:
                return json.load(file)
        except FileNotFoundError:
            return []
        except json.JSONDecodeError:
            print(f"Error decoding JSON from {sanitized_filename}")
            return []

    def on_start(self):
        print(f"Platform detection at start: {kivy_platform}")
        self.is_android = kivy_platform == 'android'
        print(f"Is Android: {self.is_android}")
    
        if self.is_android:
            print("Running on Android")
            try:
                from android.permissions import request_permissions, Permission, check_permission
                permissions_to_request = [
                    Permission.READ_DEVICE_CONFIG,
                    Permission.ACCESS_FINE_LOCATION,
                    Permission.ACCESS_COARSE_LOCATION,
                    Permission.ACTIVITY_RECOGNITION,
                    Permission.ACCESS_WIFI_STATE,
                    Permission.ACCESS_NETWORK_STATE,
                    Permission.WRITE_EXTERNAL_STORAGE,
                    Permission.READ_EXTERNAL_STORAGE,
                    Permission.BODY_SENSORS,
                    Permission.VIBRATE,
                    Permission.INTERNET
                ]
                request_permissions(permissions_to_request)
                print("All permissions requested")
                for perm in permissions_to_request:
                    granted = check_permission(perm)
                    print(f"{perm}: {'Granted' if granted else 'Not Granted'}")
                self.sensor_events.initialize_sensors()
                self.sensor_data.start_sensors()
            except AttributeError as e:
                print("Permissions module error: {e}")
                self.sensor_data.start_sensors()
        else:
            print("Not on Android, using mock sensors.")
            self.sensor_events.accelerometer = MockSensor()
            self.sensor_events.gyroscope = MockSensor()
                    
class SensorData(Widget):
    accel_data = ListProperty([0, 0, 0])
    gyro_data = ListProperty([0, 0, 0])

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.start_sensors()
        Clock.schedule_interval(self.update_sensors, 1.0 / 60.0)  # 60 FPS for smooth updates

    def start_sensors(self):
        if kivy_platform == 'android':
            try:
                accelerometer.enable()
                gyroscope.enable()
                print("Sensors enabled.")
                accel_test = accelerometer.acceleration
                gyro_test = gyroscope.orientation
                print(f"Initial accel: {accel_test}, gyro: {gyro_test}")
            except Exception as e:
                print(f"Failed to enable sensors: {e}")

    def update_sensors(self, dt):
        if kivy_platform == 'android':
            try:
                accel = accelerometer.acceleration
                gyro = gyroscope.orientation
                if accel is not None:
                    self.accel_data = accel[:3]
                else:
                    print("Accelerometer data is None")
                if gyro is not None:
                    self.gyro_data = gyro[:3]
                else:
                    print("Gyroscope data is None")
                print(f"Accel Data: {self.accel_data}, Gyro Data: {self.gyro_data}")
            except Exception as e:
                print(f"Error reading sensor data: {e}")

class MockSensor:
    
    def __init__(self):
        if kivy_platform != 'android':
            self.acceleration = [0.0, 0.0, 0.0]
            self.orientation = [0.0, 0.0, 0.0]
            self.throw_phase = 0

    def enable(self):
        pass

    def simulate_sensors(self):
        if kivy_platform != 'android':
            self.throw_phase += 1
            if self.throw_phase < 10:
                return {
                    'acceleration': [random.uniform(125, 250), random.uniform(125, 250), random.uniform(-75, 75)],
                    'orientation': [random.uniform(-60, 60) for _ in range(3)]
                }
            elif self.throw_phase < 20:
                return {
                    'acceleration': [random.uniform(325, 750), random.uniform(325, 750), random.uniform(-250, 250)],
                    'orientation': [random.uniform(-45, 45) for _ in range(3)]
                }
            else:
                self.throw_phase = 0
                return {
                    'acceleration': [random.uniform(-25, 25) for _ in range(3)],
                    'orientation': [random.uniform(-15, 15) for _ in range(3)]
                }

class SensorEvent(EventDispatcher):
    __events__ = ('on_accelerometer', 'on_gyroscope')

    def __init__(self):
        super().__init__()
        self.initialize_sensors()

    def initialize_sensors(self):
        if kivy_platform == 'android':
            try:
                self.accelerometer = accelerometer
                self.gyroscope = gyroscope
                print("Sensors enabled.")
            except NotImplementedError:
                print("Sensors not implemented on this platform. Using mock sensors.")
                self.accelerometer = MockSensor()
                self.gyroscope = MockSensor()
        else:
            print("Not on Android, using mock sensors.")
            self.accelerometer = MockSensor()
            self.gyroscope = MockSensor()

    def on_accelerometer(self, instance, value):        		
        self.dispatch('on_accelerometer', value)        
        print("Accelerometer dispatched.")

    def on_gyroscope(self, instance, value):
        self.dispatch('on_gyroscope', value)
        print("Gyroscope dispatched.")
    
    def get_sensor_data(self):
        if isinstance(self.accelerometer, MockSensor):
            return self.accelerometer.simulate_sensors()
        else:
            return {
                'acceleration': self.accel_data,
                'orientation': self.gyro_data
            }

class BaseClass(MDScreen):
	def on_enter(self):
		app = MDApp.get_running_app()
		self.player_name = app.player_name

	map_images = ListProperty([
		os.path.join(BASE_DIR, "assets", "images", "map1.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map2.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map3.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map4.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map5.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map6.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map7.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map8.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map9.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map10.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map11.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map12.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map13.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map14.jpg"),
        os.path.join(BASE_DIR, "assets", "images", "map15.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map16.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map17.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map18.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map19.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map20.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map21.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map22.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map23.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map24.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map25.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map26.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map27.jpg"),
		os.path.join(BASE_DIR, "assets", "images", "map28.jpg"),
        os.path.join(BASE_DIR, "assets", "images", "map29.jpg"),
        os.path.join(BASE_DIR, "assets", "images", "map30.jpg"),
        os.path.join(BASE_DIR, "assets", "images", "map31.jpg"),
        os.path.join(BASE_DIR, "assets", "images", "map32.jpg"),
        os.path.join(BASE_DIR, "assets", "images", "map33.jpg"),
        os.path.join(BASE_DIR, "assets", "images", "map34.jpg"),
	])

	map_image = StringProperty(os.path.join(BASE_DIR, "assets", "images", "map1.jpg"))
	map_type = StringProperty("map1")
	current_map = NumericProperty(0)
	stone_image = StringProperty(os.path.join(BASE_DIR, "assets", "images", "stones", "stone1.jpg"))
	stone_type = StringProperty("stone1")
	stone = ObjectProperty(None)
	default_stone = NumericProperty(1)
	randomize_stone = BooleanProperty(True)
	_updating_randomize = BooleanProperty(False)
	total_games = NumericProperty(34)
	current_game = NumericProperty(1)
	judges = ListProperty([])
	score = NumericProperty(0)
	skips = NumericProperty(0)
	distance = NumericProperty(0)
	style_points = NumericProperty(0)
	total_score = NumericProperty(0)
	difficulty = NumericProperty(1)
	comments = StringProperty("")
	score_details = StringProperty("")
	player_name = StringProperty()
	music_enabled = BooleanProperty(False)
	music_volume = NumericProperty(7.8125)
	skip_bonus = NumericProperty(0)
  
	def set_default_stone(self, stone_number):
		self.default_stone = stone_number
		self.stone_type = f"stone{stone_number}"
		self.stone_image = os.path.join(BASE_DIR, "assets", "images", "hands", f"hand{stone_number}.png")
		self.difficulty = stone_number

	def setup_environment(self):

		if not self.randomize_stone:
			self.stone_image = os.path.join(BASE_DIR, "assets", "images", "hands", f"hand{self.default_stone}.png")
			self.stone_type = f"stone{self.default_stone}"
			self.difficulty = self.default_stone
		else:
			stone_num = randint(1, 5)
			self.stone_type = f"stone{stone_num}"
			self.stone_image = os.path.join(BASE_DIR, "assets", "images", "stones", f"stone{stone_num}.jpg")
			self.difficulty = stone_num

	def init_judges(self):
		judge_images = os.listdir(os.path.join(BASE_DIR, "assets", "judges"))
		selected_judges = sample(judge_images, min(3, len(judge_images)))
		self.judges = [
			Image(
				source=os.path.join(BASE_DIR, "assets", "judges", judge_img),
				pos_hint={'x': 0.05 + (i * 0.3), 'y': 0.1},
				size_hint=(0.3, 0.3)
			)
			for i, judge_img in enumerate(selected_judges)
		]
		return self.judges

	def next_map(self):
		self.current_map = (self.current_map + 1) % len(self.map_images)
		self.map_image = self.map_images[self.current_map]
		self.setup_environment()

	def display_results(self):
		cheer_sound = SoundLoader.load(os.path.join(BASE_DIR, "assets", "sounds", "cheer.ogg"))
		if cheer_sound:
			cheer_sound.play()
			cheer_sound.volume = 0.125

		self.score = self.total_score
		player_name = getattr(self, 'player_name', 'Unknown Player')
		score_entry = {"name": self.player_name, "score": self.score}
		self.save_score_for_stone_and_map(score_entry)
		self.manager.current = "result"

	def load_scores_for_stone_and_map(self, stone_type: str, map_type: str) -> List[Dict[str, Any]]:
		return load_scores_for_stone_and_map(self.stone_type, self.map_type)

	def save_score_for_stone_and_map(self, score):
		app = MDApp.get_running_app()
		filename = f"scores_{self.stone_type}_{self.map_type}.json"
		if not os.path.exists(filename):
			with open(filename, 'w') as f:
				json.dump([], f)
		scores = app.load_scores(filename)
		scores.append(score)
		scores.sort(key=lambda x: x['score'], reverse=True)
		app.save_scores(scores, filename)
   
	def next_adventure(self, instance):
		if hasattr(self, 'next_button') and self.next_button.parent:
			self.layout.remove_widget(self.next_button)
		self.manager.current = "game"
	
	def go_to_menu(self, instance):
		self.current_game = 1
		self.current_map = 0
		self.manager.current = "menu"
		if hasattr(self, 'menu_button') and self.menu_button.parent:
			self.layout.remove_widget(self.menu_button)

class GameScreen(BaseClass):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bg = None
        self.sensor_events = MDApp.get_running_app().sensor_events
        self.sensor_data = MDApp.get_running_app().sensor_data
        self.is_reading = False
        self.reading_start_time = None
        self.collected_data = {'accel': [], 'gyro': []}
        self.prev_magnitude = 0.0
        self.throw_detected = False  
        self.sensor_buffer = {'accel': [], 'gyro': []} 
        self.buffer_duration = 0.25
        
    def on_enter(self):
        self.map_image = self.map_images[self.current_map]
        self.setup_environment()
        self.setup_throw_button()
        splash_sound = SoundLoader.load(os.path.join(BASE_DIR, "assets", "sounds", "splash.ogg"))
        if splash_sound:
            try:
                splash_sound.play()
            except Exception as e:
                print(f"Error playing splash sound: {e}")
        self.bind_sensor_events()
        self.is_reading = False
        self.prev_magnitude = 0.0
        self.throw_detected = False
        Clock.schedule_interval(self.buffer_sensor_data, 1/60.0)
        Clock.schedule_interval(self.check_for_throw, 1/60.0)

    def buffer_sensor_data(self, dt):
        current_time = time.time()
        accel_data = self.sensor_data.accel_data[:3]
        gyro_data = self.sensor_data.gyro_data[:3]
        self.sensor_buffer['accel'].append((current_time, accel_data))
        self.sensor_buffer['gyro'].append((current_time, gyro_data))
        self.sensor_buffer['accel'] = [(t, d) for t, d in self.sensor_buffer['accel'] if current_time - t <= self.buffer_duration]
        self.sensor_buffer['gyro'] = [(t, d) for t, d in self.sensor_buffer['gyro'] if current_time - t <= self.buffer_duration]

    def check_for_throw(self, dt):
        if not self.is_reading and not self.throw_detected:
            accel_magnitude = sum(x**2 for x in self.sensor_data.accel_data) ** 0.5  # **5 is an Acceleration multiplier
            delta_magnitude = abs(accel_magnitude - self.prev_magnitude)
            print(f"Accel magnitude: {accel_magnitude:.2f}, Delta: {delta_magnitude:.2f}")
            if delta_magnitude > 12.5:  #Ignore movement sensitivity 
                print("Throw detected!")
                self.start_reading()
            self.prev_magnitude = accel_magnitude

    def start_reading(self):
        if not self.is_reading and not self.throw_detected:
            self.is_reading = True
            self.throw_detected = True
            self.reading_start_time = time.time()
            self.collected_data['accel'] = [data for _, data in self.sensor_buffer['accel']]
            self.collected_data['gyro'] = [data for _, data in self.sensor_buffer['gyro']]
            print(f"Starting sensor data collection with pre-throw samples - Accel: {len(self.collected_data['accel'])}, Gyro: {len(self.collected_data['gyro'])}")
            Clock.schedule_once(self.stop_reading, 0.5)

    def stop_reading(self, dt):
        if self.is_reading:
            self.is_reading = False
            elapsed = time.time() - self.reading_start_time
            print(f"Stopping sensor data collection. Elapsed: {elapsed:.2f}s, "
                  f"Accel samples: {len(self.collected_data['accel'])}, "
                  f"Gyro samples: {len(self.collected_data['gyro'])}")
            self.calculate_throw_from_data()
            if hasattr(self, 'throw_button') and self.throw_button.parent:
                self.remove_widget(self.throw_button)
            self.display_results()

    def bind_sensor_events(self):
        self.bind(on_accelerometer=self.on_accelerometer)
        self.bind(on_gyroscope=self.on_gyroscope)
        print("Sensor events bound in GameScreen")

    def on_accelerometer(self, value):
        if self.is_reading:
            self.collected_data['accel'].append(value[:3])
            print(f"Collected accel: {value[:3]}, Samples: {len(self.collected_data['accel'])}")

    def on_gyroscope(self, instance, value):
        if self.is_reading:
            self.collected_data['gyro'].append(value[:3])
            print(f"Collected gyro: {value[:3]}, Samples: {len(self.collected_data['gyro'])}")

    def calculate_throw_from_data(self):
        print(f"Calculating throw with accel samples: {len(self.collected_data['accel'])}, "
              f"gyro samples: {len(self.collected_data['gyro'])}")
        if not self.collected_data['accel'] or not self.collected_data['gyro']:
            print("No significant data collected for throw")
            self.skips = 0
            self.distance = 0
            self.style_points = 0
            self.total_score = 0
            skip_bonus =  0
            self.score_details = "No data collected"
            return
        
        print(f"Sample accel data: {self.collected_data['accel'][:5]}")
        print(f"Sample gyro data: {self.collected_data['gyro'][:5]}")

        avg_accel = [sum(x) / len(self.collected_data['accel']) for x in zip(*self.collected_data['accel'])]
        avg_gyro = [sum(x) / len(self.collected_data['gyro']) for x in zip(*self.collected_data['gyro'])]
        print(f"Avg accel (m/s²): {avg_accel}, Avg gyro (deg/s): {avg_gyro}")

        force = sqrt(sum([a ** 2 for a in avg_accel])) - 9.81
        force = max(force, 0) * 10  #Acceleration multiplier
        print(f"Force (m/s²): {force:.2f}")

        angle_rad = math.radians(sqrt(sum([g ** 2 for g in avg_gyro])))
        print(f"Angle (rad): {angle_rad:.2f}")

        throw_time = 0.5
        initial_velocity = force * throw_time
        self.distance = initial_velocity * throw_time * abs(math.cos(angle_rad))
        
        angle_rad = sqrt(sum([g ** 2 for g in avg_gyro]))
        self.skips = int((force * abs(math.sin(angle_rad))) / (self.difficulty * 2) )
        skip_bonus = int(1.125 ** self.skips)  # Exponential bonus for skips
        spin_factor = min(1.0, angle_rad / 1.57)  # Cap at ~90° (π/2 radians)
        self.style_points = int(1024 * spin_factor * force)
        self.total_score = self.skips + self.style_points + skip_bonus * 16

        self.skips = max(self.skips, 0)
        self.distance = max(self.distance, 0)
        skip_bonus = max(skip_bonus, 0)
        self.style_points = max(self.style_points, 0)
        self.total_score = max(self.total_score, 0)

        self.score_details = f"{self.skips} skips, {self.distance:.2f} meters! Style & bonus points: {self.style_points}, {skip_bonus}."
        print(f"Scores - Skips: {self.skips}, Distance: {self.distance:.2f}, Style: {self.style_points}, Bonus: {skip_bonus}, Total: {self.total_score}")

    def setup_environment(self):
        if hasattr(self, 'stone') and self.stone.parent:
            self.remove_widget(self.stone)
        if hasattr(self, 'bg') and self.bg in self.canvas.children:
            self.canvas.remove(self.bg)
        if self.randomize_stone:
            self.stone_image = self.choose_stone_image()
        self.stone = Image(
            source=os.path.join(BASE_DIR, self.stone_image),
            size_hint=(0.2, 0.2),
            pos_hint={'center_x': 0.5, 'center_y': 0.1}
        )
        with self.canvas.before:
            self.bg = Rectangle(source=self.map_image, pos=self.pos, size=Window.size)
        self.add_widget(self.stone)

    def choose_stone_image(self):
        stone_images = [os.path.join(BASE_DIR, "assets", "images", "hands", f"hand{i}.png") for i in range(1, 5)]
        stone = choice(stone_images)
        self.difficulty = int(os.path.basename(stone).split('hand')[1].split('.')[0])
        return stone

    def setup_throw_button(self):
        if isinstance(MDApp.get_running_app().sensor_events.accelerometer, MockSensor):
            if not hasattr(self, 'throw_button') or not self.throw_button.parent:
                self.throw_button = MDButton(
                    style="outlined", size_hint=(0.2, 0.1), pos_hint={'center_x': 0.5, 'center_y': 0.1}
                )
                self.throw_button.line_color = (1, 0, 0, 1)
                button_text = MDButtonText(text="Throw")
                self.throw_button.add_widget(button_text)
                self.throw_button.bind(on_release=self.simulate_throw)
                self.add_widget(self.throw_button)
        else:
            print("Using real sensor data")

    def simulate_throw(self, instance):
        mock_data = MDApp.get_running_app().sensor_events.get_sensor_data()
        self.is_reading = True
        self.collected_data['accel'].append(mock_data['acceleration'])
        self.collected_data['gyro'].append(mock_data['orientation'])
        self.is_reading = False
        self.calculate_throw_from_data()
        self.display_results()

    def on_size(self, *args):
        if self.bg is not None:
            self.bg.size = (int(self.size[0]), int(self.size[1]))

    def on_leave(self):
        Clock.unschedule(self.check_for_throw)
        Clock.unschedule(self.buffer_sensor_data)
        if hasattr(self, 'stone') and self.stone.parent:
            self.remove_widget(self.stone)
        if hasattr(self, 'bg') and self.bg in self.canvas.children:
            self.canvas.remove(self.bg)
        if hasattr(self, 'throw_button') and self.throw_button.parent:
            self.remove_widget(self.throw_button)

class ResultScreen(BaseClass):
    def __init__(self, **kwargs):
        super(ResultScreen, self).__init__(**kwargs)
        self.layout = MDFloatLayout()
        self.add_widget(self.layout)

        try:
            with open(EmojiJsonPath, 'r', encoding='utf-8') as f:
                self.emoji_data = set(json.load(f))
            print(f"Loaded emoji.json with {len(self.emoji_data)} entries")
        except Exception as e:
            print(f"Failed to load emoji.json: {e}")

            self.emoji_data = set()
            for comment in judge_comments:

                self.emoji_data.update([char for char in comment if ord(char) > 127 and char not in 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789.?/\~!@#$%&*():"|'])
            print(f"Fallback emoji set: {len(self.emoji_data)} emojis")

        print(f"Courier path: {Courierpath}, Exists: {os.path.exists(Courierpath)}")
        #print(f"NotoCE path: {Notopath}, Exists: {os.path.exists(Notopath)}")
        print("ResultScreen initialized")

    def on_enter(self):
        print("Entering ResultScreen")
        super().on_enter()
        self.comments = ""
        game_screen = self.manager.get_screen("game")
        if game_screen:
            self.score = game_screen.total_score
            self.score_details = game_screen.score_details
            self.display_judges()
            self.update_ui()
        else:
            print("Error: Game screen not found")

        if self.current_game < self.total_games:
            self.current_game += 1
            game_screen.next_map()
        else:
            self.current_map = 0
        print("on_enter completed")

    def update_ui(self):
        print("Updating UI")
        try:
            self.ids.score_value.text = f"{self.player_name}'s score: {self.score}"
            self.ids.scores_text.text = self.score_details
            self.ids.comments_text.text = self.comments
            print(f"Comments text font: {self.ids.comments_text.font_name}, Size: {self.ids.comments_text.font_size}")
            print("ResultScreen UI updated successfully")
        except AttributeError as e:
            print(f"Error updating UI: {e}")

    def display_judges(self):
        print("Displaying judges")
        for judge in self.judges:
            if judge.parent:
                judge.parent.remove_widget(judge)
        self.judges = self.init_judges()
        print("Judges initialized")
        for judge in self.judges:
            self.layout.add_widget(judge)
        print("Judges added to layout")

        available_comments = judge_comments.copy()
        selected_comments = sample(judge_comments, min(3, len(judge_comments)))
        print("Selected Judge Comments:", selected_comments)

        formatted_comments = []
        for comment in selected_comments:
            text_buffer = ""
            emoji_buffer = ""
            formatted = ""

            for char in comment:
                if char in self.emoji_data:
                    
                    if text_buffer:
                        formatted += f"[font=Courier]{text_buffer}[/font]"
                        text_buffer = ""
                    emoji_buffer += char
                else:

                    if emoji_buffer:
                        font = 'Segui3d' if 'Segui3d' in LabelBase._fonts else 'Courier'
                        formatted += f"[font={font}]{emoji_buffer}[/font]"
                        emoji_buffer = ""
                    text_buffer += char

            if text_buffer:
                formatted += f"[font=Courier]{text_buffer}[/font]"
            if emoji_buffer:
                font = 'Segui3d' if 'Segui3d' in LabelBase._fonts else 'Courier'
                formatted += f"[font={font}]{emoji_buffer}[/font]"

            formatted_comments.append(formatted)
            print(f"Formatted comment: {formatted}")

        self.comments = "\n".join(formatted_comments)
        self.ids.comments_text.text = self.comments
        print("Comments text set successfully")
        
        self.clear_buttons()
        print("Buttons cleared")
        if self.current_game < self.total_games:
            self.show_next_button()
            self.show_menu_button()
        else:
            self.end_menu_button()

    def clear_buttons(self):
        if hasattr(self, 'next_button') and self.next_button.parent:
            self.layout.remove_widget(self.next_button)
        if hasattr(self, 'menu_button') and self.menu_button.parent:
            self.layout.remove_widget(self.menu_button)

    def show_next_button(self):
        self.next_button = MDButton(
            style="outlined",
            size_hint=(0.2, 0.1),
            pos_hint={'center_x': 0.5, 'center_y': 0.95}
        )
        self.next_button.line_color = (1, 0, 0, 1)
        button_text = MDButtonText(text="Next Adventure")
        self.next_button.add_widget(button_text)
        self.next_button.bind(on_release=self.next_adventure)
        self.layout.add_widget(self.next_button)
        print("Next button added to layout")

    def show_menu_button(self):
        self.menu_button = MDButton(
            style="outlined",
            size_hint=(0.2, 0.1),
            pos_hint={'center_x': 0.1, 'center_y': 0.95}
        )
        self.menu_button.line_color = (1, 0, 0, 1)
        button_text = MDButtonText(text="Back to Menu")
        self.menu_button.add_widget(button_text)
        self.menu_button.bind(on_release=self.go_to_menu)
        self.layout.add_widget(self.menu_button)
        
    def end_menu_button(self):
        self.menu_button = MDButton(
            style="outlined",
            size_hint=(0.2, 0.1),
            pos_hint={'center_x': 0.1, 'center_y': 0.95}
        )
        self.menu_button.line_color = (1, 0, 0, 1)
        button_text = MDButtonText(text="Back to Menu")
        self.menu_button.add_widget(button_text)
        self.menu_button.bind(on_release=self.end_to_menu)
        self.layout.add_widget(self.menu_button)

    def next_adventure(self, instance):
        self.manager.current = "game"

    def go_to_menu(self, instance):
        self.manager.current = "menu"
    
    def end_to_menu(self, instance):
        self.current_game = 1
        self.current_map = 0
        self.manager.current = "menu"

    def on_leave(self):
        for judge in self.judges:
            if judge.parent:
                judge.parent.remove_widget(judge)
        self.judges = []
        self.clear_buttons()
              
judge_comments = [
	"Out of this world!🌌",
	"You made it!🥳",
    "As splashy as it gets!💦",
	"You rock!🐝",
	"Stellar spin!💫",
	"You're on fire! Get in the water quick!🔥",
	"Is that all You got?🌍",
	"I've seen better from a fish.🐟",
	"Dwayne is so jealous right now!🕴️",
	"Don't stop spamming rocks!🌊",
	"Try again...🤦‍♂️",
	"Throw the first stone already!🤡",
	"Stoner's delight...☁️", #😶‍🌫️
	"Stone age, Baby! :)",
	"Astonishing skills!🥷",
	"Do it again❣️",
	"You are the arch-nightmare of all fish!🪦",
	"You'll never get that rock back!🏌️‍♂️",
	"Waverider!🏄‍♀️",
	"I wish rocks could swim!🏊",
	"Apple will include this game on every phone! 🍏",
	"Saving the Human race one broken phone at a time!📵",
	"Quick, call 911, an octopus stole my phone!🐙",
	"Call me when You're drunk, Stone!📞",
	"Olympic skipping!🏁",
	"We both know You're not getting that back!☎️",
	"What are You playing? Curling?🥌",
	"RU🆗?",
    "UR🆒!",
    "One skip at a time... 🎲",
    "Time to feed the inner sloth?🦥",
	"Call the ISS, we'll need some help catching that!👩‍🚀",
	"Stonescape artist!🎨",
    "The Mountina Man is proud of You! 🏔️ (88)",
    "This one is for Russell... 🥃",
    "This is my favorite game!🗿",
    "You're a Rockstar!🪨",
    "Land ho! 🏴‍☠️",
    "That stone needs a bikini! 👙",
    "I'm speachless! 💬",
    "Sorry i broke Your phone! -ezixen 🎈",
    "Skipper hero! 🦸‍♀️",
    "Stonestar! 🎸",
    "You think this is a game? 🕹️",
    "It's like this isn't even real! 🎮",
    "This is unreal! 💰",
    "You must be cheating! 👾",
    "I'll get right back to You! 🤿",
    "You make Rainbows everywhere!🌈",
	"🌠👽🤩",
    #"🪼 🧠",
    "🫐🧙‍♂️",
	"✌️🤌",
    "🐠🏥",
	"💧🤗",
    "🐸☔",
    "👌",
    "🎯",
    "🤳",
    "🌀",
    "👓",
    "🕶️",
    "🪄",
    "🧘‍♂️",
    "🌞",
    "🌬️",
    "💨",
    "💥",
    "🦠",
    "☄️",
    "🪐",
    "💋",
    "🦞",
    "🦀",
    "👑",
    "🪃",
    "🦐",
    "🕳️",
    "🪀",
    "🪁",
    "🧲",
    "🛏️",
    "🌪️",
    "🩳",
    "❤️",
	"🐋",
    "🐉",
	"🤽‍♂️",
    "🤏",
    "🍾",
    "🥂",
    "🧜‍♀️",
	"🚱",
	"🎉",
	"⚓",
	"🐡",
	"🦈",
	"🦤",
	"🆘",
	"🦖",
	"🚤",
    "🦄",
    "🤔",
	"🃏",
    "🦯",
	"💸",
	"💎",
	"🔭",
    "🚁",
	"🎂",
	"💪",
    "🐳",
    "🐢",
	"👼",
    "♾️",
    "😎",
    "🥏",
    "🛸",
    "🦋",
    "🦩",
    "🏆",
    "🥇",
	"👍",
    "🖖",
    "😘"
]

class MenuScreen(Screen):
    def __init__(self, **kwargs):
        super(MenuScreen, self).__init__(**kwargs)
        self.stone_selection = 1
        self.welcome_sound = SoundLoader.load(os.path.join(BASE_DIR, "assets", "sounds", "welcome.ogg"))
        
        with self.canvas.before:
            self.bg = Rectangle(
                source=os.path.join(BASE_DIR, "assets", "images", "background.jpg"),
                pos=self.pos,
                size=self.size)

    def on_size(self, *args):
        if self.bg:
            self.bg.size = (int(Window.size[0]), int(Window.size[1]))

    def on_enter(self):
        if self.welcome_sound:
            Clock.schedule_once(self.play_welcome_sound, 0.25)
    
    def play_welcome_sound(self, dt):
        self.welcome_sound.play()
        self.welcome_sound.volume = 0.5

    def select_default_stone(self, stone_number):
        self.stone_selection = stone_number

    def start_game(self):
        base_class = self.manager.get_screen("game")
        if base_class:
            base_class.set_default_stone(self.stone_selection)
            #base_class.current_map = 0
        self.manager.current = "game"
    
class SettingsScreen(BaseClass):

	def __init__(self, **kwargs):
		super(SettingsScreen, self).__init__(**kwargs)
		self.setup_player_name_input()

	def on_enter(self):
		game_screen = self.manager.get_screen("game")

	def setup_player_name_input(self):
		name_input = self.ids.name_input
		name_input.bind(text=self.on_name_input)

	def on_name_input(self, instance, value):
		app = MDApp.get_running_app()
		app.player_name = value
		app.save_player_name(value)

	def on_music_volume(self, instance, value):
		app = MDApp.get_running_app()
		if app.background_music:
			app.background_music.volume = value / 2500

	def toggle_music(self):
		app = MDApp.get_running_app()
		if app.background_music:
			if self.music_enabled:
				app.background_music.stop()
			else:
				app.background_music.play()

	def change_music(self):
		app = MDApp.get_running_app()
		if app.background_music:
			app.background_music.stop()
			app.load_next_music()

	def toggle_stone_randomization(self, checkbox, value):
		if not self._updating_randomize:
			self._updating_randomize = True
			try:
				BaseClass.randomize_stone = value
				self.randomize_stone = value
				game_screen = self.manager.get_screen("game")
				if game_screen:
					game_screen.randomize_stone = value
					if not value:
						game_screen.set_default_stone(game_screen.default_stone)
					game_screen.setup_environment()
				if hasattr(self.ids, 'stone_randomization_checkbox'):
					self.ids.stone_randomization_checkbox.active = value

				print(f"Stone randomization toggled to: {value}")
			finally:
				Clock.schedule_once(lambda dt: setattr(self, '_updating_randomize', False), 0.1)

	def go_to_menu(self):
		self.current_game = 1
		self.current_map = 0
		self.manager.current = "menu"
		if hasattr(self, 'menu_button') and self.menu_button.parent:
			self.remove_widget(self.menu_button)

class HighScoresScreen(BaseClass):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

    def show_high_scores(self, stone_type, map_type):
        game_screen = self.manager.get_screen("game")
        if game_screen:
            game_screen.stone_type = stone_type
            game_screen.map_type = map_type
            scores = game_screen.load_scores_for_stone_and_map()
            if scores:
                self.manager.current = "score_display"
                score_display = self.manager.get_screen("score_display")
                if score_display:
                    score_display.update_scores(stone_type, map_type, scores)
            else:
                print(f"No scores available for {stone_type} on {map_type}")
        else:
            print("Game screen not found in ScreenManager")

class ScoreDisplay(MDScreen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = self.ids.score_display_layout
        self.score_label = self.ids.score_label
        self.score_list = self.ids.score_list
        self.back_button = self.ids.back_button
        self.max_items = 10
        self.score_items = [
            MDListItem(MDListItemHeadlineText(text=""))
            for _ in range(self.max_items)
        ]
        self.score_list.add_widget(MDList(children=self.score_items))

    def update_scores(self, stone_type, map_type, scores):
        self.score_label.text = f"High Scores for {stone_type} on {map_type}"
        for i, item in enumerate(self.score_items):
            if i < len(scores):
                score = scores[i]
                item.children[0].text = f"{i+1}. {score['name']}: {score['score']}"
                item.opacity = 1  
            else:
                item.opacity = 0  
  
class PondScoresScreen(BaseClass):
	pass

class RiverScoresScreen(BaseClass):
	pass

class OceanScoresScreen(BaseClass):
	pass
				
if __name__ == "__main__":
	app = SkipApp()
	app.run()