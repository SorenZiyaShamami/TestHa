import requests
from bs4 import BeautifulSoup
import threading
import time

class Operation:
    country_flag = {
        'دلار': '🇺🇸', 'یورو': '🇪🇺', 'درهم امارات': '🇦🇪', 'پوند انگلیس': '🇬🇧',
        'لیر ترکیه': '🇹🇷', 'فرانک سوئیس': '🇨🇭', 'یوان چین': '🇨🇳', 'ین ژاپن (100 ین)': '🇯🇵',
        'وون کره جنوبی': '🇰🇷', 'دلار کانادا': '🇨🇦', 'دلار استرالیا': '🇦🇺', 'دلار نیوزیلند': '🇳🇿',
        'دلار سنگاپور': '🇸🇬', 'روپیه هند': '🇮🇳', 'روپیه پاکستان': '🇵🇰', 'دینار عراق': '🇮🇶',
        'پوند سوریه': '🇸🇾', 'افغانی': '🇦🇫', 'کرون دانمارک': '🇩🇰', 'کرون سوئد': '🇸🇪',
        'کرون نروژ': '🇳🇴', 'ریال عربستان': '🇸🇦', 'ریال قطر': '🇶🇦', 'ریال عمان': '🇴🇲',
        'دینار کویت': '🇰🇼', 'دینار بحرین': '🇧🇭', 'رینگیت مالزی': '🇲🇾', 'بات تایلند': '🇹🇭',
        'دلار هنگ کنگ': '🇭🇰', 'روبل روسیه': '🇷🇺', 'منات آذربایجان': '🇦🇿', 'درام ارمنستان': '🇦🇲',
        'لاری گرجستان': '🇬🇪', 'سوم قرقیزستان': '🇰🇬', 'منات ترکمنستان': '🇹🇲',
        'لک آلبانی': '🇦🇱', 'دلار باربادوس': '🇧🇧', 'تاکا بنگلادش': '🇧🇩',
        'لو بلغارستان': '🇧🇬', 'فرانک بوروندی': '🇧🇮', 'دلار برونئی': '🇧🇳',
        'دلار باهاماس': '🇧🇸', 'پوله بوتسوانا': '🇧🇼', 'روبل بلاروس': '🇧🇾',
        'دلار بلیز': '🇧🇿', 'پزوی کوبا': '🇨🇺', 'کرون چک': '🇨🇿', 'فرانک جیبوتی': '🇩🇯',
        'پزوی دومنیکن': '🇩🇴', 'دینار الجزایر': '🇩🇿', 'بیر اتیوپی': '🇪🇹',
        'فرانک گینه': '🇬🇳', 'گواتزال گواتمالا': '🇬🇹', 'دلار گویان': '🇬🇾',
        'لمپیرا هندوراس': '🇭🇳', 'کونا کرواسی': '🇭🇷', 'گورده هایتی': '🇭🇹',
        'کرونا ایسلند': '🇮🇸', 'دلار جامایکا': '🇯🇲', 'شیلینگ کنیا': '🇰🇪',
        'ریل کامبوج': '🇰🇭', 'فرانک کومور': '🇰🇲', 'تنگه قزاقستان': '🇰🇿',
        'کیپ لائوس': '🇱🇦', 'پوند لبنان': '🇱🇧', 'روپیه سریلانکا': '🇱🇰',
        'دلار لیبریا': '🇱🇷', 'لوتی لسوتو': '🇱🇸', 'دینار لیبی': '🇱🇾',
        'درهم مراکش': '🇲🇦', 'لئو مولداوی': '🇲🇩', 'آریاری ماداگاسکار': '🇲🇬',
        'دینار مقدونیه': '🇲🇰', 'کیات میانمار': '🇲🇲', 'پاتاکا ماکائو': '🇲🇴',
        'روپیه موریس': '🇲🇺', 'روفیا مالدیو': '🇲🇻', 'کواچا مالاوی': '🇲🇼',
        'متیکال موزامبیک': '🇲🇿', 'دلار نامبیا': '🇳🇦', 'نیرا نیجریه': '🇳🇬',
        'روپیه نپال': '🇳🇵', 'بولبوئا پاناما': '🇵🇦', 'کینا پاپوا گینه نو': '🇵🇬',
        'پزوی فیلیپین': '🇵🇭', 'لئو رومانی': '🇷🇴', 'دینار صربستان': '🇷🇸',
        'فرانک رواندا': '🇷🇼', 'روپیه سیشل': '🇸🇨', 'پوند سودان': '🇸🇩',
        'پوند سینت هلنا': '🇸🇭', 'شیلینگ سومالی': '🇸🇴', 'کولون السالوادور': '🇸🇻',
        'لیلانگی سوازیلند': '🇸🇿', 'سامانی تاجیکستان': '🇹🇯',
        'دینار تونس': '🇹🇳', 'دلار ترینیداد و توباگو': '🇹🇹', 'شیلینگ تانزانیا': '🇹🇿',
        'شیلینگ اوگاندا': '🇺🇬', 'ریال یمن': '🇾🇪', 'کواچا زامبیا': '🇿🇲',
        'سدی غنا': '🇬🇭', 'سول پرو': '🇵🇪', 'پزوی شیلی': '🇨🇱', 'پوند مصر': '🇪🇬',
        'پزوی مکزیک': '🇲🇽', 'دینار اردن': '🇯🇴', 'رئال برزیل': '🇧🇷',
        'پزوی اروگوئه': '🇺🇾', 'پزوی کلمبیا': '🇨🇴', 'زلوتی لهستان': '🇵🇱',
        'پزوی آرژانتین': '🇦🇷', 'دلار جزایر کیمن': '🇰🇾', 'فورینت مجارستان': '🇭🇺',
        'گورانی پاراگوئه': '🇵🇾', 'هریونیا اوکراین': '🇺🇦', 'رند آفریقای جنوبی': '🇿🇦',
        'کوردوبا نیکاراگوئه': '🇳🇮', 'دلار فیجی': '🇫🇯', 'دلار تایوان': '🇹🇼',
        'سوم ازبکستان': '🇺🇿', 'روپیه اندونزی': '🇮🇩',
        'فرانک آفریقای غربی': '🌍', 'فرانک اقیانوسیه': '🌊', 'دونگ ویتنام': '🇻🇳',
        'دلاسی گامبیا': '🇬🇲', 'فرانک آفریقا': '🌍', 'وانواتو واتو': '🇻🇺',
        'اوگویا موریتانا': '🇲🇷', 'آنتیل گیلدر هلند': '🇳🇱',
        'دوبرا سائوتومه و پرنسیپ': '🇸🇹', 'دلار کارائیب شرقی': '🌴',
        'دلار (بانکی)': '🇺🇸',
        'یورو (بانکی)': '🇪🇺',
        'پوند (بانکی)': '🇬🇧',
        'درهم امارات (بانکی)': '🇦🇪',
        'فرانک سوئیس (بانکی)': '🇨🇭',
        'لیر ترکیه (بانکی)': '🇹🇷',
        'یوان چین (بانکی)': '🇨🇳',
        'صد ین ژاپن (بانکی)': '🇯🇵',
        'دلار سنگاپور (بانکی)': '🇸🇬',
        'دلار استرالیا (بانکی)': '🇦🇺',
        'دلار هنگ کنگ (بانکی)': '🇭🇰',
        'هزار وون کره جنوبی (بانکی)': '🇰🇷',
        'صد بات تایلند (بانکی)': '🇹🇭',
        'رینگیت مالزی (بانکی)': '🇲🇾',
        'صد روپيه نپال (بانکی)': '🇳🇵',
        'روبل روسیه (بانکی)': '🇷🇺',
        'منات آذربایجان (بانکی)': '🇦🇿',
        'صد درام ارمنستان (بانکی)': '🇦🇲',
        'سامانی تاجيکستان (بانکی)': '🇹🇯',
        'صد تنگه قزاقستان (بانکی)': '🇰🇿',
        'کرون سوئد (بانکی)': '🇸🇪',
        'کرون دانمارک (بانکی)': '🇩🇰',
        'کرون نروژ (بانکی)': '🇳🇴',
        'ریال عربستان (بانکی)': '🇸🇦',
        'دینار کویت (بانکی)': '🇰🇼',
        'ریال عمان (بانکی)': '🇴🇲',
        'صد دینار عراق (بانکی)': '🇮🇶',
        'دینار بحرین (بانکی)': '🇧🇭',
        'لیر سوریه (بانکی)': '🇸🇾',
        'ریال قطر (بانکی)': '🇶🇦',
        'دينار ليبی (بانکی)': '🇱🇾',
        'روپیه هند (بانکی)': '🇮🇳',
        'صد روپیه پاکستان (بانکی)': '🇵🇰',
        'افغانی (بانکی)': '🇦🇫',
        'راند آفريقای جنوبی (بانکی)': '🇿🇦',
        'روبل بلاروس (بانکی)': '🇧🇾',
        'منات ترکمنستان (بانکی)': '🇹🇲',
        'صد پزوی فيليپين (بانکی)': '🇵🇭',
        'هزار روپیه اندونزی (بانکی)': '🇮🇩',
        'لاری گرجستان (بانکی)': '🇬🇪',
        'دينار اردن (بانکی)': '🇯🇴',
        'کيات ميانمار (بانکی)': '🇲🇲',
        'ده روپيه سريلانکا (بانکی)': '🇱🇰',
        'صد تاکای بنگلادش (بانکی)': '🇧🇩',
        'دلار نيوزيلند (بانکی)': '🇳🇿',
        'دلار کانادا (بانکی)': '🇨🇦',
        'دلار صرافی\u200c ملی (خرید)': '🇺🇸',
        'یورو صرافی\u200c ملی (خرید)': '🇪🇺',
        'دلار صرافی\u200c ملی (فروش)': '🇺🇸',
        'یورو صرافی\u200c ملی (فروش)': '🇪🇺',
        'دلار (بازار متشکل ارزی)': '🇺🇸',
        'یورو (بازار متشکل ارزی)': '🇪🇺',
        'روبل (بازار متشکل ارزی)': '🇷🇺',
        'دینار عراق (بازار متشکل ارزی)': '🇮🇶',

        'حواله دلار آمریکا شرکتی': '🇺🇸',
        'حواله دلار آمریکا شخصی': '🇺🇸',
        'حواله پوند': '🇬🇧',
        'حواله درهم امارات': '🇦🇪',
        'حواله دلار کانادا': '🇨🇦',
        'حواله دلار استرالیا': '🇦🇺',
        'حواله دلار نیوزلند': '🇳🇿',
        'حواله ین ژاپن': '🇯🇵',
        'حواله روبل روسیه': '🇷🇺',
        'حواله یورو': '🇪🇺',
        'حواله لیر ترکیه': '🇹🇷',
        'حواله روپیه هند': '🇮🇳',
        'حواله کرون سوئد': '🇸🇪',
        'حواله فرانک سوییس': '🇨🇭',
        'حواله یوان چین': '🇨🇳',
        'حواله رینگیت مالزی': '🇲🇾',
        'حواله ریال عمان': '🇴🇲',
        'حواله دینار کویت': '🇰🇼'
    }

    felez_emoj = {"انس پالادیوم": "💰🥉",
             "انس پلاتین": "💰🥇",
             "انس نقره": "💰🥈",
             'انس طلا': "💰🪙"
             }

    def __init__(self):
        self.arze_azadT = None
        self.sayere_arz_haT = None
        self.arze_mobadele_iT = None
        self.arze_sena_xaridT = None
        self.arze_sena_forushT = None
        self.arze_sana_sarafi_meli_xaridT = None
        self.arze_sana_sarafi_meli_forushT = None
        self.bazare_moteshakele_arziT = None
        self.xerid_arze_nimaT = None
        self.forushe_arze_nimaT = None
        self.havaleh_arziT = None
        self.arze_digitalT = None
        self.felezatT = None
        self.qeymate_teterT = None

    def arze_azad (self):
        returned = {}
        #ارز آزاد
        url = "https://www.tgju.org/currency"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")


        tables = [1 , 2]
        rows = list(range(1, 23))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None

                returned.update({currency_name: currency_price_in_rial})
        return returned



    def sayere_arz_ha (self):
        returned = {}
        #سایر ارز ها
        url = "https://www.tgju.org/currency-minor"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")

        tables = [1 , 2]
        rows = list(range(1, 51))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None
                returned.update({currency_name: currency_price_in_rial})
        return returned




    def arze_mobadele_i (self):
        returned = {}
        #ارز مبادله ای
        url = "https://www.tgju.org/bank"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")

        tables = [1 , 2]
        rows = list(range(1, 24))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None
                returned.update({currency_name: currency_price_in_rial})
        return returned


    #ارز سنا خرید
    def arze_sena_xarid(self):
        returned ={}
        url = "https://www.tgju.org/sana"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")

        #1:خرید ( اسکناس )
        tables = [1]
        rows = list(range(1, 21))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None
                returned.update({currency_name: currency_price_in_rial})
        return returned


    # ارز سنا فروش
    def arze_sena_forush(self):
        returned = {}
        url = "https://www.tgju.org/sana"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")

        # 1:خرید ( اسکناس )
        tables = [2]
        rows = list(range(1, 21))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None
                returned.update({currency_name: currency_price_in_rial})
        return returned


    #1:صرافی ملی (خرید)
    def arze_sana_sarafi_meli_xarid (self):
        returned = {}
        url = "https://www.tgju.org/sana"
        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")
        tables = [3 ]
        rows = [1,2]

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None
                returned.update({currency_name: currency_price_in_rial})
        return returned

    #2:صرافی ملی (فروش)
    def arze_sana_sarafi_meli_forush(self):
        returned = {}
        url = "https://www.tgju.org/sana"
        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")
        tables = [4]
        rows = [1, 2]

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None
                returned.update({currency_name: currency_price_in_rial})
        return returned




    #بازار متشکل ارزی
    def bazare_moteshakele_arzi(self):
        returned = {}
        url = "https://www.tgju.org/sana"
        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")
        tables = [5]
        rows = [1, 2, 3, 4]

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None
                returned.update({currency_name: currency_price_in_rial})
        return returned

    #خرید ارز نیما
    def xerid_arze_nima (self):
        returned = {}
        #ارز آزاد
        url = "https://www.tgju.org/%D9%86%D8%B1%D8%AE-%D8%A7%D8%B1%D8%B2-%D9%86%DB%8C%D9%85%D8%A7%DB%8C%DB%8C"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")


        tables = [1 ]
        rows = list(range(1, 22))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None

                returned.update({currency_name: currency_price_in_rial})
        return returned

    #خرید ارز نیما
    def forushe_arze_nima (self):
        returned = {}
        #ارز آزاد
        url = "https://www.tgju.org/%D9%86%D8%B1%D8%AE-%D8%A7%D8%B1%D8%B2-%D9%86%DB%8C%D9%85%D8%A7%DB%8C%DB%8C"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")


        tables = [2]
        rows = list(range(1, 22))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None

                returned.update({currency_name: currency_price_in_rial})
        return returned

    #حواله ارزی
    def havaleh_arzi (self):
        returned = {}
        #ارز آزاد
        url = "https://www.tgju.org/transfer"

        response = requests.get(url)
        html_content = response.text
        soup = BeautifulSoup(html_content, "html.parser")


        tables = [1,2]
        rows = list(range(1, 10))

        for table in tables:
            for row in rows:
                th_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > th")
                currency_name = th_element.get_text(strip=True) if th_element else None

                td_element = soup.select_one(
                    f"#main > div.container.table-row-style > div > div > div:nth-child({table}) > table > tbody > tr:nth-child({row}) > td:nth-child(2)")
                currency_price_in_rial = td_element.get_text(strip=True) if td_element else None

                returned.update({currency_name: currency_price_in_rial})
        return returned



    def arze_digital_peyda_kon(self ,returned , url):
        res = requests.get(url)
        soup = BeautifulSoup(res.text, "html.parser")

        # اسم ارزها
        names = soup.select("td.logo-modal div div div")

        # قیمت ارزها (ستون پنجم هر سطر)
        prices = soup.select("table tbody tr td:nth-child(5)")

        # چاپ جفت اسم و قیمت
        for name, price in zip(names, prices):
            returned.update({name.get_text(strip=True): price.get_text(strip=True)})


    def arze_digital (self , safhe):
        returned = {}

        if safhe == 1 :
            url = "https://www.tgju.org/crypto"
            self.arze_digital_peyda_kon(returned, url)
        else :
            url = f"https://www.tgju.org/crypto/page/{safhe}"
            self.arze_digital_peyda_kon(returned, url)
        return returned



    def felezat (self):
        returned = {}
        url = "https://www.tgju.org/"  # آدرس صفحه
        res = requests.get(url)
        soup = BeautifulSoup(res.text, "html.parser")

        table = soup.find("table", id="gold-table")
        rows = table.tbody.find_all("tr")

        for i in range(0, 4):
            row = rows[i]
            title = row.find("th").get_text(strip=True)
            nf_td = row.find("td", class_="nf")
            value = nf_td.get_text(strip=True)
            returned.update({title: value})
        return returned



    def qeymate_teter(self):
        returned = None
        url = "https://www.tgju.org/"
        res = requests.get(url)
        soup = BeautifulSoup(res.text, "html.parser")
        tether_span = soup.select_one("#l-crypto-tether-irr .info-value span")
        returned =tether_span.get_text(strip=True)
        return returned

    def update (self):

        while True:
            self.arze_azadT = self.arze_azad()
            self.sayere_arz_haT= self.sayere_arz_ha()
            self.arze_mobadele_iT = self.arze_mobadele_i()
            self.arze_sena_xaridT= self.arze_sena_xarid()
            self.arze_sena_forushT = self.arze_sena_forush()
            self.arze_sana_sarafi_meli_xaridT = self.arze_sana_sarafi_meli_xarid()
            self.arze_sana_sarafi_meli_forushT = self.arze_sana_sarafi_meli_forush()
            self.bazare_moteshakele_arziT= self.bazare_moteshakele_arzi()
            self.xerid_arze_nimaT = self.xerid_arze_nima()
            self.forushe_arze_nimaT = self.forushe_arze_nima()
            self.havaleh_arziT = self.havaleh_arzi()
            self.arze_digitalT = self.arze_digital(1)
            self.felezatT = self.felezat()
            self.qeymate_teterT =   self.qeymate_teter()
            time.sleep(3600)

    def start_threading (self):
        self.t = threading.Thread(target=self.update)
        self.t.daemon = True
        self.t.start()


