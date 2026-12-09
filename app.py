import joblib
import pandas as pd
import streamlit as st

st.set_page_config(
    page_title="Kredi Onay ve Risk Tahmini",
    page_icon="🏦",
    layout="centered",
)


@st.cache_resource
def load_model():
    return joblib.load("model_pipeline.pkl")


st.title("🏦 Kredi Onay ve Risk Tahmin Sistemi")
st.write(
    "Başvuru sahibinin bilgilerini girerek kredi onay durumunu ve "
    "onaylanma olasılığını tahmin edebilirsiniz. Tüm parasal tutarlar ABD Doları ($) cinsindendir."
)

try:
    model = load_model()
except FileNotFoundError:
    st.error("model_pipeline.pkl dosyası bulunamadı. Lütfen önce train_model.py dosyasını çalıştırın.")
    st.stop()

# turkce seceneklerin modelin bekledigi ingilizce karsiliklari
gender_map = {"Kadın": "female", "Erkek": "male"}
education_map = {
    "Lise": "High School",
    "Ön Lisans": "Associate",
    "Lisans": "Bachelor",
    "Yüksek Lisans": "Master",
    "Doktora": "Doctorate",
}
home_map = {
    "Kira": "RENT",
    "Ev Sahibi": "OWN",
    "İpotekli (Mortgage)": "MORTGAGE",
    "Diğer": "OTHER",
}
intent_map = {
    "Kişisel": "PERSONAL",
    "Eğitim": "EDUCATION",
    "Sağlık": "MEDICAL",
    "Yatırım / Girişim": "VENTURE",
    "Ev Tadilatı": "HOMEIMPROVEMENT",
    "Borç Kapatma": "DEBTCONSOLIDATION",
}
default_map = {"Hayır": "No", "Evet": "Yes"}

with st.form("loan_form"):
    st.subheader("Kişisel Bilgiler")
    c1, c2, c3 = st.columns(3)

    with c1:
        person_age = st.number_input("Yaş", value=None, step=1, placeholder="Örn: 28")
        person_gender = st.selectbox("Cinsiyet", ["Seçiniz..."] + list(gender_map.keys()), index=0)

    with c2:
        person_emp_exp = st.number_input("İş Deneyimi (Yıl)", value=None, step=1, placeholder="Örn: 5")
        person_education = st.selectbox("Eğitim Durumu", ["Seçiniz..."] + list(education_map.keys()), index=0)

    with c3:
        person_home_ownership = st.selectbox("Konut Durumu", ["Seçiniz..."] + list(home_map.keys()), index=0)
        cb_person_cred_hist_length = st.number_input("Kredi Geçmişi Süresi (Yıl)", value=None, step=1, placeholder="Örn: 5")

    st.subheader("Finansal ve Kredi Bilgileri ($)")
    c4, c5 = st.columns(2)

    with c4:
        person_income = st.number_input("Yıllık Gelir ($)", value=None, step=1000.0, placeholder="Örn: 65000")
        loan_amnt = st.number_input("Talep Edilen Kredi Tutarı ($)", value=None, step=500.0, placeholder="Örn: 15000")
        loan_intent = st.selectbox("Kredi Amacı", ["Seçiniz..."] + list(intent_map.keys()), index=0)

    with c5:
        loan_int_rate = st.number_input("Faiz Oranı (%)", value=None, step=0.1, placeholder="Örn: 10.5")
        credit_score = st.number_input("Kredi Notu (300 - 850)", value=None, step=1, placeholder="Örn: 680")
        previous_default = st.selectbox(
            "Daha Önce Borç Temerrüdü (Ödeyememe) Var mı?",
            ["Seçiniz..."] + list(default_map.keys()),
            index=0,
        )

    submitted = st.form_submit_button("Tahmin Et", use_container_width=True)

if submitted:
    errors = []

    # acilir liste kontrolleri
    if person_gender == "Seçiniz...":
        errors.append("Lütfen cinsiyet seçiniz.")
    if person_education == "Seçiniz...":
        errors.append("Lütfen eğitim durumunu seçiniz.")
    if person_home_ownership == "Seçiniz...":
        errors.append("Lütfen konut durumunu seçiniz.")
    if loan_intent == "Seçiniz...":
        errors.append("Lütfen kredi amacını seçiniz.")
    if previous_default == "Seçiniz...":
        errors.append("Lütfen daha önce borç temerrüdü durumunu seçiniz.")

    # bos birakilan sayisal alanlarin kontrolu
    numeric_fields = {
        "Yaş": person_age,
        "İş deneyimi": person_emp_exp,
        "Kredi geçmişi süresi": cb_person_cred_hist_length,
        "Yıllık gelir": person_income,
        "Talep edilen kredi tutarı": loan_amnt,
        "Faiz oranı": loan_int_rate,
        "Kredi notu": credit_score,
    }

    for field_name, val in numeric_fields.items():
        if val is None:
            errors.append(f"{field_name} alanı boş bırakılamaz.")

    # sayisal aralik kontrolleri (sadece dolu olan alanlar icin)
    if person_age is not None and (person_age < 18 or person_age > 100):
        errors.append("Yaş 18 ile 100 arasında olmalıdır.")
    if person_emp_exp is not None:
        if person_emp_exp < 0 or (person_age is not None and person_emp_exp > (person_age - 14)):
            errors.append("İş deneyimi negatif olamaz ve yaş ile uyumlu olmalıdır.")
    if cb_person_cred_hist_length is not None:
        if cb_person_cred_hist_length < 0 or (person_age is not None and cb_person_cred_hist_length > (person_age - 16)):
            errors.append("Kredi geçmişi süresi negatif olamaz ve yaş ile uyumlu olmalıdır.")
    if person_income is not None and person_income <= 0:
        errors.append("Yıllık gelir 0'dan büyük olmalıdır.")
    if loan_amnt is not None and loan_amnt <= 0:
        errors.append("Talep edilen kredi tutarı 0'dan büyük olmalıdır.")
    if loan_int_rate is not None and (loan_int_rate <= 0 or loan_int_rate > 40):
        errors.append("Faiz oranı 0 ile 40 arasında olmalıdır.")
    if credit_score is not None and (credit_score < 300 or credit_score > 850):
        errors.append("Kredi notu 300 ile 850 arasında olmalıdır.")

    if errors:
        for err in errors:
            st.error(err)
    else:
        # kredi / gelir oranini otomatik hesapla
        loan_percent_income = round(loan_amnt / person_income, 4)

        input_df = pd.DataFrame(
            [
                {
                    "person_age": float(person_age),
                    "person_gender": gender_map[person_gender],
                    "person_education": education_map[person_education],
                    "person_income": float(person_income),
                    "person_emp_exp": int(person_emp_exp),
                    "person_home_ownership": home_map[person_home_ownership],
                    "loan_amnt": float(loan_amnt),
                    "loan_intent": intent_map[loan_intent],
                    "loan_int_rate": float(loan_int_rate),
                    "loan_percent_income": float(loan_percent_income),
                    "cb_person_cred_hist_length": float(cb_person_cred_hist_length),
                    "credit_score": int(credit_score),
                    "previous_loan_defaults_on_file": default_map[previous_default],
                }
            ]
        )

        prediction = model.predict(input_df)[0]
        prob_approved = float(model.predict_proba(input_df)[0][1])
        prob_rejected = 1.0 - prob_approved

        st.divider()
        st.subheader("Tahmin Sonucu")

        if prediction == 1:
            st.success("Sonuç: **Kredi Onaylandı (Approved)**")
        else:
            st.error("Sonuç: **Kredi Reddedildi (Rejected)**")

        m1, m2, m3 = st.columns(3)
        m1.metric("Onaylanma Olasılığı", f"%{prob_approved * 100:.2f}")
        m2.metric("Reddedilme Olasılığı", f"%{prob_rejected * 100:.2f}")
        m3.metric("Kredi / Gelir Oranı", f"%{loan_percent_income * 100:.1f}")

        st.progress(prob_approved)

        if prob_approved >= 0.75:
            st.info("Risk Değerlendirmesi: **Düşük Risk**")
        elif prob_approved >= 0.45:
            st.warning("Risk Değerlendirmesi: **Orta Risk**")
        else:
            st.error("Risk Değerlendirmesi: **Yüksek Risk**")