import speech_recognition as sr
import pyttsx3
import os
import sys
import subprocess
import webbrowser
import glob


class VoiceAssistant:
    def __init__(self):
        # Ініціалізація синтезатора мовлення
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", 180)  # Швидкість мовлення
        self.engine.setProperty("volume", 1)  # Гучність

        # Спроба знайти український голос
        voices = self.engine.getProperty("voices")
        self.engine.setProperty("voice", voices[0].id)  # За замовчуванням перший голос
        for voice in voices:
            if "ukrainian" in voice.name.lower() or "uk" in voice.name.lower():
                self.engine.setProperty("voice", voice.id)
                break

        # Ініціалізація розпізнавання голосу
        self.recognizer = sr.Recognizer()
        self.search_path = "C:\\Users\\" if sys.platform == "win32" else "/home/"
        # Визначення шляху до робочого столу
        self.desktop_path = os.path.join(os.path.expanduser("~"), "Desktop")

        # Словник популярних вебсайтів
        self.websites = {
            "ютуб": "https://www.youtube.com",
            "youtube": "https://www.youtube.com",
            "гугл": "https://www.google.com",
            "google": "https://www.google.com",
            "фacebook": "https://www.facebook.com",
            "фейсбук": "https://www.facebook.com",
            "вконтакте": "https://vk.com",
            "вк": "https://vk.com",
            "твіттер": "https://x.com",
            "twitter": "https://x.com",
            "інстаграм": "https://www.instagram.com",
            "instagram": "https://www.instagram.com"
        }

        # Словник програм із можливими шляхами (для Windows) або командами (для Linux)
        self.programs = {
            "опера": {"win32": "opera.exe", "linux": "opera", "macos": "open -a Opera"},
            "opera": {"win32": "opera.exe", "linux": "opera", "macos": "open -a Opera"},
            "браузер": {"win32": "chrome.exe", "linux": "google-chrome", "macos": "open -a 'Google Chrome'"},
            "chrome": {"win32": "chrome.exe", "linux": "google-chrome", "macos": "open -a 'Google Chrome'"},
            "нотатник": {"win32": "notepad.exe", "linux": "gedit", "macos": "open -a TextEdit"},
            "калькулятор": {"win32": "calc.exe", "linux": "gnome-calculator", "macos": "open -a Calculator"}
        }

    def speak(self, text):
        """Виводить текст у консоль і відтворює його голосом."""
        print("Асистент:", text)
        self.engine.say(text)
        self.engine.runAndWait()

    def listen(self, prompt="Скажіть команду..."):
        """Слухає голосову команду користувача."""
        self.speak(prompt)
        try:
            with sr.Microphone() as source:
                print(prompt)
                self.recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
            command = self.recognizer.recognize_google(audio, language="uk-UA")
            print("Ви сказали:", command)
            return command.lower()
        except sr.WaitTimeoutError:
            self.speak("Час очікування минув. Спробуйте ще раз.")
            return ""
        except sr.UnknownValueError:
            self.speak("Вибачте, я не зрозумів команду.")
            return ""
        except sr.RequestError as e:
            self.speak(f"Помилка сервісу розпізнавання: {e}")
            return ""
        except Exception as e:
            self.speak(f"Виникла помилка: {e}")
            return ""

    def find_files(self, filename):
        """Шукає файли за назвою, спочатку на робочому столі, потім у вказаній директорії."""
        results = []

        # Спочатку пошук на робочому столі
        try:
            for root, _, files in os.walk(self.desktop_path):
                for file in files:
                    if filename.lower() in file.lower():
                        results.append(os.path.join(root, file))
        except PermissionError:
            self.speak("Немає доступу до робочого столу.")

        # Якщо на робочому столі нічого не знайдено, шукаємо в іншій директорії
        if not results:
            try:
                for root, _, files in os.walk(self.search_path):
                    # Пропускаємо робочий стіл, щоб уникнути повторного пошуку
                    if root.startswith(self.desktop_path):
                        continue
                    for file in files:
                        if filename.lower() in file.lower():
                            results.append(os.path.join(root, file))
            except PermissionError:
                self.speak("Немає доступу до деяких директорій.")

        return results

    def find_program_path(self, program_exe):
        """Шукає шлях до виконуваного файлу програми (для Windows)."""
        if sys.platform != "win32":
            return program_exe  # Для Linux/MacOS повертаємо команду як є
        # Типові шляхи для пошуку програм на Windows
        search_paths = [
            "C:\\Users\\user\\Desktop\\",
            "C:\\",
            "D:\\",
            "E:\\",
            "F:\\",
            os.path.join(os.path.expanduser("~"), "AppData\\Local\\Programs\\")
        ]
        for path in search_paths:
            try:
                matches = glob.glob(os.path.join(path, "**", program_exe), recursive=True)
                if matches:
                    return matches[0]
            except Exception:
                continue
        return None

    def open_program(self, program_name):
        """Відкриває програму за назвою."""
        program_info = self.programs.get(program_name)
        if not program_info:
            self.speak(f"Програма {program_name} не підтримується")
            return

        platform = "win32" if sys.platform == "win32" else "linux" if sys.platform.startswith("linux") else "macos"
        program = program_info.get(platform)

        if not program:
            self.speak(f"Програма {program_name} не підтримується на цій платформі")
            return

        try:
            if sys.platform == "win32":
                # Шукаємо шлях до програми
                program_path = self.find_program_path(program)
                if program_path:
                    subprocess.run([program_path], shell=True)
                    self.speak(f"Відкриваю програму {program_name}")
                else:
                    self.speak(f"Програма {program_name} не знайдена на вашому комп'ютері")
            else:
                # Для Linux/MacOS використовуємо команду напряму
                subprocess.run([program], shell=(sys.platform != "win32"))
                self.speak(f"Відкриваю програму {program_name}")
        except Exception as e:
            self.speak(f"Не вдалося відкрити програму {program_name}: {e}")

    def open_website(self, site_name):
        """Відкриває вебсайт у браузері за замовчуванням."""
        url = self.websites.get(site_name)
        if url:
            try:
                webbrowser.open(url)
                self.speak(f"Відкриваю {site_name}")
            except Exception as e:
                self.speak(f"Не вдалося відкрити сайт {site_name}: {e}")
        else:
            # Спробуємо відкрити як прямий URL
            try:
                if not site_name.startswith("http"):
                    site_name = "https://" + site_name
                webbrowser.open(site_name)
                self.speak(f"Відкриваю {site_name}")
            except Exception as e:
                self.speak(f"Не вдалося відкрити сайт {site_name}: {e}")

    def set_search_path(self, path):
        """Встановлює новий шлях пошуку."""
        if os.path.exists(path):
            self.search_path = path
            self.speak(f"Шлях пошуку змінено на {path}")
        else:
            self.speak("Вказаний шлях не існує.")

    def run(self):
        """Основний цикл асистента."""
        self.speak("Привіт! Я голосовий асистент. Скажіть, що відкрити: файл, програму, сайт, змінити шлях чи вихід.")

        while True:
            cmd = self.listen("Назвіть команду: файл, програму, сайт, 'змінити шлях' або 'вихід'")
            if not cmd:
                continue

            if "вихід" in cmd:
                self.speak("До зустрічі!")
                break
            elif "змінити шлях" in cmd:
                new_path = self.listen("Назвіть новий шлях для пошуку")
                if new_path:
                    self.set_search_path(new_path)
                continue

            # Перевірка на команду для відкриття програми
            for prog in self.programs:
                if prog in cmd:
                    self.open_program(prog)
                    break
            else:
                # Перевірка на команду для відкриття сайту
                for site in self.websites:
                    if site in cmd:
                        self.open_website(site)
                        break
                else:
                    # Пошук файлу, якщо це не програма і не сайт
                    self.speak(f"Шукаю файл {cmd}")
                    matches = self.find_files(cmd)

                    if matches:
                        if len(matches) == 1:
                            self.speak("Файл знайдено, відкриваю його.")
                            self.open_file(matches[0])
                        else:
                            self.speak(f"Знайдено {len(matches)} файлів. Скажіть номер від 1 до {len(matches)}.")
                            for i, match in enumerate(matches, 1):
                                print(f"{i}. {match}")
                            choice_cmd = self.listen("Який файл відкрити?")
                            try:
                                choice = int(choice_cmd)
                                if 1 <= choice <= len(matches):
                                    self.speak("Відкриваю файл")
                                    self.open_file(matches[choice - 1])
                                else:
                                    self.speak("Такого номера немає")
                            except ValueError:
                                self.speak("Не вдалося розпізнати число")
                    else:
                        self.speak("Файл не знайдено")


if __name__ == "__main__":
    assistant = VoiceAssistant()
    assistant.run()