#!/bin/bash
set -euo pipefail

PDF_FILE="${1:-egypt_law.pdf}"
TXT_FILE="egypt_law.txt"
DB_FILE="egyptlaw.db"

echo "=============================================================="
echo "Egyptian Law DB Builder (with Penal Code Articles)"
echo "=============================================================="
echo "PDF Input: $PDF_FILE"
echo "TXT Output: $TXT_FILE"
echo "DB Output:  $DB_FILE"
echo

# -------------------------------------------------------------
# 1) Select Python version
# -------------------------------------------------------------
if command -v python3.11 >/dev/null 2>&1 ; then
    PY="python3.11"
elif command -v python3.10 >/dev/null 2>&1 ; then
    PY="python3.10"
elif command -v python3.9 >/dev/null 2>&1 ; then
    PY="python3.9"
elif command -v python3.8 >/dev/null 2>&1 ; then
    PY="python3.8"
elif command -v python3.7 >/dev/null 2>&1 ; then
    PY="python3.7"
elif command -v python3.6 >/dev/null 2>&1 ; then
    PY="python3.6"
else
    PY="python3"
fi

echo "[Python] Using: $PY"
$PY --version
echo

# -------------------------------------------------------------
# 2) Install pypdf
# -------------------------------------------------------------
echo "=============================================================="
echo "[1] Installing pypdf"
echo "=============================================================="
$PY -m pip install --quiet pypdf || pip3 install --quiet pypdf || pip install --quiet pypdf
echo "[OK] pypdf ready"
echo

# -------------------------------------------------------------
# 3) Extract text from PDF
# -------------------------------------------------------------
echo "=============================================================="
echo "[2] Extracting text from PDF → $TXT_FILE"
echo "=============================================================="

$PY - "$PDF_FILE" "$TXT_FILE" <<'PYCODE'
from pypdf import PdfReader
import sys

pdf, txt = sys.argv[1], sys.argv[2]

print("[INFO] Opening PDF:", pdf)
reader = PdfReader(pdf)

content = []
for i, page in enumerate(reader.pages):
    try:
        t = page.extract_text() or ""
        content.append(t)
        print(f"[OK] Page {i+1} extracted ({len(t)} chars)")
    except Exception as e:
        print(f"[WARN] Failed to extract page {i+1}:", e)
        content.append("")

full = "\n".join(content)
open(txt, "w", encoding="utf-8").write(full)

print("[OK] Saved:", txt)
PYCODE
echo

# -------------------------------------------------------------
# 4) Add Egyptian Penal Code Murder Articles (230-251)
# -------------------------------------------------------------
echo "=============================================================="
echo "[3] Adding Egyptian Penal Code Articles (Murder - 230-251)"
echo "=============================================================="

cat >> "$TXT_FILE" <<'PENAL_ARTICLES'


END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR END_OF_CIVIL_CODE_SEPARATOR

قانون العقوبات المصري - الجرائم ضد الأشخاص - جرائم القتل والإصابة قانون العقوبات المصري - الجرائم ضد الأشخاص - جرائم القتل والإصابة قانون العقوبات المصري - الجرائم ضد الأشخاص - جرائم القتل والإصابة قانون العقوبات المصري - الجرائم ضد الأشخاص

مادة 230 من قانون العقوبات المصري - القتل العمد مع سبق الإصرار:
كل من قتل نفساً عمداً مع سبق الإصرار على ذلك أو الترصد يعاقب بالإعدام. جريمة القتل العمد. عقوبة القتل. قتل شخص.

مادة 231:
سبق الإصرار هو القصد المصمم عليه قبل الفعل لارتكاب جنحة أو جناية يكون غرض المصر منها إيذاء شخص معين أو أي شخص غير معين وجده أو صادفه سواء كان ذلك القصد معلقاً على حدوث أمر أو موقوفاً على شرط.

مادة 232:
الترصد هو تربص الإنسان لشخص في جهة أو جهات كثيرة مدة من الزمن طويلة كانت أو قصيرة ليتوصل إلى قتل ذلك الشخص أو إلى إيذائه بالضرب ونحوه.

مادة 233:
من قتل أحداً عمداً بجواهر يتسبب عنها الموت عاجلاً أو آجلاً يعد قاتلاً بالسم أياً كانت كيفية استعمال تلك الجواهر ويعاقب بالإعدام.

مادة 234:
كل من قتل أحداً عمداً بأن أعطاه جواهر يتسبب عنها الموت عاجلاً أو آجلاً يعد قاتلاً بالسم ويعاقب بالإعدام.

مادة 235:
القتل الذي يرتكب مع سبق الإصرار أو الترصد أو بالسم أو مع سائر جنايات أخرى أو بغرض تحضير أو تسهيل أو تنفيذ جناية أو جنحة أو تسهيل فرار المحرضين على تلك الجناية أو الجنحة أو فاعليها أو شركائهم أو للحيلولة بينهم وبين العقوبة يعاقب فاعله بالإعدام.

مادة 236:
الأب والأم وإن علوا ومن لهم سلطة من الأصول على من قتلوه من الأحفاد والأطفال يعاقبون بالإعدام.

مادة 237 من قانون العقوبات المصري - القتل العمد بدون سبق إصرار:
كل من قتل نفساً عمداً من غير سبق إصرار ولا ترصد يعاقب بالأشغال الشاقة المؤبدة أو المؤقتة. جريمة القتل. عقوبة القتل. قتل شخص.

مادة 238 من قانون العقوبات المصري - القتل الخطأ:
من تسبب من غير قصد في قتل شخص آخر بأن كان ذلك ناشئاً عن إهماله أو رعونته أو عدم احترازه أو عدم مراعاته للقوانين والقرارات واللوائح والأنظمة يعاقب بالحبس مدة لا تقل عن ستة أشهر وبغرامة لا تجاوز مائتي جنيه أو بإحدى هاتين العقوبتين. جريمة القتل الخطأ. القتل غير العمد.

مادة 239:
من تسبب خطأ في موت شخص بأن كان ذلك ناشئاً عن إهماله أو رعونته أو عدم احترازه أو عدم مراعاته للقوانين والقرارات واللوائح والأنظمة يعاقب بالحبس مدة لا تقل عن ثلاثة أشهر وفي حالة تعدد المصابين نتيجة فعل واحد يجب ألا تقل العقوبة عن سنة.

مادة 240:
كل من طلب من آخر أن يقتله جدياً وملحاً وكان طلبه خطياً أو شفاهة على سبيل الاستعطاف فقتله فعلاً يعاقب بالحبس.

مادة 241:
من ساعد آخر بأية طريقة على الانتحار فيما إذا تم الانتحار يعاقب بالسجن. وإن لم يتم الانتحار يعاقب بالحبس مدة لا تزيد على سنة.

مادة 242:
كل امرأة أجهضت نفسها عمداً بأية وسيلة كانت أو مكنت غيرها من ذلك برضاها يعاقب عليها بالحبس.

مادة 243:
كل من أسقط عمداً امرأة حبلى بضرب أو نحوه من أنواع الإيذاء يعاقب بالحبس. فإذا أفضى الإسقاط أو الوسيلة التي استعملت في ذلك إلى موت المرأة يعاقب الفاعل بالأشغال الشاقة المؤقتة.

مادة 244:
كل من أسقط عمداً امرأة حبلى بإعطائها أدوية أو باستعمال وسائل مؤدية إلى ذلك أو بدلالتها عليها سواء كان برضائها أم لا يعاقب بالحبس.

مادة 245:
إذا كان من أجهض امرأة حاملاً طبيباً أو جراحاً أو صيدلياً أو قابلة يحكم عليه بالسجن.

مادة 246:
من اعتدى على آخر ضرباً أو جرحاً فإذا نشأ عن الضرب أو الجرح جراحات أو مرض أفضى إلى الموت يعاقب بالسجن المشدد أو السجن من ثلاث سنين إلى سبع سنين.

مادة 247:
من فاجأ زوجته متلبسة بالزنا وقتلها في الحال هي ومن يزني بها يعاقب بالحبس بدلاً من العقوبات المقررة في المواد 234 و 236 و 237. وتطبق أحكام الفقرة السابقة على من فاجأ زوجه متلبساً بالزنا.

مادة 248:
من قتل أحداً من أصوله يعاقب بالإعدام.

مادة 249:
من قتل أحداً نفساً عمداً يعاقب بالإعدام في الأحوال المنصوص عليها في المادة 230 والمادة 234 والمادة 248 وفي الأحوال الأخرى يعاقب بالأشغال الشاقة المؤبدة أو المؤقتة.

مادة 250:
كل من أحدث بغيره جرحاً أو ضرباً نشأ عنه عاهة مستديمة يستحيل برؤها كقطع عضو أو بتره أو فقد منفعته أو تعطيل إحدى الحواس عن العمل كلياً يعاقب بالحبس مدة لا تقل عن سنة ولا تزيد على خمس سنوات. فإذا كان ذلك بطريق الضرب أو الجرح بأداة أو آلة يعاقب بالأشغال الشاقة من ثلاث سنين إلى خمس.

مادة 251:
كل من أحدث بغيره عمداً جرحاً أو ضرباً نشأ عنه قطع أو انفصال عضو أو تعطيل منفعته أو تعطيل أحد الحواس عن العمل أو تسبب عن ذلك تشويه جسيم أو عاهة مستديمة يعاقب بالسجن المشدد أو السجن من ثلاث سنين إلى خمس سنين.

PENAL_ARTICLES

echo "[OK] Added Penal Code murder articles (230-251)"
echo

# -------------------------------------------------------------
# 5) Build SQLite DB
# -------------------------------------------------------------
echo "=============================================================="
echo "[4] Building SQLite DB → $DB_FILE"
echo "=============================================================="

rm -f "$DB_FILE"
sqlite3 "$DB_FILE" <<SQL
CREATE TABLE law (
    id INTEGER PRIMARY KEY,
    chunk TEXT NOT NULL,
    embedding BLOB NOT NULL
);
SQL

echo "[OK] DB created"
echo

# -------------------------------------------------------------
# 6) Generate embeddings
# -------------------------------------------------------------
echo "=============================================================="
echo "[5] Generating embeddings (via Ollama)"
echo "=============================================================="

$PY - "$TXT_FILE" "$DB_FILE" <<'PYCODE'
import sys, sqlite3, pickle, json, urllib.request, time

txt_file, db_file = sys.argv[1], sys.argv[2]

# -------------------------
# Embedding function (with retry)
# -------------------------
def embed(text, retries=3, delay=2):
    url = "http://localhost:11434/api/embeddings"
    payload = {"model": "nomic-embed-text", "prompt": text}
    data = json.dumps(payload).encode()

    for attempt in range(1, retries+1):
        try:
            req = urllib.request.Request(url, data=data, headers={"Content-Type": "application/json"})
            resp = urllib.request.urlopen(req, timeout=20)
            body = json.loads(resp.read().decode())
            if "embedding" in body:
                return body["embedding"]
            raise ValueError("Missing 'embedding' key")
        except Exception as e:
            print(f"[ERROR] Embedding failed (attempt {attempt}/{retries}):", e)
            if attempt < retries:
                time.sleep(delay)
            else:
                raise

# -------------------------
# Chunking
# -------------------------
words = open(txt_file, encoding="utf-8").read().split()

CHUNK = 100   # Reduced to prevent Ollama overload
print("[INFO] Chunk size:", CHUNK)

chunks = [" ".join(words[i:i+CHUNK]) for i in range(0, len(words), CHUNK)]
print("[INFO] Total chunks:", len(chunks))

# -------------------------
# Process & store
# -------------------------
conn = sqlite3.connect(db_file)

for i, chunk in enumerate(chunks):
    print(f"[{i+1}/{len(chunks)}] Embedding chunk...")
    emb = embed(chunk)
    conn.execute("INSERT INTO law (chunk, embedding) VALUES (?, ?)", (chunk, pickle.dumps(emb)))
    # Small delay to prevent overwhelming Ollama
    if (i + 1) % 50 == 0:
        time.sleep(1)

conn.commit()
conn.close()
print("[OK] All chunks embedded and stored.")
PYCODE

echo
echo "=============================================================="
echo "DONE! Egyptian Law DB ready with Penal Code Articles 230-251"
echo "=============================================================="
echo "Location: $DB_FILE"
echo "Next: Move $DB_FILE to egyptlaw_rag_mcp/db/"
echo "=============================================================="
