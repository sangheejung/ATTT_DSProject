import requests
import json
import os
import time
from datetime import datetime
import urllib
import reportlab
from reportlab.pdfgen import canvas
from reportlab.platypus import (SimpleDocTemplate, Paragraph, PageBreak, Image, Spacer, Table, TableStyle)
from reportlab.lib.enums import TA_LEFT, TA_RIGHT, TA_CENTER, TA_JUSTIFY
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.pagesizes import LETTER, inch
from reportlab.graphics.shapes import Line, LineShape, Drawing
from reportlab.lib.colors import Color
from reportlab.platypus.flowables import KeepTogether
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont('Arial', 'Arial.ttf'))

class FooterCanvas(canvas.Canvas):

    def __init__(self,*args, **kwargs):
        canvas.Canvas.__init__(self, *args, **kwargs)
        self.pages = []
        self.width, self.height = LETTER
        self.yr        
    def showPage(self):
        self.pages.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        page_count = len(self.pages)
        for page in self.pages:
            self.__dict__.update(page)
            if (self._pageNumber > 1):
                self.draw_canvas(page_count)
            canvas.Canvas.showPage(self)
        canvas.Canvas.save(self)

    
    def draw_canvas(self, page_count):
        page = "%s" % (self._pageNumber)
        x = 85
        self.saveState()
        self.setStrokeColorRGB(0, 0, 0)
        self.setLineWidth(0.5)
        self.setFont('Arial', 14)
        self.drawString(LETTER[0]-138, self.height-48, f'ATTT {self.yr}')
        self.line(66, 740, LETTER[0] - 66, 740)
        self.line(66, 66, LETTER[0] - 66, 66)
        self.setFont('Arial', 12)
        self.drawString(LETTER[0]-x, 51, page)
        self.restoreState()

# Cover 0
# Contents
# Cover 1
# 	key1 -> [summary, startups, news, paper, github]
# 	key2 …
# Cover 2
# 	Hype …
# ex -> [news, startups, repos, summary]

class PDFReport:

    def __init__(self, path, year, client):
        self.path = path
        self.styleSheet = getSampleStyleSheet()
        self.elements = []
        self.client=client
        with open(f'./report/emergings_{year}.json', 'r') as json_read:
            emergings=list(json.load(json_read).keys())
        self.year=year
        self.keywords=emergings
        
        with open(f'./report/insights_{self.year}.json', 'r') as json_read:
            self.insights=json.load(json_read)

        
        # colors - Azul turkeza 367AB3
        self.colorOhkaGreen0 = Color((45.0/255), (166.0/255), (153.0/255), 1)
        self.colorOhkaGreen1 = Color((182.0/255), (227.0/255), (166.0/255), 1)
        self.colorOhkaGreen2 = Color((140.0/255), (222.0/255), (192.0/255), 1)
        #self.colorOhkaGreen2 = Color((140.0/255), (222.0/255), (192.0/255), 1)
        self.colorOhkaBlue0 = Color((54.0/255), (122.0/255), (179.0/255), 1)
        self.colorOhkaBlue1 = Color((122.0/255), (180.0/255), (225.0/255), 1)
        self.colorOhkaGreenLineas = Color((50.0/255), (140.0/255), (140.0/255), 1)

        self.cover()
        self.contents()
            
        # Loop for parts
        for p in [1,2]:
            self.partHeader(p)
            if p==1:  # part 1
                for k in self.keywords:
                    kdata={ 'summary':None,'news':None,'paper':None,'startups':None,'repos':None}
                    for d in kdata.keys():
                        with open(f'./report/{k}/{d}.json', 'r') as json_read:
                            kdata[d] = json.load(json_read)
                    self.innovationtrigger(k,kdata)
                    self.elements.append(PageBreak())
            
            elif p==2: # Hype Cycle
                self.hype_cycle()
                self.insight_report()
            
        # Build
        self.doc = SimpleDocTemplate(path, pagesize=LETTER)
        canv=FooterCanvas
        canv.yr=self.year
        self.doc.multiBuild(self.elements, canvasmaker=canv)

    def cover(self):

        self.elements.append(KeepTogether(Spacer(10,150)))
        thetitle=f'<b>AI<br/>Tech<br/>Trend<br/>Tracking<br/>{self.year}<br/></b>'
        thetitle_style = ParagraphStyle('Hed0', fontSize=48,alignment=TA_LEFT, borderWidth=3, leading=40)
        self.elements.append(Paragraph(thetitle,thetitle_style))
        self.elements.append(KeepTogether(Spacer(10,100)))

        psDetalle = ParagraphStyle('Resumen', fontSize=16, leading=18, justifyBreaks=1, alignment=TA_LEFT, justifyLastLine=1)
        pub= datetime.now().strftime('%h') +'-'+datetime.now().strftime('%d')+'-'+datetime.now().strftime('%Y')
        
        text = f"""The Report on AI Technology Trends and Forecast<br/>
        Addressee: {self.client}<br/>
        Publisher: Team 7<br/>
        Published Date: {pub}<br/> 
        """        
        paragraphReportSummary = Paragraph(text, psDetalle)
        self.elements.append(paragraphReportSummary)
        self.elements.append(PageBreak())

    def contents(self):

        conthead=f'<b>Contents</b>'
        conthead_style= ParagraphStyle('Hed0',fontSize=24, alignment=TA_CENTER, borderWidth=3)
        self.elements.append(Paragraph(conthead,conthead_style))
        
        d = Drawing(600, 1)
        line = Line(-12, -44, 467, -44)
        line.strokeWidth = 0.5
        d.add(line)
        self.elements.append(d)
        self.elements.append(KeepTogether(Spacer(10, 75)))

        part1="<b>Section I. Emerging Techologies</b>"
        part1_style = ParagraphStyle('Hed0', fontSize=20, spaceAfter=30,alignment=TA_LEFT, borderWidth=3)
        self.elements.append(Paragraph(part1,part1_style))
        
        keyhead_style = ParagraphStyle('Hed0', fontSize=16, spaceAfter=24,alignment=TA_LEFT,leftIndent=20)
        for k in self.keywords:
            kw=k.title()
            kw=kw.replace("Ai","AI")
            kw=kw.replace("ai","AI")
            keyhead=f"<strong>|&nbsp;&nbsp;&nbsp;</strong>{kw}"
            self.elements.append(Paragraph(keyhead,keyhead_style))

        self.elements.append(KeepTogether(Spacer(10,20)))
        
        part2="<b>Section II. AI Hype Cycle</b>"
        self.elements.append(Paragraph(part2,part1_style))
        
        hypehead1=f"<b>|&nbsp;&nbsp;&nbsp;</b>Understanding AI Hype Cycle"
        self.elements.append(Paragraph(hypehead1,keyhead_style))
        hypehead2=f"<b>|&nbsp;&nbsp;&nbsp;</b>Detailed Insights into AI Technologies"
        hypehead2_style = ParagraphStyle('Hed0', fontSize=16, spaceAfter=20,alignment=TA_LEFT,leftIndent=20)
        self.elements.append(Paragraph(hypehead2,hypehead2_style))
        
        ins_style= ParagraphStyle('Hed0', fontSize=14, spaceAfter=14,alignment=TA_LEFT,leftIndent=50)
        for ins in self.insights.keys():
            self.elements.append(Paragraph('<font size=6>▪</font>&nbsp;&nbsp;'+ins,ins_style))
        
        self.elements.append(PageBreak())

    def partHeader(self, part):
        
        if part==1:
            parthead="<b>Section I. Emerging Technologies</b>"
        else:
            parthead="<b>Section II. AI Hype Cycle</b>"
        parthead_style= ParagraphStyle('Hed0',fontSize=24, alignment=TA_CENTER, borderWidth=3)
        
        self.elements.append(Paragraph(parthead,parthead_style))
        
        d = Drawing(600, 1)
        line = Line(-12, -40, 467, -40)
        line.strokeWidth = 0.5
        d.add(line)
        self.elements.append(d)
        self.elements.append(KeepTogether(Spacer(10, 60)))

    def innovationtrigger(self, key, data):
        
        stylesheet = getSampleStyleSheet()
        key_cap=key.upper()
        key_tit=key.title()
        key_tit=key_tit.replace('Ai', 'AI')
        key_tit=key_tit.replace('ai', 'AI')
        self.elements.append(KeepTogether(Spacer(10, 10)))

        # Tech Title
        title = f'<b>{key_cap}</b>'
        title_style = ParagraphStyle('Hed0', fontSize=32, borderWidth=3, alignment=TA_LEFT,leading=40)
        title_obj = Paragraph(title, title_style)
        self.elements.append(title_obj)

        spacer_tit = KeepTogether(Spacer(10,24))
        self.elements.append(spacer_tit)

        # Summary
        sumhead = '<b>What is '+key_tit+'?</b>' # summary
        sumhead_style = ParagraphStyle('Hed0', fontSize=20, borderWidth=3, alignment=TA_LEFT, textColor=self.colorOhkaBlue0, leading=24)
        sumhead_obj = Paragraph(sumhead, sumhead_style)
        self.elements.append(sumhead_obj)
        spacer_mid = KeepTogether(Spacer(10, 14))
        spacer_blue=KeepTogether(Spacer(10, 20))
        self.elements.append(spacer_mid)

        sum=data['summary']
        sum_style = ParagraphStyle('Hed0', fontSize=14, borderWidth=3, alignment=TA_LEFT,leading=18)
        sum_obj = Paragraph(sum, sum_style)
        self.elements.append(sum_obj)
        self.elements.append(spacer_blue)

        # Startups
        stuhead = f'<b>Promising Start-ups in {key_tit}</b>'
        # if len(stuhead)>40:
        #     stuhead=stuhead[:stuhead.find('in ')]+'<br/>'+stuhead[stuhead.find('in '):]
        stuhead_style = ParagraphStyle('Hed0', fontSize=20,spaceAfter=20, alignment=TA_LEFT, borderWidth=3, textColor=self.colorOhkaBlue0, leading=24)
        stuhead_obj = Paragraph(stuhead, stuhead_style)
        self.elements.append(stuhead_obj)
        
        self.elements.append(spacer_mid)
        stu_table=[]
        stu_style=ParagraphStyle('Hed0', fontSize=14, borderWidth=3, leading=18)
        wmax=0
        for stu in data['startups'].keys():
            sdata=data['startups'][stu]
            stu_row=[]
            img = Image(f'./report/{key}/{stu}.png') 
            rat=img.drawWidth/img.drawHeight
            img.drawHeight=50
            img.drawWidth=img.drawHeight*rat
            img.hAlign = 'LEFT'
            wmax=max(wmax,img.drawHeight*rat)
            stu_row.append(img)
            stu_info=f"<font size=16><b>{stu}</b></font><br/>{sdata[1]}<br/><font size=12><font color='gray'>{sdata[0]}</font></font><br/>"
            stu_row.append(Paragraph(stu_info,stu_style))
            stu_table.append(stu_row)
        stu_obj=Table(stu_table,rowHeights=[100 for _ in range(len(stu_table))],colWidths=[wmax+10,450-(wmax+10)])
        stu_obj.setStyle(TableStyle([('VALIGN', (0, 0), (-1, -1), 'TOP')]))
        self.elements.append(stu_obj) 
        self.elements.append(spacer_blue)

        # News
        newshead = f'<b>News Related to {key_tit}</b>'
        # if len(newshead)>40:
        #     newshead=newshead[:newshead.find('to')]+'<br/>'+newshead[newshead.find('to'):]
        newshead_style = ParagraphStyle('Hed0', fontSize=20, alignment=TA_LEFT, borderWidth=3, textColor=self.colorOhkaBlue0, leading=24)
        newshead_obj = Paragraph(newshead, newshead_style)
        self.elements.append(newshead_obj)


        for n in range(len(data['news']['title'])):
            self.elements.append(spacer_mid)
            nt, nu, np, ns=data['news']['title'][n],data['news']['url'][n],data['news']['publishedAt'][n],data['news']['source'][n]
            new=f'<b>{nt}</b><br/><font size=14>{ns} at {np}</font><br/><font size=12><font color=gray>{nu}</font></font><br/>'
            new_style = ParagraphStyle('Hed0', fontSize=16, alignment=TA_LEFT, borderWidth=3, leading=18)
            self.elements.append(Paragraph(new,new_style))
            # newurl=f'<font color=gray>{nu}</font><br/>'
            # newurl_style = ParagraphStyle('Hed0', fontSize=12, alignment=TA_LEFT, borderWidth=3, leading=16)
            # self.elements.append(Paragraph(newurl,newurl_style))
        
        self.elements.append(spacer_blue)
        
        # Paper
        paphead = f'<b>Highlighted Paper in {key_tit}</b>'
        # if len(paphead)>40:
        #     paphead=paphead[:paphead.find('in ')]+'<br/>'+paphead[paphead.find('in '):]
        paphead_style = ParagraphStyle('Hed0', fontSize=20, alignment=TA_LEFT, borderWidth=3, textColor=self.colorOhkaBlue0, leading=24)
        paphead_obj = Paragraph(paphead, paphead_style)
        self.elements.append(paphead_obj)
        self.elements.append(spacer_mid)

        paptitle='<b>{title}</b><br/>'.format(**data['paper'])
        paptitle_style = ParagraphStyle('Hed0', fontSize=16, alignment=TA_LEFT,borderWidth=3,spaceAfter=3, leading=18)
        self.elements.append(Paragraph(paptitle,paptitle_style))

        papinfo='{authors}<br/>{venue} {year}<br/><br/>'.format(**data['paper'])
        papinfo_style = ParagraphStyle('Hed0', fontSize=14, alignment=TA_RIGHT,borderWidth=3, leading=18)
        self.elements.append(Paragraph(papinfo,papinfo_style))
        
        papabs='{abstract}'.format(**data['paper'])
        papabs_style = ParagraphStyle('Hed0', fontSize=14, alignment=TA_LEFT, borderWidth=3, leading=18)
        papabs_obj = Paragraph(papabs, papabs_style)
        self.elements.append(papabs_obj)
        self.elements.append(spacer_blue)
        
        # Github
        githead = f'<b>For the Beginners in {key_tit}</b>'
        githead_style = ParagraphStyle('Hed0', fontSize=20, alignment=TA_LEFT, borderWidth=3, textColor=self.colorOhkaBlue0, leading=24)
        githead_obj = Paragraph(githead, githead_style)
        self.elements.append(githead_obj)


        for i,repo in enumerate(data['repos']['name']):
            self.elements.append(spacer_mid)

            repotitle= f'<b>{i+1}. {repo}</b>'    
            repotitle_style = ParagraphStyle('Hed0', fontSize=16, alignment=TA_LEFT,spaceAfter=6,borderWidth=3, leading=18)
            self.elements.append(Paragraph(repotitle,repotitle_style))

            url=data['repos']['url'][i]
            repourl= f'<font color=gray>{url}</font>'
            repourl_style = ParagraphStyle('Hed0', fontSize=12, alignment=TA_LEFT,borderWidth=3,spaceAfter=6, leading=14,leftIndent=20)
            self.elements.append(Paragraph(repourl,repourl_style))
            readme= data['repos']['readme'][i] 
            reporm=readme
            if reporm[:11]=='There is No':
                reporm=''
            reporm_style = ParagraphStyle('Hed0', fontSize=14, alignment=TA_LEFT,borderWidth=3,spaceAfter=8,leading=18,leftIndent=20)
            self.elements.append(Paragraph(reporm,reporm_style))
        
        # self.elements.append(spacer_blue)
    

    def hype_cycle(self):
        title = f'<b>Understanding AI Hype Cycle</b>'
        title_style = ParagraphStyle('Hed0', fontSize=30, borderWidth=3, alignment=TA_LEFT,leading=40)
        title_obj = Paragraph(title, title_style)
        self.elements.append(title_obj)

        spacer_tit = KeepTogether(Spacer(10,20))
        self.elements.append(spacer_tit)

        img = Image(f'./report/hype_cycle_{self.year}.png') 
        rat=img.drawWidth/img.drawHeight
        img.drawHeight=270
        img.drawWidth=img.drawHeight*rat
        img.hAlign = 'CENTER'
        self.elements.append(img)
        self.elements.append(KeepTogether(Spacer(10,14)))

        overview=f'<b>Overview of the Hype Cycle Stages</b>'
        overview_style = ParagraphStyle('Hed0', fontSize=20, borderWidth=3,textColor=self.colorOhkaBlue0, alignment=TA_LEFT,leading=24)
        self.elements.append(Paragraph(overview, overview_style))
        spacer_mid=KeepTogether(Spacer(10,14))
        self.elements.append(spacer_mid)

        overview_cont={'Innovation Trigger':
        '''This stage marks the beginning of the technology lifecycle. It is characterized by initial R&D efforts and the emergence of early innovations. Technologies in this phase, such as military AI, AI robots, and causal AI, are gaining initial interest and attracting venture capital investments.''',
        'Peak of Inflated Expectations':
        '''At this stage, technologies receive significant media hype and high expectations.
        Innovations like cloud AI, generative AI, and prompt engineering are at the height of attention. These technologies are often subject to exaggerated claims about their potential, leading to inflated expectations.''',
        'Trough of Disillusionment':
        '''As technologies fail to meet the overhyped expectations, they enter the trough of disillusionment.During this phase, interest wanes as challenges and limitations become apparent.
        Technologies like autonomous vehicles and reinforcement learning are currently experiencing this decline in enthusiasm.''',
        'Slope of Enlightenment':
        '''In this phase, practical applications and improvements begin to emerge. Real-world experiences lead to the development of methodologies and best practices.
        Technologies such as large language models and chatbots are progressing through this stage, demonstrating their value through tangible results.''',
        'Plateau of Productivity':
        '''Technologies that reach this stage have matured and are widely adopted, delivering stable and reliable outcomes.
        Computer vision, for example, has achieved this level of maturity and is now integrated into various applications and industries.'''}
        stage_style = ParagraphStyle('Hed0', fontSize=16, borderWidth=3, alignment=TA_LEFT,leading=20,spaceAfter=6)
        stgd_style= ParagraphStyle('Hed0', fontSize=14, borderWidth=3, alignment=TA_LEFT,leading=18,leftIndent=20)
        for i,stg in enumerate(list(overview_cont.keys())):
            stage=f'<b>{i+1}. {stg}</b>'
            stgd=overview_cont[stg]
            self.elements.append(Paragraph(stage,stage_style))
            self.elements.append(Paragraph(stgd,stgd_style))
            self.elements.append(KeepTogether(Spacer(10,12)))

        self.elements.append(PageBreak())
        
    def insight_report(self):
        title = f'<b>Detailed Insights into <br/>AI Technologies</b>'
        title_style = ParagraphStyle('Hed0', fontSize=30, borderWidth=3, alignment=TA_LEFT,leading=40)
        title_obj = Paragraph(title, title_style)
        self.elements.append(title_obj)
        spacer_mid = KeepTogether(Spacer(10,14))

        tech_style = ParagraphStyle('Hed0', fontSize=20, borderWidth=3,spaceAfter=16, alignment=TA_LEFT, textColor=self.colorOhkaBlue0,leading=24)
        ins_style= ParagraphStyle('Hed0', fontSize=16, borderWidth=3, spaceAfter=6, alignment=TA_LEFT,leading=18)
        insc_style= ParagraphStyle('Hed0', fontSize=14, borderWidth=3, spaceAfter=12, alignment=TA_LEFT,leading=18)
        self.elements.append(spacer_mid)

        
        for ins in self.insights.keys():
            self.elements.append(Paragraph('<b>'+ins+'</b>',tech_style))
            for subj in self.insights[ins].keys():
                self.elements.append(Paragraph('<b>'+subj+'</b>',ins_style))
                if type(self.insights[ins][subj])==list:
                    for c in self.insights[ins][subj]:
                        self.elements.append(Paragraph(c,insc_style))
                        self.elements.append(KeepTogether(Spacer(10,2)))    
                else: self.elements.append(Paragraph(self.insights[ins][subj],insc_style))
            self.elements.append(KeepTogether(Spacer(10,10)))                    
    

    
