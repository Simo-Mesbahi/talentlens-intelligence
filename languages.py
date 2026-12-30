"""Browser smoke for public locale routing and all 11 views."""
from playwright.sync_api import sync_playwright
import os,sys
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME'))
 for w in [390,1400]:
  t=b.new_page(viewport=dict(width=w,height=850))
  errors=[];t.on('pageerror',lambda e:errors.append(str(e)))
  t.goto(sys.argv[1]);t.wait_for_selector('section',timeout=30000)
  assert t.locator('#language').input_value()=='en'
  for i in range(11):
   t.locator('nav button').nth(i).click()
   t.wait_for_function('n=>document.querySelectorAll("nav button")[n].classList.contains("on")&&document.querySelector("section")!==null',arg=i)
   for lang in ['fr','de','en']:
    t.select_option('#language',lang)
    assert t.get_attribute('html','lang')==lang and not errors,errors
    assert t.evaluate('document.body.scrollWidth<=innerWidth'),(w,i,lang)
    if w==390 and lang=='fr':print(i,t.locator('#sub').inner_text(),t.locator('h2').all_text_contents(),t.locator('section p').all_text_contents()[:3],flush=True)
    if i==0:
     assert {'en':'5,961','de':'5.961','fr':'5 961'}[lang] in t.locator('strong').first.text_content()
     if w==390:t.screenshot(path='/tmp/'+lang+'.png')
    if i==7:t.locator('#flow').press('ArrowRight')
    if i==8:
     t.fill('#query','Python')
     assert t.locator('[data-node]').count()==5
     t.locator('[data-node]').first.click()
   if i==10:
    for lang in ['fr','de','en']:
     t.select_option('#language',lang)
     t.click('#report');t.wait_for_selector('h1')
     assert t.get_attribute('html','lang')==lang and len(t.locator('h2').all())==5
     t.locator('p a').first.click();t.wait_for_selector('section')
     assert t.get_attribute('html','lang')==lang
  print(w,'passed',flush=True)
 b.close()
