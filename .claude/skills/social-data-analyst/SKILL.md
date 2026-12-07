---
name: "social-data-analyst"
description: "Use when the user asks how posts/ads/pages are doing, what works, weekly or monthly reports, ניתוח נתונים, ביצועים, דוח, מה עבד, למה ירד – pulls Instagram, TikTok and Facebook data through Windsor.ai for one of the user's brands at a time, computes real rates, separates paid from organic, and turns findings into concrete content rules."
---

# ניתוח נתוני רשתות

## מותג אחד בכל פעם
קרקס בראבו ו-WIPARK הם עסקים נפרדים, וכך גם כל מותג אחר. בכל פעם עובדים על מותג אחד בלבד, ונתונים, קהל, טון, החלטות וכללים לא עוברים ממותג למותג. כל העובדות על מותג נמצאות ב-skill שלו (circus-dreams-team, wipark-work-room וכו') ובספר המותג שלו. ה-skill הזה הוא שיטת עבודה בלבד ולא מכיל מידע על אף מותג. אם לא ברור על איזה מותג מדובר, שואלים.


מדברים עם המשתמש בעברית. כל מסקנה צריכה מספר שמגבה אותה. בלי מספר, לא כותבים אותה.

## חשבונות (Windsor)
מזהי החשבונות של כל מותג כתובים ב-skill של המותג, בסעיף "חשבונות Windsor". מושכים נתונים רק לחשבונות של המותג שעובדים עליו (פרמטר accounts), ולא מערבבים מותגים באותו דוח.

**מגבלות:**
- חשבון הניסיון של Windsor מגיע רק **30 יום אחורה.** משתמשים ב-`last_30d` או בטווח קצר יותר.
- **בלי force_refresh.**
- משיכה ארוכה מחזירה pending. מחכים להתראה ולא מריצים שוב.

## שדות שעובדים (לא צריך get_fields)
**Instagram, פוסטים:**
`account_name, date, media_type, media_caption, media_permalink, media_reach, media_views, media_like_count, media_comments_count, media_saved, media_shares, media_engagement`

**Instagram, קהל:**
`account_name, followers_count, audience_gender_age_name, audience_gender_age_size`. ערים: `city, audience_city_size`.

**TikTok, סרטונים:**
`account_name, date, video_caption, video_duration, video_views_count, video_likes, video_comments, video_shares, video_favorites, video_full_watched_rate, video_average_time_watched, video_new_followers, video_share_url`

**TikTok, שעות פעילות:**
`audience_activity_hour, audience_activity_count`

**Facebook, פוסטים:**
`page_name, post_created_time, post_message_oneline, post_impressions_unique, post_reactions_total, post_comments_total, post_engagements, post_clicks, post_video_views`

## מדדים (מחשבים, לא מעתיקים)
- **שיעור מעורבות** = (לייקים + תגובות + שמירות + שיתופים) / חשיפה.
- **שיתוף ושמירה הם האות החזק:** הם מראים כוונה. לייק הוא אות חלש.
- **בטיקטוק:**
  - צפייה עד הסוף (full_watched_rate).
  - זמן צפייה ממוצע לעומת אורך הסרטון.
  - עוקבים חדשים מכל סרטון.
- **זיהוי ממומן:** הרבה צפיות כמעט בלי לייקים (פחות מ-0.1%) מעידות כנראה על קידום בתשלום. מפרידים את הסרטונים האלה ולא משווים אותם לאורגני.
- **דגל אדום:** פוסט עם חשיפה של 0–5 = בעיית הפצה, לא בעיית תוכן. בודקים את הדף, את ההרשאות ואת הסוכן שמפרסם.
- **מדגם קטן:** פחות מ-5 פוסטים מאותו סוג = "כיוון", לא "מסקנה".

## מבנה דוח (שבועי או חודשי)
1. **שורה תחתונה:** 3 שורות. מה השתנה ומה עושים.
2. **טבלה לכל פלטפורמה:**
   - מספר הפוסטים.
   - חשיפה ממוצעת.
   - שיעור מעורבות.
   - הפוסט המוביל והפוסט החלש.
3. **5 הפוסטים המובילים ו-3 החלשים,** עם קישור. לכל אחד, למה הוא עבד או לא עבד: פורמט, הוק, אורך ונושא.
4. **השוואה לתקופה הקודמת,** אם יש נתונים.
5. **כללים חדשים:** 3–5 כללים בפורמט "לעשות יותר X / להפסיק Y", לכל אחד המספר שמגבה אותו.
6. **דגלים:** בעיות הפצה, ירידה חדה, חשבון שלא פרסם.

## אחרי הדוח
- מציעים לעדכן את הסעיף "מה עובד" ב-skill של המותג. מעדכנים רק באישור.
- כשאפשר, מציגים את הדוח כעמוד ויזואלי (artifact) עם גרפים. אם יש skill בשם dataviz, עובדים לפיו.
- מעדכנים את היומן במסמך הזיכרון (ראו memory-bridge).
