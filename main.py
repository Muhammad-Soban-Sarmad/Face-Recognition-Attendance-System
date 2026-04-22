from kivymd.app import MDApp
from kivy.core.window import Window
from kivymd.uix.label import MDLabel
from kivymd.uix.button import MDRaisedButton, MDIconButton
from kivymd.uix.textfield import MDTextField
from kivy.uix.screenmanager import ScreenManager, Screen
from kivymd.uix.boxlayout import MDBoxLayout
from kivy.animation import Animation
from kivy.clock import Clock
from kivy.uix.screenmanager import NoTransition
from kivy.uix.image import Image
from kivymd.uix.dialog import MDDialog
from datetime import datetime, timedelta
from kivymd.uix.datatables import MDDataTable
from kivy.metrics import dp
import cv2
import os
import sqlite3
import numpy as np
import face_recognition
import csv

u_name = "admin"
u_pass = "admin"

class DatabaseManager:
    def __init__(self):
        self.db_conn = sqlite3.connect('attendance.db')
        self.setup_database()

    def setup_database(self):
        cursor = self.db_conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY,
                name TEXT,
                user_id TEXT,
                face_encoding BLOB
            )
        ''')
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY,
                user_id INTEGER,
                timestamp DATETIME,
                outgoing_time DATETIME,
                FOREIGN KEY (user_id) REFERENCES users(id)
            )
        ''')
        self.db_conn.commit()


class Welcome_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.label_welcome = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Welcome to[/b][/color][/font][/size]", font_style="H4",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.65}, markup=True, opacity=0)
        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]ATTENDIX[/b][/color][/font][/size]", halign="center", pos_hint={"center_x": 0.5, "center_y": 0.6}, markup=True, bold=True, opacity=0)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Attendance System[/b][/color][/font][/size]", font_style="H4",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.55}, markup=True, opacity=0)

        self.add_widget(self.label_welcome)
        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)

        Clock.schedule_once(self.animate_welcome, 0.5)
        Clock.schedule_once(self.animate_heading, 2)
        Clock.schedule_once(self.animate_subheading, 2.5)
        Clock.schedule_once(self.go_to_dashboard, 7)

    def animate_welcome(self, instance):
        animation = Animation(opacity=1, duration=0.5)
        animation.start(self.label_welcome)

    def animate_heading(self, instance):
        animation = Animation(opacity=1, duration=1)
        animation.start(self.label_head)

    def animate_subheading(self, instance):
        animation = Animation(opacity=1, duration=2.5)
        animation.start(self.label_subhead)

    def go_to_dashboard(self, instance):
        self.manager.current = "dashboard_screen"


class Dashboard_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]ATTENDIX[/b][/color][/font][/size]", halign="center", pos_hint={"center_x": 0.5, "center_y": 0.9}, markup=True, bold=True)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Attendance System[/b][/color][/font][/size]", font_style="H4",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.85}, markup=True)

        self.attandance_button = MDRaisedButton(text="Start Attendance", size_hint=(0.6, 0.15),pos_hint={"center_x": 0.5, "center_y": 0.64}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.go_to_attendance)
        self.register_button = MDRaisedButton(text="   Start Register   ", size_hint=(0.6, 0.15),pos_hint={"center_x": 0.5, "center_y": 0.47}, text_color="#FFFFFF",md_bg_color="#FD8369", on_release=self.go_to_registration_step_1)
        self.database_button = MDRaisedButton(text="Attendance Data", size_hint=(0.4, 0),pos_hint={"center_x": 0.5, "center_y": 0.2}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.go_to_database_login)
        self.register_data_button = MDRaisedButton(text="Registered Data", size_hint=(0.4, 0),pos_hint={"center_x": 0.5, "center_y": 0.125}, text_color="#FFFFFF",md_bg_color="#FD8369", on_release=self.go_to_register_data)

        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)

        self.add_widget(self.attandance_button)
        self.add_widget(self.register_button)
        self.add_widget(self.database_button)
        self.add_widget(self.register_data_button)

    def go_to_attendance(self, instance):
        self.manager.current = "attendance_screen"

    def go_to_registration_step_1(self, instance):
        self.manager.current = "registration_step_1_screen"

    def go_to_database_login(self, instance):
        self.manager.current = "database_login_screen"

    def go_to_register_data(self, instance):
        self.manager.current = "register_login_screen"


class Attendance_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = MDBoxLayout(orientation="vertical", padding=0, spacing=10)
        self.back_icon_button = MDIconButton(icon="arrow-left", size_hint_y=None, on_release=self.go_to_dashboard)
        self.adjust = MDLabel(text="", halign="center")

        self.layout.add_widget(self.back_icon_button)
        self.layout.add_widget(self.adjust)
        self.add_widget(self.layout)

        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]Attendance[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.9}, markup=True)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Marking[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.85}, markup=True)

        self.start_button = MDRaisedButton(text="Start Camera", size_hint=(0.6, 0.15),pos_hint={"center_x": 0.5, "center_y": 0.5}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.start_attendance)

        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)
        self.add_widget(self.start_button)

        # Initialize database and tracking
        self.db_manager = DatabaseManager()
        self.last_detection = {}

    def start_attendance(self, instance):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        cv2.namedWindow('Attendance Marking', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Attendance Marking', 800, 600)

        # Create buttons
        button_height = 50
        button_color = (40, 208, 99)  # Green color
        button_text_color = (255, 255, 255)  # White color

        # Load known faces
        cursor = self.db_manager.db_conn.cursor()
        cursor.execute('SELECT id, name, face_encoding FROM users')
        known_faces = []
        known_names = []
        known_ids = []
        for row in cursor.fetchall():
            user_id, name, encoding_str = row
            face_encoding = np.frombuffer(encoding_str, dtype=np.float64)
            known_faces.append(face_encoding)
            known_names.append(name)
            known_ids.append(user_id)

        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)
            display_frame = frame.copy()

            # Draw buttons
            cv2.rectangle(display_frame, (50, 500), (200, 550), button_color, -1)
            cv2.putText(display_frame, 'Back', (100, 535), cv2.FONT_HERSHEY_SIMPLEX, 1, button_text_color, 2)

            # Face recognition code
            face_locations = face_recognition.face_locations(frame)
            face_encodings = face_recognition.face_encodings(frame, face_locations)

            for (top, right, bottom, left), face_encoding in zip(face_locations, face_encodings):
                matches = face_recognition.compare_faces(known_faces, face_encoding, tolerance=0.6)

                if True in matches:
                    match_index = matches.index(True)
                    name = known_names[match_index]
                    user_id = known_ids[match_index]
                    current_time = datetime.now()

                    # Check if enough time has passed since last detection
                    can_mark_attendance = True
                    if user_id in self.last_detection:
                        time_diff = (current_time - self.last_detection[user_id]).total_seconds()
                        if time_diff < 30:
                            can_mark_attendance = False
                            # Draw rectangle and name in yellow to indicate cooldown
                            cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 255), 2)
                            cv2.putText(display_frame, f"{name} (Cooldown)", (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX,0.6, (0, 255, 255), 2)
                            continue

                    if can_mark_attendance:
                        cursor = self.db_manager.db_conn.cursor()

                        # Check for existing attendance record for today
                        today_start = current_time.replace(hour=0, minute=0, second=0, microsecond=0)
                        cursor.execute('''
                            SELECT id, timestamp, outgoing_time 
                            FROM attendance 
                            WHERE user_id = ? 
                            AND DATE(timestamp) = DATE(?)
                            ORDER BY timestamp DESC 
                            LIMIT 1
                        ''', (user_id, current_time))
                        existing_record = cursor.fetchone()

                        if existing_record:
                            record_id, timestamp, outgoing_time = existing_record
                            if outgoing_time is None:
                                # Update outgoing time for today's record
                                cursor.execute('''
                                    UPDATE attendance 
                                    SET outgoing_time = ? 
                                    WHERE id = ?
                                ''', (current_time, record_id))
                                self.db_manager.db_conn.commit()
                                self.show_success_dialog(name, "Outgoing")
                            else:
                                # Already has outgoing time, create new record for same day
                                cursor.execute('INSERT INTO attendance (user_id, timestamp) VALUES (?, ?)',(user_id, current_time))
                                self.db_manager.db_conn.commit()
                                self.show_success_dialog(name, "New Check-in")
                        else:
                            # Create new attendance record
                            cursor.execute('INSERT INTO attendance (user_id, timestamp) VALUES (?, ?)',(user_id, current_time))
                            self.db_manager.db_conn.commit()
                            self.show_success_dialog(name, "Incoming")

                        self.last_detection[user_id] = current_time

                        # Draw rectangle and name in green for successful marking
                        cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)
                        cv2.putText(display_frame, name, (left, top - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0),2)

            cv2.imshow('Attendance Marking', display_frame)

            # Handle mouse events
            def mouse_click(event, x, y, flags, param):
                if event == cv2.EVENT_LBUTTONDOWN:
                    if 50 <= x <= 200 and 500 <= y <= 550:  # Back button clicked
                        param['action'] = 'back'

            param = {'action': None}
            cv2.setMouseCallback('Attendance Marking', mouse_click, param)

            if cv2.waitKey(1) == 27 or param['action'] == 'back':  # ESC or Back button
                break

        cap.release()
        cv2.destroyAllWindows()

    def show_success_dialog(self, name, attendance_type):
        """Show success dialog with attendance type (Incoming/Outgoing/New Check-in)"""
        dialog = MDDialog(text=f"[color=#28D063]{attendance_type} attendance marked for {name}[/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
        dialog.open()
        Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

    def go_to_dashboard(self, instance):
        self.manager.current = "dashboard_screen"


class Registration_1_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db_manager = DatabaseManager()  # Add database manager

        self.layout = MDBoxLayout(orientation="vertical", padding=0, spacing=10)
        self.back_icon_button = MDIconButton(icon="arrow-left", size_hint_y=None, on_release=self.go_to_dashboard)
        self.adjust = MDLabel(text="", halign="center")

        self.layout.add_widget(self.back_icon_button)
        self.layout.add_widget(self.adjust)
        self.add_widget(self.layout)

        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]Registration[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.9}, markup=True, bold=True)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Step-1[/b][/color][/font][/size]",font_style="H4", halign="center", pos_hint={"center_x": 0.5, "center_y": 0.85},markup=True)

        self.name_input = MDLabel(text="[size=20][font=MVBoli][color=#FD8369][b]Enter Name:[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.7}, markup=True)
        self.name_text_input = MDTextField(hint_text="", halign="center", pos_hint={"center_x": 0.5, "center_y": 0.66},size_hint=(0.6, None), line_color_normal="#34334b",line_color_focus="#FD8369", text_color_focus="#34334b",hint_text_color_focus="#28D063")
        self.name_error_label = MDLabel(pos_hint={"center_x": 0.5, "center_y": 0.66}, size_hint=(0.6, None),theme_text_color="Error", font_style="Body2", font_size="12sp", halign="center")

        self.user_id = MDLabel(text="[size=20][font=MVBoli][color=#FD8369][b]Enter User ID:[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.58}, markup=True)
        self.user_id_text_input = MDTextField(hint_text="", halign="center",pos_hint={"center_x": 0.5, "center_y": 0.54}, size_hint=(0.6, None),line_color_normal="#34334b", line_color_focus="#FD8369",text_color_focus="#34334b", hint_text_color_focus="#28D063")
        self.user_id_error_label = MDLabel(pos_hint={"center_x": 0.5, "center_y": 0.54}, size_hint=(0.6, None),theme_text_color="Error", font_style="Body2", font_size="12sp",halign="center")

        self.next_button = MDRaisedButton(text="Next", size_hint=(0.6, None),pos_hint={"center_x": 0.5, "center_y": 0.4}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.go_to_registration_step_2)

        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)
        self.add_widget(self.name_input)
        self.add_widget(self.name_text_input)
        self.add_widget(self.name_error_label)
        self.add_widget(self.user_id)
        self.add_widget(self.user_id_text_input)
        self.add_widget(self.user_id_error_label)
        self.add_widget(self.next_button)

    def go_to_dashboard(self, instance):
        self.name_text_input.text = ""
        self.user_id_text_input.text = ""
        self.manager.current = "dashboard_screen"

    def check_user_id_exists(self, user_id):
        cursor = self.db_manager.db_conn.cursor()
        cursor.execute('SELECT COUNT(*) FROM users WHERE id = ?', (user_id,))
        count = cursor.fetchone()[0]
        return count > 0

    def show_error_dialog(self, message):
        dialog = MDDialog(text=f"[color=#FD8369]{message}[/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
        dialog.open()
        Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

    def go_to_registration_step_2(self, instance):
        name = self.name_text_input.text
        user_id = self.user_id_text_input.text

        self.name_error_label.text = ""
        self.user_id_error_label.text = ""

        if not name:
            Clock.schedule_once(self.schedule_name, 0)
            return

        if not user_id:
            Clock.schedule_once(self.schedule_user_id, 0)
            return

        try:
            user_id = int(user_id)  # Convert to integer
            if self.check_user_id_exists(user_id):
                self.show_error_dialog("User ID already exists!")
                return
        except ValueError:
            self.show_error_dialog("User ID must be a number!")
            return

        self.manager.name_value = name
        self.manager.user_id_value = user_id
        self.manager.current = "registration_step_2_screen"

    def schedule_name(self, instance):
        self.name_error_label.text = "Name is Required"
        Clock.schedule_once(lambda x: setattr(self.name_error_label, "text", ""), 1)

    def schedule_user_id(self, instance):
        self.user_id_error_label.text = "User ID is Required"
        Clock.schedule_once(lambda x: setattr(self.user_id_error_label, "text", ""), 1)


class Registration_2_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.layout = MDBoxLayout(orientation="vertical", padding=0, spacing=10)
        self.back_icon_button = MDIconButton(icon="arrow-left", size_hint_y=None,on_release=self.go_to_registration_step_1)
        self.adjust = MDLabel(text="", halign="center")

        self.layout.add_widget(self.back_icon_button)
        self.layout.add_widget(self.adjust)
        self.add_widget(self.layout)

        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]Registration[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.9}, markup=True, bold=True)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Step-2[/b][/color][/font][/size]",font_style="H4", halign="center", pos_hint={"center_x": 0.5, "center_y": 0.85},markup=True)

        self.face_scan_button = MDRaisedButton(text="  Scan Face ID  ", size_hint=(0.6, 0.15),pos_hint={"center_x": 0.5, "center_y": 0.5}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.go_to_face_registration)

        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)
        self.add_widget(self.face_scan_button)

    def go_to_registration_step_1(self, instance):
        self.manager.current = "registration_step_1_screen"

    def go_to_face_registration(self, instance):
        self.manager.current = "face_registration_screen"


class Face_Registration_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = MDBoxLayout(orientation="vertical", padding=0, spacing=10)
        self.back_icon_button = MDIconButton(icon="arrow-left", size_hint_y=None,on_release=self.go_to_registration_step_2)
        self.adjust = MDLabel(text="", halign="center")

        self.layout.add_widget(self.back_icon_button)
        self.layout.add_widget(self.adjust)
        self.add_widget(self.layout)

        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]Register[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.9}, markup=True)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Your Face[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.85}, markup=True)

        self.start_button = MDRaisedButton(text="Start Camera", size_hint=(0.6, 0.15),pos_hint={"center_x": 0.5, "center_y": 0.5}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.start_camera)

        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)
        self.add_widget(self.start_button)

        # Initialize database
        self.db_manager = DatabaseManager()

    def start_camera(self, instance):
        cap = cv2.VideoCapture(0)
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)

        cv2.namedWindow('Face Registration', cv2.WINDOW_NORMAL)
        cv2.resizeWindow('Face Registration', 800, 600)

        # Create buttons
        button_height = 50
        button_color = (40, 208, 99)  # Green color
        button_text_color = (255, 255, 255)  # White color

        while True:
            ret, frame = cap.read()
            if not ret:
                continue

            frame = cv2.flip(frame, 1)

            # Create a copy of frame for buttons
            display_frame = frame.copy()

            # Draw buttons
            cv2.rectangle(display_frame, (50, 500), (200, 550), button_color, -1)  # Back button
            cv2.rectangle(display_frame, (600, 500), (750, 550), button_color, -1)  # Capture button
            cv2.putText(display_frame, 'Back', (100, 535), cv2.FONT_HERSHEY_SIMPLEX, 1, button_text_color, 2)
            cv2.putText(display_frame, 'Capture', (630, 535), cv2.FONT_HERSHEY_SIMPLEX, 1, button_text_color, 2)

            # Detect faces
            face_locations = face_recognition.face_locations(frame)
            for top, right, bottom, left in face_locations:
                cv2.rectangle(display_frame, (left, top), (right, bottom), (0, 255, 0), 2)

            cv2.imshow('Face Registration', display_frame)

            # Handle mouse events
            def mouse_click(event, x, y, flags, param):
                if event == cv2.EVENT_LBUTTONDOWN:
                    if 50 <= x <= 200 and 500 <= y <= 550:  # Back button clicked
                        param['action'] = 'back'
                    elif 600 <= x <= 750 and 500 <= y <= 550:  # Capture button clicked
                        param['action'] = 'capture'

            param = {'action': None}
            cv2.setMouseCallback('Face Registration', mouse_click, param)

            key = cv2.waitKey(1)
            if key == 27 or param['action'] == 'back':  # ESC or Back button
                break
            elif key == 32 or param['action'] == 'capture':  # SPACE or Capture button
                if len(face_locations) == 1:
                    face_encoding = face_recognition.face_encodings(frame, face_locations)[0]

                    cursor = self.db_manager.db_conn.cursor()
                    try:
                        cursor.execute('INSERT INTO users (id, name, face_encoding) VALUES (?, ?, ?)',(self.manager.user_id_value, self.manager.name_value, face_encoding.tobytes()))
                        self.db_manager.db_conn.commit()
                        self.show_success_dialog()
                        break
                    except sqlite3.IntegrityError:
                        self.show_error_dialog("User ID already exists!")
                    except Exception as e:
                        self.show_error_dialog(f"Error registering user: {str(e)}")
                else:
                    self.show_error_dialog()

        cap.release()
        cv2.destroyAllWindows()

    def show_success_dialog(self):
        dialog = MDDialog(text="[color=#28D063]Face Registration Successful![/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
        dialog.open()
        Clock.schedule_once(lambda dt: self.registration_complete(dialog), 2)

    def show_error_dialog(self, message="Please ensure exactly one face is visible"):
        dialog = MDDialog(text=f"[color=#FD8369]{message}[/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
        dialog.open()
        Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

    def registration_complete(self, dialog):
        # self.name_text_input.text = ""
        # self.user_id_text_input.text = ""
        dialog.dismiss()
        self.go_to_dashboard()

    def go_to_dashboard(self, *args):
        self.manager.current = "dashboard_screen"

    def go_to_registration_step_2(self, instance):
        self.manager.current = "registration_step_2_screen"


class Database_Login_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        self.layout = MDBoxLayout(orientation="vertical", padding=0, spacing=10)
        self.back_icon_button = MDIconButton(icon="arrow-left", size_hint_y=None, on_release=self.go_to_dashboard)
        self.adjust = MDLabel(text="", halign="center")

        self.layout.add_widget(self.back_icon_button)
        self.layout.add_widget(self.adjust)
        self.add_widget(self.layout)

        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]Database[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.9}, markup=True, bold=True)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Login[/b][/color][/font][/size]",font_style="H4", halign="center", pos_hint={"center_x": 0.5, "center_y": 0.85},markup=True)

        self.username = MDLabel(text="[size=20][font=MVBoli][color=#FD8369][b]Enter Username:[/b][/color][/font][/size]", halign="center",pos_hint={"center_x": 0.5, "center_y": 0.7}, markup=True)
        self.username_text_input = MDTextField(hint_text="", halign="center",pos_hint={"center_x": 0.5, "center_y": 0.66}, size_hint=(0.6, None),line_color_normal="#34334b", line_color_focus="#FD8369",text_color_focus="#34334b", hint_text_color_focus="#28D063")
        self.username_error_label = MDLabel(pos_hint={"center_x": 0.5, "center_y": 0.66}, size_hint=(0.6, None),theme_text_color="Error", font_style="Body2", font_size="12sp",halign="center")

        self.password = MDLabel(text="[size=20][font=MVBoli][color=#FD8369][b]Enter Password:[/b][/color][/font][/size]", halign="center",pos_hint={"center_x": 0.5, "center_y": 0.58}, markup=True)
        self.password_text_input = MDTextField(hint_text="", password=True, halign="center",pos_hint={"center_x": 0.5, "center_y": 0.54}, size_hint=(0.6, None),line_color_normal="#34334b", line_color_focus="#FD8369",text_color_focus="#34334b", hint_text_color_focus="#28D063")
        self.password_icon_button = MDIconButton(icon="eye-off", on_release=self.toggle_password_visibility,size_hint_y=None, pos_hint={"center_x": 0.78, "center_y": 0.54},size_hint=(None, None), theme_icon_color="Custom",icon_color="#FD8369")
        self.password_error_label = MDLabel(pos_hint={"center_x": 0.5, "center_y": 0.54}, size_hint=(0.6, None),theme_text_color="Error", font_style="Body2", font_size="12sp",halign="center")

        self.login_button = MDRaisedButton(text="Login", size_hint=(0.6, None),pos_hint={"center_x": 0.5, "center_y": 0.4}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.go_to_database)

        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)
        self.add_widget(self.username)
        self.add_widget(self.username_text_input)
        self.add_widget(self.username_error_label)
        self.add_widget(self.password)
        self.add_widget(self.password_text_input)
        self.add_widget(self.password_icon_button)
        self.add_widget(self.password_error_label)
        self.add_widget(self.login_button)

    def go_to_dashboard(self, instance):
        self.username_text_input.text = ""
        self.password_text_input.text = ""
        self.manager.current = "dashboard_screen"

    def go_to_database(self, instance):
        username = self.username_text_input.text
        password = self.password_text_input.text

        self.username_error_label.text = ""
        self.password_error_label.text = ""

        if not username:
            Clock.schedule_once(self.schedule_username, 0)

        if not password:
            Clock.schedule_once(self.schedule_password, 0)

        if not username or not password:
            return

        if username == u_name and password == u_pass:
            self.username_text_input.text = ""
            self.password_text_input.text = ""
            # Replace with your actual authentication logic
            dialog = MDDialog(text="[color=#28D063]Login Successful![/color]", radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
            dialog.open()
            Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

            self.manager.current = "database_screen"
        else:
            dialog = MDDialog(text="[color=#FD8369]Invalid Username or Password[/color]", radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
            dialog.open()
            Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

    def schedule_username(self, instance):
        self.username_error_label.text = "Username is Required"
        Clock.schedule_once(lambda x: setattr(self.username_error_label, "text", ""), 1)

    def schedule_password(self, instance):
        self.password_error_label.text = "Password is Required"
        Clock.schedule_once(lambda x: setattr(self.password_error_label, "text", ""), 1)

    def toggle_password_visibility(self, instance):
        self.password_text_input.password = not self.password_text_input.password
        self.password_icon_button.icon = "eye" if not self.password_text_input.password else "eye-off"


class Database_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db_manager = DatabaseManager()

        # Main layout
        self.layout = MDBoxLayout(orientation="vertical", padding=10, spacing=10)

        # Top section for logout button
        self.header = MDBoxLayout(orientation="horizontal", size_hint_y=None, height="48dp", spacing=10)

        # Add buttons with proper spacing
        self.header.add_widget(MDLabel(size_hint_x=None, width="20dp"))  # Left spacer
        self.daily_button = MDRaisedButton(text="Daily View", on_release=self.show_daily_view, md_bg_color="#28D063",text_color="#FFFFFF")
        self.monthly_button = MDRaisedButton(text="Monthly View", on_release=self.show_monthly_view,md_bg_color="#FD8369", text_color="#FFFFFF")
        self.refresh_button = MDRaisedButton(text="Refresh Data", on_release=self.refresh_data, md_bg_color="#0000FF",text_color="#FFFFFF")
        self.export_button = MDRaisedButton(text="Export CSV", on_release=self.export_to_csv, md_bg_color="#28D063",text_color="#FFFFFF")
        self.logout_button = MDRaisedButton(text="Logout", on_release=self.logout, md_bg_color="#202020",text_color="#FFFFFF")

        self.header.add_widget(self.daily_button)
        self.header.add_widget(self.monthly_button)
        self.header.add_widget(self.refresh_button)
        self.header.add_widget(self.export_button)
        self.header.add_widget(MDLabel())  # Flexible spacer
        self.header.add_widget(self.logout_button)

        self.layout.add_widget(self.header)

        # Create DataTables
        self.daily_table = MDDataTable(
            size_hint=(0.9, 0.7),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            column_data=[
                ("Date", dp(30)),
                ("Name", dp(30)),
                ("User ID", dp(20)),
                ("Check In", dp(30)),
                ("Check Out", dp(30))
            ]
        )

        self.monthly_table = MDDataTable(
            size_hint=(0.9, 0.7),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            column_data=[
                ("Name", dp(30)),
                ("User ID", dp(20)),
                ("Present Days", dp(20)),
                ("Absent Days", dp(20)),
                ("Total Days", dp(20))
            ]
        )

        # Add daily table as default view
        self.layout.add_widget(self.daily_table)
        self.add_widget(self.layout)

        # Initialize data
        self.update_attendance_data()

    def show_daily_view(self, instance):
        self.layout.remove_widget(self.monthly_table)
        self.layout.add_widget(self.daily_table)
        self.daily_button.md_bg_color = "#28D063"
        self.monthly_button.md_bg_color = "#FD8369"
        self.update_attendance_data()

    def show_monthly_view(self, instance):
        self.layout.remove_widget(self.daily_table)
        self.layout.add_widget(self.monthly_table)
        self.monthly_button.md_bg_color = "#28D063"
        self.daily_button.md_bg_color = "#FD8369"
        self.update_attendance_data()

    def logout(self, instance):
        self.manager.current = "dashboard_screen"

    def refresh_data(self, instance):
        """Refresh the attendance data"""
        self.update_attendance_data()
        dialog = MDDialog(text="[color=#28D063]Data refreshed successfully![/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
        dialog.open()
        Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

    def update_attendance_data(self):
        cursor = self.db_manager.db_conn.cursor()

        # Get current month's data
        current_date = datetime.now()
        start_date = current_date.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
        end_date = (start_date.replace(month=start_date.month % 12 + 1, day=1) - timedelta(days=1))

        # Get daily attendance with both incoming and outgoing times, ordered by name
        cursor.execute('''
            SELECT 
                a.timestamp,
                u.name,
                u.id,
                a.outgoing_time
            FROM attendance a 
            JOIN users u ON a.user_id = u.id 
            WHERE a.timestamp BETWEEN ? AND ?
            ORDER BY u.name ASC, a.timestamp DESC
        ''', (start_date, end_date))

        daily_data = []
        for row in cursor.fetchall():
            timestamp, name, user_id, outgoing_time = row
            date_obj = datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S.%f')

            # Format outgoing time if it exists
            out_time = ""
            if outgoing_time:
                out_obj = datetime.strptime(outgoing_time, '%Y-%m-%d %H:%M:%S.%f')
                out_time = out_obj.strftime('%H:%M:%S')

            daily_data.append((
                date_obj.strftime('%Y-%m-%d'),
                name,
                str(user_id),
                date_obj.strftime('%H:%M:%S'),
                out_time
            ))

        # Update daily table
        self.daily_table.row_data = daily_data

        # Calculate monthly attendance, ordered by name
        cursor.execute('''
            SELECT 
                u.name,
                u.id,
                COUNT(DISTINCT DATE(a.timestamp)) as present_days
            FROM users u
            LEFT JOIN attendance a ON u.id = a.user_id 
            AND a.timestamp BETWEEN ? AND ?
            GROUP BY u.id
            ORDER BY u.name ASC
        ''', (start_date, end_date))

        total_days = (end_date - start_date).days + 1
        monthly_data = []
        for row in cursor.fetchall():
            name, user_id, present_days = row
            absent_days = total_days - present_days
            monthly_data.append((
                name,
                str(user_id),
                str(present_days),
                str(absent_days),
                str(total_days)
            ))

        # Update monthly table
        self.monthly_table.row_data = monthly_data

    def go_to_dashboard(self, instance):
        self.manager.current = "dashboard_screen"

    def export_to_csv(self, instance):
        try:
            # Create exports directory if it doesn't exist
            if not os.path.exists('exports'):
                os.makedirs('exports')

            current_date = datetime.now()
            month_year = current_date.strftime('%B_%Y')

            # Export Daily Attendance
            daily_file = f'exports/daily_attendance_{month_year}.csv'
            with open(daily_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Date', 'Name', 'User ID', 'Check In', 'Check Out'])
                for row in self.daily_table.row_data:
                    writer.writerow(row)

            # Export Monthly Summary
            monthly_file = f'exports/monthly_summary_{month_year}.csv'
            with open(monthly_file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(['Name', 'User ID', 'Present Days', 'Absent Days', 'Total Days'])
                for row in self.monthly_table.row_data:
                    writer.writerow(row)

            dialog = MDDialog(text=f"[color=#28D063]CSV files exported successfully!\nLocation: {os.path.abspath('exports')}[/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
            dialog.open()
            Clock.schedule_once(lambda dt: dialog.dismiss(), 3)

        except Exception as e:
            dialog = MDDialog(text=f"[color=#FD8369]Error exporting CSV: {str(e)}[/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
            dialog.open()
            Clock.schedule_once(lambda dt: dialog.dismiss(), 3)


class Register_Login_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.layout = MDBoxLayout(orientation="vertical", padding=0, spacing=10)
        self.back_icon_button = MDIconButton(icon="arrow-left", size_hint_y=None, on_release=self.go_to_dashboard)
        self.adjust = MDLabel(text="", halign="center")

        self.layout.add_widget(self.back_icon_button)
        self.layout.add_widget(self.adjust)
        self.add_widget(self.layout)

        self.label_head = MDLabel(text="[size=45][font=MVBoli][color=#28D063][b]Register[/b][/color][/font][/size]",halign="center", pos_hint={"center_x": 0.5, "center_y": 0.9}, markup=True, bold=True)
        self.label_subhead = MDLabel(text="[size=26][font=MVBoli][color=#FD8369][b]Login[/b][/color][/font][/size]",font_style="H4", halign="center", pos_hint={"center_x": 0.5, "center_y": 0.85},markup=True)
        
        self.username = MDLabel(text="[size=20][font=MVBoli][color=#FD8369][b]Enter Username:[/b][/color][/font][/size]", halign="center",pos_hint={"center_x": 0.5, "center_y": 0.7}, markup=True)
        self.username_text_input = MDTextField(hint_text="", halign="center",pos_hint={"center_x": 0.5, "center_y": 0.66}, size_hint=(0.6, None),line_color_normal="#34334b", line_color_focus="#FD8369",text_color_focus="#34334b", hint_text_color_focus="#28D063")
        self.username_error_label = MDLabel(pos_hint={"center_x": 0.5, "center_y": 0.66}, size_hint=(0.6, None),theme_text_color="Error", font_style="Body2", font_size="12sp",halign="center")

        self.password = MDLabel(text="[size=20][font=MVBoli][color=#FD8369][b]Enter Password:[/b][/color][/font][/size]", halign="center",pos_hint={"center_x": 0.5, "center_y": 0.58}, markup=True)
        self.password_text_input = MDTextField(hint_text="", password=True, halign="center",pos_hint={"center_x": 0.5, "center_y": 0.54}, size_hint=(0.6, None),line_color_normal="#34334b", line_color_focus="#FD8369",text_color_focus="#34334b", hint_text_color_focus="#28D063")
        self.password_icon_button = MDIconButton(icon="eye-off", on_release=self.toggle_password_visibility,size_hint_y=None, pos_hint={"center_x": 0.78, "center_y": 0.54},size_hint=(None, None), theme_icon_color="Custom",icon_color="#FD8369")
        self.password_error_label = MDLabel(pos_hint={"center_x": 0.5, "center_y": 0.54}, size_hint=(0.6, None),theme_text_color="Error", font_style="Body2", font_size="12sp",halign="center")

        self.login_button = MDRaisedButton(text="Login", size_hint=(0.6, None),pos_hint={"center_x": 0.5, "center_y": 0.4}, text_color="#FFFFFF",md_bg_color="#28D063", on_release=self.go_to_register)

        self.add_widget(self.label_head)
        self.add_widget(self.label_subhead)
        self.add_widget(self.username)
        self.add_widget(self.username_text_input)
        self.add_widget(self.username_error_label)
        self.add_widget(self.password)
        self.add_widget(self.password_text_input)
        self.add_widget(self.password_icon_button)
        self.add_widget(self.password_error_label)
        self.add_widget(self.login_button)

    def go_to_dashboard(self, instance):
        self.username_text_input.text = ""
        self.password_text_input.text = ""
        self.manager.current = "dashboard_screen"

    def go_to_register(self, instance):
        username = self.username_text_input.text
        password = self.password_text_input.text

        self.username_error_label.text = ""
        self.password_error_label.text = ""

        if not username:
            Clock.schedule_once(self.schedule_username, 0)

        if not password:
            Clock.schedule_once(self.schedule_password, 0)

        if not username or not password:
            return

        if username == u_name and password == u_pass:
            self.username_text_input.text = ""
            self.password_text_input.text = ""
            # Replace with your actual authentication logic
            dialog = MDDialog(text="[color=#28D063]Login Successful![/color]", radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
            dialog.open()
            Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

            self.manager.current = "register_users_screen"
        else:
            dialog = MDDialog(text="[color=#FD8369]Invalid Username or Password[/color]", radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
            dialog.open()
            Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

    def schedule_username(self, instance):
        self.username_error_label.text = "Username is Required"
        Clock.schedule_once(lambda x: setattr(self.username_error_label, "text", ""), 1)

    def schedule_password(self, instance):
        self.password_error_label.text = "Password is Required"
        Clock.schedule_once(lambda x: setattr(self.password_error_label, "text", ""), 1)

    def toggle_password_visibility(self, instance):
        self.password_text_input.password = not self.password_text_input.password
        self.password_icon_button.icon = "eye" if not self.password_text_input.password else "eye-off"


class Register_Users_Screen(Screen):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.db_manager = DatabaseManager()
        self.layout = MDBoxLayout(orientation="vertical", padding=10, spacing=10)

        # Header layout with buttons
        self.header = MDBoxLayout(orientation="horizontal", size_hint_y=None, height="48dp", spacing=10)
        self.delete_button = MDRaisedButton(text="Delete User", md_bg_color="#FD8369", text_color="#FFFFFF",on_release=self.show_delete_dialog)
        self.refresh_button = MDRaisedButton(text="Refresh Data", md_bg_color="#0000FF", text_color="#FFFFFF",on_release=self.force_refresh)
        self.logout_button = MDRaisedButton(text="Logout", md_bg_color="#202020", text_color="#FFFFFF",on_release=self.logout)

        # Add buttons to header
        self.header.add_widget(MDLabel(size_hint_x=None, width="20dp"))  # Spacer
        self.header.add_widget(self.delete_button)
        self.header.add_widget(self.refresh_button)
        self.header.add_widget(MDLabel())  # Flexible spacer
        self.header.add_widget(self.logout_button)

        self.layout.add_widget(self.header)

        # Create DataTable
        self.data_table = MDDataTable(
            size_hint=(0.9, 0.8),
            pos_hint={"center_x": 0.5, "center_y": 0.5},
            column_data=[
                ("Name", dp(45)),
                ("User ID", dp(45)),
            ],
            rows_num=10
        )
        self.layout.add_widget(self.data_table)
        self.add_widget(self.layout)

        # Schedule periodic refresh
        self.refresh_event = None
        self.update_table()

    def update_table(self):
        cursor = self.db_manager.db_conn.cursor()
        # Order by name alphabetically
        cursor.execute('SELECT name, id FROM users ORDER BY name ASC')
        table_data = []
        for name, user_id in cursor.fetchall():
            table_data.append((name, str(user_id)))
        self.data_table.row_data = table_data

    def force_refresh(self, instance=None):
        """Force a complete refresh of the screen and show confirmation"""
        self.update_table()
        dialog = MDDialog(text="[color=#28D063]Data refreshed successfully![/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
        dialog.open()
        Clock.schedule_once(lambda dt: dialog.dismiss(), 2)

    def on_enter(self):
        """Called when entering the screen"""
        self.force_refresh()
        # Start periodic refresh
        self.refresh_event = Clock.schedule_interval(self.periodic_refresh, 1)

    def periodic_refresh(self, dt):
        """Periodically refresh the table data"""
        self.update_table()

    def on_leave(self):
        """Called when leaving the screen"""
        if self.refresh_event:
            self.refresh_event.cancel()
            self.refresh_event = None

    def go_to_dashboard(self, instance):
        self.manager.current = "dashboard_screen"

    def show_delete_dialog(self, instance):
        """Show dialog to input user ID for deletion"""
        self.delete_dialog = MDDialog(
            title="Delete User",
            type="custom",
            content_cls=MDBoxLayout(
                MDTextField(
                    id="user_id_input",
                    hint_text="Enter User ID",
                    helper_text="Enter the ID of the user to delete",
                    helper_text_mode="on_error",
                    size_hint=(1, None),
                    height="48dp",
                    line_color_normal="#34334b", line_color_focus="#FD8369", text_color_focus="#34334b",
                    hint_text_color_focus="#28D063"
                ),
                orientation="vertical",
                spacing="12dp",
                size_hint_y=None,
                height="60dp"
            ),
            buttons=[
                MDRaisedButton(text="Cancel", md_bg_color="#28D063", on_release=lambda x: self.delete_dialog.dismiss()),
                MDRaisedButton(text="Delete", md_bg_color="#FD8369", on_release=self.process_delete_by_id),
            ],
        )
        self.delete_dialog.open()

    def process_delete_by_id(self, instance):
        """Process the deletion of user by ID from dialog input"""
        try:
            # Get the text input widget from dialog content
            text_field = self.delete_dialog.content_cls.children[0]
            user_id = text_field.text.strip()

            if not user_id:
                text_field.helper_text = "Please enter a User ID"
                text_field.error = True
                return

            try:
                user_id = int(user_id)
            except ValueError:
                text_field.helper_text = "User ID must be a number"
                text_field.error = True
                return

            # Check if user exists
            cursor = self.db_manager.db_conn.cursor()
            cursor.execute('SELECT name FROM users WHERE id = ?', (user_id,))
            user = cursor.fetchone()

            if not user:
                text_field.helper_text = "User ID not found"
                text_field.error = True
                return

            # Close the input dialog
            self.delete_dialog.dismiss()

            # Show confirmation dialog
            confirm_dialog = MDDialog(
                text=f"[color=#FD8369]Are you sure you want to delete user {user_id}?[/color]",
                buttons=[
                    MDRaisedButton(text="Cancel", md_bg_color="#28D063", on_release=lambda x: confirm_dialog.dismiss()),
                    MDRaisedButton(text="Delete", md_bg_color="#FD8369",on_release=lambda x: self.delete_user(user_id, confirm_dialog)),
                ],
                radius=[20, 7, 20, 7],
                md_bg_color="#FFFFFF"
            )
            confirm_dialog.open()

        except Exception as e:
            self.show_error_dialog(f"Error: {str(e)}")

    def show_error_dialog(self, message):
        """Show error dialog with custom message"""
        error_dialog = MDDialog(text=f"[color=#FD8369]{message}[/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
        error_dialog.open()
        Clock.schedule_once(lambda dt: error_dialog.dismiss(), 2)

    def delete_user(self, user_id, dialog):
        """Delete user and their attendance records"""
        cursor = self.db_manager.db_conn.cursor()
        try:
            # First delete attendance records
            cursor.execute('DELETE FROM attendance WHERE user_id = ?', (user_id,))
            # Then delete the user
            cursor.execute('DELETE FROM users WHERE id = ?', (user_id,))
            self.db_manager.db_conn.commit()

            dialog.dismiss()
            success_dialog = MDDialog(text=f"[color=#28D063]User deleted successfully![/color]",radius=[20, 7, 20, 7],md_bg_color="#FFFFFF")
            success_dialog.open()

            # Schedule multiple updates to ensure UI is refreshed
            Clock.schedule_once(lambda dt: success_dialog.dismiss(), 2)
            Clock.schedule_once(lambda dt: self.force_refresh(), 2.1)

        except sqlite3.Error as e:
            dialog.dismiss()
            self.show_error_dialog(f"Database error: {str(e)}")

    def logout(self, instance):
        self.manager.current = "dashboard_screen"


class Main(MDApp):
    def build(self):
        self.title = "ATTENDIX"
        self.icon = 'assets/icon.png'

        screen_manager = ScreenManager(transition=NoTransition())
        screen_manager.add_widget(Welcome_Screen(name="welcome_screen"))
        screen_manager.add_widget(Dashboard_Screen(name="dashboard_screen"))
        screen_manager.add_widget(Attendance_Screen(name="attendance_screen"))
        screen_manager.add_widget(Registration_1_Screen(name="registration_step_1_screen"))
        screen_manager.add_widget(Registration_2_Screen(name="registration_step_2_screen"))
        screen_manager.add_widget(Face_Registration_Screen(name="face_registration_screen"))
        screen_manager.add_widget(Database_Login_Screen(name="database_login_screen"))
        screen_manager.add_widget(Database_Screen(name="database_screen"))
        screen_manager.add_widget(Register_Login_Screen(name="register_login_screen"))
        screen_manager.add_widget(Register_Users_Screen(name="register_users_screen"))

        return screen_manager


if __name__ == "__main__":
    Main().run()