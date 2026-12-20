"""All words shown on screen, in Urdu and English."""
import json
from pathlib import Path

SCHEMES_UR = json.loads((Path(__file__).parent / "data" / "schemes_ur.json").read_text(encoding="utf-8"))

# field: (Urdu label, English label, Urdu question, English question)
FIELDS = {
    "province": ("صوبہ", "Province", "آپ کس صوبے یا علاقے میں رہتے ہیں؟", "Which province or region do you live in?"),
    "monthly_income": ("گھر کی ماہانہ آمدنی (روپے)", "Monthly family income (Rs.)", "پورے گھر کی ماہانہ آمدنی کتنے روپے ہے؟", "What is the whole family's monthly income in rupees?"),
    "receives_bisp": ("BISP کفالت ملتی ہے", "Receives BISP Kafaalat", "کیا گھر میں کسی کو BISP کفالت کی رقم ملتی ہے؟", "Does anyone at home receive BISP Kafaalat payments?"),
    "owns_plot": ("اپنا رہائشی پلاٹ ہے", "Owns a residential plot", "کیا آپ کے گھرانے کے نام پر رہائشی پلاٹ ہے؟", "Does your family own a residential plot?"),
    "plot_area": ("پلاٹ کا علاقہ", "Plot area", "پلاٹ شہر میں ہے یا گاؤں میں؟", "Is the plot in a city or a village?"),
    "plot_marla": ("پلاٹ کا سائز (مرلہ)", "Plot size (marla)", "پلاٹ کتنے مرلے کا ہے؟", "How many marla is the plot?"),
    "nser_registered": ("NSER سروے میں رجسٹرڈ", "Registered in the NSER survey", "کیا آپ کا گھرانہ NSER سروے میں رجسٹرڈ ہے؟", "Is your household registered in the NSER survey?"),
    "gender": ("جنس", "Gender", "جنس کیا ہے؟", "Gender?"),
    "age": ("عمر (سال)", "Age (years)", "عمر کتنے سال ہے؟", "Age in years?"),
    "age_months": ("عمر (ماہ، 2 سال سے کم)", "Age (months, under 2 only)", "بچے کی عمر کتنے ماہ ہے؟", "Age in months?"),
    "education_level": ("موجودہ تعلیم", "Studying now", "اس وقت کیا پڑھ رہے ہیں؟", "Current level of study?"),
    "institution_type": ("ادارہ", "Institution", "ادارہ سرکاری ہے یا نجی؟", "Is the institution government or private?"),
    "self_finance": ("سیلف فنانس داخلہ", "Self-finance seat", "کیا داخلہ سیلف فنانس پر ہے؟", "Is it a self-finance seat?"),
    "last_exam_percent": ("آخری امتحان کے نمبر (%)", "Last exam marks (%)", "آخری امتحان میں کتنے فیصد نمبر آئے؟", "Marks in the last exam (%)?"),
    "matric_year": ("میٹرک کا سال", "Matric year", "میٹرک کس سال پاس کیا؟", "Year of passing Matric?"),
    "household_head": ("گھرانے کے سربراہ", "Head of household", "کیا NADRA کے ریکارڈ میں گھرانے کے سربراہ ہیں؟", "Head of the family in NADRA records?"),
    "orphan": ("یتیم", "Orphan", "کیا یتیم ہیں؟", "Orphan?"),
    "destitute": ("بے سہارا", "Destitute", "کیا بے سہارا ہیں، یعنی گزر بسر کا کوئی ذریعہ نہیں؟", "Destitute, with no means of support?"),
    "disability": ("معذوری", "Disability", "کیا کوئی معذوری ہے؟", "Any disability?"),
    "parent_disability": ("والد یا والدہ معذور", "Parent has a disability", "کیا والد یا والدہ میں سے کوئی معذور ہیں؟", "Is either parent disabled?"),
    "planning_marriage": ("غیر شادی شدہ، شادی کا ارادہ", "Unmarried and planning to marry", "کیا غیر شادی شدہ ہیں اور جلد شادی کا ارادہ ہے؟", "Unmarried and planning to marry soon?"),
    "pregnant_or_lactating": ("حاملہ یا دودھ پلانے والی", "Pregnant or breastfeeding", "کیا حاملہ ہیں یا بچے کو دودھ پلاتی ہیں؟", "Pregnant or breastfeeding?"),
}

VALUES = {
    True: ("ہاں", "Yes"), False: ("نہیں", "No"), None: ("معلوم نہیں", "Not known"),
    "punjab": ("پنجاب", "Punjab"), "sindh": ("سندھ", "Sindh"), "kp": ("خیبر پختونخوا", "Khyber Pakhtunkhwa"),
    "balochistan": ("بلوچستان", "Balochistan"), "islamabad": ("اسلام آباد", "Islamabad"),
    "gb": ("گلگت بلتستان", "Gilgit-Baltistan"), "ajk": ("آزاد کشمیر", "Azad Kashmir"),
    "urban": ("شہر", "City"), "rural": ("گاؤں", "Village"),
    "male": ("مرد", "Male"), "female": ("عورت", "Female"), "other": ("دیگر", "Other"),
    "none": ("نہیں پڑھ رہے", "Not studying"), "primary": ("پرائمری (1 تا 5)", "Primary (1-5)"),
    "secondary": ("سیکنڈری (6 تا 10)", "Secondary (6-10)"),
    "higher_secondary": ("انٹر (11 تا 12)", "Intermediate (11-12)"),
    "undergraduate": ("یونیورسٹی (بیچلر)", "University (bachelor's)"),
    "postgraduate": ("ماسٹرز یا اس سے آگے", "Postgraduate"),
    "public": ("سرکاری", "Government"), "private": ("نجی", "Private"),
}

PEOPLE = {
    "self": ("آپ", "You"), "mother": ("والدہ", "Mother"), "father": ("والد", "Father"),
    "husband": ("شوہر", "Husband"), "wife": ("بیوی", "Wife"), "son": ("بیٹا", "Son"),
    "daughter": ("بیٹی", "Daughter"), "younger_son": ("چھوٹا بیٹا", "Younger son"),
    "brother": ("بھائی", "Brother"), "sister": ("بہن", "Sister"), "other": ("فرد", "Person"),
}

UI = {
    "title": ("حق دوست", "Haq Dost"),
    "tagline": ("اپنے گھرانے کے لیے سرکاری اسکیمیں اور وظائف تلاش کریں", "Find government schemes and scholarships for your family"),
    "independent": ("یہ سرکاری ویب سائٹ نہیں ہے۔ حتمی فیصلہ ہمیشہ متعلقہ دفتر کرتا ہے۔", "This is not a government website. The official office always makes the final decision."),
    "steps": (["بتائیں", "تفصیل دیکھیں", "نتائج", "درخواست"], ["Tell us", "Check details", "Your matches", "Apply"]),
    "tell_heading": ("اپنے گھرانے کے بارے میں بتائیں", "Tell us about your family"),
    "tell_help": ("بول کر یا لکھ کر علاقہ، آمدنی، اور گھر کے افراد کی عمر اور تعلیم بتائیں۔ نام، شناختی کارڈ یا فون نمبر نہ بتائیں۔", "Speak or type your area, income, and each person's age and education. Do not include names, CNIC or phone numbers."),
    "tell_placeholder": ("مثال: میں لاہور سے ہوں۔ گھر کی آمدنی 30 ہزار روپے ہے۔ میری بیٹی 9 سال کی ہے اور پرائمری اسکول میں ہے۔", "Example: I live in Lahore. Our family income is Rs. 30,000. My daughter is 9 and in primary school."),
    "your_words": ("آپ کی بات", "Your message"),
    "record": ("اپنی آواز ریکارڈ کریں", "Record your voice"),
    "to_text": ("آواز کو تحریر میں بدلیں", "Turn my recording into text"),
    "check_text": ("نیچے تحریر پڑھیں، غلطی درست کریں، پھر آگے بڑھیں۔", "Read the text below, fix any mistakes, then continue."),
    "no_speech": ("آواز صاف سنائی نہیں دی۔ دوبارہ ریکارڈ کریں یا لکھ کر بتائیں۔", "No clear speech was heard. Record again, or type instead."),
    "too_long": ("ریکارڈنگ بہت لمبی ہے۔ تقریباً 4 منٹ تک بات کریں۔", "The recording is too long. Keep it under about 4 minutes."),
    "voice_problem": ("آواز کو تحریر میں نہیں بدلا جا سکا۔ آپ لکھ کر بتا سکتے ہیں۔", "The recording could not be turned into text. You can type instead."),
    "consent": ("میں راضی ہوں کہ میری آواز یا لکھی ہوئی بات سمجھنے کے لیے Google کی AI سروس کو بھیجی جائے۔ مفت سروس میں Google اسے اپنی سروس بہتر بنانے کے لیے استعمال کر سکتا ہے۔", "I agree that my recording or message may be sent to Google's AI service so it can be understood. On the free service, Google may use it to improve its products."),
    "continue": ("آگے بڑھیں", "Continue"),
    "manual": ("AI کے بغیر خود تفصیل بھریں", "Fill in the details without AI"),
    "demo": ("مثالی گھرانہ دیکھیں", "Load demo family"),
    "need_words": ("پہلے اپنے گھرانے کے بارے میں کچھ بولیں یا لکھیں۔", "Please record or type something about your family first."),
    "need_consent": ("آگے بڑھنے کے لیے اجازت کے خانے پر نشان لگائیں، یا AI کے بغیر تفصیل بھریں۔", "Tick the box to agree, or fill in the details without AI."),
    "working": ("براہ کرم انتظار کریں...", "Please wait..."),
    "nothing_found": ("اس بات سے کوئی نئی تفصیل نہیں ملی۔ عمر، تعلیم اور آمدنی لکھ کر دوبارہ کوشش کریں۔", "No new details were found in that message. Try again with ages, education and income."),
    "ai_problem": ("AI استعمال نہیں ہو سکا۔ آپ تفصیل خود بھر سکتے ہیں۔", "The AI could not be used. You can fill in the details yourself."),
    "details_heading": ("کیا یہ تفصیل درست ہے؟", "Are these details correct?"),
    "details_help": ("غلطی ہو تو درست کریں۔ جو معلوم نہ ہو اسے \"معلوم نہیں\" رہنے دیں۔", "Fix anything that is wrong. Leave anything you are unsure of as \"Not known\"."),
    "household": ("گھرانہ", "Household"),
    "more_questions": ("چند مزید سوال", "A few more questions"),
    "more_questions_help": ("ان جوابات سے مزید اسکیمیں دیکھی جا سکیں گی۔", "Your answers help us check more schemes."),
    "save_answers": ("جوابات محفوظ کریں", "Save answers"),
    "add_person": ("فرد شامل کریں", "Add a person"),
    "relation": ("رشتہ", "Relation"),
    "remove_person": ("اس فرد کو ہٹائیں", "Remove this person"),
    "confirm": ("تفصیل درست ہے، نتائج دکھائیں", "Details are correct, show my matches"),
    "need_person": ("کم از کم ایک فرد شامل کریں۔", "Add at least one person."),
    "matches_heading": ("آپ کے گھرانے کے لیے نتائج", "Results for your family"),
    "may_qualify": ("آپ اہل ہو سکتے ہیں", "You may qualify"),
    "check_official": ("دفتر سے ضرور پوچھیں", "Worth checking with the office"),
    "need_info": ("مزید معلومات چاہئیں", "More information needed"),
    "closed": ("یہ مرحلہ بند ہو چکا ہے", "This round is closed"),
    "not_match": ("شرائط پوری نہیں ہوتیں", "Not a match"),
    "no_matches": ("ابھی کوئی اسکیم نہیں ملی۔ واپس جا کر مزید معلومات شامل کریں۔", "No schemes found yet. Go back and add more details."),
    "for_person": ("کس کے لیے", "For"),
    "benefit": ("فائدہ", "Benefit"),
    "why": ("وجہ", "Why"),
    "missing": ("یہ معلوم نہیں", "Not known yet"),
    "deadline": ("آخری تاریخ", "Deadline"),
    "how": ("طریقہ", "How to apply"),
    "note": ("یاد رکھیں", "Please note"),
    "source": ("معلومات کا ذریعہ", "Source"),
    "checked": ("آخری بار دیکھا گیا", "Last checked"),
    "unverified": ("یہ معلومات سرکاری ویب سائٹ سے مکمل تصدیق شدہ نہیں۔ دفتر سے ضرور پوچھیں۔", "These details were not fully confirmed on an official website. Check with the office."),
    "explain": ("آسان الفاظ میں سمجھائیں", "Explain in simple words"),
    "explain_failed": ("AI وضاحت نہیں مل سکی۔ اوپر دی گئی معلومات استعمال کریں۔", "An AI explanation is not available. Please use the details above."),
    "prepare": ("درخواست تیار کریں", "Prepare application"),
    "apply_heading": ("درخواست کی تیاری", "Prepare your application"),
    "documents": ("دستاویزات", "Documents"),
    "documents_help": ("جو دستاویز آپ کے پاس ہے اس پر نشان لگائیں۔", "Tick the documents you already have."),
    "ready": ("تیار", "Ready"),
    "still_needed": ("ابھی درکار", "Still needed"),
    "all_ready": ("فہرست کی تمام دستاویزات تیار ہیں۔", "All the listed documents are ready."),
    "preview": ("مسودے میں یہ تفصیل ہوگی", "Details in the draft"),
    "preview_help": ("نام، شناختی کارڈ نمبر، فون، پتا اور دستخط آپ خود ہاتھ سے لکھیں گے۔", "You will write your name, CNIC, phone, address and signature by hand."),
    "left_blank": ("خالی چھوڑا جائے گا", "Will be left blank"),
    "confirm_draft": ("میں نے تفصیل دیکھ لی ہے اور یہ درست ہے", "I have checked these details and they are correct"),
    "download": ("مسودہ ڈاؤن لوڈ کریں (PDF)", "Download draft (PDF)"),
    "draft_note": ("یہ صرف انگریزی میں ایک مسودہ ہے، سرکاری فارم نہیں۔ حق دوست آپ کی طرف سے کچھ جمع نہیں کراتا۔", "This is only a draft, not an official form. Haq Dost does not submit anything for you."),
    "back": ("واپس", "Back"),
    "delete": ("میری معلومات مٹائیں", "Delete my data"),
    "demo_note": ("یہ ایک فرضی گھرانہ ہے۔", "This is a made-up family."),
}


def ui(key, lang):
    return UI[key][0 if lang == "ur" else 1]


def field_label(field, lang):
    return FIELDS[field.split(".")[-1]][0 if lang == "ur" else 1]


def field_question(field, lang):
    return FIELDS[field.split(".")[-1]][2 if lang == "ur" else 3]


def value_label(value, lang):
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        return f"{value:g}" if isinstance(value, float) else str(value)
    return VALUES[value][0 if lang == "ur" else 1] if value in VALUES else str(value)


def person_label(member_id, lang):
    base, _, number = member_id.rpartition("_")
    if not number.isdigit():
        base, number = member_id, ""
    if base not in PEOPLE:
        return member_id.replace("_", " ")
    return f"{PEOPLE[base][0 if lang == 'ur' else 1]} {number}".strip()


def scheme_text(scheme, key, lang):
    return SCHEMES_UR[scheme["id"]].get(key, scheme[key]) if lang == "ur" else scheme[key]


_LIMITS = {
    "lt": ("{} سے کم ہونا چاہیے", "must be below {}"),
    "lte": ("زیادہ سے زیادہ {} ہونا چاہیے", "must be {} or less"),
    "gte": ("کم از کم {} ہونا چاہیے", "must be {} or more"),
    "eq": ("شرط: {}", "must be: {}"),
    "in": ("شرط: {}", "must be: {}"),
}


def rule_text(rule, lang):
    """Describe one rule, for example 'Age (years): must be 18 or more'."""
    value = rule["value"]
    if isinstance(value, list):
        shown = (" یا " if lang == "ur" else " or ").join(value_label(item, lang) for item in value)
    elif rule["field"].endswith("monthly_income"):
        shown = f"{value:,}"
    else:
        shown = value_label(value, lang)
    return f"{field_label(rule['field'], lang)}: {_LIMITS[rule['op']][0 if lang == 'ur' else 1].format(shown)}"
