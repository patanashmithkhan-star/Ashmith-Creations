import argparse
import os
import uvicorn

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--host",default="127.0.0.1")
    parser.add_argument("--port",type=int,default=8000)
    parser.add_argument("--strictPort",action="store_true")
    args=parser.parse_args()
    os.environ.setdefault("APP_ORIGIN",f"http://{args.host}:{args.port}")
    uvicorn.run("app.asgi:app",host=args.host,port=args.port,access_log=False,proxy_headers=False)

if __name__=="__main__":main()
