import re
import jdatetime
import telebot
from telebot import apihelper
from telethon import TelegramClient
import asyncio
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton
from ummalqura.hijri_date import HijriDate
from datetime import datetime
from Operations import Operation
from Calculator import evaluate_expression


api_id = 2040
api_hash = "b18441a1ff607e10a989891a5462e627"

# پروکسی HTTP سایفون
proxy = {
    'proxy_type': 'http',
    'addr': '127.0.0.1',
    'port': 52906,
    'username': None,
    'password': None
}

# ساخت کلاینت تلگرام با پروکسی
#tclient = TelegramClient("mysession", api_id, api_hash, proxy=proxy)
tclient = TelegramClient("mysession", api_id, api_hash)
try:
    tclient.start()
    print("Connected successfully!")
except Exception as e:
    print("Warning: Telethon client start failed:", e)

async def talk_to_bot(message: str) -> str:
    """
    پیام را به @PriceNFTbot ارسال می‌کند و پاسخ متن اول/بعد از کلیک روی دکمه را بازمی‌گرداند.
    تابع همیشه رشته برمی‌گرداند (حداقل پیام خام) یا پیام خطا.
    """
    try:
        await tclient.send_message("@PriceNFTbot", message)
        # get_response ممکن است در بعضی نسخه‌ها متفاوت باشد؛ اگر کار نکرد از get_messages استفاده کنید.
        resp = await tclient.get_response("@PriceNFTbot")
        # اگر دکمه داشت، روی اولین دکمه کلیک کن و پیام بعدی را بخوان
        if getattr(resp, "buttons", None):
            button = resp.buttons[0][0]
            await resp.click(button)
            resp_after_click = await tclient.get_response("@PriceNFTbot")
            return getattr(resp_after_click, "text", str(resp_after_click))
        return getattr(resp, "text", str(resp))
    except Exception as e:
        return f"ERROR_TALK_TO_BOT: {e}"


# قسمتی از داده های مورد نیاز
operation = Operation()
operation.start_threading()


# ---- بخش telebot (ربات خودت) ----
BOT_TOKEN = "7227136409:AAEvRV7Q3zK0jhBE97BEsjjjTnyPWc030lY"
bot = telebot.TeleBot(BOT_TOKEN)


# ------------------ صفحه اول/دوم مارک‌آپ ------------------
def page1_markup():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("رفتن به صفحه ۲", callback_data="page2"))
    return markup


def page2_markup():
    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("برگشت به صفحه ۱", callback_data="page1"))
    return markup


# هندلر دکمه‌ها (callback queries)
@bot.callback_query_handler(func=lambda call: True)
def callback_query(call):
    try:
        # صفحه ۲
        if call.data == "page2":
            first_page = getattr(operation, "sayere_arz_ha", {})
            output = "صفحه ی دوم"
            for contry, rial in first_page.items():
                flag = operation.country_flag.get(contry, "")
                tmp = f"{flag} {contry} : {rial}"
                output += "\n" + tmp

            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=output,
                reply_markup=page2_markup()
            )

        # صفحه ۱
        elif call.data == "page1":
            first_page = getattr(operation, "arze_azadT", {})
            output = "صفحه ی اول"
            for contry, rial in first_page.items():
                flag = operation.country_flag.get(contry, "")
                tmp = f"{flag} {contry} : {rial}"
                output += "\n" + tmp

            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=output,
                reply_markup=page1_markup()
            )

        # قبلی/بعدی با فرمت next_1 یا prev_1
        elif call.data.startswith("next_") or call.data.startswith("prev_"):
            action, current_page_s = call.data.split("_", 1)
            current_page = int(current_page_s)
            new_page = current_page + 1 if action == "next" else current_page - 1
            try:
                page_data = operation.get_page_dict(new_page)
            except Exception:
                page_data = {}

            output = f"صفحه {new_page}"
            for contry, rial in page_data.items():
                flag = operation.country_flag.get(contry, "")
                output += f"\n{flag} {contry} : {rial}"

            markup = InlineKeyboardMarkup()
            markup.row(
                InlineKeyboardButton("◀️ قبلی", callback_data=f"prev_{new_page}"),
                InlineKeyboardButton("بعدی ▶️", callback_data=f"next_{new_page}")
            )

            bot.edit_message_text(
                chat_id=call.message.chat.id,
                message_id=call.message.message_id,
                text=output,
                reply_markup=markup
            )
    except Exception as e:
        # لاگ خطا و اطلاع به کاربر
        print("callback error:", e)
        try:
            bot.answer_callback_query(call.id, text="خطا رخ داد")
        except Exception:
            pass


# یک هندلر واحد برای تمام پیام‌های متنی — بهتر از چند هندلر با func=lambda m: True است
@bot.message_handler(func=lambda m: True)
def handle_message(message):
    text = message.text or ""
    text_lower = text.lower()

    # 1) ربات قیمت ارز (صفحه اول)
    if "ربات قیمت ارز" in text_lower:
        try:
            first_page = getattr(operation, "arze_azadT", {})
            output = "صفحه ی اول"
            for contry, rial in first_page.items():
                flag = operation.country_flag.get(contry, "")
                output += f"\n{flag} {contry} : {rial}"
            bot.send_message(message.chat.id, output, reply_markup=page1_markup())
        except Exception as e:
            bot.reply_to(message, f"خطا در دریافت قیمت‌ها: {e}")
        return

    # 2) ربات قیمت ارز دیجیتال (آغاز پیمایش صفحه)
    if "ربات قیمت ارز دیجیتال" in text_lower:
        page_number = 1
        markup = InlineKeyboardMarkup()
        markup.row(
            InlineKeyboardButton("قبلی", callback_data=f"prev_{page_number}"),
            InlineKeyboardButton("بعدی", callback_data=f"next_{page_number}")
        )
        bot.send_message(message.chat.id, str(page_number), reply_markup=markup)
        return

    # 3) تبدیل (فرمت: ربات <عدد> <اسم اول> به <اسم دوم>)
    if "ربات" in text_lower and "به" in text_lower:
        # تلاش برای پیدا کردن عدد و نام‌ها (پذیرش کاما و اعشار)
        pattern = r"ربات\s+([\d,\.]+)\s+(.+?)\s+به\s+(.+)"
        match = re.search(pattern, text)
        if not match:
            bot.reply_to(message, "فرمت نامناسب. مثال: ربات ۱۰ دلار به ریال")
            return

        num_s = match.group(1).replace(",", "")
        try:
            number = float(num_s) if ('.' in num_s) else int(num_s)
        except ValueError:
            bot.reply_to(message, "عدد قابل خواندن نیست.")
            return

        par1 = match.group(2).strip()
        par2 = match.group(3).strip()

        # جستجو در سه دیکشنری مختلف
        def find_price_and_name(name_like):
            for name, q in getattr(operation, "arze_azadT", {}).items():
                if name in name_like:
                    return name, q
            for name, q in getattr(operation, "arze_mobadele_iT", {}).items():
                if name in name_like:
                    return name, q
            for name, q in getattr(operation, "arze_digitalT", {}).items():
                if name in name_like:
                    return name, q
            return None, None

        name1, qeymate1_s = find_price_and_name(par1)
        name2, qeymate2_s = find_price_and_name(par2)

        if not name1 or not name2 or not qeymate1_s or not qeymate2_s:
            bot.reply_to(message, "واحد پول پیدا نشد در دیتاها.")
            return

        try:
            qeymate1 = float(qeymate1_s.replace(",", ""))
            qeymate2 = float(qeymate2_s.replace(",", ""))
            result_value = number * (qeymate2 / qeymate1)
        except Exception as e:
            bot.reply_to(message, f"خطا در محاسبه: {e}")
            return

        # قالب‌بندی خروجی
        if isinstance(number, float):
            number_s = str(number)
        else:
            number_s = str(int(number))

        reply = f"{number_s} {name1} میشه {result_value:.4f} {name2}"
        bot.reply_to(message, reply)
        return

    # 4) فقط 'ربات' + عدد (بدون 'به') — تبدیل به ریال یا مقدار معادل
    if "ربات" in text_lower and "به" not in text_lower:
        match = re.match(r"ربات\s+([\d,\.]+)\s+(.+)", text)
        if match:
            num_s = match.group(1).replace(",", "")
            try:
                number = float(num_s) if '.' in num_s else int(num_s)
            except ValueError:
                bot.reply_to(message, "عدد قابل خواندن نیست.")
                return
            the_name = match.group(2).strip()

            # جستجوی قیمت واحد
            found_price = None
            for name, q in getattr(operation, "arze_azadT", {}).items():
                if name in the_name:
                    found_price = q
                    break
            if not found_price:
                bot.reply_to(message, "واحد پول پیدا نشد.")
                return

            try:
                unit_price = float(found_price.replace(",", ""))
                total = unit_price * number
                # نمایش مناسب: اگر عدد صحیح است بدون اعشار
                if total.is_integer():
                    total_s = str(int(total))
                else:
                    total_s = f"{total:.4f}"
                bot.reply_to(message, f"میشه {total_s} ریال")
            except Exception as e:
                bot.reply_to(message, f"خطا در محاسبه: {e}")
            return

    # 5) قیمت فلزات
    if "ربات" in text_lower and any(w in text_lower for w in ["طلا", "نقره", "پالادیوم", "پلاتین"]):
        try:
            reply = ""
            for name, q in getattr(operation, "felezatT", {}).items():
                emoji = operation.felez_emoj.get(name, "")
                reply += f"{emoji}{name} : {q}\n"
            if not reply:
                reply = "دیتای فلزات موجود نیست."
            bot.reply_to(message, reply)
        except Exception as e:
            bot.reply_to(message, f"خطا: {e}")
        return

    # 6) وضعیت زمان (شمس، قمری، میلادی)
    if "ربات زمان" in text_lower or "رباتزمان" in text_lower:
        now = jdatetime.datetime.now()
        shamsi = now.strftime("امروز %Y/%m/%d \n ساعت %H:%M")
        qamari = HijriDate.today()
        qamari_s = f"{qamari.day} {qamari.month_name} {qamari.year}"
        now_miladi = datetime.now()
        miladi = now_miladi.strftime("%Y/%m/%d %H:%M:%S")

        reply = f"""
🌿🌿🌿
امروز:
{shamsi}

قمری:
{qamari_s}

میلادی:
{miladi}
"""
        bot.reply_to(message, reply)
        return

    # 7) ماشین حساب: "حساب کن <expr>"
    if "حساب کن" in text_lower:
        expr = text.replace("حساب کن", "").strip()
        if not expr:
            bot.reply_to(message, "لطفاً عبارت ریاضی را بعد از 'حساب کن' بنویسید.")
            return
        try:
            res = evaluate_expression(expr, None)
            bot.reply_to(message, f"🧮 {expr} = {res}")
        except Exception as e:
            bot.reply_to(message, f"خطا در محاسبه: {e}")
        return

    # 8) ربات گیفت — تراف با Telethon
    if "ربات گیفت" in text_lower:
        query = text.replace("ربات گیفت", "").strip()
        if not query:
            bot.reply_to(message, "لطفاً متن را بعد از 'ربات گیفت' وارد کنید.")
            return
        try:
            # تماس ناهم‌زمان با telethon
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            res = loop.run_until_complete(talk_to_bot(query))
            # استخراج اعداد $ از پاسخ
            cad = re.findall(r"([\d,\.]+)\s*\$", res)
            if len(cad) >= 3:
                bot.reply_to(message, f"🎁اطلاعات گیفت🎁\nسقف قیمت = {cad[0]}\nمیانگین قیمت = {cad[1]}\nکف قیمت = {cad[2]}")
            else:
                bot.reply_to(message, f"جواب ربات: {res}")
        except Exception as e:
            bot.reply_to(message, f"خطا در تماس با ربات گیفت: {e}")
        return

    # اگر هیچ چیزی تشخیص داده نشد، می‌توانید یک پیام پیش‌فرض ارسال کنید یا نکنید
    # bot.reply_to(message, "دستور شناسایی نشد. از عبارات مانند 'ربات قیمت ارز' یا 'حساب کن' استفاده کنید.")
    return


if __name__ == "__main__":
    print("ربات آماده‌ست...")
    bot.polling()
