import os
import json
import re

EXCLUDED_DIRS = {".git", ".github", "__pycache__", "node_modules", ".vscode", ".idea"}


def clean_spans(base_dir):
    pattern = re.compile(r"\[span_\d+\]\((?:start|end)_span\)")

    for root, dirs, files in os.walk(base_dir):
        dirs[:] = [d for d in dirs if not d.startswith(".") and d not in EXCLUDED_DIRS]
        for filename in files:
            if not filename.endswith(".json"):
                continue
            filepath = os.path.join(root, filename)
            try:
                with open(filepath, "r", encoding="utf-8") as f:
                    content = f.read()
            except (UnicodeDecodeError, PermissionError, OSError):
                continue

            cleaned = pattern.sub("", content)
            if cleaned != content:
                with open(filepath, "w", encoding="utf-8") as f:
                    f.write(cleaned)
                rel_path = os.path.relpath(filepath, base_dir)
                print(f"✓ تم تنظيف: {rel_path}")


def update_html(base_dir):
    data = {}

    for item in sorted(os.listdir(base_dir)):
        item_path = os.path.join(base_dir, item)
        if os.path.isdir(item_path) and not item.startswith(".") and item not in EXCLUDED_DIRS:
            quizzes = [
                os.path.splitext(f)[0]
                for f in os.listdir(item_path)
                if f.endswith(".json") and os.path.isfile(os.path.join(item_path, f))
            ]
            quizzes.sort()
            # إضافة المجلد حتى لو كان فارغاً (ستكون قيمته مصفوفة فارغة [])
            data[item] = quizzes

    html_file = os.path.join(base_dir, "index.html")
    if not os.path.exists(html_file):
        print(f"Error: {html_file} not found.")
        return

    with open(html_file, "r", encoding="utf-8") as f:
        html_content = f.read()

    # منع كسر وسم </script> في حال وجود </ داخل أسماء الملفات أو المجلدات
    json_str = json.dumps(data, ensure_ascii=False).replace("</", r"<\/")

    pattern = re.compile(r"(const\s+siteData\s*=\s*).*?(;\s*//\s*END_DATA)", re.DOTALL)
    new_html, count = pattern.subn(
        lambda m: m.group(1) + json_str + m.group(2),
        html_content,
        count=1,
    )

    if count == 0:
        print("Error: Could not find 'const siteData = ...; // END_DATA' in index.html.")
        return

    with open(html_file, "w", encoding="utf-8") as f:
        f.write(new_html)

    print(f"HTML updated successfully ({len(data)} subjects).")


if __name__ == "__main__":
    base_dir = os.path.dirname(os.path.abspath(__file__))
    clean_spans(base_dir)
    update_html(base_dir)
