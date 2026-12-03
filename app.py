import streamlit as st
import datetime
import io
import os
import urllib.request
from fpdf import FPDF
from syllabus_data import SYLLABUS_DB, ALL_SUBJECT_OPTIONS, GUJ_DAYS, DEFAULT_TT

# ---------------------------------------------------------
# 1. PAGE CONFIGURATION & CUSTOM CSS
# ---------------------------------------------------------
st.set_page_config(
    page_title="દૈનિક શૈક્ષણિક આયોજન જનરેટર",
    page_icon="📘",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        background: linear-gradient(135deg, #1E3A8A 0%, #3B82F6 100%);
        color: white;
        padding: 18px 25px;
        border-radius: 12px;
        margin-bottom: 20px;
        box-shadow: 0 4px 6px rgba(0,0,0,0.1);
    }
    .main-header h1 {
        margin: 0;
        font-size: 26px;
        font-weight: 700;
    }
    .main-header p {
        margin: 5px 0 0 0;
        font-size: 14px;
        opacity: 0.9;
    }
    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
    }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------
# 2. GUJARATI FONT DOWNLOADER FOR PDF
# ---------------------------------------------------------
# ---------------------------------------------------------
# 2. SYSTEM GUJARATI FONT FINDER FOR PDF
# ---------------------------------------------------------
SYSTEM_FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansGujarati-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansGujarati-Regular.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerifGujarati-Regular.ttf",
]
SYSTEM_BOLD_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansGujarati-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansGujarati-Bold.ttf",
    "/usr/share/fonts/truetype/noto/NotoSerifGujarati-Bold.ttf",
]

ENG_FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSans-Regular.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
]
ENG_BOLD_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSans-Bold.ttf",
    "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
]
HINDI_FONT_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Regular.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Regular.ttf",
]
HINDI_BOLD_PATHS = [
    "/usr/share/fonts/truetype/noto/NotoSansDevanagari-Bold.ttf",
    "/usr/share/fonts/opentype/noto/NotoSansDevanagari-Bold.ttf",
]


def get_gujarati_fonts():
    reg = next((p for p in SYSTEM_FONT_PATHS if os.path.exists(p)), None)
    bold = next((p for p in SYSTEM_BOLD_PATHS if os.path.exists(p)), reg)
    return reg, bold

def get_english_fonts():
    reg = next((p for p in ENG_FONT_PATHS if os.path.exists(p)), None)
    bold = next((p for p in ENG_BOLD_PATHS if os.path.exists(p)), reg)
    return reg, bold
def get_hindi_fonts():
    reg = next((p for p in HINDI_FONT_PATHS if os.path.exists(p)), None)
    bold = next((p for p in HINDI_BOLD_PATHS if os.path.exists(p)), reg)
    return reg, bold

HINDI_REGULAR, HINDI_BOLD = get_hindi_fonts()


FONT_REGULAR, FONT_BOLD = get_gujarati_fonts()
ENG_REGULAR, ENG_BOLD = get_english_fonts()




def ensure_fonts():
    return FONT_REGULAR is not None and os.path.exists(FONT_REGULAR)


# ---------------------------------------------------------
# 3. HELPER FUNCTIONS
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
        if d.weekday() != 6 and d not in holidays_list:  # Exclude Sunday (6) & Holidays
            dates.append(d)
        d += datetime.timedelta(days=1)
    return dates

# ---------------------------------------------------------
# 4. LANDSCAPE COLORFUL PDF GENERATOR (SANJAY KATBA STYLE)
# ---------------------------------------------------------
class LessonPlanPDF(FPDF):
    def __init__(self, teacher_info):
        super().__init__(orientation="L", unit="mm", format="A4")
        self.teacher_info = teacher_info
        self.set_auto_page_break(auto=False)
        self.add_font("GujFont", "", FONT_REGULAR)
        self.add_font("GujFont", "B", FONT_BOLD)
        if ENG_REGULAR:
            self.add_font("EngFont", "", ENG_REGULAR)
            self.add_font("EngFont", "B", ENG_BOLD)
            self.set_fallback_fonts(["EngFont"])
        self.set_text_shaping(True)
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





    def draw_page_header(self, current_date, day_name):
        # Outer border
        self.set_draw_color(30, 58, 138)
        self.set_line_width(0.6)
        self.rect(8, 8, 281, 194)

        # Top Banner
        self.set_fill_color(30, 58, 138)
        self.rect(8, 8, 281, 13, "F")
        self.set_text_color(255, 255, 255)
        self.set_font("GujFont", "B", 13)
        self.set_xy(10, 10)
        self.cell(277, 9, f"દૈનિક શૈક્ષણિક કાર્ય આયોજન (Daily Lesson Plan)  |  {self.teacher_info['school']}", align="C")

        # Sub-header info bar (Light Blue)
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

        # Table Column Widths (Total = 281 mm)
        # તાસ | વિષય/ધોરણ | એકમ/પાઠ | અધ્યયન નિષ્પત્તિ (LO) | વિષયવસ્તુ | શિક્ષક પ્રવૃત્તિ | વિદ્યાર્થી પ્રવૃત્તિ | TLM & ગૃહકાર્ય
        col_widths = [12, 24, 34, 42, 33, 48, 46, 42]
        headers = [
            "તાસ", "વિષય", "એકમ / પાઠ", "અધ્યયન નિષ્પત્તિ (LO)",
            "વિષયવસ્તુ", "શિક્ષક પ્રવૃત્તિ", "વિદ્યાર્થી પ્રવૃત્તિ", "TLM અને ગૃહકાર્ય"
        ]

        # Header Row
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

        # 8 Periods Rows (Total available height = 192 - 40 = 152 mm -> 19 mm per row)
        row_h = 19.0
        y_curr = y_start + header_h

        for idx, p_data in enumerate(day_periods):
            p_num = to_guj_num(idx + 1)
            subj = p_data["subject"]

            # Alternating soft pastel row colors
            if subj == "-":
                self.set_fill_color(248, 250, 252)
            elif idx % 2 == 0:
                self.set_fill_color(255, 255, 255)
            else:
                self.set_fill_color(240, 249, 255)

            self.set_draw_color(148, 163, 184)
            self.set_line_width(0.25)

            # Draw cell backgrounds & borders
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

            # Period Number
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
                # Subject
                self.set_text_color(180, 83, 9)
                self.set_font("GujFont", "B", 8.5)
                self.set_xy(8 + col_widths[0] + 1, y_curr + 5.5)
                self.multi_cell(col_widths[1] - 2, 4, subj, align="C")

                # Unit
                self.set_text_color(15, 23, 42)
                self.set_font("GujFont", "B", 7.3)
                self.set_xy(8 + sum(col_widths[:2]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[2] - 2, 3.6, p_data["unit"], align="L")

                # LO
                self.set_text_color(22, 101, 52)
                self.set_font("GujFont", "", 7.0)
                self.set_xy(8 + sum(col_widths[:3]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[3] - 2, 3.5, p_data["lo"], align="L")

                # Topic
                self.set_text_color(30, 41, 59)
                self.set_font("GujFont", "", 7.2)
                self.set_xy(8 + sum(col_widths[:4]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[4] - 2, 3.6, p_data["topic"], align="L")

                # Teacher & Student Activity Split
                t_act, s_act = split_activity(p_data["activity"])
                
                self.set_text_color(15, 23, 42)
                self.set_font("GujFont", "", 7.0)
                self.set_xy(8 + sum(col_widths[:5]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[5] - 2, 3.5, t_act, align="L")

                self.set_xy(8 + sum(col_widths[:6]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[6] - 2, 3.5, s_act, align="L")

                # TLM & HW
                tlm_hw_text = f"TLM: {p_data['tlm']}\nગૃહકાર્ય: {p_data['hw']}"
                self.set_text_color(88, 28, 135)
                self.set_font("GujFont", "", 6.9)
                self.set_xy(8 + sum(col_widths[:7]) + 1, y_curr + 1.5)
                self.multi_cell(col_widths[7] - 2, 3.5, tlm_hw_text, align="L")

            y_curr += row_h

        self.draw_footer()

# ---------------------------------------------------------
# 5. STREAMLIT UI & SESSION STATE
# ---------------------------------------------------------
st.markdown("""
<div class="main-header">
    <h1>📘 દૈનિક શૈક્ષણિક આયોજન જનરેટર (ધોરણ ૩ થી ૫)</h1>
    <p>સંપૂર્ણ ગુજરાતીમાં પ્રિન્ટ-રેડી Landscape PDF • અલગ-અલગ તાસ મુજબ પાઠ પસંદગી • શિક્ષક અને વિદ્યાર્થી પ્રવૃત્તિ સાથે</p>
</div>
""", unsafe_allow_html=True)

fonts_ready = ensure_fonts()

# Initialize Timetable in Session State
if "timetable" not in st.session_state:
    st.session_state.timetable = {day: list(periods) for day, periods in DEFAULT_TT.items()}

# Sidebar: Teacher & Date Settings
with st.sidebar:
    st.header("🏫 શાળા અને શિક્ષકની વિગતો")
    school_name = st.text_input("શાળાનું નામ", value="શ્રી પ્રાથમિક શાળા")
    teacher_name = st.text_input("શિક્ષકનું નામ", value="શ્રી શિક્ષકભાઈ")
    std_label = st.text_input("ધોરણ (હેડર માટે)", value="ધોરણ ૩ થી ૫")

    st.divider()
    st.header("📅 તારીખ / મહિનો પસંદ કરો")
    plan_mode = st.radio(
        "આયોજનનો પ્રકાર:",
        ["આખો મહિનો (રજાઓ બાદ કરીને)", "ચોક્કસ તારીખ થી તારીખ", "ફક્ત એક દિવસ"]
    )

    today = datetime.date.today()
    selected_dates = []

    if plan_mode == "આખો મહિનો (રજાઓ બાદ કરીને)":
        col_y, col_m = st.columns(2)
        sel_year = col_y.number_input("વર્ષ", min_value=2024, max_value=2030, value=today.year)
        guj_months = {
            1: "જાન્યુઆરી", 2: "ફેબ્રુઆરી", 3: "માર્ચ", 4: "એપ્રિલ",
            5: "મે", 6: "જૂન", 7: "જુલાઈ", 8: "ઑગસ્ટ",
            9: "સપ્ટેમ્બર", 10: "ઑક્ટોબર", 11: "નવેમ્બર", 12: "ડિસેમ્બર"
        }
        sel_month = col_m.selectbox("મહિનો", options=list(guj_months.keys()), format_func=lambda x: guj_months[x], index=today.month - 1)
        
        # Holiday selector for that month
        temp_dates = get_month_dates(sel_year, sel_month, [])
        holidays = st.multiselect(
            "જાહેર રજાઓ પસંદ કરો (આ તારીખો PDF માં નહીં આવે):",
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

# Main Tabs
tab1, tab2, tab3 = st.tabs([
    "🗓️ ૧. અઠવાડિયાનું સમયપત્રક (Timetable)",
    "📚 ૨. તાસ મુજબ પાઠ/એકમ પસંદગી",
    "🖨️ ૩. PDF ડાઉનલોડ કરો"
])

# ---------------------------------------------------------
# TAB 1: TIMETABLE SETUP
# ---------------------------------------------------------
with tab1:
    st.subheader("અઠવાડિયાના દરેક વાર અને તાસ મુજબ વિષય સેટ કરો")
    st.caption("અહીં તમે જે સમયપત્રક સેટ કરશો તે મુજબ બધા દિવસોનું દૈનિક આયોજન તૈયાર થશે.")

    for day in GUJ_DAYS:
        with st.expander(f"📌 {day} નું સમયપત્રક", expanded=(day == "સોમવાર")):
            cols = st.columns(4)
            for p_idx in range(8):
                with cols[p_idx % 4]:
                    curr_val = st.session_state.timetable[day][p_idx]
                    def_idx = ALL_SUBJECT_OPTIONS.index(curr_val) if curr_val in ALL_SUBJECT_OPTIONS else 0
                    new_val = st.selectbox(
                        f"તાસ {p_idx + 1}",
                        options=ALL_SUBJECT_OPTIONS,
                        index=def_idx,
                        key=f"tt_{day}_{p_idx}"
                    )
                    st.session_state.timetable[day][p_idx] = new_val

# ---------------------------------------------------------
# TAB 2: CUSTOM SYLLABUS / UNIT SELECTION PER PERIOD
# ---------------------------------------------------------
with tab2:
    st.subheader("દરેક વાર અને તાસ માટે ચોક્કસ પાઠ / એકમ પસંદ કરો")
    st.caption("જો એક જ વિષયના બે તાસ હોય (જેમ કે તાસ ૧ અને ૨ માં ગણિત-૩), તો તમે બંને તાસમાં અલગ-અલગ એકમ પસંદ કરી શકો છો અથવા 'ક્રમ મુજબ આપોઆપ બદલાય' વિકલ્પ રાખી શકો છો.")

    auto_rotate = st.checkbox(
        "🔄 દરેક નવા દિવસે/અઠવાડિયે પાઠ આપોઆપ આગળ વધારો (Auto-Progress Syllabus)",
        value=True,
        help="આ ચાલુ રાખવાથી આખા મહિનાની PDF માં એકનો એક પાઠ રિપીટ થવાને બદલે આગળના પાઠ/એકમો આપોઆપ આવતા જશે."
    )

    sel_day_tab2 = st.selectbox("કયા વારના તાસ જોવા/બદલવા છે?", options=GUJ_DAYS)
    day_subjects = st.session_state.timetable[sel_day_tab2]

    custom_day_selection = {}
    for p_idx, subj in enumerate(day_subjects):
        if subj == "-":
            st.markdown(f"**તાસ {p_idx + 1}:** *ખાલી તાસ (-)*")
            continue

        units_list = SYLLABUS_DB.get(subj, [])
        unit_names = [u["unit"] for u in units_list]
        
        col_a, col_b = st.columns([1, 2])
        with col_a:
            st.markdown(f"**તાસ {p_idx + 1} ({subj})**")
        with col_b:
            chosen_u_idx = st.selectbox(
                f"પાઠ/એકમ પસંદ કરો (તાસ {p_idx + 1})",
                options=range(len(unit_names)),
                format_func=lambda i: unit_names[i],
                index=p_idx % len(unit_names),
                key=f"unit_sel_{sel_day_tab2}_{p_idx}",
                label_visibility="collapsed"
            )
            custom_day_selection[p_idx] = chosen_u_idx

# ---------------------------------------------------------
# TAB 3: PREVIEW & GENERATE PDF
# ---------------------------------------------------------
with tab3:
    st.subheader("દૈનિક શૈક્ષણિક આયોજન PDF જનરેટ કરો")

    if not selected_dates:
        st.warning("કૃપા કરીને ડાબી બાજુથી ઓછામાં ઓછી એક કાર્યદિવસની તારીખ પસંદ કરો.")
    elif not fonts_ready:
        st.error("ગુજરાતી ફોન્ટ લોડ થઈ શક્યા નથી. કૃપા કરીને પેજ રિફ્રેશ કરો.")
    else:
        st.success(f"તમારી PDF માં કુલ **{len(selected_dates)} પેજ** (દરેક કાર્યદિવસનું ૧ આડું Landscape પેજ) તૈયાર થશે.")

        if st.button("🚀 PDF તૈયાર કરો (Generate Landscape PDF)", type="primary", use_container_width=True):
            with st.spinner("ગુજરાતી ફોન્ટ અને કલરફુલ ટેબલ સાથે PDF બની રહી છે..."):
                teacher_info = {
                    "school": school_name,
                    "name": teacher_name,
                    "std": std_label
                }
                pdf = LessonPlanPDF(teacher_info)

                # Track progression index per subject across days
                subj_counters = {k: 0 for k in SYLLABUS_DB.keys()}

                for d_idx, curr_date in enumerate(selected_dates):
                    guj_day = GUJ_DAYS[curr_date.weekday()]
                    tt_subjects = st.session_state.timetable[guj_day]
                    day_periods_data = []

                    for p_idx, subj in enumerate(tt_subjects):
                        if subj == "-":
                            day_periods_data.append({"subject": "-"})
                        else:
                            units = SYLLABUS_DB[subj]
                            # Check if user explicitly selected unit in Tab 2 for this day
                            manual_key = f"unit_sel_{guj_day}_{p_idx}"
                            if auto_rotate:
                                base_offset = st.session_state.get(manual_key, 0)
                                u_idx = (base_offset + subj_counters[subj]) % len(units)
                                subj_counters[subj] += 1
                            else:
                                u_idx = st.session_state.get(manual_key, p_idx % len(units))

                            chosen_unit = units[u_idx]
                            day_periods_data.append({
                                "subject": subj,
                                "unit": chosen_unit.get("unit", "-"),
                                "lo": chosen_unit.get("lo", "-"),
                                "topic": chosen_unit.get("topic", chosen_unit.get("unit", "-")),
                                "activity": chosen_unit.get("activity", "-"),
                                "tlm": chosen_unit.get("tlm", "પાઠ્યપુસ્તક, ચાર્ટ"),
                                "hw": chosen_unit.get("hw", "સ્વાધ્યાય કાર્ય")
                            })


                    pdf.add_day_plan(curr_date, guj_day, day_periods_data)

                pdf_bytes = bytes(pdf.output())

                st.balloons()
                st.download_button(
                    label="📥 સંપૂર્ણ PDF ડાઉનલોડ કરો (Download PDF)",
                    data=pdf_bytes,
                    file_name=f"Dainik_Aayojan_{selected_dates[0].strftime('%Y_%m')}.pdf",
                    mime="application/pdf",
                    type="primary",
                    use_container_width=True
                )
