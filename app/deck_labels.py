# SPDX-License-Identifier: LicenseRef-Cutglass-Careware-Source-Available-1.0
"""Color explicit deck references without changing text geometry."""
import re
REFERENCE=re.compile(r'\b(?:BOTH DECKS|DECKS?\s*1\s*[+/&]\s*2|D1\s*[+/&]\s*D?2|1\+2|DECK\s*[12]|D[12])\b',re.I)

def deck_spans(text,color,colors=None):
    if colors is None:return [(text,color)]
    spans=[];start=0
    for match in REFERENCE.finditer(text):
        if match.start()>start:spans.append((text[start:match.start()],color))
        label=match.group()
        if label.upper()=='BOTH DECKS':
            spans.extend(((label[:4],colors[0]),(label[4:5],color),(label[5:],colors[1])));start=match.end();continue
        numbers=list(re.finditer('[12]',label))
        if len(numbers)==1:spans.append((label,colors[int(numbers[0].group())-1]))
        else:
            # Keep the shared prefix neutral; give both deck numbers their ink.
            offset=0
            for number in numbers:
                left=number.start()-1 if number.start()>0 and label[number.start()-1].upper()=='D' else number.start()
                if left>offset:spans.append((label[offset:left],color))
                spans.append((label[left:number.end()],colors[int(number.group())-1]));offset=number.end()
            if offset<len(label):spans.append((label[offset:],color))
        start=match.end()
    if start<len(text):spans.append((text[start:],color))
    return spans
