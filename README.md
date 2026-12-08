# EWPMS — Executive Water Projects Management System

منظومة متابعة وإدارة مشروعات مياه الشرب والصرف الصحي، لدعم الجهاز التنفيذي بمحافظة الفيوم وقابلية التوسع لفروع الهيئة القومية.

## التقنية
- Backend: Python 3.13، FastAPI، SQLAlchemy، PostgreSQL.
- Frontend: React وVite.
- Authentication: Argon2، JWT قصير العمر، refresh token دوّار، CSRF، جلسات قابلة للإلغاء وسجل تدقيق.

## التشغيل المحلي
1. انسخ `.env.example` إلى `.env`.
2. استبدل قيم `POSTGRES_PASSWORD` و`SECRET_KEY` بقيم عشوائية قوية وفريدة.
3. للاختبار المحلي عبر HTTP فقط، اجعل `COOKIE_SECURE=false`، واضبط `ALLOWED_ORIGINS=http://localhost:5173`.
4. شغّل `docker compose up --build`.
5. الواجهة: `http://localhost:5173`، وواجهة API: `http://localhost:8000`، والتوثيق: `http://localhost:8000/docs`.

لإنشاء حساب رئيس الجهاز لأول مرة، عيّن `BOOTSTRAP_ADMIN_EMAIL` و`BOOTSTRAP_ADMIN_PASSWORD` قبل أول تشغيل. احذفهما بعد إنشاء الحساب، ولا تستخدم كلمة المرور الابتدائية مرة أخرى.

## إدارة المستخدمين
بعد تسجيل الدخول بحساب رئيس الجهاز، تتيح واجهة API:
- `GET /api/users` لعرض المستخدمين.
- `POST /api/users` لإنشاء مستخدم بدور من الأدوار الخمسة.
- `PATCH /api/users/{id}` لتعديل الدور أو الاسم أو حالة الحساب.
تغيير الدور أو تعطيل الحساب يلغي جلساته النشطة.

## الأدوار
رئيس الجهاز، مدير إدارة، مهندس متابعة، شركة منفذة، استشاري. مصفوفة الصلاحيات الأولية موجودة في `backend/app/permissions.py`. يلزم تطبيق صلاحيات مستوى السجل على وحدات المشروعات قبل الإنتاج.

## التوثيق الأمني
راجع [Authentication & Authorization](docs/AUTHENTICATION_AND_AUTHORIZATION.md).

## ملاحظات قبل الإنتاج
النسخة الحالية أساس أولي للمصادقة وإدارة المستخدمين وليست منظومة مكتملة للإنتاج. يلزم استكمال migrations باستخدام Alembic، وتحديد معدل محاولات الدخول، واختبارات تكامل PostgreSQL، واكتشاف إعادة استخدام refresh token، وMFA للحسابات ذات الصلاحيات العليا، وتطبيق صلاحيات مستوى السجل على جميع وحدات المشروعات. يجب تشغيل النظام خلف HTTPS مع `COOKIE_SECURE=true` وعدم رفع ملف `.env` إلى Git.
