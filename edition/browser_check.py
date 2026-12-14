"""Exercise the checked-in file edition or a deployed HTTPS book with a fresh browser profile."""

from __future__ import annotations

import argparse
import json
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import expect, sync_playwright

from notebook import YOUTUBE
from web.build import BOOK, JOURNAL, ROUTES

CAMERAS = json.loads((JOURNAL / 'cameras.json').read_text(encoding='utf8'))
PLAYER = 'https://www.youtube-nocookie.com/embed/' + YOUTUBE.rsplit('/', 1)[1]
WIDTHS = [320, 390, 740, 768, 960, 961, 1024, 1280, 1440, 1920]
FRAME_BROWSER = '''async () => {
  await document.fonts.ready;
  const html=document.documentElement, header=document.querySelector('.mast');
  const overflow=html.scrollWidth-html.clientWidth;
  if (overflow>1 || header.scrollWidth>html.clientWidth+1)
    return [location.pathname,innerWidth,overflow,header.scrollWidth];
  const fonts = Array.from(document.fonts);
  return fonts.filter(f=>f.status==='error').map(f=>f.family);
}'''


def run(browser, origin, live, proofs):
    server = origin is not None
    if server:
        if urlsplit(origin).scheme != 'https':
            raise ValueError('Use the deployed HTTPS origin or omit --origin for the local edition.')
        base = origin.rstrip('/') + '/'
    else:
        base = BOOK.as_uri() + '/'
    page = browser.new_page(viewport={'width': 1366, 'height': 860}, reduced_motion='reduce')
    page.set_default_timeout(10000)
    requests = []
    faults = []
    page.on('request', lambda req: requests.append(req.url))
    page.on('pageerror', lambda err: faults.append(str(err)))
    page.on(
        'response',
        lambda r: (
            faults.append(f'{r.status} {r.url}') if r.status >= 400 and r.url.startswith(base) else None
        ),
    )
    if proofs:
        proofs.mkdir(parents=True, exist_ok=True)

    def until(expression):
        # Wait inside an ordinary function. The serving policy forbids string evaluation.
        page.evaluate(
            '''() => new Promise((resolve, reject) => {
            const start = performance.now();
            const frame = () => {
                if ('''
            + expression
            + ''') {resolve(true);return;}
                if (performance.now()-start > 10000) {reject(new Error('Media did not advance'));return;}
                requestAnimationFrame(frame);
            };
            frame();
        })'''
        )

    def visit(slug='', anchor=''):
        url = base + (slug + '/' if slug else '') + ('' if server else 'index.html')
        response = page.goto(url + ('#' + anchor if anchor else ''), wait_until='load')
        if server and response is not None:
            assert response.status == 200
            assert 'strict-origin-when-cross-origin' in response.headers['referrer-policy']
            assert 'www.youtube-nocookie.com' in response.headers['content-security-policy']
            assert page.locator('[data-stream]').count() == 1
        until("document.documentElement.classList.contains('js')")
        assert page.locator('video,audio,iframe').count() == 0

    def capture(name):
        if not proofs:
            return
        page.evaluate('document.fonts.ready')
        page.screenshot(path=str(proofs / (name + '.jpg')), type='jpeg', quality=88, animations='disabled')

    def click(selector):
        page.locator(selector).first.click()

    def change(selector, value):
        page.locator(selector).evaluate(
            """(el,value)=>{el.value=value;
            for (const name of ['input','change'])el.dispatchEvent(new Event(name,{bubbles:true}));}""",
            str(value),
        )

    for slug in sorted(ROUTES):
        visit(slug)
        for width in WIDTHS:
            page.set_viewport_size({'width': width, 'height': 844 if width < 750 else 900})
            check = page.evaluate(FRAME_BROWSER)
            assert not check, (slug, check)
            if width in (390, 1440):
                capture(f'{slug or "front"}-{width}')
        assert not faults, faults
    assert all(url.startswith(base) or url.startswith(('data:', 'blob:')) for url in requests), set(
        urlsplit(url).netloc for url in requests
    )
    assert not any(
        url.endswith(('.mp4', '.flac', '.m4a', '.pdf', '.blend')) or '/reels/' in url for url in requests
    )
    print(
        len(ROUTES) * len(WIDTHS),
        'layout checks · no third parties or streaming media before interaction',
        flush=True,
    )

    page.set_viewport_size({'width': 390, 'height': 844})
    visit()
    click('.menu-trigger')
    expect(page.locator('#navigation')).to_be_visible()
    page.keyboard.press('Escape')
    expect(page.locator('#navigation')).to_be_hidden()
    click('.register summary')
    click('.register a[href="#repairs"]')
    expect(page.locator('#repairs h2')).to_be_in_viewport()
    change('#repairs input', 82)
    assert page.locator('#repairs .comparison').evaluate("e=>e.style.getPropertyValue('--split')") == '82%'
    click('#repairs a[data-photo]')
    expect(page.locator('#loupe')).to_be_visible()
    click('#detail-size')
    page.keyboard.press('Escape')
    expect(page.locator('#loupe')).to_be_hidden()
    page.set_viewport_size({'width': 1280, 'height': 800})

    # The real iframe only opens for one deliberate screening. Other tests stop at its URL.
    if server and not live:
        page.route('https://www.youtube-nocookie.com/**', lambda r: r.abort())
    before = len(requests)
    click('.cover .ticket')
    expect(page.locator('#theatre')).to_be_visible()
    if server:
        expect(page.locator('#screen iframe')).to_have_count(1)
        frame = page.locator('#screen iframe')
        assert frame.get_attribute('src').startswith(PLAYER + '?')
        assert frame.get_attribute('referrerpolicy') == 'strict-origin-when-cross-origin'
        if live:
            player = frame.element_handle().content_frame()
            try:
                movie = player.locator('video').first
                expect(movie).to_have_js_property('paused', False, timeout=20000)
                expect(movie).to_have_js_property('readyState', 4, timeout=15000)
                duration, first = movie.evaluate('v=>[v.duration,v.currentTime]')
                assert abs(duration - 180) < 1, duration
                second = movie.evaluate('''v=>new Promise((resolve,reject)=>{
                    const limit=setTimeout(()=>reject(new Error('Player did not advance')),8000);
                    v.addEventListener('timeupdate',()=>{clearTimeout(limit);resolve(v.currentTime);},{once:true});
                })''')
                assert second > first, (first, second)
                print(
                    'The signed-out YouTube player is advancing ·',
                    duration,
                    'seconds',
                    flush=True,
                )
            except Exception:
                capture('youtube-failure')
                print('Player response', player.locator('body').inner_text()[:350])
                raise
            capture('youtube')
            page.route('https://www.youtube-nocookie.com/**', lambda r: r.abort())
        assert not any(u.startswith(base) and u.endswith('.mp4') for u in requests[before:])
        click('#switch')
        expect(page.locator('#screen iframe')).to_have_count(0)
    else:
        expect(page.locator('#switch')).to_be_hidden()
    until("document.querySelector('#screen video')?.currentTime > .15")
    page.evaluate("document.querySelector('#screen video').textTracks[0].mode='showing'")
    until("document.querySelector('#screen video').textTracks[0].cues?.length===39")
    capture('local-screen')
    page.keyboard.press('Escape')
    expect(page.locator('#theatre')).to_be_hidden()
    expect(page.locator('#screen>*')).to_have_count(0)
    # A timed screening must leave the reader at the comparison they opened it from.
    page.locator('#repairs').evaluate("s=>s.scrollIntoView({behavior:'instant'})")
    click('#repairs .moment')
    expect(page.locator('#external')).to_have_attribute('href', YOUTUBE + '?t=105')
    if server:
        assert '&start=105' in page.locator('#screen iframe').get_attribute('src')
        click('#switch')
    until("document.querySelector('#screen video')?.currentTime >= 105.05")
    assert page.locator('#screen video').evaluate('v=>v.currentTime') < 109
    page.keyboard.press('Escape')
    expect(page.locator('#repairs .moment')).to_be_in_viewport()
    expect(page.locator('#screen>*')).to_have_count(0)
    for slug in [
        'watch',
        'story',
        'screening-room',
        'camera-book',
        'listen',
        'after',
        'credits',
        'production',
        'brief',
    ]:
        visit(slug)
        click('.mast-film')
        expect(page.locator('#screen ' + ('iframe' if server else 'video'))).to_have_count(1)
        click('#theatre [data-close]')
        expect(page.locator('#screen>*')).to_have_count(0)
    visit('screening-room')
    for key in ['flight', 'passenger', 'coronet']:
        click('[data-film="' + key + '"]')
        until("document.querySelector('#screen video')?.currentTime > 0")
        assert page.locator('#screen video').get_attribute('src').endswith(key + '.mp4')
        page.keyboard.press('Escape')
    print(
        'Player, close, source switch, 39 feature captions and all three early screenings passed',
        flush=True,
    )
    visit('story', 'page-4')
    for i in range(4, 15):
        figure = page.locator('.story-pages figure:visible')
        expect(figure).to_have_id('page-' + str(i))
        figure.locator('img').evaluate('i=>i.decode()')
        page.keyboard.press('ArrowRight')
    expect(page.locator('#page-next')).to_be_disabled()
    click('#page-back')
    expect(page.locator('#page-13')).to_be_visible()
    visit('camera-book', 'coronet')
    click('#grid-toggle')
    click('#all-shots a[href="#jewel"]')
    for n, c in enumerate(CAMERAS):
        expect(page.locator('#shot-title')).to_have_text(c['title'])
        expect(page.locator('#screen-shot')).to_have_attribute('data-at', str((c['first'] - 1) // 24))
        expect(page.locator('#listen-cue')).to_have_attribute(
            'href', ('../listen/' if server else '../listen/index.html') + '#frame-' + str(c['frame'])
        )
        page.evaluate('Promise.all(["model","original"].map(id=>document.getElementById(id).decode()))')
        assert page.locator('#set-file').is_visible() == (c['slug'] in ('eclipse', 'lanterns', 'jewel'))
        if n < 30:
            page.keyboard.press('ArrowRight')
    expect(page.locator('#next')).to_be_disabled()
    visit('camera-book', 'coronet')
    for value in [100, 0, 44]:
        click(f'[data-split="{value}"]')
        expect(page.locator('#camera-proof input')).to_have_value(str(value))
    before = len(requests)
    click('#loop')
    until(
        "document.querySelector('#loop-stage video')?.readyState>=2 && Number(document.getElementById('frame').value)>2533"
    )
    click('#pause-loop')
    change('#frame', 2627)
    click('#frame-next')
    expect(page.locator('#frame')).to_have_value('2628')
    click('#frame-back')
    until("!document.querySelector('#loop-stage video').seeking")
    expect(page.locator('#frame')).to_have_value('2627')
    sec = page.locator('#loop-stage video').evaluate('e=>e.currentTime')
    assert abs(sec - ((2627 - (2531 if server else 1) + 0.15) / 24)) < 0.003, sec
    if server:
        assert any(u.endswith('cuts/coronet.mp4') for u in requests[before:])
        assert not any(u.endswith('SixFeetOfSummer.mp4') for u in requests[before:])
    capture('frame-2627')
    click('#sound')
    assert not page.locator('#loop-stage video').evaluate('e=>e.muted')
    click('#loop')
    expect(page.locator('#loop-stage video')).to_have_count(0)
    click('#listen-cue')
    page.wait_for_url("**/#frame-2627" if server else "**/index.html#frame-2627")
    until("Math.abs(document.getElementById('seek').value - 109.41667)<.01")
    print(
        'Story navigation, 31 pairs of photographs, single-frame stepping and exact listening cue passed',
        flush=True,
    )

    visit('listen', 'towers')
    change('#seek', 20.2)
    click('#play-audio')
    until("document.getElementById('seek').value>20.54")
    assert page.locator('#cue').input_value() == 'stairs'
    for mode in ['rain', 'strings', 'mix']:
        click(f'[data-mix="{mode}"]')
        expect(page.locator(f'[data-mix="{mode}"]')).to_have_attribute('aria-pressed', 'true')
    click('#loop-passage')
    change('#seek', 37.35)
    until("document.getElementById('seek').value<22")
    assert page.locator('#cue').input_value() == 'stairs'
    click('#play-audio')
    expect(page.locator('#play-audio')).to_have_text('Play')
    click('#next-bar')
    click('#prior-bar')
    page.locator('#cue').select_option('coronet')
    click('#play-audio')
    until("document.getElementById('seek').value>105.6")
    click('.mast-film')
    expect(page.locator('#play-audio')).to_have_text('Play')
    page.keyboard.press('Escape')
    visit('after', 'tea')
    for take in ('strings', 'china', 'both'):
        click(f'[data-duet="{take}"]')
        expect(page.locator('.drops .strike')).to_have_count(1)
        if take == 'both':
            capture('answer')
        click(f'[data-duet="{take}"]')
        expect(page.locator('.drops .strike')).to_have_count(0)
    assert not faults, faults
    print(
        'Synchronous passage change, native loop, stem controls, player handover and all four-note comparisons passed',
        flush=True,
    )
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--origin')
    parser.add_argument('--browser', choices=['chromium', 'webkit', 'firefox'], default='chromium')
    parser.add_argument('--live', action='store_true', help='Open the real signed-out YouTube embed once')
    parser.add_argument('--proofs', type=Path)
    args = parser.parse_args()
    with sync_playwright() as engine:
        browser = getattr(engine, args.browser).launch()
        try:
            run(browser, args.origin, args.live, args.proofs)
        finally:
            browser.close()
