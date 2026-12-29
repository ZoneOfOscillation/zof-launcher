# Копия постов канала для лаунчера. Запускается сама раз в полчаса, руками трогать не нужно.
import hashlib, html, json, os, re, sys, urllib.request

CHANNEL = sys.argv[1]
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'ZoF-Launcher/1.0', 'Accept-Language': 'ru'}), timeout=40).read()

page = get('https://t.me/s/' + CHANNEL).decode('utf8'); posts = []; keep = set(); os.makedirs('news', exist_ok=True)
for m in reversed(page.split('<div class="tgme_widget_message_wrap')[1:]):
    pid = re.search(r'data-post="([^"]+)"', m); when = re.search(r'<time[^>]*datetime="([^"]+)"', m)
    if not pid or not when: continue
    text = re.search(r'js-message_text"[^>]*>(.*?)</div>', m, re.S); text = text.group(1) if text else ''
    text = html.unescape(re.sub(r'<[^>]+>', '', re.sub(r'<br\s*/?>', '\n', text))); text = re.sub(r'\n{3,}', '\n\n', text).strip()
    photo = re.search(r"tgme_widget_message_photo_wrap[^>]*background-image:url\('([^']+)", m); video = re.search(r"tgme_widget_message_video_thumb\"[^>]*background-image:url\('([^']+)", m); src = photo or video
    if not text and not src: continue
    name = ''
    if src:
        name = 'news/' + hashlib.sha1((pid.group(1) + ('v' if not photo else '')).encode()).hexdigest()[:12] + '.jpg'
        try:
            if not os.path.exists(name): open(name, 'wb').write(get(src.group(1)))
            keep.add(os.path.basename(name))
        except Exception as e: print('no photo', pid.group(1), e); name = ''
    posts.append({'text': text, 'photo': name, 'video': bool(video and not photo), 'url': 'https://t.me/' + pid.group(1), 'time': when.group(1)})
if posts:
    for f in os.listdir('news'):
        if f not in keep: os.remove('news/' + f)
    json.dump({'posts': posts[:15]}, open('news.json', 'w', encoding='utf8'), ensure_ascii=False, indent=1)
print(len(posts), 'posts')
