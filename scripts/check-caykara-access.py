import requests,re
from bs4 import BeautifulSoup
for url in ["https://anyflip.com/ugbo/owbk/basic/551-592","https://anyflip.com/ugbo/owbk/basic"]:
 try:
  r=requests.get(url,timeout=30,headers={"User-Agent":"Mozilla/5.0"})
  s=BeautifulSoup(r.text,"html.parser")
  print("SOURCE",url,"STATUS",r.status_code,"BYTES",len(r.content),"TEXT",len(s.get_text(" ",strip=True)),"ABRAS",s.get_text(" ",strip=True).find("Abraşoğlu"))
  for tag in s.find_all(["div","p"],limit=4):print("SAMPLE",tag.get_text(" ",strip=True)[:140])
 except Exception as e:print("ERROR",type(e).__name__,str(e)[:300])
