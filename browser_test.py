import sys,os,threading,time,tempfile
sys.path.insert(0,'/mnt/data/careerai'); import app,uvicorn
from playwright.sync_api import sync_playwright
app.DB='/tmp/career_capture.db'
try: os.unlink(app.DB)
except: pass
qs=['Чем список отличается от кортежа в Python?','Как работает обработка исключений?','Для чего нужны словари?','Как проверить функцию с помощью тестов?','Как вы поступите, если не знаете решения задачи?']
def mock(task,data,final=False):
 if final:return {'summary':'Хорошая базовая подготовка. Стоит закрепить тестирование и обработку ошибок.','recommendations':['Напишите несколько unit-тестов.','Повторите исключения и структуры данных.']}
 if 'history' not in data:return {'question':qs[0],'score':0,'feedback':''}
 i=len(data['history']);return {'question':qs[min(i+1,4)],'score':[85,75,90,70,80][i],'feedback':['Верно описана изменяемость.','Добавьте пример finally.','Хорошо объяснены ключи и значения.','Уточните граничные случаи.','Хороший подход к поиску решения.'][i]}
app.llm=mock
threading.Thread(target=lambda:uvicorn.run(app.app,host='127.0.0.1',port=8765,log_level='error'),daemon=True).start();time.sleep(1)
out='/mnt/data/careerai/screenshots';os.makedirs(out,exist_ok=True)
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox']); page=b.new_page(viewport={'width':1280,'height':900});
 from fastapi.testclient import TestClient
 c=TestClient(app.app)
 def route(r):
  from urllib.parse import urlsplit
  u=urlsplit(r.request.url); res=c.request(r.request.method,u.path,content=r.request.post_data or '',headers={'content-type':'application/json'});r.fulfill(status=res.status_code,body=res.content,content_type=res.headers.get('content-type','text/html'))
 def bridge(source,url,body=None):
  res=c.request('POST' if body else 'GET','/api/'+url,json=body);return {'ok':res.is_success,'data':res.json()}
 page.expose_binding('bridge',bridge)
 page.add_init_script("window.fetch=async (url,opt)=>{let r=await window.bridge(url.replace('/api/',''),opt?.body?JSON.parse(opt.body):null);return {ok:r.ok,json:async()=>r.data}}")
 import base64
 html=open('/mnt/data/careerai/index.html').read();html=html.replace('<header>','<div style="background:#fff1cc;padding:8px;text-align:center">Тестовый режим: контролируемые ответы вместо LLM</div><header>')
 page.evaluate("void (window.fetch=async (url,opt)=>{let r=await window.bridge(url.replace('/api/',''),opt?.body?JSON.parse(opt.body):null);return {ok:r.ok,json:async()=>r.data}})");page.set_content(html);page.wait_for_timeout(300)
 page.screenshot(path=out+'/01_setup.png');page.get_by_role('button',name='Начать собеседование').click();page.wait_for_selector('#answer');page.screenshot(path=out+'/02_question.png')
 for i,a in enumerate(['Список изменяемый, кортеж неизменяемый.','Использую try и except.','Словарь хранит пары ключ и значение.','Пишу тесты с assert.','Изучу документацию и разобью задачу на части.']):
  page.locator('#answer').fill(a);page.get_by_role('button',name='Отправить ответ').click();page.wait_for_function("document.querySelector('#progress').textContent === "+repr('Итог интервью' if i==4 else f'Вопрос {i+2} из 5'));page.wait_for_timeout(150)
  if i==0:page.screenshot(path=out+'/03_feedback.png')
 page.screenshot(path=out+'/04_result.png',full_page=True);page.evaluate("reset(); history()");page.get_by_role('button',name='Python-разработчик · Junior ✓').click();page.wait_for_selector('#feedback');page.screenshot(path=out+'/05_history.png',full_page=True);b.close()
print('Browser flow passed, 5 screenshots; mock LLM')
