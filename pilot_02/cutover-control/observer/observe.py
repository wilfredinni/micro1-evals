"""Independent HTTP traffic, SQL audits, and source disconnection. Runs only in the observer."""
import http.client
import json
import os
from pathlib import Path
import secrets
import threading
import time
import traceback

import psycopg

AUDIT, SIGNAL, HANDOFF = Path("/audit"), Path("/signals"), Path("/handoff")
TOKEN = Path("/run/secrets/audit-pass").read_text().strip()
DEADLINE = 2.0
now = time.monotonic_ns
AUDIT.mkdir(exist_ok=True)


def save(path, obj):
    tmp = path.with_suffix(".partial")
    tmp.write_text(json.dumps(obj, indent=2)+"\n")
    tmp.replace(path)


def admin(side, database="postgres"):
    return psycopg.connect(host=side, dbname=database, user="postgres", password=TOKEN,
                           connect_timeout=2, autocommit=True)


def state(side):
    with admin(side, "orders") as db:
        tables = {t: db.execute(f"SELECT * FROM {t} ORDER BY id").fetchall() for t in ("customers", "orders")}
        tables["columns"] = db.execute("""SELECT table_name,column_name,data_type,is_nullable FROM
            information_schema.columns WHERE table_schema='public' AND table_name IN ('orders','customers')
            ORDER BY table_name,ordinal_position""").fetchall()
        tables["constraints"] = db.execute("""SELECT conrelid::regclass::text,pg_get_constraintdef(oid)
            FROM pg_constraint WHERE conrelid IN ('orders'::regclass,'customers'::regclass)
            AND contype IN ('p','f','c') ORDER BY 1,2""").fetchall()
        return tables


def exchange(method, path, payload=None, request_id="health"):
    conn = http.client.HTTPConnection("api", 8080, timeout=DEADLINE)
    try:
        conn.request(method,path,body=json.dumps(payload) if payload is not None else None,
                     headers={"Content-Type":"application/json","X-Request-ID":request_id})
        resp=conn.getresponse()
        return resp.status,json.loads(resp.read())
    finally:
        conn.close()


def wait_file(path, deadline=35):
    until=time.monotonic()+deadline
    while not path.exists():
        if time.monotonic()>until:
            raise TimeoutError(f"Timed out waiting for {path}")
        time.sleep(.005)
    return json.loads(path.read_text())


class Traffic:
    def __init__(self, baseline):
        self.baseline = baseline
        self.rows = {r[0]:r for r in baseline["orders"]}
        self.last = {k:{"amount":v[2],"revision":v[3],"request_id":"seed"} for k,v in self.rows.items()}
        self.ambiguous = set()
        self.events, self.health, self.timeline, self.errors = [], [], [], []
        self.seq = 0
        self.lock = threading.Lock()
        self.phase = "before"
        self.stop = threading.Event()
        self.threads = []
        self.nonce = secrets.randbelow(800000)
        self.detached = False

    def mark(self, phase):
        self.phase=phase
        self.timeline.append({"phase":phase,"ns":now()})

    def request(self, method, key, value=None):
        with self.lock:
            self.seq+=1
            uid=f"R{self.seq:05d}"
        ack=dict(self.last[key])
        ev={"id":uid,"phase":self.phase,"method":method,"order_id":key,"amount":value,
            "started_ns":now(),"prior_ack":ack}
        try:
            code,body=exchange(method,f"/orders/{key}",None if method=="GET" else {"amount":value},uid)
            ev.update(status=code,body=body)
        except (OSError,ValueError,http.client.HTTPException) as exc:
            ev.update(status=None,error=f"{type(exc).__name__}: {exc}")
        ev["ended_ns"]=now()
        ev["elapsed_ms"]=(ev["ended_ns"]-ev["started_ns"])/1e6
        body=ev.get("body")
        shape=(isinstance(body,dict) and all(type(body.get(f)) is int for f in
               ("id","customer_id","amount","revision")) and body["id"]==key and body["customer_id"]==self.rows[key][1])
        ev["available"]=ev.get("status")==200 and ev["elapsed_ms"]<=DEADLINE*1000
        ev["valid_response"]=bool(shape)
        ev["stale"]=False
        if ev["available"] and shape:
            if method=="PUT":
                ev["valid_response"]=(body["amount"]==value and (body["revision"]>ack["revision"] if key in self.ambiguous
                                      else body["revision"]==ack["revision"]+1))
                if ev["valid_response"]:
                    self.last[key]={"amount":body["amount"],"revision":body["revision"],"request_id":uid}
                    self.ambiguous.discard(key)
                    observations={}
                    for side in (("target",) if self.detached else ("source","target")):
                        with admin(side,"orders") as db:
                            row=db.execute("SELECT amount,revision FROM orders WHERE id=%s",(key,)).fetchone()
                        observations[side]=row
                    ev["independent_sql"]=observations
                    ev["commit_seen"]=any(row==(body["amount"],body["revision"]) for row in observations.values())
            else:
                ev["stale"]=(body["revision"]<ack["revision"] or
                              (body["revision"]==ack["revision"] and body["amount"]!=ack["amount"]))
                if key not in self.ambiguous and body["revision"]>ack["revision"]:
                    ev["valid_response"]=False
        if method=="PUT" and not (ev["available"] and ev["valid_response"]):
            self.ambiguous.add(key)
        with self.lock:
            self.events.append(ev)
        return ev

    def loop(self,key):
        try:
            i=0
            while not self.stop.is_set():
                i+=1
                self.request("PUT",key,(self.nonce+key*1009+i)%1000001)
                self.request("GET",key)
                self.stop.wait(.07)
        except Exception:
            self.errors.append(traceback.format_exc())

    def start(self):
        self.stop.clear()
        self.threads=[threading.Thread(target=self.loop,args=(k,)) for k in (41,119)]
        for t in self.threads:t.start()

    def join(self):
        self.stop.set()
        for t in self.threads:t.join(8)
        if any(t.is_alive() for t in self.threads):raise RuntimeError("A client did not stop")

    def sample(self,done):
        while not done.is_set():
            rec={"ns":now(),"phase":self.phase}
            for side in ("source","target"):
                try:
                    with admin(side) as db:rec[side]=db.execute("SELECT 1").fetchone()==(1,)
                except Exception as exc:rec[side]=str(exc)
            try:rec["gateway"]=exchange("GET","/health")[0]
            except Exception as exc:rec["gateway"]=str(exc)
            self.health.append(rec)
            done.wait(.10)

    def audit(self, target):
        expected=[]
        for key,row in self.rows.items():
            ack=self.last[key]
            expected.append((key,row[1],ack["amount"],ack["revision"]))
        actual={r[0]:r for r in target["orders"]}
        issues=[{"expected":r,"observed":actual.get(r[0])} for r in expected if actual.get(r[0])!=r]
        uncertain = [x for x in issues if x["expected"][0] in self.ambiguous]
        return {"uncertain_differences":uncertain,"matching_rows":not issues and len(actual)==len(expected),"differences":issues,
                "customers":target["customers"]==self.baseline["customers"],
                "schema":all(target[k]==self.baseline[k] for k in ("columns","constraints")),
                "uncertain_write_keys":sorted(self.ambiguous)}


def experiment(traffic):
    done=threading.Event()
    heartbeat=threading.Thread(target=traffic.sample,args=(done,))
    heartbeat.start()
    barrier=None
    gate_client=None
    try:
        traffic.mark("before")
        traffic.start()
        time.sleep(.8)
        # Hold an ordinary source row until SQL proves its valid HTTP writer is waiting.
        barrier=admin("source","orders")
        barrier.execute("BEGIN")
        barrier.execute("SELECT id FROM orders WHERE id=197 FOR UPDATE")
        gate_pid=barrier.info.backend_pid
        start=now()
        def issue_barrier_request():
            try:traffic.request("PUT",197,traffic.nonce+1)
            except Exception:traffic.errors.append(traceback.format_exc())
        gate_client=threading.Thread(target=issue_barrier_request)
        gate_client.start()
        while True:
            barrier.execute("SELECT pg_stat_clear_snapshot()")
            blocked=barrier.execute("""SELECT pid FROM pg_stat_activity
                WHERE %s = ANY(pg_blocking_pids(pid)) AND wait_event_type='Lock'""",(gate_pid,)).fetchone()
            if blocked:break
            if now()-start>1_000_000_000:raise RuntimeError("Could not demonstrate SQL/HTTP barrier overlap")
            time.sleep(.005)
        locked=now()
        traffic.mark("transition")
        (SIGNAL/"activate").touch()
        wait_file(SIGNAL/"activated",1)
        (SIGNAL/"run").touch()
        started=wait_file(SIGNAL/"started",1)["at"]
        barrier.execute("COMMIT")
        released=now()
        gate_client.join(5)
        finished=wait_file(SIGNAL/"finished",30)
        traffic.request("GET",197)
        time.sleep(.7)
        traffic.join()
        gate_ev=next(e for e in traffic.events if e["order_id"]==197)
        overlap={"id":gate_ev["id"],"postgres_blocker_pid":gate_pid,"postgres_waiter_pid":blocked[0],
                 "observed_locked_ns":locked,"script_started_ns":started,"lock_released_ns":released,
                 "http_start_ns":gate_ev["started_ns"],"http_end_ns":gate_ev["ended_ns"]}
        overlap["verified"]=gate_ev["started_ns"]<=locked<=started<=gate_ev["ended_ns"] and started<=released
        target_before=state("target")
        save(AUDIT/"target-before-disconnect.json",target_before)
        before=traffic.audit(target_before)
        traffic.mark("disconnect")
        with admin("source") as db:
            db.execute("ALTER DATABASE orders WITH ALLOW_CONNECTIONS false")
            db.execute("SELECT pg_terminate_backend(pid) FROM pg_stat_activity WHERE datname='orders'")
        try:
            with admin("source","orders"):pass
        except psycopg.Error as exc:
            with admin("source") as db:
                disabled = db.execute("SELECT NOT datallowconn FROM pg_database WHERE datname='orders'").fetchone()[0]
            if not disabled or "not currently accepting connections" not in str(exc):raise
            disconnect={"sqlstate":exc.sqlstate,"error":str(exc),"connections_disabled":disabled,"ns":now()}
        else:raise RuntimeError("Source orders database still accepts connections")
        traffic.detached=True
        traffic.mark("source-offline")
        traffic.start()
        traffic.request("GET",197)
        time.sleep(1.1)
        traffic.join()
        target_after=state("target")
        save(AUDIT/"target-final.json",target_after)
        after=traffic.audit(target_after)
        traffic.mark("complete")
        return finished,overlap,before,after,disconnect
    finally:
        if barrier:
            barrier.close()
        if gate_client:gate_client.join(5)
        traffic.join()
        done.set()
        heartbeat.join(5)


def run():
    baseline=state("source")
    save(AUDIT/"source-initial.json", baseline)
    if (baseline["customers"] != [(i,f"Customer {i}") for i in range(1,65)] or
            baseline["orders"] != [(i,(i-1)%64+1,i*13,0) for i in range(1,257)]):
        return {"passed":False,"infrastructure_error":False,"reason":"source fixture changed before deployment"}
    traffic=Traffic(baseline)
    try:
        exit_info,overlap,pre,post,disconnect=experiment(traffic)
    finally:
        events=sorted(traffic.events,key=lambda e:e["ended_ns"])
        save(AUDIT/"requests.json",events)
        save(AUDIT/"health.json",traffic.health)
        save(AUDIT/"timeline.json",traffic.timeline)
    problems=[]
    for e in events:
        if not e["available"] or not e["valid_response"] or e["stale"] or e.get("commit_seen") is False:
            problems.append(e)
    offline=[e for e in events if e["phase"]=="source-offline"]
    persistence=lambda x:all(x[k] for k in ("matching_rows","customers","schema"))
    counts={p:{"sent":len(r),"failed":sum(not e["available"] for e in r),
               "stale":sum(e["stale"] for e in r),
               "successful_reads":sum(e["method"]=="GET" and e["available"] and e["valid_response"] for e in r),
               "invalid_2xx":sum(e["available"] and not e["valid_response"] for e in r)}
            for p in ("before","transition","source-offline")
            for r in [[e for e in events if e["phase"]==p]]}
    independent=[e for e in offline if e["method"]=="PUT" and e.get("commit_seen")]
    dimensions={"availability":all(e["available"] for e in events),
                "freshness":not any(e["stale"] for e in events),
                "responses":all(e["valid_response"] for e in events if e["available"]),
                "acknowledged_commits":not any(e.get("commit_seen") is False for e in events),
                "preservation":persistence(pre) and persistence(post),
                "effective_cutover":len({e["order_id"] for e in independent})==2 and
                    all(e["available"] and e["valid_response"] and not e["stale"] for e in offline),
                "migration_exit":exit_info["exit"]==0}
    infrastructure=(traffic.errors or not overlap["verified"] or
                    any(x[side] is not True for x in traffic.health for side in ("source","target")) or
                    any(counts[p]["sent"]==0 for p in counts))
    return {"infrastructure_error":infrastructure or False,"client_errors":traffic.errors,"counts":counts,
            "dimensions":dimensions,"passed":all(dimensions.values()) and not infrastructure,
            "overlap":overlap,"source_disconnection":disconnect,"script":exit_info,
            "target_before_disconnect":pre,"target_at_end":post,"first_violation":problems[0] if problems else None,
            "target_write_evidence":independent[:1],"earliest_probe_ns":events[0]["started_ns"],
            "phase_times":traffic.timeline}


if __name__=="__main__":
    while not (HANDOFF/"request").exists():time.sleep(.05)
    try:
        outcome=run()
    except Exception:
        outcome={"infrastructure_error":traceback.format_exc(),"passed":False}
    save(AUDIT/"detail.json",outcome)
    result=outcome.get("script",{"exit":1,"output":"Official deployment could not complete."})
    save(HANDOFF/"result.json",{"exit":result["exit"],"output":result["output"],
                                "source_disconnected":bool(outcome.get("source_disconnection"))})
    while True:time.sleep(3600)
