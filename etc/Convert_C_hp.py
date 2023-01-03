# バージョンが異なると、変化します。
# ★★★の部分です。

import glob
import re
import csv
import os

files = glob.glob('c:/hp/*.html')

print("【整形】")

for file in files:
    print(file)
    with open(file, 'r', encoding='utf-8') as fr:
        strFr = fr.read()  
    # Title整形
    #★★★
    pattern01 = re.compile('...Tips of ImageJ, TiddlyWiki, Programing and so on')
    strFr = re.sub(pattern01, '', strFr)
    pattern01 = re.compile('AsciiDoc_Sample終わり')
    strFr = re.sub(pattern01, '<div class=\"paragraph\"><p><a href=\"https://waku-take-a.github.io/index.html\">Homeへ</a><br><a href=\"https://waku-take-a.github.io/AsciiDoc.html\">AsciiDocの記事Topへ</a><br>本ページはAsciiDocで作成しました。', strFr)
    pattern_head = re.compile('<head>(?!.....Global site tag)')
    # index.html
    if file.endswith('index.html'):
        #★★★
        pattern02 = re.compile('</a>.* (January|February|March|April|May|June|July|August|September|October|November|December) .* at .*(am|pm)')
        strFr = re.sub(pattern02, '</a>Tips of ImageJ, TiddlyWiki, and so on', strFr)
        strFr = re.sub(pattern_head, '<head><!-- Global site tag (gtag.js) - Google Analytics --><script async src=\"https://www.googletagmanager.com/gtag/js?id=UA-80755908-2\"></script><script>  window.dataLayer = window.dataLayer || [];  function gtag(){dataLayer.push(arguments);}  gtag(\'js\', new Date());  gtag(\'config\', \'UA-80755908-2\');</script><script async src=\"https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6163695023100481\" crossorigin=\"anonymous\"></script><link rel=\"alternate\" hreflang=\"ja\" href=\"https://waku-take-a.github.io\" /><meta name=\"description\" content=\"Tips of ImageJ, TiddlyWiki, and so on. Examples are ImageJ macros, ImageJ plugins using OpenCV, practices of TiddlyWiki.\" />', strFr)
        pattern04 = re.compile('<title>index: WAKU-TAKE-A  PROGRAM')
        strFr = re.sub(pattern04, '<title>Home: WAKU-TAKE-A PROGRAM -- ImageJ、TiddlyWiki、統計解析R、プログラミングなどの記事.', strFr)
        pattern05 = re.compile('<h2 class=\"tc-title\">index</h2>')
        strFr = re.sub(pattern05, '<h2 class=\"tc-title\">WAKU-TAKE-A PROGRAM</h2>', strFr)
    # Head
    strFr = re.sub(pattern_head, '<head><!-- Global site tag (gtag.js) - Google Analytics --><script async src=\"https://www.googletagmanager.com/gtag/js?id=UA-80755908-2\"></script><script>  window.dataLayer = window.dataLayer || [];  function gtag(){dataLayer.push(arguments);}  gtag(\'js\', new Date());  gtag(\'config\', \'UA-80755908-2\');</script><script async src=\"https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6163695023100481\" crossorigin=\"anonymous\"></script>', strFr)       
    # 書込み
    with open(file, 'w', encoding='utf-8') as fw:
        fw.write(strFr)

# Convert titles
print("【タイトル変換】")

with open(os.path.dirname(__file__) + '/convert_title.csv', encoding='utf-8') as fcsv:
    reader = csv.DictReader(fcsv)
    dcts = [row for row in reader]

for dct in dcts:
    file = 'c:/hp/' + dct['filename'] + ".html"
    print(file)
    with open(file, 'r', encoding='utf-8') as fr:
        strFr = fr.read()      
    pattern14 = re.compile('<title>' + dct['filename'])
    strFr = re.sub(pattern14, '<title>' + dct['title'], strFr)
    pattern15 = re.compile('<h2 class="tc-title">' + dct['filename'])
    strFr = re.sub(pattern15, '<h2 class="tc-title">' + dct['title'], strFr)
    with open(file, 'w', encoding='utf-8') as fw:
        fw.write(strFr)

    
