# Draai: cd test && python3 test.py (nagebootste database in mock.js, echte bestandsmappen via OPFS)
import os,functools,threading,http.server
W=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
from playwright.sync_api import sync_playwright
class S(http.server.SimpleHTTPRequestHandler):
    def __init__(s,*a,**k):super().__init__(*a,directory=W,**k)
    def log_message(s,*a):pass
srv=http.server.ThreadingHTTPServer(('127.0.0.1',8123),S);threading.Thread(target=srv.serve_forever,daemon=True).start()
def ok(n,c):print(('OK   ' if c else 'FOUT ')+n)
U='http://localhost:8123/index.html'
with sync_playwright() as p:
    b=p.chromium.launch();c=b.new_context(viewport={'width':1280,'height':1000});g=c.new_page()
    err=[];g.on('pageerror',lambda e:err.append(str(e)));dl=[];g.on('dialog',lambda d:(dl.append(d.message),d.accept()))
    mock=open('mock.js').read()
    g.route('**/cdn.jsdelivr.net/**',lambda r:r.fulfill(body=mock,content_type='text/javascript'));g.route('**/fonts.*/**',lambda r:r.abort())
    g.goto(U);g.wait_for_selector('#fLes');db=lambda t:g.evaluate(f'DB.{t}')
    g.evaluate('''async()=>{for(const x of ['The White Stripes - Seven Nation Army.pdf','Nirvana - Come As You Are.pdf','AC-DC - Back In Black.pdf','rock/Queen - We Will Rock You.pdf','.verborgen.pdf','notitie.txt'])await zet('Nummers PDF',x);for(const x of ['Fills/Fill triolen.pdf','Los blad.pdf'])await zet('Oefeningen PDF',x)}''')
    ok('drie tabs plus beheer',g.locator('[data-hoofd]').count()==4);g.click('[data-hoofd=num]');ok('nummers zegt geen map','geen map' in g.inner_text('[data-maplijn=map]'))
    g.click('[data-act=beheer]');g.click('[data-map=map] [data-act=mapkies]');g.wait_for_function("DB.catalog.length===4")
    g.wait_for_timeout(200);ok('mapnaam zichtbaar','Nummers PDF' in g.inner_text('[data-map=map]') and g.locator('#aLijst').count()==0);ok('vraag vooraf over zichtbare titels','leerlingen zien' in dl[0])
    ok('nog niets geupload',g.evaluate('UP.length')==0)
    g.screenshot(path='/tmp/lv-a.png')
    g.click('[data-map=oefeningen] [data-act=mapkies]');g.wait_for_selector('#oAlleCat')
    ok('submap kiest categorie',g.input_value('[data-ocat="Fills/Fill triolen.pdf"]')=='Fills')
    g.screenshot(path='/tmp/lv-b.png',full_page=True)
    # zonder categorie niet uploaden
    g.fill('#fOefNaam input','Test');g.click('#fOefNaam button');ok('categorie verplicht','Kies eerst' in g.inner_text('#upm') and len(db('exercises'))==1)
    g.select_option('#oAlleCat','Grooves');g.click('[data-act=oefall]');g.click('[data-act=oefall]');g.wait_for_function('DB.exercises.length===3')
    ok('oefeningen met juiste categorie',sorted(x['cat'] for x in db('exercises'))==['Fills','Fills','Grooves'])
    g.click('[data-hoofd=oef]');g.wait_for_selector('#aLijst');ok('overzicht zonder upload','OEFENINGEN PDF' in g.inner_text('[data-maplijn=oefeningen]').upper() and g.locator('.drop').count()==0);g.screenshot(path='/tmp/lv-g.png')
    # les
    g.click('[data-hoofd=leerling]');g.click('[data-stu=s1]');g.wait_for_selector('#lesN');g.click('#lesN');g.keyboard.type('Begonnen met #seven na');g.wait_for_selector('.pick');g.screenshot(path='/tmp/lv-c.png')
    g.keyboard.press('Enter');g.keyboard.type('en @triolen');g.wait_for_selector('.pick');g.keyboard.press('Enter')
    ok('tekst vervangen',g.input_value('#lesN')=='Begonnen met The White Stripes - Seven Nation Army en Fill triolen ')
    g.click('#lesV');g.keyboard.type('#come as');g.wait_for_selector('.pick');g.keyboard.press('Enter')
    g.fill('[name=p]','geheim')
    g.click('[data-tab=nummers]');g.click('[data-stu=s2]');g.wait_for_timeout(100);ok('andere leerling leeg','' ==g.evaluate("(document.querySelector('#lesN')||{value:''}).value"))
    ok('conceptlabel','concept' in g.inner_text('[data-stu=s1]'))
    g.reload();g.wait_for_selector('#fLes');g.click('[data-stu=s1]');g.wait_for_function("document.querySelector('#selChips').children.length===3")
    ok('concept overleeft herladen',g.input_value('[name=p]')=='geheim' and 'Seven' in g.input_value('#lesN'))
    g.click('[data-hoofd=num]');g.wait_for_selector('[data-maplijn=map] b');ok('map automatisch terug na herladen','Nummers PDF' in g.inner_text('[data-maplijn=map]'));g.click('[data-hoofd=leerling]');g.wait_for_selector('#fLes');ok('concept blijft bij wisselen tab','Seven' in g.input_value('#lesN'))
    g.click('#fLes button.pri');g.wait_for_selector('text=Les opgeslagen');so=db('songs')
    ok('2 nummers bezig met PDF',len(so)==2 and all(x['status']=='bezig' and x['sheet_id'] for x in so));ok('alleen 2 PDFs geupload',g.evaluate('UP.length')==2)
    ok('oefening vrijgegeven',len(db('exercise_status'))==1);ok('les heeft 3 koppelingen',len(db('lesson_items'))==3);ok('prive apart',db('lesson_private')[0]['tekst']=='geheim' and 'geheim' not in str(db('lessons')))
    ok('concept gewist',g.evaluate("localStorage.getItem('llv-concept:s1:nieuw')")is None)
    # aanpassen
    g.click('[data-edl]');ok('aanpassen gevuld','Seven' in g.input_value('#lesN'));g.click('[data-unsel="0"]');g.fill('#lesN','Aangepast');g.fill('[name=p]','');g.click('#fLes button.pri');g.wait_for_selector('text=Les opgeslagen')
    ok('les aangepast',[len(db('lessons')),db('lessons')[0]['notitie'],len(db('lesson_items')),len(db('lesson_private'))]==[1,'Aangepast',2,0])
    # vorige les bovenaan, oudere in de tijdlijn
    ok('vorige les bovenaan','Aangepast' in g.inner_text('#vorige') and 'Come As You Are' in g.inner_text('#vorige') and 'Aangepast' not in g.inner_text('#tijdlijn'))
    g.fill('#lesN','Tweede les');g.fill('#lesV','Fills oefenen');g.click('#fLes button.pri');g.wait_for_selector('#vorige >> text=Tweede les')
    ok('oude les schuift naar tijdlijn','Aangepast' in g.inner_text('#tijdlijn') and 'Tweede les' not in g.inner_text('#tijdlijn') and 'Fills oefenen' in g.inner_text('#vorige'));g.screenshot(path='/tmp/lv-k.png')
    # fout bij opslaan
    g.evaluate("window.FAIL='lessons:insert'");g.fill('#lesN','niet kwijt');g.click('#fLes button.pri');g.wait_for_timeout(100);ok('tekst blijft bij fout',g.input_value('#lesN')=='niet kwijt' and 'Mislukt' in g.inner_text('#lm'));g.evaluate("window.FAIL=null");g.fill('#lesN','')
    # tweede leerling, zelfde pdf
    g.click('[data-hoofd=num]');g.fill('#aZoek','army seven');g.click('[data-act=geef]');g.check('#fGeef [value=s2]');up=g.evaluate('UP.length');g.screenshot(path='/tmp/lv-d.png');g.click('#fGeef .pri');g.wait_for_function('DB.songs.length===3');ok('zelfde PDF hergebruikt',g.evaluate('UP.length')==up)
    # nieuwe pdf en nieuwere versie
    g.wait_for_timeout(1300);g.evaluate("async()=>{await zet('Nummers PDF','Toto - Rosanna.pdf');await zet('Nummers PDF','The White Stripes - Seven Nation Army.pdf');window.dispatchEvent(new Event('focus'))}");g.wait_for_function('DB.catalog.length===5');g.wait_for_selector('[data-act=nieuwer]')
    g.click('[data-act=nieuwer]');g.wait_for_function("UP.some(x=>x[0]==='weg')");ok('nieuwe versie vervangt',g.locator('[data-act=nieuwer]').count()==0)
    g.fill('#aZoek','queen');g.click('[data-act=zicht]');g.wait_for_timeout(50);ok('verborgen',any(not x['zichtbaar'] for x in db('catalog')))
    # voorbeeld
    g.click('[data-hoofd=leerling]');g.click('.uitleg summary');g.screenshot(path='/tmp/lv-h.png');n=len(db('songs'));g.click('#vb');fr=g.frame_locator('#vbVak iframe');fr.locator('[data-kies]').first.click();g.wait_for_timeout(200)
    ok('voorbeeld toont pagina en slaat niets op','niets' in fr.locator('#vbMeld').inner_text() and fr.locator('text=Op je lijst').count()>0 and len(g.evaluate('JSON.parse(sessionStorage.DB).songs'))==n);ok('leerling: vorige les boven, rest in tijdlijn','Tweede les' in fr.locator('#vorige').inner_text() and 'Fills oefenen' in fr.locator('#vorige').inner_text() and 'Aangepast' in fr.locator('#tijdlijn').inner_text());fr.locator('#vorige').scroll_into_view_if_needed();g.screenshot(path='/tmp/lv-i.png');g.click('[data-br=""]');g.wait_for_timeout(100);g.screenshot(path='/tmp/lv-j.png');g.click('#vbX');g.wait_for_timeout(100);ok('voorbeeld sluit',g.locator('#vbVak').count()==0)
    # leerling
    g.goto('about:blank');g.goto(U+'#/l/'+'b'*30);g.wait_for_selector('[data-kies]');t=g.inner_text('#kL');ok('leerling ziet titels, verborgen niet','Rosanna' in t and 'Queen' not in t and 'Op je lijst' in t)
    g.fill('#kQ','toto');g.click('[data-kies]');g.wait_for_selector('#wens >> text=Rosanna');g.screenshot(path='/tmp/lv-e.png',full_page=True)
    m=c.new_page();m.set_viewport_size({'width':390,'height':844})
    g.set_viewport_size({'width':390,'height':844});ok('geen zijwaarts scrollen mobiel',g.evaluate('document.documentElement.scrollWidth<=390'))
    g.set_viewport_size({'width':1280,'height':1000});g.goto('about:blank');g.goto(U);g.wait_for_selector('#fLes');g.set_viewport_size({'width':390,'height':844});ok('docent mobiel past',g.evaluate('document.documentElement.scrollWidth<=390'));g.set_viewport_size({'width':1280,'height':1000});g.click('[data-stu=s2]');g.click('[data-tab=nummers]');g.click('[data-act=pdfdelen]');g.wait_for_function("DB.songs.every(x=>x.sheet_id)");ok('Deel PDF bij gekozen wens',True);g.screenshot(path='/tmp/lv-f.png')
    ok('geen JS fouten '+str(err),not err)
