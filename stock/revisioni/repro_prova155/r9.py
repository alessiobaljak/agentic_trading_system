import re
from lxml import html as L
for f in ("ncsr2024.htm","ncsrs2023.htm"):
    t=re.sub(r"\s+"," ",L.parse("/tmp/claude-0/s/783908924507/scratchpad/rev155/sec/"+f).getroot().text_content().replace("\xa0"," "))
    for p in ("hares outstanding, end","SHARE TRANSACTIONS","hares outstanding","5,109,","5,126,","NET ASSETS"):
        k=[m.start() for m in re.finditer(re.escape(p),t)]; print(f,p,len(k), "|", t[max(0,k[0]-150):k[0]+250] if k else "")
