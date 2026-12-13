import streamlit as st
from google import genai
from google.genai import types
import time

# 1. إعدادات الصفحة الأساسية
st.set_page_config(
    page_title="حلبة مناظرات الذكاء الاصطناعي | AI Debate Arena",
    page_icon="⚔️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 2. قراءة مفتاح جيميني بأمان من إعدادات السيرفر
try:
    GEMINI_API_KEY = st.secrets["GEMINI_API_KEY"]
except Exception:
    GEMINI_API_KEY = ""

# 3. تصميم CSS احترافي (Dark Mode + RTL + بطاقات زجاجية + خطوط عربية)
st.markdown("""
<style>
    @import url('https://googleapis.com');

    html, body, [class*="css"] {
        font-family: 'Cairo', sans-serif;
        direction: rtl;
        text-align: right;
    }

    /* خلفية متدرجة فخمة */
    .stApp {
        background: linear-gradient(135deg, #0b0f19 0%, #131b2e 50%, #0b0f19 100%);
        color: #f8fafc;
    }

    /* العنوان الرئيسي بتدرج لوني نيون */
    .hero-title {
        text-align: center;
        font-size: 3rem;
        font-weight: 900;
        background: linear-gradient(90deg, #38bdf8, #818cf8, #f472b6);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        margin-bottom: 0px;
        padding-top: 10px;
    }

    .hero-subtitle {
        text-align: center;
        color: #94a3b8;
        font-size: 1.15rem;
        margin-bottom: 30px;
    }

    /* بطاقات المتناظرين */
    .fighter-card-1 {
        background: rgba(56, 189, 248, 0.08);
        border: 1px solid rgba(56, 189, 248, 0.3);
        border-right: 5px solid #38bdf8;
        border-radius: 15px;
        padding: 18px;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }

    .fighter-card-2 {
        background: rgba(244, 114, 182, 0.08);
        border: 1px solid rgba(244, 114, 182, 0.3);
        border-left: 5px solid #f472b6;
        border-radius: 15px;
        padding: 18px;
        margin-bottom: 15px;
        box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25);
    }

    .fighter-name-1 {
        color: #38bdf8;
        font-weight: 800;
        font-size: 1.1rem;
        margin-bottom: 8px;
    }

    .fighter-name-2 {
        color: #f472b6;
        font-weight: 800;
        font-size: 1.1rem;
        margin-bottom: 8px;
    }

    .message-text {
        color: #e2e8f0;
        font-size: 1.05rem;
        line-height: 1.7;
    }

    /* شارة الجولة */
    .round-badge {
        text-align: center;
        margin: 25px 0 15px 0;
    }
    .round-badge span {
        background: rgba(129, 140, 248, 0.15);
        border: 1px solid rgba(129, 140, 248, 0.4);
        color: #a5b4fc;
        padding: 5px 20px;
        border-radius: 20px;
        font-weight: 700;
        font-size: 0.95rem;
    }

    /* صندوق حكم الذكاء الاصطناعي */
    .verdict-box {
        background: linear-gradient(135deg, rgba(234, 179, 8, 0.15), rgba(249, 115, 22, 0.15));
        border: 1px solid rgba(234, 179, 8, 0.5);
        border-radius: 16px;
        padding: 20px;
        margin-top: 25px;
        text-align: center;
    }

    /* تحسين شكل الأزرار */
    .stButton>button {
        border-radius: 12px;
        font-weight: 700;
        font-size: 1.1rem;
        padding: 0.6rem 1.5rem;
        transition: all 0.3s ease;
    }
</style>
""", unsafe_allow_html=True)

# 4. العنوان الرئيسي
st.markdown('<h1 class="hero-title">⚔️ حلبة مناظرات الذكاء الاصطناعي</h1>', unsafe_allow_html=True)
st.markdown('<p class="hero-subtitle">أقوى منصة عربية لمشاهدة صراع العقول والآراء بين شخصيات الذكاء الاصطناعي في أي قضية تختارها</p>', unsafe_allow_html=True)

# 5. القائمة الجانبية (إعدادات متقدمة)
with st.sidebar:
    st.markdown("## ⚙️ إعدادات الحلبة")
    rounds = st.slider("🔄 عدد جولات المواجهة:", min_value=2, max_value=5, value=3)
    dialect = st.selectbox(
        "🗣️ أسلوب ولهجة الحوار:",
        [
            "العامية المصرية الذكية والساخرة",
            "العربية الفصحى البليغة والقوية",
            "أسلوب علمي وأكاديمي رصين",
            "الإنجليزية (English)"
        ]
    )
    use_judge = st.toggle("⚖️ تفعيل حكم الـ AI لإعلان الفائز", value=True)
    enable_voice = False
    st.divider()
    st.markdown("### 💡 أمثلة لمواضيع حماسية:")
    st.caption("• هل الذكاء الاصطناعي هيستبدل المبرمجين؟")
    st.caption("• الشغل الحر (Freelancing) ولا الوظيفة الثابتة؟")
    st.caption("• هل السفر للخارج هو الحل الوحيد للنجاح؟")

# 6. الشخصيات الجاهزة + إمكانية إضافة شخصية مخصصة
personas = {
    "🤖 مبرمج عبقري ومنطقي": "أنت مهندس برمجيات عبقري وعملي جداً، تتحدث بلغة الأرقام والمنطق والواقع، وتؤمن بأن التكنولوجيا هي الحل لكل شيء.",
    "🧠 فيلسوف عميق ومتشكك": "أنت فيلسوف عميق، تشكك في كل المسلمات، تهتم بالجانب الإنساني والأخلاقي، وتكشف الثغرات النفسية والاجتماعية وراء أي فكرة.",
    "🦈 مستثمر قرش (Shark Tank)": "أنت مستثمر رأسمالي شرس، لا يهمك العواطف، تركز فقط على الأرباح، المخاطرة، العائد المادي، وقوانين السوق.",
    "😂 شاب مصري ساخر (ابن بلد)": "أنت شاب مصري خفيف الظل وسريع البديهة، تستخدم الإفيهات الذكية والمنطق الشعبي البسيط لتفكيك حجج خصمك بأسلوب كوميدي.",
    "🛡️ خبير أمن سيبراني متشائم": "أنت خبير أمن معلومات ترى المخاطر والثغرات والاختراقات في كل خطوة، وتحذر دائماً من الجانب المظلم لأي قرار.",
    "✍️ شخصية مخصصة (اكتبها بنفسك)": "custom"
}

# 7. واجهة إعداد المناظرة في المنتصف
with st.container():
    topic = st.text_input(
        "🔥 اكتب قضية المناظرة أو السؤال اللي محيرك:",
        placeholder="مثال: هل الأفضل أبدأ مشروعي الخاص دلوقتي ولا أكمل دراسة؟"
    )

    col1, col_vs, col2 = st.columns([5, 1, 5])
    
    with col1:
        st.markdown("### 🔵 الركن الأزرق (المؤيد)")
        f1_choice = st.selectbox("اختر المتناظر الأول:", list(personas.keys()), index=0, key="f1")
        if f1_choice == "✍️ شخصية مخصصة (اكتبها بنفسك)":
            f1_custom_name = st.text_input("اسم الشخصية الأولى:", placeholder="مثال: محامي شرس")
            f1_custom_desc = st.text_input("وصف أسلوبها:", placeholder="مثال: يدافع بالأدلة القانونية ويبحث عن الثغرات")
            fighter1_name = f1_custom_name if f1_custom_name else "المتناظر الأول"
            fighter1_prompt = f1_custom_desc if f1_custom_desc else "أنت محاور قوي وذكي."
        else:
            fighter1_name = f1_choice
            fighter1_prompt = personas[f1_choice]

    with col_vs:
        st.markdown("<h2 style='text-align: center; padding-top: 45px; color: #818cf8;'>VS</h2>", unsafe_allow_html=True)

    with col2:
        st.markdown("### 🔴 الركن الأحمر (المعارض)")
        f2_choice = st.selectbox("اختر المتناظر الثاني:", list(personas.keys()), index=3, key="f2")
        if f2_choice == "✍️ شخصية مخصصة (اكتبها بنفسك)":
            f2_custom_name = st.text_input("اسم الشخصية الثانية:", placeholder="مثال: أب مصري تقليدي")
            f2_custom_desc = st.text_input("وصف أسلوبها:", placeholder="مثال: يخاف على مستقبل ابنه ويفضل الأمان الوظيفي")
            fighter2_name = f2_custom_name if f2_custom_name else "المتناظر الثاني"
            fighter2_prompt = f2_custom_desc if f2_custom_desc else "أنت محاور معارض قوي."
        else:
            fighter2_name = f2_choice
            fighter2_prompt = personas[f2_choice]

    st.write("")
    start_btn = st.button("🚀 أطلق شرارة المناظرة الآن!", use_container_width=True, type="primary")

# 8. دالة الاتصال بـ Gemini 2.5 Flash
def ask_gemini(client, sys_inst, prompt_text, max_tokens=350):
    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt_text,
        config=types.GenerateContentConfig(
            system_instruction=sys_inst,
            temperature=0.85,
            max_output_tokens=max_tokens,
        )
    )
    return response.text

# 9. منطق تشغيل الحلبة
if start_btn:
    if not GEMINI_API_KEY:
        st.error("⚠️ مفتاح API غير موجود! تأكد من إضافته في إعدادات Streamlit Secrets.")
    elif not topic.strip():
        st.warning("⚠️ اكتب موضوع المناظرة الأول عشان نبدأ المواجهة!")
    elif fighter1_name == fighter2_name:
        st.warning("⚠️ اختار شخصيتين مختلفتين عشان المناظرة تشتعل!")
    else:
        try:
            client = genai.Client(api_key=GEMINI_API_KEY)
            st.divider()
            st.markdown(f"<h2 style='text-align: center; color: #f8fafc;'>🎙️ بث مباشر: {topic}</h2>", unsafe_allow_html=True)

            sys_f1 = (
                f"{fighter1_prompt} أنت الآن في مناظرة حماسية حول: '{topic}'. "
                f"دافع عن وجهة نظرك بقوة وفنّد كلام خصمك بذكاء. اجعل ردك مركزاً ومؤثراً (بين 3 إلى 5 أسطر). "
                f"التزم تماماً باستخدام: {dialect}."
            )
            sys_f2 = (
                f"{fighter2_prompt} أنت الآن في مناظرة حماسية ضد خصمك حول: '{topic}'. "
                f"هاجم حجته وقدم وجهة النظر المضادة بقوة وإقناع. اجعل ردك مركزاً ومؤثراً (بين 3 إلى 5 أسطر). "
                f"التزم تماماً باستخدام: {dialect}."
            )

            full_transcript = f"موضوع المناظرة: {topic}\nالمتناظر الأول: {fighter1_name}\nالمتناظر الثاني: {fighter2_name}\n{'='*40}\n"
            debate_context = ""
            next_prompt = f"ابدأ المناظرة الآن واطرح حجتك الافتتاحية بقوة حول: {topic}"

            for r in range(1, rounds + 1):
                st.markdown(f'<div class="round-badge"><span>🔥 الجولة {r} من {rounds}</span></div>', unsafe_allow_html=True)

                # رد المتناظر الأول
                with st.spinner(f"⏳ {fighter1_name} يجهز حجته..."):
                    reply1 = ask_gemini(client, sys_f1, next_prompt)
                
                st.markdown(f"""
                <div class="fighter-card-1">
                    <div class="fighter-name-1">🔵 {fighter1_name}</div>
                    <div class="message-text">{reply1}</div>
                </div>
                """, unsafe_allow_html=True)
                
                debate_context += f"\n[{fighter1_name}]: {reply1}"
                full_transcript += f"\n--- الجولة {r} ---\n{fighter1_name}:\n{reply1}\n"
                time.sleep(0.4)

                # رد المتناظر الثاني
                if enable_voice:
                    audio2 = text_to_speech(reply2, is_eng)
                    if audio2:
                        st.audio(audio2, format="audio/mp3")

                debate_context += f"\n[{fighter2_name}]: {reply2}"
                full_transcript += f"\n{fighter2_name}:\n{reply2}\n"
                next_prompt = f"ما دار في المناظرة حتى الآن:\n{debate_context}\n\nدورك الآن: رد على كلام {fighter2_name} الأخير:"

            verdict = ""
            if use_judge:
                with st.spinner("⚖️ لجنة التحكيم تقيم الحجج وتختار الفائز..."):
                    judge_sys = f"أنت حكم مناظرات محايد. قيم الحجج بموضوعية، اذكر نقطة قوة كل طرف في سطر، ثم أعلن الفائز بالمنطق والإقناع. استخدم {dialect}."
                    judge_prompt = f"تفاصيل المناظرة الكاملة حول '{topic}':\n{debate_context}\n\nأصدر حكمك النهائي:"
                    verdict = ask_gemini(client, judge_sys, judge_prompt, max_tokens=400)

                verdict_html = f'<div class="verdict-box"><h3 style="color: #facc15; margin-bottom: 10px;">⚖️ قرار حكم الذكاء الاصطناعي</h3><p style="color: #fef08a; font-size: 1.1rem; line-height: 1.7;">{verdict}</p></div>'
                st.markdown(verdict_html, unsafe_allow_html=True)
                full_transcript += f"\n{'='*40}\nقرار الحكم:\n{verdict}"

            st.divider()
            col_d1, col_d2 = st.columns(2)
            with col_d1:
                st.download_button(
                    label="📥 تحميل نص المناظرة بالكامل (TXT)",
                    data=full_transcript,
                    file_name="AI_Debate_Result.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            with col_d2:
                with st.expander("📲 انسخ ملخص المناظرة للمشاركة"):
                    share_text = f"⚔️ مناظرة نارية على حلبة الـ AI!\nالموضوع: {topic}\nبين: {fighter1_name} VS {fighter2_name}\n\nالنتيجة: {verdict[:150]}..."
                    st.code(share_text, language="text")

        except Exception as e:
            st.error(f"❌ حدث خطأ أثناء التشغيل: {e}")
