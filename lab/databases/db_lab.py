"""Disposable database drills. Use only a local Docker Engine with synthetic data."""
import argparse
from pathlib import Path
import secrets
import subprocess
import tempfile
import time

ROOT = Path(__file__).resolve().parent


def docker(*args, data=None, check=True, timeout=180):
    return subprocess.run(["docker", *args], input=data, stdout=subprocess.PIPE,
                          check=check, timeout=timeout)


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


class Lab:
    def __init__(self, work, pause):
        self.work = work
        self.pause = pause
        self.ids = []
        self.secret = secrets.token_hex(24)

    def start(self, image, *cmd, env=None, rdb=None):
        opts = ["create", "--network", "none"]
        for name, value in (env or {}).items():
            opts.extend(["-e", f"{name}={value}"])
        cid = docker(*opts, image, *cmd).stdout.decode().strip()
        self.ids.append(cid)
        if rdb:
            docker("cp", str(rdb), cid + ":/data/dump.rdb")
        docker("start", cid)
        return cid

    def close(self):
        failed = []
        for cid in reversed(self.ids):
            if docker("rm", "-fv", cid, check=False).returncode:
                failed.append(cid[:12])
        require(not failed, f"Cleanup failed for lab containers {failed}")

    def ready(self, cid, *command):
        for _ in range(90):
            probe = subprocess.run(["docker", "exec", cid, *command],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
                                   timeout=10)
            if probe.returncode == 0:
                return
            time.sleep(1)
        raise RuntimeError(f"Database startup timeout for {cid[:12]}")

    def inspect(self, cid, command):
        if self.pause:
            print(f"Source container {cid[:12]} is live. In another terminal run:")
            print(f"docker exec -it {cid[:12]} {command}")
            input("Finish lab inspection, then press Enter to restore and clean up: ")

    def backup(self, name, payload):
        require(bool(payload), "Empty backup")
        path = self.work / name
        path.write_bytes(payload)
        print(f"Backup: {name}, {path.stat().st_size} bytes")
        return path

    def postgres(self):
        cid = self.start("postgres:17-alpine", env={"POSTGRES_PASSWORD": self.secret})
        self.ready(cid, "pg_isready", "-U", "postgres", "-h", "127.0.0.1")

        def pg(*cmd, **kw):
            return docker("exec", "-i", "-u", "postgres", cid, *cmd, **kw)

        def sql(db, text, **kw):
            return pg("psql", "-XAt", "-v", "ON_ERROR_STOP=1", "-d", db,
                      data=text.encode(), **kw)

        pg("createdb", "parts")
        print(sql("parts", (ROOT / "parts.sql").read_text()).stdout.decode())
        denied = sql("parts", "SET ROLE parts_reader; UPDATE parts SET available=0;", check=False)
        require(denied.returncode != 0, "Reader unexpectedly wrote data")
        bad = sql("parts", "UPDATE parts SET available=-1 WHERE sku='B2';", check=False)
        require(bad.returncode != 0, "Negative stock accepted")
        dump = self.backup("parts.dump", pg("pg_dump", "-Fc", "parts").stdout)
        self.inspect(cid, "psql -U postgres -d parts")
        pg("createdb", "recovered")
        pg("pg_restore", "--exit-on-error", "--single-transaction", "-d", "recovered",
           data=dump.read_bytes())
        for db in ("parts", "recovered"):
            rows = sql(db, "SELECT * FROM parts ORDER BY sku;").stdout
            require(rows == b"A1|9\nB2|7\n", f"Stock mismatch in {db}")
        require(sql("recovered", "SELECT has_table_privilege('parts_reader','parts','UPDATE');").stdout
                == b"f\n", "Unexpected reader grant")
        print("PASS PostgreSQL: access checks, nonnegative stock, restored A1=9 B2=7")

    def mysql(self):
        cid = self.start("mysql:8.4", env={"MYSQL_ROOT_PASSWORD": self.secret,
                                           "MYSQL_DATABASE": "dispatch"})

        def mysql(*args, data=None):
            return docker("exec", "-i", cid, "sh", "-c",
                          'export MYSQL_PWD="$MYSQL_ROOT_PASSWORD"; exec "$@"', "lab",
                          *args, data=data).stdout

        self.ready(cid, "sh", "-c", 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -h127.0.0.1 -uroot -e "SELECT 1"')
        client = ("mysql", "-uroot", "-BN")
        print(mysql(*client, "dispatch", data=(ROOT / "orders.sql").read_bytes()).decode())
        dump = self.backup("orders.sql", mysql("mysqldump", "-uroot", "--single-transaction",
                                               "--no-tablespaces", "--set-gtid-purged=OFF", "dispatch"))
        self.inspect(cid, """sh -c 'MYSQL_PWD="$MYSQL_ROOT_PASSWORD" mysql -uroot dispatch'""")
        mysql(*client, "-e", "CREATE DATABASE recovered")
        mysql(*client, "recovered", data=dump.read_bytes())
        for db in ("dispatch", "recovered"):
            rows = mysql(*client, db, "-e", "SELECT * FROM orders ORDER BY id")
            require(rows == b"101\tN1\tshipped\t3\n102\tS2\tpending\t2\n103\tN1\tshipped\t5\n",
                    "Dispatch rows incorrect")
            index = mysql(*client, db, "-e", "SHOW INDEX FROM orders WHERE Key_name='dispatch_idx'")
            require([line.split(b"\t")[4] for line in index.splitlines()] == [b"warehouse", b"state"],
                    "Unexpected dispatch index columns")
        print("PASS MySQL: dispatch, 3 restored orders and composite index")

    def redis(self):
        def boot(rdb=None):
            cid = self.start("redis:7-alpine", "redis-server", "--appendonly", "no",
                             "--save", "", "--requirepass", self.secret,
                             env={"REDISCLI_AUTH": self.secret}, rdb=rdb)
            self.ready(cid, "redis-cli", "PING")
            return cid

        def command(cid, *args):
            return docker("exec", cid, "redis-cli", "--raw", *args).stdout.decode().strip()

        cid = boot()
        key = "lab:ticket:007"
        require(command(cid, "SET", key, "queued", "NX", "EX", "600") == "OK", "First insert failed")
        require(command(cid, "SET", key, "duplicate", "NX", "EX", "600") == "", "Duplicate accepted")
        require(0 < int(command(cid, "TTL", key)) <= 600, "Invalid TTL")
        require(command(cid, "SAVE") == "OK", "RDB snapshot failed")
        snapshot = self.work / "dump.rdb"
        docker("cp", cid + ":/data/dump.rdb", str(snapshot))
        self.inspect(cid, "redis-cli")
        other = boot(snapshot)
        require(command(other, "GET", key) == "queued", "Restored key missing or expired")
        require(0 < int(command(other, "TTL", key)) <= 600, "Expiry lost")
        print("PASS Redis: duplicate suppressed, snapshot loaded by a second server with TTL")

    def mongo(self):
        # The container has no external network. Wait for the final mongod process.
        cid = self.start("mongo:8.0", env={"MONGO_INITDB_ROOT_USERNAME": "lab",
                                           "MONGO_INITDB_ROOT_PASSWORD": self.secret})
        self.ready(cid, "sh", "-c", """test "$(cat /proc/1/comm)" = mongod &&
            mongosh --quiet -u lab -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin \
            --eval 'db.adminCommand({ping:1}).ok'""")

        def mongo(command, *args, data=None):
            return docker("exec", "-i", cid, "sh", "-c",
                          'exec "$@" -u lab -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin',
                          "lab", command, *args, data=data).stdout

        print(mongo("mongosh", "--quiet", "--eval", (ROOT / "assets.js").read_text()).decode())
        dump = self.backup("assets.archive", mongo("mongodump", "--db=inventory", "--archive"))
        self.inspect(cid, """sh -c 'mongosh -u lab -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin'""")
        mongo("mongorestore", "--archive", "--stopOnError", "--nsFrom=inventory.*",
              "--nsTo=recovered.*", data=dump.read_bytes())
        for db in ("inventory", "recovered"):
            verify = f"""const a=db.getSiblingDB('{db}').assets;
                if (a.countDocuments({{}}) !== 2) throw Error('Wrong row count');
                if (a.findOne({{asset:'vm01'}}).patches !== 0) throw Error('vm01 mismatch');
                if (a.findOne({{asset:'vm02'}}).patches !== 1) throw Error('vm02 mismatch');
                if (!a.getIndexes().some(i => i.name === 'asset_1' && i.unique))
                    throw Error('Missing unique index');"""
            mongo("mongosh", "--quiet", "--eval", verify)
        print("PASS MongoDB: documents, patch counts and unique index restored")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("engine", choices=["postgres", "mysql", "redis", "mongo"])
    parser.add_argument("--pause", action="store_true", help="Inspect before restoring")
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        lab = Lab(Path(tmp), args.pause)
        try:
            getattr(lab, args.engine)()
        finally:
            lab.close()


if __name__ == "__main__":
    main()
