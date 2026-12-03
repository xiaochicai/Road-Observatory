"""One command starts the local database, API, frontend and GPU worker."""
import argparse
import json
import os
import secrets
import subprocess
import sys
import time
import urllib.request
import webbrowser
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CREATE_NO_WINDOW = 0x08000000 if os.name == 'nt' else 0

def healthy():
    try:
        with urllib.request.urlopen('http://127.0.0.1:8765/api/health', timeout=2) as r:
            return json.load(r).get('status') == 'ok'
    except Exception:
        return False

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--no-browser', action='store_true')
    args = parser.parse_args()
    if healthy():
        print('Platform is already running: http://127.0.0.1:8765')
        if not args.no_browser:
            webbrowser.open('http://127.0.0.1:8765')
        return
    if os.name == 'nt':
        from windows_job import bind_descendants_to_launcher

        bind_descendants_to_launcher()
    for folder in ('data/config','data/logs','data/mysql'):
        (ROOT/folder).mkdir(parents=True,exist_ok=True)
    cfgfile = ROOT/'data/config/local.json'
    if not cfgfile.exists():
        cfg = dict(db_password=secrets.token_urlsafe(24))
        cfgfile.write_text(json.dumps(cfg),encoding='utf-8')
    cfg = json.loads(cfgfile.read_text(encoding='utf-8'))
    bins = ROOT/'runtime/mariadb-11.4.5-winx64/bin'
    if not bins.exists():
        raise RuntimeError('Missing portable database. See README.md.')
    datadir = ROOT/'data/mysql'
    if not (datadir/'mysql').exists():
        with (ROOT/'data/logs/database-setup.log').open('w') as log:
            subprocess.run([str(bins/'mariadb-install-db.exe'),'--datadir='+str(datadir), '--password='+cfg['db_password'], '--port=3307'],stdout=log,stderr=log,check=True,creationflags=CREATE_NO_WINDOW)
    processes=[]
    handles=[]
    try:
        db_log=(ROOT/'data/logs/database.log').open('a')
        handles.append(db_log)
        database=subprocess.Popen([str(bins/'mariadbd.exe'),'--no-defaults','--basedir='+str(bins.parent),'--datadir='+str(datadir),'--port=3307','--bind-address=127.0.0.1','--max-allowed-packet=64M','--innodb-buffer-pool-size=128M','--console'],stdout=db_log,stderr=db_log,creationflags=CREATE_NO_WINDOW)
        processes.append(database)
        import pymysql
        conn=None
        for _ in range(90):
            if database.poll() is not None:
                raise RuntimeError('Database failed to start; see data/logs/database.log. Port 3307 may be in use.')
            try:
                conn=pymysql.connect(host='127.0.0.1',port=3307,user='root',password=cfg['db_password'],autocommit=True)
                break
            except pymysql.Error:
                time.sleep(1)
        if not conn:
            raise RuntimeError('Database startup timed out')
        with conn:
            with conn.cursor() as cur:
                cur.execute('CREATE DATABASE IF NOT EXISTS vehicle_platform CHARACTER SET utf8mb4')
                cur.execute("CREATE USER IF NOT EXISTS 'platform'@'127.0.0.1' IDENTIFIED BY %s",(cfg['db_password'],))
                cur.execute("GRANT ALL ON vehicle_platform.* TO 'platform'@'127.0.0.1'")
        api_log=(ROOT/'data/logs/server.log').open('a')
        handles.append(api_log)
        server=subprocess.Popen([sys.executable,'-m','backend.app'],cwd=ROOT,stdout=api_log,stderr=api_log,creationflags=CREATE_NO_WINDOW)
        processes.append(server)
        for _ in range(90):
            if healthy():
                break
            if server.poll() is not None:
                raise RuntimeError('Web service failed; see data/logs/server.log')
            time.sleep(1)
        else:
            raise RuntimeError('Web service startup timed out')
        print('Ready: http://127.0.0.1:8765\nPress Ctrl+C or close this window to stop all services.',flush=True)
        if not args.no_browser:
            webbrowser.open('http://127.0.0.1:8765')
        while True:
            if server.poll() is not None or database.poll() is not None:
                raise RuntimeError('A service exited unexpectedly. Check data/logs.')
            time.sleep(1)
    except KeyboardInterrupt:
        print('Stopping...')
    finally:
        if len(processes)>1 and processes[1].poll() is None:
            processes[1].terminate()
            processes[1].wait(timeout=15)
        if processes and processes[0].poll() is None:
            try:
                conn=pymysql.connect(host='127.0.0.1',port=3307,user='root',password=cfg['db_password'],autocommit=True)
                with conn.cursor() as cur:
                    cur.execute('SHUTDOWN')
                conn.close()
                processes[0].wait(timeout=30)
            except Exception:
                processes[0].terminate()
                processes[0].wait(timeout=15)
        for log in handles:
            log.close()
        print('Local services stopped.', flush=True)

if __name__=='__main__':
    main()
