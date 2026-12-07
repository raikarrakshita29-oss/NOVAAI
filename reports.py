from io import BytesIO
import pandas as pd
def excel_report(kpis,risk):
 b=BytesIO()
 with pd.ExcelWriter(b,engine="openpyxl") as x:
  pd.DataFrame([kpis]).to_excel(x,index=False,sheet_name="KPIs");risk.to_excel(x,index=False,sheet_name="Inventory")
 return b.getvalue()
def pdf_report(kpis):
 from reportlab.lib.pagesizes import A4
 from reportlab.platypus import SimpleDocTemplate,Paragraph,Spacer,Table
 from reportlab.lib.styles import getSampleStyleSheet
 b=BytesIO();doc=SimpleDocTemplate(b,pagesize=A4);s=getSampleStyleSheet()
 rows=[["Metric","Value"]]+[[k,str(v)] for k,v in kpis.items()]
 doc.build([Paragraph("NOVA Daily Retail Report",s["Title"]),Spacer(1,18),Table(rows)])
 return b.getvalue()
