# نموذج تجريبي لنظام Jewel – Procurement & Inventory Optimization

هذا مشروع Streamlit أولي لتجربة واجهة البرنامج. كل البيانات الافتراضية داخل التطبيق توضيحية فقط وليست بيانات فعلية من Jewel Sports City Resort، ولا تصلح كأدلة أو نتائج بحثية.

## تشغيله على جهازك

1. ثبّت Python 3.10 أو أحدث.
2. افتح Terminal أو Command Prompt داخل مجلد المشروع.
3. نفّذ:

```bash
pip install -r requirements.txt
streamlit run streamlit_app.py
```

4. سيفتح التطبيق في المتصفح غالبًا على `http://localhost:8501`.

## نشره على Streamlit Community Cloud

1. أنشئ حساب GitHub إن لم يكن لديك حساب.
2. أنشئ Repository جديدًا، وارفع إليه `streamlit_app.py` و`requirements.txt`.
3. افتح https://share.streamlit.io وسجّل الدخول.
4. اختر Create app، ثم اختر الـRepository والفرع وملف `streamlit_app.py`، ثم Deploy.

## الصفحات الموجودة

- Home Dashboard
- Demand Forecasting
- Inventory Optimization
- Procurement Plan
- Inventory & Stock
- Reports & KPIs
- Data Management

## ملفات الإدخال المطلوبة

### 1) ملف المخزون / الأصناف

الأعمدة المطلوبة:

`item, category, unit, current_stock, forecast_demand, lead_time_days, shelf_life_days, unit_cost, storage_capacity, safety_stock`

### 2) ملف الطلب التاريخي

الأعمدة المطلوبة:

`date, item, demand`

## تنبيه منهجي

حساب الكمية الحالي في صفحة Inventory Optimization هو حساب توضيحي شفاف وليس نموذج Optimization نهائيًا. النموذج البحثي النهائي يحتاج تحديد Objective Function والقيود ومقاييس التكلفة وفترة المراجعة ومستوى الخدمة بناءً على البيانات المدققة.

لا ترفع بيانات فندق أو موردين أو أسعار تعاقدية سرية إلى استضافة عامة قبل الحصول على موافقة مكتوبة واعتماد ترتيبات حماية البيانات.
