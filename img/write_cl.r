##クリップボードへの書込み
write.cl<-function(obj=NULL,
col.names=T,
envir = as.environment(pos), inherits = FALSE ,pos=-1, all.names = FALSE)
{

  if(is.null(obj)){
  
    obj.list<-.Internal(ls(envir, all.names))
    obj.list<-as.character(obj.list)
    obj.select<-select.list(obj.list,preselect=obj.list[1])
    if(obj.select==""){stop("\n処理をキャンセルしました")}
    write.table(
    eval(parse(text=obj.select)),
    "clipboard",col.names=col.names,row.names=F,quote=F,sep="\t")
    
  }else{
  
    write.table(obj,"clipboard",col.names=col.names,row.names=F,quote=F,sep="\t")
  
  }

  return(T)

}