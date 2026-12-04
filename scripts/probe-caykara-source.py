import requests, re, json
from bs4 import BeautifulSoup
urls=['https://anyflip.com/ugbo/owbk/basic/551-592','https://anyflip.com/ugbo/owbk/basic','https://online.anyflip.com/ugbo/owbk/mobile/index.html']
for url in urls:
 try:
  r=requests.get(url,timeout=25,headers={'User-Agent':'Mozilla/5.0 (compatible; archive source review)'})
  soup=BeautifulSoup(r.text,'html.parser')
  for tag in soup(['script','style','nav','footer']):tag.decompose()
  body=soup.get_text(' ',strip=True)
  print(json.dumps({'url':url,'status':r.status_code,'size':len(r.content),'text_length':len(body),'family_index':body.find('AİLE DİZİNİ'),'examples':[x for x in ['Abraşoğlu','Poyrazoğlu','Zifiroğlu','Yavanoğlu'] if x in body],'preview':body[:300]},ensure_ascii=False))
 except Exception as e:print(type(e).__name__,str(e)[:300])
