"""Add line breaks before structural JSP/HTML tags without changing tag contents."""
import re
from pathlib import Path
root=Path(__file__).resolve().parents[1]/'src/main/webapp/WEB-INF/views'
tags=r'(?:/?(?:div|section|main|header|footer|form|label|table|thead|tbody|tr|th|td|nav|article|aside|h1|h2|p)|/?c:(?:choose|when|otherwise|if|forEach|url|param))\b'
for file in root.iterdir():
    if file.suffix not in ('.jsp','.jspf'):continue
    text=file.read_text(encoding='utf-8')
    text=re.sub(r'(?<=>)(?=<'+tags+')','\n',text)
    file.write_text(text,encoding='utf-8')
