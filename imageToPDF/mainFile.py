from fpdf import FPDF

pdf=FPDF()
image="./image.png"
pdf.add_page()
pdf.image(image,x=10,y=10,w=100)
pdf.output("file.pdf","F")