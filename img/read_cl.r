##クリップボードの読み込み
read.cl<-function(header=T)
{
	read.delim("clipboard",header)
}
