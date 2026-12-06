import streamlit as st
import datetime
import json
import os
from fpdf import FPDF

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION & CUSTOM CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="દૈનિક શૈક્ષણિક આયોજન જનરેટર (ધોરણ ૩ થી ૮)",
    page_icon="📘",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #2563EB 100%);
        color: white;
        padding: 18px 25px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .main-header h1 {
        margin: 0;
        font-size: 24px;
        font-weight: 700;
    }
    .main-header p {
        margin: 5px 0 0 0;
        font-size: 13.5px;
        opacity: 0.92;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. LOAD JSON SYLLABUS DATABASES (3-5 & 6-8)
# ---------------------------------------------------------
@st.cache_data
def load_json_file(json_path):
    if not os.path.exists(json_path):
        return None, f"{json_path} ફાઇલ મળી નથી! કૃપા કરીને તે ફાઇલ પ્રોજેક્ટ ફોલ્ડરમાં રાખો."
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        return data, None
    except json.JSONDecodeError as e:
        return None, f"{json_path} માં બ્રેકેટ/કોમાની ભૂલ છે (Line {e.lineno}, Column {e.colno}): {e.msg}"

GUJ_DAYS = ["સોમવાર", "મંગળવાર", "બુધવાર", "ગુરુવાર", "શુક્રવાર", "શનિવાર"]

MONTH_NUM_TO_GUJ = {
    1: "જાન્યુઆરી", 2: "ફેબ્રુઆરી", 3: "માર્ચ", 4: "એપ્રિલ",
    5: "મે", 6: "જૂન", 7: "જુલાઈ", 8: "ઑગસ્ટ",
    9: "સપ્ટેમ્બર", 10: "ઑક્ટોબર", 11: "નવેમ્બર", 12: "ડિસેમ્બર"
}

DEFAULT_TT_3_5 = {
    "સોમવાર": ["ગણિત-૩", "ગણિત-૩", "ગણિત-૫", "ગણિત-૫", "Eng-5", "Eng-5", "ગણિત-૩", "ગણિત-૩"],
    "મંગળવાર": ["ગણિત-૩", "ગણિત-૩", "ગણિત-૫", "ગણિત-૫", "Eng-5", "Eng-5", "Eng-3", "ચિત્રકામ (ધો. ૩-૫)"],
    "બુધવાર": ["ગણિત-૩", "ગણિત-૩", "ગણિત-૫", "ગણિત-૫", "હિન્દી-૫", "હિન્દી-૫", "સંગીત (ધો. ૩-૫)", "કાર્યાનુભવ (ધો. ૩-૫)"],
    "ગુરુવાર": ["ગણિત-૩", "ગણિત-૩", "ગણિત-૫", "ગણિત-૫", "હિન્દી-૫", "હિન્દી-૫", "ગણિત-૩", "શારીરિક શિક્ષણ (ધો. ૩-૫)"],
    "શુક્રવાર": ["ગણિત-૩", "ગણિત-૩", "ગણિત-૫", "ગણિત-૫", "હિન્દી-૫", "પર્યાવરણ-૪", "ગણિત-૩", "Eng-5"],
    "શનિવાર": ["Mass Drill (સમૂહ કવાયત)", "Mass Drill (સમૂહ કવાયત)", "Eng-3", "Eng-3", "ગણિત-૩", "-", "-", "-"]
}

DEFAULT_TT_6_8 = {
    "સોમવાર": ["ગણિત-૬", "ગણિત-૭", "વિજ્ઞાન-૬", "વિજ્ઞાન-૭", "ગુજરાતી-૬", "સામાજિક વિજ્ઞાન-૭", "Eng-6", "હિન્દી-૭"],
    "મંગળવાર": ["ગણિત-૭", "ગણિત-૮", "વિજ્ઞાન-૭", "વિજ્ઞાન-૮", "ગુજરાતી-૭", "સામાજિક વિજ્ઞાન-૮", "સંસ્કૃત-૬", "ચિત્રકામ (ધો. ૬-૮)"],
    "બુધવાર": ["ગણિત-૬", "ગણિત-૮", "વિજ્ઞાન-૬", "વિજ્ઞાન-૮", "Eng-7", "સામાજિક વિજ્ઞાન-૬", "સંસ્કૃત-૭", "શ્રીમદ્ ભગવદ્ ગીતા (ધો. ૬-૮)"],
    "ગુરુવાર": ["ગણિત-૬", "ગણિત-૭", "વિજ્ઞાન-૭", "વિજ્ઞાન-૮", "Eng-8", "હિન્દી-૬", "સંસ્કૃત-૮", "કાર્યાનુભવ (ધો. ૬-૮)"],
    "શુક્રવાર": ["ગણિત-૭", "ગણિત-૮", "વિજ્ઞાન-૬", "સામાજિક વિજ્ઞાન-૭", "ગુજરાતી-૮", "હિન્દી-૮", "Eng-6", "શારીરિક શિક્ષણ (ધો. ૬-૮)"],
    "શનિવાર": ["Mass Drill (ધો. ૬-૮)", "Mass Drill (ધો. ૬-૮)", "શ્રીમદ્ ભગવદ્ ગીતા (ધો. ૬-૮)", "ગુજરાતી-૬", "ગણિત-૮", "-", "-", "-"]
}

# ---------------------------------------------------------
# 3. SYSTEM FONTS (GUJARATI, HINDI, ENGLISH) FOR PDF
# ---------------------------------------------------------
SYSTEM_FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansGujarati-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansGujarati-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerifGujarati-Regular.ttf",
    "C:/Windows/Fonts/shruti.ttf",
]
SYSTEM_BOLD_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansGujarati-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerifGujarati-Bold.ttf",
    "C:/Windows/Fonts/shrutib.ttf",
]

ENG_FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    "C:/Windows/Fonts/arial.ttf",
]
ENG_BOLD_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
    "C:/Windows/Fonts/arialbd.ttf",
]

HINDI_FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf",
    "C:/Windows/Fonts/mangal.ttf",
]
HINDI_BOLD_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Bold.ttf",
    "C:/Windows/Fonts/mangalb.ttf",
]

def find_font(paths):
    return next((p for p in paths if os.path.exists(p)), None)

FONT_REGULAR = find_font(SYSTEM_FONT_PATHS)
FONT_BOLD = find_font(SYSTEM_BOLD_PATHS) or FONT_REGULAR
ENG_REGULAR = find_font(ENG_FONT_PATHS)
ENG_BOLD = find_font(ENG_BOLD_PATHS) or ENG_REGULAR
HINDI_REGULAR = find_font(HINDI_FONT_PATHS)
HINDI_BOLD = find_font(HINDI_BOLD_PATHS) or HINDI_REGULAR

# ---------------------------------------------------------
# 4. HELPER & AUTO-DIVIDE FUNCTIONS
# ---------------------------------------------------------
def to_guj_num(num):
    guj_digits = "૦૧૨૩૪૫૬૭૮૯"
    return "".join(guj_digits[int(d)] if d.isdigit() else d for d in str(num))

def split_activity(act_text):
    if ";" in act_text:
        parts = act_text.split(";", 1)
        return parts[0].strip(), parts[1].strip()
    elif "વિદ્યાર્થીઓ" in act_text:
        idx = act_text.find("વિદ્યાર્થીઓ")
        return act_text[:idx].strip().rstrip(",;."), act_text[idx:].strip()
    return act_text.strip(), "વિદ્યાર્થીઓ પ્રવૃત્તિમાં સક્રિય ભાગ લઈ મહાવરો કરશે."

def get_month_dates(year, month, holidays_list):
    dates = []
    d = datetime.date(year, month, 1)
    while d.month == month:
        if d.weekday() != 6 and d not in holidays_list:
            dates.append(d)
        d += datetime.timedelta(days=1)
    return dates

def get_units_for_month(subj_dict, month_num):
    guj_m = MONTH_NUM_TO_GUJ.get(month_num, "ડિસેમ્બર")
    if guj_m in subj_dict and subj_dict[guj_m]:
        return subj_dict[guj_m], guj_m
    first_key = next(iter(subj_dict.keys()))
    return subj_dict[first_key], first_key

def build_auto_divided_schedule(selected_dates, timetable, syllabus_db):
    month_groups = {}
    for d in selected_dates:
        ym = (d.year, d.month)
        month_groups.setdefault(ym, []).append(d)

    full_plan = {}

    for (yr, mo), m_dates in month_groups.items():
        subj_total_slots = {}
        for d in m_dates:
            g_day = GUJ_DAYS[d.weekday()]
            for subj in timetable[g_day]:
                if subj != "-" and subj in syllabus_db:
                    subj_total_slots[subj] = subj_total_slots.get(subj, 0) + 1

        subj_seen_slots = {s: 0 for s in subj_total_slots}

        for d in m_dates:
            g_day = GUJ_DAYS[d.weekday()]
            day_periods = []
            for subj in timetable[g_day]:
                if subj == "-" or subj not in syllabus_db:
                    day_periods.append({"subject": "-"})
                else:
                    units, _ = get_units_for_month(syllabus_db[subj], mo)
                    total_occ = max(1, subj_total_slots[subj])
                    curr_occ = subj_seen_slots[subj]
                    subj_seen_slots[subj] += 1

                    u_idx = min(len(units) - 1, (curr_occ * len(units)) // total_occ)
                    chosen = units[u_idx]

                    day_periods.append({
                        "subject": subj,
                        "unit": chosen.get("unit", "-"),
                        "lo": chosen.get("lo", "-"),
                        "topic": chosen.get("topic", chosen.get("unit", "-")),
                        "activity": chosen.get("activity", "-"),
                        "tlm": chosen.get("tlm", "પાઠ્યપુસ્તક, ચાર્ટ"),
                        "hw": chosen.get("hw", "સ્વાધ્યાય કાર્ય")
                    })
            full_plan[d] = day_periods

    return full_plan

# ---------------------------------------------------------
# 5. LANDSCAPE COLORFUL PDF GENERATOR
# ---------------------------------------------------------
class LessonPlanPDF(FPDF):
    def __init__(self, teacher_info):
        super().__init__(orientation="L", unit="mm", format="A4")
        self.teacher_info = teacher_info
        self.set_auto_page_break(auto=False)
        self.add_font("GujFont", "", FONT_REGULAR)
        self.add_font("GujFont", "B", FONT_BOLD)

        fallbacks = []
        if HINDI_REGULAR:
            self.add_font("HindiFont", "", HINDI_REGULAR)
            self.add_font("HindiFont", "B", HINDI_BOLD)
            fallbacks.append("HindiFont")
        if ENG_REGULAR:
            self.add_font("EngFont", "", ENG_REGULAR)
            self.add_font("EngFont", "B", ENG_BOLD)
            fallbacks.append("EngFont")

        if fallbacks:
            self.set_fallback_fonts(fallbacks)
        self.set_text_shaping(True)

    def draw_page_header(self, current_date, day_name):
        self.set_draw_color(30, 58, 138)
        self.set_line_width(0.6)
        self.rect(8, 8, 281, 194)

        self.set_fill_color(30, 58, 138)
        self.rect(8, 8, 281, 13, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("GujFont", "B", 13)
        self.set_xy(10, 10)
        self.cell(277, 9, f"દૈનિક શૈક્ષણિક કાર્ય આયોજન (દ્વિતીય સત્ર)  |  {self.teacher_info['school']}", align="C")

        self.set_fill_color(239, 246, 255)
        self.set_draw_color(147, 197, 253)
        self.set_line_width(0.3)
        self.rect(8, 21, 281, 9, "FD")

        self.set_text_color(15, 23, 42)
        self.set_font("GujFont", "B", 9.5)
        date_str = to_guj_num(current_date.strftime("%d-%m-%Y"))

        self.set_xy(11, 22.5)
        self.cell(75, 6, f"શિક્ષકનું નામ: {self.teacher_info['name']}", align="L")
        self.cell(65, 6, f"ધોરણ: {self.teacher_info['std']}", align="L")
        self.cell(70, 6, f"તારીખ: {date_str}", align="C")
        self.cell(65, 6, f"વાર: {day_name}", align="R")

    def draw_footer(self):
        self.set_y(194)
        self.set_font("GujFont", "B", 9)
        self.set_text_color(51, 65, 85)
        self.set_x(15)
        self.cell(90, 6, "શિક્ષકની સહી: ______________________", align="L")
        self.cell(95, 6, "CRCC / નિરીક્ષકની સહી: _________________", align="C")
        self.cell(85, 6, "આચાર્યશ્રીની સહી: _____________________", align="R")

    def add_day_plan(self, current_date, day_name, day_periods):
        self.add_page()
        self.draw_page_header(current_date, day_name)

        col_widths = [11, 25, 32, 50, 31, 45, 45, 42]
        headers = [
            "તાસ", "વિષય", "એકમ / પાઠ", "અધ્યયન નિષ્પત્તિ (LO)",
            "વિષયવસ્તુ", "શિક્ષક પ્રવૃત્તિ", "વિદ્યાર્થી પ્રવૃત્તિ", "TLM અને ગૃહકાર્ય"
        ]

        y_start = 30
        header_h = 10
        self.set_fill_color(29, 78, 216)
        self.set_text_color(255, 255, 255)
        self.set_draw_color(255, 255, 255)
        self.set_line_width(0.3)
        self.set_font("GujFont", "B", 8.5)

        x_curr = 8
        for w, h_text in zip(col_widths, headers):
            self.rect(x_curr, y_start, w, header_h, "FD")
            self.set_xy(x_curr, y_start + 2)
            self.cell(w, 6, h_text, align="C")
            x_curr += w

        row_h = 19.0
        y_curr = y_start + header_h

        for idx, p_data in enumerate(day_periods):
            p_num = to_guj_num(idx + 1)
            subj = p_data["subject"]

            self.set_draw_color(148, 163, 184)
            self.set_line_width(0.25)

            x_c = 8
            for c_i, w in enumerate(col_widths):
                if c_i == 0:
                    self.set_fill_color(219, 234, 254)
                elif subj == "-":
                    self.set_fill_color(248, 250, 252)
                elif idx % 2 == 0:
                    self.set_fill_color(255, 255, 255)
                else:
                    self.set_fill_color(240, 249, 255)
                self.rect(x_c, y_curr, w, row_h, "FD")
                x_c += w

            self.set_text_color(30, 58, 138)
            self.set_font("GujFont", "B", 9.5)
            self.set_xy(8, y_curr + 6)
            self.cell(col_widths[0], 6, p_num, align="C")

            if subj == "-":
                self.set_text_color(100, 116, 139)
                self.set_font("GujFont", "", 8.5)
                self.set_xy(8 + col_widths[0], y_curr + 6.5)
                self.cell(sum(col_widths[1:]), 6, "--- ખાલી તાસ / અન્ય શાળાકીય કામગીરી ---", align="C")
            else:
                self.set_text_color(180, 83, 9)
                self.set_font("GujFont", "B", 7.3)
                self.set_xy(8 + col_widths[0] + 1, y_curr + 3.0)
                self.multi_cell(col_widths[1] - 2, 3.5, subj, align="C")

                self.set_text_color(15, 23, 42)
                self.set_font("GujFont", "B", 6.8)
                self.set_xy(8 + sum(col_widths[:2]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[2] - 2, 3.3, p_data["unit"], align="L")

                raw_lo = p_data["lo"]
                self.set_text_color(22, 101, 52)
                if ":" in raw_lo:
                    lo_code, lo_guj = raw_lo.split(":", 1)
                    self.set_font("GujFont", "B", 6.4)
                    self.set_xy(8 + sum(col_widths[:3]) + 1, y_curr + 1.2)
                    self.cell(col_widths[3] - 2, 3.1, lo_code.strip() + ":", align="L")

                    self.set_font("GujFont", "", 6.4)
                    self.set_xy(8 + sum(col_widths[:3]) + 1, y_curr + 4.4)
                    self.multi_cell(col_widths[3] - 2, 3.1, lo_guj.strip(), align="L")
                else:
                    self.set_font("GujFont", "", 6.4)
                    self.set_xy(8 + sum(col_widths[:3]) + 1, y_curr + 1.5)
                    self.multi_cell(col_widths[3] - 2, 3.1, raw_lo, align="L")

                self.set_text_color(30, 41, 59)
                self.set_font("GujFont", "", 6.8)
                self.set_xy(8 + sum(col_widths[:4]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[4] - 2, 3.3, p_data["topic"], align="L")

                t_act, s_act = split_activity(p_data["activity"])
                self.set_text_color(15, 23, 42)
                self.set_font("GujFont", "", 6.6)
                self.set_xy(8 + sum(col_widths[:5]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[5] - 2, 3.2, t_act, align="L")

                self.set_xy(8 + sum(col_widths[:6]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[6] - 2, 3.2, s_act, align="L")

                tlm_hw_text = f"TLM: {p_data['tlm']}\nગૃહકાર્ય: {p_data['hw']}"
                self.set_text_color(88, 28, 135)
                self.set_font("GujFont", "", 6.5)
                self.set_xy(8 + sum(col_widths[:7]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[7] - 2, 3.2, tlm_hw_text, align="L")

            y_curr += row_h

        self.draw_footer()

# ---------------------------------------------------------
# 6. STREAMLIT UI
# ---------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>📘 દૈનિક શૈક્ષણિક આયોજન જનરેટર (ધોરણ ૩ થી ૮ — દ્વિતીય સત્ર)</h1>
    <p>માસવાર પાઠ આયોજન મુજબ ઓટો-ડિવાઇડ સિસ્ટમ • ચિત્ર, શ્રીમદ્ ભગવદ્ ગીતા, સંગીત, કાર્યાનુભવ, શા.શિ. અને શિયાળુ Mass Drill સહિત</p>
</div>
""", unsafe_allow_html=True)

with st.sidebar:
    st.header("🎯 વિભાગ પસંદ કરો")
    dept_choice = st.radio(
        "કયા વિભાગની રોજનીશી બનાવવી છે?",
        ["ધોરણ ૩ થી ૫ (પ્રાથમિક)", "ધોરણ ૬ થી ૮ (ઉચ્ચ પ્રાથમિક)"]
    )

is_upper_primary = (dept_choice == "ધોરણ ૬ થી ૮ (ઉચ્ચ પ્રાથમિક)")
json_filename = "syllabus_6_to_8.json" if is_upper_primary else "syllabus_data.json"
SYLLABUS_DB, JSON_ERROR = load_json_file(json_filename)

if JSON_ERROR:
    st.error(f"⚠️ {JSON_ERROR}")
    st.stop()

ALL_SUBJECT_OPTIONS = ["-"] + list(SYLLABUS_DB.keys())

tt_state_key = "timetable_6_8" if is_upper_primary else "timetable_3_5"
default_tt_source = DEFAULT_TT_6_8 if is_upper_primary else DEFAULT_TT_3_5

if tt_state_key not in st.session_state:
    st.session_state[tt_state_key] = {day: list(periods) for day, periods in default_tt_source.items()}

current_tt = st.session_state[tt_state_key]

with st.sidebar:
    st.divider()
    st.header("🏫 શાળા અને શિક્ષકની વિગતો")
    school_name = st.text_input("શાળાનું નામ", value="શ્રી પ્રાથમિક શાળા")
    teacher_name = st.text_input("શિક્ષકનું નામ", value="શ્રી શિક્ષકભાઈ")
    default_std_txt = "ધોરણ ૬ થી ૮" if is_upper_primary else "ધોરણ ૩ થી ૫"
    std_label = st.text_input("ધોરણ (હેડર માટે)", value=default_std_txt)

    st.divider()
    st.header("📅 મહિનો / તારીખ પસંદ કરો")
    plan_mode = st.radio(
        "આયોજનનો પ્રકાર:",
        ["આખો મહિનો (ઓટો-ડિવાઇડ)", "ચોક્કસ તારીખ થી તારીખ", "ફક્ત એક દિવસ"]
    )

    today = datetime.date.today()
    selected_dates = []

    if plan_mode == "આખો મહિનો (ઓટો-ડિવાઇડ)":
        col_y, col_m = st.columns(2)
        sel_year = col_y.number_input("વર્ષ", min_value=2025, max_value=2030, value=2026)
        term2_months = [11, 12, 1, 2, 3, 4]
        sel_month = col_m.selectbox(
            "મહિનો (દ્વિતીય સત્ર)",
            options=term2_months,
            format_func=lambda x: MONTH_NUM_TO_GUJ[x],
            index=1
        )

        temp_dates = get_month_dates(sel_year, sel_month, [])
        holidays = st.multiselect(
            "જાહેર રજાઓ બાદ કરો:",
            options=temp_dates,
            format_func=lambda d: f"{d.strftime('%d-%m-%Y')} ({GUJ_DAYS[d.weekday()]})"
        )
        selected_dates = get_month_dates(sel_year, sel_month, holidays)

    elif plan_mode == "ચોક્કસ તારીખ થી તારીખ":
        start_d = st.date_input("શરૂઆતની તારીખ", value=today)
        end_d = st.date_input("અંતિમ તારીખ", value=today + datetime.timedelta(days=5))
        if start_d <= end_d:
            curr = start_d
            all_range = []
            while curr <= end_d:
                if curr.weekday() != 6:
                    all_range.append(curr)
                curr += datetime.timedelta(days=1)
            holidays = st.multiselect(
                "વચ્ચે આવતી રજાઓ બાદ કરો:",
                options=all_range,
                format_func=lambda d: f"{d.strftime('%d-%m-%Y')} ({GUJ_DAYS[d.weekday()]})"
            )
            selected_dates = [d for d in all_range if d not in holidays]
        else:
            st.error("શરૂઆતની તારીખ અંતિમ તારીખ કરતાં નાની હોવી જોઈએ.")

    else:
        single_d = st.date_input("તારીખ પસંદ કરો", value=today)
        if single_d.weekday() == 6:
            st.warning("પસંદ કરેલ તારીખે રવિવાર છે!")
        else:
            selected_dates = [single_d]

    st.info(f"કુલ કાર્યદિવસ (PDF પેજ): **{len(selected_dates)}**")

tab1, tab2, tab3 = st.tabs([
    "🗓️ ૧. અઠવાડિયાનું સમયપત્રક (Timetable)",
    "📋 ૨. માસવાર આયોજન પ્રિવ્યૂ (Auto-Divided)",
    "🖨️ ૩. PDF ડાઉનલોડ કરો"
])

with tab1:
    st.subheader(f"{dept_choice} — અઠવાડિયાનું સમયપત્રક સેટ કરો")
    st.caption("મોબાઇલ અને કોમ્પ્યુટર બંનેમાં તાસ ૧ થી ૮ સીધા ક્રમમાં દેખાશે.")

    for day in GUJ_DAYS:
        with st.expander(f"📌 {day} નું સમયપત્રક", expanded=(day == "સોમવાર")):
            row1 = st.columns(4)
            for p_idx in range(4):
                with row1[p_idx]:
                    curr_val = current_tt[day][p_idx]
                    def_idx = ALL_SUBJECT_OPTIONS.index(curr_val) if curr_val in ALL_SUBJECT_OPTIONS else 0
                    new_val = st.selectbox(
                        f"તાસ {p_idx + 1}",
                        options=ALL_SUBJECT_OPTIONS,
                        index=def_idx,
                        key=f"{tt_state_key}_{day}_{p_idx}"
                    )
                    current_tt[day][p_idx] = new_val

            row2 = st.columns(4)
            for p_idx in range(4, 8):
                with row2[p_idx - 4]:
                    curr_val = current_tt[day][p_idx]
                    def_idx = ALL_SUBJECT_OPTIONS.index(curr_val) if curr_val in ALL_SUBJECT_OPTIONS else 0
                    new_val = st.selectbox(
                        f"તાસ {p_idx + 1}",
                        options=ALL_SUBJECT_OPTIONS,
                        index=def_idx,
                        key=f"{tt_state_key}_{day}_{p_idx}"
                    )
                    current_tt[day][p_idx] = new_val

with tab2:
    st.subheader("કામના દિવસો મુજબ આપોઆપ વહેંચાયેલ આયોજન (Preview)")
    if not selected_dates:
        st.warning("ડાબી બાજુથી તારીખ પસંદ કરો.")
    else:
        preview_plan = build_auto_divided_schedule(selected_dates, current_tt, SYLLABUS_DB)
        sel_prev_date = st.selectbox(
            "કઈ તારીખનું આયોજન તપાસવું છે?",
            options=selected_dates,
            format_func=lambda d: f"{d.strftime('%d-%m-%Y')} — {GUJ_DAYS[d.weekday()]}"
        )
        rows = []
        for idx, p in enumerate(preview_plan[sel_prev_date]):
            if p["subject"] == "-":
                rows.append({"તાસ": idx + 1, "વિષય": "-", "એકમ / પાઠ": "ખાલી તાસ", "અધ્યયન નિષ્પત્તિ (LO)": "-"})
            else:
                rows.append({
                    "તાસ": idx + 1,
                    "વિષય": p["subject"],
                    "એકમ / પાઠ": p["unit"],
                    "અધ્યયન નિષ્પત્તિ (LO)": p["lo"]
                })
        st.table(rows)

with tab3:
    st.subheader("દૈનિક શૈક્ષણિક આયોજન PDF જનરેટ કરો")

    if not selected_dates:
        st.warning("કૃપા કરીને ડાબી બાજુથી ઓછામાં ઓછી એક કાર્યદિવસની તારીખ પસંદ કરો.")
    elif not FONT_REGULAR:
        st.error("ગુજરાતી ફોન્ટ લોડ થઈ શક્યા નથી. કૃપા કરીને પેજ રિફ્રેશ કરો.")
    else:
        st.success(f"**{dept_choice}** માટે કુલ **{len(selected_dates)} પેજ** ની Landscape PDF તૈયાર થશે.")

        if st.button("🚀 સંપૂર્ણ PDF તૈયાર કરો (Generate PDF)", type="primary", use_container_width=True):
            with st.spinner("માસવાર અભ્યાસક્રમ મુજબ દિવસો વહેંચીને PDF બની રહી છે..."):
                teacher_info = {
                    "school": school_name,
                    "name": teacher_name,
                    "std": std_label
                }
                full_plan = build_auto_divided_schedule(selected_dates, current_tt, SYLLABUS_DB)
                pdf = LessonPlanPDF(teacher_info)

                for curr_date in selected_dates:
                    guj_day = GUJ_DAYS[curr_date.weekday()]
                    pdf.add_day_plan(curr_date, guj_day, full_plan[curr_date])

                pdf_bytes = bytes(pdf.output())

                st.balloons()
                prefix = "Std_6_to_8" if is_upper_primary else "Std_3_to_5"
                st.download_button(
                    label="📥 સંપૂર્ણ PDF ડાઉનલોડ કરો (Download PDF)",
                    data=pdf_bytes,
                    file_name=f"Dainik_Aayojan_{prefix}_{selected_dates[0].strftime('%Y_%m')}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )

