import os
import json
import re
import glob

def clean_spans():
    pattern = re.compile(r'\[span_\d+\]\((?:start|end)_span\)')

    for filepath in glob.glob('*'):
        if not os.path.isfile(filepath):
            continue
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                content = f.read()
        except (UnicodeDecodeError, PermissionError):
            continue
        cleaned = pattern.sub('', content)
        if cleaned != content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(cleaned)
            print(f'✓ تم تنظيف: {filepath}')

def update_html():
    data = {}
    
    for item in os.listdir('.'):
        if os.path.isdir(item) and not item.startswith('.'):
            quizzes = [f.replace('.json', '') for f in os.listdir(item) if f.endswith('.json')]
            quizzes.sort()
            # إضافة المجلد حتى لو كان فارغاً (ستكون قيمته مصفوفة فارغة [])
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
