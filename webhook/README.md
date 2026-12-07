# מענה מיידי + תגובות בטיקטוק – מה ישראל צריך להפעיל (7.12)

הקוד מוכן במאגר. כל השלבים כאן הם הרשאות וסיסמאות – רק ישראל מכניס אותן, באתרים עצמם. אף טוקן לא נשלח בצ'אט.

## 3. מענה מיידי (במקום כל 15 דקות → תוך דקה)
1. **Cloudflare** (חינם): dash.cloudflare.com → Workers → Create → מדביקים את `webhook/worker.js` → Deploy. מקבלים כתובת כמו `https://bravo-meta-webhook.<שם>.workers.dev`.
2. ב-Worker → Settings → Variables:
   - `GITHUB_REPO` = `oradam92-debug/bravo-circus-instagra`
   - Secret `META_APP_SECRET` = ה-App Secret מהאפליקציה ב-developers.facebook.com (App settings → Basic)
   - Secret `META_VERIFY_TOKEN` = מילה סודית שתבחר (אותה מילה בשלב 3)
   - Secret `GITHUB_TOKEN` = טוקן GitHub חדש (fine-grained, רק למאגר הזה, הרשאת Contents: Read and write)
3. **Meta App Dashboard** → Webhooks:
   - Instagram: Callback URL = כתובת ה-Worker, Verify token = המילה מסעיף 2 → Verify → Subscribe ל-`comments`, `messages`, `mentions`.
   - Page: אותה כתובת → Subscribe ל-`feed`, `messages`.
   - ⚠️ לפי Meta, Webhook של תגובות דורש **Advanced Access** ל-comments ו-**אימות עסק (Business Verification)**. אם עוד אין – מגישים בקשה באותו מסך.
4. באפליקציית אינסטגרם: הגדרות → הודעות ותשובות לסיפורים → כלים מחוברים → **לאפשר גישה להודעות** (בלי זה Meta לא שולחת אירועי הודעות).
5. בודקים: מגיבים בעצמך על פוסט – תוך דקה–שתיים אמורה להגיע תשובה + הודעה פרטית.
גיבוי: גם אם ה-Worker נופל, הסבב הרגיל כל 15 דקות ממשיך לעבוד.

## 4. תגובות בטיקטוק (תשובה ציבורית – טיקטוק לא מאפשר הודעה פרטית למגיב)
1. business-api.tiktok.com → Developer portal → יוצרים אפליקציה עם **TikTok Accounts API** (הרשאות: comment.list, comment.list.manage, video.list). טיקטוק מאשרת תוך כמה ימים.
2. מאשרים את @circusbravo באפליקציה ומקבלים access token ו-business_id.
3. ב-GitHub: Settings → Secrets and variables → Actions → New secret:
   `TIKTOK_BUSINESS_TOKEN`, `TIKTOK_BUSINESS_ID`.
4. מהסבב הבא – כל תגובה בטיקטוק מקבלת תשובה, ולמתעניינים בכרטיסים: "הקישור בביו".
אם הטוקן שטיקטוק נותנת מתחדש כל 24 שעות – תגיד לי ונוסיף חידוש אוטומטי.
