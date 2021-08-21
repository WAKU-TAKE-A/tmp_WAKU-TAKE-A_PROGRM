//var WSHShell = new ActiveXObject("WScript.Shell");

// Title整形
GrepReplace(' . Tips of ImageJ, TiddlyWiki, Programing and so on', '', '*.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("Title整形", 0, "WaitPopup", 0);

// Subtitle追加
GrepReplace('</a>.* (January|February|March|April|May|June|July|August|September|October|November|December) .* at .*(am|pm)', '</a>Tips of ImageJ, TiddlyWiki, and so on', 'index*.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("Finish!", 0, "WaitPopup", 0);

// 改行削除
GrepReplace('\n', '', 'index.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_index.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'ImageJ.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_ImageJ.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'Programming.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_Programming.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'TiddlyWiki.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_TiddlyWiki.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'R.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_R.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'AsciiDoc.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_AsciiDoc.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'IronPython.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_IronPython.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'AppInventor.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("改行削除_AppInventor.html", 0, "WaitPopup", 0);

// index.html
GrepReplace('<head>', '<head><link rel=\"alternate\" hreflang=\"ja\" href=\"https://waku-take-a.github.io\" /><meta name=\"description\" content=\"Tips of ImageJ, TiddlyWiki, and so on. Examples are ImageJ macros, ImageJ plugins using OpenCV, practices of TiddlyWiki.\" /><script>  (function(i,s,o,g,r,a,m){i[\'GoogleAnalyticsObject\']=r;i[r]=i[r]||function(){  (i[r].q=i[r].q||[]).push(arguments)},i[r].l=1*new Date();a=s.createElement(o),  m=s.getElementsByTagName(o)[0];a.async=1;a.src=g;m.parentNode.insertBefore(a,m)  })(window,document,\'script\',\'https://www.google-analytics.com/analytics.js\',\'ga\');  ga(\'create\', \'UA-80755908-2\', \'auto\');  ga(\'send\', \'pageview\');</script>', 'index.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("index.html_1", 0, "WaitPopup", 0);

GrepReplace('<title>index: WAKU-TAKE-A  PROGRAM</title>', '<title>Home: WAKU-TAKE-A PROGRAM -- ImageJ、TiddlyWiki、統計解析R、プログラミングなどの記事.</title>', 'index.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("index.html_2", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">index</h2>', '<h2 class=\"tc-title\">WAKU-TAKE-A PROGRAM</h2>', 'index.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("index.html_3", 0, "WaitPopup", 0);

// ImageJ.html
GrepReplace('<title>ImageJ: WAKU-TAKE-A  PROGRAM</title>', '<title>ImageJ: WAKU-TAKE-A PROGRAM -- ImageJの記事（ImageJのマクロ、ImageJのプラグイン）</title>', 'ImageJ.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("ImageJ.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">ImageJ</h2>', '<h2 class=\"tc-title\">ImageJの記事</h2>', 'ImageJ.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("ImageJ.html_2", 0, "WaitPopup", 0);

// Programming.html
GrepReplace('<title>Programming: WAKU-TAKE-A  PROGRAM</title>', '<title>Programming: WAKU-TAKE-A PROGRAM -- プログラミングの記事（C++、C#）</title>', 'Programming.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("Programming.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">Programming</h2>', '<h2 class=\"tc-title\">プログラミングの記事</h2>', 'Programming.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("Programming.html_2", 0, "WaitPopup", 0);

// TiddlyWiki.html
GrepReplace('<title>TiddlyWiki: WAKU-TAKE-A  PROGRAM</title>', '<title>TiddlyWiki: WAKU-TAKE-A PROGRAM -- TiddlyWikiの記事</title>', 'TiddlyWiki.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("TiddlyWiki.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">TiddlyWiki</h2>', '<h2 class=\"tc-title\">TiddlyWikiの記事</h2>', 'TiddlyWiki.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("TiddlyWiki.html_2", 0, "WaitPopup", 0);

// R.html
GrepReplace('<title>R: WAKU-TAKE-A  PROGRAM</title>', '<title>R: WAKU-TAKE-A PROGRAM -- Rの記事</title>', 'R.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("R.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">R</h2>', '<h2 class=\"tc-title\">Rの記事</h2>', 'R.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("R.html_2", 0, "WaitPopup", 0);

// AsciiDoc.html
GrepReplace('<title>AsciiDoc: WAKU-TAKE-A  PROGRAM</title>', '<title>AsciiDoc: WAKU-TAKE-A PROGRAM -- AsciiDocの記事（asciidoctor、PDF出力）</title>', 'AsciiDoc.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("AsciiDoc.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">AsciiDoc</h2>', '<h2 class=\"tc-title\">AsciiDocの記事</h2>', 'AsciiDoc.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("AsciiDoc.html_2", 0, "WaitPopup", 0);

GrepReplace('AsciiDoc_Sample終わり', '<div class=\"paragraph\"><p><a href=\"https://waku-take-a.github.io/index.html\">Homeへ</a><br><a href=\"https://waku-take-a.github.io/AsciiDoc.html\">AsciiDocの記事Topへ</a><br>本ページはAsciiDocで作成しました。<br>★★★responsive_ja★★★</p>', '*.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("AsciiDoc.html_3", 0, "WaitPopup", 0);

// IronPython.html
GrepReplace('<title>IronPython: WAKU-TAKE-A  PROGRAM</title>', '<title>IronPython: WAKU-TAKE-A PROGRAM -- IronPythonの記事</title>', 'IronPython.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("IronPython.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">IronPython</h2>', '<h2 class=\"tc-title\">IronPythonの記事</h2>', 'IronPython.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("IronPython.html_2", 0, "WaitPopup", 0);

// AppInventor.html
GrepReplace('<title>AppInventor: WAKU-TAKE-A  PROGRAM</title>', '<title>AppInventor: WAKU-TAKE-A PROGRAM -- AppInventorの記事</title>', 'AppInventor.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("AppInventor.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">AppInventor</h2>', '<h2 class=\"tc-title\">AppInventorの記事</h2>', 'AppInventor.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("AppInventor.html_2", 0, "WaitPopup", 0);

// Adsense
GrepReplace('★★★responsive_ja★★★', '<script async src=\"//pagead2.googlesyndication.com/pagead/js/adsbygoogle.js\"></script><!-- responsive_ja --><ins class=\"adsbygoogle\"     style=\"display:block\"     data-ad-client=\"ca-pub-6163695023100481\"     data-ad-slot=\"5149997050\"     data-ad-format=\"horizontal\"></ins><script>(adsbygoogle = window.adsbygoogle || []).push({});</script>', '*.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("responsive_ja", 0, "WaitPopup", 0);

// 機械翻訳
//GrepReplace('</head>', '<div id=\"google_translate_element\"></div><script type=\"text/javascript\">function googleTranslateElementInit() {  new google.translate.TranslateElement({pageLanguage: \"ja\", includedLanguages: \"ar,en,es,zh-CN,zh-TW\", layout: google.translate.TranslateElement.InlineLayout.HORIZONTAL}, \"google_translate_element\");}</script><script type=\"text/javascript\" src=\"//translate.google.com/translate_a/element.js?cb=googleTranslateElementInit\"></script></head>', '*.html', 'C:\\hp', 287548, 99);
//GrepReplace('</head>', '<script src="//j.wovn.io/1" data-wovnio="key=mPELxu" async></script></head>', '*.html', 'C:\\hp', 287548, 99);
//WSHShell.Popup("機械翻訳", 0, "WaitPopup", 0);
