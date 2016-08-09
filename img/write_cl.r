write.cl<-function(obj=NULL, head=T)
{
  write.table(obj, "clipboard", col.names=head, row.names=F, quote=F, sep="\t")
}