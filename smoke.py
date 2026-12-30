from playwright.sync_api import sync_playwright
import sys,os
with sync_playwright() as p:
 b=p.chromium.launch(executable_path=os.getenv('CHROME'))
 for width in (390,1400):
  t=b.new_page(viewport={'width':width,'height':920});errors=[];t.on('pageerror',lambda ex:errors.append(str(ex)))
  t.goto(sys.argv[1]);t.wait_for_selector('nav button',timeout=15000)
  t.wait_for_selector('section',timeout=25000)
  for lang in ['fr','nl','de','lb','en']:
   t.select_option('#language',lang)
   t.wait_for_selector('section')
   assert t.inner_text('h1')
  assert '5,961' in t.inner_text('#content')
  t.screenshot(path='/tmp/tl'+str(width)+'.png')
  for i in range(11):
   t.locator('nav button').nth(i).click()
   t.wait_for_function('n=>document.querySelectorAll("nav button")[n].classList.contains("on")&&document.querySelector("section")!==null',arg=i,timeout=25000)
   assert t.locator('section').count() and not errors,(i,errors)
   assert t.evaluate("document.body.scrollWidth<=innerWidth"),i
   if i==3:
    t.select_option('#view','Occupation');t.fill('#query','computer');assert 'computer technology' in t.inner_text('#content')
    t.fill('#query','');t.select_option('#view','Pairs');assert 'Lift' in t.inner_text('#content')
   if i==4:
    t.select_option('#target','Jobseekers');assert 'LightGBM' in t.inner_text('#content')
   if i==5:assert '80,713' in t.inner_text('#content')
   if i==7:
    t.locator('#flow').press('ArrowRight');assert '1%' in t.inner_text('#sim')
   if i==8:
    t.fill('#query','python');assert 'Python' in t.inner_text('#near')
    t.locator('[data-node]').first.click()
    assert t.locator('[data-node]').count()==5
    t.fill('#query','anglais');assert 'English' in t.inner_text('#content')
  with t.expect_download() as f:t.locator('[data-file]').first.click()
  assert f.value.path().stat().st_size>40
  assert not errors,errors
  print(width,'passed')
 b.close()
