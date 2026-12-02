import pypdfium2 as pdf
from PIL import Image
d=pdf.PdfDocument('tmp/iter3v3-preview.pdf');im=Image.new('RGB',(900,((len(d)+4)//5)*260),'#aaa')
for i,p in enumerate(d):
 t=p.get_textpage().get_text_range();print(i+1,repr(t[:53]),len(t));im.paste(p.render(scale=.295).to_pil(),(180*(i%5),260*(i//5)))
im.save('tmp/iter3v3-prev.png')

