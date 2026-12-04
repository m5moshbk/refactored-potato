# M5mOsH SENSE
**محرك استخبارات التفاعلات وتحليل الإشارات الصوتية** · الإصدار 0.3.3

**المالك:** M5mOsH  
**الحالة:** أساس هندسي + موصل متصفح + SDK تطبيقات iOS/Windows على فرع تطوير معزول  
**المنهج:** Local-First · Evidence-Driven · Consent-Gated  
**الحقوق:** © M5mOsH All Rights Reserved

## الهدف
يبني SENSE طبقتين مستقلتين:
1. **Interaction Intelligence:** تسجيل أحداث التفاعل التي يصدرها التطبيق نفسه أو تكامل مصرح به، مع حفظ مصدر الحدث ووقت حدوثه ومصدر المعرّف.
2. **Voice Signal Intelligence:** تحليل خصائص الإشارة الصوتية محلياً، مثل المدة وRMS وdBFS والذروة والتقطيع وطبقة الصوت الأساسية المقدّرة (F0/Pitch) ومسار الطبقة عبر الزمن.

SENSE يكمل **M5mOsH Voice Nexus / صدى الحرف** ولا يستبدله ولا يكرر وظائفه دون مراجعة.

## المنفذ
- سجل أحداث محلي SQLite مع Hash Chain.
- بوابة موافقة ومصدر موثق للأحداث.
- تشفير معرّفات الحسابات بـ AES-256-GCM قبل التخزين، وبصمة HMAC-SHA256 للبحث.
- استرجاع محلي لمعرف حدث محدد بعد توفير المفتاح وتأكيد صريح.
- تحليل WAV PCM محلي وقياسات RMS وdBFS وPeak وClipping وF0.
- حفظ Pitch Contour وتصدير خصائص الصوت إلى JSON دون نسخ التسجيل.
- موصل متصفح تجريبي للتبويب النشط، مع بدء/إيقاف يدوي وتصدير محلي.
- SDK Python متوافق مع Python 3.10+ لأحداث تطبيقات iOS/Pythonista وWindows.
- مستورد CLI مع منع تكرار الأحداث.

## تشغيل النواة
```bash
cd sense/backend
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -e .
python -m unittest discover -s tests -v
```

## المنصات
- **iOS / Pythonista:** انسخ `sense/adapters/python_app/sense_recorder.py` إلى مجلد سكربتات Pythonista؛ متوافق مع Python 3.10.x.
- **Windows:** استخدم SDK نفسه داخل تطبيقك واربط التسجيل بأحداث واجهتك فقط.
- **Web:** ثبّت `sense/adapters/browser` في Chrome أو Edge، وابدأ الالتقاط يدوياً للتبويب النشط.

## تحليل الصوت وحفظ الطبقة
```bash
sense analyze path/to/consented-sample.wav --output ./voice-profile.json
```
يحفظ قياسات الإشارة ومسار Pitch فقط، ولا يحفظ الصوت الخام.

## استيراد الأحداث واسترجاع ID
```bash
sense import-events path/to/events.json --db ./sense-events.sqlite3
sense reveal-id EVENT_ID --db ./sense-events.sqlite3 --confirm-sensitive-output
```
استرجاع ID يطبع قيمة حساسة محلياً ويتطلب تأكيداً صريحاً.

## إعادة استخدام مشاريع M5mOsH
راجع `sense/INTEGRATION_MAP.md` لمعرفة ما أُعيد استخدامه من Voice Nexus/SADA وROOH Sensory Lab وM5mOsH Intelligence، وما يجب عدم تكراره. حالياً لا يوجد ربط تشغيلي مباشر بين هذه المشاريع.

## التعرف على المتحدثين والأصوات الجديدة
هذه المرحلة غير منفذة. راجع `sense/SPEAKER_INTELLIGENCE.md` لتصميم فصل المتحدثين بشكل مجهول واكتشاف مجموعة صوتية جديدة داخل تسجيل يقدمه المستخدم، وضوابط الموافقة والتقييم.

## الخصوصية والحدود
- لا مراقبة عامة للنقرات أو ضغطات المفاتيح ولا تجاوز لصلاحيات الأنظمة.
- لا تسجيل خفي أو رفع تلقائي للصوت.
- لا تجمع موصلات المنصات معرفات حساب خام حالياً؛ المعرّفات لا تدخل إلا من موصل رسمي ومصرح ثم تمر عبر التشفير.
- تخزين المتصفح وملفات SDK المحلية غير مشفرة على مستوى الحقول؛ تجنب البيانات الحساسة وراجع الملفات قبل الاستيراد.
- لا voiceprint أو speaker identity matching في هذه النسخة.
- تدوير المفاتيح والاحتفاظ والحذف وNative Swift iOS adapter لم تنفذ بعد.

© M5mOsH All Rights Reserved
