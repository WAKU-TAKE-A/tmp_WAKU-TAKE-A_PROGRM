var WSHShell = new ActiveXObject("WScript.Shell");

// Title整形
GrepReplace(' . Tips of ImageJ, TiddlyWiki, Programing and so on', '', '*.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("Title整形", 0, "WaitPopup", 0);

// 改行削除
GrepReplace('\n', '', 'index.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("改行削除_index.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'index_en.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("改行削除_index_en.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'ImageJ.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("改行削除_ImageJ.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'ImageJ_en.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("改行削除ImageJ_en.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'Programming.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("改行削除_Programming.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'R.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("改行削除_R.html", 0, "WaitPopup", 0);

GrepReplace('\n', '', 'TiddlyWiki.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("改行削除_TiddlyWiki.html", 0, "WaitPopup", 0);

// index.html
GrepReplace('<head>', '<head><link rel=\"alternate\" hreflang=\"ja\" href=\"https://waku-take-a.github.io\" /><meta name=\"description\" content=\"Tips of ImageJ, TiddlyWiki, and so on. Examples are ImageJ macros, ImageJ plugins using OpenCV, practices of TiddlyWiki.\" /><script>  (function(i,s,o,g,r,a,m){i[\'GoogleAnalyticsObject\']=r;i[r]=i[r]||function(){  (i[r].q=i[r].q||[]).push(arguments)},i[r].l=1*new Date();a=s.createElement(o),  m=s.getElementsByTagName(o)[0];a.async=1;a.src=g;m.parentNode.insertBefore(a,m)  })(window,document,\'script\',\'https://www.google-analytics.com/analytics.js\',\'ga\');  ga(\'create\', \'UA-80755908-2\', \'auto\');  ga(\'send\', \'pageview\');</script>', 'index.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("index.html_1", 0, "WaitPopup", 0);

GrepReplace('<title>index: WAKU-TAKE-A  PROGRAM</title>', '<title>Home: WAKU-TAKE-A PROGRAM -- ImageJ、TiddlyWiki、統計解析R、プログラミングなどの記事.</title>', 'index.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("index.html_2", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">index</h2>', '<h2 class=\"tc-title\">WAKU-TAKE-A PROGRAM</h2>', 'index.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("index.html_3", 0, "WaitPopup", 0);

// index_en.html
GrepReplace('<title>index_en: WAKU-TAKE-A  PROGRAM</title>', '<title>Home: WAKU-TAKE-A PROGRAM</title>', 'index_en.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("index_en.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">index_en</h2>', '<h2 class=\"tc-title\">WAKU-TAKE-A PROGRAM</h2>', 'index_en.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("index_en.html_2", 0, "WaitPopup", 0);

// ImageJ.html
GrepReplace('<title>ImageJ: WAKU-TAKE-A  PROGRAM</title>', '<title>ImageJ: WAKU-TAKE-A PROGRAM -- ImageJの記事（ImageJのマクロ、ImageJのプラグイン）</title>', 'ImageJ.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("ImageJ.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">ImageJ</h2>', '<h2 class=\"tc-title\">ImageJの記事</h2>', 'ImageJ.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("ImageJ.html_2", 0, "WaitPopup", 0);

// ImageJ_en.html
GrepReplace('<title>ImageJ_en: WAKU-TAKE-A  PROGRAM</title>', '<title>ImageJ: WAKU-TAKE-A PROGRAM</title>', 'ImageJ_en.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("ImageJ_en.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">ImageJ_en</h2>', '<h2 class=\"tc-title\">ImageJ</h2>', 'ImageJ_en.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("ImageJ_en.html_2", 0, "WaitPopup", 0);

// Programming.html
GrepReplace('<title>Programming: WAKU-TAKE-A  PROGRAM</title>', '<title>Programming: WAKU-TAKE-A PROGRAM -- プログラミングの記事</title>', 'Programming.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("Programming.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">Programming</h2>', '<h2 class=\"tc-title\">プログラミングの記事</h2>', 'Programming.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("Programming.html_2", 0, "WaitPopup", 0);

// R.html
GrepReplace('<title>R: WAKU-TAKE-A  PROGRAM</title>', '<title>R: WAKU-TAKE-A PROGRAM -- 統計解析Rの記事</title>', 'R.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("R.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">R</h2>', '<h2 class=\"tc-title\">統計解析Rの記事</h2>', 'R.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("R.html_2", 0, "WaitPopup", 0);

// TiddlyWiki.html
GrepReplace('<title>TiddlyWiki: WAKU-TAKE-A  PROGRAM</title>', '<title>TiddlyWiki: WAKU-TAKE-A PROGRAM -- TiddlyWikiの記事</title>', 'TiddlyWiki.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("TiddlyWiki.html_1", 0, "WaitPopup", 0);

GrepReplace('<h2 class=\"tc-title\">TiddlyWiki</h2>', '<h2 class=\"tc-title\">TiddlyWikiの記事</h2>', 'TiddlyWiki.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("TiddlyWiki.html_2", 0, "WaitPopup", 0);

// Adsense
GrepReplace('★★★responsive_ja★★★', '<script async src=\"//pagead2.googlesyndication.com/pagead/js/adsbygoogle.js\"></script><!-- responsive_ja --><ins class=\"adsbygoogle\"     style=\"display:block\"     data-ad-client=\"ca-pub-6163695023100481\"     data-ad-slot=\"5149997050\"     data-ad-format=\"auto\"></ins><script>(adsbygoogle = window.adsbygoogle || []).push({});</script>', '*.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("responsive_ja", 0, "WaitPopup", 0);

GrepReplace('★★★responsive_en★★★', '<script async src=\"//pagead2.googlesyndication.com/pagead/js/adsbygoogle.js\"></script><!-- responsive_en --><ins class=\"adsbygoogle\"     style=\"display:block\"     data-ad-client=\"ca-pub-6163695023100481\"     data-ad-slot=\"3267161056\"     data-ad-format=\"auto\"></ins><script>(adsbygoogle = window.adsbygoogle || []).push({});</script>', '*.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("responsive_en", 0, "WaitPopup", 0);

// Subtitle
GrepReplace(' \\d+?th [A-Za-z]+? 20\\d+? at \\d+?:\\d+?.m', 'Tips of ImageJ, TiddlyWiki, and so on', 'index*.html', 'C:\\Users\\nishida\\Desktop\\GIT\\WAKU-TAKE-A.github.io', 287548, 99);
WSHShell.Popup("Finish!", 0, "WaitPopup", 0);

