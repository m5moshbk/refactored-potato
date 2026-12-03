# M5mOsH SENSE
**محرك استخبارات التفاعلات وتحليل الإشارات الصوتية** · الإصدار 0.3.2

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
- سجل أحداث محلي SQLite مع Hash Chain.
- بوابة موافقة ومصدر موثق للأحداث.
- تشفير معرّفات الحسابات بـ AES-256-GCM قبل التخزين، وبصمة HMAC-SHA256 للبحث.
- استرجاع محلي لمعرف حدث محدد بعد توفير المفتاح وتأكيد صريح.
- تحليل WAV PCM محلي وقياسات RMS وdBFS وPeak وClipping وF0.
- حفظ Pitch Contour وتصدير خصائص الصوت إلى JSON دون نسخ التسجيل.
- موصل متصفح تجريبي للتبويب النشط، مع بدء/إيقاف يدوي وتصدير محلي.
- SDK Python متوافق مع Python 3.10+ لأحداث تطبيقات iOS/Pythonista وWindows.
- مستورد CLI مع منع تكرار الأحداث.

## التشغيل
```bash
cd sense/backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
```

## iOS / Pythonista
انسخ `sense/adapters/python_app/sense_recorder.py` إلى مجلد سكربتات Pythonista. يعمل مع Pythonista Python 3.10.x دون مكتبات خارجية. راجع `sense/adapters/ios_pythonista/README.md`.

## Windows
استخدم SDK نفسه داخل تطبيقك، واربط التسجيل بأحداث واجهة تطبيقك فقط. راجع `sense/adapters/windows/README.md`.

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

## حماية واسترجاع معرّفات الحسابات
ولّد مفتاحاً عبر `sense keygen` وضعه في مدير أسرار موثوق تحت `SENSE_FIELD_ENCRYPTION_KEY`. لا تحفظه في Git أو قاعدة البيانات. المفتاح المفقود يمنع تخزين أي `target_id`.

لاسترجاع معرف حدث بعينه محلياً:
```bash
sense reveal-id EVENT_ID --db ./sense-events.sqlite3 --confirm-sensitive-output
```
هذا الأمر يطبع المعرف الحساس في الطرفية، لذلك يتطلب علماً صريحاً. لا تستخدمه في سجلات مشتركة أو جلسات مسجلة. لا توجد واجهة API تكشف المعرفات.

## التعرف على المتحدثين والأصوات الجديدة
هذه المرحلة غير منفذة. راجع `sense/SPEAKER_INTELLIGENCE.md` لتصميم فصل المتحدثين بشكل مجهول واكتشاف مجموعة صوتية جديدة داخل تسجيل يقدمه المستخدم، وضوابط الموافقة والتقييم. لا توجد مطابقة هوية أشخاص في النسخة الحالية.

## الحدود
- لا مراقبة عامة للنقرات أو ضغطات المفاتيح ولا تجاوز لصلاحيات الأنظمة.
- لا تسجيل خفي أو رفع تلقائي للصوت.
- لا تخزين خام لمعرفات الحسابات عبر موصلات المنصات الحالية.
- ملفات SDK وإضافة المتصفح تحفظ محلياً دون تشفير حقول؛ احمها وراجعها قبل الاستيراد.
- لا voiceprint أو speaker identity matching في هذه النسخة.

© M5mOsH All Rights Reserved
