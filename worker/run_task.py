import json, os, time, urllib.request
OLLAMA="http://127.0.0.1:11434"
MODEL="qwen3:4b"

def wait_for_ollama():
    for _ in range(60):
        try: urllib.request.urlopen(OLLAMA+"/api/tags",timeout=2);return
        except Exception: time.sleep(2)
    raise RuntimeError("Ollama did not start")

def generate(prompt):
    body={"model":MODEL,"stream":False,"think":True,"options":{"temperature":0.3,"num_ctx":8192},
          "messages":[{"role":"system","content":"Eres Qwen Amplifier, asistente de ingeniería de software. Analiza requisitos, declara supuestos, propone pasos verificables y ofrece soluciones concretas. No afirmes haber ejecutado pruebas que no ejecutaste."},
                      {"role":"user","content":prompt}]}
    req=urllib.request.Request(OLLAMA+"/api/chat",data=json.dumps(body).encode(),headers={"Content-Type":"application/json"})
    with urllib.request.urlopen(req,timeout=1800) as response: data=json.loads(response.read().decode())
    msg=data.get("message",{})
    return {"answer":msg.get("content",""),"thinking":msg.get("thinking",""),"model":MODEL,
            "total_duration_ns":data.get("total_duration"),"prompt_eval_count":data.get("prompt_eval_count"),"eval_count":data.get("eval_count")}

if __name__=="__main__":
    task=os.environ.get("QWEN_TASK","")
    if not task: raise SystemExit("QWEN_TASK is empty")
    wait_for_ollama();result=generate(task);os.makedirs("output",exist_ok=True)
    with open("output/result.json","w",encoding="utf-8") as f: json.dump(result,f,ensure_ascii=False,indent=2)
    print("Qwen task completed.")
