from flask import Flask, render_template, request, redirect, url_for, flash, session, jsonify, g
import pymysql
import random
import json
import secrets
import re
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename
import uuid
import time

app = Flask(__name__)
app.secret_key = 'Parol'
app.config['PERMANENT_SESSION_LIFETIME'] = timedelta(days=7)

# ==================== КОНФИГУРАЦИЯ ====================

UPLOAD_FOLDER = 'static/uploads/avatars'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}
MAX_FILE_SIZE = 5 * 1024 * 1024

app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER
app.config['MAX_CONTENT_LENGTH'] = MAX_FILE_SIZE

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# ==================== ТІЛДЕР ЖҮЙЕСІ ====================

TRANSLATIONS = {
    'kk': {
        'home': 'Басты бет',
        'play': 'Ойнау',
        'scores': 'Ұпайлар',
        'login': 'Кіру',
        'register': 'Тіркелу',
        'logout': 'Шығу',
        'welcome': 'Қош келдіңіз!',
        'hello': 'Сәлем!',
        'please_register': 'Тіркеліңіз немесе логинмен кіріңіз!',
        'name': 'Қазақша',
        'profile': 'Профиль',
        'display_name': 'Көрсетілетін аты',
        'full_name': 'Толық аты',
        'phone': 'Телефон',
        'bio': 'Өзі туралы',
        'save_changes': 'Өзгерістерді сақтау',
        'delete_account': 'Аккаунтты жою',
        'email': 'Email',
        'password': 'Құпиясөз',
        'submit': 'Жіберу',
        'no_account': 'Аккаунтыңыз жоқ па?',
        'have_account': 'Аккаунтыңыз бар ма?',
        'forgot_password': 'Парольді ұмыттыңыз ба?',
        'reset_password': 'Парольді қалпына келтіру',
        'enter_email': 'Email енгізіңіз',
        'send_reset_link': 'Қалпына келтіру сілтемесін жіберу',
        'reset_link_sent': 'Қалпына келтіру сілтемесі email-ге жіберілді!',
        'new_password': 'Жаңа пароль',
        'confirm_password': 'Парольді қайталаңыз',
        'change_password': 'Парольді өзгерту',
        'password_changed': 'Пароль сәтті өзгертілді!',
        'invalid_token': 'Жарамсыз немесе мерзімі өткен токен',
        'passwords_not_match': 'Парольдер сәйкес емес',
        'or': 'немесе',
        'continue_with_google': 'Google арқылы жалғастуру',
        'continue_with_apple': 'Apple арқылы жалғастыру',
        'continue_with_phone': 'Телефон нөмірі арқылы',
        'phone_number': 'Телефон нөмірі',
        'enter_phone': 'Телефон нөміріңізді енгізіңіз',
        'send_code': 'Код жіберу',
        'verification_code': 'Растау коды',
        'enter_code': 'СМС-ке келген кодты енгізіңіз',
        'verify': 'Растау',
        'code_sent': 'Растау коды жіберілді!',
        'invalid_code': 'Қате код',
        'resend_code': 'Кодты қайта жіберу',
        'phone_verified': 'Телефон нөмірі расталды!',
        'level': 'Деңгей',
        'points': 'Ұпай',
        'time_left': 'Уақыт:',
        'seconds': 'секунд',
        'timeout': 'Уақыт аяқталды!',
        'correct_answer': 'Дұрыс жауап!',
        'wrong_answer': 'Қате жауап!',
        'word': 'Сөз',
        'image': 'суреті',
        'return_home': 'Басты бетке оралу',
        'play_again': 'Қайта ойнау',
        'next_level': 'Келесі деңгей',
        'game_over': 'Ойын аяқталды',
        'final_score': 'Қорытынды ұпай',
        'best_score': 'Үздік нәтиже',
        'ranking': 'Рейтинг',
        'your_rank': 'Сіздің орныңыз',
        'total_players': 'Барлық ойыншылар',
    },
    'ru': {
        'home': 'Главная',
        'play': 'Играть',
        'scores': 'Очки',
        'login': 'Войти',
        'register': 'Регистрация',
        'logout': 'Выйти',
        'welcome': 'Добро пожаловать!',
        'hello': 'Привет!',
        'please_register': 'Зарегистрируйтесь или войдите!',
        'name': 'Русский',
        'profile': 'Профиль',
        'display_name': 'Отображаемое имя',
        'full_name': 'Полное имя',
        'phone': 'Телефон',
        'bio': 'О себе',
        'save_changes': 'Сохранить изменения',
        'delete_account': 'Удалить аккаунт',
        'email': 'Email',
        'password': 'Пароль',
        'submit': 'Отправить',
        'no_account': 'Нет аккаунта?',
        'have_account': 'Уже есть аккаунт?',
        'forgot_password': 'Забыли пароль?',
        'reset_password': 'Восстановление пароля',
        'enter_email': 'Введите email',
        'send_reset_link': 'Отправить ссылку для сброса',
        'reset_link_sent': 'Ссылка для сброса отправлена на email!',
        'new_password': 'Новый пароль',
        'confirm_password': 'Подтвердите пароль',
        'change_password': 'Изменить пароль',
        'password_changed': 'Пароль успешно изменен!',
        'invalid_token': 'Недействительный или просроченный токен',
        'passwords_not_match': 'Пароли не совпадают',
        'or': 'или',
        'continue_with_google': 'Продолжить с Google',
        'continue_with_apple': 'Продолжить с Apple',
        'continue_with_phone': 'Продолжить с телефоном',
        'phone_number': 'Номер телефона',
        'enter_phone': 'Введите номер телефона',
        'send_code': 'Отправить код',
        'verification_code': 'Код подтверждения',
        'enter_code': 'Введите код из SMS',
        'verify': 'Подтвердить',
        'code_sent': 'Код подтверждения отправлен!',
        'invalid_code': 'Неверный код',
        'resend_code': 'Отправить код повторно',
        'phone_verified': 'Номер телефона подтвержден!',
        'level': 'Уровень',
        'points': 'Очки',
        'time_left': 'Время:',
        'seconds': 'секунд',
        'timeout': 'Время вышло!',
        'correct_answer': 'Правильный ответ!',
        'wrong_answer': 'Неправильный ответ!',
        'word': 'Слово',
        'image': 'изображение',
        'return_home': 'Вернуться на главную',
        'play_again': 'Играть снова',
        'next_level': 'Следующий уровень',
        'game_over': 'Игра окончена',
        'final_score': 'Итоговый счет',
        'best_score': 'Лучший результат',
        'ranking': 'Рейтинг',
        'your_rank': 'Ваше место',
        'total_players': 'Всего игроков',
    },
    'en': {
        'home': 'Home',
        'play': 'Play',
        'scores': 'Scores',
        'login': 'Login',
        'register': 'Register',
        'logout': 'Logout',
        'welcome': 'Welcome!',
        'hello': 'Hello',
        'please_register': 'Please register or login!',
        'name': 'English',
        'profile': 'Profile',
        'display_name': 'Display Name',
        'full_name': 'Full Name',
        'phone': 'Phone',
        'bio': 'Biography',
        'save_changes': 'Save Changes',
        'delete_account': 'Delete Account',
        'email': 'Email',
        'password': 'Password',
        'submit': 'Submit',
        'no_account': 'No account?',
        'have_account': 'Already have an account?',
        'forgot_password': 'Forgot Password?',
        'reset_password': 'Reset Password',
        'enter_email': 'Enter your email',
        'send_reset_link': 'Send Reset Link',
        'reset_link_sent': 'Reset link has been sent to your email!',
        'new_password': 'New Password',
        'confirm_password': 'Confirm Password',
        'change_password': 'Change Password',
        'password_changed': 'Password changed successfully!',
        'invalid_token': 'Invalid or expired token',
        'passwords_not_match': 'Passwords do not match',
        'or': 'or',
        'continue_with_google': 'Continue with Google',
        'continue_with_apple': 'Continue with Apple',
        'continue_with_phone': 'Continue with Phone',
        'phone_number': 'Phone Number',
        'enter_phone': 'Enter your phone number',
        'send_code': 'Send Code',
        'verification_code': 'Verification Code',
        'enter_code': 'Enter code from SMS',
        'verify': 'Verify',
        'code_sent': 'Verification code sent!',
        'invalid_code': 'Invalid code',
        'resend_code': 'Resend Code',
        'phone_verified': 'Phone number verified!',
        'level': 'Level',
        'points': 'Points',
        'time_left': 'Time:',
        'seconds': 'seconds',
        'timeout': 'Time out!',
        'correct_answer': 'Correct answer!',
        'wrong_answer': 'Wrong answer!',
        'word': 'Word',
        'image': 'image',
        'return_home': 'Return to home',
        'play_again': 'Play again',
        'next_level': 'Next level',
        'game_over': 'Game over',
        'final_score': 'Final score',
        'best_score': 'Best score',
        'ranking': 'Ranking',
        'your_rank': 'Your rank',
        'total_players': 'Total players',
    }
}

LANGUAGES = {
    'kk': {'name': 'Қаз', 'flag': '🇰🇿'},
    'ru': {'name': 'Рус', 'flag': '🇷🇺'},
    'en': {'name': 'English', 'flag': '🇺🇸'}
}


# ==================== ДАТАБАЗА ФУНКЦИЯЛАРЫ ====================

def get_db():
    """Базаға қосылу"""
    try:
        conn = pymysql.connect(
            host='localhost',
            user='root',
            password='Parol_735',
            database='birdemee',
            cursorclass=pymysql.cursors.DictCursor,
            charset='utf8mb4'
        )
        return conn
    except pymysql.Error as e:
        print(f"Базаға қосылу қатесі: {e}")
        return None


def init_database():
    """Базаны инициализациялау"""
    conn = get_db()
    if not conn:
        print("❌ Базаға қосылу мүмкін емес")
        return False

    cursor = conn.cursor()
    try:
        # Негізгі кестелерді тексеру
        cursor.execute("SHOW TABLES LIKE 'users'")
        if not cursor.fetchone():
            print("⚠️ База бос, SQL файлын орындаңыз")
            return False

        # Демо пайдаланушыны тексеру
        cursor.execute("SELECT id FROM users WHERE email = 'demo@example.com'")
        if not cursor.fetchone():
            print("⚠️ Демо пайдаланушы жоқ")

        print("✅ База дайын")
        return True

    except Exception as e:
        print(f"❌ Базаны тексеру қатесі: {e}")
        return False
    finally:
        cursor.close()
        conn.close()


# ==================== ЖАЛПЫ ФУНКЦИЯЛАР ====================

def get_current_language():
    """Ағымдағы тілді алу"""
    return session.get('language', 'kk')


def get_translation(key):
    """Аударма алу"""
    current_lang = get_current_language()
    return TRANSLATIONS.get(current_lang, {}).get(key, TRANSLATIONS['kk'].get(key, key))


def log_login_attempt(user_id, login_method, success=True, failure_reason=None):
    """Кіру тарихын жазу"""
    conn = get_db()
    if not conn:
        return

    cursor = conn.cursor()
    try:
        ip_address = request.remote_addr
        user_agent = request.headers.get('User-Agent', '')[:500]

        cursor.execute("""
            INSERT INTO login_history 
            (user_id, login_method, ip_address, user_agent, success, failure_reason) 
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (user_id, login_method, ip_address, user_agent, success, failure_reason))

        if not success:
            # Сәтсіз кіру әрекеттерін санау
            cursor.execute("""
                UPDATE users 
                SET failed_login_attempts = failed_login_attempts + 1,
                    account_locked_until = CASE 
                        WHEN failed_login_attempts >= 5 THEN DATE_ADD(NOW(), INTERVAL 30 MINUTE)
                        ELSE account_locked_until
                    END
                WHERE id = %s
            """, (user_id,))

        conn.commit()
    except Exception as e:
        print(f"Кіру тарихын жазу қатесі: {e}")
    finally:
        cursor.close()
        conn.close()


def update_last_login(user_id):
    """Соңғы кіру уақытын жаңарту"""
    conn = get_db()
    if not conn:
        return

    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE users 
            SET last_login = NOW(),
                failed_login_attempts = 0,
                account_locked_until = NULL
            WHERE id = %s
        """, (user_id,))
        conn.commit()
    except Exception as e:
        print(f"Соңғы кіру уақытын жаңарту қатесі: {e}")
    finally:
        cursor.close()
        conn.close()


@app.route('/change_language/<lang>')
def change_language(lang):
    """Тілді өзгерту"""
    if lang in LANGUAGES:
        session['language'] = lang

        # Пайдаланушы кірген болса, оның баптауларын жаңарту
        if 'user_id' in session:
            conn = get_db()
            if conn:
                cursor = conn.cursor()
                try:
                    cursor.execute("""
                        UPDATE user_settings 
                        SET language = %s 
                        WHERE user_id = %s
                    """, (lang, session['user_id']))
                    conn.commit()
                except:
                    pass
                finally:
                    cursor.close()
                    conn.close()

        flash(f"Тіл {LANGUAGES[lang]['name']} тіліне өзгертілді", "success")

    return redirect(request.referrer or url_for('index'))


@app.context_processor
def inject_languages():
    """Шаблондарға тілдерді енгізу"""
    current_lang = get_current_language()
    return {
        'current_language': current_lang,
        'languages': LANGUAGES,
        't': get_translation
    }


# ==================== НЕГІЗГІ БЕТТЕР ====================

@app.route('/')
def index():
    """Басты бет"""
    logged_in = 'user_id' in session

    if logged_in:
        # Пайдаланушы ақпаратын алу
        conn = get_db()
        cursor = conn.cursor()

        try:
            cursor.execute("""
                SELECT u.display_name, s.current_level, s.total_score, r.rank_position
                FROM users u
                LEFT JOIN scores s ON u.id = s.user_id
                LEFT JOIN rating r ON u.id = r.user_id
                WHERE u.id = %s
            """, (session['user_id'],))

            user_info = cursor.fetchone()

            # Рейтингті алу
            cursor.execute("""
                SELECT u.display_name, r.total_score, r.rank_position
                FROM rating r
                JOIN users u ON r.user_id = u.id
                ORDER BY r.total_score DESC
                LIMIT 10
            """)

            leaderboard = cursor.fetchall()

            return render_template('index.html',
                                   logged_in=logged_in,
                                   user_info=user_info,
                                   leaderboard=leaderboard)

        except Exception as e:
            print(f"Басты бет қатесі: {e}")
            return render_template('index.html', logged_in=logged_in)
        finally:
            cursor.close()
            conn.close()

    return render_template('index.html', logged_in=logged_in)


@app.route('/login_options')
def login_options():
    """Кіру опциялары"""
    if 'user_id' in session:
        return redirect(url_for('index'))
    return render_template('login_options.html')


# ==================== ТІРКЕЛУ ====================

@app.route('/register', methods=['GET', 'POST'])
def register():
    """Тіркелу беті"""
    if request.method == 'POST':
        # Деректерді алу
        email = request.form.get('email', '').strip()
        phone = request.form.get('phone', '').strip()
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        address = request.form.get('address', '').strip()
        password = request.form.get('password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        # Валидация
        errors = []

        if not email and not phone:
            errors.append("Email немесе телефон нөмірін енгізіңіз")

        if not first_name:
            errors.append("Атыңызды енгізіңіз")

        if not last_name:
            errors.append("Тегіңізді енгізіңіз")

        if not password:
            errors.append("Парольді енгізіңіз")

        if password != confirm_password:
            errors.append("Парольдер сәйкес емес")

        if len(password) < 6:
            errors.append("Пароль кемінде 6 таңбадан тұруы керек")

        if email and not re.match(r'^[^@]+@[^@]+\.[^@]+$', email):
            errors.append("Email дұрыс емес")

        if phone and not re.match(r'^\+?[0-9]{10,15}$', phone):
            errors.append("Телефон нөмірі дұрыс емес")

        if errors:
            for error in errors:
                flash(error, "danger")
            return redirect(url_for('register'))

        conn = get_db()
        if not conn:
            flash("Базаға қосылу қатесі", "danger")
            return redirect(url_for('register'))

        cursor = conn.cursor()

        try:
            # Бірегейдікті тексеру
            if email:
                cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
                if cursor.fetchone():
                    flash("Бұл email тіркеліп қойған!", "danger")
                    return redirect(url_for('register'))

            if phone:
                cursor.execute("SELECT id FROM users WHERE phone = %s", (phone,))
                if cursor.fetchone():
                    flash("Бұл телефон нөмірі тіркеліп қойған!", "danger")
                    return redirect(url_for('register'))

            # Парольді хэштеу
            hashed_password = generate_password_hash(password)

            # Display name жасау
            display_name = f"{first_name} {last_name}"

            # Пайдаланушыны тіркеу
            cursor.execute("""
                INSERT INTO users 
                (email, phone, first_name, last_name, address, password_hash, display_name, is_verified) 
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
            """, (
                email if email else None,
                phone if phone else None,
                first_name,
                last_name,
                address if address else None,
                hashed_password,
                display_name,
                True  # Демо режимде автоматты растау
            ))

            user_id = cursor.lastrowid

            # Score кестесіне енгізу
            cursor.execute("""
                INSERT INTO scores (user_id, total_score, current_level) 
                VALUES (%s, %s, %s)
            """, (user_id, 100, 1))

            # Rating кестесіне енгізу
            cursor.execute("""
                INSERT INTO rating (user_id, total_score, weekly_score, monthly_score, daily_score) 
                VALUES (%s, %s, %s, %s, %s)
            """, (user_id, 100, 0, 0, 0))

            # Баптаулар кестесіне енгізу
            cursor.execute("""
                INSERT INTO user_settings (user_id, language) 
                VALUES (%s, %s)
            """, (user_id, get_current_language()))

            conn.commit()

            # Сессияға сақтау
            session['user_id'] = user_id
            session['email'] = email if email else phone
            session['display_name'] = display_name
            session['login_method'] = 'email'
            session.permanent = True

            # Кіру тарихын жазу
            log_login_attempt(user_id, 'email', success=True)
            update_last_login(user_id)

            flash("Тіркелу сәтті аяқталды! Қош келдіңіз!", "success")
            return redirect(url_for('index'))

        except pymysql.IntegrityError as e:
            conn.rollback()
            if 'Duplicate entry' in str(e):
                flash("Бұл email немесе телефон нөмірі тіркеліп қойған!", "danger")
            else:
                flash(f"Тіркелу қатесі: {str(e)}", "danger")
            return redirect(url_for('register'))

        except Exception as e:
            conn.rollback()
            print(f"Тіркелу қатесі: {e}")
            flash(f"Тіркелу қатесі: {str(e)}", "danger")
            return redirect(url_for('register'))

        finally:
            cursor.close()
            conn.close()

    return render_template('register.html')


# ==================== ДӘСТҮРЛІ КІРУ ====================

@app.route('/traditional_login', methods=['GET', 'POST'])
def traditional_login():
    """Дәстүрлі кіру (email/пароль)"""
    if request.method == 'POST':
        email_or_phone = request.form.get('email_or_phone', '').strip()
        password = request.form.get('password', '').strip()

        if not email_or_phone or not password:
            flash("Email/телефон және парольді енгізіңіз", "danger")
            return redirect(url_for('traditional_login'))

        conn = get_db()
        if not conn:
            flash("Базаға қосылу қатесі", "danger")
            return redirect(url_for('traditional_login'))

        cursor = conn.cursor()

        try:
            # Пайдаланушыны іздеу
            cursor.execute("""
                SELECT * FROM users 
                WHERE (email = %s OR phone = %s) 
                AND is_active = TRUE
            """, (email_or_phone, email_or_phone))

            user = cursor.fetchone()

            if not user:
                flash("Қате email/телефон немесе пароль", "danger")
                return redirect(url_for('traditional_login'))

            # Аккаунт бұғатталған ба тексеру
            if user.get('account_locked_until') and user['account_locked_until'] > datetime.now():
                time_left = user['account_locked_until'] - datetime.now()
                minutes_left = int(time_left.total_seconds() // 60)
                flash(f"Аккаунт бұғатталған. {minutes_left} минуттан кейін қайталап көріңіз", "danger")
                return redirect(url_for('traditional_login'))

            # Парольді тексеру
            if not user.get('password_hash') or not check_password_hash(user['password_hash'], password):
                log_login_attempt(user['id'], 'email', success=False, failure_reason="Қате пароль")
                flash("Қате email/телефон немесе пароль", "danger")
                return redirect(url_for('traditional_login'))

            # Сессияға сақтау
            session['user_id'] = user['id']
            session['email'] = user['email'] or user['phone']
            session['display_name'] = user.get('display_name') or f"{user['first_name']} {user['last_name']}"
            session['login_method'] = 'email'
            session.permanent = True

            # Кіру тарихын жазу
            log_login_attempt(user['id'], 'email', success=True)
            update_last_login(user['id'])

            flash("Қош келдіңіз!", "success")
            return redirect(url_for('index'))

        except Exception as e:
            print(f"Кіру қатесі: {e}")
            flash("Кіру қатесі", "danger")
            return redirect(url_for('traditional_login'))

        finally:
            cursor.close()
            conn.close()

    return render_template('traditional_login.html')


# ==================== GOOGLE КІРУ (ДЕМО) ====================

@app.route('/login/google')
def login_google():
    """Google кіру (демо режим)"""
    try:
        # Демо үшін кездейсоқ email жасау
        random_id = secrets.token_hex(8)
        demo_email = f"google_{random_id}@gmail.com"
        demo_name = f"Google User {random_id[:4]}"

        conn = get_db()
        if not conn:
            flash("Базаға қосылу қатесі", "danger")
            return redirect(url_for('login_options'))

        cursor = conn.cursor()

        try:
            # Пайдаланушыны іздеу немесе жасау
            cursor.execute("SELECT * FROM users WHERE email = %s", (demo_email,))
            user = cursor.fetchone()

            if not user:
                # Жаңа пайдаланушыны тіркеу
                cursor.execute("""
                    INSERT INTO users 
                    (email, first_name, last_name, display_name, is_verified) 
                    VALUES (%s, %s, %s, %s, %s)
                """, (demo_email, "Google", "User", demo_name, True))

                user_id = cursor.lastrowid

                # Score қосу
                cursor.execute("""
                    INSERT INTO scores (user_id, total_score, current_level) 
                    VALUES (%s, %s, %s)
                """, (user_id, 1000, 1))

                # Rating қосу
                cursor.execute("""
                    INSERT INTO rating (user_id, total_score) 
                    VALUES (%s, %s)
                """, (user_id, 1000))

                # Баптаулар қосу
                cursor.execute("""
                    INSERT INTO user_settings (user_id, language) 
                    VALUES (%s, %s)
                """, (user_id, get_current_language()))

            else:
                user_id = user['id']
                demo_name = user.get('display_name') or demo_name

            # Social login жаңарту/қосу
            provider_id = f"google_{secrets.token_hex(16)}"
            cursor.execute("""
                INSERT INTO social_logins 
                (user_id, provider, provider_id, email, display_name) 
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                    display_name = VALUES(display_name),
                    updated_at = NOW()
            """, (user_id, 'google', provider_id, demo_email, demo_name))

            conn.commit()

            # Сессияға сақтау
            session['user_id'] = user_id
            session['email'] = demo_email
            session['display_name'] = demo_name
            session['login_method'] = 'google'
            session['is_demo'] = True
            session.permanent = True

            # Кіру тарихын жазу
            log_login_attempt(user_id, 'google', success=True)
            update_last_login(user_id)

            flash("Google арқылы кіру сәтті аяқталды!", "success")
            return redirect(url_for('index'))

        except Exception as e:
            conn.rollback()
            raise e

        finally:
            cursor.close()
            conn.close()

    except Exception as e:
        print(f"Google кіру қатесі: {e}")
        flash(f"Google кіру қатесі: {str(e)}", "danger")
        return redirect(url_for('login_options'))


# ==================== APPLE КІРУ (ДЕМО) ====================

@app.route('/login/apple')
def login_apple():
    """Apple кіру (демо режим)"""
    try:
        random_id = secrets.token_hex(8)
        demo_email = f"apple_{random_id}@icloud.com"
        demo_name = f"Apple User {random_id[:4]}"

        conn = get_db()
        if not conn:
            flash("Базаға қосылу қатесі", "danger")
            return redirect(url_for('login_options'))

        cursor = conn.cursor()

        try:
            cursor.execute("SELECT * FROM users WHERE email = %s", (demo_email,))
            user = cursor.fetchone()

            if not user:
                cursor.execute("""
                    INSERT INTO users 
                    (email, first_name, last_name, display_name, is_verified) 
                    VALUES (%s, %s, %s, %s, %s)
                """, (demo_email, "Apple", "User", demo_name, True))

                user_id = cursor.lastrowid

                cursor.execute("""
                    INSERT INTO scores (user_id, total_score, current_level) 
                    VALUES (%s, %s, %s)
                """, (user_id, 1000, 1))

                cursor.execute("""
                    INSERT INTO rating (user_id, total_score) 
                    VALUES (%s, %s)
                """, (user_id, 1000))

                cursor.execute("""
                    INSERT INTO user_settings (user_id, language) 
                    VALUES (%s, %s)
                """, (user_id, get_current_language()))

            else:
                user_id = user['id']
                demo_name = user.get('display_name') or demo_name

            provider_id = f"apple_{secrets.token_hex(16)}"
            cursor.execute("""
                INSERT INTO social_logins 
                (user_id, provider, provider_id, email, display_name) 
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                    display_name = VALUES(display_name),
                    updated_at = NOW()
            """, (user_id, 'apple', provider_id, demo_email, demo_name))

            conn.commit()

            session['user_id'] = user_id
            session['email'] = demo_email
            session['display_name'] = demo_name
            session['login_method'] = 'apple'
            session['is_demo'] = True
            session.permanent = True

            log_login_attempt(user_id, 'apple', success=True)
            update_last_login(user_id)

            flash("Apple арқылы кіру сәтті аяқталды!", "success")
            return redirect(url_for('index'))

        except Exception as e:
            conn.rollback()
            raise e

        finally:
            cursor.close()
            conn.close()

    except Exception as e:
        print(f"Apple кіру қатесі: {e}")
        flash(f"Apple кіру қатесі: {str(e)}", "danger")
        return redirect(url_for('login_options'))


# ==================== ТЕЛЕФОН КІРУ ====================

@app.route('/phone_login')
def phone_login():
    """Телефон кіру беті"""
    return render_template('phone_login.html')


@app.route('/send_phone_code', methods=['POST'])
def send_phone_code():
    """Телефонға код жіберу"""
    phone_number = request.form.get('phone_number', '').strip()

    if not phone_number:
        return jsonify({'success': False, 'message': 'Телефон нөмірін енгізіңіз'})

    # Тек сандарды қалу
    phone_number = ''.join(filter(str.isdigit, phone_number))

    if len(phone_number) < 10:
        return jsonify({'success': False, 'message': 'Қате телефон нөмірі'})

    # Форматтау
    if not phone_number.startswith('+'):
        phone_number = f"+7{phone_number[-10:]}"

    # Код жасау
    verification_code = str(random.randint(100000, 999999))
    expires_at = datetime.now() + timedelta(minutes=10)

    conn = get_db()
    if not conn:
        return jsonify({'success': False, 'message': 'База қатесі'})

    cursor = conn.cursor()

    try:
        # Ескі кодтарды тазарту
        cursor.execute("DELETE FROM phone_verifications WHERE phone_number = %s AND expires_at < NOW()",
                       (phone_number,))

        # Жаңа кодты сақтау
        cursor.execute("""
            INSERT INTO phone_verifications 
            (phone_number, verification_code, expires_at) 
            VALUES (%s, %s, %s)
        """, (phone_number, verification_code, expires_at))

        conn.commit()

        # Сессияға сақтау (тест режимі үшін)
        session['phone_number'] = phone_number
        session['verification_code'] = verification_code

        return jsonify({
            'success': True,
            'message': 'Код жіберілді (тест режимі)',
            'code': verification_code  # Тест үшін кодты қайтарамыз
        })

    except Exception as e:
        return jsonify({'success': False, 'message': f'Қате: {str(e)}'})
    finally:
        cursor.close()
        conn.close()


@app.route('/verify_phone_code', methods=['POST'])
def verify_phone_code():
    """Телефон кодын растау"""
    phone_number = session.get('phone_number')
    entered_code = request.form.get('verification_code', '').strip()

    if not phone_number or not entered_code:
        return jsonify({'success': False, 'message': 'Деректер жетіксіз'})

    conn = get_db()
    if not conn:
        return jsonify({'success': False, 'message': 'База қатесі'})

    cursor = conn.cursor()

    try:
        # Кодты тексеру (нақты жүйеде SMS арқылы растау керек)
        # Біз тест режимінде сессиядағы кодты тексереміз
        stored_code = session.get('verification_code')

        if entered_code == stored_code:
            # Пайдаланушыны іздеу немесе жасау
            cursor.execute("SELECT * FROM users WHERE phone = %s", (phone_number,))
            user = cursor.fetchone()

            if not user:
                # Жаңа пайдаланушыны тіркеу
                display_name = f"Телефон {phone_number[-4:]}"
                cursor.execute("""
                    INSERT INTO users 
                    (phone, first_name, last_name, display_name, is_verified) 
                    VALUES (%s, %s, %s, %s, %s)
                """, (phone_number, "Телефон", "Пайдаланушы", display_name, True))

                user_id = cursor.lastrowid

                cursor.execute("""
                    INSERT INTO scores (user_id, total_score, current_level) 
                    VALUES (%s, %s, %s)
                """, (user_id, 1000, 1))

                cursor.execute("""
                    INSERT INTO rating (user_id, total_score) 
                    VALUES (%s, %s)
                """, (user_id, 1000))

                cursor.execute("""
                    INSERT INTO user_settings (user_id, language) 
                    VALUES (%s, %s)
                """, (user_id, get_current_language()))

            else:
                user_id = user['id']
                display_name = user.get('display_name') or f"Телефон {phone_number[-4:]}"

            # Social login жаңарту/қосу
            cursor.execute("""
                INSERT INTO social_logins 
                (user_id, provider, provider_id, email, display_name) 
                VALUES (%s, %s, %s, %s, %s)
                ON DUPLICATE KEY UPDATE 
                    display_name = VALUES(display_name),
                    updated_at = NOW()
            """, (user_id, 'phone', phone_number, None, display_name))

            # Растау кодын жаңарту (нақты жүйеде)
            cursor.execute("""
                UPDATE phone_verifications 
                SET verified = TRUE 
                WHERE phone_number = %s AND verification_code = %s
            """, (phone_number, entered_code))

            conn.commit()

            # Сессияны тазарту
            session.pop('phone_number', None)
            session.pop('verification_code', None)

            # Сессияға сақтау
            session['user_id'] = user_id
            session['email'] = phone_number
            session['display_name'] = display_name
            session['login_method'] = 'phone'
            session.permanent = True

            # Кіру тарихын жазу
            log_login_attempt(user_id, 'phone', success=True)
            update_last_login(user_id)

            return jsonify({
                'success': True,
                'message': 'Телефон нөмірі расталды!',
                'redirect': url_for('index')
            })

        return jsonify({'success': False, 'message': 'Қате код'})

    except Exception as e:
        return jsonify({'success': False, 'message': f'Қате: {str(e)}'})
    finally:
        cursor.close()
        conn.close()


# ==================== ПАРОЛЬДІ ҚАЛПЫНА КЕЛТІРУ ====================

@app.route('/forgot_password')
def forgot_password():
    """Парольді ұмыттым беті"""
    return render_template('forgot_password.html')


@app.route('/send_reset_code', methods=['POST'])
def send_reset_code():
    """Қалпына келтіру кодын жіберу"""
    email_or_phone = request.form.get('email_or_phone', '').strip()

    if not email_or_phone:
        flash("Email немесе телефон нөмірін енгізіңіз", "danger")
        return redirect(url_for('forgot_password'))

    conn = get_db()
    if not conn:
        flash("Базаға қосылу қатесі", "danger")
        return redirect(url_for('forgot_password'))

    cursor = conn.cursor()

    try:
        # Пайдаланушыны іздеу
        cursor.execute("""
            SELECT id, email, phone FROM users 
            WHERE (email = %s OR phone = %s) 
            AND is_active = TRUE
        """, (email_or_phone, email_or_phone))

        user = cursor.fetchone()

        if not user:
            flash("Пайдаланушы табылмады", "danger")
            return redirect(url_for('forgot_password'))

        # Код жасау
        reset_code = str(random.randint(100000, 999999))
        reset_token = secrets.token_hex(32)
        expires_at = datetime.now() + timedelta(minutes=30)

        # Ескі токендерді тазарту
        cursor.execute("""
            UPDATE password_resets 
            SET used = TRUE 
            WHERE user_id = %s AND used = FALSE
        """, (user['id'],))

        # Жаңа токенді сақтау
        cursor.execute("""
            INSERT INTO password_resets 
            (user_id, reset_token, reset_code, expires_at) 
            VALUES (%s, %s, %s, %s)
        """, (user['id'], reset_token, reset_code, expires_at))

        conn.commit()

        # Сессияға сақтау (тест режимі үшін)
        session['reset_email'] = email_or_phone
        session['reset_code'] = reset_code
        session['reset_token'] = reset_token

        # Нақты жүйеде email/SMS жіберу керек
        # Біз тест режимінде кодты қайтарамыз
        flash(f"Тест режимі: Қалпына келтіру коды: {reset_code}", "success")
        return redirect(url_for('reset_password'))

    except Exception as e:
        flash(f"Қате орын алды: {str(e)}", "danger")
        return redirect(url_for('forgot_password'))
    finally:
        cursor.close()
        conn.close()


@app.route('/reset_password', methods=['GET', 'POST'])
def reset_password():
    """Парольді қалпына келтіру"""
    if request.method == 'POST':
        reset_code = request.form.get('reset_code', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()

        if not reset_code or not new_password or not confirm_password:
            flash("Барлық өрістерді толтырыңыз", "danger")
            return redirect(url_for('reset_password'))

        if new_password != confirm_password:
            flash("Парольдер сәйкес емес", "danger")
            return redirect(url_for('reset_password'))

        if len(new_password) < 6:
            flash("Пароль кемінде 6 таңбадан тұруы керек", "danger")
            return redirect(url_for('reset_password'))

        stored_code = session.get('reset_code')
        stored_email = session.get('reset_email')

        if not stored_code or not stored_email:
            flash("Код жарамсыз немесе мерзімі өткен", "danger")
            return redirect(url_for('forgot_password'))

        # Тест режимінде сессиядағы кодты тексеру
        if str(reset_code) != str(stored_code):
            flash("Қате код!", "danger")
            return redirect(url_for('reset_password'))

        conn = get_db()
        if not conn:
            flash("Базаға қосылу қатесі", "danger")
            return redirect(url_for('reset_password'))

        cursor = conn.cursor()

        try:
            # Пайдаланушыны табу
            cursor.execute("SELECT id FROM users WHERE email = %s OR phone = %s", (stored_email, stored_email))
            user = cursor.fetchone()

            if not user:
                flash("Пайдаланушы табылмады", "danger")
                return redirect(url_for('forgot_password'))

            # Парольді жаңарту
            hashed_password = generate_password_hash(new_password)
            cursor.execute("""
                UPDATE users 
                SET password_hash = %s, 
                    last_password_change = NOW(),
                    failed_login_attempts = 0,
                    account_locked_until = NULL
                WHERE id = %s
            """, (hashed_password, user['id']))

            # Токенді пайдаланылған деп белгілеу
            reset_token = session.get('reset_token')
            if reset_token:
                cursor.execute("""
                    UPDATE password_resets 
                    SET used = TRUE 
                    WHERE reset_token = %s AND user_id = %s
                """, (reset_token, user['id']))

            conn.commit()

            # Сессияны тазарту
            session.pop('reset_email', None)
            session.pop('reset_code', None)
            session.pop('reset_token', None)

            flash("✅ Пароль сәтті өзгертілді!", "success")
            return redirect(url_for('traditional_login'))

        except Exception as e:
            flash(f"Қате орын алды: {str(e)}", "danger")
            return redirect(url_for('reset_password'))
        finally:
            cursor.close()
            conn.close()

    return render_template('reset_password.html')


# ==================== ОЙЫН ФУНКЦИЯЛАРЫ ====================

def get_word_for_level(level):
    """Деңгейге сәйкес сөз алу"""
    level = min(max(1, level), 5)  # 1-5 деңгейлер

    conn = get_db()
    if not conn:
        return None

    cursor = conn.cursor()

    try:
        # Күрделілік деңгейі бойынша сөз алу
        cursor.execute("""
            SELECT id, word, correct_image, wrong_image1, wrong_image2, wrong_image3
            FROM words 
            WHERE difficulty_level = %s 
            AND is_active = TRUE
            ORDER BY RAND()
            LIMIT 1
        """, (level,))

        word_data = cursor.fetchone()

        if not word_data:
            # Егер сөз табылмаса, кез келген сөз алу
            cursor.execute("""
                SELECT id, word, correct_image, wrong_image1, wrong_image2, wrong_image3
                FROM words 
                WHERE is_active = TRUE
                ORDER BY RAND()
                LIMIT 1
            """)
            word_data = cursor.fetchone()

        return word_data

    except Exception as e:
        print(f"Сөз алу қатесі: {e}")
        return None
    finally:
        cursor.close()
        conn.close()


@app.route('/game/level/<int:level>')
def game_level(level):
    """Ойын деңгейі"""
    if 'user_id' not in session:
        flash("Алдымен тіркелу немесе кіру қажет!", "danger")
        return redirect(url_for('login_options'))

    # Деңгейді тексеру (1-5)
    level = min(max(1, level), 5)

    # Сөз алу
    word_data = get_word_for_level(level)

    if not word_data:
        flash("Сөздер табылмады", "danger")
        return redirect(url_for('index'))

    # Суреттерді дайындау
    images = [
        {"path": f"images/{word_data['correct_image']}", "is_correct": True, "image_name": word_data['correct_image']},
        {"path": f"images/{word_data['wrong_image1']}", "is_correct": False, "image_name": word_data['wrong_image1']},
        {"path": f"images/{word_data['wrong_image2']}", "is_correct": False, "image_name": word_data['wrong_image2']},
        {"path": f"images/{word_data['wrong_image3']}", "is_correct": False, "image_name": word_data['wrong_image3']}
    ]

    # Кездейсоқтау
    random.shuffle(images)

    # Ойын сессиясын бастау
    session_code = secrets.token_hex(16)
    session['game_session'] = session_code
    session['current_level'] = level
    session['game_score'] = 0
    session['game_start_time'] = time.time()

    return render_template('game_level.html',
                           word=word_data['word'],
                           images=images,
                           level=level,
                           max_level=5,
                           session_code=session_code)


@app.route('/submit_answer', methods=['POST'])
def submit_answer():
    """Жауапты тексеру"""
    if 'user_id' not in session:
        return jsonify({"status": "error", "message": "Кіру қажет"})

    data = request.get_json()
    is_correct = data.get('is_correct', False)
    word_id = data.get('word_id')
    selected_image = data.get('selected_image')
    time_spent = data.get('time_spent', 0)

    user_id = session['user_id']
    current_level = session.get('current_level', 1)
    session_code = session.get('game_session')

    conn = get_db()
    if not conn:
        return jsonify({"status": "error", "message": "База қатесі"})

    cursor = conn.cursor()

    try:
        # Ұпай есептеу
        points = 10 if is_correct else 0
        if is_correct:
            bonus = max(0, 15 - time_spent)  # Уақыт бонусы
            points += bonus

        # Ойын тарихын жазу
        if word_id:
            cursor.execute("""
                INSERT INTO game_history 
                (user_id, session_id, word_id, level, selected_image, 
                 is_correct, score_earned, time_spent) 
                VALUES (%s, 
                    (SELECT id FROM game_sessions WHERE session_code = %s LIMIT 1),
                    %s, %s, %s, %s, %s, %s)
            """, (user_id, session_code, word_id, current_level, selected_image,
                  is_correct, points, time_spent))

        # Сөз статистикасын жаңарту
        if word_id:
            cursor.execute("""
                UPDATE words 
                SET times_shown = times_shown + 1,
                    correct_guesses = correct_guesses + %s,
                    incorrect_guesses = incorrect_guesses + %s
                WHERE id = %s
            """, (1 if is_correct else 0, 0 if is_correct else 1, word_id))

        # Пайдаланушы статистикасын жаңарту
        if is_correct:
            cursor.execute("""
                UPDATE scores 
                SET total_score = total_score + %s,
                    correct_answers = correct_answers + 1,
                    current_streak = current_streak + 1,
                    longest_streak = GREATEST(longest_streak, current_streak + 1),
                    total_play_time = total_play_time + %s
                WHERE user_id = %s
            """, (points, time_spent, user_id))
        else:
            cursor.execute("""
                UPDATE scores 
                SET wrong_answers = wrong_answers + 1,
                    current_streak = 0,
                    total_play_time = total_play_time + %s
                WHERE user_id = %s
            """, (time_spent, user_id))

        # Рейтингті жаңарту
        if is_correct:
            cursor.execute("""
                UPDATE rating 
                SET total_score = total_score + %s,
                    daily_score = daily_score + %s,
                    weekly_score = weekly_score + %s,
                    monthly_score = monthly_score + %s
                WHERE user_id = %s
            """, (points, points, points, points, user_id))

        conn.commit()

        # Сессияны жаңарту
        if is_correct:
            session['game_score'] = session.get('game_score', 0) + points

        return jsonify({
            "status": "success",
            "is_correct": is_correct,
            "points_earned": points,
            "total_score": session.get('game_score', 0),
            "next_level": current_level + 1 if is_correct and current_level < 5 else current_level
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})
    finally:
        cursor.close()
        conn.close()


@app.route('/complete_game', methods=['POST'])
def complete_game():
    """Ойынды аяқтау"""
    if 'user_id' not in session:
        return jsonify({"status": "error", "message": "Кіру қажет"})

    data = request.get_json()
    final_score = data.get('final_score', 0)
    total_time = data.get('total_time', 0)
    session_code = session.get('game_session')

    conn = get_db()
    if not conn:
        return jsonify({"status": "error", "message": "База қатесі"})

    cursor = conn.cursor()

    try:
        # Ойын сессиясын жаңарту
        cursor.execute("""
            UPDATE game_sessions 
            SET end_time = NOW(),
                is_completed = TRUE,
                total_time_spent = %s
            WHERE session_code = %s
        """, (total_time, session_code))

        # Пайдаланушы статистикасын жаңарту
        cursor.execute("""
            UPDATE scores 
            SET games_played = games_played + 1,
                games_won = games_won + 1,
                best_score = GREATEST(best_score, %s),
                last_played = NOW()
            WHERE user_id = %s
        """, (final_score, session['user_id']))

        # Деңгейді жаңарту
        if final_score > 100:
            cursor.execute("""
                UPDATE scores 
                SET current_level = LEAST(5, current_level + 1)
                WHERE user_id = %s
            """, (session['user_id'],))

        conn.commit()

        # Сессияны тазарту
        session.pop('game_session', None)
        session.pop('current_level', None)
        session.pop('game_score', None)
        session.pop('game_start_time', None)

        return jsonify({
            "status": "success",
            "final_score": final_score,
            "message": "Ойын сәтті аяқталды!"
        })

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})
    finally:
        cursor.close()
        conn.close()


# ==================== ПРОФИЛЬ ФУНКЦИЯЛАРЫ ====================

@app.route('/profile')
def profile():
    """Профиль беті"""
    if 'user_id' not in session:
        flash("Алдымен кіру керек", "warning")
        return redirect(url_for('login_options'))

    conn = get_db()
    if not conn:
        flash('Базаға қосылу қатесі', 'danger')
        return redirect(url_for('index'))

    cursor = conn.cursor()

    try:
        user_id = session['user_id']

        # Пайдаланушы деректерін алу
        cursor.execute("""
            SELECT 
                u.*,
                s.total_score,
                s.current_level,
                s.games_played,
                s.games_won,
                s.correct_answers,
                s.wrong_answers,
                s.best_score,
                s.current_streak,
                s.longest_streak,
                r.rank_position,
                r.weekly_score,
                r.monthly_score,
                us.language,
                us.theme
            FROM users u
            LEFT JOIN scores s ON u.id = s.user_id
            LEFT JOIN rating r ON u.id = r.user_id
            LEFT JOIN user_settings us ON u.id = us.user_id
            WHERE u.id = %s
        """, (user_id,))

        user_data = cursor.fetchone()

        if not user_data:
            flash('Пайдаланушы табылмады', 'danger')
            return redirect(url_for('index'))

        # Соңғы ойын тарихын алу
        cursor.execute("""
            SELECT gh.play_time, w.word, gh.is_correct, gh.score_earned, gh.level
            FROM game_history gh
            LEFT JOIN words w ON gh.word_id = w.id
            WHERE gh.user_id = %s
            ORDER BY gh.play_time DESC
            LIMIT 10
        """, (user_id,))

        game_history = cursor.fetchall()

        # Кіру тарихын алу
        cursor.execute("""
            SELECT login_time, login_method, ip_address, success
            FROM login_history
            WHERE user_id = %s
            ORDER BY login_time DESC
            LIMIT 10
        """, (user_id,))

        login_history = cursor.fetchall()

        # Әлеуметтік кірулерді алу
        cursor.execute("""
            SELECT provider, created_at
            FROM social_logins
            WHERE user_id = %s
            ORDER BY created_at DESC
        """, (user_id,))

        social_logins = cursor.fetchall()

        # Аватар URL
        avatar_url = user_data.get('avatar_url') or 'default_avatar.jpg'
        if not avatar_url.startswith('http'):
            avatar_url = url_for('static', filename=f'uploads/avatars/{avatar_url}')

        return render_template('profile.html',
                               user=user_data,
                               avatar_url=avatar_url,
                               game_history=game_history,
                               login_history=login_history,
                               social_logins=social_logins)

    except Exception as e:
        print(f"Профиль алу қатесі: {e}")
        flash('Профиль алу қатесі', 'danger')
        return redirect(url_for('index'))
    finally:
        cursor.close()
        conn.close()


@app.route('/update_profile', methods=['POST'])
def update_profile():
    """Профильді жаңарту"""
    if 'user_id' not in session:
        return jsonify({'success': False, 'message': 'Кіру керек'})

    try:
        display_name = request.form.get('display_name', '').strip()
        first_name = request.form.get('first_name', '').strip()
        last_name = request.form.get('last_name', '').strip()
        phone = request.form.get('phone', '').strip()
        address = request.form.get('address', '').strip()

        conn = get_db()
        if not conn:
            return jsonify({'success': False, 'message': 'Базаға қосылу қатесі'})

        cursor = conn.cursor()

        # Аватарды өңдеу
        avatar_filename = None
        if 'avatar' in request.files:
            file = request.files['avatar']
            if file and file.filename:
                # Файл атын қауіпсіз ету
                filename = secure_filename(file.filename)
                if '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS:
                    # Ескі аватарды жою
                    cursor.execute("SELECT avatar_url FROM users WHERE id = %s", (session['user_id'],))
                    result = cursor.fetchone()

                    if result and result['avatar_url'] and result['avatar_url'] != 'default_avatar.jpg':
                        old_avatar = result['avatar_url']
                        old_path = os.path.join(app.config['UPLOAD_FOLDER'], old_avatar)
                        if os.path.exists(old_path):
                            os.remove(old_path)

                    # Жаңа аватарды сақтау
                    unique_filename = f"{uuid.uuid4().hex}_{filename}"
                    file_path = os.path.join(app.config['UPLOAD_FOLDER'], unique_filename)
                    file.save(file_path)

                    avatar_filename = unique_filename

        # Жаңарту айнымалыларын дайындау
        update_fields = []
        update_values = []

        if display_name:
            update_fields.append("display_name = %s")
            update_values.append(display_name)
            session['display_name'] = display_name

        if first_name:
            update_fields.append("first_name = %s")
            update_values.append(first_name)

        if last_name:
            update_fields.append("last_name = %s")
            update_values.append(last_name)

        if phone:
            update_fields.append("phone = %s")
            update_values.append(phone)
            if not session.get('email'):
                session['email'] = phone

        if address:
            update_fields.append("address = %s")
            update_values.append(address)

        if avatar_filename:
            update_fields.append("avatar_url = %s")
            update_values.append(avatar_filename)

        update_fields.append("updated_at = NOW()")

        if update_fields:
            update_values.append(session['user_id'])

            query = f"""
                UPDATE users 
                SET {', '.join(update_fields)}
                WHERE id = %s
            """

            cursor.execute(query, tuple(update_values))
            conn.commit()

        cursor.close()
        conn.close()

        return jsonify({'success': True, 'message': 'Профиль сәтті жаңартылды'})

    except Exception as e:
        print(f"Профильді жаңарту қатесі: {e}")
        return jsonify({'success': False, 'message': 'Қате орын алды'})


# ==================== ШЫҒУ ====================

@app.route('/logout')
def logout():
    """Шығу"""
    session.clear()
    flash('Сіз шықтыңыз!', 'success')
    return redirect(url_for('index'))


# ==================== БАСТЫ ФУНКЦИЯ ====================

if __name__ == "__main__":
    print("=" * 60)
    print("🎮 VOCABULARY GAME СЕРВЕРІ")
    print("=" * 60)

    # Базаны инициализациялау
    if init_database():
        print("✅ База дайын")
    else:
        print("❌ Базаны инициализациялау қатесі")
        print("ℹ️ MySQL базасын SQL файлымен құрыңыз")

    print("🌐 Браузерде: http://127.0.0.1:5000")
    print("🔑 Демо аккаунттар:")
    print("   • Тіркелу беті арқылы")
    print("   • /login/google - Google демо")
    print("   • /login/apple - Apple демо")
    print("   • Телефон кіру - Телефон демо")
    print("👤 Тіркелу: /register")
    print("🔐 Кіру: /traditional_login")
    print("📧 Демо email: demo@example.com / demo123")
    print("=" * 60)

    app.run(debug=True, host='127.0.0.1', port=5000)