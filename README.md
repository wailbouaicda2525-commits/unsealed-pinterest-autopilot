# 📌 Unsealed Archives Press — V3 MEGA STUDIO Pinterest → Amazon KDP Factory (`$0/شهر`)

ينشر تلقائياً **6 بوسترات استوديو فاخرة يومياً (`1000×1500` بمستوى Behance & Taschen)** دون تكرار عبر:
- **14 جلسة تصوير استوديو AI حقيقية للكتابين و iPad** (مكتب CIA، يد تمسك الكتاب أمام نافذة ممطرة، حقيبة دبلوماسية، مقهى رخامي، خزنة حديدية، مكتبة بالشموع، مدفأة، خريطة بحرية، متحف مخملي، منصة رخام أسود للكتابين، إلخ!).
- **50 قصة وصورة أرشيفية تاريخية حقيقية** من الكتابين.
- **ربط حيّ مجاني مع `PIXABAY_API_KEY`** لجلب خلفيات Dark Academia جديدة يومياً تلقائياً (مع احتياطي محلي فوري بدون أعطال!).
- يشتغل على نفس حساب **`MAKE #2`** (`2/2` Active Scenarios، **`360` نقطة/شهر** فقط و **`0 MB` داتا**!).

## ⚡ خطوات التفعيل بالتنظيم (4 دقائق مرة واحدة):

| الخطوة | المكان | التنفيذ |
|---|---|---|
| **1** | **Pinterest Business** | افتح/أنشئ حساب Pinterest Business باسم **`Unsealed Archives Press`** + لوحة (`Board`) باسم **`Declassified History & Cold War Books`**. |
| **2** | **`MAKE #2` → `dw shirt pilot`** | افتح السيناريو الموجود أصلاً ← اضغط على **`Router`** ← أضف **الفرع رقم 3**: موديول **`Pinterest → Create a Pin`**.<br>• **الفلتر على الخط الواصل للفرع 3:** `media_type` **Equal to** `pinterest_whop`<br>• **Image Source:** `Image URL` ← `{{1.image_url}}`<br>• **Title:** `{{1.title}}`<br>• **Description:** `{{1.description}}`<br>• **Alt Text:** `{{1.alt_text}}`<br>• **Link:** `{{1.link}}`<br>• اضغط **`Save`** (يبقى الحساب `2/2` Active Scenarios!). |
| **3** | **GitHub (Public Repo)** | أنشئ مستودعاً جديداً **Public** باسم **`unsealed-pinterest-autopilot`** ← فكّ ضغط **`unsealed-pinterest-autopilot-V3-MEGA-STUDIO.zip`** ← **ادخل داخل المجلد** واسحب جميع الملفات ← **`Commit changes`**.<br>تأكّد من تفعيل **`Settings → Actions → General → Read and write permissions → Save`**. |
| **4** | **GitHub Secrets** | في **`Settings → Secrets and variables → Actions`** أضف:<br>• **`MAKE_DW_WEBHOOK_URL`**: نفس رابط Webhook الخاص بسيناريو `dw shirt pilot` في `MAKE #2`.<br>• **`PIXABAY_API_KEY`**: `58843199-65e397d63d8bd0fb2275214be` *(مجاني — لجلب خلفيات Dark Academia جديدة كل يوم!)*.<br>• *(اختياري لتنبيهات تيليغرام مجاناً)*: **`TELEGRAM_BOT_TOKEN`** و **`TELEGRAM_CHAT_ID`**. |
| **5** | **التشغيل الفوري** | ادخل تبويب **`Actions`** ← **`Run workflow`** وخلال 30 ثانية ينزل أول بوستر استوديو احترافي على Pinterest برابط Amazon KDP مباشرة! |
