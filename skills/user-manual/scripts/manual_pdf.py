#!/usr/bin/env python3
# SPDX-License-Identifier: MIT
"""Build a searchable manual PDF from Markdown and an authoritative appendix."""
import argparse
from html import escape
from pathlib import Path

from markdown_it import MarkdownIt
import reportlab
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, PageTemplate, Paragraph, Spacer,
                               PageBreak, Image, LongTable, TableStyle, KeepTogether)
from reportlab.platypus.tableofcontents import TableOfContents


def fonts():
    root=Path(reportlab.__file__).parent/'fonts'
    for name,file in (('Manual','Vera.ttf'),('ManualBold','VeraBd.ttf'),('ManualItalic','VeraIt.ttf')):
        pdfmetrics.registerFont(TTFont(name,str(root/file)))
    pdfmetrics.registerFontFamily('Manual',normal='Manual',bold='ManualBold',italic='ManualItalic',boldItalic='ManualBold')


def markdown(path):
    # Vera is redistributable and bundled with ReportLab. Spell the two absent
    # reference symbols out rather than silently printing missing-glyph boxes.
    text=path.read_text().replace('⅓',' 1/3').replace('→','->')
    supported=pdfmetrics.getFont('Manual').face.charToGlyph
    missing=sorted({c for c in text if not c.isspace() and ord(c) not in supported})
    if missing:raise ValueError('Choose a font or explicit text equivalent for: '+repr(missing))
    return text


def inline(token):
    result=[]
    for item in token.children or ():
        if item.type=='text':result.append(escape(item.content))
        elif item.type in ('softbreak','hardbreak'):result.append('<br/>' if item.type=='hardbreak' else ' ')
        elif item.type=='code_inline':result.append('<font name="Courier">'+escape(item.content)+'</font>')
        elif item.type in ('strong_open','strong_close','em_open','em_close'):
            tag='b' if item.type.startswith('strong') else 'i';result.append('<'+('/' if item.type.endswith('close') else '')+tag+'>')
        elif item.type=='link_open':
            href=item.attrGet('href') or ''
            # Local source-file links stay readable text in this standalone PDF.
            result.append('<link color="#156878" href="'+escape(href,quote=True)+'">' if href.startswith(('https://','http://','mailto:')) else '')
        elif item.type=='link_close':
            # Close only an actually emitted external link.
            if ''.join(result).count('<link ')>''.join(result).count('</link>'):result.append('</link>')
        elif item.type=='image':pass
    return ''.join(result)


class ManualDoc(BaseDocTemplate):
    def __init__(self,path,revision,title):
        super().__init__(str(path),pagesize=A4,leftMargin=44,rightMargin=44,topMargin=48,bottomMargin=44,
                         title=title,author='Application documentation',pageCompression=1,invariant=1)
        self.revision=revision
        self.addPageTemplates(PageTemplate(id='manual',frames=[Frame(self.leftMargin,self.bottomMargin,self.width,self.height,id='body',leftPadding=0,rightPadding=0,topPadding=0,bottomPadding=0)],onPage=self.footer))
    def footer(self,canvas,doc):
        canvas.saveState();canvas.setFont('Manual',8);canvas.setFillColor(colors.HexColor('#53636b'))
        canvas.drawString(44,24,'USER MANUAL  /  '+self.revision)
        canvas.drawRightString(A4[0]-44,24,str(doc.page));canvas.restoreState()
    def afterFlowable(self,item):
        if getattr(item,'manual_heading',None):
            level,title,key=item.manual_heading
            self.canv.bookmarkPage(key)
            self.canv.addOutlineEntry(title,key,level=level,closed=False)
            # Keep detailed reference subsections in the outline. The printed
            # contents is a single task index plus the main reference topics.
            if level<2:self.notify('TOCEntry',(level,title,self.page,key))


def build(manual,appendix,output,revision):
    fonts();styles=getSampleStyleSheet()
    for name in ('Normal','BodyText','Heading1','Heading2','Heading3','Title'):
        styles[name].fontName='ManualBold' if name in ('Heading1','Heading2','Heading3','Title') else 'Manual'
    styles['BodyText'].fontSize=9.5;styles['BodyText'].leading=14;styles['BodyText'].spaceAfter=7
    for name,size in (('Heading1',19),('Heading2',14),('Heading3',11)):
        styles[name].fontSize=size;styles[name].leading=size+5;styles[name].spaceBefore=13;styles[name].spaceAfter=8
    for name in ('Heading1','Heading2','Heading3'):
        styles[name].textColor=colors.HexColor('#145957')
        styles[name].keepWithNext=True
    cell=ParagraphStyle('Cell',parent=styles['BodyText'],fontSize=8,leading=11,spaceAfter=0,splitLongWords=True)
    code=ParagraphStyle('Code',parent=cell,fontName='Courier',fontSize=7.5,leading=11,backColor=colors.HexColor('#eef2f4'),borderPadding=6)
    caption=ParagraphStyle('Caption',parent=cell,fontName='ManualItalic',textColor=colors.HexColor('#53636b'),spaceAfter=10)
    parser=MarkdownIt('commonmark').enable('table')
    story=[];serial=0

    def append_document(path,is_appendix=False):
        nonlocal serial
        tokens=parser.parse(markdown(path));index=0;list_stack=[];item_marker=''
        started=is_appendix;first_subheading=True
        while index<len(tokens):
            token=tokens[index]
            if not started:
                if token.type!='heading_open' or token.tag=='h1':index+=1;continue
                started=True
            if token.type=='heading_open':
                content=tokens[index+1];text=inline(content);plain=content.content
                level=int(token.tag[1:]);serial+=1
                if level==1:plain='Complete control reference';text=plain
                if level==1 or (not is_appendix and level==2 and not first_subheading):story.append(PageBreak())
                if level==2:first_subheading=False
                depth=level-1 if is_appendix else level-2
                p=Paragraph(text,styles['Heading'+str(min(3,depth+1))])
                # Main chapters and appendix top are outline level zero.
                p.manual_heading=(max(0,min(2,depth)),plain,'section-'+str(serial))
                story.append(p);index+=3;continue
            if token.type in ('bullet_list_open','ordered_list_open'):
                list_stack.append(int(token.attrGet('start') or 1) if token.type=='ordered_list_open' else None);index+=1;continue
            if token.type in ('bullet_list_close','ordered_list_close'):
                list_stack.pop();index+=1;continue
            if token.type=='list_item_open':
                item_marker='• ' if list_stack[-1] is None else str(list_stack[-1])+'. '
                if list_stack[-1] is not None:list_stack[-1]+=1
            if token.type=='paragraph_open':
                content=tokens[index+1]
                images=[t for t in (content.children or []) if t.type=='image']
                if images:
                    for picture in images:
                        image_path=(path.parent/picture.attrGet('src')).resolve()
                        image=Image(str(image_path))
                        # Keep small detail views at a readable scale without
                        # letting them occupy more space than a full screen.
                        ratio=min(1,507/image.imageWidth,(230 if image.imageWidth<800 else 300)/image.imageHeight)
                        image.drawWidth=image.imageWidth*ratio;image.drawHeight=image.imageHeight*ratio
                        story.append(KeepTogether([image,Paragraph(escape(picture.content),caption)]))
                else:
                    style=ParagraphStyle('List',parent=styles['BodyText'],leftIndent=12*len(list_stack)) if list_stack else styles['BodyText']
                    story.append(Paragraph(item_marker+inline(content),style));item_marker=''
                index+=3;continue
            if token.type=='table_open':
                rows=[];row=[];index+=1
                while tokens[index].type!='table_close':
                    current=tokens[index]
                    if current.type=='tr_open':row=[]
                    elif current.type=='inline':row.append(Paragraph(inline(current),cell))
                    elif current.type=='tr_close':rows.append(row)
                    index+=1
                count=len(rows[0]);width=507/count
                widths=[width]*count
                if count==2:widths=[145,362]
                table=LongTable(rows,colWidths=widths,repeatRows=1,hAlign='LEFT')
                table.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),colors.HexColor('#dce9ec')),
                    ('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),7),('RIGHTPADDING',(0,0),(-1,-1),7),
                    ('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),
                    ('LINEBELOW',(0,0),(-1,-1),.3,colors.HexColor('#cbd5da'))]))
                story.extend((table,Spacer(1,9)))
            elif token.type=='fence':
                # Ordinary paragraph wrapping avoids commands crossing the margin.
                story.append(Paragraph('<br/>'.join(escape(s).replace(' ','&#160;') for s in token.content.splitlines()),code))
                story.append(Spacer(1,8))
            elif token.type=='hr':story.append(Spacer(1,10))
            index+=1

    # Separate title page and contents from the actual source chapters.
    title=parser.parse(markdown(manual))[1].content
    preface=parser.parse(markdown(manual))
    preface_text=next(inline(preface[i+1]) for i,t in enumerate(preface) if t.type=='paragraph_open')
    story.extend((Spacer(1,75),Paragraph(escape(title),styles['Title']),Spacer(1,16),
                  Paragraph('Practical guide and complete control reference',styles['Heading2']),
                  Paragraph('Application revision '+escape(revision),styles['BodyText']),
                  Paragraph(preface_text,styles['BodyText'])))
    for token in preface:
        if token.type=='heading_open' and token.tag=='h2':break
        for picture in token.children or ():
            if picture.type!='image':continue
            image=Image(str(manual.parent/picture.attrGet('src')))
            ratio=min(507/image.imageWidth,300/image.imageHeight)
            image.drawWidth=image.imageWidth*ratio;image.drawHeight=image.imageHeight*ratio
            story.extend((Spacer(1,18),image,Paragraph(escape(picture.content),caption)))
    story.extend((PageBreak(),Paragraph('Contents',styles['Heading1'])))
    toc=TableOfContents();toc.levelStyles=[ParagraphStyle('TOC'+str(i),fontName='Manual',fontSize=9 if i else 10,leading=13,leftIndent=i*12,spaceBefore=0) for i in range(3)]
    story.append(toc);story.append(PageBreak())
    append_document(manual)
    if appendix:append_document(appendix,True)
    output.parent.mkdir(parents=True,exist_ok=True)
    doc=ManualDoc(output,revision,title)
    doc.multiBuild(story)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--manual',type=Path,required=True);p.add_argument('--appendix',type=Path)
    p.add_argument('--output',type=Path,required=True);p.add_argument('--revision',required=True)
    a=p.parse_args();build(a.manual,a.appendix,a.output,a.revision)
