// ◆デバッグ用
//WSHShell.Popup("Popup", 0, "WaitPopup", 0);

var WSHShell = new ActiveXObject("WScript.Shell");

// ◆Title整形(バージョンによって先頭に空白があったりなかったり。)
GrepReplace('. Tips of ImageJ, TiddlyWiki, Programing and so on', '', '*.html', 'C:\\hp', 287548, 99);

// ◆Subtitle追加
GrepReplace('</a>.* (January|February|March|April|May|June|July|August|September|October|November|December) .* at .*(am|pm)', '</a>Tips of ImageJ, TiddlyWiki, and so on', 'index*.html', 'C:\\hp', 287548, 99);

// ◆index.html
GrepReplace('<head>', '<head><link rel=\"alternate\" hreflang=\"ja\" href=\"https://waku-take-a.github.io\" /><meta name=\"description\" content=\"Tips of ImageJ, TiddlyWiki, and so on. Examples are ImageJ macros, ImageJ plugins using OpenCV, practices of TiddlyWiki.\" />', 'index.html', 'C:\\hp', 287548, 99);

GrepReplace('<title>index: WAKU-TAKE-A  PROGRAM', '<title>Home: WAKU-TAKE-A PROGRAM -- ImageJ、TiddlyWiki、統計解析R、プログラミングなどの記事.', 'index.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">index</h2>', '<h2 class=\"tc-title\">WAKU-TAKE-A PROGRAM</h2>', 'index.html', 'C:\\hp', 287548, 99);

// ◆ImageJ.html
GrepReplace('<title>ImageJ: WAKU-TAKE-A  PROGRAM', '<title>ImageJ: WAKU-TAKE-A PROGRAM -- ImageJの記事（ImageJのマクロ、ImageJのプラグイン）', 'ImageJ.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">ImageJ</h2>', '<h2 class=\"tc-title\">ImageJの記事</h2>', 'ImageJ.html', 'C:\\hp', 287548, 99);

// ◆Programming.html(バージョンが変わったら<title>改行が。)
GrepReplace('<title>Programming: WAKU-TAKE-A  PROGRAM', '<title>Programming: WAKU-TAKE-A PROGRAM -- プログラミングの記事（C++、C#）', 'Programming.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">Programming</h2>', '<h2 class=\"tc-title\">プログラミングの記事</h2>', 'Programming.html', 'C:\\hp', 287548, 99);

// ◆TiddlyWiki.html
GrepReplace('<title>TiddlyWiki: WAKU-TAKE-A  PROGRAM', '<title>TiddlyWiki: WAKU-TAKE-A PROGRAM -- TiddlyWikiの記事', 'TiddlyWiki.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">TiddlyWiki</h2>', '<h2 class=\"tc-title\">TiddlyWikiの記事</h2>', 'TiddlyWiki.html', 'C:\\hp', 287548, 99);

// ◆R.html
GrepReplace('<title>R: WAKU-TAKE-A  PROGRAM', '<title>R: WAKU-TAKE-A PROGRAM -- Rの記事', 'R.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">R</h2>', '<h2 class=\"tc-title\">Rの記事</h2>', 'R.html', 'C:\\hp', 287548, 99);

// ◆AsciiDoc.html
GrepReplace('<title>AsciiDoc: WAKU-TAKE-A  PROGRAM', '<title>AsciiDoc: WAKU-TAKE-A PROGRAM -- AsciiDocの記事（asciidoctor、PDF出力）', 'AsciiDoc.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">AsciiDoc</h2>', '<h2 class=\"tc-title\">AsciiDocの記事</h2>', 'AsciiDoc.html', 'C:\\hp', 287548, 99);

GrepReplace('AsciiDoc_Sample終わり', '<div class=\"paragraph\"><p><a href=\"https://waku-take-a.github.io/index.html\">Homeへ</a><br><a href=\"https://waku-take-a.github.io/AsciiDoc.html\">AsciiDocの記事Topへ</a><br>本ページはAsciiDocで作成しました。<br>★★★responsive_ja★★★</p>', '*.html', 'C:\\hp', 287548, 99);

// ◆IronPython.html
GrepReplace('<title>IronPython: WAKU-TAKE-A  PROGRAM', '<title>IronPython: WAKU-TAKE-A PROGRAM -- IronPythonの記事', 'IronPython.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">IronPython</h2>', '<h2 class=\"tc-title\">IronPythonの記事</h2>', 'IronPython.html', 'C:\\hp', 287548, 99);

// ◆AppInventor.html
GrepReplace('<title>AppInventor: WAKU-TAKE-A  PROGRAM', '<title>AppInventor: WAKU-TAKE-A PROGRAM -- AppInventorの記事', 'AppInventor.html', 'C:\\hp', 287548, 99);

GrepReplace('<h2 class=\"tc-title\">AppInventor</h2>', '<h2 class=\"tc-title\">AppInventorの記事</h2>', 'AppInventor.html', 'C:\\hp', 287548, 99);

// ◆Analytics and Adsense
GrepReplace('★★★responsive_ja★★★', '', '*.html', 'C:\\hp', 287548, 99);

GrepReplace('<head>', '<head><!-- Global site tag (gtag.js) - Google Analytics --><script async src=\"https://www.googletagmanager.com/gtag/js?id=UA-80755908-2\"></script><script>  window.dataLayer = window.dataLayer || [];  function gtag(){dataLayer.push(arguments);}  gtag(\'js\', new Date());  gtag(\'config\', \'UA-80755908-2\');</script><script async src=\"https://pagead2.googlesyndication.com/pagead/js/adsbygoogle.js?client=ca-pub-6163695023100481\" crossorigin=\"anonymous\"></script>', '*.html', 'C:\\hp', 287548, 99);
