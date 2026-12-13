import json
s=open("app_src.html").read()
s=s.replace("__DATA__",open("data.json").read()).replace("__WHO__",open("who.json").read()).replace("__MODEL__",open("model_int8.json").read()).replace("__SAMPLES__",open("samples.json").read())
open("PoshanLekha_Demo.html","w").write(s); print(len(s)//1024,"KB")
