# M5mOsH SENSE
**محرك استخبارات التفاعلات وتحليل الإشارات الصوتية** · الإصدار 0.3.0

**المالك:** M5mOsH  
**الحالة:** أساس هندسي + موصل متصفح + SDK تطبيقات iOS/Windows على فرع تطوير معزول  
**المنهج:** Local-First · Evidence-Driven · Consent-Gated  
**الحقوق:** © M5mOsH All Rights Reserved

## الهدف
يبني SENSE طبقتين مستقلتين:
1. **Interaction Intelligence:** تسجيل أحداث التفاعل التي يصدرها التطبيق نفسه أو تكامل مصرح به، مع حفظ مصدر الحدث ووقت حدوثه ومصدر المعرّف.
2. **Voice Signal Intelligence:** تحليل خصائص الإشارة الصوتية محلياً، مثل المدة وRMS وdBFS والذروة والتقطيع وطبقة الصوت الأساسية المقدّرة (F0/Pitch) ومسار الطبقة عبر الزمن.

SENSE يكمل **M5mOsH Voice Nexus / صدى الحرف** ولا يستبدله ولا يكرر وظائفه دون مراجعة.

## المنفذ في هذه النسخة
- سجل أحداث SQLite مع سلسلة تجزئة SHA-256 مترابطة (Hash Chain).
- رفض الأحداث التي لا تملك أساس موافقة/صلاحية واضحاً.
- تشفير المعرّفات قبل تخزينها باستخدام AES-256-GCM، مع HMAC-SHA256 للبحث المتساوي دون تخزين النص الأصلي.
- تحليل WAV PCM محلياً، وقياس RMS وdBFS والذروة والتقطيع.
- تقدير F0 وحفظ Pitch Contour زمنياً وتصدير خصائص الصوت إلى JSON دون نسخ التسجيل.
- موصل متصفح تجريبي Manifest V3 للتبويب النشط، مع بدء/إيقاف يدوي وتصدير محلي.
- SDK تطبيقات Python متوافق مع Python 3.10+: أحداث داخل التطبيق على iOS/Pythonista وWindows، دون مراقبة عامة.
- مستورد CLI لملفات JSON إلى السجل المحلي مع منع التكرار.

## تشغيل النواة
يتطلب Python 3.11+:
```bash
cd sense/backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
```

## iOS / Pythonista
انسخ `sense/adapters/python_app/sense_recorder.py` إلى مجلد سكربتات Pythonista. يعمل مع Pythonista Python 3.10.x ولا يحتاج مكتبات خارجية. راجع `sense/adapters/ios_pythonista/README.md`.

## Windows
استخدم ملف SDK نفسه داخل تطبيقك، واربط `record_click` و`record_navigation` بأحداث واجهة تطبيقك فقط. راجع `sense/adapters/windows/README.md`.

## Web
ثبّت `sense/adapters/browser` كإضافة Unpacked في Chrome أو Edge. شغّل الالتقاط يدوياً للتبويب النشط، راجع التصدير ثم استورده:
```bash
sense import-events path/to/events.json --db ./sense-events.sqlite3
```
تخزين الإضافة المحلي غير مشفر على مستوى الحقول؛ تجنب الصفحات الحساسة وراجع الملف قبل الاستيراد.

## تحليل الصوت وحفظ الطبقة
```bash
sense analyze path/to/consented-sample.wav --output ./voice-profile.json
```
يحفظ قياسات الإشارة ومسار Pitch فقط، ولا يحفظ الصوت الخام.

## حماية معرّفات الحسابات
ولّد مفتاحاً:
```bash
sense keygen
```
ضعه في مدير أسرار موثوق تحت `SENSE_FIELD_ENCRYPTION_KEY`. لا تحفظه في Git أو قاعدة البيانات. المفتاح المفقود يمنع تخزين أي `target_id`. SDK iOS/Windows والمتصفح لا يلتقطون معرفات حساب خام في هذه النسخة.

## الحدود والمنصات
- **iOS:** أحداث داخل التطبيق نفسه فقط؛ لا اعتراض لنقرات التطبيقات الأخرى.
- **Windows:** أحداث داخل التطبيق/العملية المصرح بها فقط؛ لا Keylogging عام.
- **Web:** أحداث مرئية في التبويب النشط بعد تشغيل يدوي.
- لا تسجيل خفي أو تجاوز لصلاحيات النظام.
- لا مطابقة هوية متحدث أو إنشاء بصمة بيومترية في هذه النسخة.
- التعرّف على المتحدثين أو اكتشاف متحدث جديد يتطلب مرحلة مستقلة، وبيانات موافقاً عليها، وتقييم FAR/FRR ومكافحة الانتحال ومراجعة الخصوصية والقانون.

© M5mOsH All Rights Reserved
