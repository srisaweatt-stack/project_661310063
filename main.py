try:
    from PySide2 import QtCore, QtGui, QtWidgets
    from shiboken2 import wrapInstance
except:
    from PySide6 import QtCore, QtGui, QtWidgets
    from shiboken6 import wrapInstance

import maya.OpenMayaUI as omui
import random

ROOT_RESOURCE_DIR = 'C:/Users/thamm/OneDrive/Documents/maya/2024/scripts/stanleyGame/resources'

def maya_main_window():
    ptr = omui.MQtUtil.mainWindow()
    return wrapInstance(int(ptr), QtWidgets.QWidget)

class AspectRatioButton(QtWidgets.QPushButton):
    def __init__(self, image_path, parent=None):
        super().__init__(parent)
        self.pixmap = QtGui.QPixmap(image_path)
        self.setIcon(QtGui.QIcon(self.pixmap))
        self.setIconSize(self.pixmap.size())
        self.base_size = self.pixmap.size()

    def scale_to_parent(self, factor):
        new_w = int(self.base_size.width() * factor)
        new_h = int(self.base_size.height() * factor)
        scaled = self.pixmap.scaled(new_w, new_h, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation)
        self.setIcon(QtGui.QIcon(scaled))
        self.setIconSize(scaled.size())
        self.resize(scaled.size())

class FlyingPigeon(QtWidgets.QLabel):
    def __init__(self, parent):
        super().__init__(parent)
        self.frames = [
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/pigeon1.png"),
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/pigeon2.png"),
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/pigeon3.png")
        ]
        self.current_frame = 0
        self.setPixmap(self.frames[0].scaled(80, 80, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        self.setGeometry(random.randint(1000, 1300), random.choice([220, 250, 280]), 80, 80)
        self.show()
        self.fly_timer = QtCore.QTimer()
        self.fly_timer.timeout.connect(self.update_animation)
        self.fly_timer.start(150)

    def update_animation(self):
        try:
            self.current_frame = (self.current_frame + 1) % len(self.frames)
            pix = self.frames[self.current_frame]
            self.setPixmap(pix.scaled(80, 80, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        except RuntimeError:
            try:
                self.cleanup()
            except Exception:
                pass

    def cleanup(self):
        try:
            self.fly_timer.timeout.disconnect()
        except Exception:
            pass
        try:
            self.fly_timer.stop()
        except Exception:
            pass
        try:
            self.fly_timer.deleteLater()
        except Exception:
            pass
        try:
            self.setParent(None)
        except Exception:
            pass

class stanleyGameUI(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find'em Stanley Game")
        self.resize(960, 540)
        self.setStyleSheet(f"""
            QDialog {{
                border-image: url({ROOT_RESOURCE_DIR}/images/runBg.png) 0 0 0 0 stretch stretch;
            }}
        """)
        self.run_frames = [
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/run1.png"),
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/run2.png"),
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/run3.png")
        ]
        self.duck_frames = [
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/run_duck1.png"),
            QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/run_duck2.png")
        ]
        self.current_frame = 0
        self.is_ducking = False
        self.is_jumping = False
        self.jump_velocity = 0
        self.gravity = -1.25

        self.stanley = QtWidgets.QLabel(self)
        self.stanley.setPixmap(self.run_frames[0].scaled(100, 100, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        self.stanley.resize(100, 100)
        self.stanley.move(100, 310)

        self.jump_btn = AspectRatioButton(f"{ROOT_RESOURCE_DIR}/images/jumpButton.png", self)
        self.duck_btn = AspectRatioButton(f"{ROOT_RESOURCE_DIR}/images/duckButton.png", self)


        self.jump_btn.scale_to_parent(0.4)
        self.duck_btn.scale_to_parent(0.4)


        self.jump_btn.move(650, 500)
        self.duck_btn.move(800, 400)


        self.jump_btn.clicked.connect(self.jump)
        self.duck_btn.pressed.connect(self.start_duck)
        self.duck_btn.released.connect(self.end_duck)


        self.distance = 0.0
        self.distance_label = QtWidgets.QLabel("Distance: 0 m", self)
        self.distance_label.setStyleSheet("color: white; font-size: 22px; font-weight: bold;")
        self.distance_label.move(20, 20)

        self.lives = 3
        self.lives_label = QtWidgets.QLabel(f"Lives: {self.lives}", self)
        self.lives_label.setStyleSheet("color: red; font-size: 22px; font-weight: bold;")
        self.lives_label.move(20, 50)

        self.obstacles = []
        self.pigeons = []

        self.spawn_on_cooldown = False
        self.spawn_on_cooldown_timer = QtCore.QTimer(self)
        self.spawn_on_cooldown_timer.setSingleShot(True)
        self.spawn_on_cooldown_timer.timeout.connect(self.reset_spawn_on_cooldown)

        self.spawn_timer = QtCore.QTimer(self)
        self.spawn_timer.timeout.connect(self.spawn_random_entity)
        self.spawn_timer.start(1500)

        self.game_timer = QtCore.QTimer(self)
        self.game_timer.timeout.connect(self.update_game)
        self.game_timer.start(30)

        self.run_timer = QtCore.QTimer(self)
        self.run_timer.timeout.connect(self.update_run_animation)
        self.run_timer.start(100)

        self.is_flashing = False
        self.flash_count = 0
        self.is_invincible = False
        self.flash_timer = QtCore.QTimer(self)
        self.flash_timer.timeout.connect(self.do_flash)
        self.invincible_timer = QtCore.QTimer(self)
        self.invincible_timer.setSingleShot(True)
        self.invincible_timer.timeout.connect(self.end_invincible)
        



    def jump(self):
        if not self.is_jumping:
            self.is_jumping = True
            self.jump_velocity = 17.5

    def update_jump(self):
        x, y = self.stanley.x(), self.stanley.y()
        y -= self.jump_velocity
        self.jump_velocity += self.gravity
        if y >= 310:
            y = 310
            self.is_jumping = False
        self.stanley.move(x, y)

    def start_duck(self):
        if not self.is_jumping:
            self.is_ducking = True
            self.stanley.move(self.stanley.x(), 315)

    def end_duck(self):
        self.is_ducking = False
        self.stanley.move(self.stanley.x(), 315)

    def spawn_random_entity(self):
        if self.spawn_on_cooldown:
            return
        entity_type = random.choice(["obstacle", "pigeon"])
        if entity_type == "obstacle":
            self.spawn_obstacle()
        else:
            self.spawn_pigeon()
        self.spawn_on_cooldown = True
        cooldown_time = random.uniform(1800, 3200)
        self.spawn_on_cooldown_timer.start(int(cooldown_time))

    def reset_spawn_on_cooldown(self):
        self.spawn_on_cooldown = False

    def spawn_obstacle(self):
        obs = QtWidgets.QLabel(self)
        pix = QtGui.QPixmap(f"{ROOT_RESOURCE_DIR}/images/obstacle.png")
        size = random.randint(30, 70)
        obs.setPixmap(pix.scaled(size, size, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))
        obs.resize(size, size)
        obs.move(self.width(), 370 + (50 - size) // 2)
        obs.show()
        self.obstacles.append(obs)

    def spawn_pigeon(self):
        pigeon = FlyingPigeon(self)
        self.pigeons.append(pigeon)

    def update_game(self):
        if self.is_jumping:
            self.update_jump()
        self.distance += 0.5
        self.distance_label.setText(f"Distance: {int(self.distance)} m")
        for obs in list(self.obstacles):
            obs.move(obs.x() - 10, obs.y())
            if obs.x() < -50:
                try:
                    if obs in self.obstacles:
                        self.obstacles.remove(obs)
                except Exception:
                    pass
                try:
                    obs.deleteLater()
                except Exception:
                    pass
            elif self.check_collision(self.stanley, obs):
                self.handle_collision(obs)
        for pigeon in list(self.pigeons):
            try:
                pigeon.move(pigeon.x() - 12, pigeon.y())
            except RuntimeError:
                try:
                    if pigeon in self.pigeons:
                        self.pigeons.remove(pigeon)
                except Exception:
                    pass
                continue
            if self.check_collision(self.stanley, pigeon) and not self.is_ducking:
                self.handle_collision(pigeon)
                continue
            if pigeon.x() < -100:
                try:
                    pigeon.cleanup()
                except Exception:
                    pass
                try:
                    if pigeon in self.pigeons:
                        self.pigeons.remove(pigeon)
                except Exception:
                    pass
                try:
                    pigeon.deleteLater()
                except Exception:
                    pass

    def check_collision(self, stanley, obj):
        return stanley.geometry().intersects(obj.geometry())

    def handle_collision(self, obj):
        if self.is_invincible:
            return
        if obj in self.obstacles:
            try:
                self.obstacles.remove(obj)
            except Exception:
                pass
        elif obj in self.pigeons:
            try:
                if hasattr(obj, "cleanup"):
                    obj.cleanup()
                self.pigeons.remove(obj)
            except Exception:
                pass
        try:
            obj.deleteLater()
        except Exception:
            pass
        self.is_flashing = True
        self.flash_count = 0
        self.is_invincible = True
        self.invincible_timer.start(1000)
        self.flash_stanley()

    def flash_stanley(self):
        self.flash_timer.start(150)

    def do_flash(self):
        if self.flash_count >= 6:
            self.flash_timer.stop()
            self.is_flashing = False
            self.lives -= 1
            self.lives_label.setText(f"Lives: {self.lives}")
            if self.lives <= 0:
                self.game_over()
            return
        if self.flash_count % 2 == 0:
            effect = QtWidgets.QGraphicsColorizeEffect()
            effect.setColor(QtGui.QColor(255, 0, 0))
            self.stanley.setGraphicsEffect(effect)
        else:
            self.stanley.setGraphicsEffect(None)
        self.flash_count += 1

    def end_invincible(self):
        self.is_invincible = False
        self.stanley.setGraphicsEffect(None)

    def update_run_animation(self):
        if self.is_jumping:
            return
        frames = self.duck_frames if self.is_ducking else self.run_frames
        self.current_frame = (self.current_frame + 1) % len(frames)
        current_pix = frames[self.current_frame]
        self.stanley.setPixmap(current_pix.scaled(100, 100, QtCore.Qt.KeepAspectRatio, QtCore.Qt.SmoothTransformation))

    def game_over(self):
        try:
            self.game_timer.stop()
        except Exception:
            pass
        try:
            self.spawn_timer.stop()
        except Exception:
            pass
        try:
            self.run_timer.stop()
        except Exception:
            pass
        for p in list(self.pigeons):
            try:
                p.cleanup()
            except Exception:
                pass
            try:
                p.deleteLater()
            except Exception:
                pass
        self.pigeons.clear()
        for o in list(self.obstacles):
            try:
                o.deleteLater()
            except Exception:
                pass
        self.obstacles.clear()
        self.close()
        self.over_ui = GameOverUI(self.distance, parent=maya_main_window())
        self.over_ui.show()
        
    def resizeEvent(self, event):
        scale_factor = self.width() / 960  
        self.jump_btn.scale_to_parent(0.4 * scale_factor)
        self.duck_btn.scale_to_parent(0.4 * scale_factor)

        self.jump_btn.move(int(self.width() * 0.68), int(self.height() * 0.80))
        self.duck_btn.move(int(self.width() * 0.80), int(self.height() * 0.80))
        super().resizeEvent(event)

class GameOverUI(QtWidgets.QDialog):
    def __init__(self, score, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Game Over")
        self.resize(960, 540)
        self.aspect_ratio = 16 / 9
        self.setStyleSheet(f"""
            QDialog {{
                border-image: url({ROOT_RESOURCE_DIR}/images/gameOverPage.png) 0 0 0 0 stretch stretch;
            }}
            QPushButton {{
                border: none;
                background: transparent;
            }}
        """)
        self.score_label = QtWidgets.QLabel(f"Your Distance: {int(score)} m", self)
        self.score_label.setStyleSheet("color: white; font-size: 26px; font-weight: bold;")
        self.restart_btn = AspectRatioButton(f"{ROOT_RESOURCE_DIR}/images/restartButton.png", self)
        self.quit_btn = AspectRatioButton(f"{ROOT_RESOURCE_DIR}/images/quitButton.png", self)
        self.restart_btn.clicked.connect(self.restart_game)
        self.quit_btn.clicked.connect(self.close_game)

    def resizeEvent(self, event):
        scale_factor = self.width() / 960
        self.score_label.move(20, self.height() - 60)
        self.restart_btn.scale_to_parent(scale_factor)
        self.quit_btn.scale_to_parent(scale_factor)
        self.restart_btn.move(int(self.width()*0.7 - self.restart_btn.width()/2),
                              int(self.height()*0.7 - self.restart_btn.height()/2))
        self.quit_btn.move(int(self.width()*0.7 - self.quit_btn.width()/2),
                           int(self.height()*0.85 - self.quit_btn.height()/2))
        super().resizeEvent(event)

    def restart_game(self):
        self.close()
        run_main_menu()

    def close_game(self):
        self.close()

class MainMenuUI(QtWidgets.QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Find'em Stanley Game")
        self.resize(960, 540)
        self.aspect_ratio = 16 / 9
        self.setStyleSheet(f"""
            QDialog {{
                border-image: url({ROOT_RESOURCE_DIR}/images/startPage.png) 0 0 0 0 stretch stretch;
            }}
            QPushButton {{
                border: none;
                background: transparent;
            }}
        """)
        self.start_btn = AspectRatioButton(f"{ROOT_RESOURCE_DIR}/images/startButton.png", self)
        self.quit_btn = AspectRatioButton(f"{ROOT_RESOURCE_DIR}/images/quitButton.png", self)
        self.start_btn.clicked.connect(self.start_game)
        self.quit_btn.clicked.connect(self.close)

    def resizeEvent(self, event):
        scale_factor = self.width() / 960
        self.start_btn.scale_to_parent(scale_factor)
        self.quit_btn.scale_to_parent(scale_factor)
        self.start_btn.move(int(self.width()*0.7 - self.start_btn.width()/2),
                            int(self.height()*0.7 - self.start_btn.height()/2))
        self.quit_btn.move(int(self.width()*0.7 - self.quit_btn.width()/2),
                           int(self.height()*0.85 - self.quit_btn.height()/2))
        super().resizeEvent(event)

    def start_game(self):
        self.close()
        self.game = stanleyGameUI(parent=maya_main_window())
        self.game.show()

def run_main_menu():
    global main_menu
    try:
        main_menu.close()
    except Exception:
        pass
    main_menu = MainMenuUI(parent=maya_main_window())
    main_menu.show()

run_main_menu()
