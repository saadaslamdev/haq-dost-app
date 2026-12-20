"""Haq Dost: Streamlit screens."""
import json
from datetime import date
from pathlib import Path

import streamlit as st

import llm
from agents import choose_questions, explain, interview, save_answer
from documents import build_draft, checklist, draft_details
from matcher import load_schemes, match_family
from models import HOUSEHOLD_FIELDS, MEMBER_FIELDS, Family
from texts import PEOPLE, field_label, field_question, person_label, rule_text, scheme_text, ui, value_label

st.set_page_config(page_title="Haq Dost | حق دوست", page_icon="🤝", layout="centered")

CHOICES = {
    "province": ["punjab", "sindh", "kp", "balochistan", "islamabad", "gb", "ajk"],
    "plot_area": ["urban", "rural"],
    "gender": ["female", "male", "other"],
    "education_level": ["none", "primary", "secondary", "higher_secondary", "undergraduate", "postgraduate"],
    "institution_type": ["public", "private"],
}
NUMBERS = {  # minimum, maximum, step
    "monthly_income": (0, 100_000_000, 1000),
    "plot_marla": (0.0, 10_000.0, 0.5),
    "age": (0, 120, 1),
    "age_months": (0, 23, 1),
    "last_exam_percent": (0.0, 100.0, 1.0),
    "matric_year": (1950, 2100, 1),
}
MAX_QUESTION_ROUNDS = 4
MAX_AUDIO_BYTES = 12_000_000  # Just over 4 minutes of Streamlit's usual recording quality or better.

state = st.session_state
for name, default in {
    "step": 0, "family": Family(), "declined": set(), "rounds": 0, "version": 0,
    "explanations": {}, "chosen": None, "is_demo": False, "consent_given": False,
    "visit": 0, "voice_notice": None,
}.items():
    state.setdefault(name, default)

with st.container(horizontal=True, horizontal_alignment="distribute", vertical_alignment="center"):
    language = st.radio("زبان / Language", ["اردو", "English"], horizontal=True,
                        label_visibility="collapsed", key="lang")
    lang = "ur" if language == "اردو" else "en"
    delete_clicked = st.button(ui("delete", lang), icon=":material/delete:", type="tertiary")


def t(key):
    return ui(key, lang)


if delete_clicked:
    visit, language = state.visit, state.lang
    state.clear()
    state.visit, state.lang = visit + 1, language  # New widget keys, so the browser forgets the old input.
    st.rerun()

URDU = lang == "ur"
FONT = '"Noto Naskh Arabic", "Segoe UI", Tahoma, sans-serif' if URDU else '"Segoe UI", system-ui, sans-serif'
ALIGN = "right" if URDU else "left"
COMMA = "، " if URDU else ", "
MAIN = '[data-testid="stMainBlockContainer"]'
st.html(f"""<style>
{MAIN} {{ direction: {"rtl" if URDU else "ltr"}; text-align: {ALIGN}; max-width: 820px; padding-top: 3.5rem; }}
{MAIN} :is(h1, h2, h3, h4, p, label, li, input, textarea) {{ font-family: {FONT}; text-align: {ALIGN}; }}
{MAIN} :is(p, label, li) {{ font-size: 1.08rem; line-height: {1.9 if URDU else 1.6}; }}
{MAIN} button p {{ text-align: center; }}
</style>""")


def go(step):
    state.step = step
    st.rerun()


def set_family(family):
    """Replace the profile and forget anything worked out from the old one."""
    state.family = family
    state.explanations = {}
    state.version += 1  # New widget keys, so the form shows the new values.


def field_input(field, value, key, label):
    """One input for a profile field. Returns None when the value is not known."""
    name = field.split(".")[-1]
    if name in NUMBERS:
        low, high, step = NUMBERS[name]
        if value is not None:
            value = type(low)(value)
        return st.number_input(label, low, high, value, step, key=key, placeholder=value_label(None, lang))
    options = [None, *CHOICES.get(name, [True, False])]
    return st.selectbox(label, options, options.index(value), format_func=lambda v: value_label(v, lang), key=key)


def new_member_id(relation):
    used = {m.id for m in state.family.members}
    if relation not in used:
        return relation
    number = 2
    while f"{relation}_{number}" in used:
        number += 1
    return f"{relation}_{number}"


# ---------- Step 1: tell us ----------

def add_transcript(recording):
    """Put the spoken words in the message box, where the user can correct them."""
    key = f"message_{state.visit}"
    if len(recording.getvalue()) > MAX_AUDIO_BYTES:
        state.voice_notice = ("too_long", "")
        return
    try:
        words = llm.transcribe(recording.getvalue(), recording.type or "audio/wav")
    except llm.LLMError as error:
        state.voice_notice = ("voice_problem", str(error))
        return
    if not words:
        state.voice_notice = ("no_speech", "")
        return
    state[key] = f"{state.get(key, '')}\n{words}".strip()
    state.voice_notice = ("check_text", "")


def tell_step():
    st.subheader(t("tell_heading"))
    st.write(t("tell_help"))
    agreed = st.checkbox(t("consent"), key=f"consent_{state.visit}")
    recording = st.audio_input(t("record"), key=f"recording_{state.visit}", disabled=not agreed)
    if recording and agreed:
        st.button(t("to_text"), icon=":material/mic:", width="stretch", on_click=add_transcript, args=(recording,))
    if state.voice_notice:
        key, detail = state.voice_notice
        state.voice_notice = None
        (st.success if key == "check_text" else st.warning)(t(key))
        if detail:
            st.caption(detail)
    message = st.text_area(t("your_words"), height=190, max_chars=10_000,
                           placeholder=t("tell_placeholder"), key=f"message_{state.visit}")
    if st.button(t("continue"), type="primary", width="stretch"):
        if not message.strip():
            st.warning(t("need_words"))
        elif not agreed:
            st.warning(t("need_consent"))
        else:
            read_message(message)
    left, right = st.columns(2)
    if left.button(t("manual"), width="stretch"):
        if not state.family.members:
            set_family(Family(members=[{"id": "self"}]))
        go(1)
    if right.button(t("demo"), width="stretch"):
        path = Path(__file__).parent / "data" / "test_families.json"
        demo = json.loads(path.read_text(encoding="utf-8"))[0]
        set_family(Family(household=demo["household"], members=demo["members"]))
        state.is_demo, state.declined, state.rounds = True, set(), 0
        go(1)


def read_message(message):
    # A real message must not be mixed into the made-up demo family.
    before = Family() if state.is_demo else state.family
    try:
        with st.spinner(t("working")):
            family = interview(before, message)
    except llm.LLMError as error:
        st.error(t("ai_problem"))
        st.caption(str(error))
        return
    if family == before:
        st.warning(t("nothing_found"))
        return
    set_family(family)
    state.is_demo, state.consent_given, state.rounds = False, True, 0
    go(1)


# ---------- Step 2: check details ----------

def questions_form(schemes):
    if state.rounds >= MAX_QUESTION_ROUNDS or not state.family.members:
        return
    matches = match_family(state.family.model_dump(), schemes, date.today())
    questions = choose_questions(state.family, matches, state.declined)
    if not questions:
        return
    with st.form(f"questions_{state.version}", border=True):
        st.markdown(f"**{t('more_questions')}**")
        st.caption(t("more_questions_help"))
        answers = {}
        for field, people in questions:
            for person in people:
                label = field_question(field, lang)
                if person:
                    label = f"{person_label(person, lang)}: {label}"
                answers[(person, field)] = field_input(field, None, f"q_{state.version}_{person}_{field}", label)
        if st.form_submit_button(t("save_answers"), type="primary"):
            family = state.family
            for (person, field), value in answers.items():
                if value is None:
                    state.declined.add((person, field))
                else:
                    family = save_answer(family, person, field, value)
            state.rounds += 1
            set_family(family)
            st.rerun()


def input_grid(fields, source, prefix):
    """Show inputs in two columns and return {field: value}."""
    columns = st.columns(2)
    values = {}
    for index, field in enumerate(fields):
        with columns[index % 2]:
            values[field] = field_input(field, getattr(source, field), f"{prefix}_{field}", field_label(field, lang))
    return values


def details_step(schemes):
    st.subheader(t("details_heading"))
    st.write(t("details_help"))
    questions_form(schemes)

    family, version = state.family, state.version
    home = family.household
    with st.expander(t("household"), expanded=True, icon=":material/home:"):
        shown = [f for f in HOUSEHOLD_FIELDS
                 if f not in ("plot_area", "plot_marla", "nser_registered") or home.owns_plot]
        household = {**home.model_dump(), **input_grid(shown, home, f"h_{version}")}

    members = []
    for member in family.members:
        with st.expander(person_label(member.id, lang), icon=":material/person:"):
            shown = [f for f in MEMBER_FIELDS
                     if (f != "age_months" or member.age is None or member.age < 2)
                     and (f != "pregnant_or_lactating" or member.gender in (None, "female"))]
            members.append({**member.model_dump(), **input_grid(shown, member, f"m_{version}_{member.id}")})
            if st.button(t("remove_person"), key=f"remove_{version}_{member.id}", type="tertiary",
                         icon=":material/person_remove:"):
                set_family(Family(household=home, members=[m for m in family.members if m.id != member.id]))
                st.rerun()

    edited = Family(household=household, members=members)
    if edited != family:
        state.family, state.explanations = edited, {}
        st.rerun()

    with st.container(horizontal=True, vertical_alignment="bottom"):
        relation = st.selectbox(t("relation"), [p for p in PEOPLE if p != "younger_son"],
                                format_func=lambda p: person_label(p, lang), key="relation")
        if st.button(t("add_person"), icon=":material/person_add:"):
            added = {"id": new_member_id(relation)}
            set_family(Family(household=home, members=[*family.members, added]))
            st.rerun()

    if st.button(t("confirm"), type="primary", width="stretch"):
        if family.members:
            go(2)
        st.warning(t("need_person"))
    if st.button(t("back")):
        go(0)


# ---------- Step 3: matches ----------

def show_date(text):
    return f"\u2066{text}\u2069"  # Keeps the date in order inside Urdu text.


def line(key, text):
    st.markdown(f"**{t(key)}:** {text}")


def match_card(match, scheme):
    person = match["member_id"]
    key = f"{scheme['id']}_{person}"
    with st.container(border=True):
        st.markdown(f"#### {scheme_text(scheme, 'name', lang)}")
        line("for_person", person_label(person, lang))
        line("benefit", scheme_text(scheme, "benefit", lang))
        if match["status"] == "need_info":
            line("missing", COMMA.join(field_label(f, lang) for f in match["missing"]))
        else:
            line("why", COMMA.join(f"{field_label(f, lang)}: {value_label(v, lang)}"
                                   for f, v in draft_details(scheme, state.family, person) if v is not None))
        if scheme["deadline"]:
            line("deadline", show_date(scheme["deadline"]))
        open_now = match["status"] in ("may_qualify", "check_official")
        if open_now:
            line("how", scheme_text(scheme, "how_to_apply", lang))
        line("note", scheme_text(scheme, "official_check_note", lang))
        if scheme["verification"] != "official":
            st.warning(t("unverified"), icon=":material/info:")
        st.caption(f"[{t('source')}]({scheme['source_url']}) · {t('checked')}: {show_date(scheme['last_checked'])}")
        if not open_now:
            return

        with st.container(horizontal=True):
            if st.button(t("prepare"), key=f"prepare_{key}", type="primary"):
                state.chosen = (scheme["id"], person)
                go(3)
            # Details go to the AI only with consent, or when the family is made up.
            if (state.consent_given or state.is_demo) and st.button(t("explain"), key=f"explain_{key}"):
                with st.spinner(t("working")):
                    state.explanations[(key, lang)] = explain(match, scheme, state.family, lang)
        if (key, lang) in state.explanations:
            text = state.explanations[(key, lang)]
            if text:
                st.info(text)
            else:
                st.caption(t("explain_failed"))


def matches_step(schemes):
    st.subheader(t("matches_heading"))
    by_id = {s["id"]: s for s in schemes}
    groups = {}
    for match in match_family(state.family.model_dump(), schemes, date.today()):
        groups.setdefault(match["status"], []).append(match)

    if not groups.get("may_qualify") and not groups.get("check_official"):
        st.info(t("no_matches"))
    for status, icon in (("may_qualify", ":material/check_circle:"), ("check_official", ":material/support_agent:")):
        if status in groups:
            st.markdown(f"### {icon} {t(status)} ({len(groups[status])})")
            for match in groups[status]:
                match_card(match, by_id[match["scheme_id"]])
    for status in ("need_info", "closed"):
        if status in groups:
            with st.expander(f"{t(status)} ({len(groups[status])})"):
                for match in groups[status]:
                    match_card(match, by_id[match["scheme_id"]])
    if "not_match" in groups:
        with st.expander(f"{t('not_match')} ({len(groups['not_match'])})"):
            for match in groups["not_match"]:
                name = scheme_text(by_id[match["scheme_id"]], "name", lang)
                reason = rule_text(match["failed_rules"][0], lang)
                st.markdown(f"- **{name}** ({person_label(match['member_id'], lang)}): {reason}")
    if st.button(t("back")):
        go(1)


# ---------- Step 4: apply ----------

def apply_step(schemes):
    scheme_id, person = state.chosen
    scheme = next(s for s in schemes if s["id"] == scheme_id)
    st.subheader(t("apply_heading"))
    st.markdown(f"#### {scheme_text(scheme, 'name', lang)}: {person_label(person, lang)}")

    st.markdown(f"**{t('documents')}**")
    st.caption(t("documents_help"))
    names = scheme_text(scheme, "documents", lang)
    have = {i for i, name in enumerate(names) if st.checkbox(name, key=f"doc_{scheme_id}_{person}_{i}")}
    ready, missing = checklist(scheme, have)
    if missing:
        st.info(f"{t('ready')}: {len(ready)} · {t('still_needed')}: {len(missing)}")
    else:
        st.success(t("all_ready"))

    st.markdown(f"**{t('preview')}**")
    st.markdown("\n".join(
        f"- {field_label(f, lang)}: **{t('left_blank') if v is None else value_label(v, lang)}**"
        for f, v in draft_details(scheme, state.family, person)))
    st.caption(t("preview_help"))
    st.warning(t("draft_note"), icon=":material/edit_document:")
    checked = st.checkbox(t("confirm_draft"), key=f"checked_{scheme_id}_{person}_{state.version}")
    st.download_button(
        t("download"), build_draft(scheme, state.family, person, have) if checked else b"",
        f"haq-dost-{scheme_id}-draft.pdf", "application/pdf", disabled=not checked,
        type="primary", icon=":material/download:", width="stretch", on_click="ignore")
    if st.button(t("back")):
        go(2)


# ---------- Page ----------

st.title(t("title"))
st.write(t("tagline"))
st.caption(t("independent"))
step_names = t("steps")
st.progress((state.step + 1) / len(step_names), text=f"{state.step + 1}/{len(step_names)}: {step_names[state.step]}")
if state.is_demo:
    st.caption(t("demo_note"))

if state.get("shown_step") != state.step:
    # Streamlit keeps the old scroll position, so start each step at the top.
    state.shown_step = state.step
    st.html(f"<script>/* step {state.step} */ document.querySelector('[data-testid=\"stMain\"]')?.scrollTo(0, 0);</script>",
            unsafe_allow_javascript=True)

all_schemes = load_schemes()
if state.step == 0:
    tell_step()
else:
    [details_step, matches_step, apply_step][state.step - 1](all_schemes)
