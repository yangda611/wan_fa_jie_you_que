import json, re

filepath = r'C:\Users\Administrator\Desktop\小说\万法皆有缺\.webnovel\tmp\review_results_49.json'

with open(filepath, 'r', encoding='utf-8') as f:
    content = f.read()

# Fix: replace ASCII double quotes used as Chinese quotation marks inside JSON values
# We need to detect "..." pairs that appear within Chinese text contexts
# Pattern: inside a JSON string value, replace paired ASCII " with curly quotes

# Strategy: parse the file line by line, detect lines where we have value strings
# with embedded ASCII double quotes, and replace them with curly quotes

# More robust approach: replace specific patterns where ASCII " is clearly
# a Chinese quotation mark (preceded/followed by Chinese characters)

# Opening quote patterns (after Chinese punctuation or em-dash)
open_patterns = [
    (r'(——)"', r'\1“'),  # ——" -> ——“
    (r'(：)"', r'\1“'),        # ：" -> ：“
    (r'(，)"', r'\1“'),        # ，" -> ，“
    (r'(。)"', r'\1“'),        # 。" -> 。“
    (r'(；)"', r'\1“'),        # ；" -> ；“
]

# Closing quote patterns (before Chinese punctuation)
close_patterns = [
    (r'"(。)', r'”\1'),         # "。 -> ”。
    (r'"(，)', r'”\1'),         # "， -> ”，
    (r'"(；)', r'”\1'),         # "； -> ”；
    (r'"(）)', r'”\1'),         # "）-> ”）
    (r'"(—)', r'”\1'),         # "— -> ”—
    (r'"——', r'”——'),  # "—— -> ”——
]

for pattern, replacement in open_patterns:
    content = re.sub(pattern, replacement, content)

for pattern, replacement in close_patterns:
    content = re.sub(pattern, replacement, content)

# Also handle: quotation that ends at end of string value (before ",)
# Pattern: Chinese_char"", -> Chinese_char”",
content = re.sub(r'([一-鿿])""', r'\1”"', content)

# Handle: 完全重复——"肩背 => the " after —— should be opening curly quote
# After our regex: ——“肩背挺直。匠人袖收口贴腕。”在两处
# That should be correct now.

try:
    data = json.loads(content)
    print('JSON valid!')
    with open(filepath, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print('Saved.')
except json.JSONDecodeError as e:
    print(f'Still invalid: {e}')
    lines = content.split('\n')
    if hasattr(e, 'lineno') and e.lineno:
        lo = e.lineno - 1
        for i in range(max(0, lo-2), min(len(lines), lo+2)):
            print(f'Line {i+1}: {repr(lines[i][:200])}')
