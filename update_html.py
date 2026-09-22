import os
import json
import re
import glob

def clean_spans():
    # يبحث عن صيغة الوسوم المحددة
    pattern = re.compile(r'\[span_\d+\]\((?:start|end)_span\)')
    
    # البحث في جميع الملفات والمجلدات الفرعية
    for filepath in glob.glob('**/*', recursive=True):
        if not os.path.isfile(filepath):
            continue
            
        # تخطي مجلدات النظام المخفية مثل .git لتسريع العملية
        if '.git' in filepath:
            continue
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
            
        cleaned = pattern.sub('', content)
        
        # إذا تم العثور على وسوم وتم تنظيفها، احفظ الملف
        if cleaned != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(cleaned)
            print(f'✓ تم تنظيف: {filepath}')

def update_html():
    data = {}
    
    # مسح المجلدات في المسار الرئيسي
    for item in os.listdir('.'):
        # استثناء الملفات المخفية ومجلدات النظام
        if os.path.isdir(item) and not item.startswith('.'):
            # البحث عن ملفات JSON داخل المجلد
            quizzes = [f.replace('.json', '') for f in os.listdir(item) if f.endswith('.json')]
            if quizzes:
                # ترتيب القائمة أبجدياً لضمان تنظيمها
                quizzes.sort()
                data[item] = quizzes

    # قراءة ملف HTML
    html_file = 'index.html'
    if not os.path.exists(html_file):
        print(f"Error: {html_file} not found.")
        return

    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    # تحويل البيانات إلى نص JSON
    json_str = json.dumps(data, ensure_ascii=False)
    
    # استخدام Regex للبحث عن مكان الحقن وتغييره فقط
    pattern = r"(const siteData = ).*?(; // END_DATA)"
    new_html = re.sub(pattern, r"\1" + json_str + r"\2", html_content, flags=re.DOTALL)

    # حفظ التعديل
    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(new_html)
    
    print("HTML updated successfully with new JSON files.")

if __name__ == "__main__":
    # تشغيل عملية التنظيف أولاً
    clean_spans()
    # ثم تشغيل عملية تحديث الموقع
    update_html()
