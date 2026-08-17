
import os
import requests
import googletrans
from googletrans import Translator

def GoogleTrans(text : str):
  translator = Translator()
  _str = translator.translate(text, src='en', dest = 'ko')
  return _str.text


url = "https://openapi.naver.com/v1/papago/n2mt"
header = {"X-Naver-Client-Id": os.environ["NAVER_CLIENT_ID"],
          "X-Naver-Client-Secret": os.environ["NAVER_CLIENT_SECRET"]}
def PapagoTrans(text : str, src='en', dest='ko'):
    data = {'text' : text,
            'source' : src,
            'target': dest}

    response = requests.post(url, headers=header, data=data)
    rescode = response.status_code

    if(rescode==200):
        send_data = response.json()
        trans_data = (send_data['message']['result']['translatedText'])
        return trans_data
    else:
        print("Error Code:" , rescode)

f = open("Temp/text", 'r')
w = open("Temp/text.out", 'w')

str = f.read()

google = GoogleTrans(str)
naver = PapagoTrans(str)

w.write(google)
w.write('\n-- [#~{END}~#] --\n')
w.write(naver)

w.close()
f.close()
