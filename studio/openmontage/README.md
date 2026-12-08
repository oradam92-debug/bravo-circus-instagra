# OpenMontage + מפתחות API – איך זה עובד (9.12)

**הרעיון:** המפתחות נשמרים כסודות ב-GitHub (לא בצ'אט, לא בקבצים). הצוות כותב "עבודה" (קובץ YAML ב-studio/openmontage/jobs/) ומפעיל את ה-workflow "OpenMontage job". GitHub מריץ את OpenMontage עם המפתחות, והתוצר נשמר ב-media/incoming (commit "incoming: OpenMontage …"). אף אחד מהסוכנים לא רואה את המפתחות.

## שתי שכבות הגנה על כסף
1. **תקרה כללית** – משתנה המאגר `OPENMONTAGE_MAX_USD` (ברירת מחדל 0 = אסור שום דבר בתשלום). רק ישראל קובע אותו.
2. **אישור לכל עבודה** – עבודה בתשלום חייבת `max_usd` ו-`approved_by` עם האישור של ישראל. אם ההערכה של OpenMontage גבוהה מ-max_usd – העבודה נחסמת לפני שמשהו נשלח לספק. בנוסף OpenMontage עצמו רץ במצב cap עם אותה תקרה.

## מה ישראל עושה (פעם אחת)
1. פותחים חשבון אצל הספק שרוצים ויוצרים מפתח API (למשל ElevenLabs / OpenAI / Runway / Google AI Studio / Pexels).
2. github.com/oradam92-debug/bravo-circus-instagra → Settings → Secrets and variables → Actions:
   - **Secrets** → New repository secret – בשם המדויק: `ELEVENLABS_API_KEY`, `OPENAI_API_KEY`, `GOOGLE_API_KEY`, `RUNWAY_API_KEY`, `PIKA_API_KEY`, `LTX_API_KEY`, `FAL_KEY`, `REPLICATE_API_TOKEN`, `MINIMAX_API_KEY`, `SUNO_API_KEY`, `HEYGEN_API_KEY`, `IDEOGRAM_API_KEY`, `BFL_API_KEY`, `CARTESIA_API_KEY`, `AZURE_SPEECH_KEY`+`AZURE_SPEECH_REGION`, `KLING_API_KEY`, `PEXELS_API_KEY`, `PIXABAY_API_KEY`, `UNSPLASH_ACCESS_KEY`, `HF_TOKEN` – רק את מה שרוצים.
   - **Variables** → New repository variable → `OPENMONTAGE_MAX_USD` = התקרה בדולרים (למשל 20). בלי זה – רק כלים חינמיים.
3. זהו. אחרי זה הצוות יכול להשתמש בספקים האלה – כל עבודה בתשלום עדיין מגיעה לישראל לאישור קודם.

## לצוות
- כלים וקלטים: `AGENT_GUIDE.md` של OpenMontage + `registry.provider_menu()`.
- דוגמה חינמית: `jobs/example-free-trim.yaml`. הפעלה: `gh api -X POST repos/oradam92-debug/bravo-circus-instagra/actions/workflows/openmontage.yml/dispatches -f ref=main -f inputs[job]=studio/openmontage/jobs/<file>.yaml` (להוסיף `-F inputs[needs_remotion]=true` לכלים של Remotion).
- התוצאה נכתבת ל-`jobs/<file>.result.json` (סטטוס, עלות משוערת, קבצים).
- כל תוצר → creative-qa → אישור ישראל → תור. תוכן AI מסומן בכיתוב/בהגדרת הפלטפורמה.
