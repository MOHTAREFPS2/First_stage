import os
import json
import re
import glob

def clean_spans():
    # نمط شامل يمسح أي نص يبدأ بـ [span_ وينتهي بأي أقواس
    pattern_md = re.compile(r'\[span_\d+\]\([^)]+\)')
    # نمط يمسح مصادر الـ cite إذا تم نسخها بالخطأ
    pattern_cite = re.compile(r'\')
    # مسح وسوم الـ html المباشرة
    pattern_html_open = re.compile(r'<span[^>]*>', re.IGNORECASE)
    pattern_html_close = re.compile(r'</span>', re.IGNORECASE)
    
    # البحث في جميع الملفات التي تنتهي بـ json في كل المجلدات
    for filepath in glob.glob('**/*.json', recursive=True):
        if not os.path.isfile(filepath):
            continue
            
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
            
        # تطبيق عمليات التنظيف الكاسحة
        cleaned = pattern_md.sub('', content)
        cleaned = pattern_cite.sub('', cleaned)
        cleaned = pattern_html_open.sub('', cleaned)
        cleaned = pattern_html_close.sub('', cleaned)
        
        # حفظ الملف في حال تم تنظيفه فعلاً
        if cleaned != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(cleaned)
            print(f'✓ تم التنظيف الشامل بنجاح لملف: {filepath}')

def update_html():
    data = {}
    
    for item in os.listdir('.'):
        if os.path.isdir(item) and not item.startswith('.'):
            quizzes = [f.replace('.json', '') for f in os.listdir(item) if f.endswith('.json')]
            if quizzes:
                quizzes.sort()
                data[item] = quizzes

    html_file = 'index.html'
    if not os.path.exists(html_file):
        print(f"Error: {html_file} not found.")
        return

    with open(html_file, 'r', encoding='utf-8') as f:
        html_content = f.read()

    json_str = json.dumps(data, ensure_ascii=False)
    
    pattern = r"(const siteData = ).*?(; // END_DATA)"
    new_html = re.sub(pattern, r"\1" + json_str + r"\2", html_content, flags=re.DOTALL)

    with open(html_file, 'w', encoding='utf-8') as f:
        f.write(new_html)
    
    print("HTML updated successfully with new JSON files.")

if __name__ == "__main__":
    clean_spans()
    update_html()
    
