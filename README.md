# 🏦 Kredi Onay ve Risk Tahmin Sistemi

Bu proje, makine öğrenmesi modelleri kullanarak kredi başvurularının onaylanma durumunu ve risk seviyesini tahmin eden interaktif bir **Streamlit** web uygulamasıdır.

## 🚀 Canlı Demo
Uygulamaya buradan erişebilirsiniz: [Streamlit Canlı Demo](https://loan-approval-app-dqpqmt6xztfxrajjafvqov.streamlit.app/)

## 📊 Veri Seti
Projede Kaggle üzerinde yer alan **[Loan Approval Classification Dataset](https://www.kaggle.com/datasets/taweilo/loan-approval-classification-data)** kullanılmıştır.
- **Satır Sayısı:** 45.000
- **Para Birimi:** ABD Doları ($)
- **Hedef Değişken:** `loan_status` (`1`: Onaylandı, `0`: Reddedildi)
- **Özellikler:** Yaş, cinsiyet, eğitim durumu, iş deneyimi, konut durumu, yıllık gelir, talep edilen kredi tutarı, kredi amacı, faiz oranı, kredi geçmişi süresi, kredi notu (300–850) ve önceki temerrüt durumu. *(Kredi/gelir oranı uygulama tarafından otomatik hesaplanır.)*

## 🤖 Model Eğitimi ve Seçimi
Veri ön işleme (`StandardScaler` + `OneHotEncoder`) ve sınıflandırma adımları tek bir `scikit-learn` **Pipeline** yapısında birleştirilmiştir. Eğitim aşamasında üç farklı algoritma karşılaştırılmıştır:
- **Logistic Regression**
- **Random Forest Classifier**
- **XGBoost Classifier**

En yüksek F1-score değerini veren model `model_pipeline.pkl` olarak kaydedilip web arayüzüne entegre edilmiştir.

## ✨ Özellikler
- Tüm model özelliklerinin kullanıcı dostu Türkçe arayüz üzerinden girilebilmesi
- Hatalı, eksik veya mantıksız girdilere karşı (örn. 18 yaş altı, 300–850 dışı kredi notu, negatif gelir) anlık hata mesajları
- Tahmin sonucunun sınıf adı, onay/red olasılık yüzdeleri, kredi/gelir oranı ve risk seviyesi (Düşük / Orta / Yüksek) ile görselleştirilmesi

## 🛠️ Kullanılan Teknolojiler
- Python
- Streamlit
- scikit-learn & XGBoost
- Pandas & Joblib

## 📁 Proje Yapısı
```text
loan-approval-app/
├── data/
│   └── loan_data.csv
├── app.py                # Streamlit web arayüzü ve girdi doğrulama
├── train_model.py        # Veri temizleme, model kıyaslama ve kayıt
├── model_pipeline.pkl    # Eğitilmiş en iyi model pipeline'ı
├── requirements.txt      # Proje bağımlılıkları
└── README.md
```

## 💻 Yerel Ortamda Çalıştırma

1. Repoyu klonlayın:
```bash
git clone [https://github.com/sevvalsuaktas/loan-approval-app.git](https://github.com/sevvalsuaktas/loan-approval-app.git)
cd loan-approval-app
```

2. Gerekli kütüphaneleri kurun:
```bash
pip install -r requirements.txt
```

3. (İsteğe bağlı) Modeli yeniden eğitin:
```bash
python train_model.py
```

4. Uygulamayı başlatın:
```bash
streamlit run app.py
```